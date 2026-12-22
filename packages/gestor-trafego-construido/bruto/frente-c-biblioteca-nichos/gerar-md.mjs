// Gera BIBLIOTECA.md a partir de biblioteca.json. Node puro, sem dependencias.
// Uso: node gerar-md.mjs [entrada.json] [saida.md]
import { readFileSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { validarBiblioteca, contarAfirmacoes } from "./validar.mjs";

const aqui = dirname(fileURLToPath(import.meta.url));
const entrada = process.argv[2] ?? join(aqui, "biblioteca.json");
const saida = process.argv[3] ?? join(aqui, "BIBLIOTECA.md");

const bib = JSON.parse(readFileSync(entrada, "utf8"));
const erros = validarBiblioteca(bib);
if (erros.length > 0) {
  console.error("Nao gero Markdown de biblioteca reprovada:");
  for (const e of erros) console.error(`- ${e}`);
  process.exit(1);
}

const selo = (i) => `\`[${i.selo}]\``;
const fonte = (i) => `Fonte: ${i.fonte}, ${i.data}.` +
  (i.selo === "premissa" ? ` Como validar: ${i.como_validar}.` : ` Evidencia: ${i.evidencia}.`);
const listaItens = (secao) => secao.itens.map((i) => `- ${selo(i)} ${i.texto}\n  ${fonte(i)}`).join("\n");
const brl = (v) => v === null || v === undefined ? "nao confirmado" : `R$ ${Number(v).toFixed(2).replace(".", ",")}`;
const faixa = (v) => Array.isArray(v) ? `${brl(v[0])} a ${brl(v[1])}` : "nao confirmado";

function economiaMd(eco) {
  const p = eco.premissa_declarada;
  const linhas = [
    `Premissa declarada \`[premissa]\`, nunca confundir com custo real:`,
    ``,
    `| Campo | Valor |`,
    `|---|---|`,
    `| Ticket | ${brl(p.ticket_brl)}${p.ticket_nota ? ` (${p.ticket_nota})` : ""} |`,
    `| Margem bruta | ${p.margem_pct ?? "nao confirmada"}${p.margem_pct != null ? "%" : ""} |`,
    `| Compras ou meses esperados | ${p.compras_esperadas ?? "nao confirmado"} |`,
    `| LTGP | ${brl(p.ltgp_brl)} |`,
    `| Fechamento | ${p.fechamento_pct ?? "nao confirmado"}${p.fechamento_pct != null ? "%" : ""} |`,
    `| CAC maximo manual, 4 a 6 para 1 | ${faixa(p.cac_max_manual_brl)} |`,
    `| CPL maximo manual | ${faixa(p.cpl_max_manual_brl)} |`,
    `| CAC maximo teto otimista, 3 para 1 rotulado | ${brl(p.cac_max_teto_otimista_brl)} |`,
    `| CPL maximo teto otimista rotulado | ${brl(p.cpl_max_teto_otimista_brl)} |`,
    ``,
    `${p.nota}`,
    ``,
    fonte(p),
    ``,
    `Provado, separado da premissa:`,
    ``,
    listaItens(eco.provado),
  ];
  return linhas.join("\n");
}

function termosMd(secao) {
  return [
    secao.termos.map((t) => `- \`${t}\``).join("\n"),
    ``,
    `${selo(secao)} ${fonte(secao)}`,
  ].join("\n");
}

const c = contarAfirmacoes(bib);
const partes = [
  `# ${bib.meta.titulo}`,
  ``,
  `Versao ${bib.meta.versao}, ${bib.meta.data}. Gerado de \`biblioteca.json\` por \`gerar-md.mjs\`, nao editar a mao.`,
  ``,
  `Regra central: ${bib.meta.regra_central}`,
  ``,
  `Limites: ${bib.meta.limites}`,
  ``,
  `Afirmacoes seladas: ${c.total} no total, ${c.premissa} premissa e ${c.provado} provado. Premissa nao e resultado. Provado aqui e fato, decisao ou regra registrada com evidencia, nao promessa de campanha.`,
  ``,
  `Fontes lidas:`,
  ...bib.meta.fontes_lidas.map((f) => `- ${f}`),
  ``,
];

const TITULOS = [
  ["estado", "Estado honesto"],
  ["icp", "ICP"],
  ["oferta", "Oferta"],
  ["ocasiao", "Ocasiao"],
  ["canais", "Canais"],
];

for (const nicho of bib.nichos) {
  partes.push(`---`, ``, `## ${nicho.nome}`, ``, `Id: \`${nicho.id}\`, tipo: ${nicho.tipo}.`, ``);
  for (const [chave, titulo] of TITULOS) {
    partes.push(`### ${titulo}`, ``, listaItens(nicho[chave]), ``);
  }
  partes.push(
    `### Criativos, hipotese separada de provado`, ``,
    `Hipotese, nada aqui venceu ainda:`, ``,
    listaItens(nicho.criativos.hipotese), ``,
    `Provado:`, ``,
    listaItens(nicho.criativos.provado), ``,
    `### Economia, custo, CAC e CPL`, ``,
    economiaMd(nicho.economia), ``,
    `### Objecoes`, ``,
    listaItens(nicho.objecoes), ``,
    `### Palavras que trazem intencao`, ``,
    termosMd(nicho.palavras_intencao), ``,
    `### Palavras que trazem curioso, negativas`, ``,
    termosMd(nicho.palavras_curioso_negativas), ``,
    `### Bairros e geo, hipotese a validar`, ``,
    listaItens(nicho.geo_bairros), ``,
    `### Prova necessaria`, ``,
    listaItens(nicho.prova_necessaria), ``,
    `### Agenda e capacidade`, ``,
    listaItens(nicho.agenda_capacidade), ``,
    `### Regra matar e escalar`, ``,
    listaItens(nicho.regra_matar_escalar), ``,
  );
}

const md = partes.join("\n");
if (md.includes("\u2014")) {
  console.error("Markdown gerado contem travessao gigante, nao gravo.");
  process.exit(1);
}
writeFileSync(saida, md.endsWith("\n") ? md : md + "\n");
console.log(`Gerado ${saida} a partir de ${entrada}: ${bib.nichos.length} itens, ${c.total} afirmacoes seladas.`);
