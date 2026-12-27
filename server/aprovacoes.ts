import type { DatabaseSync } from "node:sqlite";
import type { ApprovalItem, UserAccount } from "../shared/types.ts";
import { canAccessTenant } from "./auth.ts";
import { novoId, origemAtual } from "./config.ts";
import { getDb, logAudit, runInTransaction } from "./db.ts";
import { registrarEvento } from "./saida.ts";
import { podeDecidirAprovacao, TIPOS_SO_THOMAS } from "./security.ts";

const VALIDADE_DIAS = 7;

export class ErroAprovacao extends Error {
  status: number;
  constructor(status: number, mensagem: string) {
    super(mensagem);
    this.status = status;
  }
}

export interface PedidoAprovacao {
  tenantId: string;
  escopo: "cliente" | "interno";
  tipo: ApprovalItem["tipo"];
  titulo: string;
  detalhe: string;
  previewExato: string;
  canal: string;
  /** Sempre em centavos. Obrigatório para gastar, desconto e mudar preço. */
  valorCentavos: number | null;
  /** O que exatamente recebe o efeito: campanha, orçamento, peça, conversa. */
  recurso: string;
  recomendacao: string;
  nucleoId?: string;
}

const COM_VALOR = new Set(["gastar", "desconto", "mudar_preco"]);

/** Pedido igual ainda pendente não vira outro: devolve o que já existe. */
export function pedirAprovacao(db: DatabaseSync, p: PedidoAprovacao): string {
  if (!p.recurso.trim()) throw new ErroAprovacao(400, "A aprovação precisa dizer o que será afetado.");
  if (COM_VALOR.has(p.tipo) && !(Number.isSafeInteger(p.valorCentavos) && p.valorCentavos! > 0)) {
    throw new ErroAprovacao(400, "A aprovação precisa de um valor exato, em centavos.");
  }
  const igual = db
    .prepare(
      "SELECT id FROM approvals WHERE tenant_id = ? AND escopo = ? AND tipo = ? AND recurso = ? AND valor_centavos IS ? AND status = 'pendente' AND (expira_em IS NULL OR expira_em > ?)"
    )
    .get(p.tenantId, p.escopo, p.tipo, p.recurso, p.valorCentavos, new Date().toISOString()) as { id: string } | undefined;
  if (igual) return igual.id;
  const id = novoId("apr");
  const n = db.prepare("SELECT COALESCE(MAX(numero), 0) + 1 AS n FROM approvals").get() as { n: number };
  const agora = new Date();
  db.prepare(
    `INSERT INTO approvals (id, numero, tenant_id, escopo, tipo, titulo, detalhe, preview_exato, canal, valor_brl, valor_centavos, recurso,
      recomendacao, status, criado_em, expira_em, nucleo_id, origem)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'pendente', ?, ?, ?, ?)`
  ).run(
    id, Number(n.n), p.tenantId, p.escopo, p.tipo, p.titulo, p.detalhe, p.previewExato, p.canal,
    p.valorCentavos === null ? null : p.valorCentavos / 100, p.valorCentavos, p.recurso, p.recomendacao,
    agora.toISOString(), new Date(agora.getTime() + VALIDADE_DIAS * 86_400_000).toISOString(), p.nucleoId ?? null, origemAtual()
  );
  return id;
}

export function decidirAprovacao(
  user: UserAccount,
  id: string,
  status: "aprovado" | "ajuste_pedido" | "recusado",
  comentario: string | null
): { precisaDoThomas: boolean } {
  const row = getDb().prepare("SELECT * FROM approvals WHERE id = ?").get(id) as Record<string, unknown> | undefined;
  if (!row) throw new ErroAprovacao(404, "Decisão não encontrada.");
  const tenantId = String(row.tenant_id);
  const escopo = String(row.escopo);
  const tipo = String(row.tipo) as ApprovalItem["tipo"];
  if (!canAccessTenant(user, tenantId)) throw new ErroAprovacao(403, "Você não pode decidir por outra empresa.");
  // O sim do cliente é do cliente: ninguém da Nyroh aprova no lugar dele.
  if (!podeDecidirAprovacao(user.role, escopo, tipo)) {
    throw new ErroAprovacao(403, escopo === "interno" && TIPOS_SO_THOMAS.has(tipo) ? "Esta decisão é só do Thomas." : "Seu papel não pode decidir isto.");
  }
  const agora = new Date().toISOString();
  if (row.expira_em && String(row.expira_em) <= agora) throw new ErroAprovacao(409, "Este pedido venceu. Peça uma nova aprovação.");

  let precisaDoThomas = false;
  runInTransaction((db) => {
    const r = db
      .prepare("UPDATE approvals SET status = ?, comentario = ?, decidido_por = ?, decidido_em = ? WHERE id = ? AND status = 'pendente'")
      .run(status, comentario, `${user.nome} (${user.role})`, agora, id);
    if (Number(r.changes) !== 1) throw new ErroAprovacao(409, "Isto já foi decidido e não pode ser mudado. Peça uma nova aprovação.");

    // Verba: o cliente concorda e o Thomas libera. Um não substitui o outro.
    if (status === "aprovado" && escopo === "cliente" && tipo === "gastar") {
      precisaDoThomas = true;
      pedirAprovacao(db, {
        tenantId,
        escopo: "interno",
        tipo: "gastar",
        titulo: String(row.titulo),
        detalhe: `${user.nome} concordou. ${String(row.detalhe)}`,
        previewExato: String(row.preview_exato),
        canal: String(row.canal),
        valorCentavos: centavosDe(row),
        recurso: String(row.recurso || `aprovacao:${id}`),
        recomendacao: String(row.recomendacao),
      });
    }
    registrarEvento(db, "aprovacao.decidida", tenantId, { aprovacaoId: id, nucleoId: row.nucleo_id ?? null, status, tipo, escopo });
  });
  logAudit({
    tenantId, autorId: user.id, autorNome: user.nome, autorRole: user.role,
    acao: `approval_${status}`, entidade: "approval", entidadeId: id,
    antes: { status: "pendente" }, depois: { status, comentario, valorCentavos: centavosDe(row), recurso: row.recurso ?? null },
    motivo: String(row.titulo),
  });
  return { precisaDoThomas };
}

function centavosDe(row: Record<string, unknown>): number | null {
  if (row.valor_centavos !== null && row.valor_centavos !== undefined) return Number(row.valor_centavos);
  return row.valor_brl === null || row.valor_brl === undefined ? null : Math.round(Number(row.valor_brl) * 100);
}

/**
 * Gasta uma aprovação. Precisa bater cliente, ação, recurso e valor, e só funciona uma vez.
 * Chame na mesma transação do efeito, com a referência do que foi feito.
 */
export function consumirAprovacao(
  db: DatabaseSync,
  alvo: { tenantId: string; escopo: "cliente" | "interno"; tipo: ApprovalItem["tipo"]; recurso: string; valorCentavos: number | null; ref: string }
): string {
  const agora = new Date().toISOString();
  const row = db
    .prepare(
      `SELECT id FROM approvals WHERE tenant_id = ? AND escopo = ? AND tipo = ? AND recurso = ? AND valor_centavos IS ?
       AND status = 'aprovado' AND consumida_em IS NULL AND (expira_em IS NULL OR expira_em > ?) ORDER BY decidido_em LIMIT 1`
    )
    .get(alvo.tenantId, alvo.escopo, alvo.tipo, alvo.recurso, alvo.valorCentavos, agora) as { id: string } | undefined;
  if (!row) throw new ErroAprovacao(403, "Falta uma aprovação válida para este cliente, este item e este valor.");
  const r = db
    .prepare("UPDATE approvals SET consumida_em = ?, consumida_ref = ? WHERE id = ? AND consumida_em IS NULL")
    .run(agora, alvo.ref, row.id);
  if (Number(r.changes) !== 1) throw new ErroAprovacao(409, "Esta aprovação já foi usada.");
  return row.id;
}
