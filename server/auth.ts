import crypto from "node:crypto";
import type { Request, Response, NextFunction } from "express";
import type { AuthSession } from "../shared/types.ts";
import { getStore, mutateStore } from "./store.ts";

const EPHEMERAL_SESSION_SECRET = crypto.randomBytes(32).toString("hex");
function getSessionSecret(): string {
  return process.env.SESSION_SECRET || EPHEMERAL_SESSION_SECRET;
}

export function hashPassword(password: string): string {
  const salt = crypto.randomBytes(16).toString("hex");
  const derived = crypto.scryptSync(password, salt, 64).toString("hex");
  return `${salt}:${derived}`;
}

export function verifyPassword(password: string, storedHash: string): boolean {
  const parts = storedHash.split(":");
  if (parts.length !== 2) return false;
  const [salt, keyHex] = parts;
  if (!salt || !keyHex) return false;
  try {
    const derived = crypto.scryptSync(password, salt, 64);
    const stored = Buffer.from(keyHex, "hex");
    if (derived.length !== stored.length) return false;
    return crypto.timingSafeEqual(derived, stored);
  } catch {
    return false;
  }
}

export function signToken(email: string): string {
  const payload = Buffer.from(
    JSON.stringify({ email, exp: Date.now() + 24 * 60 * 60 * 1000 })
  ).toString("base64url");
  const sig = crypto.createHmac("sha256", getSessionSecret()).update(payload).digest("base64url");
  return `${payload}.${sig}`;
}

export function verifyToken(token: string): { email: string } | null {
  const parts = token.split(".");
  if (parts.length !== 2) return null;
  const [payload, sig] = parts;
  if (!payload || !sig) return null;
  const expected = crypto.createHmac("sha256", getSessionSecret()).update(payload).digest("base64url");
  try {
    const sigBuf = Buffer.from(sig);
    const expBuf = Buffer.from(expected);
    if (sigBuf.length !== expBuf.length || !crypto.timingSafeEqual(sigBuf, expBuf)) return null;
    const parsed = JSON.parse(Buffer.from(payload, "base64url").toString("utf8")) as {
      email?: string;
      exp?: number;
    };
    if (!parsed.email || !parsed.exp || Date.now() > parsed.exp) return null;
    return { email: parsed.email };
  } catch {
    return null;
  }
}

export function getAuthSession(req: Request): AuthSession {
  const store = getStore();
  const envPass = process.env.NYROH_ADMIN_PASSCODE?.trim();
  const needsSetup = !envPass && !store.authConfig.adminPassHash;
  const header = req.headers.authorization || "";
  const token = header.startsWith("Bearer ") ? header.slice(7).trim() : "";
  const verified = token ? verifyToken(token) : null;
  return {
    authenticated: Boolean(verified),
    needsSetup,
    envPasscodeActive: Boolean(envPass),
    operatorEmail: verified?.email ?? null,
  };
}

export function requireAuth(req: Request, res: Response, next: NextFunction): void {
  const session = getAuthSession(req);
  if (!session.authenticated) {
    res.status(401).json({
      error: session.needsSetup
        ? "Configure a senha do operador antes de executar alteracoes."
        : "Faca login como operador para executar esta acao.",
      needsSetup: session.needsSetup,
    });
    return;
  }
  (req as Request & { operatorEmail?: string }).operatorEmail = session.operatorEmail || "operador";
  next();
}

export function claimInitialAdmin(password: string, email: string): { ok: true; token: string } | { ok: false; error: string } {
  const envPass = process.env.NYROH_ADMIN_PASSCODE?.trim();
  if (envPass) {
    return { ok: false, error: "Senha definida via variavel de ambiente NYROH_ADMIN_PASSCODE." };
  }
  const store = getStore();
  if (store.authConfig.adminPassHash) {
    return { ok: false, error: "Acesso do operador ja foi configurado." };
  }
  const trimmedEmail = email.trim() || "thomas@nyroh.local";
  mutateStore((s) => {
    s.authConfig.adminPassHash = hashPassword(password);
    s.authConfig.adminEmail = trimmedEmail;
  });
  return { ok: true, token: signToken(trimmedEmail) };
}

export function loginAdmin(password: string): { ok: true; token: string; email: string } | { ok: false; error: string } {
  const envPass = process.env.NYROH_ADMIN_PASSCODE?.trim();
  const store = getStore();
  if (envPass) {
    const a = Buffer.from(password);
    const b = Buffer.from(envPass);
    if (a.length === b.length && crypto.timingSafeEqual(a, b)) {
      const email = store.authConfig.adminEmail || "thomas@nyroh.local";
      return { ok: true, token: signToken(email), email };
    }
    return { ok: false, error: "Senha incorreta." };
  }
  if (!store.authConfig.adminPassHash) {
    return { ok: false, error: "Configure a senha inicial do operador." };
  }
  if (verifyPassword(password, store.authConfig.adminPassHash)) {
    const email = store.authConfig.adminEmail || "thomas@nyroh.local";
    return { ok: true, token: signToken(email), email };
  }
  return { ok: false, error: "Senha incorreta." };
}
