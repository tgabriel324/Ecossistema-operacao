import type { ClientBrain, CampaignItem, MarginReport, Tenant } from "../shared/types.ts";
import { minutosDoDiaSP } from "./atendimento.ts";

const BLOCKED_HOSTS = new Set(["localhost", "127.0.0.1", "0.0.0.0", "::1", "169.254.169.254", "metadata.google.internal"]);

function isPrivateIpOrHost(hostname: string): boolean {
  const h = hostname.toLowerCase();
  if (BLOCKED_HOSTS.has(h) || h.endsWith(".local") || h.endsWith(".internal")) return true;
  const ipv4 = h.match(/^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})$/);
  if (!ipv4) return false;
  const [a, b] = [Number(ipv4[1]), Number(ipv4[2])];
  if (a === 10 || a === 127 || a === 0) return true;
  if (a === 169 && b === 254) return true;
  if (a === 172 && b >= 16 && b <= 31) return true;
  if (a === 192 && b === 168) return true;
  return false;
}

/** Script 1: diagnostico-site (0 token) — inspects real HTTP(S) page SEO/GEO/SSL/WhatsApp signals with SSRF guard */
export async function runDiagnosticoSite(rawUrl: string): Promise<Record<string, unknown>> {
  let parsed: URL;
  try {
    parsed = new URL(rawUrl.trim().startsWith("http") ? rawUrl.trim() : `https://${rawUrl.trim()}`);
  } catch {
    return { ok: false, erro: "URL invalida." };
  }
  if (!["http:", "https:"].includes(parsed.protocol)) {
    return { ok: false, erro: "Apenas http:// ou https:// permitidos." };
  }
  if (isPrivateIpOrHost(parsed.hostname)) {
    return { ok: false, erro: "Endereco interno ou privado bloqueado por seguranca." };
  }

  const started = Date.now();
  try {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 7000);
    const resp = await fetch(parsed.toString(), {
      method: "GET",
      redirect: "manual",
      signal: controller.signal,
      headers: { "User-Agent": "Nyroh-Diagnostic-Bot/1.0" },
    });
    clearTimeout(timer);
    const latencyMs = Date.now() - started;
    const html = await resp.text();
    const title = (html.match(/<title[^>]*>([^<]*)<\/title>/i)?.[1] || "").trim();
    const hasMetaDesc = /<meta[^>]+name=["']description["'][^>]*>/i.test(html);
    const hasViewport = /<meta[^>]+name=["']viewport["'][^>]*>/i.test(html);
    const hasOg = /<meta[^>]+property=["']og:title["'][^>]*>/i.test(html);
    const hasJsonLd = /<script[^>]+type=["']application\/ld\+json["'][^>]*>/i.test(html);
    const hasWhatsApp = /(wa\.me|api\.whatsapp\.com|whatsapp)/i.test(html);
    const hasSsl = parsed.protocol === "https:";
    const h1Count = (html.match(/<h1[\s>]/gi) || []).length;

    const problemas: string[] = [];
    if (!hasSsl) problemas.push("Sem HTTPS (SSL)");
    if (!title) problemas.push("Sem tag <title>");
    if (!hasMetaDesc) problemas.push("Sem meta description");
    if (!hasViewport) problemas.push("Sem meta viewport mobile");
    if (!hasOg) problemas.push("Sem OpenGraph para compartilhamento");
    if (!hasJsonLd) problemas.push("Sem Schema JSON-LD local (GEO)");
    if (!hasWhatsApp) problemas.push("Sem link direto para WhatsApp");
    if (h1Count === 0) problemas.push("Sem heading H1 principal");

    return {
      ok: true,
      url: parsed.toString(),
      statusHttp: resp.status,
      ssl: hasSsl,
      latenciaMs: latencyMs,
      title,
      hasMetaDesc,
      hasViewport,
      hasOg,
      hasJsonLd,
      hasWhatsApp,
      h1Count,
      problemas,
      aprovadoBasico: problemas.length <= 2,
    };
  } catch (err) {
    return {
      ok: false,
      url: parsed.toString(),
      erro: err instanceof Error ? err.message : "Falha ao consultar site",
      latenciaMs: Date.now() - started,
    };
  }
}

/** Script 2: vigia-trafego (0 token) — computes CPA/CPL/ROAS and detects spend fire / pixel down / fatigue */
export function runVigiaTrafego(campaigns: CampaignItem[]): Record<string, unknown> {
  const alertas: Array<{ campaignId: string; nome: string; nivel: "fogo" | "atencao"; motivo: string }> = [];
  let gastoTotal = 0;
  let receitaTotal = 0;
  let conversasTotal = 0;
  let vendasTotal = 0;

  for (const c of campaigns) {
    gastoTotal += c.gastoTotalBrl;
    receitaTotal += c.receitaBrl;
    conversasTotal += c.conversasQualificadas;
    vendasTotal += c.vendas;

    if (!c.pixelOk && c.status === "ativa") {
      alertas.push({ campaignId: c.id, nome: c.nome, nivel: "fogo", motivo: "Pixel/tracking fora do ar em campanha ativa." });
    }
    if (c.status === "ativa" && c.gastoTotalBrl >= 150 && c.conversasQualificadas <= 1) {
      alertas.push({ campaignId: c.id, nome: c.nome, nivel: "fogo", motivo: `Gastou R$ ${c.gastoTotalBrl} com apenas ${c.conversasQualificadas} conversa(s).` });
    }
    if (c.status === "ativa" && c.frequencia >= 3.2) {
      alertas.push({ campaignId: c.id, nome: c.nome, nivel: "atencao", motivo: `Fadiga detectada: frequencia ${c.frequencia.toFixed(1)}.` });
    }
    if (c.status === "pausada" && c.gastoTotalBrl >= 200 && c.vendas === 0) {
      alertas.push({ campaignId: c.id, nome: c.nome, nivel: "atencao", motivo: "Campanha pausada sem venda. Nao religar sem corrigir pagina e medicao." });
    }
  }

  const lucro = receitaTotal - gastoTotal;
  const cac = vendasTotal > 0 ? Math.round(gastoTotal / vendasTotal) : null;
  const cpl = conversasTotal > 0 ? Math.round(gastoTotal / conversasTotal) : null;
  const roas = gastoTotal > 0 ? Number((receitaTotal / gastoTotal).toFixed(2)) : 0;

  return {
    ok: true,
    gastoTotal,
    receitaTotal,
    lucro,
    conversasTotal,
    vendasTotal,
    cac,
    cpl,
    roas,
    fogoAtivo: alertas.some((a) => a.nivel === "fogo"),
    alertas,
  };
}

/** Script 3: calculadora-margem (0 token) — computes true margin per client including human hours & AI cost */
export function runCalculadoraMargem(
  tenant: Tenant,
  custoLlmBrl: number,
  custoScriptBrl: number,
  cobranca: MarginReport["cobranca"] = "mensal",
  receitaBrl = tenant.mensalidadeBrl
): MarginReport {
  const custoHumanoBrl = Number((tenant.horasHumanasMes * tenant.custoHoraHumanaBrl).toFixed(2));
  const llm = Number(custoLlmBrl.toFixed(2));
  const script = Number(custoScriptBrl.toFixed(4));
  const custoTotalBrl = Number((llm + script + tenant.infraBrl + custoHumanoBrl).toFixed(2));
  const margemBrl = Number((receitaBrl - custoTotalBrl).toFixed(2));
  const margemPct = receitaBrl > 0 ? Number(((margemBrl / receitaBrl) * 100).toFixed(1)) : 0;
  const status: MarginReport["status"] =
    margemBrl < 0 ? "prejuizo" : margemPct < 35 ? "atencao" : "saudavel";

  return {
    tenantId: tenant.id,
    nome: tenant.nome,
    plano: tenant.plano,
    mensalidadeBrl: tenant.mensalidadeBrl,
    custoLlmBrl: llm,
    custoScriptBrl: script,
    infraBrl: tenant.infraBrl,
    horasHumanas: tenant.horasHumanasMes,
    custoHumanoBrl,
    custoTotalBrl,
    margemBrl,
    margemPct,
    cobranca,
    receitaBrl,
    status,
  };
}

/** Script 4: validador-schema-geo (0 token) — builds and validates LocalBusiness + Service + FAQPage JSON-LD */
export function runValidadorSchemaGeo(tenant: Tenant, brain: ClientBrain): Record<string, unknown> {
  const jsonLd = {
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": "LocalBusiness",
        name: tenant.nome,
        areaServed: brain.cidadesBairros.length ? brain.cidadesBairros : [tenant.cidade],
        url: tenant.siteUrl,
        telephone: tenant.whatsappDisplay,
        priceRange: brain.faixaPreco,
        openingHours: brain.horarios,
      },
      ...brain.servicos.slice(0, 4).map((servico) => ({
        "@type": "Service",
        name: servico,
        provider: { "@type": "LocalBusiness", name: tenant.nome },
        areaServed: tenant.cidade,
      })),
      {
        "@type": "FAQPage",
        mainEntity: brain.faqs.slice(0, 6).map((f) => ({
          "@type": "Question",
          name: f.pergunta,
          acceptedAnswer: { "@type": "Answer", text: f.resposta },
        })),
      },
    ],
  };

  const erros: string[] = [];
  if (!tenant.nome) erros.push("Nome da empresa ausente");
  if (!brain.servicos.length) erros.push("Nenhum servico no Cerebro do Cliente");
  if (!brain.cidadesBairros.length) erros.push("Regiao atendida vazia");
  if (!brain.faqs.length) erros.push("Sem FAQ estruturada para GEO");

  return {
    ok: erros.length === 0,
    erros,
    blocos: jsonLd["@graph"].length,
    jsonLd,
    codigoHtml: `<script type="application/ld+json">\n${JSON.stringify(jsonLd, null, 2)}\n</script>`,
  };
}

/** Script 5: dedup-fila (0 token) — checks WhatsApp 24h window, 20h30 quiet-hours rule & dedup key */
export function runDedupFila(params: {
  dedupKey: string;
  chavesExistentes: string[];
  ultimaMsgClienteIso?: string;
  horaLocalSP?: number;
  minutoLocalSP?: number;
}): Record<string, unknown> {
  const duplicado = params.chavesExistentes.includes(params.dedupKey);
  let dentroJanela24h = true;
  if (params.ultimaMsgClienteIso) {
    const diffMs = Date.now() - new Date(params.ultimaMsgClienteIso).getTime();
    dentroJanela24h = diffMs <= 24 * 60 * 60 * 1000 && diffMs >= 0;
  }
  // Sempre a hora de São Paulo, mesmo com o servidor em outro fuso.
  const agora = minutosDoDiaSP();
  const h = params.horaLocalSP ?? Math.floor(agora / 60);
  const m = params.minutoLocalSP ?? agora % 60;
  const apos20h30 = h > 20 || (h === 20 && m >= 30);

  return {
    ok: !duplicado && dentroJanela24h && !apos20h30,
    duplicado,
    dentroJanela24h,
    apos20h30,
    podeEnviarDisparo: !duplicado && dentroJanela24h && !apos20h30,
    motivo: duplicado
      ? "Evento duplicado ignorado."
      : !dentroJanela24h
        ? "Fora da janela de 24h do WhatsApp (use template aprovado)."
        : apos20h30
          ? "Apos 20h30: disparo adiado para o proximo dia util."
          : "Liberado para fila.",
  };
}

/** Script 6: auditor-qualidade-guardiao (0 token) — validates deliverables against Client Brain guardrails */
/** Vale para peça, site e conversa. */
export function promessasProibidas(texto: string, brain: ClientBrain): string[] {
  const lower = texto.toLowerCase();
  const avisos: string[] = [];
  for (const proibida of brain.nuncaPrometer) {
    const chave = proibida.toLowerCase().trim();
    if (chave.length >= 6 && lower.includes(chave.slice(0, Math.min(chave.length, 24)))) {
      avisos.push(`Possível promessa proibida pela ficha: "${proibida}"`);
    }
  }
  if (/resultado\s+garantido|lucro\s+garantido|100%\s+garantido/i.test(texto)) {
    avisos.push("Promessa absoluta detectada ('garantido'). Revisar com prova real.");
  }
  return avisos;
}

export function runAuditorGuardiao(texto: string, brain: ClientBrain): Record<string, unknown> {
  const avisos = promessasProibidas(texto, brain);

  if (!/(whatsapp|orcamento|orçamento|agend|consult|contato)/i.test(texto)) {
    avisos.push("Falta chamada clara para acao (WhatsApp / orcamento / agenda).");
  }
  if (texto.trim().length < 40) {
    avisos.push("Texto curto demais para entrega profissional.");
  }

  return {
    ok: avisos.length === 0,
    aprovado: avisos.length === 0,
    avisos,
    regrasChecadas: brain.nuncaPrometer.length + 3,
  };
}
