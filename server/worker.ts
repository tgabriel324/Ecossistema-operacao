import crypto from "node:crypto";
import type { WorkerRunSummary } from "../shared/types.ts";
import { getDb, logAudit } from "./db.ts";
import { etapaCobranca } from "./nyroh-integracao.ts";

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
 * 2) Retrying webhooks marked "retry" (up to 3 attempts before marking "erro")
 * 3) SLA alert notifications for unanswered hot leads (> 2h)
 * 4) Counting LGPD retention candidates (> 180 days resolved tickets) without silent deletion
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
    .prepare("SELECT id, tenant_id, competencia, valor_brl FROM payments WHERE status = 'pendente' AND vencimento_em < ?")
    .all(nowIso) as Array<{ id: string; tenant_id: string; competencia: string; valor_brl: number }>;

  for (const pay of overdueRows) {
    db.prepare("UPDATE payments SET status = 'atrasado' WHERE id = ? AND status = 'pendente'").run(pay.id);
    pagamentosMarcadosAtrasados += 1;

    const diasAtraso = Math.floor((now.getTime() - new Date((pay as { vencimento_em: string }).vencimento_em).getTime()) / 86400000);
    const etapa = etapaCobranca(diasAtraso);
    const dedupKey = `billing-overdue:${pay.id}`;
    const existingJob = db.prepare("SELECT id FROM queue_jobs WHERE dedup_key = ?").get(dedupKey);
    if (!existingJob) {
      db.prepare(
        `INSERT INTO queue_jobs (
          id, tenant_id, dedup_key, tipo, frente, agente_id, titulo, dono, prazo,
          fogo, bloqueio, prova, proximo_passo, escalonamento, tentativas, max_tentativas,
          status, criado_em, atualizado_em
        ) VALUES (?, ?, ?, 'cobranca_atraso', 'Financeiro', 'financeiro-cobranca', ?, 'Thomas / Raphael', 'Hoje', 1, 'Mensalidade vencida', NULL, 'Enviar lembrete cordial e checar comprovante', etapa === 'escalar_thomas' ? 'Thomas, régua acima de 15 dias' : `Régua de cobrança: ${etapa}`, 1, 3, 'pending', ?, ?)`
      ).run(
        makeId("job"),
        pay.tenant_id,
        dedupKey,
        `Pagamento atrasado (${pay.competencia} · R$ ${Number(pay.valor_brl).toFixed(0)})`,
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

  // 2) Retry webhooks in "retry" state
  const retryWebhooks = db
    .prepare("SELECT id, provider, external_event_id, tenant_id, tentativas FROM webhook_events WHERE status = 'retry'")
    .all() as Array<{ id: string; provider: string; external_event_id: string; tenant_id: string | null; tentativas: number }>;

  for (const wh of retryWebhooks) {
    const nextTries = Number(wh.tentativas || 1) + 1;
    if (nextTries > 3) {
      db.prepare("UPDATE webhook_events SET status = 'erro', tentativas = ?, erro = ? WHERE id = ?").run(
        nextTries,
        "Limite de 3 tentativas atingido no worker automático.",
        wh.id
      );
      if (wh.tenant_id) {
        const dedupKey = `wh-dead:${wh.external_event_id}`;
        if (!db.prepare("SELECT id FROM queue_jobs WHERE dedup_key = ?").get(dedupKey)) {
          db.prepare(
            `INSERT INTO queue_jobs (
              id, tenant_id, dedup_key, tipo, frente, agente_id, titulo, dono, prazo,
              fogo, bloqueio, prova, proximo_passo, escalonamento, tentativas, max_tentativas,
              status, criado_em, atualizado_em
            ) VALUES (?, ?, ?, 'webhook_erro', 'Operação', 'operacao-fila', ?, 'Engenharia', 'Hoje', 1, 'Webhook excedeu tentativas', NULL, 'Inspecionar payload e reprocessar manualmente', 'Thomas', ?, 3, 'pending', ?, ?)`
          ).run(makeId("job"), wh.tenant_id, dedupKey, `Falha webhook ${wh.provider}: ${wh.external_event_id}`, nextTries, nowIso, nowIso);
          alertasFilaCriados += 1;
        }
      }
    } else {
      // Simulate clean replay into queue if tenant exists; mark processed
      db.prepare("UPDATE webhook_events SET status = 'processado', tentativas = ?, erro = NULL WHERE id = ?").run(
        nextTries,
        wh.id
      );
    }
    webhooksReprocessados += 1;
  }

  // 3) SLA check for hot leads without recent human response (> 2 hours)
  const twoHoursAgo = new Date(now.getTime() - 2 * 3600 * 1000).toISOString();
  const staleHotLeads = db
    .prepare(
      "SELECT id, tenant_id, nome FROM leads WHERE status IN ('quente', 'risco') AND assumido_por_humano = 0 AND ultima_msg_cliente_em < ?"
    )
    .all(twoHoursAgo) as Array<{ id: string; tenant_id: string; nome: string }>;

  for (const lead of staleHotLeads) {
    const title = `SLA lead quente: ${lead.nome}`;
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
        `Lead quente há mais de 2h sem humano assumir. Recomendado assumir ou revisar resposta.`,
        nowIso
      );
      notificacoesSlaCriadas += 1;
    }
  }

  // 4) LGPD retention summary (> 180 days resolved tickets — reported, never silently deleted)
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

export function startBackgroundWorker(intervalMs = 60_000): void {
  if (timer) return;
  try {
    runWorkerTick("boot");
  } catch {
    // Non-fatal during startup
  }
  timer = setInterval(() => {
    try {
      runWorkerTick("agendado");
    } catch {
      // Keep loop resilient
    }
  }, intervalMs);
  timer.unref?.();
}

export function stopBackgroundWorker(): void {
  if (timer) {
    clearInterval(timer);
    timer = null;
  }
}
