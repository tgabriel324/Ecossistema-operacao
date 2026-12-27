import type { Request, Response, NextFunction } from "express";
import type { PermissionKey, RoleId } from "../shared/types.ts";

export const ROLE_LABELS: Record<RoleId, string> = {
  thomas: "Thomas (Dono Nyroh)",
  kael: "Kael (Coordenador)",
  raphael: "Raphael (Operação & Sucesso)",
  luiz: "Luiz (Operação & Sucesso)",
  vitor: "Vitor (Aquisição)",
  cliente_dono: "Cliente Dono",
  cliente_equipe: "Equipe do Cliente",
  auditor: "Auditor (Somente leitura)",
  sistema: "Sistema (Scripts & Webhooks)",
};

export const ROLE_PERMISSIONS: Record<RoleId, PermissionKey[]> = {
  thomas: [
    "cockpit:read", "owner:read", "client_portal:read",
    "approvals:decide_client", "approvals:decide_internal",
    "leads:read", "leads:write", "leads:assume",
    "brain:read", "brain:write",
    "finance:read", "finance:write",
    "queue:read", "queue:write",
    "scripts:read", "scripts:run", "scripts:promote", "scripts:audit_approve",
    "agents:read", "agents:run",
    "content:read", "content:write", "content:approve",
    "campaigns:read", "campaigns:write",
    "integrations:read", "integrations:write",
    "support:read", "support:write",
    "audit:read", "quality:read", "quality:write",
    "ai:execute", "backup:manage",
    "lgpd:export", "lgpd:delete_request",
    "acquisition:read",
  ],
  kael: [
    "cockpit:read", "owner:read", "client_portal:read",
    "leads:read", "leads:write", "leads:assume",
    "brain:read", "brain:write",
    "finance:read",
    "queue:read", "queue:write",
    "scripts:read", "scripts:run", "scripts:promote",
    "agents:read", "agents:run",
    "content:read", "content:write",
    "campaigns:read", "campaigns:write",
    "integrations:read",
    "support:read", "support:write",
    "audit:read", "quality:read",
    "ai:execute",
    "acquisition:read",
  ],
  raphael: [
    "cockpit:read", "client_portal:read",
    "approvals:decide_internal",
    "leads:read", "leads:write", "leads:assume",
    "brain:read", "brain:write",
    "finance:read",
    "queue:read", "queue:write",
    "scripts:read", "scripts:run", "scripts:audit_approve",
    "agents:read",
    "content:read", "content:write", "content:approve",
    "campaigns:read",
    "integrations:read", "integrations:write",
    "support:read", "support:write",
    "audit:read", "quality:read", "quality:write",
    "ai:execute", "lgpd:export",
  ],
  luiz: [
    "cockpit:read", "client_portal:read",
    "approvals:decide_internal",
    "leads:read", "leads:write", "leads:assume",
    "brain:read", "brain:write",
    "finance:read",
    "queue:read", "queue:write",
    "scripts:read", "scripts:run", "scripts:audit_approve",
    "agents:read",
    "content:read", "content:write", "content:approve",
    "campaigns:read",
    "integrations:read", "integrations:write",
    "support:read", "support:write",
    "audit:read", "quality:read", "quality:write",
    "ai:execute", "lgpd:export",
  ],
  vitor: [
    "cockpit:read",
    "leads:read",
    "queue:read",
    "acquisition:read",
    "integrations:read",
  ],
  cliente_dono: [
    "client_portal:read",
    "approvals:decide_client",
    "leads:read", "leads:write", "leads:assume",
    "brain:read", "brain:write",
    "content:read", "content:approve",
    "campaigns:read",
    "support:read", "support:write",
    "lgpd:export", "lgpd:delete_request",
  ],
  cliente_equipe: [
    "client_portal:read",
    "leads:read", "leads:write", "leads:assume",
    "content:read",
    "support:read", "support:write",
  ],
  auditor: [
    "cockpit:read", "owner:read",
    "leads:read", "brain:read", "finance:read",
    "queue:read", "scripts:read", "scripts:audit_approve",
    "agents:read", "content:read", "campaigns:read",
    "integrations:read", "support:read",
    "audit:read", "quality:read",
  ],
  sistema: [
    "leads:write", "queue:write", "scripts:run", "agents:run",
    "finance:write", "audit:read",
  ],
};

export function hasPermission(role: RoleId, permission: PermissionKey): boolean {
  return ROLE_PERMISSIONS[role]?.includes(permission) ?? false;
}

/** Ações que só o Thomas decide, mesmo que outro papel decida o resto do que é interno. */
export const TIPOS_SO_THOMAS = new Set(["gastar", "apagar", "fechar", "mudar_preco", "desconto", "mensagem_sensivel"]);

export function podeDecidirAprovacao(role: RoleId, escopo: string, tipo: string): boolean {
  if (escopo === "cliente") return role === "cliente_dono";
  if (escopo !== "interno") return false;
  if (TIPOS_SO_THOMAS.has(tipo)) return role === "thomas";
  return hasPermission(role, "approvals:decide_internal");
}

export function isInternalRole(role: RoleId): boolean {
  return ["thomas", "kael", "raphael", "luiz", "vitor", "auditor", "sistema"].includes(role);
}

export function isClientRole(role: RoleId): boolean {
  return role === "cliente_dono" || role === "cliente_equipe";
}

// Simple fixed-window in-memory rate limiter (zero external dep)
const buckets = new Map<string, { count: number; resetAt: number }>();

export function rateLimit(options: { keyPrefix: string; max: number; windowMs: number }) {
  return (req: Request, res: Response, next: NextFunction): void => {
    const ip = req.ip || req.socket.remoteAddress || "unknown";
    const key = `${options.keyPrefix}:${ip}`;
    const now = Date.now();
    const curr = buckets.get(key);
    if (!curr || now > curr.resetAt) {
      buckets.set(key, { count: 1, resetAt: now + options.windowMs });
      next();
      return;
    }
    if (curr.count >= options.max) {
      const retrySec = Math.max(1, Math.ceil((curr.resetAt - now) / 1000));
      res.setHeader("Retry-After", String(retrySec));
      res.status(429).json({
        error: `Muitas requisições. Aguarde ${retrySec}s e tente novamente.`,
      });
      return;
    }
    curr.count += 1;
    next();
  };
}
