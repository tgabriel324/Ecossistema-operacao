import type { DatabaseSync } from "node:sqlite";
import { MOTIVOS_PERDA, MOTIVOS_VENDA } from "../shared/motivos.ts";
import type { RegraDeNicho, RelatorioMensal } from "../shared/types.ts";
import { novoId } from "./config.ts";
import { getDb, listTenants } from "./db.ts";

/** Mês no horário de Brasília. */
export function competenciaDe(d = new Date()): string {
  return new Date(d.getTime() - 3 * 3_600_000).toISOString().slice(0, 7);
}
export function mesAnterior(competencia: string): string {
  const [a, m] = competencia.split("-").map(Number);
  return m === 1 ? `${a! - 1}-12` : `${a}-${String(m! - 1).padStart(2, "0")}`;
}
const mes = (coluna: string) => `substr(datetime(${coluna}, '-3 hours'), 1, 7) = ?`;
const NASCEU = "COALESCE(criado_em, ultima_msg_cliente_em)";

/** Só soma o que está registrado. O que não existe fica zero ou nulo, nunca estimado. */
export function resumoDoMes(tenantId: string, competencia: string): RelatorioMensal {
  const db = getDb();
  const um = (sql: string) => db.prepare(sql).get(tenantId, competencia) as Record<string, number | null>;
  const varios = <T>(sql: string) => db.prepare(sql).all(tenantId, competencia) as T[];
  const contatos = um(`SELECT COUNT(*) n, AVG(CASE WHEN primeira_resposta_min > 0 THEN primeira_resposta_min END) resp FROM leads WHERE tenant_id = ? AND ${mes(NASCEU)}`);
  const orc = um(`SELECT COUNT(*) n, COALESCE(SUM(valor_brl), 0) v FROM quotes WHERE tenant_id = ? AND ${mes("criado_em")}`);
  const ven = um(`SELECT COUNT(*) n, COALESCE(SUM(valor_fechado_brl), 0) v FROM sales WHERE tenant_id = ? AND ${mes("fechado_em")}`);
  const per = um(`SELECT COUNT(*) n FROM losses WHERE tenant_id = ? AND ${mes("criado_em")}`);
  const gasto = varios<{ canal: string; anuncio_id: string; nome: string; gasto_brl: number }>("SELECT canal, anuncio_id, nome, gasto_brl FROM gasto_anuncio WHERE tenant_id = ? AND competencia = ?");

  const origens = new Map<string, RelatorioMensal["origens"][number]>();
  const origem = (o: string) => {
    const g = gasto.find((x) => o === `Anúncio ${x.anuncio_id}`);
    const nome = g ? `Anúncio: ${g.nome}` : o;
    if (!origens.has(nome)) origens.set(nome, { origem: nome, contatos: 0, vendas: 0, valorBrl: 0, gastoBrl: g ? Number(g.gasto_brl) : null });
    return origens.get(nome)!;
  };
  for (const g of gasto) if (g.canal === "meta_ads") origem(`Anúncio ${g.anuncio_id}`);
  for (const r of varios<{ origem: string; n: number }>(`SELECT origem, COUNT(*) n FROM leads WHERE tenant_id = ? AND ${mes(NASCEU)} GROUP BY origem`)) origem(r.origem).contatos = Number(r.n);
  for (const r of varios<{ o: string; n: number; v: number }>(`SELECT origem_atribuida o, COUNT(*) n, SUM(valor_fechado_brl) v FROM sales WHERE tenant_id = ? AND ${mes("fechado_em")} GROUP BY o`)) {
    const x = origem(r.o);
    x.vendas = Number(r.n);
    x.valorBrl = Number(r.v);
  }
  const motivos = (tabela: string, data: string) =>
    varios<{ motivo: string; vezes: number }>(`SELECT motivo, COUNT(*) vezes FROM ${tabela} WHERE tenant_id = ? AND ${mes(data)} AND COALESCE(motivo, '') <> '' GROUP BY motivo ORDER BY vezes DESC LIMIT 5`).map((m) => ({ motivo: m.motivo, vezes: Number(m.vezes) }));

  return {
    competencia,
    contatos: Number(contatos.n),
    respostaMediaMin: contatos.resp === null ? null : Math.round(Number(contatos.resp) * 10) / 10,
    orcamentos: Number(orc.n),
    valorOrcadoBrl: Number(orc.v),
    vendas: Number(ven.n),
    valorVendidoBrl: Number(ven.v),
    perdas: Number(per.n),
    gastoAnunciosBrl: gasto.length ? gasto.reduce((s, g) => s + Number(g.gasto_brl), 0) : null,
    origens: [...origens.values()].sort((a, b) => b.valorBrl - a.valorBrl || b.contatos - a.contatos).slice(0, 12),
    motivosVenda: motivos("sales", "fechado_em"),
    motivosPerda: motivos("losses", "criado_em"),
  };
}

export function relatoriosFechados(tenantId: string): RelatorioMensal[] {
  return (getDb().prepare("SELECT payload_json FROM relatorios_mensais WHERE tenant_id = ? ORDER BY competencia DESC LIMIT 12").all(tenantId) as Array<{ payload_json: string }>).map(
    (r) => JSON.parse(r.payload_json) as RelatorioMensal
  );
}

/** Fecha o mês que passou, uma vez por cliente, e avisa. Rodar de novo não muda o que já fechou. */
export function fecharMesPassado(agora = new Date()): number {
  const db = getDb();
  const competencia = mesAnterior(competenciaDe(agora));
  let novos = 0;
  for (const t of listTenants()) {
    if (competenciaDe(new Date(t.criadoEm)) > competencia) continue;
    if (db.prepare("SELECT 1 FROM relatorios_mensais WHERE tenant_id = ? AND competencia = ?").get(t.id, competencia)) continue;
    const r = resumoDoMes(t.id, competencia);
    db.prepare("INSERT OR IGNORE INTO relatorios_mensais (tenant_id, competencia, payload_json, criado_em) VALUES (?, ?, ?, ?)").run(t.id, competencia, JSON.stringify(r), agora.toISOString());
    db.prepare("INSERT INTO notifications (id, tenant_id, para_role, titulo, texto, lida, criado_em) VALUES (?, ?, 'cliente', ?, ?, 0, ?)").run(
      novoId("ntf"), t.id, "Resultado do mês pronto",
      `${r.contatos} contatos, ${r.orcamentos} orçamentos e ${r.vendas} vendas no mês ${competencia.slice(5)}/${competencia.slice(0, 4)}. Veja em Resultado.`, agora.toISOString()
    );
    novos += 1;
  }
  return novos;
}

// ---- O que se repete vira regra do nicho, com prova e com o sim do Thomas ----
/** Vezes e empresas diferentes para um motivo deixar de ser acaso de um cliente só. */
const MINIMO = { vezes: 5, empresas: 2 };

export function procurarRepeticoes(db: DatabaseSync = getDb()): number {
  let novas = 0;
  for (const [tipo, tabela, lista] of [["perda", "losses", MOTIVOS_PERDA], ["venda", "sales", MOTIVOS_VENDA]] as const) {
    const aceitos = lista.filter((m) => m !== "Outro");
    const linhas = db
      .prepare(
        `SELECT t.nicho, x.motivo, COUNT(*) vezes, COUNT(DISTINCT x.tenant_id) empresas,
          (SELECT COUNT(*) FROM ${tabela} y JOIN tenants u ON u.id = y.tenant_id WHERE u.nicho = t.nicho AND y.origem = x.origem) total
         FROM ${tabela} x JOIN tenants t ON t.id = x.tenant_id WHERE x.motivo IN (${aceitos.map(() => "?").join(",")})
         GROUP BY t.nicho, x.motivo, x.origem HAVING vezes >= ? AND empresas >= ?`
      )
      .all(...aceitos, MINIMO.vezes, MINIMO.empresas) as Array<{ nicho: string; motivo: string; vezes: number; empresas: number; total: number }>;
    for (const l of linhas) {
      const prova = `${l.vezes} de ${l.total} ${tipo === "perda" ? "perdas" : "vendas"} do nicho, em ${l.empresas} empresas diferentes`;
      const r = db
        .prepare(
          `INSERT INTO regras_nicho (id, nicho, tipo, motivo, prova, estado, criado_em) VALUES (?, ?, ?, ?, ?, 'pendente', ?)
           ON CONFLICT(nicho, tipo, motivo) DO UPDATE SET prova = excluded.prova WHERE estado = 'pendente'`
        )
        .run(novoId("rgn"), l.nicho, tipo, l.motivo, prova, new Date().toISOString());
      novas += Number(r.changes);
    }
  }
  return novas;
}

export function listarRegrasDeNicho(nicho?: string): RegraDeNicho[] {
  const rows = getDb().prepare("SELECT * FROM regras_nicho WHERE (? IS NULL OR nicho = ?) ORDER BY estado = 'pendente' DESC, criado_em DESC").all(nicho ?? null, nicho ?? null) as Array<Record<string, string | null>>;
  return rows.map((r) => ({ id: r.id!, nicho: r.nicho!, tipo: r.tipo as "venda" | "perda", motivo: r.motivo!, prova: r.prova!, regra: r.regra ?? null, estado: r.estado as RegraDeNicho["estado"] }));
}
