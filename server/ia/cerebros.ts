import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";

const RAIZ = path.resolve("agents/cerebros");

export interface Cerebro {
  nome: string;
  descricao: string;
  corpo: string;
  /** Muda quando qualquer arquivo do cérebro muda. É o que prende a prova à versão testada. */
  versao: string;
  manuais: string[];
}

const guardados = new Map<string, Cerebro>();

export function carregarCerebro(nome: string): Cerebro {
  const pronto = guardados.get(nome);
  if (pronto) return pronto;
  if (!/^[a-z-]+$/.test(nome)) throw new Error("Nome de cérebro inválido.");
  const pasta = path.join(RAIZ, nome);
  const inteiro = fs.readFileSync(path.join(pasta, "SKILL.md"), "utf8").replace(/\r\n/g, "\n");
  const m = /^---\n([\s\S]*?)\n---\n([\s\S]*)$/.exec(inteiro);
  const campo = (c: string) => new RegExp(`^${c}:\\s*(.+)$`, "m").exec(m?.[1] ?? "")?.[1]?.trim() ?? "";
  if (!m || !campo("name") || !campo("description")) throw new Error(`O cérebro ${nome} está sem nome ou descrição no topo do SKILL.md.`);
  const refs = path.join(pasta, "references");
  const manuais = fs.existsSync(refs) ? fs.readdirSync(refs).filter((f) => f.endsWith(".md")).sort() : [];
  const h = crypto.createHash("sha256").update(inteiro);
  for (const f of manuais) h.update(f).update(fs.readFileSync(path.join(refs, f), "utf8").replace(/\r\n/g, "\n"));
  const c: Cerebro = { nome: campo("name"), descricao: campo("description"), corpo: m[2]!.trim(), versao: h.digest("hex").slice(0, 12), manuais };
  guardados.set(nome, c);
  return c;
}

/** Só abre arquivo que está na lista do próprio cérebro. */
export function lerManual(nome: string, arquivo: string): string {
  const c = carregarCerebro(nome);
  if (!c.manuais.includes(arquivo)) throw new Error(`Manual inexistente. Opções: ${c.manuais.join(", ")}`);
  return fs.readFileSync(path.join(RAIZ, nome, "references", arquivo), "utf8");
}
