import crypto from "node:crypto";
import type { DatabaseSync } from "node:sqlite";
import { registrarMensagemRecebida } from "./atendimento.ts";
import { iguais, novoId } from "./config.ts";
import { getDb, logAudit, runInTransaction } from "./db.ts";
import { registrarEvento } from "./saida.ts";

export type Provider = "whatsapp" | "billing";
type Cabecalhos = Record<string, string | string[] | undefined>;
export const MAX_TENTATIVAS = 5;

const hmac = (segredo: string, corpo: Buffer | string) => crypto.createHmac("sha256", segredo).update(corpo).digest("hex");
const cab = (h: Cabecalhos, nome: string) => String(h[nome] ?? "");

/**
 * Sem segredo configurado, a porta fica fechada.
 * - Meta: x-hub-signature-256 com META_APP_SECRET.
 * - Asaas: asaas-access-token igual a PAYMENT_WEBHOOK_SECRET.
 * - Formato Nyroh: x-nyroh-signature = sha256 HMAC de "tempo.corpo", tempo em x-nyroh-timestamp (5 min).
 */
export function assinaturaValida(provider: Provider, h: Cabecalhos, corpo: Buffer): { ok: boolean; formato?: "meta" | "asaas" | "nyroh"; semSegredo?: boolean } {
  const metaSegredo = process.env.META_APP_SECRET?.trim();
  const proprio = (provider === "billing" ? process.env.PAYMENT_WEBHOOK_SECRET : process.env.WHATSAPP_WEBHOOK_SECRET)?.trim();
  if (!proprio && !(provider === "whatsapp" && metaSegredo)) return { ok: false, semSegredo: true };
  if (provider === "whatsapp" && metaSegredo && cab(h, "x-hub-signature-256")) {
    return { ok: iguais(cab(h, "x-hub-signature-256"), `sha256=${hmac(metaSegredo, corpo)}`), formato: "meta" };
  }
  if (provider === "billing" && proprio && cab(h, "asaas-access-token")) {
    return { ok: iguais(cab(h, "asaas-access-token"), proprio), formato: "asaas" };
  }
  const t = cab(h, "x-nyroh-timestamp");
  const recente = /^\d{13}$/.test(t) && Math.abs(Date.now() - Number(t)) < 5 * 60_000;
  if (!proprio || !recente) return { ok: false };
  return { ok: iguais(cab(h, "x-nyroh-signature"), `sha256=${hmac(proprio, Buffer.concat([Buffer.from(`${t}.`), corpo]))}`), formato: "nyroh" };
}

interface EventoNormal {
  externalId: string;
  tipo: "mensagem" | "pagamento" | "ignorado";
  contaExterna: string | null;
  tenantId: string | null;
  dados: Record<string, unknown>;
}

const obj = (v: unknown): Record<string, unknown> => (v && typeof v === "object" && !Array.isArray(v) ? (v as Record<string, unknown>) : {});
const lista = (v: unknown): Record<string, unknown>[] => (Array.isArray(v) ? v.map(obj) : []);

/** Uma chamada da Meta pode trazer várias mensagens. Cada uma vira um evento. */
export function separarEventos(formato: "meta" | "asaas" | "nyroh", provider: Provider, corpo: Record<string, unknown>): EventoNormal[] {
  if (formato === "meta") {
    const saida: EventoNormal[] = [];
    for (const entrada of lista(corpo.entry)) {
      for (const mudanca of lista(entrada.changes)) {
        const valor = obj(mudanca.value);
        const conta = String(obj(valor.metadata).phone_number_id ?? "") || null;
        const nomes = new Map(lista(valor.contacts).map((c) => [String(c.wa_id), String(obj(c.profile).name ?? "")]));
        for (const msg of lista(valor.messages)) {
          const tipoMsg = String(msg.type);
          const texto =
            tipoMsg === "text" ? String(obj(msg.text).body ?? "")
            : tipoMsg === "button" ? String(obj(msg.button).text ?? "")
            : tipoMsg === "interactive" ? String(obj(obj(msg.interactive).button_reply).title ?? obj(obj(msg.interactive).list_reply).title ?? "")
            : `[${tipoMsg} recebido: abra no WhatsApp]`;
          saida.push({
            externalId: String(msg.id), tipo: "mensagem", contaExterna: conta, tenantId: null,
            dados: {
              telefone: String(msg.from), nome: nomes.get(String(msg.from)) || "Contato do WhatsApp", texto,
              recebidaEm: new Date(Number(msg.timestamp) * 1000).toISOString(), anuncio: msg.referral ?? null,
            },
          });
        }
      }
    }
    return saida;
  }
  if (formato === "asaas") {
    const pg = obj(corpo.payment);
    const confirmado = corpo.event === "PAYMENT_RECEIVED" || corpo.event === "PAYMENT_CONFIRMED";
    return [{
      externalId: String(corpo.id ?? `${String(corpo.event)}:${String(pg.id)}`), tipo: confirmado ? "pagamento" : "ignorado", contaExterna: null, tenantId: null,
      dados: { paymentId: String(pg.externalReference ?? ""), valorCentavos: Math.round(Number(pg.value) * 100), referencia: String(pg.id ?? ""), evento: corpo.event },
    }];
  }
  const p = obj(corpo.payload);
  const tipo = provider === "whatsapp" && corpo.tipo === "message_in" ? "mensagem" : provider === "billing" && corpo.tipo === "payment_confirmed" ? "pagamento" : "ignorado";
  return [{
    externalId: String(corpo.eventId ?? ""), tipo, contaExterna: null, tenantId: corpo.tenantId ? String(corpo.tenantId) : null,
    dados: tipo === "mensagem" ? { recebidaEm: new Date().toISOString(), ...p } : p,
  }];
}

/** Primeiro guarda o original, depois trabalha nele. */
export function guardarEventos(provider: Provider, eventos: EventoNormal[], corpo: Buffer): { ids: string[]; repetidos: number } {
  const sha = crypto.createHash("sha256").update(corpo).digest("hex");
  const agora = new Date().toISOString();
  const ids: string[] = [];
  let repetidos = 0;
  runInTransaction((db) => {
    for (const e of eventos) {
      const id = novoId("wh");
      const r = db
        .prepare(
          `INSERT OR IGNORE INTO webhook_events (id, provider, external_event_id, tenant_id, status, tentativas, resumo, erro, recebido_em, corpo_json, corpo_sha256, proxima_tentativa_em)
           VALUES (?, ?, ?, ?, 'recebido', 0, ?, NULL, ?, ?, ?, ?)`
        )
        .run(id, provider, `${provider}:${e.externalId}`, e.tenantId, `${provider}: ${e.tipo}`, agora, JSON.stringify({ evento: e, original: corpo.toString("utf8") }), sha, agora);
      if (Number(r.changes) === 1) ids.push(id);
      else repetidos += 1;
    }
  });
  return { ids, repetidos };
}

export function confirmarPagamento(
  db: DatabaseSync,
  paymentId: string,
  valorCentavos: number,
  referencia: string | null
): { tenantId: string; jaEstavaPago: boolean } {
  const pg = db.prepare("SELECT tenant_id, status, valor_brl FROM payments WHERE id = ?").get(paymentId) as { tenant_id: string; status: string; valor_brl: number } | undefined;
  if (!pg) throw new Error("Pagamento confirmado para uma cobrança que não existe aqui.");
  if (pg.status === "pago") return { tenantId: pg.tenant_id, jaEstavaPago: true };
  if (pg.status === "cancelado") throw new Error("Chegou pagamento de uma cobrança cancelada. Conferir com o cliente.");
  const esperado = Math.round(Number(pg.valor_brl) * 100);
  if (valorCentavos !== esperado) throw new Error(`Valor recebido (${valorCentavos}) diferente do cobrado (${esperado}), em centavos.`);
  db.prepare("UPDATE payments SET status = 'pago', pago_em = ?, referencia_externa = COALESCE(?, referencia_externa) WHERE id = ?").run(new Date().toISOString(), referencia, paymentId);
  db.prepare("UPDATE queue_jobs SET status = 'done', fogo = 0, atualizado_em = ? WHERE dedup_key = ? AND status = 'pending'").run(new Date().toISOString(), `billing-overdue:${paymentId}`);
  registrarEvento(db, "pagamento.confirmado", pg.tenant_id, { paymentId, valorCentavos });
  return { tenantId: pg.tenant_id, jaEstavaPago: false };
}

function aplicar(db: DatabaseSync, provider: Provider, e: EventoNormal): { resumo: string; tenantId: string | null } {
  if (e.tipo === "ignorado") return { resumo: `${provider}: evento sem ação aqui`, tenantId: e.tenantId };
  if (e.tipo === "pagamento") {
    const id = String(e.dados.paymentId ?? "");
    const r = confirmarPagamento(db, id, Number(e.dados.valorCentavos), e.dados.referencia ? String(e.dados.referencia) : null);
    return { resumo: r.jaEstavaPago ? `Pagamento ${id} já estava confirmado` : `Pagamento confirmado: ${id}`, tenantId: r.tenantId };
  }
  const tenantId =
    e.tenantId ??
    (e.contaExterna
      ? ((db.prepare("SELECT tenant_id FROM canais_tenant WHERE provider = ? AND conta_externa = ?").get(provider, e.contaExterna) as { tenant_id: string } | undefined)?.tenant_id ?? null)
      : null);
  if (!tenantId || !db.prepare("SELECT 1 FROM tenants WHERE id = ?").get(tenantId)) {
    throw new Error(`Mensagem de um número que não está ligado a nenhum cliente (${e.contaExterna ?? e.tenantId ?? "sem número"}).`);
  }
  const anuncio = obj(e.dados.anuncio);
  const r = registrarMensagemRecebida(db, {
    tenantId,
    telefone: String(e.dados.telefone ?? ""),
    nome: String(e.dados.nome ?? "Contato do WhatsApp"),
    texto: String(e.dados.texto ?? "").slice(0, 4096),
    externalId: e.externalId,
    recebidaEm: String(e.dados.recebidaEm),
    // Clique em anúncio chega com o número do anúncio: é o que liga venda a campanha.
    origem: anuncio.source_id ? `Anúncio ${String(anuncio.source_id)}` : String(e.dados.origem ?? "WhatsApp"),
  });
  return { resumo: r.repetida ? "Mensagem que já estava na conversa" : r.novo ? "Contato novo" : "Mensagem de contato que já existia", tenantId };
}

/** Processa um evento guardado, na primeira vez ou de novo. Sempre a partir do original. */
export function processarEvento(id: string): "processado" | "retry" | "erro" {
  const db = getDb();
  const row = db.prepare("SELECT * FROM webhook_events WHERE id = ?").get(id) as Record<string, unknown> | undefined;
  if (!row) throw new Error("Evento não encontrado.");
  if (row.status === "processado") return "processado";
  const tentativas = Number(row.tentativas) + 1;
  const agora = new Date();
  try {
    if (!row.corpo_json) throw new Error("Evento antigo, sem o conteúdo original guardado.");
    const { evento } = JSON.parse(String(row.corpo_json)) as { evento: EventoNormal };
    runInTransaction((tx) => {
      const r = aplicar(tx, row.provider as Provider, evento);
      tx.prepare("UPDATE webhook_events SET status = 'processado', tentativas = ?, resumo = ?, tenant_id = ?, erro = NULL, processado_em = ? WHERE id = ?").run(
        tentativas, r.resumo, r.tenantId, agora.toISOString(), id
      );
    });
    return "processado";
  } catch (err) {
    const status = tentativas >= MAX_TENTATIVAS || !row.corpo_json ? "erro" : "retry";
    db.prepare("UPDATE webhook_events SET status = ?, tentativas = ?, erro = ?, proxima_tentativa_em = ? WHERE id = ?").run(
      status, tentativas, err instanceof Error ? err.message : String(err), new Date(agora.getTime() + 60_000 * 2 ** tentativas).toISOString(), id
    );
    if (status === "erro") {
      logAudit({
        tenantId: row.tenant_id ? String(row.tenant_id) : null, autorId: "sistema", autorNome: "Entrada de mensagens", autorRole: "sistema",
        acao: "webhook_parado", entidade: "webhook_event", entidadeId: id, motivo: err instanceof Error ? err.message : String(err), origem: "worker",
      });
    }
    return status;
  }
}

export function eventosParaTentarDeNovo(): string[] {
  const agora = new Date();
  const rows = getDb()
    .prepare(
      `SELECT id FROM webhook_events WHERE (status = 'retry' AND (proxima_tentativa_em IS NULL OR proxima_tentativa_em <= ?))
       OR (status = 'recebido' AND recebido_em <= ?) ORDER BY recebido_em LIMIT 100`
    )
    .all(agora.toISOString(), new Date(agora.getTime() - 30_000).toISOString()) as Array<{ id: string }>;
  return rows.map((r) => r.id);
}
