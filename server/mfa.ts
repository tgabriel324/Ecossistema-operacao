import crypto from "node:crypto";
import type { RoleId } from "../shared/types.ts";
import { chaveDerivada, iguais } from "./config.ts";
import { getDb, getEnvMode } from "./db.ts";

const PASSO_S = 30;
const ALFABETO = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567";
const PAPEIS_COM_MFA: RoleId[] = ["thomas", "kael", "raphael", "luiz", "vitor", "cliente_dono"];

export function mfaObrigatorio(role: RoleId): boolean {
  return getEnvMode() === "production" && PAPEIS_COM_MFA.includes(role);
}

function base32(buf: Buffer): string {
  let bits = 0;
  let valor = 0;
  let saida = "";
  for (const b of buf) {
    valor = (valor << 8) | b;
    bits += 8;
    while (bits >= 5) {
      saida += ALFABETO[(valor >>> (bits - 5)) & 31];
      bits -= 5;
    }
    valor &= (1 << bits) - 1;
  }
  if (bits > 0) saida += ALFABETO[(valor << (5 - bits)) & 31];
  return saida;
}

function deBase32(texto: string): Buffer {
  let bits = 0;
  let valor = 0;
  const saida: number[] = [];
  for (const c of texto.toUpperCase()) {
    const i = ALFABETO.indexOf(c);
    if (i < 0) continue;
    valor = (valor << 5) | i;
    bits += 5;
    if (bits >= 8) {
      saida.push((valor >>> (bits - 8)) & 255);
      bits -= 8;
    }
    valor &= (1 << bits) - 1;
  }
  return Buffer.from(saida);
}

/** TOTP da RFC 6238: SHA-1, 6 dígitos, 30 segundos. */
export function codigoTotp(segredo: string, passo = Math.floor(Date.now() / 1000 / PASSO_S)): string {
  const contador = Buffer.alloc(8);
  contador.writeBigUInt64BE(BigInt(passo));
  const h = crypto.createHmac("sha1", deBase32(segredo)).update(contador).digest();
  const o = h[h.length - 1]! & 15;
  const n = (h.readUInt32BE(o) & 0x7fffffff) % 1_000_000;
  return String(n).padStart(6, "0");
}

function cifrar(texto: string): string {
  const iv = crypto.randomBytes(12);
  const c = crypto.createCipheriv("aes-256-gcm", chaveDerivada("mfa"), iv);
  const corpo = Buffer.concat([c.update(texto, "utf8"), c.final()]);
  return [iv, c.getAuthTag(), corpo].map((b) => b.toString("base64url")).join(".");
}

function decifrar(cifrado: string): string {
  const [iv, tag, corpo] = cifrado.split(".").map((p) => Buffer.from(p, "base64url"));
  const d = crypto.createDecipheriv("aes-256-gcm", chaveDerivada("mfa"), iv!);
  d.setAuthTag(tag!);
  return Buffer.concat([d.update(corpo!), d.final()]).toString("utf8");
}

const hashReserva = (c: string) => crypto.createHash("sha256").update(c.replace(/\W/g, "").toUpperCase()).digest("hex");

interface LinhaMfa {
  segredo_cifrado: string;
  ativo: number;
  ultimo_passo: number;
  reservas_json: string;
}

function linha(userId: string): LinhaMfa | undefined {
  return getDb().prepare("SELECT * FROM user_mfa WHERE user_id = ?").get(userId) as unknown as LinhaMfa | undefined;
}

export function mfaAtivo(userId: string): boolean {
  return Boolean(linha(userId)?.ativo);
}

/** Cria um segredo novo, ainda inativo. Só vale depois de confirmar um código. */
export function iniciarMfa(userId: string, email: string): { segredo: string; uri: string } {
  if (mfaAtivo(userId)) throw new Error("A verificação em duas etapas já está ativa.");
  const segredo = base32(crypto.randomBytes(20));
  getDb()
    .prepare(
      `INSERT INTO user_mfa (user_id, segredo_cifrado, ativo, ultimo_passo, reservas_json, criado_em) VALUES (?, ?, 0, 0, '[]', ?)
       ON CONFLICT(user_id) DO UPDATE SET segredo_cifrado = excluded.segredo_cifrado, ultimo_passo = 0, criado_em = excluded.criado_em`
    )
    .run(userId, cifrar(segredo), new Date().toISOString());
  const uri = `otpauth://totp/${encodeURIComponent(`Nyroh:${email}`)}?secret=${segredo}&issuer=Nyroh&algorithm=SHA1&digits=6&period=30`;
  return { segredo, uri };
}

/** Confere o código e grava o passo usado: o mesmo código não entra duas vezes. */
function conferirTotp(userId: string, l: LinhaMfa, codigo: string): boolean {
  const limpo = codigo.replace(/\D/g, "");
  if (limpo.length !== 6) return false;
  const segredo = decifrar(l.segredo_cifrado);
  const agora = Math.floor(Date.now() / 1000 / PASSO_S);
  for (const passo of [agora - 1, agora, agora + 1]) {
    if (passo <= Number(l.ultimo_passo) || !iguais(codigoTotp(segredo, passo), limpo)) continue;
    const r = getDb().prepare("UPDATE user_mfa SET ultimo_passo = ? WHERE user_id = ? AND ultimo_passo < ?").run(passo, userId, passo);
    return Number(r.changes) === 1;
  }
  return false;
}

export function confirmarMfa(userId: string, codigo: string): { ok: boolean; reservas?: string[] } {
  const l = linha(userId);
  if (!l || l.ativo || !conferirTotp(userId, l, codigo)) return { ok: false };
  const reservas = Array.from({ length: 8 }, () => {
    const c = base32(crypto.randomBytes(7)).slice(0, 10);
    return `${c.slice(0, 5)}-${c.slice(5)}`;
  });
  getDb()
    .prepare("UPDATE user_mfa SET ativo = 1, reservas_json = ? WHERE user_id = ?")
    .run(JSON.stringify(reservas.map(hashReserva)), userId);
  return { ok: true, reservas };
}

export function verificarMfa(userId: string, codigo: string): boolean {
  const l = linha(userId);
  if (!l?.ativo) return false;
  if (conferirTotp(userId, l, codigo)) return true;
  const reservas = JSON.parse(l.reservas_json) as string[];
  const h = hashReserva(codigo);
  if (!reservas.includes(h)) return false;
  const r = getDb()
    .prepare("UPDATE user_mfa SET reservas_json = ? WHERE user_id = ? AND reservas_json = ?")
    .run(JSON.stringify(reservas.filter((x) => x !== h)), userId, l.reservas_json);
  return Number(r.changes) === 1;
}

export function removerMfa(userId: string): void {
  getDb().prepare("DELETE FROM user_mfa WHERE user_id = ?").run(userId);
}
