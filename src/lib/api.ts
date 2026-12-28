import type { AuthSession, BootstrapPayload, ClientBrain, ScriptTestCase, UserAccount } from "../../shared/types.ts";

// Session Bearer token lives ONLY in JS memory (never localStorage)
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
  return `há ${Math.floor(diffH / 24)} d`;
}

export function formatDateTime(iso: string | null): string {
  if (!iso) return "nunca";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleString("pt-BR", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" });
}

export const api = {
  authStatus: () => request<AuthSession>("/api/auth/status"),
  bootstrap: () => request<BootstrapPayload>("/api/bootstrap"),

  setupAuth: async (payload: { email: string; nome: string; password: string; setupCode?: string }) => {
    const res = await request<{ ok: boolean; token: string; user: UserAccount }>("/api/auth/setup", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    setSessionToken(res.token);
    return res;
  },

  /** Devolve o desafio quando falta o código da segunda etapa. */
  loginAuth: async (email: string, password: string): Promise<{ desafio?: string }> => {
    const res = await request<{ ok: boolean; token?: string; desafio?: string }>("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
    if (res.token) setSessionToken(res.token);
    return { desafio: res.desafio };
  },
  mfaEntrar: async (desafio: string, codigo: string) => {
    const res = await request<{ token: string }>("/api/auth/mfa/entrar", { method: "POST", body: JSON.stringify({ desafio, codigo }) });
    setSessionToken(res.token);
  },
  mfaIniciar: () => request<{ segredo: string; qr: string }>("/api/auth/mfa/iniciar", { method: "POST", body: "{}" }),
  mfaConfirmar: async (codigo: string) => {
    const res = await request<{ token: string; reservas: string[] }>("/api/auth/mfa/confirmar", { method: "POST", body: JSON.stringify({ codigo }) });
    setSessionToken(res.token);
    return res.reservas;
  },
  codigoRecuperacao: (userId: string, tirarSegundaEtapa: boolean) =>
    request<{ codigo: string; validadeMin: number }>(`/api/users/${userId}/codigo-recuperacao`, { method: "POST", body: JSON.stringify({ tirarSegundaEtapa }) }),
  demoSwitch: async (email: string) => {
    const res = await request<{ ok: boolean; token: string; user: UserAccount }>("/api/auth/demo-switch", {
      method: "POST",
      body: JSON.stringify({ email }),
    });
    setSessionToken(res.token);
    return res;
  },

  requestPasswordReset: (email: string) =>
    request<{ ok: boolean; resetToken?: string; message: string }>("/api/auth/request-reset", {
      method: "POST",
      body: JSON.stringify({ email }),
    }),

  confirmPasswordReset: (token: string, newPassword: string) =>
    request<{ ok: boolean; message: string }>("/api/auth/confirm-reset", {
      method: "POST",
      body: JSON.stringify({ token, newPassword }),
    }),

  decideApproval: (id: string, status: "aprovado" | "ajuste_pedido" | "recusado", comentario?: string) =>
    request<{ ok: boolean; bootstrap: BootstrapPayload }>(`/api/approvals/${encodeURIComponent(id)}/decide`, {
      method: "POST",
      body: JSON.stringify({ status, comentario }),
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

  assumeLead: (leadId: string) =>
    request<{ bootstrap: BootstrapPayload }>(`/api/leads/${encodeURIComponent(leadId)}/assume`, {
      method: "POST",
    }),

  sendLeadMessage: (leadId: string, texto: string, sugestaoId?: string) =>
    request<{ envio: "enviada" | "registrada" | "falhou"; aviso: string | null; bootstrap: BootstrapPayload }>(
      `/api/leads/${encodeURIComponent(leadId)}/message`,
      { method: "POST", body: JSON.stringify({ texto, sugestaoId }) }
    ),

  recordLeadOutcome: (
    leadId: string,
    payload: { tipo: "orcamento" | "venda" | "perda"; valorBrl: number; descricao: string; motivo?: string }
  ) =>
    request<{ ok: boolean; bootstrap: BootstrapPayload }>(`/api/leads/${encodeURIComponent(leadId)}/outcome`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  approveAssetsBatch: (tenantId: string, frente?: "site_seo_geo" | "social" | "reputacao" | "reativacao") =>
    request<{ approved: number; bootstrap: BootstrapPayload }>("/api/assets/approve-batch", {
      method: "POST",
      body: JSON.stringify({ tenantId, frente }),
    }),

  reviewAsset: (assetId: string, status: "aprovado" | "ajuste_pedido", comentario?: string) =>
    request<{ ok: boolean; bootstrap: BootstrapPayload }>(`/api/assets/${encodeURIComponent(assetId)}/review`, {
      method: "POST",
      body: JSON.stringify({ status, comentario }),
    }),

  requestReview: (tenantId: string, clienteNome: string) =>
    request<{ ok: boolean; bootstrap: BootstrapPayload }>("/api/reputacao/request-review", {
      method: "POST",
      body: JSON.stringify({ tenantId, clienteNome }),
    }),

  createTicket: (payload: { tenantId: string; titulo: string; descricao: string; prioridade: "normal" | "alta" | "crise" }) =>
    request<{ id: string; bootstrap: BootstrapPayload }>("/api/support/tickets", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  replyTicket: (ticketId: string, payload: { texto: string; status?: "em_atendimento" | "escalado_thomas" | "resolvido" }) =>
    request<{ ok: boolean; bootstrap: BootstrapPayload }>(`/api/support/tickets/${encodeURIComponent(ticketId)}/reply`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  updateHours: (tenantId: string, horasHumanasMes: number) =>
    request<{ bootstrap: BootstrapPayload }>(`/api/tenants/${encodeURIComponent(tenantId)}/hours`, {
      method: "PATCH",
      body: JSON.stringify({ horasHumanasMes }),
    }),

  markPaymentPaid: (paymentId: string) =>
    request<{ bootstrap: BootstrapPayload }>(`/api/payments/${encodeURIComponent(paymentId)}/mark-paid`, {
      method: "POST",
    }),

  resolveQueueJob: (jobId: string) =>
    request<{ bootstrap: BootstrapPayload }>(`/api/queue/${encodeURIComponent(jobId)}/resolve`, {
      method: "POST",
    }),

  updateChecklist: (itemId: string, status: "sim" | "parcial" | "nao", evidencia?: string) =>
    request<{ bootstrap: BootstrapPayload }>(`/api/checklist/${encodeURIComponent(itemId)}`, {
      method: "PATCH",
      body: JSON.stringify({ status, evidencia }),
    }),

  runScript: (scriptId: string, payload: Record<string, unknown>) =>
    request<{ output: Record<string, unknown>; bootstrap: BootstrapPayload }>(
      `/api/scripts/run/${encodeURIComponent(scriptId)}`,
      { method: "POST", body: JSON.stringify(payload) }
    ),

  sandboxPromote: (payload: {
    nome: string;
    frente: string;
    descricao: string;
    codigo: string;
    testes: ScriptTestCase[];
  }) =>
    request<{ sandbox: { passed: boolean; summary: string }; id: string; bootstrap: BootstrapPayload }>(
      "/api/scripts/sandbox-promote",
      { method: "POST", body: JSON.stringify(payload) }
    ),

  auditApproveScript: (scriptId: string) =>
    request<{ ok: boolean; bootstrap: BootstrapPayload }>(`/api/scripts/${encodeURIComponent(scriptId)}/audit-approve`, {
      method: "POST",
    }),

  rollbackScript: (scriptId: string) =>
    request<{ ok: boolean; bootstrap: BootstrapPayload }>(`/api/scripts/${encodeURIComponent(scriptId)}/rollback`, {
      method: "POST",
    }),

  createBackup: () =>
    request<{ ok: boolean; backup: { fileName: string; bytes: number; createdAt: string }; aviso: string | null }>("/api/admin/backup", {
      method: "POST",
    }),

  resetDemo: () => request<{ ok: boolean }>("/api/admin/reset-demo", { method: "POST" }),

  exportLgpd: (tenantId: string) => request<Record<string, unknown>>(`/api/lgpd/export/${encodeURIComponent(tenantId)}`),

  requestLgpdDelete: (tenantId: string) =>
    request<{ ok: boolean; ticketId: string; bootstrap: BootstrapPayload }>(
      `/api/lgpd/delete-request/${encodeURIComponent(tenantId)}`,
      { method: "POST" }
    ),

  aiDiagnostico: (tenantId: string, url: string) =>
    request<{ siteChecks: Record<string, unknown>; ai: Record<string, unknown>; bootstrap: BootstrapPayload }>(
      "/api/ai/diagnostico",
      { method: "POST", body: JSON.stringify({ tenantId, url }) }
    ),

  aiOnboardingBrain: (tenantId: string, notes: string) =>
    request<{ extracted: Record<string, unknown>; bootstrap: BootstrapPayload }>("/api/ai/onboarding-brain", {
      method: "POST",
      body: JSON.stringify({ tenantId, notes }),
    }),

  aiSiteSeoGeo: (tenantId: string) =>
    request<{ data: Record<string, unknown>; bootstrap: BootstrapPayload }>("/api/ai/site-seo-geo", {
      method: "POST",
      body: JSON.stringify({ tenantId }),
    }),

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

  pedirSugestao: (leadId: string) =>
    request<{ bootstrap: BootstrapPayload }>(`/api/leads/${encodeURIComponent(leadId)}/sugestao`, { method: "POST", body: "{}" }),
  descartarSugestao: (leadId: string, id: string) =>
    request<{ bootstrap: BootstrapPayload }>(`/api/leads/${encodeURIComponent(leadId)}/sugestao/${encodeURIComponent(id)}/descartar`, { method: "POST", body: "{}" }),
  ajustarIa: (tenantId: string, corpo: { limiteBrl?: number; autonomia?: "sugerir" | "sozinha" }) =>
    request<{ bootstrap: BootstrapPayload }>(`/api/tenants/${encodeURIComponent(tenantId)}/ia`, { method: "PATCH", body: JSON.stringify(corpo) }),
  ligarCanal: (provider: string, contaExterna: string, tenantId: string) =>
    request<{ bootstrap: BootstrapPayload }>("/api/canais", { method: "POST", body: JSON.stringify({ provider, contaExterna, tenantId }) }),
  decidirRegra: (id: string, corpo: { estado: "aprovada"; regra: string } | { estado: "recusada" }) =>
    request<{ bootstrap: BootstrapPayload }>(`/api/regras-nicho/${encodeURIComponent(id)}/decidir`, { method: "POST", body: JSON.stringify(corpo) }),
  reenviarEvento: (id: string) => request<{ bootstrap: BootstrapPayload }>(`/api/eventos/${encodeURIComponent(id)}/reenviar`, { method: "POST", body: "{}" }),
  reprocessarWebhook: (id: string) =>
    request<{ ok: boolean; bootstrap: BootstrapPayload }>(`/api/webhook-events/${encodeURIComponent(id)}/reprocessar`, { method: "POST", body: "{}" }),
  pedirPublicacao: (id: string, url: string) =>
    request<{ bootstrap: BootstrapPayload }>(`/api/site-pages/${encodeURIComponent(id)}/pedir-publicacao`, { method: "POST", body: JSON.stringify({ url }) }),
  marcarNoAr: (id: string) => request<{ bootstrap: BootstrapPayload }>(`/api/site-pages/${encodeURIComponent(id)}/no-ar`, { method: "POST", body: "{}" }),

  aiAutocreateScript: (problema: string) =>
    request<{
      candidate: { nome: string; frente: string; descricao: string; codigo: string; testes: ScriptTestCase[] };
      sandbox: { passed: boolean; summary: string };
      bootstrap: BootstrapPayload;
    }>("/api/ai/autocriar-script", { method: "POST", body: JSON.stringify({ problema }) }),

  runWorkerNow: () =>
    request<{ ok: boolean; summary: Record<string, unknown>; bootstrap: BootstrapPayload }>("/api/admin/worker-run", {
      method: "POST",
    }),

  createTenant: (payload: {
    nome: string;
    marca?: string;
    nicho: "pelicula" | "refrigeracao" | "beleza";
    cidade: string;
    plano: "operacao_1000" | "downsell_380";
    verbaAnuncioBrl: number;
    siteUrl?: string;
    whatsappDisplay?: string;
  }) =>
    request<{ ok: boolean; id: string; bootstrap: BootstrapPayload }>("/api/tenants", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  updateOnboarding: (tenantId: string, etapaOnboarding: number, status?: "onboarding" | "ativo" | "pausado" | "risco") =>
    request<{ ok: boolean; bootstrap: BootstrapPayload }>(`/api/tenants/${encodeURIComponent(tenantId)}/onboarding`, {
      method: "PATCH",
      body: JSON.stringify({ etapaOnboarding, status }),
    }),

  createUser: (payload: {
    email: string;
    nome: string;
    role: UserAccount["role"];
    tenantId: string | null;
    password: string;
  }) =>
    request<{ ok: boolean; id: string; bootstrap: BootstrapPayload }>("/api/users", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  setUserActive: (userId: string, ativo: boolean) =>
    request<{ ok: boolean; bootstrap: BootstrapPayload }>(`/api/users/${encodeURIComponent(userId)}/status`, {
      method: "PATCH",
      body: JSON.stringify({ ativo }),
    }),

  markNotificationRead: (id: string) =>
    request<{ ok: boolean; bootstrap: BootstrapPayload }>(`/api/notifications/${encodeURIComponent(id)}/read`, {
      method: "POST",
    }),

  uploadFile: (payload: {
    tenantId: string;
    categoria: "diagnostico" | "criativo" | "relatorio" | "contrato" | "comprovante" | "logo" | "foto_real";
    titulo: string;
    resumo?: string;
    fileName: string;
    mimeType: string;
    base64Data: string;
  }) =>
    request<{ ok: boolean; id: string; bootstrap: BootstrapPayload }>("/api/files/upload", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  downloadFile: async (fileId: string, fallbackName: string) => {
    const headers: Record<string, string> = {};
    if (sessionToken) headers.Authorization = `Bearer ${sessionToken}`;
    const res = await fetch(`/api/files/${encodeURIComponent(fileId)}/download`, { headers });
    if (!res.ok) {
      const err = (await res.json().catch(() => ({}))) as { error?: string };
      throw new ApiError(err.error || `Erro HTTP ${res.status}`, res.status);
    }
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = fallbackName;
    a.click();
    URL.revokeObjectURL(url);
  },

  createAsset: (payload: {
    tenantId: string;
    frente: "site_seo_geo" | "social" | "reputacao" | "reativacao";
    tipo: "landing" | "schema_jsonld" | "reels_roteiro" | "carrossel" | "post" | "pedido_avaliacao" | "reativacao_msg";
    titulo: string;
    resumo: string;
    conteudo: string;
  }) =>
    request<{ ok: boolean; id: string; qa: { aprovado: boolean; avisos: string[] }; bootstrap: BootstrapPayload }>(
      "/api/assets",
      { method: "POST", body: JSON.stringify(payload) }
    ),

  updateAsset: (
    assetId: string,
    payload: {
      titulo?: string;
      resumo?: string;
      conteudo?: string;
      status?: "rascunho" | "ajuste_pedido" | "aprovado" | "publicado";
    }
  ) =>
    request<{ ok: boolean; qa: { aprovado: boolean; avisos: string[] }; bootstrap: BootstrapPayload }>(
      `/api/assets/${encodeURIComponent(assetId)}`,
      { method: "PATCH", body: JSON.stringify(payload) }
    ),

  createWorkOrder: (payload: {
    tenantId: string;
    leadId?: string | null;
    titulo: string;
    responsavel: string;
    prazo: string;
  }) =>
    request<{ ok: boolean; id: string; bootstrap: BootstrapPayload }>("/api/work-orders", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  updateWorkOrderStatus: (id: string, status: "aberta" | "em_andamento" | "concluida" | "cancelada") =>
    request<{ ok: boolean; bootstrap: BootstrapPayload }>(`/api/work-orders/${encodeURIComponent(id)}`, {
      method: "PATCH",
      body: JSON.stringify({ status }),
    }),
};

