import crypto from "node:crypto";
import type { WorkerRunSummary } from "../shared/types.ts";
import { getDb, logAudit, runInTransaction } from "./db.ts";
import { atualizarGastos } from "./canais/anuncios.ts";
import { despacharEventos } from "./nucleo.ts";
import { etapaCobranca } from "./nyroh-integracao.ts";
import { fecharMesPassado, procurarRepeticoes } from "./relatorio.ts";
import { registrarEvento } from "./saida.ts";
import { eventosParaTentarDeNovo, MAX_TENTATIVAS, processarEvento } from "./webhooks.ts";

/** Combinado com o cliente: contato quente respondido em até 5 minutos. */
export const SLA_LEAD_MIN = 5;

let lastStatus: WorkerRunSummary | null = null;
let timer: ReturnType<typeof setInterval> | null = null;

function makeId(prefix: string): string {
  return `${prefix}-${crypto.randomBytes(4).toString("hex")}`;
}

export function getLastWorkerStatus(): WorkerRunSummary | null {
  return lastStatus;
}

/**
 * Deterministic 0-token background worker for:
 * 1) Marking overdue pending payments as "atrasado" + deduplicated fire queue job
 * 2) Reprocessing stored webhook events, with growing delay, before marking "erro"
 * 3) SLA alert for leads waiting longer than the agreed limit
 * 4) Closing last month's report for each client and spotting reasons that repeat across a niche
 * 5) Counting LGPD retention candidates (> 180 days resolved tickets) without silent deletion
 */
export function runWorkerTick(motivo = "agendado"): WorkerRunSummary {
  const db = getDb();
  const now = new Date();
  const nowIso = now.toISOString();

  let pagamentosMarcadosAtrasados = 0;
  let alertasFilaCriados = 0;
  let webhooksReprocessados = 0;
  let notificacoesSlaCriadas = 0;

  // 1) Overdue payments -> atrasado + deduplicated fire queue job
  const overdueRows = db
    .prepare("SELECT id, tenant_id, competencia, valor_brl, vencimento_em FROM payments WHERE status = 'pendente' AND vencimento_em < ?")
    .all(nowIso) as Array<{ id: string; tenant_id: string; competencia: string; valor_brl: number; vencimento_em: string }>;

  for (const pay of overdueRows) {
    runInTransaction((tx) => {
      tx.prepare("UPDATE payments SET status = 'atrasado' WHERE id = ? AND status = 'pendente'").run(pay.id);
      registrarEvento(tx, "pagamento.venceu", pay.tenant_id, {
        paymentId: pay.id,
        valorCentavos: Math.round(Number(pay.valor_brl) * 100),
        valor_mensal: Number(pay.valor_brl),
        dias_atraso: Math.max(1, Math.floor((now.getTime() - new Date(pay.vencimento_em).getTime()) / 86_400_000)),
      });
    });
    pagamentosMarcadosAtrasados += 1;

    const diasAtraso = Math.floor((now.getTime() - new Date(pay.vencimento_em).getTime()) / 86400000);
    const etapa = etapaCobranca(diasAtraso);
    const dedupKey = `billing-overdue:${pay.id}`;
    const existingJob = db.prepare("SELECT id FROM queue_jobs WHERE dedup_key = ?").get(dedupKey);
    if (!existingJob) {
      db.prepare(
        `INSERT INTO queue_jobs (
          id, tenant_id, dedup_key, tipo, frente, agente_id, titulo, dono, prazo,
          fogo, bloqueio, prova, proximo_passo, escalonamento, tentativas, max_tentativas,
          status, criado_em, atualizado_em
        ) VALUES (?, ?, ?, 'cobranca_atraso', 'Financeiro', 'financeiro-cobranca', ?, 'Thomas / Raphael', 'Hoje', 1, 'Pagamento vencido', NULL, 'Enviar lembrete cordial e checar comprovante', ?, 1, 3, 'pending', ?, ?)`
      ).run(
        makeId("job"),
        pay.tenant_id,
        dedupKey,
        `Pagamento atrasado (${pay.competencia} · R$ ${Number(pay.valor_brl).toFixed(0)})`,
        etapa === "escalar_thomas" ? "Thomas, régua acima de 15 dias" : `Régua de cobrança: ${etapa}`,
        nowIso,
        nowIso
      );
      alertasFilaCriados += 1;
    }

    logAudit({
      tenantId: pay.tenant_id,
      autorId: "sistema",
      autorNome: "Worker SLA & Cobrança",
      autorRole: "sistema",
      acao: "payment_marked_overdue",
      entidade: "payment",
      entidadeId: pay.id,
      antes: { status: "pendente" },
      depois: { status: "atrasado" },
      motivo: `Vencimento ultrapassado (execução: ${motivo})`,
      origem: "worker",
    });
  }

  // 2) Tenta de novo o que falhou, sempre a partir do original guardado
  for (const id of eventosParaTentarDeNovo()) {
    const resultado = processarEvento(id);
    webhooksReprocessados += 1;
    if (resultado !== "erro") continue;
    const wh = db.prepare("SELECT provider, tenant_id, tentativas, erro FROM webhook_events WHERE id = ?").get(id) as {
      provider: string; tenant_id: string | null; tentativas: number; erro: string;
    };
    if (!wh.tenant_id) continue; // aparece na lista de eventos parados do cockpit
    const r = db
      .prepare(
        `INSERT OR IGNORE INTO queue_jobs (
          id, tenant_id, dedup_key, tipo, frente, agente_id, titulo, dono, prazo,
          fogo, bloqueio, prova, proximo_passo, escalonamento, tentativas, max_tentativas,
          status, criado_em, atualizado_em
        ) VALUES (?, ?, ?, 'webhook_erro', 'Operação', 'operacao-fila', ?, 'Engenharia', 'Hoje', 1, ?, NULL, 'Ver o motivo e tentar de novo no cockpit', 'Thomas', ?, ?, 'pending', ?, ?)`
      )
      .run(makeId("job"), wh.tenant_id, `wh-dead:${id}`, `Evento parado (${wh.provider})`, wh.erro, wh.tentativas, MAX_TENTATIVAS, nowIso, nowIso);
    alertasFilaCriados += Number(r.changes);
  }

  // 3) Contato novo ou quente cuja última mensagem é do cliente e passou do prazo
  const limiteSla = new Date(now.getTime() - SLA_LEAD_MIN * 60_000).toISOString();
  const staleHotLeads = db
    .prepare(
      `SELECT id, tenant_id, nome, ultima_msg_cliente_em AS ultima FROM leads l WHERE status IN ('novo', 'quente', 'risco') AND assumido_por_humano = 0
       AND opt_out = 0 AND ultima_msg_cliente_em < ?
       AND NOT EXISTS (SELECT 1 FROM messages m WHERE m.lead_id = l.id AND m.autor <> 'cliente' AND m.criado_em > l.ultima_msg_cliente_em)`
    )
    .all(limiteSla) as Array<{ id: string; tenant_id: string; nome: string; ultima: string }>;

  for (const lead of staleHotLeads) {
    const title = `Esperando resposta: ${lead.nome}`;
    const exists = db
      .prepare("SELECT id FROM notifications WHERE tenant_id = ? AND titulo = ? AND lida = 0")
      .get(lead.tenant_id, title);
    if (!exists) {
      db.prepare(
        "INSERT INTO notifications (id, tenant_id, para_role, titulo, texto, lida, criado_em) VALUES (?, ?, 'raphael', ?, ?, 0, ?)"
      ).run(
        makeId("ntf"),
        lead.tenant_id,
        title,
        `Chamou há ${Math.round((now.getTime() - new Date(lead.ultima).getTime()) / 60_000)} min e ninguém respondeu. O combinado é ${SLA_LEAD_MIN} min.`,
        nowIso
      );
      notificacoesSlaCriadas += 1;
    }
  }

  // 4) Fecha o mês que passou e procura motivo que se repete no nicho
  fecharMesPassado(now);
  procurarRepeticoes(db);

  // 5) LGPD retention summary (> 180 days resolved tickets — reported, never silently deleted)
  const cutoff = new Date(now.getTime() - 180 * 24 * 3600 * 1000).toISOString();
  const retentionRow = db
    .prepare("SELECT COUNT(*) AS n FROM support_tickets WHERE status = 'resolvido' AND atualizado_em < ?")
    .get(cutoff) as { n: number };

  lastStatus = {
    ultimaExecucaoEm: nowIso,
    motivo,
    pagamentosMarcadosAtrasados,
    alertasFilaCriados,
    webhooksReprocessados,
    notificacoesSlaCriadas,
    candidatosRetencaoLgpd: Number(retentionRow.n || 0),
  };
  return lastStatus;
}

const despachar = () => {
  void despacharEventos().catch((e) => console.error("Envio de eventos falhou:", e));
  void atualizarGastos().catch((e) => console.error("Leitura de anúncios falhou:", e));
};

export function startBackgroundWorker(intervalMs = 60_000): void {
  if (timer) return;
  try {
    runWorkerTick("boot");
  } catch (e) {
    console.error("Rotina automática falhou ao iniciar:", e);
  }
  despachar();
  timer = setInterval(() => {
    try {
      runWorkerTick("agendado");
    } catch (e) {
      console.error("Rotina automática falhou:", e);
    }
    despachar();
  }, intervalMs);
  timer.unref?.();
}

export function stopBackgroundWorker(): void {
  if (timer) {
    clearInterval(timer);
    timer = null;
  }
}
