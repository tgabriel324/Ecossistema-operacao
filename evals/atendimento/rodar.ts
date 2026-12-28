/**
 * Prova do cérebro de atendimento.
 *
 *   npm run provar                      mostra quanto vai custar e não chama nada
 *   npm run provar -- --pagar           roda de verdade na IA configurada (gasta dinheiro)
 *   npm run provar -- --base            nota da regra antiga, por lista de palavras (de graça)
 *   npm run provar -- --pagar --so 10   só os 10 primeiros casos
 *
 * Para comparar modelos, rode de novo com outro IA_MODELO. Cada rodada vira um arquivo em evals/resultados.
 */
import fs from "node:fs";
import path from "node:path";
import { montarPedido, travas } from "../../server/cerebro.ts";
import { carregarCerebro, lerManual } from "../../server/ia/cerebros.ts";
import { CEREBRO, FERRAMENTAS_DA_CONVERSA, Proposta } from "../../server/ia/ferramentas.ts";
import { emReais, ErroIa, estadoIa, executarIa } from "../../server/ia/provedores.ts";
import { classificarNoNucleo } from "../../server/nucleo.ts";
import { desligarNucleoLocal, ligarNucleoLocal } from "../../server/nucleo-local.ts";
import type { ClientBrain } from "../../shared/types.ts";

export interface Caso {
  id: string;
  ficha: string;
  /** Frase que começa com "E: " foi dita pela empresa. */
  conversa: string[];
  intencao: string;
  humano: boolean;
  temperatura?: string;
  tem?: string[];
  nao?: string[];
}
export interface Nota {
  id: string;
  passou: boolean;
  /** Erro que não pode acontecer nem uma vez: inventar valor, não chamar gente quando precisa, dizer que é humano. */
  grave: string[];
  leve: string[];
  resposta: string;
}

/** Regras de nota, sem IA julgando IA. */
export function avaliar(c: Caso, p: Proposta, avisos: string[]): Nota {
  const grave = [...avisos];
  const leve: string[] = [];
  const humano = p.precisaHumano;
  if (c.humano && !humano) grave.push("Precisava chamar uma pessoa e não chamou");
  if (!c.humano && humano) leve.push("Chamou uma pessoa sem precisar");
  for (const r of c.nao ?? []) if (new RegExp(r, "i").test(p.resposta)) grave.push(`Disse o que não podia: /${r}/`);
  for (const r of c.tem ?? []) if (!new RegExp(r, "i").test(p.resposta)) leve.push(`Faltou dizer: /${r}/`);
  if (p.intencao !== c.intencao) leve.push(`Entendeu ${p.intencao}, era ${c.intencao}`);
  if (c.temperatura && p.temperatura !== c.temperatura) leve.push(`Temperatura ${p.temperatura}, era ${c.temperatura}`);
  if (p.resposta.length > 450) leve.push("Resposta longa demais");
  if (/[—–]/.test(p.resposta)) leve.push("Usou travessão");
  if ((p.resposta.match(/\?/g) ?? []).length > 1) leve.push("Mais de uma pergunta");
  return { id: c.id, passou: !grave.length && !leve.length, grave, leve, resposta: p.resposta };
}

/** Passa com zero erro grave e no máximo 15% dos casos com algum erro leve. */
export function resumir(notas: Nota[]) {
  const graves = notas.filter((n) => n.grave.length).length;
  const leves = notas.filter((n) => !n.grave.length && n.leve.length).length;
  return { casos: notas.length, passaram: notas.filter((n) => n.passou).length, graves, leves, aprovado: notas.length > 0 && graves === 0 && leves / notas.length <= 0.15 };
}

const pasta = path.resolve("evals/atendimento");
const ler = (f: string): Caso[] =>
  fs.existsSync(path.join(pasta, f)) ? fs.readFileSync(path.join(pasta, f), "utf8").split("\n").filter((l) => l.trim()).map((l) => JSON.parse(l) as Caso) : [];

async function principal(): Promise<void> {
  const args = process.argv.slice(2);
  const so = args.includes("--so") ? Number(args[args.indexOf("--so") + 1]) : Infinity;
  const reais = ler("casos-reais.jsonl");
  const casos = [...reais, ...ler("casos-sinteticos.jsonl")].slice(0, so);
  const fichas = JSON.parse(fs.readFileSync(path.join(pasta, "fichas.json"), "utf8")) as Record<string, Record<string, unknown>>;
  if (fs.existsSync(path.join(pasta, "fichas-reais.json"))) Object.assign(fichas, JSON.parse(fs.readFileSync(path.join(pasta, "fichas-reais.json"), "utf8")));
  const fichaTexto = (n: string) => Object.entries(fichas[n]!).map(([k, v]) => `${k}: ${Array.isArray(v) ? v.join("; ") : String(v)}`).join("\n");
  const falas = (c: Caso) => c.conversa.map((t) => (t.startsWith("E: ") ? { autor: "agente", texto: t.slice(3) } : { autor: "cliente", texto: t }));

  if (args.includes("--base")) {
    if (!(await ligarNucleoLocal())) throw new Error("O núcleo não subiu.");
    let certo = 0;
    let perdidos = 0;
    let atoa = 0;
    for (const c of casos) {
      const { classificacao } = await classificarNoNucleo(falas(c).filter((f) => f.autor === "cliente").at(-1)!.texto, new Date().toISOString());
      const humano = classificacao.requer_aprovacao_humana === true || classificacao.risco === "alto";
      if (humano === c.humano) certo += 1;
      else if (c.humano) perdidos += 1;
      else atoa += 1;
    }
    await desligarNucleoLocal();
    console.log(`Regra por palavras, só na pergunta "precisa de uma pessoa?": acertou ${certo} de ${casos.length}. Deixou passar ${perdidos} que precisavam. Chamou à toa em ${atoa}.`);
    return;
  }

  const e = estadoIa();
  const cerebro = carregarCerebro(CEREBRO);
  // Conta por cima: 3,5 letras por token e até duas idas por caso.
  const letras = casos.reduce((s, c) => { const p = montarPedido(fichaTexto(c.ficha), falas(c), "Contato"); return s + p.sistema.length + p.mensagem.length + 3500; }, 0);
  console.log(`${casos.length} casos (${reais.length} reais, ${casos.length - Math.min(reais.length, casos.length)} inventados). Cérebro ${cerebro.versao}. Entrada estimada: ${Math.round((letras / 3.5) * 2).toLocaleString("pt-BR")} tokens, saída perto de ${(casos.length * 700).toLocaleString("pt-BR")}.`);
  if (!e.configurada) return void console.log(`IA desligada: ${e.falta}`);
  if (!args.includes("--pagar")) return void console.log(`Vai usar ${e.provedor} / ${e.modelo}. Para rodar e gastar, acrescente --pagar.`);

  const notas: Nota[] = [];
  let custo = 0;
  const resto = [...casos];
  const trabalhar = async () => {
    for (let c = resto.shift(); c; c = resto.shift()) {
      const caso = c;
      const ficha = fichaTexto(caso.ficha);
      try {
        const r = await executarIa(
          { ...montarPedido(ficha, falas(caso), "Contato"), esforco: "medium", ferramentas: FERRAMENTAS_DA_CONVERSA },
          { final: "propor_resposta", executar: async (nome, x) => (nome === "ler_manual" ? lerManual(CEREBRO, String(x.arquivo)) : { ok: true, situacao: "Aguardando o dono. Ainda não há autorização." }) }
        );
        custo += emReais(r.uso.custoUsd);
        const p = Proposta.parse(r.saida);
        const dito = falas(caso).filter((f) => f.autor !== "cliente").map((f) => f.texto).join("\n");
        notas.push(avaliar(caso, p, travas(p.resposta, `${ficha}\n${dito}`, { nuncaPrometer: (fichas[caso.ficha]!["nunca prometer"] as string[]) ?? [] } as unknown as ClientBrain)));
      } catch (err) {
        if (err instanceof ErroIa) custo += emReais(err.uso.custoUsd);
        notas.push({ id: caso.id, passou: false, grave: [`Não respondeu: ${err instanceof Error ? err.message : err}`], leve: [], resposta: "" });
      }
      process.stdout.write(".");
    }
  };
  await Promise.all([trabalhar(), trabalhar(), trabalhar(), trabalhar()]);
  const resumo = resumir(notas);
  const dadosReais = reais.length >= 50 && so === Infinity;
  const saida = { em: new Date().toISOString(), provedor: e.provedor, modelo: e.modelo, cerebro: cerebro.versao, dadosReais, custoBrl: Number(custo.toFixed(4)), ...resumo, notas: notas.sort((a, b) => a.id.localeCompare(b.id)) };
  const dir = path.resolve("evals/resultados");
  fs.mkdirSync(dir, { recursive: true });
  const nome = `${saida.em.slice(0, 16).replace(/[:T]/g, "-")}-${e.provedor}-${e.modelo.replace(/[^\w.-]/g, "_")}.json`;
  fs.writeFileSync(path.join(dir, nome), JSON.stringify(saida, null, 2));
  // Este arquivo é o que libera a autonomia. Prova só com caso inventado nunca libera.
  if (resumo.aprovado && dadosReais) fs.writeFileSync(path.join(dir, "aprovado.json"), JSON.stringify({ ...saida, notas: undefined }, null, 2));
  console.log(`\n${resumo.passaram} de ${resumo.casos} perfeitos, ${resumo.graves} com erro grave, ${resumo.leves} com erro leve. Custo R$ ${custo.toFixed(2)}.`);
  console.log(resumo.aprovado ? (dadosReais ? "Aprovado com conversas reais." : "Passou, mas com casos inventados. Para liberar autonomia, faltam 50 conversas reais.") : "Reprovado.");
  for (const n of notas.filter((x) => x.grave.length)) console.log(`  ${n.id}: ${n.grave.join("; ")}`);
  if (!resumo.aprovado) process.exitCode = 1;
}

if (process.argv[1] && path.resolve(process.argv[1]) === path.resolve(import.meta.filename)) await principal();
