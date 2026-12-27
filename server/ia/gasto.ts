import { novoId } from "../config.ts";
import { getDb } from "../db.ts";
import { emReais, ErroIa, type Uso } from "./provedores.ts";

/** Quanto a IA já custou para este cliente no mês, e quanto pode custar. */
export function gastoDoMes(tenantId: string): { gastoBrl: number; limiteBrl: number } {
  const mes = new Date().toISOString().slice(0, 7);
  const db = getDb();
  const g = db.prepare("SELECT COALESCE(SUM(custo_brl), 0) AS v FROM cost_ledger WHERE tenant_id = ? AND tipo = 'llm' AND substr(criado_em, 1, 7) = ?").get(tenantId, mes) as { v: number };
  const t = db.prepare("SELECT ia_limite_brl_mes AS v FROM tenants WHERE id = ?").get(tenantId) as { v: number } | undefined;
  return { gastoBrl: Number(g.v), limiteBrl: Number(t?.v ?? 0) };
}

export function exigirSaldo(tenantId: string): void {
  const { gastoBrl, limiteBrl } = gastoDoMes(tenantId);
  if (gastoBrl >= limiteBrl) throw new ErroIa(`O limite de IA deste cliente no mês (R$ ${limiteBrl.toFixed(2).replace(".", ",")}) acabou. A equipe responde.`);
}

export function lancarGasto(tenantId: string, acao: string, uso: Uso): number {
  const custo = emReais(uso.custoUsd);
  if (custo > 0) {
    getDb()
      .prepare("INSERT INTO cost_ledger (id, tenant_id, tipo, acao, custo_brl, tokens, horas, criado_em) VALUES (?, ?, 'llm', ?, ?, ?, 0, ?)")
      .run(novoId("cst"), tenantId, acao, custo, uso.entrada + uso.saida + uso.cacheLido + uso.cacheGravado, new Date().toISOString());
  }
  return custo;
}
