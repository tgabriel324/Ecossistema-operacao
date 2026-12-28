import type express from "express";
import type { BootstrapPayload, ClientPortalBootstrap, InternalBootstrap, Tenant, TenantCliente, UserAccount } from "../shared/types.ts";
import { getAuthSession } from "./auth.ts";
import { envioLigado } from "./canais/whatsapp.ts";
import { iaDoCliente } from "./cerebro.ts";
import {
  computeAllMargins, getDb, getOrganization, listAgents, listApprovals, listAuditLogs, listCampaigns, listClientBrains,
  listContentAssets, listContracts, listCostLedger, listDiagnoses, listFiles, listLeads, listLosses, listMasterChecklist,
  listNicheBrains, listNotifications, listPayments, listQueueJobs, listQuotes, listReviews, listSales, listScripts,
  listSitePages, listSupportTickets, listTenants, listUsersPublic, listVariablesHistory, listWebhookEvents, listWorkOrders,
} from "./db.ts";
import { estadoIa } from "./ia/provedores.ts";
import { listIntegrationsStatus } from "./integrations.ts";
import { estadoParaTela } from "./nucleo.ts";
import { competenciaDe, listarRegrasDeNicho, relatoriosFechados, resumoDoMes } from "./relatorio.ts";
import { isClientRole } from "./security.ts";
import { getLastWorkerStatus } from "./worker.ts";

/** Lista fechada: campo novo no banco só chega ao cliente se for escrito aqui. */
export function tenantParaCliente(t: Tenant): TenantCliente {
  return {
    id: t.id, nome: t.nome, marca: t.marca, nicho: t.nicho, cidade: t.cidade, status: t.status === "risco" ? "ativo" : t.status,
    plano: t.plano, mensalidadeBrl: t.mensalidadeBrl, verbaAnuncioBrl: t.verbaAnuncioBrl, origem: t.origem, imagemSlot: t.imagemSlot,
    siteUrl: t.siteUrl, whatsappDisplay: t.whatsappDisplay, etapaOnboarding: t.etapaOnboarding, criadoEm: t.criadoEm,
  };
}

function bootstrapVitor(auth: InternalBootstrap["auth"]): InternalBootstrap {
  return {
    mode: "internal", auth, organization: getOrganization(),
    integrations: listIntegrationsStatus(null).filter((i) => i.provider === "datastorm"),
    tenants: [], users: [], contracts: [], payments: [], clientBrains: [], nicheBrains: [], leads: [], quotes: [], sales: [],
    losses: [], workOrders: [], queueJobs: [], agents: [], scriptsLibrary: [], contentAssets: [], campaigns: [], sitePages: [],
    reviews: [], approvals: [], files: [], auditLogs: [], costLedger: [], supportTickets: [], notifications: [],
    variablesHistory: [], diagnoses: [], webhookEvents: [], masterChecklist: [], marginReports: [],
    aiConfigured: false, activeModel: "", workerStatus: null,
    nucleo: { ligado: false, pendentes: 0, parados: [], decisoes: [] }, iaFalta: null, iaPorCliente: [], regrasDeNicho: [], canais: [],
  };
}

const canais = (tenantId: string | null = null): InternalBootstrap["canais"] =>
  (getDb().prepare("SELECT provider, conta_externa, tenant_id FROM canais_tenant WHERE (? IS NULL OR tenant_id = ?) ORDER BY criado_em").all(tenantId, tenantId) as Array<Record<string, string>>).map((c) => ({
    provider: c.provider!, contaExterna: c.conta_externa!, tenantId: c.tenant_id!,
  }));

export function buildBootstrapForUser(req: express.Request, user: UserAccount): BootstrapPayload {
  const auth = getAuthSession(req);
  if (isClientRole(user.role)) {
    const tid = user.tenantId;
    if (!tid) throw new Error("Usuário cliente sem tenant vinculado.");
    const tenant = tenantParaCliente(listTenants(tid)[0]!);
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
      notifications: listNotifications(tid, [user.role, "cliente"]),
      aiConfigured: estadoIa().configurada,
      whatsappLigado: envioLigado() && canais(tid).some((c) => c.provider === "whatsapp"),
      mesAtual: resumoDoMes(tid, competenciaDe()),
      mesesFechados: relatoriosFechados(tid),
    };
    return payload;
  }

  if (user.role === "vitor") return bootstrapVitor(auth);

  // Papéis internos com acesso à operação dos clientes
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
    agents: listAgents(),
    scriptsLibrary: listScripts(),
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
    aiConfigured: estadoIa().configurada,
    activeModel: estadoIa().modelo,
    workerStatus: getLastWorkerStatus(),
    nucleo: estadoParaTela(),
    iaFalta: estadoIa().falta,
    iaPorCliente: showFinance ? listTenants().map((t) => iaDoCliente(t.id)) : [],
    regrasDeNicho: listarRegrasDeNicho(),
    canais: canais(),
  };
  return payload;
}

