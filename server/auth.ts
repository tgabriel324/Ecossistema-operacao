import crypto from "node:crypto";
import type { Request, Response, NextFunction } from "express";
import type { AuthSession, PermissionKey, RoleId, UserAccount } from "../shared/types.ts";
import { getDb, getEnvMode, hashPasswordSync, logAudit } from "./db.ts";
import { hasPermission, ROLE_PERMISSIONS } from "./security.ts";

const EPHEMERAL_SESSION_SECRET = crypto.randomBytes(32).toString("hex");
function getSessionSecret(): string {
  return process.env.SESSION_SECRET?.trim() || EPHEMERAL_SESSION_SECRET;
}

export function hashPassword(password: string): string {
  return hashPasswordSync(password);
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

export function signToken(user: { id: string; email: string; role: RoleId; tenantId: string | null }): string {
  const payload = Buffer.from(
    JSON.stringify({
      sub: user.id,
      email: user.email,
      role: user.role,
      tenantId: user.tenantId,
      exp: Date.now() + 12 * 60 * 60 * 1000, // 12h expiration
    })
  ).toString("base64url");
  const sig = crypto.createHmac("sha256", getSessionSecret()).update(payload).digest("base64url");
  return `${payload}.${sig}`;
}

export function verifyToken(
  token: string
): { sub: string; email: string; role: RoleId; tenantId: string | null } | null {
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
      sub?: string;
      email?: string;
      role?: RoleId;
      tenantId?: string | null;
      exp?: number;
    };
    if (!parsed.sub || !parsed.email || !parsed.role || !parsed.exp || Date.now() > parsed.exp) return null;
    return {
      sub: parsed.sub,
      email: parsed.email,
      role: parsed.role,
      tenantId: parsed.tenantId ?? null,
    };
  } catch {
    return null;
  }
}

export function getUserById(userId: string): UserAccount | null {
  const r = getDb()
    .prepare("SELECT id, email, nome, role, tenant_id, ativo, criado_em, ultimo_login_em FROM users WHERE id = ?")
    .get(userId) as Record<string, unknown> | undefined;
  if (!r || !r.ativo) return null;
  return {
    id: String(r.id),
    email: String(r.email),
    nome: String(r.nome),
    role: r.role as RoleId,
    tenantId: r.tenant_id ? String(r.tenant_id) : null,
    ativo: Boolean(r.ativo),
    criadoEm: String(r.criado_em),
    ultimoLoginEm: r.ultimo_login_em ? String(r.ultimo_login_em) : null,
  };
}

export function countUsers(): number {
  const r = getDb().prepare("SELECT COUNT(*) AS n FROM users").get() as { n: number };
  return Number(r.n || 0);
}

export function getDemoQuickAccounts() {
  if (getEnvMode() !== "demo") return undefined;
  return [
    { email: "thomas@nyroh.local", nome: "Thomas Gabriel", role: "thomas" as RoleId, tenantId: null, label: "Thomas · Dono Nyroh" },
    { email: "kael@nyroh.local", nome: "Kael Coordenador", role: "kael" as RoleId, tenantId: null, label: "Kael · Coordenador" },
    { email: "raphael@nyroh.local", nome: "Raphael Operação", role: "raphael" as RoleId, tenantId: null, label: "Raphael · Pós-entrada" },
    { email: "luiz@nyroh.local", nome: "Luiz Sucesso", role: "luiz" as RoleId, tenantId: null, label: "Luiz · Pós-entrada" },
    { email: "vitor@nyroh.local", nome: "Vitor Aquisição", role: "vitor" as RoleId, tenantId: null, label: "Vitor · Aquisição" },
    { email: "dono@alphapeliculas.local", nome: "Marcos (Alpha Películas)", role: "cliente_dono" as RoleId, tenantId: "alpha-peliculas", label: "Cliente Dono · Alpha" },
    { email: "atendimento@alphapeliculas.local", nome: "Jéssica (Equipe Alpha)", role: "cliente_equipe" as RoleId, tenantId: "alpha-peliculas", label: "Equipe Cliente · Alpha" },
    { email: "dono@climafrio.local", nome: "Carlos (ClimaFrio)", role: "cliente_dono" as RoleId, tenantId: "climafrio-bh", label: "Cliente Dono · ClimaFrio" },
    { email: "auditor@nyroh.local", nome: "Auditor Independente", role: "auditor" as RoleId, tenantId: null, label: "Auditor · Leitura" },
  ];
}

export function getAuthSession(req: Request): AuthSession {
  const mode = getEnvMode();
  const envPass = Boolean(process.env.NYROH_ADMIN_PASSCODE?.trim());
  const needsSetup = countUsers() === 0;
  const header = req.headers.authorization || "";
  const token = header.startsWith("Bearer ") ? header.slice(7).trim() : "";
  const verified = token ? verifyToken(token) : null;
  const user = verified ? getUserById(verified.sub) : null;
  return {
    authenticated: Boolean(user),
    needsSetup,
    envMode: mode,
    envPasscodeActive: envPass,
    user,
    permissions: user ? ROLE_PERMISSIONS[user.role] || [] : [],
    demoQuickAccounts: getDemoQuickAccounts(),
  };
}

export interface AuthedRequest extends Request {
  authUser: UserAccount;
}

export function requireAuth(req: Request, res: Response, next: NextFunction): void {
  const session = getAuthSession(req);
  if (!session.authenticated || !session.user) {
    res.status(401).json({
      error: session.needsSetup
        ? "Configure o acesso inicial de Thomas antes de acessar o sistema."
        : "Faça login para acessar esta área.",
      needsSetup: session.needsSetup,
    });
    return;
  }
  (req as AuthedRequest).authUser = session.user;
  next();
}

export function requirePermission(permission: PermissionKey) {
  return (req: Request, res: Response, next: NextFunction): void => {
    const user = (req as AuthedRequest).authUser;
    if (!user || !hasPermission(user.role, permission)) {
      res.status(403).json({ error: `Acesso negado: seu papel (${user?.role || "nenhum"}) não possui permissão para ${permission}.` });
      return;
    }
    next();
  };
}

export function resolveAuthorizedTenantId(user: UserAccount, requestedTenantId?: string | null): string | null {
  if (user.role === "cliente_dono" || user.role === "cliente_equipe") {
    return user.tenantId; // Client roles are HARD-LOCKED to their own tenantId!
  }
  return requestedTenantId || null;
}

export function canAccessTenant(user: UserAccount, targetTenantId: string): boolean {
  if (user.role === "cliente_dono" || user.role === "cliente_equipe") {
    return user.tenantId === targetTenantId;
  }
  return true;
}

export function claimInitialAdmin(params: {
  email: string;
  nome: string;
  password: string;
  setupCode?: string;
}): { ok: true; token: string; user: UserAccount } | { ok: false; error: string } {
  const envPass = process.env.NYROH_ADMIN_PASSCODE?.trim();
  if (envPass) {
    const a = Buffer.from(params.setupCode || "");
    const b = Buffer.from(envPass);
    if (a.length !== b.length || !crypto.timingSafeEqual(a, b)) {
      return { ok: false, error: "Código de proteção NYROH_ADMIN_PASSCODE inválido." };
    }
  }
  if (countUsers() > 0) {
    return { ok: false, error: "O acesso inicial já foi configurado. Use o login." };
  }
  const db = getDb();
  const id = `u-${crypto.randomBytes(4).toString("hex")}`;
  const email = params.email.trim().toLowerCase();
  const now = new Date().toISOString();
  db.prepare(
    "INSERT INTO users (id, email, nome, role, tenant_id, password_hash, ativo, criado_em, ultimo_login_em) VALUES (?, ?, ?, 'thomas', NULL, ?, 1, ?, ?)"
  ).run(id, email, params.nome.trim() || "Thomas Gabriel", hashPassword(params.password), now, now);
  const user = getUserById(id)!;
  logAudit({
    tenantId: null,
    autorId: user.id,
    autorNome: user.nome,
    autorRole: user.role,
    acao: "initial_admin_claimed",
    entidade: "user",
    entidadeId: user.id,
    motivo: "Primeiro acesso de Thomas configurado com senha scrypt.",
  });
  return { ok: true, token: signToken(user), user };
}

export function loginWithEmail(email: string, password: string): { ok: true; token: string; user: UserAccount } | { ok: false; error: string } {
  const db = getDb();
  const r = db
    .prepare("SELECT * FROM users WHERE lower(email) = ? AND ativo = 1")
    .get(email.trim().toLowerCase()) as Record<string, unknown> | undefined;
  if (!r) {
    return { ok: false, error: "E-mail ou senha inválidos." };
  }
  if (!verifyPassword(password, String(r.password_hash))) {
    return { ok: false, error: "E-mail ou senha inválidos." };
  }
  const now = new Date().toISOString();
  db.prepare("UPDATE users SET ultimo_login_em = ? WHERE id = ?").run(now, String(r.id));
  const user = getUserById(String(r.id))!;
  logAudit({
    tenantId: user.tenantId,
    autorId: user.id,
    autorNome: user.nome,
    autorRole: user.role,
    acao: "login",
    entidade: "user",
    entidadeId: user.id,
    motivo: "Sessão autenticada com expiração de 12h.",
  });
  return { ok: true, token: signToken(user), user };
}

export function demoSwitchRole(email: string): { ok: true; token: string; user: UserAccount } | { ok: false; error: string } {
  if (getEnvMode() !== "demo") {
    return { ok: false, error: "Troca rápida de demonstração desativada em produção." };
  }
  const r = getDb()
    .prepare("SELECT id FROM users WHERE lower(email) = ? AND ativo = 1")
    .get(email.trim().toLowerCase()) as { id: string } | undefined;
  if (!r) return { ok: false, error: "Conta demo não encontrada." };
  const user = getUserById(r.id)!;
  return { ok: true, token: signToken(user), user };
}

export function createPasswordResetToken(email: string): { ok: boolean; resetToken?: string; message: string } {
  const r = getDb()
    .prepare("SELECT id, role, tenant_id, nome FROM users WHERE lower(email) = ? AND ativo = 1")
    .get(email.trim().toLowerCase()) as { id: string; role: RoleId; tenant_id: string | null; nome: string } | undefined;
  if (!r) {
    return { ok: true, message: "Se o e-mail existir, o código de recuperação foi gerado." };
  }
  const rawToken = crypto.randomBytes(16).toString("hex");
  const tokenHash = crypto.createHash("sha256").update(rawToken).digest("hex");
  const exp = new Date(Date.now() + 15 * 60 * 1000).toISOString();
  getDb()
    .prepare("INSERT INTO password_reset_tokens (id, user_id, token_hash, expires_at, used) VALUES (?, ?, ?, ?, 0)")
    .run(`rst-${crypto.randomBytes(4).toString("hex")}`, r.id, tokenHash, exp);
  logAudit({
    tenantId: r.tenant_id,
    autorId: r.id,
    autorNome: r.nome,
    autorRole: r.role,
    acao: "password_reset_requested",
    entidade: "user",
    entidadeId: r.id,
    motivo: "Token de recuperação gerado (expira em 15 min).",
  });
  return {
    ok: true,
    // In production SMTP would email this; only returned in demo mode for testing
    resetToken: getEnvMode() === "demo" ? rawToken : undefined,
    message: getEnvMode() === "demo"
      ? "Modo demo: código de recuperação gerado para teste local."
      : "Se o e-mail existir, enviamos as instruções de recuperação via e-mail configurado.",
  };
}

export function consumePasswordResetToken(rawToken: string, newPassword: string): { ok: boolean; error?: string } {
  const tokenHash = crypto.createHash("sha256").update(rawToken.trim()).digest("hex");
  const row = getDb()
    .prepare("SELECT * FROM password_reset_tokens WHERE token_hash = ? AND used = 0")
    .get(tokenHash) as Record<string, unknown> | undefined;
  if (!row || Date.now() > new Date(String(row.expires_at)).getTime()) {
    return { ok: false, error: "Código inválido ou expirado." };
  }
  getDb().prepare("UPDATE users SET password_hash = ? WHERE id = ?").run(hashPassword(newPassword), String(row.user_id));
  getDb().prepare("UPDATE password_reset_tokens SET used = 1 WHERE id = ?").run(String(row.id));
  return { ok: true };
}
