import crypto from "node:crypto";
import type { Request, Response, NextFunction } from "express";
import type { AuthSession, PermissionKey, RoleId, UserAccount } from "../shared/types.ts";
import { iguais, novoId, segredoSessao } from "./config.ts";
import { getDb, getEnvMode, hashPasswordSync, logAudit, runInTransaction } from "./db.ts";
import { mfaAtivo, mfaObrigatorio, verificarMfa } from "./mfa.ts";
import { hasPermission, ROLE_PERMISSIONS } from "./security.ts";

const MAX_FALHAS = 5;
const BLOQUEIO_MS = 15 * 60_000;
const HASH_FALSO = hashPasswordSync(crypto.randomBytes(16).toString("hex"));

/** "sessao" entra no sistema; "desafio" só serve para enviar o código da segunda etapa. */
type UsoToken = "sessao" | "desafio";

function versaoSessao(userId: string): number {
  const r = getDb().prepare("SELECT sessao_versao FROM users WHERE id = ?").get(userId) as { sessao_versao: number } | undefined;
  return Number(r?.sessao_versao ?? 0);
}

/** Derruba todas as sessões abertas da pessoa. */
export function encerrarSessoes(userId: string): void {
  getDb().prepare("UPDATE users SET sessao_versao = sessao_versao + 1 WHERE id = ?").run(userId);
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

export function signToken(
  user: { id: string; email: string; role: RoleId; tenantId: string | null },
  opcoes: { uso?: UsoToken; mfa?: boolean } = {}
): string {
  const uso = opcoes.uso ?? "sessao";
  const payload = Buffer.from(
    JSON.stringify({
      sub: user.id,
      email: user.email,
      role: user.role,
      tenantId: user.tenantId,
      uso,
      mfa: opcoes.mfa ?? false,
      v: versaoSessao(user.id),
      exp: Date.now() + (uso === "sessao" ? 12 * 60 * 60 * 1000 : 5 * 60 * 1000),
    })
  ).toString("base64url");
  const sig = crypto.createHmac("sha256", segredoSessao()).update(payload).digest("base64url");
  return `${payload}.${sig}`;
}

export function verifyToken(
  token: string,
  uso: UsoToken = "sessao"
): { sub: string; email: string; role: RoleId; tenantId: string | null; mfa: boolean } | null {
  const parts = token.split(".");
  if (parts.length !== 2) return null;
  const [payload, sig] = parts;
  if (!payload || !sig) return null;
  const expected = crypto.createHmac("sha256", segredoSessao()).update(payload).digest("base64url");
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
      uso?: UsoToken;
      mfa?: boolean;
      v?: number;
    };
    if (!parsed.sub || !parsed.email || !parsed.role || !parsed.exp || Date.now() > parsed.exp) return null;
    if (parsed.uso !== uso || parsed.v !== versaoSessao(parsed.sub)) return null;
    return {
      sub: parsed.sub,
      email: parsed.email,
      role: parsed.role,
      tenantId: parsed.tenantId ?? null,
      mfa: parsed.mfa === true,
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
  const pessoa = verified ? getUserById(verified.sub) : null;
  const mfaPendente = Boolean(pessoa && mfaObrigatorio(pessoa.role) && !verified!.mfa);
  // Sem a segunda etapa a sessão não abre nada além do cadastro dela.
  const user = mfaPendente ? null : pessoa;
  return {
    authenticated: Boolean(user),
    mfaPendente,
    mfaAtivo: user ? mfaAtivo(user.id) : false,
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

/** Quem ainda precisa cadastrar a segunda etapa entra só nas rotas dela. */
export function requireCadastroMfa(req: Request, res: Response, next: NextFunction): void {
  const header = req.headers.authorization || "";
  const verificado = header.startsWith("Bearer ") ? verifyToken(header.slice(7).trim()) : null;
  const user = verificado ? getUserById(verificado.sub) : null;
  if (!user) {
    res.status(401).json({ error: "Faça login para configurar a segunda etapa." });
    return;
  }
  (req as AuthedRequest).authUser = user;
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
  // Vitor cuida da aquisição da própria Nyroh, nunca da conta dos clientes.
  if (user.role === "vitor") return false;
  return true;
}

export function claimInitialAdmin(params: {
  email: string;
  nome: string;
  password: string;
  setupCode?: string;
}): { ok: true; token: string; user: UserAccount } | { ok: false; error: string } {
  const envPass = process.env.NYROH_ADMIN_PASSCODE?.trim();
  if (!envPass && getEnvMode() === "production") {
    return { ok: false, error: "Defina NYROH_ADMIN_PASSCODE no servidor antes do primeiro acesso." };
  }
  if (envPass && !iguais(params.setupCode || "", envPass)) {
    return { ok: false, error: "Código de proteção NYROH_ADMIN_PASSCODE inválido." };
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

export type ResultadoLogin =
  | { ok: true; token: string; user: UserAccount }
  | { ok: true; desafio: string }
  | { ok: false; error: string; bloqueado?: boolean };

function registrarFalha(userId: string, falhas: number): void {
  const bloquear = falhas + 1 >= MAX_FALHAS;
  getDb()
    .prepare("UPDATE users SET falhas_login = ?, bloqueado_ate = ? WHERE id = ?")
    .run(bloquear ? 0 : falhas + 1, bloquear ? new Date(Date.now() + BLOQUEIO_MS).toISOString() : null, userId);
}

const MSG_BLOQUEIO = "Muitas tentativas erradas. Tente de novo em 15 minutos ou recupere a senha.";

function abrirSessao(userId: string, mfa: boolean): { ok: true; token: string; user: UserAccount } {
  getDb()
    .prepare("UPDATE users SET ultimo_login_em = ?, falhas_login = 0, bloqueado_ate = NULL WHERE id = ?")
    .run(new Date().toISOString(), userId);
  const user = getUserById(userId)!;
  logAudit({
    tenantId: user.tenantId,
    autorId: user.id,
    autorNome: user.nome,
    autorRole: user.role,
    acao: "login",
    entidade: "user",
    entidadeId: user.id,
    motivo: mfa ? "Sessão aberta com senha e segunda etapa." : "Sessão aberta com senha.",
  });
  return { ok: true, token: signToken(user, { mfa }), user };
}

/** Segunda etapa do login: troca o desafio mais o código por uma sessão. */
export function concluirDesafio(desafio: string, codigo: string): ResultadoLogin {
  const v = verifyToken(desafio, "desafio");
  const user = v ? getUserById(v.sub) : null;
  if (!user) return { ok: false, error: "O prazo do código acabou. Entre com a senha de novo." };
  const r = getDb().prepare("SELECT falhas_login, bloqueado_ate FROM users WHERE id = ?").get(user.id) as { falhas_login: number; bloqueado_ate: string | null };
  if (r.bloqueado_ate && r.bloqueado_ate > new Date().toISOString()) return { ok: false, error: MSG_BLOQUEIO, bloqueado: true };
  if (!verificarMfa(user.id, codigo)) {
    registrarFalha(user.id, Number(r.falhas_login));
    return { ok: false, error: "Código errado ou já usado. Espere o próximo no aplicativo." };
  }
  return abrirSessao(user.id, true);
}

export function loginWithEmail(email: string, password: string): ResultadoLogin {
  const db = getDb();
  const r = db
    .prepare("SELECT * FROM users WHERE lower(email) = ? AND ativo = 1")
    .get(email.trim().toLowerCase()) as Record<string, unknown> | undefined;
  if (!r) {
    verifyPassword(password, HASH_FALSO); // mesmo tempo de resposta de um e-mail que existe
    return { ok: false, error: "E-mail ou senha inválidos." };
  }
  if (r.bloqueado_ate && String(r.bloqueado_ate) > new Date().toISOString()) {
    return { ok: false, error: MSG_BLOQUEIO, bloqueado: true };
  }
  if (!verifyPassword(password, String(r.password_hash))) {
    registrarFalha(String(r.id), Number(r.falhas_login));
    return { ok: false, error: "E-mail ou senha inválidos." };
  }
  const user = getUserById(String(r.id))!;
  if (mfaAtivo(user.id)) return { ok: true, desafio: signToken(user, { uso: "desafio" }) };
  return abrirSessao(user.id, false);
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

/** Gera um código de uso único, válido por 30 minutos. Códigos antigos da pessoa deixam de valer. */
export function gerarCodigoRecuperacao(userId: string, pedidoPor: UserAccount | null): string {
  const u = getDb().prepare("SELECT id, role, tenant_id, nome FROM users WHERE id = ? AND ativo = 1").get(userId) as
    | { id: string; role: RoleId; tenant_id: string | null; nome: string }
    | undefined;
  if (!u) throw new Error("Usuário não encontrado ou desativado.");
  const codigo = crypto.randomBytes(16).toString("hex");
  runInTransaction((db) => {
    db.prepare("UPDATE password_reset_tokens SET used = 1 WHERE user_id = ?").run(u.id);
    db.prepare("INSERT INTO password_reset_tokens (id, user_id, token_hash, expires_at, used) VALUES (?, ?, ?, ?, 0)").run(
      novoId("rst"),
      u.id,
      crypto.createHash("sha256").update(codigo).digest("hex"),
      new Date(Date.now() + 30 * 60_000).toISOString()
    );
  });
  logAudit({
    tenantId: u.tenant_id,
    autorId: pedidoPor?.id ?? u.id,
    autorNome: pedidoPor?.nome ?? u.nome,
    autorRole: pedidoPor?.role ?? u.role,
    acao: "password_reset_requested",
    entidade: "user",
    entidadeId: u.id,
    motivo: pedidoPor ? "Código de recuperação gerado por Thomas." : "Código de recuperação pedido na tela de login.",
  });
  return codigo;
}

export function idPorEmail(email: string): string | null {
  const r = getDb().prepare("SELECT id FROM users WHERE lower(email) = ? AND ativo = 1").get(email.trim().toLowerCase()) as { id: string } | undefined;
  return r?.id ?? null;
}

export function consumePasswordResetToken(rawToken: string, newPassword: string): { ok: boolean; error?: string } {
  const tokenHash = crypto.createHash("sha256").update(rawToken.trim()).digest("hex");
  const novoHash = hashPassword(newPassword);
  return runInTransaction((db) => {
    const row = db.prepare("SELECT * FROM password_reset_tokens WHERE token_hash = ? AND used = 0").get(tokenHash) as Record<string, unknown> | undefined;
    if (!row || Date.now() > new Date(String(row.expires_at)).getTime()) {
      return { ok: false, error: "Código inválido ou expirado." };
    }
    db.prepare("UPDATE password_reset_tokens SET used = 1 WHERE user_id = ?").run(String(row.user_id));
    db.prepare(
      "UPDATE users SET password_hash = ?, falhas_login = 0, bloqueado_ate = NULL, sessao_versao = sessao_versao + 1 WHERE id = ?"
    ).run(novoHash, String(row.user_id));
    return { ok: true };
  });
}
