// Validador da biblioteca por nicho, item 5 frente C. Node puro, sem dependencias.
// Reprova: item sem fonte, sem selo premissa/provado, sem data valida,
// premissa sem como_validar, provado sem evidencia, promessa garantida,
// secao obrigatoria faltante, conta de economia errada ou numero sem base,
// criativo de hipotese selado provado, travessao gigante.
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

export const SELOS = ["premissa", "provado"];
export const SECOES = [
  "estado", "icp", "oferta", "ocasiao", "canais", "criativos", "economia",
  "objecoes", "palavras_intencao", "palavras_curioso_negativas", "geo_bairros",
  "prova_necessaria", "agenda_capacidade", "regra_matar_escalar",
];

const semAcento = (s) => String(s).normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();

// Promessa garantida: padrao de promessa sem negacao logo antes na mesma frase.
const PADROES_PROMESSA = [
  /\bgarantid[oa]s?\b/,
  /\bgarantimos\b/,
  /\bgarantir\b/,
  /\bgarante\b/,
  /\bprimeiro lugar\b/,
  /\bvai (vender|lotar|encher|bombear)\b/,
  /\bcerteza de (venda|resultado|retorno|cliente)\b/,
  /\bretorno certo\b/,
  /\b100\s*%\s*(de\s*)?(venda|resultado|aprovacao|retorno)\b/,
  /\bsem risco\b/,
  /\blucro certo\b/,
];
const NEGACAO = /\b(sem|nao|nunca|jamais|proibido|proibida|nem|nenhum|nenhuma)\b/;

export function temPromessaGarantida(texto) {
  const t = semAcento(texto);
  for (const padrao of PADROES_PROMESSA) {
    let m;
    const re = new RegExp(padrao.source, "g");
    while ((m = re.exec(t)) !== null) {
      const antes = t.slice(Math.max(0, m.index - 60), m.index);
      const fraseAntes = antes.split(/[.;:]/).pop();
      if (!NEGACAO.test(fraseAntes)) return m[0];
    }
  }
  return null;
}

function dataValida(d, hoje) {
  if (typeof d !== "string" || !/^\d{4}-\d{2}-\d{2}$/.test(d)) return false;
  const dt = new Date(d + "T00:00:00Z");
  if (Number.isNaN(dt.getTime()) || dt.toISOString().slice(0, 10) !== d) return false;
  return d <= hoje;
}

function conferirMeta(obj, caminho, erros, hoje) {
  if (!SELOS.includes(obj.selo)) {
    erros.push(`${caminho}: selo ausente ou invalido (${JSON.stringify(obj.selo)}), esperado premissa ou provado`);
    return;
  }
  if (typeof obj.fonte !== "string" || obj.fonte.trim().length < 8) {
    erros.push(`${caminho}: fonte ausente ou curta demais`);
  }
  if (!dataValida(obj.data, hoje)) {
    erros.push(`${caminho}: data ausente, invalida ou futura (${JSON.stringify(obj.data)})`);
  }
  if (obj.selo === "premissa" && (typeof obj.como_validar !== "string" || obj.como_validar.trim().length < 10)) {
    erros.push(`${caminho}: premissa sem como_validar`);
  }
  if (obj.selo === "provado" && (typeof obj.evidencia !== "string" || obj.evidencia.trim().length < 10)) {
    erros.push(`${caminho}: provado sem evidencia`);
  }
}

function conferirItens(secao, caminho, erros, hoje, seloObrigatorio = null) {
  if (!secao || !Array.isArray(secao.itens) || secao.itens.length === 0) {
    erros.push(`${caminho}: secao sem itens`);
    return;
  }
  secao.itens.forEach((item, i) => {
    const c = `${caminho}.itens[${i}]`;
    if (!item || typeof item.texto !== "string" || item.texto.trim().length < 10) {
      erros.push(`${c}: texto ausente ou curto demais`);
      return;
    }
    conferirMeta(item, c, erros, hoje);
    if (seloObrigatorio && item.selo !== seloObrigatorio) {
      erros.push(`${c}: selo ${JSON.stringify(item.selo)} em lista que exige ${seloObrigatorio}`);
    }
  });
}

function conferirTermos(secao, caminho, erros, hoje) {
  if (!secao || !Array.isArray(secao.termos) || secao.termos.length === 0) {
    erros.push(`${caminho}: lista de termos vazia ou ausente`);
    return [];
  }
  conferirMeta(secao, caminho, erros, hoje);
  secao.termos.forEach((termo, i) => {
    if (typeof termo !== "string" || termo.trim().length < 3) {
      erros.push(`${caminho}.termos[${i}]: termo invalido`);
    }
  });
  return secao.termos.map((t) => semAcento(String(t).trim()));
}

const perto = (a, b, tol = 0.51) => Math.abs(a - b) <= tol;
const num = (v) => typeof v === "number" && Number.isFinite(v);

function conferirEconomia(eco, caminho, erros, hoje) {
  if (!eco || typeof eco !== "object") {
    erros.push(`${caminho}: economia ausente`);
    return;
  }
  const p = eco.premissa_declarada;
  if (!p || typeof p !== "object") {
    erros.push(`${caminho}.premissa_declarada: ausente`);
  } else {
    conferirMeta(p, `${caminho}.premissa_declarada`, erros, hoje);
    if (p.selo !== "premissa") {
      erros.push(`${caminho}.premissa_declarada: selo tem que ser premissa, conta sobre premissa nao vira provado`);
    }
    const baseCompleta = num(p.ticket_brl) && num(p.margem_pct) && num(p.compras_esperadas);
    const derivados = ["ltgp_brl", "cac_max_manual_brl", "cpl_max_manual_brl", "cac_max_teto_otimista_brl", "cpl_max_teto_otimista_brl"];
    for (const campo of derivados) {
      if (p[campo] !== null && p[campo] !== undefined && !baseCompleta) {
        erros.push(`${caminho}.premissa_declarada.${campo}: numero sem base, ticket, margem e compras esperadas precisam existir`);
      }
    }
    if (baseCompleta && num(p.ltgp_brl)) {
      const esperado = (p.ticket_brl * p.margem_pct) / 100 * p.compras_esperadas;
      if (!perto(p.ltgp_brl, esperado)) {
        erros.push(`${caminho}.premissa_declarada.ltgp_brl: ${p.ltgp_brl} nao bate com ticket x margem x compras = ${esperado.toFixed(2)}`);
      }
    }
    if (baseCompleta && num(p.ltgp_brl) && Array.isArray(p.cac_max_manual_brl)) {
      const [min, max] = p.cac_max_manual_brl;
      if (!perto(min, p.ltgp_brl / 6) || !perto(max, p.ltgp_brl / 4)) {
        erros.push(`${caminho}.premissa_declarada.cac_max_manual_brl: faixa manual tem que ser LTGP/6 a LTGP/4`);
      }
      if (num(p.fechamento_pct) && Array.isArray(p.cpl_max_manual_brl)) {
        const [cmin, cmax] = p.cpl_max_manual_brl;
        if (!perto(cmin, (min * p.fechamento_pct) / 100) || !perto(cmax, (max * p.fechamento_pct) / 100)) {
          erros.push(`${caminho}.premissa_declarada.cpl_max_manual_brl: CPL tem que ser CAC x fechamento`);
        }
      }
      if (num(p.cac_max_teto_otimista_brl) && !perto(p.cac_max_teto_otimista_brl, p.ltgp_brl / 3)) {
        erros.push(`${caminho}.premissa_declarada.cac_max_teto_otimista_brl: teto otimista tem que ser LTGP/3`);
      }
      if (num(p.cpl_max_teto_otimista_brl) && num(p.fechamento_pct) && num(p.cac_max_teto_otimista_brl)
          && !perto(p.cpl_max_teto_otimista_brl, (p.cac_max_teto_otimista_brl * p.fechamento_pct) / 100)) {
        erros.push(`${caminho}.premissa_declarada.cpl_max_teto_otimista_brl: CPL teto tem que ser CAC teto x fechamento`);
      }
    }
    if ((Array.isArray(p.cpl_max_manual_brl) || num(p.cpl_max_teto_otimista_brl)) && !num(p.fechamento_pct)) {
      erros.push(`${caminho}.premissa_declarada: CPL numerico sem taxa de fechamento declarada`);
    }
  }
  conferirItens(eco.provad ?? eco.provado, `${caminho}.provado`, erros, hoje, "provado");
}

function varrerStrings(valor, caminho, erros) {
  if (typeof valor === "string") {
    if (valor.includes("\u2014")) erros.push(`${caminho}: travessao gigante proibido`);
    const promessa = temPromessaGarantida(valor);
    if (promessa) erros.push(`${caminho}: promessa garantida detectada (${JSON.stringify(promessa)}) em ${JSON.stringify(valor.slice(0, 90))}`);
  } else if (Array.isArray(valor)) {
    valor.forEach((v, i) => varrerStrings(v, `${caminho}[${i}]`, erros));
  } else if (valor && typeof valor === "object") {
    for (const [k, v] of Object.entries(valor)) varrerStrings(v, `${caminho}.${k}`, erros);
  }
}

export function validarBiblioteca(bib, opcoes = {}) {
  const hoje = opcoes.hoje ?? new Date().toISOString().slice(0, 10);
  const erros = [];
  if (!bib || typeof bib !== "object") return ["biblioteca: objeto ausente"];
  if (!bib.meta || typeof bib.meta.titulo !== "string") erros.push("meta.titulo: ausente");
  if (!Array.isArray(bib.nichos) || bib.nichos.length === 0) {
    erros.push("nichos: lista vazia ou ausente");
    return erros;
  }
  const ids = new Set();
  bib.nichos.forEach((nicho, idx) => {
    const base = `nichos[${idx}]${nicho?.id ? ` (${nicho.id})` : ""}`;
    if (!nicho || typeof nicho.id !== "string" || !nicho.id) erros.push(`${base}: id ausente`);
    else if (ids.has(nicho.id)) erros.push(`${base}: id duplicado`);
    else ids.add(nicho.id);
    if (!["nicho", "molde"].includes(nicho?.tipo)) erros.push(`${base}: tipo tem que ser nicho ou molde`);
    if (typeof nicho?.nome !== "string" || nicho.nome.length < 5) erros.push(`${base}: nome ausente`);
    for (const secao of SECOES) {
      if (!nicho?.[secao]) erros.push(`${base}.${secao}: secao obrigatoria faltante`);
    }
    if (!nicho) return;
    for (const secao of ["estado", "icp", "oferta", "ocasiao", "canais", "objecoes", "geo_bairros", "prova_necessaria", "agenda_capacidade", "regra_matar_escalar"]) {
      if (nicho[secao]) conferirItens(nicho[secao], `${base}.${secao}`, erros, hoje);
    }
    if (nicho.criativos) {
      conferirItens(nicho.criativos.hipotese, `${base}.criativos.hipotese`, erros, hoje, "premissa");
      conferirItens(nicho.criativos.provad ?? nicho.criativos.provado, `${base}.criativos.provado`, erros, hoje, "provado");
    }
    if (nicho.economia) conferirEconomia(nicho.economia, `${base}.economia`, erros, hoje);
    const intencao = nicho.palavras_intencao ? conferirTermos(nicho.palavras_intencao, `${base}.palavras_intencao`, erros, hoje) : [];
    const curioso = nicho.palavras_curioso_negativas ? conferirTermos(nicho.palavras_curioso_negativas, `${base}.palavras_curioso_negativas`, erros, hoje) : [];
    for (const termo of intencao) {
      if (curioso.includes(termo)) erros.push(`${base}: termo ${JSON.stringify(termo)} esta em intencao e em negativas ao mesmo tempo`);
    }
  });
  varrerStrings(bib, "biblioteca", erros);
  return erros;
}

export function contarAfirmacoes(bib) {
  let premissa = 0, provado = 0;
  const andar = (v) => {
    if (Array.isArray(v)) v.forEach(andar);
    else if (v && typeof v === "object") {
      if (typeof v.texto === "string" || Array.isArray(v.termos) || "ticket_brl" in v) {
        if (v.selo === "premissa") premissa++;
        else if (v.selo === "provado") provado++;
      }
      Object.values(v).forEach(andar);
    }
  };
  andar(bib?.nichos ?? []);
  return { premissa, provado, total: premissa + provado };
}

const ehMain = process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1];
if (ehMain) {
  const arquivo = process.argv[2] ?? join(dirname(fileURLToPath(import.meta.url)), "biblioteca.json");
  let bib;
  try {
    bib = JSON.parse(readFileSync(arquivo, "utf8"));
  } catch (e) {
    console.error(`REPROVADO: nao consegui ler ou parsear ${arquivo}: ${e.message}`);
    process.exit(1);
  }
  const erros = validarBiblioteca(bib);
  if (erros.length > 0) {
    console.error(`REPROVADO: ${erros.length} erro(s) em ${arquivo}`);
    for (const erro of erros) console.error(`- ${erro}`);
    process.exit(1);
  }
  const c = contarAfirmacoes(bib);
  console.log(`APROVADO: ${arquivo}`);
  console.log(`nichos e moldes: ${bib.nichos.length} (${bib.nichos.map((n) => n.id).join(", ")})`);
  console.log(`afirmacoes seladas: ${c.total}, premissa ${c.premissa}, provado ${c.provad ?? c.provado}`);
}
