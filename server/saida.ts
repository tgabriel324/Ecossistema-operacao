import type { DatabaseSync } from "node:sqlite";
import { novoId } from "./config.ts";

/** Eventos que a tela manda para o núcleo. Gravados junto com o fato, enviados depois. */
export type TipoEvento =
  | "cliente.fechou"
  | "cliente.onboarding_concluido"
  | "cliente.insatisfeito"
  | "cliente.respondeu"
  | "venda.registrada"
  | "perda.registrada"
  | "lead.qualificado"
  | "pagamento.confirmado"
  | "pagamento.venceu"
  | "site.publicado"
  | "entrega.para_auditar"
  | "criativo.aprovado"
  | "acesso.atualizado"
  | "aprovacao.decidida";

/** Chame dentro da mesma transação que gravou o fato: ou os dois ficam, ou nenhum. */
export function registrarEvento(db: DatabaseSync, tipo: TipoEvento, tenantId: string | null, payload: Record<string, unknown>): string {
  const id = novoId("ev");
  const agora = new Date().toISOString();
  db.prepare(
    "INSERT INTO eventos_saida (id, tipo, tenant_id, payload_json, status, tentativas, proxima_tentativa_em, criado_em) VALUES (?, ?, ?, ?, 'pendente', 0, ?, ?)"
  ).run(id, tipo, tenantId, JSON.stringify(payload), agora, agora);
  return id;
}
