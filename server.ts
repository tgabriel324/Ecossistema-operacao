import path from "node:path";
import fs from "node:fs";
import crypto from "node:crypto";
import express from "express";
import { z } from "zod";
import { createServer as createViteServer } from "vite";
import {
  ACTIVE_MODEL,
  aiAutocreateScript,
  aiDiagnoseClient,
  aiDraftWhatsappReply,
  aiExtractBrain,
  aiGenerateSiteCopy,
  aiGenerateSocialPack,
  aiGenerateTrafficAds,
  isAiConfigured,
} from "./server/ai.ts";
import {
  canAccessTenant,
  claimInitialAdmin,
  consumePasswordResetToken,
  createPasswordResetToken,
  demoSwitchRole,
  getAuthSession,
  loginWithEmail,
  requireAuth,
  requirePermission,
  type AuthedRequest,
} from "./server/auth.ts";
import {
  backupDatabase,
  computeAllMargins,
  getDb,
  getEnvMode,
  getOrganization,
  listAgents,
  listApprovals,
  listAuditLogs,
  listCampaigns,
  listClientBrains,
  listContentAssets,
  listContracts,
  listCostLedger,
  listDiagnoses,
  listFiles,
  listLeads,
  listLosses,
  listMasterChecklist,
  listNicheBrains,
  listNotifications,
  listPayments,
  listQueueJobs,
  listQuotes,
  listReviews,
  listSales,
  listScripts,
  listSitePages,
  listSupportTickets,
  listTenants,
  listUsersPublic,
  listVariablesHistory,
  listWebhookEvents,
  listWorkOrders,
  hashPasswordSync,
  logAudit,
  resetDemoDatabase,
  runInTransaction,
} from "./server/db.ts";
import { listIntegrationsStatus } from "./server/integrations.ts";
import { runInSandbox } from "./server/sandbox.ts";
import { isClientRole, rateLimit } from "./server/security.ts";
import {
  runAuditorGuardiao,
  runCalculadoraMargem,
  runDedupFila,
  runDiagnosticoSite,
  runValidadorSchemaGeo,
  runVigiaTrafego,
} from "./server/scripts-pool.ts";
import { resolveUploadPath, saveValidatedUpload } from "./server/uploads.ts";
import { getLastWorkerStatus, runWorkerTick, startBackgroundWorker } from "./server/worker.ts";
import { FONTE_UNICA, precoPlanoBrl } from "./shared/nyroh-fonte-unica.ts";
import { placarDinheiro, resumoIntegracaoNyroh, whatsappPodeResponder } from "./server/nyroh-integracao.ts";
import type { BootstrapPayload, ClientPortalBootstrap, InternalBootstrap, NicheId, RoleId, ScriptTestCase, UserAccount } from "./shared/types.ts";

const app = express();
const PORT = Number(process.env.PORT || 3000);
const HOST = process.env.HOST || "0.0.0.0";

const standardJsonParser = express.json({ limit: "256kb" });
const uploadJsonParser = express.json({ limit: "8mb" });
app.use((req, res, next) => {
  if (req.path === "/api/files/upload") {
    uploadJsonParser(req, res, next);
    return;
  }
  standardJsonParser(req, res, next);
});
app.use((_req, res, next) => {
  res.setHeader("X-Content-Type-Options", "nosniff");
  res.setHeader("X-Frame-Options", "SAMEORIGIN");
  res.setHeader("Cache-Control", "no-store");
  next();
});

function makeId(prefix: string): string {
  return `${prefix}-${crypto.randomBytes(4).toString("hex")}`;
}

function userOf(req: express.Request): UserAccount {
  return (req as AuthedRequest).authUser;
}

function buildBootstrapForUser(req: express.Request, user: UserAccount): BootstrapPayload {
  const auth = getAuthSession(req);
  if (isClientRole(user.role)) {
    const tid = user.tenantId;
    if (!tid) throw new Error("Usuário cliente sem tenant vinculado.");
    const tenant = listTenants(tid)[0];
    const brain = listClientBrains(tid)[0];
    const payload: ClientPortalBootstrap = {
      mode: "client",
      auth,
      tenant,
      contract: listContracts(tid)[0] || null,
      payments: listPayments(tid),
      brain,
      approvals: listApprovals(tid, "cliente"),
      leads: listLeads(tid),
      quotes: listQuotes(tid),
      sales: listSales(tid),
      losses: listLosses(tid),
      workOrders: listWorkOrders(tid),
      contentAssets: listContentAssets(tid),
      campaigns: listCampaigns(tid),
      sitePages: listSitePages(tid),
      reviews: listReviews(tid),
      files: listFiles(tid),
      supportTickets: listSupportTickets(tid),
      diagnoses: listDiagnoses(tid),
      integrations: listIntegrationsStatus(tid),
      notifications: listNotifications(tid),
      aiConfigured: isAiConfigured(),
    };
    return payload;
  }

  // Internal roles (Thomas, Kael, Raphael, Luiz, Vitor, Auditor)
  const showFinance = ["thomas", "kael", "raphael", "luiz", "auditor"].includes(user.role);
  const showAudit = ["thomas", "kael", "raphael", "luiz", "auditor"].includes(user.role);
  const payload: InternalBootstrap = {
    mode: "internal",
    auth,
    organization: getOrganization(),
    tenants: listTenants(),
    users: user.role === "thomas" || user.role === "auditor" ? listUsersPublic() : [],
    contracts: showFinance ? listContracts() : [],
    payments: showFinance ? listPayments() : [],
    clientBrains: listClientBrains(),
    nicheBrains: listNicheBrains(),
    integrations: listIntegrationsStatus(null),
    leads: listLeads(),
    quotes: listQuotes(),
    sales: listSales(),
    losses: listLosses(),
    workOrders: listWorkOrders(),
    queueJobs: listQueueJobs(),
    agents: user.role === "vitor" ? [] : listAgents(),
    scriptsLibrary: user.role === "vitor" ? [] : listScripts(),
    contentAssets: listContentAssets(),
    campaigns: listCampaigns(),
    sitePages: listSitePages(),
    reviews: listReviews(),
    approvals: listApprovals(),
    files: listFiles(),
    auditLogs: showAudit ? listAuditLogs(80) : [],
    costLedger: showFinance ? listCostLedger() : [],
    supportTickets: listSupportTickets(),
    notifications: listNotifications(),
    variablesHistory: showAudit ? listVariablesHistory(60) : [],
    diagnoses: listDiagnoses(),
    webhookEvents: showAudit ? listWebhookEvents(40) : [],
    masterChecklist: listMasterChecklist(),
    marginReports: showFinance ? computeAllMargins() : [],
    aiConfigured: isAiConfigured(),
    activeModel: ACTIVE_MODEL,
    workerStatus: getLastWorkerStatus(),
  };
  return payload;
}

// --- Public Health & Auth Status (ZERO client/internal data leaked!) ---
app.get("/api/health", (_req, res) => {
  getDb(); // ensures schema ready
  res.json({
    ok: true,
    envMode: getEnvMode(),
    dbEngine: "node:sqlite",
    aiConfigured: isAiConfigured(),
  });
});

app.get("/api/auth/status", (req, res) => {
  res.json(getAuthSession(req));
});

// --- Auth Routes (rate-limited) ---
const authLimiter = rateLimit({ keyPrefix: "auth", max: 25, windowMs: 60_000 });
const aiLimiter = rateLimit({ keyPrefix: "ai", max: 15, windowMs: 60_000 });
const scriptLimiter = rateLimit({ keyPrefix: "script", max: 40, windowMs: 60_000 });
const webhookLimiter = rateLimit({ keyPrefix: "webhook", max: 60, windowMs: 60_000 });

app.post("/api/auth/setup", authLimiter, (req, res) => {
  const parsed = z
    .object({
      email: z.string().email("E-mail inválido."),
      nome: z.string().min(2).max(120).optional().default("Thomas Gabriel"),
      password: z.string().min(6, "Senha deve ter pelo menos 6 caracteres."),
      setupCode: z.string().optional(),
    })
    .safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: parsed.error.issues[0]?.message || "Dados inválidos." });
    return;
  }
  const result = claimInitialAdmin(parsed.data);
  if (!result.ok) {
    res.status(409).json({ error: result.error });
    return;
  }
  res.status(201).json({ ok: true, token: result.token, user: result.user });
});

app.post("/api/auth/login", authLimiter, (req, res) => {
  const parsed = z
    .object({
      email: z.string().email("Informe um e-mail válido."),
      password: z.string().min(1, "Informe a senha."),
    })
    .safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: parsed.error.issues[0]?.message || "Credenciais inválidas." });
    return;
  }
  const result = loginWithEmail(parsed.data.email, parsed.data.password);
  if (!result.ok) {
    res.status(401).json({ error: result.error });
    return;
  }
  res.json({ ok: true, token: result.token, user: result.user });
});

app.post("/api/auth/demo-switch", authLimiter, (req, res) => {
  if (getEnvMode() !== "demo") {
    res.status(403).json({ error: "Indisponível em produção." });
    return;
  }
  const parsed = z.object({ email: z.string().email() }).safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "E-mail inválido." });
    return;
  }
  const result = demoSwitchRole(parsed.data.email);
  if (!result.ok) {
    res.status(404).json({ error: result.error });
    return;
  }
  res.json({ ok: true, token: result.token, user: result.user });
});

app.post("/api/auth/request-reset", authLimiter, (req, res) => {
  const parsed = z.object({ email: z.string().email() }).safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Informe um e-mail válido." });
    return;
  }
  res.json(createPasswordResetToken(parsed.data.email));
});

app.post("/api/auth/confirm-reset", authLimiter, (req, res) => {
  const parsed = z
    .object({
      token: z.string().min(8),
      newPassword: z.string().min(6, "Nova senha deve ter pelo menos 6 caracteres."),
    })
    .safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: parsed.error.issues[0]?.message || "Dados inválidos." });
    return;
  }
  const result = consumePasswordResetToken(parsed.data.token, parsed.data.newPassword);
  if (!result.ok) {
    res.status(400).json({ error: result.error });
    return;
  }
  res.json({ ok: true, message: "Senha redefinida com sucesso." });
});

// --- PROTECTED Bootstrap (strictly RBAC & tenant scoped!) ---
// Fonte única Nyroh, leitura interna autenticada, sem dado de cliente.
app.get("/api/nyroh/fonte-unica", requireAuth, (req, res) => {
  if (isClientRole(userOf(req).role)) {
    res.status(403).json({ error: "Apenas a equipe interna Nyroh." });
    return;
  }
  const pagamentos = listPayments();
  const placar = placarDinheiro({
    gastoCentavos: Math.round(listCostLedger().reduce((s, c) => s + Number(c.custoBrl || 0), 0) * 100),
    conversas: listLeads().length,
    conversasQualificadas: listLeads().filter((l) => l.status === "quente").length,
    orcamentos: listQuotes().length,
    vendas: listSales().length,
    receitaCentavos: Math.round(pagamentos.filter((p) => p.status === "pago").reduce((s, p) => s + Number(p.valorBrl || 0), 0) * 100),
    inadimplenciaCentavos: Math.round(pagamentos.filter((p) => p.status === "atrasado").reduce((s, p) => s + Number(p.valorBrl || 0), 0) * 100),
  });
  res.json({ ok: true, fonte: FONTE_UNICA, integracao: resumoIntegracaoNyroh(), placar });
});

app.get("/api/bootstrap", requireAuth, (req, res) => {
  const user = userOf(req);
  res.json(buildBootstrapForUser(req, user));
});

// --- Approvals (Falha fechada — client & internal scopes) ---
app.post("/api/approvals/:id/decide", requireAuth, (req, res) => {
  const user = userOf(req);
  const parsed = z
    .object({
      status: z.enum(["aprovado", "ajuste_pedido", "recusado"]),
      comentario: z.string().max(600).optional(),
    })
    .safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Status inválido." });
    return;
  }
  const id = String(req.params.id);
  const row = getDb().prepare("SELECT * FROM approvals WHERE id = ?").get(id) as Record<string, unknown> | undefined;
  if (!row) {
    res.status(404).json({ error: "Decisão não encontrada." });
    return;
  }
  const tenantId = String(row.tenant_id);
  const escopo = String(row.escopo);
  if (!canAccessTenant(user, tenantId)) {
    res.status(403).json({ error: "Isolamento violado: você não pode decidir por outra empresa." });
    return;
  }
  if (user.role === "auditor" || user.role === "cliente_equipe" || user.role === "vitor") {
    res.status(403).json({ error: "Seu papel não tem permissão para aprovar decisões." });
    return;
  }
  if (escopo === "interno" && isClientRole(user.role)) {
    res.status(403).json({ error: "Aprovação interna exclusiva da Nyroh." });
    return;
  }

  const now = new Date().toISOString();
  const prevStatus = String(row.status);
  runInTransaction((db) => {
    db.prepare("UPDATE approvals SET status = ?, comentario = ?, decidido_por = ?, decidido_em = ? WHERE id = ?").run(
      parsed.data.status,
      parsed.data.comentario || null,
      `${user.nome} (${user.role})`,
      now,
      id
    );
    db.prepare(
      "INSERT INTO variables_history (id, tenant_id, chave, camada, valor_anterior, valor_novo, versao, autor, motivo, criado_em) VALUES (?, ?, ?, 'cliente', ?, ?, ?, ?, ?, ?)"
    ).run(
      makeId("vh"),
      tenantId,
      `aprovacao.${String(row.tipo)}.${String(row.numero)}`,
      prevStatus,
      parsed.data.status,
      Number(row.numero),
      user.nome,
      parsed.data.comentario || `${String(row.titulo)} — gravado e relido no SQLite`,
      now
    );
  });

  logAudit({
    tenantId,
    autorId: user.id,
    autorNome: user.nome,
    autorRole: user.role,
    acao: `approval_${parsed.data.status}`,
    entidade: "approval",
    entidadeId: id,
    antes: { status: prevStatus },
    depois: { status: parsed.data.status, comentario: parsed.data.comentario || null },
    motivo: String(row.titulo),
  });

  res.json({ ok: true, bootstrap: buildBootstrapForUser(req, user) });
});

// --- Client Brain update ---
app.put("/api/brains/:tenantId", requireAuth, requirePermission("brain:write"), (req, res) => {
  const user = userOf(req);
  const tenantId = String(req.params.tenantId);
  if (!canAccessTenant(user, tenantId)) {
    res.status(403).json({ error: "Acesso negado a outro cliente." });
    return;
  }
  const parsed = z
    .object({
      servicos: z.array(z.string().min(1)).max(25).optional(),
      faixaPreco: z.string().max(180).optional(),
      cidadesBairros: z.array(z.string().min(1)).max(35).optional(),
      capacidadeDiaria: z.string().max(180).optional(),
      horarios: z.string().max(180).optional(),
      garantia: z.string().max(260).optional(),
      formaPagamento: z.string().max(200).optional(),
      tomDeVoz: z.string().max(320).optional(),
      regrasComerciais: z.string().max(320).optional(),
      podeResponderSozinho: z.array(z.string().min(1)).max(20).optional(),
      exigeAprovacao: z.array(z.string().min(1)).max(20).optional(),
      nuncaPrometer: z.array(z.string().min(1)).max(20).optional(),
      responsavelLeadQuente: z.string().max(120).optional(),
      motivo: z.string().max(200).optional(),
    })
    .safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Campos inválidos para o Cérebro do Cliente." });
    return;
  }

  const curr = listClientBrains(tenantId)[0];
  if (!curr) {
    res.status(404).json({ error: "Cliente não encontrado." });
    return;
  }
  const { motivo, ...fields } = parsed.data;
  const updated = {
    ...curr,
    ...fields,
    versao: curr.versao + 1,
    atualizadoEm: new Date().toISOString(),
  };

  runInTransaction((db) => {
    db.prepare("UPDATE client_brains SET versao = ?, atualizado_em = ?, payload_json = ? WHERE tenant_id = ?").run(
      updated.versao,
      updated.atualizadoEm,
      JSON.stringify(updated),
      tenantId
    );
    db.prepare(
      "INSERT INTO variables_history (id, tenant_id, chave, camada, valor_anterior, valor_novo, versao, autor, motivo, criado_em) VALUES (?, ?, 'cerebro.cliente', 'cliente', ?, ?, ?, ?, ?, ?)"
    ).run(
      makeId("vh"),
      tenantId,
      `v${curr.versao}`,
      `v${updated.versao}`,
      updated.versao,
      user.nome,
      motivo || "Atualização do Cérebro do Cliente",
      updated.atualizadoEm
    );
  });

  logAudit({
    tenantId,
    autorId: user.id,
    autorNome: user.nome,
    autorRole: user.role,
    acao: "brain_updated",
    entidade: "client_brain",
    entidadeId: tenantId,
    antes: { versao: curr.versao },
    depois: { versao: updated.versao },
    motivo: motivo || "Atualização de informações essenciais",
  });

  res.json({ brain: updated, bootstrap: buildBootstrapForUser(req, user) });
});

app.patch("/api/brains/:tenantId/access", requireAuth, requirePermission("brain:write"), (req, res) => {
  const user = userOf(req);
  const tenantId = String(req.params.tenantId);
  if (!canAccessTenant(user, tenantId)) {
    res.status(403).json({ error: "Acesso negado a outro cliente." });
    return;
  }
  const parsed = z
    .object({ canal: z.string().min(1), status: z.enum(["conectado", "pendente", "sem_acesso"]) })
    .safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Parâmetros inválidos." });
    return;
  }
  const curr = listClientBrains(tenantId)[0];
  if (!curr) {
    res.status(404).json({ error: "Cérebro não encontrado." });
    return;
  }
  const updated = {
    ...curr,
    atualizadoEm: new Date().toISOString(),
    acessosOficiais: curr.acessosOficiais.map((a) =>
      a.canal === parsed.data.canal ? { ...a, status: parsed.data.status } : a
    ),
  };
  getDb()
    .prepare("UPDATE client_brains SET atualizado_em = ?, payload_json = ? WHERE tenant_id = ?")
    .run(updated.atualizadoEm, JSON.stringify(updated), tenantId);

  logAudit({
    tenantId,
    autorId: user.id,
    autorNome: user.nome,
    autorRole: user.role,
    acao: "official_access_updated",
    entidade: "client_brain",
    entidadeId: tenantId,
    depois: parsed.data,
    motivo: `Acesso ${parsed.data.canal} -> ${parsed.data.status}`,
  });

  res.json({ bootstrap: buildBootstrapForUser(req, user) });
});

// --- Leads, Messages, Quotes, Sales, Losses ---
app.post("/api/leads/:leadId/assume", requireAuth, requirePermission("leads:assume"), (req, res) => {
  const user = userOf(req);
  const leadId = String(req.params.leadId);
  const row = getDb().prepare("SELECT tenant_id, assumido_por_humano FROM leads WHERE id = ?").get(leadId) as
    | { tenant_id: string; assumido_por_humano: number }
    | undefined;
  if (!row) {
    res.status(404).json({ error: "Lead não encontrado." });
    return;
  }
  if (!canAccessTenant(user, row.tenant_id)) {
    res.status(403).json({ error: "Acesso negado a lead de outra empresa." });
    return;
  }
  getDb().prepare("UPDATE leads SET assumido_por_humano = 1, responsavel = ? WHERE id = ?").run(user.nome, leadId);
  logAudit({
    tenantId: row.tenant_id,
    autorId: user.id,
    autorNome: user.nome,
    autorRole: user.role,
    acao: "lead_assumed",
    entidade: "lead",
    entidadeId: leadId,
    antes: { assumidoPorHumano: Boolean(row.assumido_por_humano) },
    depois: { assumidoPorHumano: true, responsavel: user.nome },
    motivo: "Lead quente assumido manualmente",
  });
  res.json({ bootstrap: buildBootstrapForUser(req, user) });
});

app.post("/api/leads/:leadId/message", requireAuth, requirePermission("leads:write"), (req, res) => {
  const user = userOf(req);
  const leadId = String(req.params.leadId);
  const parsed = z
    .object({
      texto: z.string().min(1).max(2000),
      autor: z.enum(["agente", "humano"]).optional().default("humano"),
    })
    .safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Mensagem inválida." });
    return;
  }
  const row = getDb().prepare("SELECT tenant_id, ultima_msg_cliente_em FROM leads WHERE id = ?").get(leadId) as
    | { tenant_id: string; ultima_msg_cliente_em: string }
    | undefined;
  if (!row) {
    res.status(404).json({ error: "Lead não encontrado." });
    return;
  }
  if (!canAccessTenant(user, row.tenant_id)) {
    res.status(403).json({ error: "Acesso negado a conversa de outra empresa." });
    return;
  }
  const windowCheck = runDedupFila({
    dedupKey: `${leadId}:${parsed.data.texto.slice(0, 24)}`,
    chavesExistentes: [],
    ultimaMsgClienteIso: row.ultima_msg_cliente_em,
  });
  const now = new Date();
  const hora = now.toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" });
  getDb()
    .prepare("INSERT INTO messages (id, lead_id, tenant_id, autor, texto, hora, external_id, criado_em) VALUES (?, ?, ?, ?, ?, ?, NULL, ?)")
    .run(makeId("msg"), leadId, row.tenant_id, parsed.data.autor, parsed.data.texto, hora, now.toISOString());
  if (parsed.data.autor === "humano") {
    getDb().prepare("UPDATE leads SET assumido_por_humano = 1, responsavel = ? WHERE id = ?").run(user.nome, leadId);
  }
  res.json({ windowCheck, bootstrap: buildBootstrapForUser(req, user) });
});

app.post("/api/leads/:leadId/outcome", requireAuth, requirePermission("leads:write"), (req, res) => {
  const user = userOf(req);
  const leadId = String(req.params.leadId);
  const parsed = z
    .object({
      tipo: z.enum(["orcamento", "venda", "perda"]),
      valorBrl: z.number().min(0).max(1_000_000),
      descricao: z.string().min(2).max(400),
      motivoPerda: z.string().max(180).optional(),
    })
    .safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Dados de fechamento inválidos." });
    return;
  }
  const row = getDb().prepare("SELECT * FROM leads WHERE id = ?").get(leadId) as Record<string, unknown> | undefined;
  if (!row) {
    res.status(404).json({ error: "Lead não encontrado." });
    return;
  }
  const tenantId = String(row.tenant_id);
  if (!canAccessTenant(user, tenantId)) {
    res.status(403).json({ error: "Acesso negado a outra empresa." });
    return;
  }
  const now = new Date().toISOString();
  const origin = getEnvMode() === "production" ? "REAL" : "EXEMPLO";
  runInTransaction((db) => {
    if (parsed.data.tipo === "orcamento") {
      db.prepare("INSERT INTO quotes (id, tenant_id, lead_id, valor_brl, descricao, status, criado_em, origem) VALUES (?, ?, ?, ?, ?, 'enviado', ?, ?)").run(
        makeId("qt"), tenantId, leadId, parsed.data.valorBrl, parsed.data.descricao, now, origin
      );
      db.prepare("UPDATE leads SET status = 'proposta', valor_estimado_brl = ?, proximo_passo = 'Fazer follow-up do orçamento enviado' WHERE id = ?").run(
        parsed.data.valorBrl, leadId
      );
    } else if (parsed.data.tipo === "venda") {
      db.prepare("INSERT INTO sales (id, tenant_id, lead_id, quote_id, valor_fechado_brl, origem_atribuida, fechado_em, origem) VALUES (?, ?, ?, NULL, ?, ?, ?, ?)").run(
        makeId("sl"), tenantId, leadId, parsed.data.valorBrl, String(row.origem), now, origin
      );
      db.prepare("UPDATE leads SET status = 'fechado', valor_estimado_brl = ?, proximo_passo = 'Pedir avaliação sincera no Google após entrega' WHERE id = ?").run(
        parsed.data.valorBrl, leadId
      );
    } else {
      db.prepare("INSERT INTO losses (id, tenant_id, lead_id, motivo, detalhe, valor_perdido_brl, criado_em, origem) VALUES (?, ?, ?, ?, ?, ?, ?, ?)").run(
        makeId("ls"), tenantId, leadId, parsed.data.motivoPerda || "Sem motivo informado", parsed.data.descricao, parsed.data.valorBrl, now, origin
      );
      db.prepare("UPDATE leads SET status = 'perdido', proximo_passo = 'Revisar motivo da perda no próximo diagnóstico' WHERE id = ?").run(leadId);
    }
  });
  logAudit({
    tenantId,
    autorId: user.id,
    autorNome: user.nome,
    autorRole: user.role,
    acao: `lead_${parsed.data.tipo}_recorded`,
    entidade: "lead",
    entidadeId: leadId,
    depois: parsed.data,
    motivo: parsed.data.descricao,
  });
  res.json({ ok: true, bootstrap: buildBootstrapForUser(req, user) });
});

// --- Content Assets & Reviews ---
app.post("/api/assets/approve-batch", requireAuth, requirePermission("content:approve"), (req, res) => {
  const user = userOf(req);
  const parsed = z
    .object({
      tenantId: z.string().min(1),
      frente: z.enum(["site_seo_geo", "social", "reputacao", "reativacao"]).optional(),
    })
    .safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Parâmetros inválidos." });
    return;
  }
  if (!canAccessTenant(user, parsed.data.tenantId)) {
    res.status(403).json({ error: "Acesso negado a outra empresa." });
    return;
  }
  const db = getDb();
  const stmt = parsed.data.frente
    ? db.prepare("UPDATE content_assets SET status = 'aprovado' WHERE tenant_id = ? AND status = 'rascunho' AND frente = ?").run(parsed.data.tenantId, parsed.data.frente)
    : db.prepare("UPDATE content_assets SET status = 'aprovado' WHERE tenant_id = ? AND status = 'rascunho'").run(parsed.data.tenantId);

  logAudit({
    tenantId: parsed.data.tenantId,
    autorId: user.id,
    autorNome: user.nome,
    autorRole: user.role,
    acao: "content_batch_approved",
    entidade: "content_asset",
    entidadeId: parsed.data.tenantId,
    depois: { approved: stmt.changes, frente: parsed.data.frente || "todas" },
    motivo: "Aprovação em lote",
  });
  res.json({ approved: Number(stmt.changes), bootstrap: buildBootstrapForUser(req, user) });
});

app.post("/api/assets/:assetId/review", requireAuth, requirePermission("content:approve"), (req, res) => {
  const user = userOf(req);
  const assetId = String(req.params.assetId);
  const parsed = z
    .object({
      status: z.enum(["aprovado", "ajuste_pedido"]),
      comentario: z.string().max(500).optional(),
    })
    .safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Status inválido." });
    return;
  }
  const row = getDb().prepare("SELECT tenant_id FROM content_assets WHERE id = ?").get(assetId) as
    | { tenant_id: string }
    | undefined;
  if (!row) {
    res.status(404).json({ error: "Peça não encontrada." });
    return;
  }
  if (!canAccessTenant(user, row.tenant_id)) {
    res.status(403).json({ error: "Acesso negado a outra empresa." });
    return;
  }
  getDb()
    .prepare("UPDATE content_assets SET status = ?, comentario_cliente = ? WHERE id = ?")
    .run(parsed.data.status, parsed.data.comentario || null, assetId);
  logAudit({
    tenantId: row.tenant_id,
    autorId: user.id,
    autorNome: user.nome,
    autorRole: user.role,
    acao: `content_${parsed.data.status}`,
    entidade: "content_asset",
    entidadeId: assetId,
    depois: parsed.data,
    motivo: parsed.data.comentario || "Revisão de peça",
  });
  res.json({ ok: true, bootstrap: buildBootstrapForUser(req, user) });
});

app.post("/api/reputacao/request-review", requireAuth, requirePermission("content:write"), (req, res) => {
  const user = userOf(req);
  const parsed = z.object({ tenantId: z.string().min(1), clienteNome: z.string().min(1).max(120) }).safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Informe o nome do cliente." });
    return;
  }
  if (!canAccessTenant(user, parsed.data.tenantId)) {
    res.status(403).json({ error: "Acesso negado." });
    return;
  }
  const now = new Date().toISOString();
  const origin = getEnvMode() === "production" ? "REAL" : "EXEMPLO";
  runInTransaction((db) => {
    db.prepare("INSERT INTO reviews (id, tenant_id, cliente_nome, nota, comentario, status, criado_em, origem) VALUES (?, ?, ?, NULL, 'Pedido sincero criado (sem review gating).', 'pedido_enviado', ?, ?)").run(
      makeId("rev"), parsed.data.tenantId, parsed.data.clienteNome, now, origin
    );
    const dedup = `${parsed.data.tenantId}:rev:${parsed.data.clienteNome.toLowerCase().trim()}`;
    db.prepare(
      "INSERT OR IGNORE INTO queue_jobs (id, tenant_id, dedup_key, tipo, frente, agente_id, titulo, dono, prazo, fogo, bloqueio, prova, proximo_passo, escalonamento, tentativas, max_tentativas, status, criado_em, atualizado_em) VALUES (?, ?, ?, 'reputacao', 'Reputação', 'reputacao', ?, 'Script', 'Hoje', 0, NULL, 'Convite honesto', 'Enviar dentro da janela 24h', 'Raphael', 1, 3, 'pending', ?, ?)"
    ).run(makeId("job"), parsed.data.tenantId, dedup, `Pedir avaliação Google sincera para ${parsed.data.clienteNome}`, now, now);
  });
  res.json({ ok: true, bootstrap: buildBootstrapForUser(req, user) });
});

// --- Support Tickets (Raphael / Luiz -> Thomas escalation) ---
app.post("/api/support/tickets", requireAuth, requirePermission("support:write"), (req, res) => {
  const user = userOf(req);
  const parsed = z
    .object({
      tenantId: z.string().min(1),
      titulo: z.string().min(4).max(160),
      descricao: z.string().min(6).max(1200),
      prioridade: z.enum(["normal", "alta", "crise"]).optional().default("normal"),
    })
    .safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Preencha título e descrição do chamado." });
    return;
  }
  const tenantId = isClientRole(user.role) ? user.tenantId! : parsed.data.tenantId;
  const now = new Date().toISOString();
  const isCrisis = parsed.data.prioridade === "crise";
  const id = makeId("sup");
  getDb()
    .prepare(
      "INSERT INTO support_tickets (id, tenant_id, titulo, descricao, prioridade, status, responsavel_atual, aberto_por, criado_em, atualizado_em, mensagens_json) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"
    )
    .run(
      id,
      tenantId,
      parsed.data.titulo,
      parsed.data.descricao,
      parsed.data.prioridade,
      isCrisis ? "escalado_thomas" : "aberto",
      isCrisis ? "Thomas / Raphael" : "Raphael / Luiz",
      user.nome,
      now,
      now,
      JSON.stringify([{ id: makeId("sm"), autor: user.nome, papel: user.role, texto: parsed.data.descricao, criadoEm: now }])
    );
  logAudit({
    tenantId,
    autorId: user.id,
    autorNome: user.nome,
    autorRole: user.role,
    acao: "support_ticket_created",
    entidade: "support_ticket",
    entidadeId: id,
    depois: { prioridade: parsed.data.prioridade },
    motivo: parsed.data.titulo,
  });
  res.status(201).json({ id, bootstrap: buildBootstrapForUser(req, user) });
});

app.post("/api/support/tickets/:id/reply", requireAuth, requirePermission("support:write"), (req, res) => {
  const user = userOf(req);
  const ticketId = String(req.params.id);
  const parsed = z
    .object({
      texto: z.string().min(2).max(1200),
      status: z.enum(["em_atendimento", "escalado_thomas", "resolvido"]).optional(),
    })
    .safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Resposta inválida." });
    return;
  }
  const row = getDb().prepare("SELECT * FROM support_tickets WHERE id = ?").get(ticketId) as Record<string, unknown> | undefined;
  if (!row) {
    res.status(404).json({ error: "Chamado não encontrado." });
    return;
  }
  const tenantId = String(row.tenant_id);
  if (!canAccessTenant(user, tenantId)) {
    res.status(403).json({ error: "Acesso negado." });
    return;
  }
  const now = new Date().toISOString();
  const msgs = JSON.parse(String(row.mensagens_json || "[]")) as Array<Record<string, unknown>>;
  msgs.push({ id: makeId("sm"), autor: user.nome, papel: user.role, texto: parsed.data.texto, criadoEm: now });
  const nextStatus = parsed.data.status || String(row.status);
  const nextOwner = nextStatus === "escalado_thomas" ? "Thomas" : String(row.responsavel_atual);
  getDb()
    .prepare("UPDATE support_tickets SET status = ?, responsavel_atual = ?, atualizado_em = ?, mensagens_json = ? WHERE id = ?")
    .run(nextStatus, nextOwner, now, JSON.stringify(msgs), ticketId);
  res.json({ ok: true, bootstrap: buildBootstrapForUser(req, user) });
});

// --- Internal Cockpit Routes ---
app.patch("/api/tenants/:tenantId/hours", requireAuth, requirePermission("finance:write"), (req, res) => {
  const user = userOf(req);
  const tenantId = String(req.params.tenantId);
  const parsed = z.object({ horasHumanasMes: z.number().min(0).max(200) }).safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Horas inválidas." });
    return;
  }
  const row = getDb().prepare("SELECT horas_humanas_mes FROM tenants WHERE id = ?").get(tenantId) as
    | { horas_humanas_mes: number }
    | undefined;
  if (!row) {
    res.status(404).json({ error: "Cliente não encontrado." });
    return;
  }
  getDb().prepare("UPDATE tenants SET horas_humanas_mes = ? WHERE id = ?").run(parsed.data.horasHumanasMes, tenantId);
  logAudit({
    tenantId,
    autorId: user.id,
    autorNome: user.nome,
    autorRole: user.role,
    acao: "human_hours_updated",
    entidade: "tenant",
    entidadeId: tenantId,
    antes: { horasHumanasMes: row.horas_humanas_mes },
    depois: { horasHumanasMes: parsed.data.horasHumanasMes },
    motivo: "Recálculo real de margem",
  });
  res.json({ bootstrap: buildBootstrapForUser(req, user) });
});

app.post("/api/payments/:paymentId/mark-paid", requireAuth, requirePermission("finance:write"), (req, res) => {
  const user = userOf(req);
  const paymentId = String(req.params.paymentId);
  const row = getDb().prepare("SELECT tenant_id, status, valor_brl FROM payments WHERE id = ?").get(paymentId) as
    | { tenant_id: string; status: string; valor_brl: number }
    | undefined;
  if (!row) {
    res.status(404).json({ error: "Cobrança não encontrada." });
    return;
  }
  getDb().prepare("UPDATE payments SET status = 'pago', pago_em = ? WHERE id = ?").run(new Date().toISOString(), paymentId);
  logAudit({
    tenantId: row.tenant_id,
    autorId: user.id,
    autorNome: user.nome,
    autorRole: user.role,
    acao: "payment_marked_paid",
    entidade: "payment",
    entidadeId: paymentId,
    antes: { status: row.status },
    depois: { status: "pago" },
    motivo: `Baixa manual R$ ${row.valor_brl}`,
  });
  res.json({ bootstrap: buildBootstrapForUser(req, user) });
});

app.post("/api/queue/:jobId/resolve", requireAuth, requirePermission("queue:write"), (req, res) => {
  const user = userOf(req);
  const jobId = String(req.params.jobId);
  const row = getDb().prepare("SELECT tenant_id FROM queue_jobs WHERE id = ?").get(jobId) as { tenant_id: string } | undefined;
  if (!row) {
    res.status(404).json({ error: "Tarefa não encontrada." });
    return;
  }
  getDb()
    .prepare("UPDATE queue_jobs SET status = 'done', fogo = 0, prazo = 'Concluído', atualizado_em = ? WHERE id = ?")
    .run(new Date().toISOString(), jobId);
  logAudit({
    tenantId: row.tenant_id,
    autorId: user.id,
    autorNome: user.nome,
    autorRole: user.role,
    acao: "queue_job_resolved",
    entidade: "queue_job",
    entidadeId: jobId,
    motivo: "Concluído no cockpit",
  });
  res.json({ bootstrap: buildBootstrapForUser(req, user) });
});

app.patch("/api/checklist/:itemId", requireAuth, requirePermission("quality:write"), (req, res) => {
  const user = userOf(req);
  const itemId = String(req.params.itemId);
  const parsed = z
    .object({
      status: z.enum(["sim", "parcial", "nao"]),
      evidencia: z.string().min(4).max(400).optional(),
    })
    .safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Status inválido." });
    return;
  }
  const now = new Date().toISOString();
  if (parsed.data.evidencia) {
    getDb().prepare("UPDATE master_checklist SET status = ?, evidencia = ?, atualizado_em = ? WHERE id = ?").run(
      parsed.data.status, parsed.data.evidencia, now, itemId
    );
  } else {
    getDb().prepare("UPDATE master_checklist SET status = ?, atualizado_em = ? WHERE id = ?").run(
      parsed.data.status, now, itemId
    );
  }
  logAudit({
    tenantId: null,
    autorId: user.id,
    autorNome: user.nome,
    autorRole: user.role,
    acao: "checklist_updated",
    entidade: "master_checklist",
    entidadeId: itemId,
    depois: parsed.data,
    motivo: "Atualização de qualidade",
  });
  res.json({ bootstrap: buildBootstrapForUser(req, user) });
});

// --- Execute Scripts (~0 token) ---
app.post("/api/scripts/run/:scriptId", scriptLimiter, requireAuth, requirePermission("scripts:run"), async (req, res) => {
  const user = userOf(req);
  const scriptId = String(req.params.scriptId);
  const tenantId = typeof req.body?.tenantId === "string" ? req.body.tenantId : "alpha-peliculas";
  const tenant = listTenants(tenantId)[0] || listTenants()[0];
  if (!tenant) {
    res.status(404).json({ error: "Nenhum cliente cadastrado." });
    return;
  }
  const brain = listClientBrains(tenant.id)[0];
  let output: Record<string, unknown>;
  try {
    if (scriptId === "diagnostico-site") {
      const targetUrl = typeof req.body?.url === "string" && req.body.url.trim() ? req.body.url : tenant.siteUrl;
      output = await runDiagnosticoSite(targetUrl);
    } else if (scriptId === "vigia-trafego") {
      output = runVigiaTrafego(tenantId === "todos" ? listCampaigns() : listCampaigns(tenant.id));
    } else if (scriptId === "calculadora-margem") {
      const entries = listCostLedger(tenant.id);
      const llm = entries.filter((e) => e.tipo === "llm").reduce((a, b) => a + b.custoBrl, 0);
      const scr = entries.filter((e) => e.tipo === "script").reduce((a, b) => a + b.custoBrl, 0);
      output = runCalculadoraMargem(tenant, llm, scr) as unknown as Record<string, unknown>;
    } else if (scriptId === "validador-schema-geo") {
      output = runValidadorSchemaGeo(tenant, brain);
    } else if (scriptId === "dedup-fila") {
      const lead = listLeads(tenant.id)[0];
      output = runDedupFila({
        dedupKey: `${tenant.id}:check:${new Date().toISOString().slice(0, 13)}`,
        chavesExistentes: listQueueJobs().map((j) => j.dedupKey),
        ultimaMsgClienteIso: lead?.ultimaMsgClienteEm,
      });
    } else if (scriptId === "auditor-qualidade-guardiao") {
      const texto =
        typeof req.body?.texto === "string" && req.body.texto.trim()
          ? req.body.texto
          : listContentAssets(tenant.id)[0]?.conteudo || "Agende pelo WhatsApp.";
      output = runAuditorGuardiao(texto, brain);
    } else {
      const custom = listScripts().find((s) => s.id === scriptId);
      if (!custom) {
        res.status(404).json({ error: "Script não encontrado." });
        return;
      }
      const sample = (req.body?.entrada as Record<string, unknown>) || custom.testes[0]?.entrada || { valor: "teste" };
      const sandboxRes = runInSandbox(custom.codigo, [{ nome: "execucao", entrada: sample, esperadoOk: true }]);
      output = { ok: sandboxRes.results[0]?.ok ?? false, sandbox: sandboxRes };
    }

    const now = new Date().toISOString();
    getDb()
      .prepare("UPDATE scripts SET execucoes = execucoes + 1, ultima_execucao_em = ?, ultimo_resultado = ? WHERE id = ?")
      .run(now, output.ok ? "ok · executado" : "alerta / reprovado", scriptId);
    getDb()
      .prepare("INSERT INTO cost_ledger (id, tenant_id, tipo, acao, custo_brl, tokens, horas, criado_em) VALUES (?, ?, 'script', ?, 0.0001, 0, 0, ?)")
      .run(makeId("cst"), tenant.id, `script:${scriptId}`, now);
    getDb()
      .prepare("UPDATE agents SET execucoes = execucoes + 1, ultima_execucao_em = ?, ultima_prova = ? WHERE script_id = ?")
      .run(now, `${scriptId}: ${output.ok ? "ok" : "alerta"}`, scriptId);

    res.json({ output, bootstrap: buildBootstrapForUser(req, user) });
  } catch (err) {
    res.status(500).json({ error: err instanceof Error ? err.message : "Erro ao executar script." });
  }
});

// --- Sandbox Autocriação (requires different auditor to finalize promotion!) ---
app.post("/api/scripts/sandbox-promote", scriptLimiter, requireAuth, requirePermission("scripts:promote"), (req, res) => {
  const user = userOf(req);
  const parsed = z
    .object({
      nome: z.string().min(2).max(60),
      frente: z.string().min(2).max(60),
      descricao: z.string().min(5).max(300),
      codigo: z.string().min(10).max(6000),
      testes: z
        .array(
          z.object({
            nome: z.string().min(1),
            entrada: z.record(z.string(), z.unknown()),
            esperadoOk: z.boolean(),
            esperadoCampo: z.string().optional(),
            esperadoValor: z.unknown().optional(),
          })
        )
        .min(1),
    })
    .safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Payload de script inválido." });
    return;
  }
  const sandboxResult = runInSandbox(parsed.data.codigo, parsed.data.testes as ScriptTestCase[]);
  if (!sandboxResult.passed) {
    res.status(422).json({ error: sandboxResult.summary, sandbox: sandboxResult });
    return;
  }
  const id = parsed.data.nome.toLowerCase().replace(/[^a-z0-9-]+/g, "-").replace(/^-|-$/g, "") || makeId("scr");
  const existing = listScripts().find((s) => s.id === id);
  const now = new Date().toISOString();

  if (existing) {
    const backups = [
      { versao: existing.versao, codigo: existing.codigo, promovidoEm: existing.ultimaExecucaoEm || now, nota: `Backup v${existing.versao}` },
      ...existing.versoesAnteriores,
    ];
    getDb()
      .prepare("UPDATE scripts SET versao = ?, versoes_anteriores_json = ?, codigo = ?, descricao = ?, testes_json = ?, status = 'candidato', autor_id = ?, aprovado_por_id = NULL, ultimo_resultado = ?, ultima_execucao_em = ? WHERE id = ?")
      .run(
        existing.versao + 1,
        JSON.stringify(backups),
        parsed.data.codigo,
        parsed.data.descricao,
        JSON.stringify(parsed.data.testes),
        user.id,
        `${sandboxResult.summary} · aguardando auditor diferente`,
        now,
        id
      );
  } else {
    getDb()
      .prepare("INSERT INTO scripts (id, nome, frente, descricao, versao, versoes_anteriores_json, codigo, execucoes, economia_por_execucao_brl, custo_por_execucao_brl, origem, status, autor_id, aprovado_por_id, ultima_execucao_em, ultimo_resultado, testes_json) VALUES (?, ?, ?, ?, 1, '[]', ?, 0, 0.03, 0.0001, 'autocriado', 'candidato', ?, NULL, ?, ?, ?)")
      .run(
        id,
        parsed.data.nome,
        parsed.data.frente,
        parsed.data.descricao,
        parsed.data.codigo,
        user.id,
        now,
        `${sandboxResult.summary} · aguardando auditor diferente`,
        JSON.stringify(parsed.data.testes)
      );
  }

  logAudit({
    tenantId: null,
    autorId: user.id,
    autorNome: user.nome,
    autorRole: user.role,
    acao: "script_candidate_submitted",
    entidade: "script",
    entidadeId: id,
    motivo: "Testado na sandbox node:vm; aguarda aprovação de auditor diferente do autor.",
  });

  res.status(201).json({ sandbox: sandboxResult, id, bootstrap: buildBootstrapForUser(req, user) });
});

app.post("/api/scripts/:scriptId/audit-approve", requireAuth, requirePermission("scripts:audit_approve"), (req, res) => {
  const user = userOf(req);
  const scriptId = String(req.params.scriptId);
  const sc = listScripts().find((s) => s.id === scriptId);
  if (!sc) {
    res.status(404).json({ error: "Script não encontrado." });
    return;
  }
  if (sc.autorId === user.id) {
    res.status(403).json({ error: "Segregação de função: o autor não pode auditar/aprovar o próprio script." });
    return;
  }
  getDb()
    .prepare("UPDATE scripts SET status = 'promovido', aprovado_por_id = ?, ultimo_resultado = ? WHERE id = ?")
    .run(user.id, `Promovido após auditoria de ${user.nome}`, scriptId);
  logAudit({
    tenantId: null,
    autorId: user.id,
    autorNome: user.nome,
    autorRole: user.role,
    acao: "script_audit_approved",
    entidade: "script",
    entidadeId: scriptId,
    motivo: "Aprovado por auditor diferente do autor.",
  });
  res.json({ ok: true, bootstrap: buildBootstrapForUser(req, user) });
});

app.post("/api/scripts/:scriptId/rollback", requireAuth, requirePermission("scripts:promote"), (req, res) => {
  const user = userOf(req);
  const scriptId = String(req.params.scriptId);
  const sc = listScripts().find((s) => s.id === scriptId);
  if (!sc || !sc.versoesAnteriores.length) {
    res.status(400).json({ error: "Nenhuma versão anterior disponível para rollback." });
    return;
  }
  const [prev, ...rest] = sc.versoesAnteriores;
  getDb()
    .prepare("UPDATE scripts SET codigo = ?, versao = ?, versoes_anteriores_json = ?, ultimo_resultado = ? WHERE id = ?")
    .run(prev.codigo, prev.versao, JSON.stringify(rest), `Rollback concluído para v${prev.versao}`, scriptId);
  logAudit({
    tenantId: null,
    autorId: user.id,
    autorNome: user.nome,
    autorRole: user.role,
    acao: "script_rollback",
    entidade: "script",
    entidadeId: scriptId,
    antes: { versao: sc.versao },
    depois: { versao: prev.versao },
    motivo: "Rollback para versão anterior",
  });
  res.json({ ok: true, bootstrap: buildBootstrapForUser(req, user) });
});

// --- Idempotent Webhooks (captures lead/message/payment even if Kael/AI is offline!) ---
app.post("/api/webhooks/:provider", webhookLimiter, (req, res) => {
  const provider = String(req.params.provider);
  const secretEnv = provider === "billing" ? process.env.PAYMENT_WEBHOOK_SECRET : process.env.WHATSAPP_VERIFY_TOKEN;
  if (secretEnv?.trim()) {
    const provided = String(req.headers["x-webhook-secret"] || "");
    const a = Buffer.from(provided);
    const b = Buffer.from(secretEnv.trim());
    if (a.length !== b.length || !crypto.timingSafeEqual(a, b)) {
      res.status(401).json({ error: "Assinatura de webhook inválida." });
      return;
    }
  }

  const parsed = z
    .object({
      eventId: z.string().min(3).max(160),
      tenantId: z.string().min(1).max(80).optional(),
      tipo: z.string().min(2).max(60),
      payload: z.record(z.string(), z.unknown()).optional().default({}),
    })
    .safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Payload de webhook inválido (eventId e tipo obrigatórios)." });
    return;
  }

  const db = getDb();
  const existing = db
    .prepare("SELECT id FROM webhook_events WHERE external_event_id = ?")
    .get(parsed.data.eventId);
  if (existing) {
    res.json({ ok: true, deduplicated: true, eventId: parsed.data.eventId });
    return;
  }

  const now = new Date().toISOString();
  const tenantId = parsed.data.tenantId || null;
  let resumo = `${provider}:${parsed.data.tipo}`;
  try {
    runInTransaction((tx) => {
      if (provider === "whatsapp" && parsed.data.tipo === "message_in" && tenantId) {
        const nome = String(parsed.data.payload.nome || "Lead WhatsApp");
        const texto = String(parsed.data.payload.texto || "Olá, quero orçamento.");
        const leadId = `lead-wh-${crypto.createHash("sha1").update(parsed.data.eventId).digest("hex").slice(0, 8)}`;
        const tenantExists = tx.prepare("SELECT id FROM tenants WHERE id = ?").get(tenantId);
        if (tenantExists) {
          tx.prepare(
            "INSERT OR IGNORE INTO leads (id, tenant_id, nome, origem, bairro, servico_interesse, status, qualificado, primeira_resposta_min, ultima_msg_cliente_em, resumo, proximo_passo, responsavel, valor_estimado_brl, assumido_por_humano, origem_dado) VALUES (?, ?, ?, 'WhatsApp Webhook', 'A confirmar', ?, 'novo', 0, 0, ?, ?, 'Responder em até 5 min', 'Fila automática', 0, 0, ?)"
          ).run(leadId, tenantId, nome, texto.slice(0, 80), now, texto.slice(0, 200), getEnvMode() === "production" ? "REAL" : "EXEMPLO");
          tx.prepare(
            "INSERT OR IGNORE INTO messages (id, lead_id, tenant_id, autor, texto, hora, external_id, criado_em) VALUES (?, ?, ?, 'cliente', ?, ?, ?, ?)"
          ).run(makeId("msg"), leadId, tenantId, texto, now.slice(11, 16), parsed.data.eventId, now);
          resumo = `Lead capturado offline-safe: ${nome}`;
        }
      } else if (provider === "billing" && parsed.data.tipo === "payment_confirmed") {
        const paymentId = String(parsed.data.payload.paymentId || "");
        if (paymentId) {
          tx.prepare("UPDATE payments SET status = 'pago', pago_em = ? WHERE id = ?").run(now, paymentId);
          resumo = `Pagamento confirmado: ${paymentId}`;
        }
      }
      tx.prepare(
        "INSERT INTO webhook_events (id, provider, external_event_id, tenant_id, status, tentativas, resumo, erro, recebido_em) VALUES (?, ?, ?, ?, 'processado', 1, ?, NULL, ?)"
      ).run(makeId("wh"), provider, parsed.data.eventId, tenantId, resumo, now);
    });
    res.status(201).json({ ok: true, deduplicated: false, resumo });
  } catch (err) {
    db.prepare(
      "INSERT OR IGNORE INTO webhook_events (id, provider, external_event_id, tenant_id, status, tentativas, resumo, erro, recebido_em) VALUES (?, ?, ?, ?, 'retry', 1, ?, ?, ?)"
    ).run(makeId("wh"), provider, parsed.data.eventId, tenantId, resumo, err instanceof Error ? err.message : String(err), now);
    res.status(500).json({ error: "Evento enviado para fila de retry.", retryQueued: true });
  }
});

// --- Backup, Reset Demo & LGPD ---
app.post("/api/admin/backup", requireAuth, requirePermission("backup:manage"), async (req, res) => {
  const user = userOf(req);
  try {
    const info = await backupDatabase();
    logAudit({
      tenantId: null,
      autorId: user.id,
      autorNome: user.nome,
      autorRole: user.role,
      acao: "database_backup_created",
      entidade: "database",
      entidadeId: path.basename(info.filePath),
      depois: { bytes: info.bytes },
      motivo: "Backup SQLite gerado pela API",
    });
    res.json({ ok: true, backup: { fileName: path.basename(info.filePath), bytes: info.bytes, createdAt: info.createdAt } });
  } catch (err) {
    res.status(500).json({ error: err instanceof Error ? err.message : "Erro ao gerar backup." });
  }
});

app.post("/api/admin/reset-demo", requireAuth, requirePermission("backup:manage"), (_req, res) => {
  try {
    resetDemoDatabase();
    res.json({ ok: true });
  } catch (err) {
    res.status(403).json({ error: err instanceof Error ? err.message : "Reset negado." });
  }
});

app.post("/api/admin/worker-run", requireAuth, requirePermission("queue:write"), (req, res) => {
  const user = userOf(req);
  const summary = runWorkerTick(`manual:${user.role}`);
  res.json({ ok: true, summary, bootstrap: buildBootstrapForUser(req, user) });
});

// --- Tenant Creation & 12-Step Onboarding ---
app.post("/api/tenants", requireAuth, requirePermission("brain:write"), (req, res) => {
  const user = userOf(req);
  if (isClientRole(user.role)) {
    res.status(403).json({ error: "Apenas a equipe interna Nyroh pode cadastrar novos clientes." });
    return;
  }
  const parsed = z.object({
    nome: z.string().min(2).max(120),
    marca: z.string().min(2).max(120).optional(),
    nicho: z.enum(["pelicula", "refrigeracao", "beleza"]),
    cidade: z.string().min(2).max(120),
    plano: z.enum(["operacao_1000", "downsell_380"]).default("operacao_1000"),
    verbaAnuncioBrl: z.number().min(0).max(100000).default(0),
    siteUrl: z.string().max(250).optional(),
    whatsappDisplay: z.string().max(40).optional(),
  }).safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Dados do novo cliente inválidos." });
    return;
  }
  const { nome, nicho, cidade, plano, verbaAnuncioBrl } = parsed.data;
  const slug = nome
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 32);
  const id = `${slug || "cliente"}-${crypto.randomBytes(2).toString("hex")}`;
  const mensalidade = precoPlanoBrl(plano); // fonte única, shared/nyroh-fonte-unica.ts
  const now = new Date().toISOString();
  const nextDue = new Date(Date.now() + 30 * 24 * 3600 * 1000).toISOString();
  const origem = getEnvMode() === "production" ? "REAL" : "EXEMPLO";
  const siteUrl = parsed.data.siteUrl?.trim() || "https://example.com";
  const whatsappDisplay = parsed.data.whatsappDisplay?.trim() || "";
  const orgId = getOrganization().id;

  runInTransaction((db) => {
    db.prepare(
      `INSERT INTO tenants (
        id, organization_id, nome, marca, nicho, cidade, status, plano, mensalidade_brl,
        verba_anuncio_brl, infra_brl, horas_humanas_mes, custo_hora_humana_brl, saude_conta,
        risco_cancelamento, motivo_risco, upgrade_potencial, origem, imagem_slot, site_url,
        whatsapp_display, etapa_onboarding, criado_em
      ) VALUES (?, ?, ?, ?, ?, ?, 'onboarding', ?, ?, ?, 65, 2, 65, 'saudavel', 0, NULL, NULL, ?, ?, ?, ?, 1, ?)`
    ).run(id, orgId, nome.trim(), (parsed.data.marca || nome).trim(), nicho, cidade.trim(), plano, mensalidade, verbaAnuncioBrl, origem, nicho as NicheId, siteUrl, whatsappDisplay, now);

    const ctId = makeId("ct");
    db.prepare(
      "INSERT INTO contracts (id, tenant_id, plano, valor_mensal_brl, fidelidade, verba_separada, status, inicio_em, proximo_vencimento_em, observacoes, origem) VALUES (?, ?, ?, ?, 0, 1, 'pendente', ?, ?, 'Sem fidelidade. Verba paga direto nas contas do cliente.', ?)"
    ).run(ctId, id, plano, mensalidade, now, nextDue, origem);

    db.prepare(
      "INSERT INTO payments (id, tenant_id, contract_id, competencia, valor_brl, metodo, status, vencimento_em, pago_em, referencia_externa, origem) VALUES (?, ?, ?, ?, ?, 'pix', 'pendente', ?, NULL, NULL, ?)"
    ).run(makeId("pay"), id, ctId, now.slice(0, 7), mensalidade, new Date(Date.now() + 7 * 24 * 3600 * 1000).toISOString(), origem);

    const brain = {
      tenantId: id,
      versao: 1,
      atualizadoEm: now,
      servicos: ["Preencher serviços principais no onboarding"],
      faixaPreco: "A definir com o dono",
      cidadesBairros: [cidade.trim()],
      capacidadeDiaria: "A definir",
      horarios: "Seg–Sex 08:00–18:00",
      garantia: "A definir com o dono",
      formaPagamento: "Pix e cartão",
      tomDeVoz: "Claro, direto e transparente",
      diferenciais: [],
      provasAvaliacoes: [],
      objecoesRespostas: [],
      faqs: [],
      podeResponderSozinho: ["Horário de atendimento", "Coletar serviço e bairro"],
      exigeAprovacao: ["Qualquer desconto", "Orçamento fechado sem avaliação"],
      nuncaPrometer: ["Resultado garantido sem medição"],
      responsavelLeadQuente: nome.trim(),
      regrasComerciais: "Sem fidelidade. Verba de anúncio separada.",
      logoStatus: "Aguardando envio",
      fotosReaisStatus: "Aguardando envio",
      acessosOficiais: [
        { canal: "Google Meu Negócio", status: "pendente", nota: "Aguardando convite gerente" },
        { canal: "Google Ads", status: "pendente", nota: "Aguardando convite MCC" },
        { canal: "Meta BM & Pixel", status: "pendente", nota: "Aguardando convite de parceiro" },
        { canal: "WhatsApp Cloud", status: "pendente", nota: "Aguardando token oficial" },
        { canal: "Domínio & DNS", status: "pendente", nota: "Aguardando apontamento" },
        { canal: "Instagram", status: "pendente", nota: "Aguardando vínculo oficial" },
      ],
    };
    db.prepare("INSERT INTO client_brains (tenant_id, versao, atualizado_em, payload_json) VALUES (?, 1, ?, ?)").run(
      id, now, JSON.stringify(brain)
    );
    db.prepare("INSERT INTO site_pages (id, tenant_id, slug, titulo, url, ssl_ok, seo_ok, geo_schema_ok, ultima_checagem_em, status, origem) VALUES (?, ?, '/', ?, ?, 0, 0, 0, NULL, 'rascunho', ?)").run(
      makeId("pg"), id, `${nome.trim()} — Página principal`, siteUrl, origem
    );
  });

  logAudit({
    tenantId: id,
    autorId: user.id,
    autorNome: user.nome,
    autorRole: user.role,
    acao: "tenant_created",
    entidade: "tenant",
    entidadeId: id,
    depois: { nome, nicho, cidade, plano, mensalidade },
    motivo: "Novo cliente cadastrado no onboarding",
  });
  res.status(201).json({ ok: true, id, bootstrap: buildBootstrapForUser(req, user) });
});

app.patch("/api/tenants/:tenantId/onboarding", requireAuth, requirePermission("brain:write"), (req, res) => {
  const user = userOf(req);
  if (isClientRole(user.role)) {
    res.status(403).json({ error: "Apenas a equipe interna Nyroh pode atualizar o checklist de onboarding." });
    return;
  }
  const tenantId = String(req.params.tenantId);
  const parsed = z.object({
    etapaOnboarding: z.number().int().min(1).max(12),
    status: z.enum(["onboarding", "ativo", "pausado", "risco"]).optional(),
  }).safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Informe etapaOnboarding entre 1 e 12." });
    return;
  }
  const existing = listTenants(tenantId)[0];
  if (!existing) {
    res.status(404).json({ error: "Cliente não encontrado." });
    return;
  }
  const nextStatus = parsed.data.status || (parsed.data.etapaOnboarding >= 12 ? "ativo" : existing.status);
  getDb()
    .prepare("UPDATE tenants SET etapa_onboarding = ?, status = ? WHERE id = ?")
    .run(parsed.data.etapaOnboarding, nextStatus, tenantId);
  logAudit({
    tenantId,
    autorId: user.id,
    autorNome: user.nome,
    autorRole: user.role,
    acao: "onboarding_step_updated",
    entidade: "tenant",
    entidadeId: tenantId,
    antes: { etapaOnboarding: existing.etapaOnboarding, status: existing.status },
    depois: { etapaOnboarding: parsed.data.etapaOnboarding, status: nextStatus },
    motivo: `Checklist de onboarding atualizado para etapa ${parsed.data.etapaOnboarding}/12`,
  });
  res.json({ ok: true, bootstrap: buildBootstrapForUser(req, user) });
});

// --- User Management (Thomas only) ---
app.post("/api/users", requireAuth, requirePermission("backup:manage"), (req, res) => {
  const user = userOf(req);
  if (user.role !== "thomas") {
    res.status(403).json({ error: "Apenas Thomas pode criar contas de usuários." });
    return;
  }
  const parsed = z.object({
    email: z.string().email().max(160),
    nome: z.string().min(2).max(120),
    role: z.enum(["thomas", "kael", "raphael", "luiz", "vitor", "cliente_dono", "cliente_equipe", "auditor", "sistema"]),
    tenantId: z.string().nullable().optional(),
    password: z.string().min(8).max(128),
  }).safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Dados inválidos (verifique e-mail, papel e senha mínima de 8 caracteres)." });
    return;
  }
  const isClient = parsed.data.role === "cliente_dono" || parsed.data.role === "cliente_equipe";
  const resolvedTenant = isClient ? parsed.data.tenantId || null : null;
  if (isClient && (!resolvedTenant || !listTenants(resolvedTenant)[0])) {
    res.status(400).json({ error: "Papel de cliente exige um tenantId válido." });
    return;
  }
  const id = makeId("u");
  const email = parsed.data.email.trim().toLowerCase();
  const now = new Date().toISOString();
  try {
    getDb()
      .prepare("INSERT INTO users (id, email, nome, role, tenant_id, password_hash, ativo, criado_em, ultimo_login_em) VALUES (?, ?, ?, ?, ?, ?, 1, ?, NULL)")
      .run(id, email, parsed.data.nome.trim(), parsed.data.role as RoleId, resolvedTenant, hashPasswordSync(parsed.data.password), now);
  } catch {
    res.status(409).json({ error: "Já existe um usuário com este e-mail." });
    return;
  }
  logAudit({
    tenantId: resolvedTenant,
    autorId: user.id,
    autorNome: user.nome,
    autorRole: user.role,
    acao: "user_created",
    entidade: "user",
    entidadeId: id,
    depois: { email, role: parsed.data.role, tenantId: resolvedTenant },
    motivo: "Nova conta criada pelo administrador Thomas",
  });
  res.status(201).json({ ok: true, id, bootstrap: buildBootstrapForUser(req, user) });
});

app.patch("/api/users/:userId/status", requireAuth, requirePermission("backup:manage"), (req, res) => {
  const user = userOf(req);
  if (user.role !== "thomas") {
    res.status(403).json({ error: "Apenas Thomas pode ativar ou desativar usuários." });
    return;
  }
  const targetId = String(req.params.userId);
  if (targetId === user.id) {
    res.status(400).json({ error: "Você não pode desativar a própria conta." });
    return;
  }
  const parsed = z.object({ ativo: z.boolean() }).safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Informe ativo (boolean)." });
    return;
  }
  const changes = getDb().prepare("UPDATE users SET ativo = ? WHERE id = ?").run(parsed.data.ativo ? 1 : 0, targetId);
  if (changes.changes === 0) {
    res.status(404).json({ error: "Usuário não encontrado." });
    return;
  }
  logAudit({
    tenantId: null,
    autorId: user.id,
    autorNome: user.nome,
    autorRole: user.role,
    acao: "user_status_changed",
    entidade: "user",
    entidadeId: targetId,
    depois: { ativo: parsed.data.ativo },
    motivo: parsed.data.ativo ? "Conta reativada" : "Conta desativada",
  });
  res.json({ ok: true, bootstrap: buildBootstrapForUser(req, user) });
});

// --- Notifications mark-read ---
app.post("/api/notifications/:id/read", requireAuth, (req, res) => {
  const user = userOf(req);
  const id = String(req.params.id);
  const row = getDb().prepare("SELECT id, tenant_id FROM notifications WHERE id = ?").get(id) as
    | { id: string; tenant_id: string | null }
    | undefined;
  if (!row) {
    res.status(404).json({ error: "Notificação não encontrada." });
    return;
  }
  if (row.tenant_id && !canAccessTenant(user, row.tenant_id)) {
    res.status(403).json({ error: "Acesso negado." });
    return;
  }
  getDb().prepare("UPDATE notifications SET lida = 1 WHERE id = ?").run(id);
  res.json({ ok: true, bootstrap: buildBootstrapForUser(req, user) });
});

// --- Real File Upload & Authenticated Download ---
app.post("/api/files/upload", requireAuth, (req, res) => {
  const user = userOf(req);
  const parsed = z.object({
    tenantId: z.string().min(1),
    categoria: z.enum(["diagnostico", "criativo", "relatorio", "contrato", "comprovante", "logo", "foto_real"]),
    titulo: z.string().min(2).max(120),
    resumo: z.string().max(300).optional(),
    fileName: z.string().min(1).max(160),
    mimeType: z.string().min(3).max(100),
    base64Data: z.string().min(4),
  }).safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Dados de upload inválidos." });
    return;
  }
  const { tenantId, categoria, titulo, fileName, mimeType, base64Data } = parsed.data;
  if (!canAccessTenant(user, tenantId)) {
    res.status(403).json({ error: "Acesso negado: você só pode enviar arquivos da sua própria empresa." });
    return;
  }
  if (user.role === "auditor" || user.role === "vitor") {
    res.status(403).json({ error: "Seu papel não tem permissão para enviar arquivos." });
    return;
  }
  if (!listTenants(tenantId)[0]) {
    res.status(404).json({ error: "Cliente não encontrado." });
    return;
  }
  try {
    const saved = saveValidatedUpload({ tenantId, fileName, mimeType, base64Data });
    const id = makeId("file");
    const now = new Date().toISOString();
    getDb()
      .prepare(
        `INSERT INTO files (
          id, tenant_id, categoria, titulo, resumo, tamanho_label, criado_em, origem,
          stored_name, mime_type, bytes_size, original_name, uploaded_by
        ) VALUES (?, ?, ?, ?, ?, ?, ?, 'REAL', ?, ?, ?, ?, ?)`
      )
      .run(
        id,
        tenantId,
        categoria,
        titulo.trim(),
        (parsed.data.resumo || saved.originalName).trim(),
        saved.tamanhoLabel,
        now,
        saved.storedName,
        saved.mimeType,
        saved.bytesSize,
        saved.originalName,
        user.nome
      );
    // Keep client brain status helpful when uploading logo/foto_real
    if (categoria === "logo" || categoria === "foto_real") {
      const brain = listClientBrains(tenantId)[0];
      if (brain) {
        const updatedBrain = {
          ...brain,
          logoStatus: categoria === "logo" ? `Logo enviado (${saved.originalName})` : brain.logoStatus,
          fotosReaisStatus: categoria === "foto_real" ? `Foto real enviada (${saved.originalName})` : brain.fotosReaisStatus,
          atualizadoEm: now,
        };
        getDb()
          .prepare("UPDATE client_brains SET atualizado_em = ?, payload_json = ? WHERE tenant_id = ?")
          .run(now, JSON.stringify(updatedBrain), tenantId);
      }
    }
    logAudit({
      tenantId,
      autorId: user.id,
      autorNome: user.nome,
      autorRole: user.role,
      acao: "file_uploaded",
      entidade: "file",
      entidadeId: id,
      depois: { categoria, titulo, mimeType: saved.mimeType, bytes: saved.bytesSize },
      motivo: "Arquivo validado (MIME + assinatura + limite 4 MB) salvo com isolamento por empresa",
    });
    res.status(201).json({ ok: true, id, bootstrap: buildBootstrapForUser(req, user) });
  } catch (err) {
    res.status(400).json({ error: err instanceof Error ? err.message : "Falha no upload." });
  }
});

app.get("/api/files/:fileId/download", requireAuth, (req, res) => {
  const user = userOf(req);
  const fileId = String(req.params.fileId);
  const row = getDb()
    .prepare("SELECT tenant_id, stored_name, mime_type, original_name FROM files WHERE id = ?")
    .get(fileId) as
    | { tenant_id: string; stored_name: string | null; mime_type: string | null; original_name: string | null }
    | undefined;
  if (!row) {
    res.status(404).json({ error: "Arquivo não encontrado." });
    return;
  }
  if (!canAccessTenant(user, row.tenant_id)) {
    res.status(403).json({ error: "Acesso negado a arquivo de outra empresa." });
    return;
  }
  if (!row.stored_name) {
    res.status(404).json({ error: "Este item é apenas registro de exemplo sem arquivo físico." });
    return;
  }
  const fullPath = resolveUploadPath(row.tenant_id, row.stored_name);
  if (!fullPath) {
    res.status(404).json({ error: "Arquivo físico não localizado no servidor." });
    return;
  }
  const downloadName = path.basename(row.original_name || "arquivo").replace(/["\r\n]/g, "_");
  res.setHeader("Content-Type", row.mime_type || "application/octet-stream");
  res.setHeader("Content-Disposition", `attachment; filename="${downloadName}"`);
  res.setHeader("X-Content-Type-Options", "nosniff");
  res.sendFile(fullPath);
});

// --- Manual Content Assets Create / Edit (works even without Gemini API key!) ---
app.post("/api/assets", requireAuth, requirePermission("content:write"), (req, res) => {
  const user = userOf(req);
  const parsed = z.object({
    tenantId: z.string().min(1),
    frente: z.enum(["site_seo_geo", "social", "reputacao", "reativacao"]),
    tipo: z.enum(["landing", "schema_jsonld", "reels_roteiro", "carrossel", "post", "pedido_avaliacao", "reativacao_msg"]),
    titulo: z.string().min(3).max(160),
    resumo: z.string().min(3).max(300),
    conteudo: z.string().min(5).max(5000),
  }).safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Preencha título, resumo e conteúdo da peça." });
    return;
  }
  const { tenantId, frente, tipo, titulo, resumo, conteudo } = parsed.data;
  const brain = listClientBrains(tenantId)[0];
  if (!brain) {
    res.status(404).json({ error: "Cliente não encontrado." });
    return;
  }
  const qa = runAuditorGuardiao(conteudo, brain);
  const id = makeId("ast");
  const now = new Date().toISOString();
  getDb()
    .prepare(
      "INSERT INTO content_assets (id, tenant_id, frente, tipo, titulo, resumo, conteudo, status, comentario_cliente, qa_resultado_json, criado_em, origem) VALUES (?, ?, ?, ?, ?, ?, ?, 'rascunho', NULL, ?, ?, 'REAL')"
    )
    .run(id, tenantId, frente, tipo, titulo.trim(), resumo.trim(), conteudo.trim(), JSON.stringify({ aprovado: Boolean(qa.aprovado), avisos: qa.avisos || [] }), now);
  logAudit({
    tenantId,
    autorId: user.id,
    autorNome: user.nome,
    autorRole: user.role,
    acao: "asset_created",
    entidade: "content_asset",
    entidadeId: id,
    depois: { frente, tipo, titulo },
    motivo: "Nova peça criada em rascunho com validação do Guardião",
  });
  res.status(201).json({ ok: true, id, qa, bootstrap: buildBootstrapForUser(req, user) });
});

app.patch("/api/assets/:assetId", requireAuth, requirePermission("content:write"), (req, res) => {
  const user = userOf(req);
  const assetId = String(req.params.assetId);
  const parsed = z.object({
    titulo: z.string().min(3).max(160).optional(),
    resumo: z.string().min(3).max(300).optional(),
    conteudo: z.string().min(5).max(5000).optional(),
    status: z.enum(["rascunho", "ajuste_pedido", "aprovado", "publicado"]).optional(),
  }).safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Campos inválidos para edição da peça." });
    return;
  }
  const existing = getDb().prepare("SELECT * FROM content_assets WHERE id = ?").get(assetId) as Record<string, unknown> | undefined;
  if (!existing) {
    res.status(404).json({ error: "Peça não encontrada." });
    return;
  }
  const tenantId = String(existing.tenant_id);
  const brain = listClientBrains(tenantId)[0];
  const nextTitulo = parsed.data.titulo ?? String(existing.titulo);
  const nextResumo = parsed.data.resumo ?? String(existing.resumo);
  const nextConteudo = parsed.data.conteudo ?? String(existing.conteudo);
  const nextStatus = parsed.data.status ?? String(existing.status);
  const qa = brain ? runAuditorGuardiao(nextConteudo, brain) : { aprovado: true, avisos: [] };
  getDb()
    .prepare("UPDATE content_assets SET titulo = ?, resumo = ?, conteudo = ?, status = ?, qa_resultado_json = ? WHERE id = ?")
    .run(nextTitulo, nextResumo, nextConteudo, nextStatus, JSON.stringify({ aprovado: Boolean(qa.aprovado), avisos: qa.avisos || [] }), assetId);
  logAudit({
    tenantId,
    autorId: user.id,
    autorNome: user.nome,
    autorRole: user.role,
    acao: "asset_updated",
    entidade: "content_asset",
    entidadeId: assetId,
    depois: { titulo: nextTitulo, status: nextStatus },
    motivo: "Peça editada e reavaliada pelo Guardião",
  });
  res.json({ ok: true, qa, bootstrap: buildBootstrapForUser(req, user) });
});

// --- Work Orders Create / Update ---
app.post("/api/work-orders", requireAuth, requirePermission("leads:write"), (req, res) => {
  const user = userOf(req);
  const parsed = z.object({
    tenantId: z.string().min(1),
    leadId: z.string().nullable().optional(),
    titulo: z.string().min(3).max(160),
    responsavel: z.string().min(2).max(100),
    prazo: z.string().min(2).max(60),
  }).safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Dados da ordem de serviço inválidos." });
    return;
  }
  if (!canAccessTenant(user, parsed.data.tenantId)) {
    res.status(403).json({ error: "Acesso negado." });
    return;
  }
  const id = makeId("wo");
  const now = new Date().toISOString();
  getDb()
    .prepare("INSERT INTO work_orders (id, tenant_id, lead_id, titulo, status, responsavel, prazo, criado_em) VALUES (?, ?, ?, ?, 'aberta', ?, ?, ?)")
    .run(id, parsed.data.tenantId, parsed.data.leadId || null, parsed.data.titulo.trim(), parsed.data.responsavel.trim(), parsed.data.prazo.trim(), now);
  logAudit({
    tenantId: parsed.data.tenantId,
    autorId: user.id,
    autorNome: user.nome,
    autorRole: user.role,
    acao: "work_order_created",
    entidade: "work_order",
    entidadeId: id,
    depois: { titulo: parsed.data.titulo, responsavel: parsed.data.responsavel },
    motivo: "Ordem de serviço criada",
  });
  res.status(201).json({ ok: true, id, bootstrap: buildBootstrapForUser(req, user) });
});

app.patch("/api/work-orders/:id", requireAuth, requirePermission("leads:write"), (req, res) => {
  const user = userOf(req);
  const woId = String(req.params.id);
  const parsed = z.object({ status: z.enum(["aberta", "em_andamento", "concluida", "cancelada"]) }).safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Status inválido." });
    return;
  }
  const row = getDb().prepare("SELECT tenant_id, status FROM work_orders WHERE id = ?").get(woId) as { tenant_id: string; status: string } | undefined;
  if (!row) {
    res.status(404).json({ error: "Ordem de serviço não encontrada." });
    return;
  }
  if (!canAccessTenant(user, row.tenant_id)) {
    res.status(403).json({ error: "Acesso negado." });
    return;
  }
  getDb().prepare("UPDATE work_orders SET status = ? WHERE id = ?").run(parsed.data.status, woId);
  logAudit({
    tenantId: row.tenant_id,
    autorId: user.id,
    autorNome: user.nome,
    autorRole: user.role,
    acao: "work_order_status_updated",
    entidade: "work_order",
    entidadeId: woId,
    antes: { status: row.status },
    depois: { status: parsed.data.status },
    motivo: "Atualização de status da ordem de serviço",
  });
  res.json({ ok: true, bootstrap: buildBootstrapForUser(req, user) });
});

app.get("/api/lgpd/export/:tenantId", requireAuth, requirePermission("lgpd:export"), (req, res) => {
  const user = userOf(req);
  const tenantId = String(req.params.tenantId);
  if (!canAccessTenant(user, tenantId)) {
    res.status(403).json({ error: "Acesso negado: você só pode exportar dados da sua própria empresa." });
    return;
  }
  const data = {
    exportadoEm: new Date().toISOString(),
    tenant: listTenants(tenantId)[0] || null,
    cerebro: listClientBrains(tenantId)[0] || null,
    leads: listLeads(tenantId),
    orcamentos: listQuotes(tenantId),
    vendas: listSales(tenantId),
    perdas: listLosses(tenantId),
    aprovacoes: listApprovals(tenantId, isClientRole(user.role) ? "cliente" : undefined),
    suporte: listSupportTickets(tenantId),
  };
  logAudit({
    tenantId,
    autorId: user.id,
    autorNome: user.nome,
    autorRole: user.role,
    acao: "lgpd_export",
    entidade: "tenant",
    entidadeId: tenantId,
    motivo: "Exportação de dados da empresa (LGPD)",
  });
  res.json(data);
});

app.post("/api/lgpd/delete-request/:tenantId", requireAuth, requirePermission("lgpd:delete_request"), (req, res) => {
  const user = userOf(req);
  const tenantId = String(req.params.tenantId);
  if (!canAccessTenant(user, tenantId)) {
    res.status(403).json({ error: "Acesso negado." });
    return;
  }
  const now = new Date().toISOString();
  const id = makeId("sup");
  getDb()
    .prepare("INSERT INTO support_tickets (id, tenant_id, titulo, descricao, prioridade, status, responsavel_atual, aberto_por, criado_em, atualizado_em, mensagens_json) VALUES (?, ?, 'Solicitação de exclusão LGPD', 'Pedido formal de exclusão/anonimização de dados conforme regra e lei.', 'alta', 'escalado_thomas', 'Thomas', ?, ?, ?, '[]')")
    .run(id, tenantId, user.nome, now, now);
  logAudit({
    tenantId,
    autorId: user.id,
    autorNome: user.nome,
    autorRole: user.role,
    acao: "lgpd_delete_requested",
    entidade: "tenant",
    entidadeId: tenantId,
    motivo: "Solicitação formal registrada para revisão de Thomas.",
  });
  res.json({ ok: true, ticketId: id, bootstrap: buildBootstrapForUser(req, user) });
});

// --- Server-Side AI Endpoints (rate-limited, structured JSON, cost recorded) ---
app.post("/api/ai/diagnostico", aiLimiter, requireAuth, requirePermission("ai:execute"), async (req, res) => {
  const user = userOf(req);
  const parsed = z.object({ tenantId: z.string(), url: z.string().min(4) }).safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Informe tenantId e URL válidos." });
    return;
  }
  const tenant = listTenants(parsed.data.tenantId)[0];
  const brain = listClientBrains(parsed.data.tenantId)[0];
  if (!tenant || !brain) {
    res.status(404).json({ error: "Cliente não encontrado." });
    return;
  }
  try {
    const siteChecks = await runDiagnosticoSite(parsed.data.url);
    const aiRes = await aiDiagnoseClient(tenant, brain, siteChecks);
    const now = new Date().toISOString();
    getDb()
      .prepare("INSERT INTO diagnoses (id, tenant_id, url, criado_em, checks_json, analise_ia, roadmap_json, origem) VALUES (?, ?, ?, ?, ?, ?, ?, 'REAL_HTTP')")
      .run(makeId("diag"), tenant.id, parsed.data.url, now, JSON.stringify(siteChecks), aiRes.data.resumoExecutivo, JSON.stringify(aiRes.data.roadmap));
    getDb()
      .prepare("INSERT INTO cost_ledger (id, tenant_id, tipo, acao, custo_brl, tokens, horas, criado_em) VALUES (?, ?, 'llm', 'Diagnóstico IA + Plano Mestre', ?, ?, 0, ?)")
      .run(makeId("cst"), tenant.id, aiRes.estimatedCostBrl, aiRes.estimatedTokens, now);
    res.json({ siteChecks, ai: aiRes.data, bootstrap: buildBootstrapForUser(req, user) });
  } catch (err) {
    res.status(502).json({ error: err instanceof Error ? err.message : "Erro ao chamar Gemini API." });
  }
});

app.post("/api/ai/onboarding-brain", aiLimiter, requireAuth, requirePermission("ai:execute"), async (req, res) => {
  const user = userOf(req);
  const parsed = z.object({ tenantId: z.string(), notes: z.string().min(10).max(6000) }).safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Envie notas (mínimo 10 caracteres)." });
    return;
  }
  const tenant = listTenants(parsed.data.tenantId)[0];
  const brain = listClientBrains(parsed.data.tenantId)[0];
  if (!tenant || !brain) {
    res.status(404).json({ error: "Cliente não encontrado." });
    return;
  }
  try {
    const aiRes = await aiExtractBrain(parsed.data.notes, tenant);
    const updated = {
      ...brain,
      servicos: aiRes.data.servicos?.length ? aiRes.data.servicos : brain.servicos,
      faixaPreco: aiRes.data.faixaPreco || brain.faixaPreco,
      cidadesBairros: aiRes.data.cidadesBairros?.length ? aiRes.data.cidadesBairros : brain.cidadesBairros,
      capacidadeDiaria: aiRes.data.capacidadeDiaria || brain.capacidadeDiaria,
      horarios: aiRes.data.horarios || brain.horarios,
      garantia: aiRes.data.garantia || brain.garantia,
      tomDeVoz: aiRes.data.tomDeVoz || brain.tomDeVoz,
      nuncaPrometer: aiRes.data.nuncaPrometer?.length ? aiRes.data.nuncaPrometer : brain.nuncaPrometer,
      objecoesRespostas: aiRes.data.objecoesRespostas?.length ? aiRes.data.objecoesRespostas : brain.objecoesRespostas,
      versao: brain.versao + 1,
      atualizadoEm: new Date().toISOString(),
    };
    getDb().prepare("UPDATE client_brains SET versao = ?, atualizado_em = ?, payload_json = ? WHERE tenant_id = ?").run(
      updated.versao, updated.atualizadoEm, JSON.stringify(updated), tenant.id
    );
    getDb().prepare("INSERT INTO cost_ledger (id, tenant_id, tipo, acao, custo_brl, tokens, horas, criado_em) VALUES (?, ?, 'llm', 'Onboarding -> Cérebro', ?, ?, 0, ?)").run(
      makeId("cst"), tenant.id, aiRes.estimatedCostBrl, aiRes.estimatedTokens, updated.atualizadoEm
    );
    res.json({ extracted: aiRes.data, bootstrap: buildBootstrapForUser(req, user) });
  } catch (err) {
    res.status(502).json({ error: err instanceof Error ? err.message : "Erro ao chamar Gemini API." });
  }
});

app.post("/api/ai/site-seo-geo", aiLimiter, requireAuth, requirePermission("ai:execute"), async (req, res) => {
  const user = userOf(req);
  const parsed = z.object({ tenantId: z.string() }).safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "tenantId inválido." });
    return;
  }
  const tenant = listTenants(parsed.data.tenantId)[0];
  const brain = listClientBrains(parsed.data.tenantId)[0];
  if (!tenant || !brain) {
    res.status(404).json({ error: "Cliente não encontrado." });
    return;
  }
  try {
    const aiRes = await aiGenerateSiteCopy(tenant, brain);
    const qa = runAuditorGuardiao(aiRes.data.conteudo, brain);
    const now = new Date().toISOString();
    getDb().prepare("INSERT INTO content_assets (id, tenant_id, frente, tipo, titulo, resumo, conteudo, status, comentario_cliente, qa_resultado_json, criado_em, origem) VALUES (?, ?, 'site_seo_geo', 'landing', ?, ?, ?, 'rascunho', NULL, ?, ?, 'REAL')").run(
      makeId("ast"), tenant.id, aiRes.data.titulo, aiRes.data.resumo, aiRes.data.conteudo, JSON.stringify({ aprovado: Boolean(qa.aprovado), avisos: qa.avisos || [] }), now
    );
    getDb().prepare("INSERT INTO cost_ledger (id, tenant_id, tipo, acao, custo_brl, tokens, horas, criado_em) VALUES (?, ?, 'llm', 'Copy Landing + GEO', ?, ?, 0, ?)").run(
      makeId("cst"), tenant.id, aiRes.estimatedCostBrl, aiRes.estimatedTokens, now
    );
    res.json({ data: aiRes.data, qa, bootstrap: buildBootstrapForUser(req, user) });
  } catch (err) {
    res.status(502).json({ error: err instanceof Error ? err.message : "Erro ao chamar Gemini API." });
  }
});

app.post("/api/ai/social-pack", aiLimiter, requireAuth, requirePermission("ai:execute"), async (req, res) => {
  const user = userOf(req);
  const parsed = z.object({ tenantId: z.string() }).safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "tenantId inválido." });
    return;
  }
  const tenant = listTenants(parsed.data.tenantId)[0];
  const brain = listClientBrains(parsed.data.tenantId)[0];
  if (!tenant || !brain) {
    res.status(404).json({ error: "Cliente não encontrado." });
    return;
  }
  try {
    const aiRes = await aiGenerateSocialPack(tenant, brain);
    const now = new Date().toISOString();
    for (const p of aiRes.data.pecas) {
      const qa = runAuditorGuardiao(p.conteudo, brain);
      getDb().prepare("INSERT INTO content_assets (id, tenant_id, frente, tipo, titulo, resumo, conteudo, status, comentario_cliente, qa_resultado_json, criado_em, origem) VALUES (?, ?, 'social', ?, ?, ?, ?, 'rascunho', NULL, ?, ?, 'REAL')").run(
        makeId("ast"), tenant.id, p.tipo, p.titulo, p.resumo, p.conteudo, JSON.stringify({ aprovado: Boolean(qa.aprovado), avisos: qa.avisos || [] }), now
      );
    }
    getDb().prepare("INSERT INTO cost_ledger (id, tenant_id, tipo, acao, custo_brl, tokens, horas, criado_em) VALUES (?, ?, 'llm', 'Lote Social IA (3 peças)', ?, ?, 0, ?)").run(
      makeId("cst"), tenant.id, aiRes.estimatedCostBrl, aiRes.estimatedTokens, now
    );
    res.json({ data: aiRes.data, bootstrap: buildBootstrapForUser(req, user) });
  } catch (err) {
    res.status(502).json({ error: err instanceof Error ? err.message : "Erro ao chamar Gemini API." });
  }
});

app.post("/api/ai/traffic-ads", aiLimiter, requireAuth, requirePermission("ai:execute"), async (req, res) => {
  const user = userOf(req);
  const parsed = z.object({ tenantId: z.string() }).safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "tenantId inválido." });
    return;
  }
  const tenant = listTenants(parsed.data.tenantId)[0];
  const brain = listClientBrains(parsed.data.tenantId)[0];
  if (!tenant || !brain) {
    res.status(404).json({ error: "Cliente não encontrado." });
    return;
  }
  try {
    const aiRes = await aiGenerateTrafficAds(tenant, brain);
    const now = new Date().toISOString();
    const daily = Math.max(10, Math.min(500, Math.round(aiRes.data.orcamentoDiarioSugeridoBrl)));
    const nextNumRow = getDb().prepare("SELECT MAX(numero) AS m FROM approvals").get() as { m: number | null };
    const nextNum = Number(nextNumRow.m || 0) + 1;
    getDb().prepare(
      "INSERT INTO campaigns (id, tenant_id, canal, nome, status, orcamento_diario_brl, gasto_total_brl, receita_brl, conversas_qualificadas, vendas, cpc_brl, frequencia, pixel_ok, criativo_principal, diagnostico, origem) VALUES (?, ?, ?, ?, 'rascunho_pausado', ?, 0, 0, 0, 0, 0, 0, 0, ?, ?, 'REAL')"
    ).run(makeId("camp"), tenant.id, aiRes.data.canal, aiRes.data.nomeCampanha, daily, aiRes.data.conceitoPrincipal, `Rascunho pausado: ${aiRes.data.justificativa}`);
    getDb().prepare(
      "INSERT INTO approvals (id, numero, tenant_id, escopo, tipo, titulo, detalhe, preview_exato, canal, valor_brl, recomendacao, status, comentario, decidido_por, decidido_em, criado_em, origem) VALUES (?, ?, ?, 'cliente', 'gastar', ?, ?, ?, ?, ?, ?, 'pendente', NULL, NULL, NULL, ?, 'REAL')"
    ).run(
      makeId("dec"), nextNum, tenant.id, `Ativar campanha "${aiRes.data.nomeCampanha}"?`,
      `${aiRes.data.canal} · R$ ${daily}/dia`,
      `Copy proposta: "${aiRes.data.copyAnuncio}"`,
      aiRes.data.canal, daily, aiRes.data.justificativa, now
    );
    getDb().prepare("INSERT INTO cost_ledger (id, tenant_id, tipo, acao, custo_brl, tokens, horas, criado_em) VALUES (?, ?, 'llm', 'Rascunho campanha pausada IA', ?, ?, 0, ?)").run(
      makeId("cst"), tenant.id, aiRes.estimatedCostBrl, aiRes.estimatedTokens, now
    );
    res.json({ data: aiRes.data, bootstrap: buildBootstrapForUser(req, user) });
  } catch (err) {
    res.status(502).json({ error: err instanceof Error ? err.message : "Erro ao chamar Gemini API." });
  }
});

app.post("/api/ai/whatsapp-reply", aiLimiter, requireAuth, requirePermission("ai:execute"), async (req, res) => {
  const user = userOf(req);
  const parsed = z.object({ leadId: z.string() }).safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "leadId inválido." });
    return;
  }
  const lead = listLeads().find((l) => l.id === parsed.data.leadId);
  if (!lead) {
    res.status(404).json({ error: "Lead não encontrado." });
    return;
  }
  const tenant = listTenants(lead.tenantId)[0];
  const brain = listClientBrains(lead.tenantId)[0];
  const ultimaCliente = [...(lead.mensagens || [])].reverse().find((m) => m.autor === "cliente");
  const trava = whatsappPodeResponder({
    textoCliente: ultimaCliente?.texto || "",
    horasDesdeUltimaMensagemCliente: lead.ultimaMsgClienteEm ? (Date.now() - new Date(lead.ultimaMsgClienteEm).getTime()) / 3600000 : 0,
    templateAprovado: false,
  });
  if (!trava.pode) {
    res.status(409).json({ error: `WhatsApp travado pela fonte única: ${trava.motivo}.` });
    return;
  }
  try {
    const aiRes = await aiDraftWhatsappReply(tenant, brain, lead.mensagens);
    const qa = runAuditorGuardiao(aiRes.data.resposta, brain);
    getDb().prepare("INSERT INTO cost_ledger (id, tenant_id, tipo, acao, custo_brl, tokens, horas, criado_em) VALUES (?, ?, 'llm', 'Rascunho WhatsApp IA', ?, ?, 0, ?)").run(
      makeId("cst"), tenant.id, aiRes.estimatedCostBrl, aiRes.estimatedTokens, new Date().toISOString()
    );
    res.json({ draft: aiRes.data, qa, bootstrap: buildBootstrapForUser(req, user) });
  } catch (err) {
    res.status(502).json({ error: err instanceof Error ? err.message : "Erro ao chamar Gemini API." });
  }
});

app.post("/api/ai/autocriar-script", aiLimiter, requireAuth, requirePermission("ai:execute"), async (req, res) => {
  const user = userOf(req);
  const parsed = z.object({ problema: z.string().min(8).max(1000) }).safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Descreva a tarefa repetida." });
    return;
  }
  try {
    const aiRes = await aiAutocreateScript(parsed.data.problema);
    const sandbox = runInSandbox(aiRes.data.codigo, aiRes.data.testes);
    const firstTenant = listTenants()[0]?.id || "alpha-peliculas";
    getDb().prepare("INSERT INTO cost_ledger (id, tenant_id, tipo, acao, custo_brl, tokens, horas, criado_em) VALUES (?, ?, 'llm', 'Arquiteto -> script candidato', ?, ?, 0, ?)").run(
      makeId("cst"), firstTenant, aiRes.estimatedCostBrl, aiRes.estimatedTokens, new Date().toISOString()
    );
    res.json({ candidate: aiRes.data, sandbox, bootstrap: buildBootstrapForUser(req, user) });
  } catch (err) {
    res.status(502).json({ error: err instanceof Error ? err.message : "Erro ao chamar Gemini API." });
  }
});

// --- Serve Frontend ---
async function start(): Promise<void> {
  getDb(); // Initialize SQLite schema & seed right at startup
  const distDir = path.resolve(process.cwd(), "dist");
  const isProd = process.env.NODE_ENV === "production" && fs.existsSync(distDir);

  if (isProd) {
    app.use(express.static(distDir));
    app.get("/{*splat}", (_req, res) => {
      res.sendFile(path.join(distDir, "index.html"));
    });
  } else {
    const vite = await createViteServer({
      server: { middlewareMode: true },
      appType: "spa",
    });
    app.use(vite.middlewares);
  }

  startBackgroundWorker(60_000);
  app.listen(PORT, HOST, () => {
    console.log(`Nyroh OS (${getEnvMode()}) rodando em http://${HOST}:${PORT} · DB: node:sqlite · Worker SLA ativo`);
  });
}

start().catch((err) => {
  console.error("Falha ao iniciar servidor:", err);
  process.exit(1);
});
