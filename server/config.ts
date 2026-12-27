import crypto from "node:crypto";
import { getDb, getEnvMode } from "./db.ts";

export const SENHA_MINIMA = 12;

/** Em produção, segredo fraco ou ausente impede a subida. Nada de segredo improvisado. */
export function validarProducao(): void {
  if (getEnvMode() !== "production") return;
  const faltas: string[] = [];
  if ((process.env.SESSION_SECRET?.trim() || "").length < 32) {
    faltas.push("SESSION_SECRET precisa ter 32 caracteres ou mais");
  }
  const usuarios = getDb().prepare("SELECT COUNT(*) AS n FROM users").get() as { n: number };
  if (Number(usuarios.n) === 0 && (process.env.NYROH_ADMIN_PASSCODE?.trim() || "").length < 12) {
    faltas.push("NYROH_ADMIN_PASSCODE precisa ter 12 caracteres ou mais para o primeiro acesso");
  }
  if (faltas.length) {
    throw new Error(
      `Produção bloqueada: ${faltas.join("; ")}. Para testar com dados de exemplo, use NYROH_ENV=demo.`
    );
  }
}

const SEGREDO_DEMO = crypto.randomBytes(32).toString("hex");

export function segredoSessao(): string {
  const s = process.env.SESSION_SECRET?.trim();
  if (s) return s;
  if (getEnvMode() === "production") throw new Error("SESSION_SECRET ausente em produção.");
  return SEGREDO_DEMO;
}

/** Chave própria para cada uso, derivada do segredo principal. */
export function chaveDerivada(uso: string): Buffer {
  return Buffer.from(crypto.hkdfSync("sha256", segredoSessao(), "nyroh", uso, 32));
}

export function iguais(a: string, b: string): boolean {
  const x = Buffer.from(a);
  const y = Buffer.from(b);
  return x.length === y.length && crypto.timingSafeEqual(x, y);
}

export function novoId(prefixo: string): string {
  return `${prefixo}-${crypto.randomBytes(8).toString("hex")}`;
}

export function origemAtual(): "REAL" | "EXEMPLO" {
  return getEnvMode() === "production" ? "REAL" : "EXEMPLO";
}
