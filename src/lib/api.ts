import type { BootstrapPayload, ClientBrain, ScriptTestCase } from "../../shared/types.ts";

// Bearer token kept strictly in JS memory (never persisted in localStorage)
let sessionToken: string | null = null;

export function setSessionToken(token: string | null): void {
  sessionToken = token;
}

export function getSessionToken(): string | null {
  return sessionToken;
}

export class ApiError extends Error {
  status: number;
  needsAuth: boolean;
  details?: unknown;

  constructor(message: string, status: number, details?: unknown) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.needsAuth = status === 401;
    this.details = details;
  }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string> | undefined),
  };
  if (sessionToken) {
    headers.Authorization = `Bearer ${sessionToken}`;
  }
  const res = await fetch(path, { ...options, headers });
  const data = (await res.json().catch(() => ({}))) as Record<string, unknown>;
  if (!res.ok) {
    throw new ApiError(
      typeof data.error === "string" ? data.error : `Erro HTTP ${res.status}`,
      res.status,
      data
    );
  }
  return data as T;
}

export function formatBrl(value: number): string {
  return new Intl.NumberFormat("pt-BR", {
    style: "currency",
    currency: "BRL",
    minimumFractionDigits: Math.abs(value) < 10 && value !== 0 ? 2 : 0,
    maximumFractionDigits: Math.abs(value) < 10 ? 2 : 0,
  }).format(value);
}

export function formatBrlExact(value: number): string {
  return new Intl.NumberFormat("pt-BR", {
    style: "currency",
    currency: "BRL",
    minimumFractionDigits: 2,
    maximumFractionDigits: 4,
  }).format(value);
}

export function formatRelativeTime(iso: string | null): string {
  if (!iso) return "Nunca";
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return iso;
  const diffMin = Math.floor((Date.now() - date.getTime()) / 60000);
  if (diffMin < 1) return "agora";
  if (diffMin < 60) return `há ${diffMin} min`;
  const diffH = Math.floor(diffMin / 60);
  if (diffH < 24) return `há ${diffH} h`;
  const diffD = Math.floor(diffH / 24);
  return `há ${diffD} d`;
}

export function formatDateTime(iso: string | null): string {
  if (!iso) return "—";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleString("pt-BR", {
    day: "2-digit",
    month: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export const api = {
  bootstrap: () => request<BootstrapPayload>("/api/bootstrap"),

  setupAuth: async (email: string, password: string) => {
    const res = await request<{ ok: boolean; token: string; email: string }>("/api/auth/setup", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
    setSessionToken(res.token);
    return res;
  },

  loginAuth: async (password: string) => {
    const res = await request<{ ok: boolean; token: string; email: string }>("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ password }),
    });
    setSessionToken(res.token);
    return res;
  },

  decideApproval: (id: string, status: "aprovado" | "recusado") =>
    request<{ item: unknown; bootstrap: BootstrapPayload }>(`/api/approvals/${encodeURIComponent(id)}/decide`, {
      method: "POST",
      body: JSON.stringify({ status }),
    }),

  updateBrain: (tenantId: string, fields: Partial<ClientBrain> & { motivo?: string }) =>
    request<{ brain: ClientBrain; bootstrap: BootstrapPayload }>(`/api/brains/${encodeURIComponent(tenantId)}`, {
      method: "PUT",
      body: JSON.stringify(fields),
    }),

  updateAccess: (tenantId: string, canal: string, status: "conectado" | "pendente" | "sem_acesso") =>
    request<{ bootstrap: BootstrapPayload }>(`/api/brains/${encodeURIComponent(tenantId)}/access`, {
      method: "PATCH",
      body: JSON.stringify({ canal, status }),
    }),

  updateHours: (tenantId: string, horasHumanasMes: number, custoHoraHumanaBrl?: number) =>
    request<{ bootstrap: BootstrapPayload }>(`/api/tenants/${encodeURIComponent(tenantId)}/hours`, {
      method: "PATCH",
      body: JSON.stringify({ horasHumanasMes, custoHoraHumanaBrl }),
    }),

  resolveQueueJob: (jobId: string) =>
    request<{ bootstrap: BootstrapPayload }>(`/api/queue/${encodeURIComponent(jobId)}/resolve`, {
      method: "POST",
    }),

  assumeLead: (leadId: string) =>
    request<{ bootstrap: BootstrapPayload }>(`/api/leads/${encodeURIComponent(leadId)}/assume`, {
      method: "POST",
    }),

  sendLeadMessage: (leadId: string, texto: string, autor: "agente" | "humano" = "humano") =>
    request<{ windowCheck: Record<string, unknown>; bootstrap: BootstrapPayload }>(
      `/api/leads/${encodeURIComponent(leadId)}/message`,
      {
        method: "POST",
        body: JSON.stringify({ texto, autor }),
      }
    ),

  approveAssetsBatch: (tenantId: string, frente?: "site_seo_geo" | "social" | "reputacao") =>
    request<{ approved: number; bootstrap: BootstrapPayload }>("/api/assets/approve-batch", {
      method: "POST",
      body: JSON.stringify({ tenantId, frente }),
    }),

  requestReview: (tenantId: string, clienteNome: string) =>
    request<{ bootstrap: BootstrapPayload }>("/api/reputacao/request-review", {
      method: "POST",
      body: JSON.stringify({ tenantId, clienteNome }),
    }),

  runScript: (scriptId: string, payload: Record<string, unknown>) =>
    request<{ output: Record<string, unknown>; bootstrap: BootstrapPayload }>(
      `/api/scripts/run/${encodeURIComponent(scriptId)}`,
      {
        method: "POST",
        body: JSON.stringify(payload),
      }
    ),

  sandboxPromote: (payload: {
    nome: string;
    frente: string;
    descricao: string;
    codigo: string;
    testes: ScriptTestCase[];
  }) =>
    request<{
      script: unknown;
      sandbox: { passed: boolean; summary: string; results: Array<{ nome: string; ok: boolean; erro?: string }> };
      bootstrap: BootstrapPayload;
    }>("/api/scripts/sandbox-promote", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  rollbackScript: (scriptId: string) =>
    request<{ bootstrap: BootstrapPayload }>(`/api/scripts/${encodeURIComponent(scriptId)}/rollback`, {
      method: "POST",
    }),

  aiDiagnostico: (tenantId: string, url: string) =>
    request<{ siteChecks: Record<string, unknown>; ai: Record<string, unknown>; bootstrap: BootstrapPayload }>(
      "/api/ai/diagnostico",
      {
        method: "POST",
        body: JSON.stringify({ tenantId, url }),
      }
    ),

  aiOnboardingBrain: (tenantId: string, notes: string) =>
    request<{ extracted: Record<string, unknown>; bootstrap: BootstrapPayload }>("/api/ai/onboarding-brain", {
      method: "POST",
      body: JSON.stringify({ tenantId, notes }),
    }),

  aiSiteSeoGeo: (tenantId: string) =>
    request<{ data: Record<string, unknown>; qa: Record<string, unknown>; bootstrap: BootstrapPayload }>(
      "/api/ai/site-seo-geo",
      {
        method: "POST",
        body: JSON.stringify({ tenantId }),
      }
    ),

  aiSocialPack: (tenantId: string) =>
    request<{ data: Record<string, unknown>; bootstrap: BootstrapPayload }>("/api/ai/social-pack", {
      method: "POST",
      body: JSON.stringify({ tenantId }),
    }),

  aiTrafficAds: (tenantId: string) =>
    request<{ data: Record<string, unknown>; bootstrap: BootstrapPayload }>("/api/ai/traffic-ads", {
      method: "POST",
      body: JSON.stringify({ tenantId }),
    }),

  aiWhatsappReply: (leadId: string) =>
    request<{
      draft: { resposta: string; classificacao: string; precisaHumano: boolean; motivo: string };
      qa: { aprovado: boolean; avisos: string[] };
      bootstrap: BootstrapPayload;
    }>("/api/ai/whatsapp-reply", {
      method: "POST",
      body: JSON.stringify({ leadId }),
    }),

  aiAutocreateScript: (problema: string) =>
    request<{
      candidate: {
        nome: string;
        frente: string;
        descricao: string;
        codigo: string;
        testes: ScriptTestCase[];
      };
      sandbox: { passed: boolean; summary: string; results: Array<{ nome: string; ok: boolean; erro?: string }> };
      bootstrap: BootstrapPayload;
    }>("/api/ai/autocriar-script", {
      method: "POST",
      body: JSON.stringify({ problema }),
    }),

  resetDemo: () =>
    request<{ ok: boolean }>("/api/admin/reset-demo", {
      method: "POST",
    }),
};
