import type { UserAccount } from "../shared/types.ts";
import { consumirAprovacao, ErroAprovacao, pedirAprovacao } from "./aprovacoes.ts";
import { canAccessTenant } from "./auth.ts";
import { getDb, logAudit, runInTransaction } from "./db.ts";
import { registrarEvento } from "./saida.ts";
import { runDiagnosticoSite } from "./scripts-pool.ts";

interface Pagina {
  id: string;
  tenant_id: string;
  titulo: string;
  url: string;
  status: string;
}

function pagina(user: UserAccount, id: string): Pagina {
  const p = getDb().prepare("SELECT id, tenant_id, titulo, url, status FROM site_pages WHERE id = ?").get(id) as unknown as Pagina | undefined;
  if (!p) throw new ErroAprovacao(404, "Página não encontrada.");
  if (!canAccessTenant(user, p.tenant_id)) throw new ErroAprovacao(403, "Acesso negado a outra empresa.");
  return p;
}

/** O sim do cliente vale para este endereço. Trocar o endereço pede outro sim. */
const recurso = (id: string, url: string) => `site:${id}:${url}`;

export function pedirPublicacaoDaPagina(user: UserAccount, id: string, url: string): void {
  const p = pagina(user, id);
  if (new URL(url).protocol !== "https:") throw new ErroAprovacao(400, "O endereço precisa começar com https.");
  if (p.status === "no_ar" && p.url === url) throw new ErroAprovacao(409, "Esta página já está no ar.");
  runInTransaction((db) => {
    db.prepare("UPDATE site_pages SET url = ?, status = 'pronta_publicar' WHERE id = ?").run(url, id);
    pedirAprovacao(db, {
      tenantId: p.tenant_id, escopo: "cliente", tipo: "publicar", titulo: `Colocar a página no ar: ${p.titulo}`,
      detalhe: "Depois do seu sim, a Nyroh publica e confere se abriu.", previewExato: url, canal: "Site",
      valorCentavos: null, recurso: recurso(id, url), recomendacao: "Abra o endereço de prévia e confira telefone, preço e fotos.",
    });
  });
}

/** Só vira "no ar" com o sim do cliente e com a página abrindo de verdade. */
export async function marcarPaginaNoAr(user: UserAccount, id: string, conferir = runDiagnosticoSite): Promise<void> {
  const p = pagina(user, id);
  if (p.status === "no_ar") throw new ErroAprovacao(409, "Esta página já está no ar.");
  const alvo = { tenantId: p.tenant_id, escopo: "cliente" as const, tipo: "publicar" as const, recurso: recurso(id, p.url), valorCentavos: null, ref: `site:${id}` };
  const temSim = getDb()
    .prepare("SELECT 1 FROM approvals WHERE tenant_id = ? AND escopo = 'cliente' AND tipo = 'publicar' AND recurso = ? AND status = 'aprovado' AND consumida_em IS NULL")
    .get(p.tenant_id, alvo.recurso);
  if (!temSim) throw new ErroAprovacao(403, "Falta o sim do cliente para publicar neste endereço.");
  const c = await conferir(p.url);
  if (!c.ok || Number(c.statusHttp) < 200 || Number(c.statusHttp) > 299) {
    throw new ErroAprovacao(409, `A página ainda não abre neste endereço (${String(c.erro || c.statusHttp)}). Ela não foi marcada como no ar.`);
  }
  runInTransaction((db) => {
    consumirAprovacao(db, alvo);
    db.prepare("UPDATE site_pages SET status = 'no_ar', ssl_ok = ?, seo_ok = ?, geo_schema_ok = ?, ultima_checagem_em = ? WHERE id = ?").run(
      c.ssl ? 1 : 0, c.hasMetaDesc && c.title ? 1 : 0, c.hasJsonLd ? 1 : 0, new Date().toISOString(), id
    );
    registrarEvento(db, "site.publicado", p.tenant_id, { paginaId: id, url: p.url });
  });
  logAudit({
    tenantId: p.tenant_id, autorId: user.id, autorNome: user.nome, autorRole: user.role, acao: "site_publicado",
    entidade: "site_page", entidadeId: id, depois: { url: p.url, statusHttp: c.statusHttp }, motivo: "Página conferida no ar",
  });
}
