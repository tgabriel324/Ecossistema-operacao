import type { DatabaseSync } from "node:sqlite";
import { novoId, origemAtual } from "./config.ts";
import type { UserAccount } from "../shared/types.ts";
import { canAccessTenant } from "./auth.ts";
import { enviarTexto } from "./canais/whatsapp.ts";
import { getDb, logAudit, runInTransaction } from "./db.ts";
import { registrarEvento } from "./saida.ts";

/** Telefone sempre no mesmo formato, para a mesma pessoa cair sempre no mesmo contato. */
export function normalizarTelefone(bruto: string): string | null {
  let d = bruto.replace(/\D/g, "").replace(/^0+/, "");
  if (d.length === 10 || d.length === 11) d = `55${d}`;
  // Celular brasileiro antigo, sem o nono dígito (o WhatsApp ainda manda assim em alguns DDDs).
  if (d.length === 12 && d.startsWith("55") && /[6-9]/.test(d[4]!)) d = `${d.slice(0, 4)}9${d.slice(4)}`;
  return d.length >= 11 && d.length <= 15 ? d : null;
}

const PEDIDO_DE_SAIDA =
  /^(parar?|pare|sair|stop|descadastrar|remover|me remov[ae]|n[aã]o quero (mais )?receber( mensage(m|ns))?|n[aã]o me mand[ae] mais (nada|mensage(m|ns)))[\s.!]*$/i;

export function pediuParaSair(texto: string): boolean {
  return PEDIDO_DE_SAIDA.test(texto.trim());
}

export interface MensagemRecebida {
  tenantId: string;
  telefone: string;
  nome: string;
  texto: string;
  externalId: string;
  recebidaEm: string;
  origem: string;
}

/** Um contato por telefone em cada cliente, com a conversa inteira. */
export function registrarMensagemRecebida(db: DatabaseSync, m: MensagemRecebida): { leadId: string; novo: boolean; repetida: boolean } {
  const telefone = normalizarTelefone(m.telefone);
  if (!telefone) throw new Error("Telefone inválido na mensagem recebida.");
  const ja = db.prepare("SELECT lead_id FROM messages WHERE external_id = ?").get(m.externalId) as { lead_id: string } | undefined;
  if (ja) return { leadId: ja.lead_id, novo: false, repetida: true };

  const atual = db.prepare("SELECT id, status, ultima_msg_cliente_em FROM leads WHERE tenant_id = ? AND telefone = ?").get(m.tenantId, telefone) as
    | { id: string; status: string; ultima_msg_cliente_em: string }
    | undefined;
  const agora = new Date().toISOString();
  const sair = pediuParaSair(m.texto) ? 1 : 0;
  let leadId = atual?.id;
  if (!atual) {
    leadId = novoId("lead");
    db.prepare(
      `INSERT INTO leads (id, tenant_id, nome, origem, bairro, servico_interesse, status, qualificado, primeira_resposta_min, ultima_msg_cliente_em,
        resumo, proximo_passo, responsavel, valor_estimado_brl, assumido_por_humano, origem_dado, telefone, opt_out, criado_em)
       VALUES (?, ?, ?, ?, 'A confirmar', ?, 'novo', 0, 0, ?, ?, 'Responder em até 5 min', 'A definir', 0, 0, ?, ?, ?, ?)`
    ).run(leadId, m.tenantId, m.nome.slice(0, 120), m.origem, m.texto.slice(0, 80), m.recebidaEm, m.texto.slice(0, 200), origemAtual(), telefone, sair, agora);
  } else {
    const ultima = m.recebidaEm > atual.ultima_msg_cliente_em ? m.recebidaEm : atual.ultima_msg_cliente_em;
    // Quem já comprou ou desistiu e volta a chamar é atendimento novo, na mesma conversa.
    const reabrir = atual.status === "fechado" || atual.status === "perdido";
    db.prepare(
      `UPDATE leads SET ultima_msg_cliente_em = ?, opt_out = CASE WHEN ? = 1 THEN 1 ELSE opt_out END,
        status = CASE WHEN ? = 1 THEN 'novo' ELSE status END,
        assumido_por_humano = CASE WHEN ? = 1 THEN 0 ELSE assumido_por_humano END,
        proximo_passo = CASE WHEN ? = 1 THEN 'Voltou a chamar. Responder em até 5 min' ELSE proximo_passo END WHERE id = ?`
    ).run(ultima, sair, reabrir ? 1 : 0, reabrir ? 1 : 0, reabrir ? 1 : 0, atual.id);
  }
  db.prepare(
    "INSERT INTO messages (id, lead_id, tenant_id, autor, texto, hora, external_id, criado_em, envio) VALUES (?, ?, ?, 'cliente', ?, ?, ?, ?, 'recebida')"
  ).run(novoId("msg"), leadId!, m.tenantId, m.texto, horaSP(new Date(m.recebidaEm)), m.externalId, m.recebidaEm);
  registrarEvento(db, "cliente.respondeu", m.tenantId, { leadId, novo: !atual, texto: m.texto.slice(0, 1000), optOut: Boolean(sair) });
  return { leadId: leadId!, novo: !atual, repetida: false };
}

export function janela24hAberta(ultimaMsgCliente: string, agora = Date.now()): boolean {
  const passou = agora - new Date(ultimaMsgCliente).getTime();
  return passou >= -5 * 60_000 && passou <= 86_400_000;
}

type RespostaLead =
  | { erro: string; status: number }
  | { ok: true; envio: "enviada" | "registrada" | "falhou"; aviso: string | null };

/** Resposta de uma pessoa. Só fica como "enviada" quando o WhatsApp confirma. */
export async function responderLead(user: UserAccount, leadId: string, texto: string, deIa = false): Promise<RespostaLead> {
  const db = getDb();
  const lead = db.prepare("SELECT tenant_id, telefone, opt_out, ultima_msg_cliente_em, primeira_resposta_min, criado_em FROM leads WHERE id = ?").get(leadId) as
    | { tenant_id: string; telefone: string | null; opt_out: number; ultima_msg_cliente_em: string; primeira_resposta_min: number; criado_em: string | null }
    | undefined;
  if (!lead) return { erro: "Contato não encontrado.", status: 404 };
  if (!canAccessTenant(user, lead.tenant_id)) return { erro: "Acesso negado a conversa de outra empresa.", status: 403 };
  if (lead.opt_out) return { erro: "Esta pessoa pediu para não receber mais mensagens.", status: 409 };
  if (!janela24hAberta(lead.ultima_msg_cliente_em)) {
    return { erro: "Passaram 24 horas da última mensagem do cliente. O WhatsApp só aceita modelo aprovado agora.", status: 409 };
  }
  const id = novoId("msg");
  const agora = new Date();
  runInTransaction((tx) => {
    tx.prepare("INSERT INTO messages (id, lead_id, tenant_id, autor, texto, hora, external_id, criado_em, envio) VALUES (?, ?, ?, ?, ?, ?, NULL, ?, 'enviando')").run(
      id, leadId, lead.tenant_id, deIa ? "agente" : "humano", texto, horaSP(agora), agora.toISOString()
    );
    // Só uma pessoa assume a conversa. Resposta automática não tira o contato da fila.
    if (user.role !== "sistema") tx.prepare("UPDATE leads SET assumido_por_humano = 1, responsavel = ? WHERE id = ?").run(user.nome, leadId);
  });
  const canal = db.prepare("SELECT conta_externa FROM canais_tenant WHERE provider = 'whatsapp' AND tenant_id = ? LIMIT 1").get(lead.tenant_id) as { conta_externa: string } | undefined;
  const r = await enviarTexto(canal?.conta_externa ?? null, lead.telefone, texto);
  runInTransaction((tx) => {
    tx.prepare("UPDATE messages SET envio = ?, external_id = ? WHERE id = ?").run(r.estado, r.estado === "enviada" ? r.externalId : null, id);
    if (r.estado !== "falhou" && !lead.primeira_resposta_min && lead.criado_em) {
      const min = Math.max(0.1, Math.round(((agora.getTime() - new Date(lead.criado_em).getTime()) / 60_000) * 10) / 10);
      tx.prepare("UPDATE leads SET primeira_resposta_min = ? WHERE id = ?").run(min, leadId);
    }
  });
  logAudit({
    tenantId: lead.tenant_id, autorId: user.id, autorNome: user.nome, autorRole: user.role,
    acao: `mensagem_${r.estado}`, entidade: "message", entidadeId: id, motivo: r.estado === "enviada" ? "Resposta entregue ao WhatsApp" : r.motivo,
  });
  return { ok: true, envio: r.estado, aviso: r.estado === "enviada" ? null : r.motivo };
}

export function horaSP(d: Date): string {
  return d.toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit", timeZone: "America/Sao_Paulo" });
}

export function minutosDoDiaSP(d = new Date()): number {
  const [h, m] = horaSP(d).split(":").map(Number);
  return h! * 60 + m!;
}
