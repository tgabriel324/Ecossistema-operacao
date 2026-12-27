/**
 * Quanto cada anúncio gastou no mês, lido da Meta e do Google. Só leitura: aqui não existe função que crie, mude ou ligue anúncio.
 * Nasce desligado: ANUNCIOS_LEITURA=ligado, as chaves, e a conta de anúncio ligada ao cliente no cockpit.
 */
import { getDb, getEnvMode, runInTransaction } from "../db.ts";
import { competenciaDe } from "../relatorio.ts";

type Canal = "meta_ads" | "google_ads";
interface Linha {
  id: string;
  nome: string;
  gastoBrl: number;
}
type Buscar = (url: string, init: RequestInit) => Promise<Response>;
const env = (n: string) => process.env[n]?.trim() || "";

export function leituraLigada(canal: Canal): boolean {
  if (getEnvMode() !== "production" || env("ANUNCIOS_LEITURA") !== "ligado") return false;
  return canal === "meta_ads"
    ? Boolean(env("META_ACCESS_TOKEN"))
    : ["GOOGLE_ADS_DEVELOPER_TOKEN", "GOOGLE_ADS_REFRESH_TOKEN", "GOOGLE_ADS_CLIENT_ID", "GOOGLE_ADS_CLIENT_SECRET", "GOOGLE_ADS_VERSAO"].every((v) => env(v));
}

async function pedir(buscar: Buscar, url: string, init: RequestInit): Promise<any> {
  const r = await buscar(url, { ...init, signal: AbortSignal.timeout(30_000) });
  if (!r.ok) throw new Error(`A leitura de anúncios respondeu com erro ${r.status}.`);
  return r.json();
}
const emReal = (moeda: unknown) => {
  if (moeda !== "BRL") throw new Error(`A conta de anúncio está em ${String(moeda)}. Só somamos contas em real.`);
};

export async function lerMeta(conta: string, desde: string, ate: string, buscar: Buscar = fetch): Promise<Linha[]> {
  const raiz = "https://graph.facebook.com/";
  const q = new URLSearchParams({ level: "ad", fields: "ad_id,ad_name,spend,account_currency", time_range: JSON.stringify({ since: desde, until: ate }), limit: "200" });
  let url: string | undefined = `${raiz}${env("META_API_VERSAO") || "v24.0"}/act_${conta}/insights?${q}`;
  const linhas: Linha[] = [];
  for (let pagina = 0; url && pagina < 50; pagina++) {
    const j = await pedir(buscar, url, { headers: { authorization: `Bearer ${env("META_ACCESS_TOKEN")}` } });
    for (const x of j.data ?? []) {
      emReal(x.account_currency);
      linhas.push({ id: String(x.ad_id), nome: String(x.ad_name), gastoBrl: Number(x.spend) });
    }
    url = typeof j.paging?.next === "string" && j.paging.next.startsWith(raiz) ? j.paging.next : undefined;
  }
  return linhas;
}

export async function lerGoogle(conta: string, desde: string, ate: string, buscar: Buscar = fetch): Promise<Linha[]> {
  const t = await pedir(buscar, "https://oauth2.googleapis.com/token", {
    method: "POST",
    body: new URLSearchParams({ grant_type: "refresh_token", refresh_token: env("GOOGLE_ADS_REFRESH_TOKEN"), client_id: env("GOOGLE_ADS_CLIENT_ID"), client_secret: env("GOOGLE_ADS_CLIENT_SECRET") }),
  });
  const j = await pedir(buscar, `https://googleads.googleapis.com/${env("GOOGLE_ADS_VERSAO")}/customers/${conta}/googleAds:searchStream`, {
    method: "POST",
    headers: {
      authorization: `Bearer ${t.access_token}`, "developer-token": env("GOOGLE_ADS_DEVELOPER_TOKEN"), "content-type": "application/json",
      ...(env("GOOGLE_ADS_CONTA_MAE") ? { "login-customer-id": env("GOOGLE_ADS_CONTA_MAE") } : {}),
    },
    body: JSON.stringify({ query: `SELECT campaign.id, campaign.name, metrics.cost_micros, customer.currency_code FROM campaign WHERE segments.date BETWEEN '${desde}' AND '${ate}'` }),
  });
  return (Array.isArray(j) ? j : [j]).flatMap((b: any) => b.results ?? []).map((x: any) => {
    emReal(x.customer?.currencyCode);
    return { id: String(x.campaign.id), nome: String(x.campaign.name), gastoBrl: Number(x.metrics?.costMicros ?? 0) / 1_000_000 };
  });
}

const ultima = new Map<Canal, { em: string; erro: string | null }>();
export const ultimaLeitura = (provider: string) => ultima.get(provider as Canal) ?? null;

/** Uma vez por hora, no máximo. A falha de uma conta não derruba as outras. */
export async function atualizarGastos(buscar: Buscar = fetch, agora = new Date()): Promise<number> {
  const db = getDb();
  let lidas = 0;
  for (const canal of ["meta_ads", "google_ads"] as const) {
    if (!leituraLigada(canal)) continue;
    const antes = ultima.get(canal);
    if (antes && agora.getTime() - new Date(antes.em).getTime() < 3_600_000) continue;
    let erro: string | null = null;
    ultima.set(canal, { em: agora.toISOString(), erro });
    const competencia = competenciaDe(agora);
    const hoje = new Date(agora.getTime() - 3 * 3_600_000).toISOString().slice(0, 10);
    for (const c of db.prepare("SELECT conta_externa, tenant_id FROM canais_tenant WHERE provider = ?").all(canal) as Array<{ conta_externa: string; tenant_id: string }>) {
      try {
        const linhas = await (canal === "meta_ads" ? lerMeta : lerGoogle)(c.conta_externa, `${competencia}-01`, hoje, buscar);
        runInTransaction((tx) => {
          const grava = tx.prepare(
            `INSERT INTO gasto_anuncio (tenant_id, canal, anuncio_id, competencia, nome, gasto_brl, atualizado_em) VALUES (?, ?, ?, ?, ?, ?, ?)
             ON CONFLICT(tenant_id, canal, anuncio_id, competencia) DO UPDATE SET nome = excluded.nome, gasto_brl = excluded.gasto_brl, atualizado_em = excluded.atualizado_em`
          );
          for (const l of linhas) if (Number.isFinite(l.gastoBrl)) grava.run(c.tenant_id, canal, l.id, competencia, l.nome.slice(0, 200), l.gastoBrl, agora.toISOString());
        });
        lidas += linhas.length;
      } catch (e) {
        erro = e instanceof Error ? e.message : String(e);
      }
    }
    ultima.set(canal, { em: agora.toISOString(), erro });
  }
  return lidas;
}
