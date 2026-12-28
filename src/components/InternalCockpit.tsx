import { useEffect, useState } from "react";
import {
  Check,
  CheckCircle2,
  Database,
  Globe,
  LogOut,
  Play,
  RotateCcw,
  ShieldCheck,
  Sparkles,
} from "lucide-react";
import type { InternalBootstrap, ScriptTestCase } from "../../shared/types.ts";
import { api, formatBrl, formatBrlExact, formatDateTime, formatRelativeTime } from "../lib/api.ts";
import { CanaisPanel, IaPorClientePanel, NucleoPanel, RegrasDeNichoPanel } from "./CerebroPanels.tsx";
import { SocialAndAssetsSection } from "./SocialAndAssetsSection.tsx";
import {
  CampaignsPanel,
  DiagnosesPanel,
  FileUploadAndListPanel,
  QuotesAndWorkOrdersPanel,
  ReviewsPanel,
  SitePagesPanel,
} from "./DeliverablesPanels.tsx";
import {
  NewTenantAndOnboardingPanel,
  NicheBrainsPanel,
  UsersManagementPanel,
  VitorAcquisitionPanel,
} from "./InternalManagementPanels.tsx";

type CockpitTab = "dono" | "operacao" | "clientes" | "frentes" | "agentes" | "financeiro" | "qualidade";

const NAV: Array<{ id: CockpitTab; label: string }> = [
  { id: "dono", label: "Dono" },
  { id: "operacao", label: "Operação" },
  { id: "clientes", label: "Clientes" },
  { id: "frentes", label: "Frentes" },
  { id: "agentes", label: "Agentes e scripts" },
  { id: "financeiro", label: "Financeiro" },
  { id: "qualidade", label: "Qualidade" },
];

const EXAMPLE_SCRIPT = {
  nome: "validar-alcada-desconto",
  frente: "WhatsApp",
  descricao: "Aprova desconto automático até 5% e exige humano acima disso.",
  codigo: `function executar(entrada) {
  const pct = Number(entrada.percentual);
  if (!Number.isFinite(pct) || pct < 0 || pct > 100) return { ok: false, motivo: "percentual invalido" };
  return { ok: pct <= 5, exigeAprovacao: pct > 5 };
}`,
  testes: [
    { nome: "Pix 5% automatico", entrada: { percentual: 5 }, esperadoOk: true, esperadoCampo: "exigeAprovacao", esperadoValor: false },
    { nome: "Desconto 10% exige dono", entrada: { percentual: 10 }, esperadoOk: false, esperadoCampo: "exigeAprovacao", esperadoValor: true },
  ] satisfies ScriptTestCase[],
};

interface InternalCockpitProps {
  data: InternalBootstrap;
  onBootstrapUpdate: (b: InternalBootstrap) => void;
  onLogout: () => void;
  onNotify: (msg: string, tone?: "ok" | "error") => void;
}

export function InternalCockpit({ data, onBootstrapUpdate, onLogout, onNotify }: InternalCockpitProps) {
  const { auth } = data;
  const [tab, setTab] = useState<CockpitTab>("dono");
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [tab]);
  const [selectedTenantId, setSelectedTenantId] = useState<string>(data.tenants[0]?.id || "alpha-peliculas");
  const [busy, setBusy] = useState<string | null>(null);

  // Finance hours editor
  const [hoursDraft, setHoursDraft] = useState<Record<string, string>>({});

  // Scripts & Sandbox
  const [scriptOutput, setScriptOutput] = useState<{ id: string; output: Record<string, unknown> } | null>(null);
  const [problema, setProblema] = useState("Checar se um orçamento já passou de R$ 2.500 e exigir aprovação humana");

  // Fronts
  const [diagUrl, setDiagUrl] = useState("");
  const [frontOutput, setFrontOutput] = useState<Record<string, unknown> | null>(null);
  const [notes, setNotes] = useState("");
  const [reviewName, setReviewName] = useState("");

  const activeTenant = data.tenants.find((t) => t.id === selectedTenantId) || data.tenants[0];
  const pendentes = data.approvals.filter((a) => a.status === "pendente");
  // O sim do cliente é do cliente. Aqui só entra o que a Nyroh decide.
  const pendingApprovals = pendentes.filter((a) => a.escopo === "interno");
  const esperandoCliente = pendentes.length - pendingApprovals.length;
  const soThomas = ["gastar", "apagar", "fechar", "mudar_preco", "desconto", "mensagem_sensivel"];
  const fireJobs = data.queueJobs.filter((j) => j.status === "pending" && j.fogo);
  const openJobs = data.queueJobs.filter((j) => j.status === "pending");
  const riskTenants = data.tenants.filter((t) => t.riscoCancelamento || t.status === "risco");
  const paidRevenue = data.payments.filter((p) => p.status === "pago").reduce((a, p) => a + p.valorBrl, 0);
  const lateRevenue = data.payments.filter((p) => p.status === "atrasado").reduce((a, p) => a + p.valorBrl, 0);
  const mrr = data.tenants.reduce((a, t) => a + t.mensalidadeBrl, 0);
  const canWriteFinance = auth.permissions.includes("finance:write");
  const canWriteQueue = auth.permissions.includes("queue:write");
  const canRunScripts = auth.permissions.includes("scripts:run");
  const canAuditApprove = auth.permissions.includes("scripts:audit_approve");
  const canPromote = auth.permissions.includes("scripts:promote");
  const canManageBackup = auth.permissions.includes("backup:manage");
  const canUseAi = auth.permissions.includes("ai:execute");
  const canEditBrain = auth.permissions.includes("brain:write");
  const canWriteContent = auth.permissions.includes("content:write");
  const canApproveContent = auth.permissions.includes("content:approve");

  if (auth.user?.role === "vitor") {
    return (
      <VitorAcquisitionPanel
        integrations={data.integrations}
        onLogout={onLogout}
      />
    );
  }

  async function runAction<T>(key: string, fn: () => Promise<T>, okMsg: string) {
    setBusy(key);
    try {
      await fn();
      onNotify(okMsg);
    } catch (err) {
      onNotify(err instanceof Error ? err.message : "Erro ao executar ação.", "error");
    } finally {
      setBusy(null);
    }
  }

  return (
    <div className="min-h-screen bg-[#F6F7F8] text-[#11161A]">
      {/* Header */}
      <header className="sticky top-0 z-30 border-b border-[#E2E5E9] bg-white">
        <div className="mx-auto flex h-14 max-w-[1360px] items-center justify-between gap-4 px-4 sm:px-6">
          <div className="flex items-center gap-3">
            <span className="font-display text-lg font-semibold tracking-tight">Nyroh</span>
            <span className="hidden text-xs text-[#64707D] sm:inline">Cockpit interno</span>
          </div>

          <nav className="flex items-center gap-1 overflow-x-auto" aria-label="Navegação interna">
            {NAV.map((item) => (
              <button
                key={item.id}
                type="button"
                onClick={() => setTab(item.id)}
                className={`whitespace-nowrap rounded-md px-2.5 py-1.5 text-xs font-medium transition-colors sm:px-3 sm:text-sm ${
                  tab === item.id
                    ? "bg-[#11161A] text-white"
                    : "text-[#4B5563] hover:bg-[#F6F7F8] hover:text-[#11161A]"
                }`}
              >
                {item.label}
              </button>
            ))}
          </nav>

          <div className="flex items-center gap-2.5">
            <span className="hidden text-xs text-[#64707D] lg:inline">
              {auth.user?.nome} ({auth.user?.role})
            </span>
            <button
              type="button"
              onClick={onLogout}
              className="inline-flex items-center gap-1.5 rounded-lg border border-[#D4D8DF] px-3 py-1.5 text-xs font-medium hover:bg-[#F6F7F8]"
            >
              <LogOut className="h-3.5 w-3.5" />
              Sair
            </button>
          </div>
        </div>
      </header>

      {/* Environment Banner */}
      <div className="border-b border-[#E8EAED] bg-[#FAFAFB]">
        <div className="mx-auto flex max-w-[1360px] flex-wrap items-center justify-between gap-2 px-4 py-2 text-xs text-[#64707D] sm:px-6">
          <span>
            <strong className="font-semibold text-[#374151]">
              {auth.envMode === "demo" ? "EXEMPLO · MODO DEMO" : "PRODUÇÃO"}
            </strong>{" "}
            · {data.nucleo.ligado ? "Agentes ligados" : "Agentes desligados: o núcleo não respondeu"}
          </span>
          <span>
            {data.aiConfigured ? `IA ligada (${data.activeModel})` : `IA desligada. ${data.iaFalta ?? ""}`}
          </span>
        </div>
      </div>

      <main className="mx-auto max-w-[1360px] space-y-6 px-4 py-6 sm:px-6">
        {/* 1. DONO */}
        {tab === "dono" && (
          <div className="space-y-6">
            <div>
              <h1 className="font-display text-2xl font-semibold tracking-tight">Visão do dono</h1>
              <p className="mt-1 text-sm text-[#64707D]">O que só você decide, o que está pegando fogo e se o dinheiro está entrando.</p>
            </div>

            <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
              <section className="rounded-xl border border-[#E2E5E9] bg-white p-6 lg:col-span-7">
                <h2 className="font-display text-base font-semibold">Esperando a sua decisão</h2>
                <div className="mt-3 divide-y divide-[#ECEEF1]">
                  {pendingApprovals.length === 0 ? (
                    <p className="py-4 text-sm text-[#64707D]">Nenhuma decisão pendente.</p>
                  ) : (
                    pendingApprovals.map((a) => (
                      <div key={a.id} className="flex flex-wrap items-center justify-between gap-3 py-3.5">
                        <div className="min-w-0 flex-1">
                          <p className="text-xs text-[#64707D]">
                            #{a.numero} · {a.canal} · {data.tenants.find((t) => t.id === a.tenantId)?.nome}
                          </p>
                          <p className="font-medium text-[#11161A]">{a.titulo}</p>
                          {a.valorBrl !== null && <p className="text-sm font-semibold tabular-nums">{formatBrlExact(a.valorBrl)}</p>}
                          <p className="mt-1 rounded-lg bg-[#F6F7F8] p-2.5 text-xs">{a.previewExato}</p>
                          <p className="mt-1 text-xs text-[#64707D]">{a.recomendacao}</p>
                        </div>
                        {(auth.user?.role === "thomas" || (!soThomas.includes(a.tipo) && auth.permissions.includes("approvals:decide_internal"))) && (
                          <div className="flex gap-2">
                            <button
                              type="button"
                              disabled={busy === a.id}
                              onClick={() =>
                                runAction(
                                  a.id,
                                  async () => {
                                    const res = await api.decideApproval(a.id, "aprovado");
                                    onBootstrapUpdate(res.bootstrap as InternalBootstrap);
                                  },
                                  `Decisão #${a.numero} aprovada.`
                                )
                              }
                              className="inline-flex items-center gap-1 rounded-lg bg-[#11161A] px-3 py-1.5 text-xs font-medium text-white"
                            >
                              <Check className="h-3.5 w-3.5" /> Aprovar
                            </button>
                            <button
                              type="button"
                              disabled={busy === a.id}
                              onClick={() =>
                                runAction(
                                  a.id,
                                  async () => {
                                    const res = await api.decideApproval(a.id, "recusado");
                                    onBootstrapUpdate(res.bootstrap as InternalBootstrap);
                                  },
                                  `Decisão #${a.numero} recusada.`
                                )
                              }
                              className="rounded-lg border border-[#D4D8DF] px-3 py-1.5 text-xs font-medium"
                            >
                              Recusar
                            </button>
                          </div>
                        )}
                      </div>
                    ))
                  )}
                </div>
              </section>

              <section className="rounded-xl border border-[#E2E5E9] bg-white p-6 lg:col-span-5">
                <div className="flex items-center justify-between gap-2">
                  <h2 className="font-display text-base font-semibold">Fogo primeiro</h2>
                  {canWriteQueue && (
                    <button
                      type="button"
                      disabled={busy === "worker"}
                      onClick={() =>
                        runAction(
                          "worker",
                          async () => {
                            const res = await api.runWorkerNow();
                            onBootstrapUpdate(res.bootstrap as InternalBootstrap);
                          },
                          "Conferi prazos, cobranças e o que estava parado."
                        )
                      }
                      className="rounded-md border border-[#D4D8DF] px-2.5 py-1 text-[11px] font-medium hover:bg-[#F6F7F8]"
                    >
                      Conferir agora
                    </button>
                  )}
                </div>
                <div className="mt-3 divide-y divide-[#ECEEF1]">
                  {fireJobs.map((j) => (
                    <div key={j.id} className="py-3 text-sm">
                      <p className="text-xs font-semibold text-[#9E2A22]">Urgente · {j.dono} · {j.prazo}</p>
                      <p className="mt-0.5 font-medium">{j.titulo}</p>
                      <p className="text-xs text-[#64707D]">{j.bloqueio || j.proximoPasso}</p>
                    </div>
                  ))}
                  {fireJobs.length === 0 && <p className="py-3 text-sm text-[#64707D]">Sem incêndios abertos.</p>}
                </div>
                {data.workerStatus && (
                  <p className="mt-3 border-t border-[#ECEEF1] pt-2.5 text-[11px] text-[#64707D]">
                    Último worker ({formatDateTime(data.workerStatus.ultimaExecucaoEm)}):{" "}
                    {data.workerStatus.pagamentosMarcadosAtrasados} cobrança(s) atrasada(s) ·{" "}
                    {data.workerStatus.webhooksReprocessados} webhook(s) ·{" "}
                    {data.workerStatus.notificacoesSlaCriadas} alerta(s) SLA ·{" "}
                    {data.workerStatus.candidatosRetencaoLgpd} ticket(s) &gt;180d
                  </p>
                )}
              </section>
            </div>

            <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
              <div className="rounded-xl border border-[#E2E5E9] bg-white p-5">
                <p className="text-xs text-[#64707D]">Dinheiro entrando (pago)</p>
                <p className="mt-2 font-display text-2xl font-semibold tabular-nums text-[#1D6F4B]">{formatBrl(paidRevenue)}</p>
                <p className="mt-1 text-xs text-[#64707D] tabular-nums">Mensalidades contratadas: {formatBrl(mrr)}</p>
              </div>
              <div className="rounded-xl border border-[#E2E5E9] bg-white p-5">
                <p className="text-xs text-[#64707D]">Dinheiro em risco</p>
                <p className="mt-2 font-display text-2xl font-semibold tabular-nums text-[#9E2A22]">{formatBrl(lateRevenue)}</p>
                <p className="mt-1 text-xs text-[#64707D]">{riskTenants.length} conta(s) em risco</p>
              </div>
              <div className="rounded-xl border border-[#E2E5E9] bg-white p-5">
                <p className="text-xs text-[#64707D]">Fogo na fila</p>
                <p className="mt-2 font-display text-2xl font-semibold tabular-nums text-[#9E2A22]">{fireJobs.length}</p>
                <p className="mt-1 text-xs text-[#64707D]">{openJobs.length} tarefa(s) abertas</p>
              </div>
              <div className="rounded-xl border border-[#E2E5E9] bg-white p-5">
                <p className="text-xs text-[#64707D]">Aprovações pendentes</p>
                <p className="mt-2 font-display text-2xl font-semibold tabular-nums">{pendingApprovals.length}</p>
                <p className="mt-1 text-xs text-[#64707D]">{esperandoCliente} esperando o cliente</p>
              </div>
            </div>

            {data.notifications.filter((n) => !n.lida).length > 0 && (
              <div className="rounded-xl border border-[#E2E5E9] bg-white p-5 space-y-2">
                <h3 className="font-display text-sm font-semibold">Notificações e alertas SLA</h3>
                {data.notifications.filter((n) => !n.lida).slice(0, 6).map((n) => (
                  <div key={n.id} className="flex flex-wrap items-center justify-between gap-2 border-t border-[#ECEEF1] pt-2 text-xs">
                    <span><strong>{n.titulo}:</strong> {n.texto} <span className="text-[#64707D]">({formatDateTime(n.criadoEm)})</span></span>
                    <button
                      type="button"
                      onClick={() =>
                        runAction(
                          `ntf-${n.id}`,
                          async () => {
                            const res = await api.markNotificationRead(n.id);
                            onBootstrapUpdate(res.bootstrap as InternalBootstrap);
                          },
                          "Notificação marcada como lida."
                        )
                      }
                      className="rounded border border-[#D4D8DF] px-2 py-0.5 text-[11px]"
                    >
                      Marcar lida
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* 2. OPERAÇÃO */}
        {tab === "operacao" && (
          <div className="space-y-6">
            <div className="overflow-hidden rounded-xl border border-[#E2E5E9] bg-white">
              <div className="border-b border-[#ECEEF1] px-6 py-4">
                <h2 className="font-display text-base font-semibold">Fila viva de operação ({openJobs.length} aberta(s))</h2>
              </div>
              <div className="overflow-x-auto">
                <table className="w-full min-w-[820px] text-left text-xs">
                  <thead>
                    <tr className="border-b border-[#ECEEF1] bg-[#FAFAFB] font-medium text-[#64707D]">
                      <th className="px-6 py-3">Tarefa</th>
                      <th className="px-4 py-3">Cliente / Frente</th>
                      <th className="px-4 py-3">Agente / Dono</th>
                      <th className="px-4 py-3">Bloqueio / Prova</th>
                      <th className="px-4 py-3">Prazo</th>
                      <th className="px-6 py-3 text-right">Ação</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#ECEEF1]">
                    {data.queueJobs.map((j) => (
                      <tr key={j.id}>
                        <td className="px-6 py-3">
                          <span className={j.fogo ? "font-semibold text-[#9E2A22]" : "font-medium text-[#11161A]"}>
                            {j.titulo}
                          </span>
                          <p className="text-[#64707D]">Próx: {j.proximoPasso}</p>
                        </td>
                        <td className="px-4 py-3 text-[#374151]">
                          {data.tenants.find((t) => t.id === j.tenantId)?.nome || j.tenantId} · {j.frente}
                        </td>
                        <td className="px-4 py-3 text-[#374151]">{j.agenteId} · {j.dono}</td>
                        <td className="px-4 py-3 text-[#64707D]">{j.bloqueio || j.prova || "sem bloqueio"}</td>
                        <td className="px-4 py-3 text-[#374151]">{j.prazo}</td>
                        <td className="px-6 py-3 text-right">
                          {j.status === "pending" && canWriteQueue ? (
                            <button
                              type="button"
                              disabled={busy === j.id}
                              onClick={() =>
                                runAction(
                                  j.id,
                                  async () => {
                                    const res = await api.resolveQueueJob(j.id);
                                    onBootstrapUpdate(res.bootstrap as InternalBootstrap);
                                  },
                                  "Tarefa concluída."
                                )
                              }
                              className="inline-flex items-center gap-1 rounded-md border border-[#D4D8DF] px-2.5 py-1 hover:bg-[#F6F7F8]"
                            >
                              <CheckCircle2 className="h-3.5 w-3.5" /> Concluir
                            </button>
                          ) : (
                            <span className="text-[#1D6F4B]">{j.status}</span>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            {data.webhookEvents.length > 0 && (
              <div className="rounded-xl border border-[#E2E5E9] bg-white p-6">
                <h3 className="font-display text-sm font-semibold">Mensagens e pagamentos que chegaram de fora</h3>
                <div className="mt-3 divide-y divide-[#ECEEF1] text-xs">
                  {data.webhookEvents.map((w) => (
                    <div key={w.id} className="flex flex-wrap justify-between gap-2 py-2">
                      <span className="min-w-0 break-all font-mono">{w.provider} · {w.externalEventId}: {w.erro || w.resumo}</span>
                      <span className="flex items-center gap-2 text-[#64707D]">
                        {w.status} · {formatDateTime(w.recebidoEm)}
                        {(w.status === "erro" || w.status === "retry") && canWriteQueue && (
                          <button type="button" disabled={busy === w.id} onClick={() => runAction(w.id, async () => onBootstrapUpdate((await api.reprocessarWebhook(w.id)).bootstrap as InternalBootstrap), "Tentei de novo. Veja o estado na lista.")} className="rounded border border-[#D4D8DF] px-2 py-1 font-medium text-[#11161A]">Tentar de novo</button>
                        )}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}
            {activeTenant && (
              <QuotesAndWorkOrdersPanel
                tenantId={activeTenant.id}
                quotes={data.quotes}
                workOrders={data.workOrders}
                canWrite={canWriteQueue}
                onBootstrapUpdate={(b) => onBootstrapUpdate(b as InternalBootstrap)}
                onToast={(m) => onNotify(m, "ok")}
                onError={(m) => onNotify(m, "error")}
              />
            )}
          </div>
        )}

        {/* 3. CLIENTES */}
        {tab === "clientes" && (
          <div className="space-y-6">
          <div className="overflow-hidden rounded-xl border border-[#E2E5E9] bg-white">
            <div className="border-b border-[#ECEEF1] px-6 py-4">
              <h2 className="font-display text-base font-semibold">Carteira de clientes ({data.tenants.length})</h2>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full min-w-[820px] text-left text-xs">
                <thead>
                  <tr className="border-b border-[#ECEEF1] bg-[#FAFAFB] font-medium text-[#64707D]">
                    <th className="px-6 py-3">Empresa</th>
                    <th className="px-4 py-3">Plano</th>
                    <th className="px-4 py-3">Saúde / Risco</th>
                    <th className="px-4 py-3">Onboarding</th>
                    <th className="px-6 py-3">Upgrade potencial</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#ECEEF1]">
                  {data.tenants.map((t) => (
                    <tr key={t.id}>
                      <td className="px-6 py-3.5">
                        <p className="font-semibold text-[#11161A]">{t.nome}</p>
                        <p className="text-[#64707D]">{t.cidade} · {t.nicho} · {t.origem}</p>
                      </td>
                      <td className="px-4 py-3.5 tabular-nums">
                        {t.plano === "downsell_380" ? "R$ 380, pagamento único" : "R$ 1.000 por mês"}
                      </td>
                      <td className="px-4 py-3.5">
                        <span className={t.riscoCancelamento ? "font-semibold text-[#9E2A22]" : "font-medium text-[#1D6F4B]"}>
                          {t.riscoCancelamento ? "Risco de cancelar" : t.saudeConta}
                        </span>
                        {t.motivoRisco && <p className="text-[#64707D]">{t.motivoRisco}</p>}
                      </td>
                      <td className="px-4 py-3.5 tabular-nums">{t.etapaOnboarding}/12 etapas</td>
                      <td className="px-6 py-3.5 text-[#4B5563]">{t.upgradePotencial || "nenhum"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

            <NewTenantAndOnboardingPanel
              tenants={data.tenants}
              brains={data.clientBrains}
              selectedTenantId={selectedTenantId}
              onSelectTenant={setSelectedTenantId}
              canEdit={canEditBrain}
              onBootstrapUpdate={onBootstrapUpdate}
              onToast={(m) => onNotify(m, "ok")}
              onError={(m) => onNotify(m, "error")}
            />

            {(data.users.length > 0 || auth.user?.role === "thomas") && (
              <UsersManagementPanel
                users={data.users}
                tenants={data.tenants}
                currentUserId={auth.user?.id || ""}
                canManage={auth.user?.role === "thomas"}
                onBootstrapUpdate={onBootstrapUpdate}
                onToast={(m) => onNotify(m, "ok")}
                onError={(m) => onNotify(m, "error")}
              />
            )}
          </div>
        )}

        {/* 4. FRENTES */}
        {tab === "frentes" && activeTenant && (
          <div className="space-y-6">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <h2 className="font-display text-lg font-semibold">Execução por frentes · {activeTenant.nome}</h2>
              <div className="flex gap-1 rounded-lg border border-[#E2E5E9] bg-white p-1">
                {data.tenants.map((t) => (
                  <button
                    key={t.id}
                    type="button"
                    onClick={() => setSelectedTenantId(t.id)}
                    className={`rounded-md px-3 py-1 text-xs font-medium ${
                      selectedTenantId === t.id ? "bg-[#11161A] text-white" : "text-[#4B5563]"
                    }`}
                  >
                    {t.nome.split(" ")[0]}
                  </button>
                ))}
              </div>
            </div>

            <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
              {/* Diagnóstico */}
              <div className="rounded-xl border border-[#E2E5E9] bg-white p-5 space-y-3">
                <h3 className="font-display text-sm font-semibold">Diagnóstico real de URL & GEO</h3>
                <div className="flex gap-2">
                  <div className="relative flex-1">
                    <Globe className="pointer-events-none absolute left-2.5 top-2 h-4 w-4 text-[#64707D]" />
                    <input
                      placeholder="https://site do cliente"
                      value={diagUrl}
                      onChange={(e) => setDiagUrl(e.target.value)}
                      className="w-full rounded-lg border border-[#D4D8DF] py-1.5 pl-8 pr-2 text-xs"
                    />
                  </div>
                  <button
                    type="button"
                    disabled={!canRunScripts || busy === "diag-s"}
                    onClick={() =>
                      runAction(
                        "diag-s",
                        async () => {
                          const res = await api.runScript("diagnostico-site", { tenantId: activeTenant.id, url: diagUrl });
                          onBootstrapUpdate(res.bootstrap as InternalBootstrap);
                          setFrontOutput(res.output);
                        },
                        "Checagem HTTP executada."
                      )
                    }
                    className="rounded-lg border border-[#D4D8DF] px-3 py-1.5 text-xs font-medium"
                  >
                    Script
                  </button>
                  <button
                    type="button"
                    disabled={!canUseAi || busy === "diag-a"}
                    onClick={() =>
                      runAction(
                        "diag-a",
                        async () => {
                          const res = await api.aiDiagnostico(activeTenant.id, diagUrl);
                          onBootstrapUpdate(res.bootstrap as InternalBootstrap);
                          setFrontOutput(res.ai);
                        },
                        "Plano mestre gerado com IA."
                      )
                    }
                    className="rounded-lg bg-[#11161A] px-3 py-1.5 text-xs font-medium text-white disabled:opacity-50"
                  >
                    IA
                  </button>
                </div>
              </div>

              {/* Onboarding Brain Extraction */}
              <div className="rounded-xl border border-[#E2E5E9] bg-white p-5 space-y-3">
                <h3 className="font-display text-sm font-semibold">Onboarding → Cérebro do Cliente (IA)</h3>
                <textarea
                  rows={2}
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                  placeholder="Cole notas da call de onboarding..."
                  className="w-full rounded-lg border border-[#D4D8DF] p-2 text-xs"
                />
                <button
                  type="button"
                  disabled={!canUseAi || busy === "onb"}
                  onClick={() =>
                    runAction(
                      "onb",
                      async () => {
                        const res = await api.aiOnboardingBrain(activeTenant.id, notes);
                        onBootstrapUpdate(res.bootstrap as InternalBootstrap);
                        setNotes("");
                      },
                      "Cérebro estruturado!"
                    )
                  }
                  className="inline-flex items-center gap-1.5 rounded-lg bg-[#11161A] px-3 py-1.5 text-xs font-medium text-white disabled:opacity-50"
                >
                  <Sparkles className="h-3.5 w-3.5" /> Extrair para Cérebro
                </button>
              </div>

              {/* Ações rápidas das frentes */}
              <div className="rounded-xl border border-[#E2E5E9] bg-white p-5 space-y-3 lg:col-span-2">
                <h3 className="font-display text-sm font-semibold">Ações de execução (Site/GEO, Social, Tráfego, Reputação)</h3>
                <div className="flex flex-wrap gap-2">
                  <button
                    type="button"
                    onClick={() =>
                      runAction(
                        "geo",
                        async () => {
                          const res = await api.runScript("validador-schema-geo", { tenantId: activeTenant.id });
                          onBootstrapUpdate(res.bootstrap as InternalBootstrap);
                          setFrontOutput(res.output);
                        },
                        "Schema JSON-LD (GEO) gerado."
                      )
                    }
                    className="rounded-lg border border-[#D4D8DF] px-3 py-1.5 text-xs font-medium"
                  >
                    Gerar Schema JSON-LD
                  </button>
                  <button
                    type="button"
                    onClick={() =>
                      runAction(
                        "vigia",
                        async () => {
                          const res = await api.runScript("vigia-trafego", { tenantId: activeTenant.id });
                          onBootstrapUpdate(res.bootstrap as InternalBootstrap);
                          setFrontOutput(res.output);
                        },
                        "Vigia de tráfego executado."
                      )
                    }
                    className="rounded-lg border border-[#D4D8DF] px-3 py-1.5 text-xs font-medium"
                  >
                    Rodar Vigia de Tráfego
                  </button>
                  <button
                    type="button"
                    disabled={!canUseAi}
                    onClick={() =>
                      runAction(
                        "soc",
                        async () => {
                          const res = await api.aiSocialPack(activeTenant.id);
                          onBootstrapUpdate(res.bootstrap as InternalBootstrap);
                        },
                        "Lote social criado em rascunho."
                      )
                    }
                    className="rounded-lg bg-[#11161A] px-3 py-1.5 text-xs font-medium text-white disabled:opacity-50"
                  >
                    Gerar lote social (IA)
                  </button>
                  <button
                    type="button"
                    disabled={!canUseAi}
                    onClick={() =>
                      runAction(
                        "trf",
                        async () => {
                          const res = await api.aiTrafficAds(activeTenant.id);
                          onBootstrapUpdate(res.bootstrap as InternalBootstrap);
                        },
                        "Campanha pausada criada + aprovação aberta."
                      )
                    }
                    className="rounded-lg bg-[#11161A] px-3 py-1.5 text-xs font-medium text-white disabled:opacity-50"
                  >
                    Criar campanha pausada (IA)
                  </button>
                  <div className="flex gap-1.5">
                    <input
                      value={reviewName}
                      onChange={(e) => setReviewName(e.target.value)}
                      placeholder="Cliente p/ avaliação"
                      className="rounded-lg border border-[#D4D8DF] px-2.5 py-1 text-xs"
                    />
                    <button
                      type="button"
                      onClick={() =>
                        runAction(
                          "rev",
                          async () => {
                            const res = await api.requestReview(activeTenant.id, reviewName);
                            onBootstrapUpdate(res.bootstrap as InternalBootstrap);
                            setReviewName("");
                          },
                          "Convite honesto criado (sem review gating)."
                        )
                      }
                      className="rounded-lg border border-[#D4D8DF] px-3 py-1.5 text-xs font-medium"
                    >
                      Pedir avaliação
                    </button>
                  </div>
                </div>
                {frontOutput && (
                  <pre className="max-h-56 overflow-auto rounded-lg bg-[#F6F7F8] p-3 font-mono text-xs">
                    {JSON.stringify(frontOutput, null, 2)}
                  </pre>
                )}
              </div>
            </div>

            {/* Full real deliverables for the selected client */}
            <SocialAndAssetsSection
              tenantId={activeTenant.id}
              assets={data.contentAssets.filter((a) => a.tenantId === activeTenant.id)}
              mode="internal"
              canApprove={canApproveContent}
              canWrite={canWriteContent}
              canUseAi={canUseAi}
              onBootstrapUpdate={(b) => onBootstrapUpdate(b as InternalBootstrap)}
              onToast={(m) => onNotify(m, "ok")}
              onError={(m) => onNotify(m, "error")}
            />

            <CampaignsPanel campaigns={data.campaigns.filter((c) => c.tenantId === activeTenant.id)} />

            <SitePagesPanel
              pages={data.sitePages.filter((p) => p.tenantId === activeTenant.id)}
              acoes={canWriteContent ? {
                busy,
                onPedir: (id, url) => runAction(id, async () => onBootstrapUpdate((await api.pedirPublicacao(id, url)).bootstrap as InternalBootstrap), "Pedido enviado para a tela do cliente."),
                onNoAr: (id) => runAction(id, async () => onBootstrapUpdate((await api.marcarNoAr(id)).bootstrap as InternalBootstrap), "Página conferida no ar."),
              } : undefined}
            />

            <ReviewsPanel
              tenantId={activeTenant.id}
              reviews={data.reviews.filter((r) => r.tenantId === activeTenant.id)}
              canRequest={canWriteContent}
              onBootstrapUpdate={(b) => onBootstrapUpdate(b as InternalBootstrap)}
              onToast={(m) => onNotify(m, "ok")}
              onError={(m) => onNotify(m, "error")}
            />

            <DiagnosesPanel diagnoses={data.diagnoses.filter((d) => d.tenantId === activeTenant.id)} />

            <FileUploadAndListPanel
              tenantId={activeTenant.id}
              files={data.files.filter((f) => f.tenantId === activeTenant.id)}
              canUpload={canEditBrain}
              defaultCategoria="criativo"
              title={`Arquivos & criativos · ${activeTenant.nome}`}
              onBootstrapUpdate={(b) => onBootstrapUpdate(b as InternalBootstrap)}
              onToast={(m) => onNotify(m, "ok")}
              onError={(m) => onNotify(m, "error")}
            />

            <RegrasDeNichoPanel data={data} busy={busy} runAction={runAction} onBootstrapUpdate={onBootstrapUpdate} />

            <NicheBrainsPanel nicheBrains={data.nicheBrains} />
          </div>
        )}

        {/* 5. AGENTES E SCRIPTS */}
        {tab === "agentes" && (
          <div className="space-y-6">
            <NucleoPanel data={data} busy={busy} runAction={runAction} onBootstrapUpdate={onBootstrapUpdate} />
            <IaPorClientePanel data={data} busy={busy} runAction={runAction} onBootstrapUpdate={onBootstrapUpdate} />

            <div className="rounded-xl border border-[#E2E5E9] bg-white p-6">
              <h2 className="font-display text-base font-semibold">Funções da operação ({data.agents.length})</h2>
              <div className="mt-4 grid grid-cols-1 gap-3 md:grid-cols-2 lg:grid-cols-3">
                {data.agents.map((ag) => (
                  <div key={ag.id} className="rounded-lg border border-[#ECEEF1] p-4 text-xs">
                    <div className="flex items-center justify-between">
                      <span className="font-semibold text-[#11161A]">{ag.nome}</span>
                      <span className={ag.status === "ativo" ? "text-[#1D6F4B]" : "text-[#64707D]"}>{ag.status}</span>
                    </div>
                    <p className="mt-1 text-[#4B5563]">{ag.funcao}</p>
                    <p className="mt-1.5 text-[#64707D]">Limite: {ag.limite}</p>
                    <p className="mt-1 text-[#64707D] tabular-nums">
                      {ag.execucoes}x · {formatBrlExact(ag.custoAcumuladoBrl)} · {formatRelativeTime(ag.ultimaExecucaoEm)}
                    </p>
                    {ag.ultimaProva && <p className="mt-1 text-[#374151]">Prova: {ag.ultimaProva}</p>}
                  </div>
                ))}
              </div>
            </div>

            <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
              <div className="rounded-xl border border-[#E2E5E9] bg-white p-6 lg:col-span-7">
                <h2 className="font-display text-base font-semibold">Biblioteca de scripts ({data.scriptsLibrary.length})</h2>
                <p className="mt-0.5 text-xs text-[#64707D]">
                  Scripts autocriados exigem aprovação por auditor diferente do autor antes de virarem promovidos.
                </p>
                <div className="mt-3 divide-y divide-[#ECEEF1]">
                  {data.scriptsLibrary.map((sc) => (
                    <div key={sc.id} className="py-3">
                      <div className="flex flex-wrap items-start justify-between gap-2">
                        <div>
                          <span className="font-mono text-xs font-semibold">{sc.nome}</span>{" "}
                          <span className="text-xs text-[#64707D]">
                            v{sc.versao} · {sc.status} · {sc.execucoes}x
                          </span>
                          <p className="mt-0.5 text-xs text-[#4B5563]">{sc.descricao}</p>
                        </div>
                        <div className="flex flex-wrap gap-1.5">
                          {canRunScripts && (
                            <button
                              type="button"
                              onClick={() =>
                                runAction(
                                  sc.id,
                                  async () => {
                                    const res = await api.runScript(sc.id, { tenantId: activeTenant?.id || "alpha-peliculas" });
                                    onBootstrapUpdate(res.bootstrap as InternalBootstrap);
                                    setScriptOutput({ id: sc.id, output: res.output });
                                  },
                                  `Script ${sc.nome} executado.`
                                )
                              }
                              className="inline-flex items-center gap-1 rounded-md bg-[#11161A] px-2.5 py-1 text-xs font-medium text-white"
                            >
                              <Play className="h-3 w-3" /> Rodar
                            </button>
                          )}
                          {sc.status === "candidato" && canAuditApprove && (
                            <button
                              type="button"
                              onClick={() =>
                                runAction(
                                  `aud-${sc.id}`,
                                  async () => {
                                    const res = await api.auditApproveScript(sc.id);
                                    onBootstrapUpdate(res.bootstrap as InternalBootstrap);
                                  },
                                  "Script auditado e promovido!"
                                )
                              }
                              className="inline-flex items-center gap-1 rounded-md bg-[#1D6F4B] px-2.5 py-1 text-xs font-medium text-white"
                            >
                              <ShieldCheck className="h-3 w-3" /> Auditar
                            </button>
                          )}
                          {sc.versoesAnteriores.length > 0 && canPromote && (
                            <button
                              type="button"
                              onClick={() =>
                                runAction(
                                  `rb-${sc.id}`,
                                  async () => {
                                    const res = await api.rollbackScript(sc.id);
                                    onBootstrapUpdate(res.bootstrap as InternalBootstrap);
                                  },
                                  "Rollback concluído."
                                )
                              }
                              className="inline-flex items-center gap-1 rounded-md border border-[#D4D8DF] px-2 py-1 text-xs"
                            >
                              <RotateCcw className="h-3 w-3" /> Rollback
                            </button>
                          )}
                        </div>
                      </div>
                      {scriptOutput?.id === sc.id && (
                        <pre className="mt-2 max-h-40 overflow-auto rounded-lg bg-[#F6F7F8] p-2.5 font-mono text-[11px]">
                          {JSON.stringify(scriptOutput.output, null, 2)}
                        </pre>
                      )}
                    </div>
                  ))}
                </div>
              </div>

              <div className="rounded-xl border border-[#E2E5E9] bg-white p-6 lg:col-span-5">
                <h2 className="font-display text-base font-semibold">Autocriação em sandbox</h2>
                <p className="mt-1 text-xs text-[#64707D]">
                  Nota honesta de segurança: <code className="font-mono">node:vm</code> não é fronteira forte para código hostil em produção. Em prod, execute em container/worker isolado.
                </p>
                <textarea
                  rows={3}
                  value={problema}
                  onChange={(e) => setProblema(e.target.value)}
                  className="mt-3 w-full rounded-lg border border-[#D4D8DF] p-2.5 text-xs"
                />
                <div className="mt-3 flex flex-wrap gap-2">
                  <button
                    type="button"
                    disabled={!canPromote}
                    onClick={() =>
                      runAction(
                        "promo-ex",
                        async () => {
                          const res = await api.sandboxPromote(EXAMPLE_SCRIPT);
                          onBootstrapUpdate(res.bootstrap as InternalBootstrap);
                        },
                        "Candidato validado na sandbox. Agora peça a outro papel (Auditor/Raphael/Luiz) para aprovar."
                      )
                    }
                    className="rounded-lg border border-[#D4D8DF] px-3 py-1.5 text-xs font-medium disabled:opacity-50"
                  >
                    Submeter exemplo à sandbox
                  </button>
                  <button
                    type="button"
                    disabled={!canUseAi || !canPromote}
                    onClick={() =>
                      runAction(
                        "ai-scr",
                        async () => {
                          const res = await api.aiAutocreateScript(problema);
                          onBootstrapUpdate(res.bootstrap as InternalBootstrap);
                        },
                        "Script candidato gerado com IA!"
                      )
                    }
                    className="rounded-lg bg-[#11161A] px-3 py-1.5 text-xs font-medium text-white disabled:opacity-50"
                  >
                    Gerar com IA
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* 6. FINANCEIRO */}
        {tab === "financeiro" && (
          <div className="space-y-6">
            <div className="overflow-hidden rounded-xl border border-[#E2E5E9] bg-white">
              <div className="border-b border-[#ECEEF1] px-6 py-4">
                <h2 className="font-display text-base font-semibold">Margem real por cliente</h2>
              </div>
              <div className="overflow-x-auto">
                <table className="w-full min-w-[780px] text-left text-xs">
                  <thead>
                    <tr className="border-b border-[#ECEEF1] bg-[#FAFAFB] font-medium text-[#64707D]">
                      <th className="px-6 py-3">Cliente</th>
                      <th className="px-4 py-3 text-right">Plano</th>
                      <th className="px-4 py-3 text-right">LLM</th>
                      <th className="px-4 py-3 text-right">Scripts</th>
                      <th className="px-4 py-3 text-right">Infra</th>
                      <th className="px-4 py-3 text-right">Horas/mês</th>
                      <th className="px-6 py-3 text-right">Margem</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#ECEEF1]">
                    {data.marginReports.map((m) => (
                      <tr key={m.tenantId}>
                        <td className="px-6 py-3 font-medium text-[#11161A]">{m.nome}</td>
                        <td className="px-4 py-3 text-right tabular-nums">{formatBrl(m.receitaBrl)}{m.cobranca === "unico" ? " (única)" : "/mês"}</td>
                        <td className="px-4 py-3 text-right tabular-nums">{formatBrlExact(m.custoLlmBrl)}</td>
                        <td className="px-4 py-3 text-right tabular-nums text-[#1D6F4B]">{formatBrlExact(m.custoScriptBrl)}</td>
                        <td className="px-4 py-3 text-right tabular-nums">{formatBrl(m.infraBrl)}</td>
                        <td className="px-4 py-3 text-right">
                          {canWriteFinance ? (
                            <div className="inline-flex items-center gap-1">
                              <input
                                type="number"
                                step="0.5"
                                value={hoursDraft[m.tenantId] ?? String(m.horasHumanas)}
                                onChange={(e) => setHoursDraft((p) => ({ ...p, [m.tenantId]: e.target.value }))}
                                className="w-14 rounded border border-[#D4D8DF] px-1.5 py-0.5 text-right tabular-nums"
                              />
                              <button
                                type="button"
                                onClick={() =>
                                  runAction(
                                    `hr-${m.tenantId}`,
                                    async () => {
                                      const val = Number((hoursDraft[m.tenantId] ?? String(m.horasHumanas)).replace(",", "."));
                                      const res = await api.updateHours(m.tenantId, val);
                                      onBootstrapUpdate(res.bootstrap as InternalBootstrap);
                                    },
                                    "Horas salvas e margem recalculada."
                                  )
                                }
                                className="rounded border border-[#D4D8DF] px-2 py-0.5"
                              >
                                Ok
                              </button>
                            </div>
                          ) : (
                            <span className="tabular-nums">{m.horasHumanas}h</span>
                          )}
                        </td>
                        <td className={`px-6 py-3 text-right font-semibold tabular-nums ${m.margemBrl < 0 ? "text-[#9E2A22]" : "text-[#1D6F4B]"}`}>
                          {formatBrl(m.margemBrl)} ({m.margemPct.toFixed(0)}%)
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            <div className="rounded-xl border border-[#E2E5E9] bg-white p-6">
              <h3 className="font-display text-sm font-semibold">Cobranças e inadimplência</h3>
              <div className="mt-3 divide-y divide-[#ECEEF1] text-xs">
                {data.payments.map((p) => (
                  <div key={p.id} className="flex flex-wrap items-center justify-between gap-2 py-2.5">
                    <span>
                      <strong>{data.tenants.find((t) => t.id === p.tenantId)?.nome}</strong> · {p.competencia} ·{" "}
                      {p.metodo.toUpperCase()} · {formatBrl(p.valorBrl)}
                    </span>
                    <div className="flex items-center gap-2">
                      <span className={p.status === "pago" ? "text-[#1D6F4B]" : "font-semibold text-[#9E2A22]"}>
                        {p.status}
                      </span>
                      {p.status !== "pago" && canWriteFinance && (
                        <button
                          type="button"
                          onClick={() =>
                            runAction(
                              `pay-${p.id}`,
                              async () => {
                                const res = await api.markPaymentPaid(p.id);
                                onBootstrapUpdate(res.bootstrap as InternalBootstrap);
                              },
                              "Baixa registrada."
                            )
                          }
                          className="rounded border border-[#D4D8DF] px-2.5 py-1 hover:bg-[#F6F7F8]"
                        >
                          Dar baixa
                        </button>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* 7. QUALIDADE & INTEGRAÇÕES */}
        {tab === "qualidade" && (
          <div className="space-y-6">
            <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-[#E2E5E9] bg-white p-5">
              <div>
                <h2 className="font-display text-base font-semibold">Cópia de segurança</h2>
                <p className="text-xs text-[#64707D]">
                  Copia os dois bancos, o do app e o do núcleo. São dois arquivos: guarde os dois juntos.
                </p>
              </div>
              {canManageBackup && (
                <div className="flex gap-2">
                  <button
                    type="button"
                    disabled={busy === "bkp"}
                    onClick={() =>
                      runAction(
                        "bkp",
                        async () => {
                          const r = await api.createBackup();
                          if (r.aviso) throw new Error(r.aviso);
                        },
                        "Backup feito: banco do app e banco do núcleo."
                      )
                    }
                    className="inline-flex items-center gap-1.5 rounded-lg bg-[#11161A] px-3.5 py-2 text-xs font-medium text-white"
                  >
                    <Database className="h-3.5 w-3.5" /> Gerar backup agora
                  </button>
                </div>
              )}
            </div>

            <div className="overflow-hidden rounded-xl border border-[#E2E5E9] bg-white">
              <div className="border-b border-[#ECEEF1] px-6 py-4">
                <h2 className="font-display text-base font-semibold">Lista mestra honesta (parcial nunca é pronto)</h2>
              </div>
              <div className="overflow-x-auto">
                <table className="w-full min-w-[780px] text-left text-xs">
                  <thead>
                    <tr className="border-b border-[#ECEEF1] bg-[#FAFAFB] font-medium text-[#64707D]">
                      <th className="px-6 py-3">Categoria</th>
                      <th className="px-4 py-3">Item</th>
                      <th className="px-4 py-3">Status</th>
                      <th className="px-4 py-3">Evidência</th>
                      <th className="px-6 py-3">Bloqueio / Dono</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#ECEEF1]">
                    {data.masterChecklist.map((c) => (
                      <tr key={c.id}>
                        <td className="px-6 py-3 text-[#64707D]">{c.categoria}</td>
                        <td className="px-4 py-3 font-medium text-[#11161A]">{c.item}</td>
                        <td className="px-4 py-3 font-semibold uppercase">
                          <span
                            className={
                              c.status === "sim"
                                ? "text-[#1D6F4B]"
                                : c.status === "parcial"
                                  ? "text-[#8A5A00]"
                                  : "text-[#9E2A22]"
                            }
                          >
                            {c.status}
                          </span>
                        </td>
                        <td className="px-4 py-3 text-[#4B5563]">{c.evidencia}</td>
                        <td className="px-6 py-3 text-[#64707D]">{c.donoBloqueio || "ninguém"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            <div className="rounded-xl border border-[#E2E5E9] bg-white p-6">
              <h2 className="font-display text-base font-semibold">Conexões com o mundo ({data.integrations.length})</h2>
              <p className="mt-0.5 text-xs text-[#64707D]">
                Chave presente não quer dizer funcionando: só conta depois do primeiro uso de verdade.
              </p>
              <div className="mt-4 grid grid-cols-1 gap-3 md:grid-cols-2">
                {data.integrations.map((it) => (
                  <div key={it.id} className="rounded-lg border border-[#ECEEF1] p-4 text-xs">
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-semibold text-[#11161A]">{it.nome}</span>
                      <span className={it.status === "pendente_externa" ? "text-[#8A5A00]" : "text-[#1D6F4B]"}>
                        {it.status.replace(/_/g, " ")}
                      </span>
                    </div>
                    <p className="mt-1 text-[#4B5563]">{it.proximoPasso}</p>
                    <p className="mt-1 text-[#64707D]">
                      Escopo: {it.escopo === "interno_nyroh" ? "Interno Nyroh" : "Cliente"} · Dono: {it.donoBloqueio}
                    </p>
                  </div>
                ))}
              </div>
            </div>

            <CanaisPanel data={data} busy={busy} runAction={runAction} onBootstrapUpdate={onBootstrapUpdate} />

            {data.variablesHistory.length > 0 && (
              <div className="rounded-xl border border-[#E2E5E9] bg-white p-6">
                <h3 className="font-display text-sm font-semibold">Histórico de variáveis e cérebros ({data.variablesHistory.length})</h3>
                <div className="mt-3 max-h-64 space-y-1.5 overflow-y-auto text-xs">
                  {data.variablesHistory.map((v) => (
                    <div key={v.id} className="flex flex-wrap justify-between gap-2 border-b border-[#ECEEF1] py-1.5">
                      <span>
                        <strong>{v.chave}</strong> (v{v.versao} · {v.camada}) · {v.autor}: <span className="text-[#64707D]">{v.motivo}</span>
                      </span>
                      <span className="tabular-nums text-[#64707D]">{formatDateTime(v.criadoEm)}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {data.auditLogs.length > 0 && (
              <div className="rounded-xl border border-[#E2E5E9] bg-white p-6">
                <h3 className="font-display text-sm font-semibold">Log de auditoria imutável</h3>
                <div className="mt-3 max-h-64 space-y-1.5 overflow-y-auto text-xs">
                  {data.auditLogs.map((l) => (
                    <div key={l.id} className="flex flex-wrap justify-between gap-2 border-b border-[#ECEEF1] py-1.5">
                      <span>
                        <strong>{l.autorNome}</strong> ({l.autorRole}) · <code className="font-mono">{l.acao}</code> ·{" "}
                        {l.motivo}
                      </span>
                      <span className="tabular-nums text-[#64707D]">{formatDateTime(l.criadoEm)}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </main>
    </div>
  );
}
