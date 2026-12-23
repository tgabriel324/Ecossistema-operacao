import { useEffect, useState } from "react";
import { Check, CheckCheck, Send, Sparkles, ShieldAlert, ShieldCheck, Globe } from "lucide-react";
import type { BootstrapPayload, ClientBrain } from "../../shared/types.ts";
import { api, ApiError, formatBrl, formatDateTime, formatRelativeTime } from "../lib/api.ts";
import { TENANT_IMAGE_ALT, TENANT_IMAGES } from "../lib/images.ts";

export type FrontTab = "cerebros" | "diagnostico" | "onboarding" | "site" | "social" | "trafego" | "whatsapp";

interface FrontsViewProps {
  data: BootstrapPayload;
  selectedTenantId: string;
  onSelectTenant: (id: string) => void;
  activeTab: FrontTab;
  onTabChange: (tab: FrontTab) => void;
  focusedLeadId: string | null;
  onBootstrapUpdate: (b: BootstrapPayload) => void;
  onRequireAuth: (message?: string) => void;
  onNotify: (message: string, tone?: "ok" | "error") => void;
}

const TABS: Array<{ id: FrontTab; label: string }> = [
  { id: "cerebros", label: "Cérebros" },
  { id: "diagnostico", label: "1. Diagnóstico" },
  { id: "onboarding", label: "2. Onboarding" },
  { id: "site", label: "3. Site & GEO" },
  { id: "social", label: "4. Social" },
  { id: "trafego", label: "5. Tráfego" },
  { id: "whatsapp", label: "6. WhatsApp & Reputação" },
];

export function FrontsView({
  data,
  selectedTenantId,
  onSelectTenant,
  activeTab,
  onTabChange,
  focusedLeadId,
  onBootstrapUpdate,
  onRequireAuth,
  onNotify,
}: FrontsViewProps) {
  const { store } = data;
  const activeTenantId =
    selectedTenantId !== "todos" ? selectedTenantId : store.tenants[0]?.id || "alpha-peliculas";
  const tenant = store.tenants.find((t) => t.id === activeTenantId) || store.tenants[0];
  const brain = store.clientBrains.find((b) => b.tenantId === tenant.id) || store.clientBrains[0];
  const nicheBrain = store.nicheBrains.find((n) => n.nicho === tenant.nicho) || store.nicheBrains[0];

  // Brain edit state
  const [brainDraft, setBrainDraft] = useState({
    faixaPreco: brain.faixaPreco,
    capacidadeDiaria: brain.capacidadeDiaria,
    horarios: brain.horarios,
    garantia: brain.garantia,
    formaPagamento: brain.formaPagamento,
    tomDeVoz: brain.tomDeVoz,
    responsavelLeadQuente: brain.responsavelLeadQuente,
    nuncaPrometer: brain.nuncaPrometer.join("\n"),
    servicos: brain.servicos.join("\n"),
  });

  // Diagnostico state
  const [diagUrl, setDiagUrl] = useState(tenant.siteUrl);
  const [diagResult, setDiagResult] = useState<Record<string, unknown> | null>(null);

  // Onboarding state
  const [rawNotes, setRawNotes] = useState("");

  // Site GEO state
  const [schemaOutput, setSchemaOutput] = useState<Record<string, unknown> | null>(null);

  // Trafego state
  const [vigiaOutput, setVigiaOutput] = useState<Record<string, unknown> | null>(null);

  // WhatsApp & Reputacao state
  const tenantLeads = store.leads.filter((l) => l.tenantId === tenant.id);
  const [selectedLeadId, setSelectedLeadId] = useState<string | null>(focusedLeadId || tenantLeads[0]?.id || null);
  const [msgText, setMsgText] = useState("");
  const [aiDraftQa, setAiDraftQa] = useState<{
    classificacao: string;
    precisaHumano: boolean;
    motivo: string;
    aprovado: boolean;
    avisos: string[];
  } | null>(null);
  const [reviewName, setReviewName] = useState("");

  const [loadingAction, setLoadingAction] = useState<string | null>(null);

  useEffect(() => {
    setBrainDraft({
      faixaPreco: brain.faixaPreco,
      capacidadeDiaria: brain.capacidadeDiaria,
      horarios: brain.horarios,
      garantia: brain.garantia,
      formaPagamento: brain.formaPagamento,
      tomDeVoz: brain.tomDeVoz,
      responsavelLeadQuente: brain.responsavelLeadQuente,
      nuncaPrometer: brain.nuncaPrometer.join("\n"),
      servicos: brain.servicos.join("\n"),
    });
    setDiagUrl(tenant.siteUrl);
    setSchemaOutput(null);
    setDiagResult(null);
    setVigiaOutput(null);
  }, [tenant.id, brain.versao, tenant.siteUrl]);

  useEffect(() => {
    if (focusedLeadId) setSelectedLeadId(focusedLeadId);
    else if (!tenantLeads.some((l) => l.id === selectedLeadId)) setSelectedLeadId(tenantLeads[0]?.id || null);
  }, [focusedLeadId, tenant.id, tenantLeads.length]);

  const activeLead = tenantLeads.find((l) => l.id === selectedLeadId) || tenantLeads[0] || null;
  const tenantCampaigns = store.campaigns.filter((c) => c.tenantId === tenant.id);
  const tenantDiagnoses = store.diagnoses.filter((d) => d.tenantId === tenant.id);
  const socialAssets = store.contentAssets.filter((a) => a.tenantId === tenant.id && a.frente === "social");
  const siteAssets = store.contentAssets.filter((a) => a.tenantId === tenant.id && a.frente === "site_seo_geo");

  function handleError(err: unknown, authMsg: string) {
    if (err instanceof ApiError && err.needsAuth) onRequireAuth(authMsg);
    else onNotify(err instanceof Error ? err.message : "Erro ao executar ação.", "error");
  }

  async function saveBrain() {
    setLoadingAction("save-brain");
    try {
      const payload: Partial<ClientBrain> & { motivo: string } = {
        faixaPreco: brainDraft.faixaPreco.trim(),
        capacidadeDiaria: brainDraft.capacidadeDiaria.trim(),
        horarios: brainDraft.horarios.trim(),
        garantia: brainDraft.garantia.trim(),
        formaPagamento: brainDraft.formaPagamento.trim(),
        tomDeVoz: brainDraft.tomDeVoz.trim(),
        responsavelLeadQuente: brainDraft.responsavelLeadQuente.trim(),
        nuncaPrometer: brainDraft.nuncaPrometer.split("\n").map((s) => s.trim()).filter(Boolean),
        servicos: brainDraft.servicos.split("\n").map((s) => s.trim()).filter(Boolean),
        motivo: "Edição direta na aba Cérebros",
      };
      const res = await api.updateBrain(tenant.id, payload);
      onBootstrapUpdate(res.bootstrap);
      onNotify(`Cérebro de ${tenant.nome} salvo (v${res.brain.versao}).`);
    } catch (err) {
      handleError(err, "Entre como operador para salvar o Cérebro do Cliente.");
    } finally {
      setLoadingAction(null);
    }
  }

  async function runSiteDiag() {
    setLoadingAction("diag-script");
    try {
      const res = await api.runScript("diagnostico-site", { tenantId: tenant.id, url: diagUrl });
      onBootstrapUpdate(res.bootstrap);
      setDiagResult(res.output);
      onNotify("Checagem técnica HTTP concluída.");
    } catch (err) {
      handleError(err, "Entre como operador para rodar o diagnóstico de URL.");
    } finally {
      setLoadingAction(null);
    }
  }

  async function runAiDiag() {
    setLoadingAction("diag-ai");
    try {
      const res = await api.aiDiagnostico(tenant.id, diagUrl);
      onBootstrapUpdate(res.bootstrap);
      setDiagResult(res.siteChecks);
      onNotify("Diagnóstico e Plano Mestre gerados com Gemini.");
    } catch (err) {
      handleError(err, "Entre como operador para rodar diagnóstico com Gemini.");
    } finally {
      setLoadingAction(null);
    }
  }

  async function toggleAccess(canal: string, next: "conectado" | "pendente" | "sem_acesso") {
    setLoadingAction(`acc-${canal}`);
    try {
      const res = await api.updateAccess(tenant.id, canal, next);
      onBootstrapUpdate(res.bootstrap);
      onNotify(`${canal} atualizado para ${next.replace("_", " ")}.`);
    } catch (err) {
      handleError(err, "Entre como operador para atualizar acessos oficiais.");
    } finally {
      setLoadingAction(null);
    }
  }

  async function extractBrainFromNotes() {
    if (rawNotes.trim().length < 10) {
      onNotify("Cole pelo menos 10 caracteres de notas da call.", "error");
      return;
    }
    setLoadingAction("onb-ai");
    try {
      const res = await api.aiOnboardingBrain(tenant.id, rawNotes);
      onBootstrapUpdate(res.bootstrap);
      setRawNotes("");
      onNotify("Cérebro do Cliente atualizado a partir das notas.");
    } catch (err) {
      handleError(err, "Entre como operador para extrair cérebro com Gemini.");
    } finally {
      setLoadingAction(null);
    }
  }

  async function runGeoSchema() {
    setLoadingAction("geo-script");
    try {
      const res = await api.runScript("validador-schema-geo", { tenantId: tenant.id });
      onBootstrapUpdate(res.bootstrap);
      setSchemaOutput(res.output);
      onNotify("Schema JSON-LD (GEO) gerado e validado.");
    } catch (err) {
      handleError(err, "Entre como operador para validar Schema JSON-LD.");
    } finally {
      setLoadingAction(null);
    }
  }

  async function generateSiteCopy() {
    setLoadingAction("site-ai");
    try {
      const res = await api.aiSiteSeoGeo(tenant.id);
      onBootstrapUpdate(res.bootstrap);
      onNotify("Copy de landing + SEO/GEO criada como rascunho.");
    } catch (err) {
      handleError(err, "Entre como operador para gerar landing com Gemini.");
    } finally {
      setLoadingAction(null);
    }
  }

  async function generateSocialPack() {
    setLoadingAction("social-ai");
    try {
      const res = await api.aiSocialPack(tenant.id);
      onBootstrapUpdate(res.bootstrap);
      onNotify("Lote de 3 peças sociais criado em rascunho.");
    } catch (err) {
      handleError(err, "Entre como operador para gerar lote social.");
    } finally {
      setLoadingAction(null);
    }
  }

  async function approveSocialBatch() {
    setLoadingAction("social-approve");
    try {
      const res = await api.approveAssetsBatch(tenant.id, "social");
      onBootstrapUpdate(res.bootstrap);
      onNotify(`${res.approved} peça(s) social(is) aprovada(s) em lote.`);
    } catch (err) {
      handleError(err, "Entre como operador para aprovar o lote social.");
    } finally {
      setLoadingAction(null);
    }
  }

  async function runVigia() {
    setLoadingAction("vigia-script");
    try {
      const res = await api.runScript("vigia-trafego", { tenantId: tenant.id });
      onBootstrapUpdate(res.bootstrap);
      setVigiaOutput(res.output);
      onNotify("Vigia de tráfego executado (~0 token).");
    } catch (err) {
      handleError(err, "Entre como operador para rodar o vigia.");
    } finally {
      setLoadingAction(null);
    }
  }

  async function generateTrafficDraft() {
    setLoadingAction("traffic-ai");
    try {
      const res = await api.aiTrafficAds(tenant.id);
      onBootstrapUpdate(res.bootstrap);
      onNotify("Campanha criada PAUSADA e enviada para sua aprovação.");
    } catch (err) {
      handleError(err, "Entre como operador para criar rascunho de campanha.");
    } finally {
      setLoadingAction(null);
    }
  }

  async function handleDraftReply() {
    if (!activeLead) return;
    setLoadingAction("wa-ai");
    try {
      const res = await api.aiWhatsappReply(activeLead.id);
      onBootstrapUpdate(res.bootstrap);
      setMsgText(res.draft.resposta);
      setAiDraftQa({
        classificacao: res.draft.classificacao,
        precisaHumano: res.draft.precisaHumano,
        motivo: res.draft.motivo,
        aprovado: res.qa.aprovado,
        avisos: res.qa.avisos,
      });
      onNotify("Rascunho gerado e auditado pelo Guardião.");
    } catch (err) {
      handleError(err, "Entre como operador para gerar rascunho de WhatsApp.");
    } finally {
      setLoadingAction(null);
    }
  }

  async function handleSendMessage() {
    if (!activeLead || !msgText.trim()) return;
    setLoadingAction("wa-send");
    try {
      const res = await api.sendLeadMessage(activeLead.id, msgText.trim(), "humano");
      onBootstrapUpdate(res.bootstrap);
      setMsgText("");
      setAiDraftQa(null);
      onNotify("Mensagem enviada na conversa local (EXEMPLO).");
    } catch (err) {
      handleError(err, "Entre como operador para responder no WhatsApp.");
    } finally {
      setLoadingAction(null);
    }
  }

  async function handleAssumeLead() {
    if (!activeLead) return;
    try {
      const res = await api.assumeLead(activeLead.id);
      onBootstrapUpdate(res.bootstrap);
      onNotify(`Você assumiu o atendimento de ${activeLead.nome}.`);
    } catch (err) {
      handleError(err, "Entre como operador para assumir este lead.");
    }
  }

  async function handleRequestReview() {
    if (!reviewName.trim()) {
      onNotify("Informe o nome do cliente para pedir avaliação.", "error");
      return;
    }
    setLoadingAction("review");
    try {
      const res = await api.requestReview(tenant.id, reviewName.trim());
      onBootstrapUpdate(res.bootstrap);
      setReviewName("");
      onNotify("Pedido de avaliação sincera adicionado à fila (sem review gating).");
    } catch (err) {
      handleError(err, "Entre como operador para solicitar avaliação.");
    } finally {
      setLoadingAction(null);
    }
  }

  return (
    <div className="space-y-6">
      {/* Header + Client Selector */}
      <div className="flex flex-wrap items-end justify-between gap-4 border-b border-[#E2E5E9] pb-4">
        <div>
          <h1 className="font-display text-2xl font-semibold tracking-tight text-[#11161A]">
            Cérebros & as 6 frentes
          </h1>
          <p className="mt-1 text-sm text-[#64707D]">
            {tenant.nome} · {tenant.cidade} · cérebro v{brain.versao} alimenta todas as frentes automaticamente.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-1 rounded-lg border border-[#E2E5E9] bg-white p-1">
          {store.tenants.map((t) => (
            <button
              key={t.id}
              type="button"
              onClick={() => onSelectTenant(t.id)}
              className={`rounded-md px-3 py-1.5 text-sm font-medium transition-colors ${
                tenant.id === t.id ? "bg-[#11161A] text-white" : "text-[#4B5563] hover:text-[#11161A]"
              }`}
            >
              {t.nome.split(" ")[0]}
            </button>
          ))}
        </div>
      </div>

      {/* Sub-navigation */}
      <div className="flex gap-1 overflow-x-auto border-b border-[#E2E5E9] pb-px">
        {TABS.map((t) => (
          <button
            key={t.id}
            type="button"
            onClick={() => onTabChange(t.id)}
            className={`whitespace-nowrap border-b-2 px-3.5 py-2.5 text-sm font-medium transition-colors ${
              activeTab === t.id
                ? "border-[#11161A] text-[#11161A]"
                : "border-transparent text-[#64707D] hover:text-[#11161A]"
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      {/* Tab: Cérebros */}
      {activeTab === "cerebros" && (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
          <div className="rounded-xl border border-[#E2E5E9] bg-white p-6 lg:col-span-7">
            <div className="flex items-center justify-between gap-2">
              <div>
                <h2 className="font-display text-base font-semibold text-[#11161A]">
                  Cérebro do Cliente · {tenant.nome}
                </h2>
                <p className="mt-0.5 text-xs text-[#64707D]">
                  Versão v{brain.versao} · atualizado {formatRelativeTime(brain.atualizadoEm)}
                </p>
              </div>
              <button
                type="button"
                disabled={loadingAction === "save-brain"}
                onClick={saveBrain}
                className="rounded-lg bg-[#11161A] px-4 py-2 text-xs font-medium text-white hover:bg-[#232B33] disabled:opacity-60"
              >
                {loadingAction === "save-brain" ? "Salvando..." : "Salvar cérebro"}
              </button>
            </div>

            <div className="mt-5 grid grid-cols-1 gap-4 sm:grid-cols-2">
              <div>
                <label className="block text-xs font-medium text-[#374151]">Faixa de preço</label>
                <input
                  value={brainDraft.faixaPreco}
                  onChange={(e) => setBrainDraft((p) => ({ ...p, faixaPreco: e.target.value }))}
                  className="mt-1 w-full rounded-lg border border-[#D4D8DF] px-3 py-2 text-sm focus:border-[#11161A] focus:outline-none"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-[#374151]">Capacidade diária</label>
                <input
                  value={brainDraft.capacidadeDiaria}
                  onChange={(e) => setBrainDraft((p) => ({ ...p, capacidadeDiaria: e.target.value }))}
                  className="mt-1 w-full rounded-lg border border-[#D4D8DF] px-3 py-2 text-sm focus:border-[#11161A] focus:outline-none"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-[#374151]">Horários</label>
                <input
                  value={brainDraft.horarios}
                  onChange={(e) => setBrainDraft((p) => ({ ...p, horarios: e.target.value }))}
                  className="mt-1 w-full rounded-lg border border-[#D4D8DF] px-3 py-2 text-sm focus:border-[#11161A] focus:outline-none"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-[#374151]">Responsável lead quente</label>
                <input
                  value={brainDraft.responsavelLeadQuente}
                  onChange={(e) => setBrainDraft((p) => ({ ...p, responsavelLeadQuente: e.target.value }))}
                  className="mt-1 w-full rounded-lg border border-[#D4D8DF] px-3 py-2 text-sm focus:border-[#11161A] focus:outline-none"
                />
              </div>
              <div className="sm:col-span-2">
                <label className="block text-xs font-medium text-[#374151]">Garantia e pagamento</label>
                <div className="mt-1 grid grid-cols-1 gap-3 sm:grid-cols-2">
                  <input
                    value={brainDraft.garantia}
                    onChange={(e) => setBrainDraft((p) => ({ ...p, garantia: e.target.value }))}
                    className="rounded-lg border border-[#D4D8DF] px-3 py-2 text-sm focus:border-[#11161A] focus:outline-none"
                  />
                  <input
                    value={brainDraft.formaPagamento}
                    onChange={(e) => setBrainDraft((p) => ({ ...p, formaPagamento: e.target.value }))}
                    className="rounded-lg border border-[#D4D8DF] px-3 py-2 text-sm focus:border-[#11161A] focus:outline-none"
                  />
                </div>
              </div>
              <div className="sm:col-span-2">
                <label className="block text-xs font-medium text-[#374151]">Tom de voz</label>
                <textarea
                  rows={2}
                  value={brainDraft.tomDeVoz}
                  onChange={(e) => setBrainDraft((p) => ({ ...p, tomDeVoz: e.target.value }))}
                  className="mt-1 w-full rounded-lg border border-[#D4D8DF] px-3 py-2 text-sm focus:border-[#11161A] focus:outline-none"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-[#374151]">Serviços (1 por linha)</label>
                <textarea
                  rows={4}
                  value={brainDraft.servicos}
                  onChange={(e) => setBrainDraft((p) => ({ ...p, servicos: e.target.value }))}
                  className="mt-1 w-full rounded-lg border border-[#D4D8DF] px-3 py-2 text-sm focus:border-[#11161A] focus:outline-none"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-[#9E2A22]">Nunca prometer (1 por linha)</label>
                <textarea
                  rows={4}
                  value={brainDraft.nuncaPrometer}
                  onChange={(e) => setBrainDraft((p) => ({ ...p, nuncaPrometer: e.target.value }))}
                  className="mt-1 w-full rounded-lg border border-[#F0CBC6] bg-[#FDF9F8] px-3 py-2 text-sm focus:border-[#9E2A22] focus:outline-none"
                />
              </div>
            </div>
          </div>

          <div className="rounded-xl border border-[#E2E5E9] bg-white p-6 lg:col-span-5">
            <p className="text-xs font-medium uppercase tracking-wider text-[#64707D]">
              Cérebro do Nicho · leitura anônima
            </p>
            <h2 className="mt-1 font-display text-lg font-semibold text-[#11161A]">{nicheBrain.titulo}</h2>
            <p className="mt-1 text-xs text-[#64707D] tabular-nums">
              {nicheBrain.clientesAmostra} clientes na base · CPL qualificado médio{" "}
              {formatBrl(nicheBrain.cplQualificadoMedioBrl)} · meta 1ª resposta {nicheBrain.taxaRespostaIdealMin} min
            </p>

            <div className="mt-5 space-y-4 text-sm">
              <div>
                <p className="text-xs font-semibold text-[#11161A]">Sazonalidade</p>
                <p className="mt-1 text-xs text-[#4B5563]">{nicheBrain.sazonalidade}</p>
              </div>
              <div>
                <p className="text-xs font-semibold text-[#11161A]">Criativos vencedores</p>
                <ul className="mt-1 space-y-1 text-xs text-[#4B5563]">
                  {nicheBrain.criativosVencedores.map((c) => (
                    <li key={c}>· {c}</li>
                  ))}
                </ul>
              </div>
              <div>
                <p className="text-xs font-semibold text-[#11161A]">Objeções recorrentes</p>
                <ul className="mt-1 space-y-1 text-xs text-[#4B5563]">
                  {nicheBrain.objecoesRecorrentes.map((o) => (
                    <li key={o}>· {o}</li>
                  ))}
                </ul>
              </div>
              <div className="border-t border-[#ECEEF1] pt-3">
                <p className="text-xs font-semibold text-[#11161A]">Aprendizados validados</p>
                <div className="mt-2 space-y-2">
                  {nicheBrain.aprendizados.map((ap) => (
                    <div key={ap.id} className="rounded-lg bg-[#F6F7F8] p-2.5 text-xs">
                      <p className="text-[#11161A]">{ap.texto}</p>
                      <p className="mt-1 text-[#64707D]">Prova: {ap.prova}</p>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Tab: 1. Diagnóstico */}
      {activeTab === "diagnostico" && (
        <div className="space-y-6">
          <div className="rounded-xl border border-[#E2E5E9] bg-white p-6">
            <h2 className="font-display text-base font-semibold text-[#11161A]">
              Diagnóstico real de URL + Plano Mestre
            </h2>
            <p className="mt-1 text-xs text-[#64707D]">
              Primeiro roda o script determinístico HTTP (bloqueia IPs privados contra SSRF). Depois a LLM monta o plano.
            </p>
            <div className="mt-4 flex flex-wrap gap-3">
              <div className="relative min-w-[260px] flex-1">
                <Globe className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-[#64707D]" />
                <input
                  value={diagUrl}
                  onChange={(e) => setDiagUrl(e.target.value)}
                  placeholder="https://exemplo.com.br"
                  className="w-full rounded-lg border border-[#D4D8DF] py-2 pl-9 pr-3 text-sm focus:border-[#11161A] focus:outline-none"
                />
              </div>
              <button
                type="button"
                disabled={loadingAction === "diag-script"}
                onClick={runSiteDiag}
                className="rounded-lg border border-[#D4D8DF] px-4 py-2 text-xs font-medium text-[#11161A] hover:bg-[#F6F7F8] disabled:opacity-60"
              >
                {loadingAction === "diag-script" ? "Checando..." : "Checar URL (script)"}
              </button>
              <button
                type="button"
                disabled={loadingAction === "diag-ai"}
                onClick={runAiDiag}
                className="inline-flex items-center gap-1.5 rounded-lg bg-[#11161A] px-4 py-2 text-xs font-medium text-white hover:bg-[#232B33] disabled:opacity-60"
              >
                <Sparkles className="h-3.5 w-3.5" />
                {loadingAction === "diag-ai" ? "Diagnosticando..." : "Gerar Plano Mestre (IA)"}
              </button>
            </div>

            {diagResult && (
              <pre className="mt-4 max-h-60 overflow-auto rounded-lg border border-[#E2E5E9] bg-[#F6F7F8] p-3 font-mono text-xs text-[#11161A]">
                {JSON.stringify(diagResult, null, 2)}
              </pre>
            )}
          </div>

          <div className="rounded-xl border border-[#E2E5E9] bg-white p-6">
            <h3 className="font-display text-sm font-semibold text-[#11161A]">Histórico de diagnósticos</h3>
            <div className="mt-3 space-y-4">
              {tenantDiagnoses.length === 0 ? (
                <p className="text-sm text-[#64707D]">Nenhum diagnóstico salvo para {tenant.nome} ainda.</p>
              ) : (
                tenantDiagnoses.map((d) => (
                  <div key={d.id} className="rounded-lg border border-[#ECEEF1] p-4">
                    <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-[#64707D]">
                      <span className="font-mono text-[#11161A]">{d.url}</span>
                      <span>
                        {d.origem} · {formatDateTime(d.criadoEm)}
                      </span>
                    </div>
                    {d.analiseIa && <p className="mt-2 text-sm text-[#374151]">{d.analiseIa}</p>}
                    <div className="mt-3 space-y-1.5">
                      {d.roadmap.map((r, i) => (
                        <div key={`${d.id}-${i}`} className="flex flex-wrap items-center justify-between gap-2 text-xs">
                          <span className="text-[#11161A]">
                            <strong className="uppercase">{r.prioridade}</strong> · {r.acao}
                          </span>
                          <span className="text-[#64707D]">
                            {r.frente} · {r.impacto}
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      )}

      {/* Tab: 2. Onboarding */}
      {activeTab === "onboarding" && (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
          <div className="rounded-xl border border-[#E2E5E9] bg-white p-6 lg:col-span-6">
            <h2 className="font-display text-base font-semibold text-[#11161A]">
              Checklist de acessos oficiais (sem senha)
            </h2>
            <p className="mt-1 text-xs text-[#64707D]">
              Sempre por convite oficial ou OAuth — nunca pedir senha do cliente no WhatsApp.
            </p>
            <div className="mt-4 divide-y divide-[#ECEEF1]">
              {brain.acessosOficiais.map((acc) => (
                <div key={acc.canal} className="flex flex-wrap items-center justify-between gap-3 py-3">
                  <div>
                    <p className="text-sm font-medium text-[#11161A]">{acc.canal}</p>
                    <p className="text-xs text-[#64707D]">{acc.nota}</p>
                  </div>
                  <select
                    aria-label={`Status de ${acc.canal}`}
                    value={acc.status}
                    disabled={loadingAction === `acc-${acc.canal}`}
                    onChange={(e) =>
                      toggleAccess(acc.canal, e.target.value as "conectado" | "pendente" | "sem_acesso")
                    }
                    className="rounded-lg border border-[#D4D8DF] bg-white px-2.5 py-1.5 text-xs font-medium text-[#11161A] focus:border-[#11161A] focus:outline-none"
                  >
                    <option value="conectado">Conectado</option>
                    <option value="pendente">Pendente</option>
                    <option value="sem_acesso">Sem acesso</option>
                  </select>
                </div>
              ))}
            </div>
          </div>

          <div className="rounded-xl border border-[#E2E5E9] bg-white p-6 lg:col-span-6">
            <h2 className="font-display text-base font-semibold text-[#11161A]">
              Extrair Cérebro a partir de notas brutas
            </h2>
            <p className="mt-1 text-xs text-[#64707D]">
              Cole a transcrição da call de onboarding. A Gemini estrutura serviços, preços, horários, objeções e regras proibidas.
            </p>
            <textarea
              rows={7}
              value={rawNotes}
              onChange={(e) => setRawNotes(e.target.value)}
              placeholder="Ex.: Atendemos Savassi, Buritis e Contagem. Ticket de R$ 900 a R$ 3.500. Nunca prometemos entrega no mesmo dia após 14h..."
              className="mt-4 w-full rounded-lg border border-[#D4D8DF] p-3 text-sm focus:border-[#11161A] focus:outline-none"
            />
            <button
              type="button"
              disabled={loadingAction === "onb-ai"}
              onClick={extractBrainFromNotes}
              className="mt-3 inline-flex items-center gap-1.5 rounded-lg bg-[#11161A] px-4 py-2 text-xs font-medium text-white hover:bg-[#232B33] disabled:opacity-60"
            >
              <Sparkles className="h-3.5 w-3.5" />
              {loadingAction === "onb-ai" ? "Estruturando..." : "Estruturar no Cérebro (IA)"}
            </button>
          </div>
        </div>
      )}

      {/* Tab: 3. Site & GEO */}
      {activeTab === "site" && (
        <div className="space-y-6">
          <div className="rounded-xl border border-[#E2E5E9] bg-white p-6">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h2 className="font-display text-base font-semibold text-[#11161A]">
                  Site, SEO local & GEO (pronto para agentes comprarem)
                </h2>
                <p className="mt-1 text-xs text-[#64707D]">
                  Gera Schema.org JSON-LD determinístico direto do Cérebro + copy de landing auditada pelo Guardião.
                </p>
              </div>
              <div className="flex flex-wrap gap-2">
                <button
                  type="button"
                  disabled={loadingAction === "geo-script"}
                  onClick={runGeoSchema}
                  className="rounded-lg border border-[#D4D8DF] px-3.5 py-2 text-xs font-medium text-[#11161A] hover:bg-[#F6F7F8] disabled:opacity-60"
                >
                  Gerar Schema JSON-LD (script)
                </button>
                <button
                  type="button"
                  disabled={loadingAction === "site-ai"}
                  onClick={generateSiteCopy}
                  className="inline-flex items-center gap-1.5 rounded-lg bg-[#11161A] px-3.5 py-2 text-xs font-medium text-white hover:bg-[#232B33] disabled:opacity-60"
                >
                  <Sparkles className="h-3.5 w-3.5" />
                  Gerar copy landing (IA)
                </button>
              </div>
            </div>

            {schemaOutput && (
              <pre className="mt-4 max-h-72 overflow-auto rounded-lg border border-[#E2E5E9] bg-[#F6F7F8] p-3 font-mono text-xs text-[#11161A]">
                {JSON.stringify(schemaOutput, null, 2)}
              </pre>
            )}
          </div>

          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            {siteAssets.map((a) => (
              <div key={a.id} className="rounded-xl border border-[#E2E5E9] bg-white p-5">
                <div className="flex items-center justify-between text-xs text-[#64707D]">
                  <span>{a.tipo}</span>
                  <span className={a.status === "aprovado" ? "text-[#1D6F4B]" : "text-[#8A5A00]"}>{a.status}</span>
                </div>
                <h3 className="mt-1 font-display text-sm font-semibold text-[#11161A]">{a.titulo}</h3>
                <p className="mt-1 text-xs text-[#64707D]">{a.resumo}</p>
                <pre className="mt-3 max-h-44 overflow-auto whitespace-pre-wrap rounded-lg bg-[#F6F7F8] p-3 text-xs text-[#374151]">
                  {a.conteudo}
                </pre>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Tab: 4. Social */}
      {activeTab === "social" && (
        <div className="space-y-6">
          <div className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-[#E2E5E9] bg-white p-6">
            <div className="flex items-center gap-4">
              <img
                src={TENANT_IMAGES[tenant.imagemSlot]}
                alt={TENANT_IMAGE_ALT[tenant.imagemSlot]}
                className="h-16 w-24 rounded-lg border border-[#E2E5E9] object-cover"
              />
              <div>
                <h2 className="font-display text-base font-semibold text-[#11161A]">Social media & criativos</h2>
                <p className="mt-0.5 text-xs text-[#64707D]">
                  {socialAssets.filter((a) => a.status === "rascunho").length} em rascunho ·{" "}
                  {socialAssets.filter((a) => a.status !== "rascunho").length} aprovados/publicados
                </p>
              </div>
            </div>

            <div className="flex flex-wrap gap-2">
              <button
                type="button"
                disabled={loadingAction === "social-ai"}
                onClick={generateSocialPack}
                className="inline-flex items-center gap-1.5 rounded-lg bg-[#11161A] px-3.5 py-2 text-xs font-medium text-white hover:bg-[#232B33] disabled:opacity-60"
              >
                <Sparkles className="h-3.5 w-3.5" />
                {loadingAction === "social-ai" ? "Gerando lote..." : "Gerar 3 peças (IA)"}
              </button>
              <button
                type="button"
                disabled={loadingAction === "social-approve"}
                onClick={approveSocialBatch}
                className="inline-flex items-center gap-1.5 rounded-lg border border-[#D4D8DF] px-3.5 py-2 text-xs font-medium text-[#11161A] hover:bg-[#F6F7F8] disabled:opacity-60"
              >
                <CheckCheck className="h-3.5 w-3.5" />
                Aprovar lote
              </button>
            </div>
          </div>

          <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
            {socialAssets.map((a) => (
              <div key={a.id} className="flex flex-col rounded-xl border border-[#E2E5E9] bg-white p-5">
                <div className="flex items-center justify-between text-xs">
                  <span className="text-[#64707D]">{a.tipo.replace("_", " ")}</span>
                  <span className={a.status === "rascunho" ? "font-medium text-[#8A5A00]" : "font-medium text-[#1D6F4B]"}>
                    {a.status === "rascunho" ? "Rascunho" : a.status === "aprovado" ? "Aprovado" : "Publicado"}
                  </span>
                </div>
                <h3 className="mt-2 font-display text-sm font-semibold text-[#11161A]">{a.titulo}</h3>
                <p className="mt-1 text-xs text-[#64707D]">{a.resumo}</p>
                <p className="mt-3 flex-1 whitespace-pre-wrap rounded-lg bg-[#F6F7F8] p-3 text-xs text-[#374151]">
                  {a.conteudo}
                </p>
                {a.qaResultado && (
                  <p className={`mt-3 text-xs ${a.qaResultado.aprovado ? "text-[#1D6F4B]" : "text-[#9E2A22]"}`}>
                    {a.qaResultado.aprovado
                      ? "Guardião QA: aprovado"
                      : `Guardião QA: ${a.qaResultado.avisos.join("; ")}`}
                  </p>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Tab: 5. Tráfego */}
      {activeTab === "trafego" && (
        <div className="space-y-6">
          <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-[#E2E5E9] bg-white p-6">
            <div>
              <h2 className="font-display text-base font-semibold text-[#11161A]">
                Tráfego pago Google & Meta (falha fechada)
              </h2>
              <p className="mt-1 text-xs text-[#64707D]">
                Novas campanhas geradas pela IA nascem sempre pausadas e abrem pedido de aprovação antes de gastar R$ 1.
              </p>
            </div>
            <div className="flex flex-wrap gap-2">
              <button
                type="button"
                disabled={loadingAction === "vigia-script"}
                onClick={runVigia}
                className="rounded-lg border border-[#D4D8DF] px-3.5 py-2 text-xs font-medium text-[#11161A] hover:bg-[#F6F7F8] disabled:opacity-60"
              >
                Rodar vigia (script)
              </button>
              <button
                type="button"
                disabled={loadingAction === "traffic-ai"}
                onClick={generateTrafficDraft}
                className="inline-flex items-center gap-1.5 rounded-lg bg-[#11161A] px-3.5 py-2 text-xs font-medium text-white hover:bg-[#232B33] disabled:opacity-60"
              >
                <Sparkles className="h-3.5 w-3.5" />
                {loadingAction === "traffic-ai" ? "Criando..." : "Criar campanha pausada (IA)"}
              </button>
            </div>
          </div>

          {vigiaOutput && (
            <pre className="max-h-56 overflow-auto rounded-xl border border-[#E2E5E9] bg-white p-4 font-mono text-xs text-[#11161A]">
              {JSON.stringify(vigiaOutput, null, 2)}
            </pre>
          )}

          <div className="overflow-hidden rounded-xl border border-[#E2E5E9] bg-white">
            <div className="overflow-x-auto">
              <table className="w-full min-w-[760px] text-left text-xs">
                <thead>
                  <tr className="border-b border-[#ECEEF1] bg-[#FAFAFB] font-medium text-[#64707D]">
                    <th className="px-6 py-3">Campanha</th>
                    <th className="px-4 py-3">Canal</th>
                    <th className="px-4 py-3">Status</th>
                    <th className="px-4 py-3 text-right">Diário</th>
                    <th className="px-4 py-3 text-right">Gasto</th>
                    <th className="px-4 py-3 text-right">Receita</th>
                    <th className="px-4 py-3 text-right">Vendas</th>
                    <th className="px-6 py-3 text-right">Pixel</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#ECEEF1]">
                  {tenantCampaigns.map((c) => (
                    <tr key={c.id} className="hover:bg-[#FAFAFB]">
                      <td className="px-6 py-3.5">
                        <p className="font-medium text-[#11161A]">{c.nome}</p>
                        <p className="mt-0.5 text-[#64707D]">{c.diagnostico}</p>
                      </td>
                      <td className="px-4 py-3.5 text-[#374151]">{c.canal}</td>
                      <td className="px-4 py-3.5 font-medium">
                        <span
                          className={
                            c.status === "ativa"
                              ? "text-[#1D6F4B]"
                              : c.status === "rascunho_pausado"
                                ? "text-[#8A5A00]"
                                : "text-[#64707D]"
                          }
                        >
                          {c.status === "rascunho_pausado" ? "Rascunho pausado" : c.status}
                        </span>
                      </td>
                      <td className="px-4 py-3.5 text-right tabular-nums">{formatBrl(c.orcamentoDiarioBrl)}</td>
                      <td className="px-4 py-3.5 text-right tabular-nums">{formatBrl(c.gastoTotalBrl)}</td>
                      <td className="px-4 py-3.5 text-right tabular-nums text-[#1D6F4B]">{formatBrl(c.receitaBrl)}</td>
                      <td className="px-4 py-3.5 text-right tabular-nums">{c.vendas}</td>
                      <td className={`px-6 py-3.5 text-right font-medium ${c.pixelOk ? "text-[#1D6F4B]" : "text-[#9E2A22]"}`}>
                        {c.pixelOk ? "OK" : "Falha"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* Tab: 6. WhatsApp & Reputação */}
      {activeTab === "whatsapp" && (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
          <div className="space-y-4 lg:col-span-4">
            <div className="rounded-xl border border-[#E2E5E9] bg-white p-4">
              <h2 className="font-display text-sm font-semibold text-[#11161A]">Conversas ({tenantLeads.length})</h2>
              <div className="mt-3 divide-y divide-[#ECEEF1]">
                {tenantLeads.map((l) => (
                  <button
                    key={l.id}
                    type="button"
                    onClick={() => {
                      setSelectedLeadId(l.id);
                      setAiDraftQa(null);
                    }}
                    className={`w-full py-3 text-left transition-colors ${
                      activeLead?.id === l.id ? "text-[#11161A]" : "text-[#4B5563] hover:text-[#11161A]"
                    }`}
                  >
                    <div className="flex items-center justify-between text-xs">
                      <span className="font-semibold">{l.nome}</span>
                      <span className={l.status === "risco" ? "text-[#9E2A22]" : "text-[#64707D]"}>
                        {l.status}
                      </span>
                    </div>
                    <p className="mt-0.5 truncate text-xs text-[#64707D]">{l.servicoInteresse}</p>
                    <p className="mt-0.5 text-[11px] text-[#64707D]">
                      {l.bairro} · {formatRelativeTime(l.ultimaMsgClienteEm)}
                    </p>
                  </button>
                ))}
              </div>
            </div>

            <div className="rounded-xl border border-[#E2E5E9] bg-white p-4">
              <h3 className="font-display text-sm font-semibold text-[#11161A]">Pedir avaliação Google</h3>
              <p className="mt-1 text-xs text-[#64707D]">
                Pede feedback sincero para todo cliente entregue (sem filtrar só nota 5).
              </p>
              <div className="mt-3 flex gap-2">
                <input
                  value={reviewName}
                  onChange={(e) => setReviewName(e.target.value)}
                  placeholder="Nome do cliente"
                  className="min-w-0 flex-1 rounded-lg border border-[#D4D8DF] px-3 py-1.5 text-xs focus:border-[#11161A] focus:outline-none"
                />
                <button
                  type="button"
                  disabled={loadingAction === "review"}
                  onClick={handleRequestReview}
                  className="rounded-lg bg-[#11161A] px-3 py-1.5 text-xs font-medium text-white hover:bg-[#232B33] disabled:opacity-60"
                >
                  Criar
                </button>
              </div>
            </div>
          </div>

          <div className="flex flex-col rounded-xl border border-[#E2E5E9] bg-white p-6 lg:col-span-8">
            {activeLead ? (
              <>
                <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#ECEEF1] pb-4">
                  <div>
                    <h2 className="font-display text-base font-semibold text-[#11161A]">{activeLead.nome}</h2>
                    <p className="text-xs text-[#64707D]">
                      {activeLead.origem} · {activeLead.bairro} · estimado {formatBrl(activeLead.valorEstimadoBrl)} ·{" "}
                      {activeLead.assumidoPorHumano ? "Atendimento humano ativo" : "Agente em triagem"}
                    </p>
                  </div>
                  {!activeLead.assumidoPorHumano && (
                    <button
                      type="button"
                      onClick={handleAssumeLead}
                      className="inline-flex items-center gap-1.5 rounded-lg border border-[#D4D8DF] px-3 py-1.5 text-xs font-medium text-[#11161A] hover:bg-[#F6F7F8]"
                    >
                      <Check className="h-3.5 w-3.5" />
                      Assumir conversa
                    </button>
                  )}
                </div>

                <div className="my-4 max-h-72 space-y-3 overflow-y-auto pr-1">
                  {activeLead.mensagens.map((m) => (
                    <div
                      key={m.id}
                      className={`max-w-[85%] rounded-lg border px-3.5 py-2.5 text-sm ${
                        m.autor === "cliente"
                          ? "border-[#E2E5E9] bg-[#F6F7F8] text-[#11161A]"
                          : "ml-auto border-[#D4E2DB] bg-[#F2F7F4] text-[#11161A]"
                      }`}
                    >
                      <div className="mb-1 flex items-center justify-between gap-4 text-[11px] text-[#64707D]">
                        <span className="capitalize">{m.autor}</span>
                        <span className="tabular-nums">{m.hora}</span>
                      </div>
                      <p className="leading-relaxed">{m.texto}</p>
                    </div>
                  ))}
                </div>

                {aiDraftQa && (
                  <div
                    className={`mb-3 flex items-start gap-2 rounded-lg border px-3 py-2 text-xs ${
                      aiDraftQa.aprovado
                        ? "border-[#DCE8E2] bg-[#F4F9F6] text-[#1D6F4B]"
                        : "border-[#F0CBC6] bg-[#FDF3F2] text-[#9E2A22]"
                    }`}
                  >
                    {aiDraftQa.aprovado ? (
                      <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0" />
                    ) : (
                      <ShieldAlert className="mt-0.5 h-4 w-4 shrink-0" />
                    )}
                    <div>
                      <strong>
                        {aiDraftQa.classificacao} · {aiDraftQa.precisaHumano ? "Requer humano" : "OK automático"}
                      </strong>
                      <p className="mt-0.5">{aiDraftQa.motivo}</p>
                      {aiDraftQa.avisos.length > 0 && <p className="mt-0.5">Avisos: {aiDraftQa.avisos.join("; ")}</p>}
                    </div>
                  </div>
                )}

                <div className="mt-auto space-y-2 border-t border-[#ECEEF1] pt-4">
                  <textarea
                    rows={3}
                    value={msgText}
                    onChange={(e) => setMsgText(e.target.value)}
                    placeholder="Escreva a resposta ou gere um rascunho contextual com Gemini..."
                    className="w-full rounded-lg border border-[#D4D8DF] p-3 text-sm focus:border-[#11161A] focus:outline-none"
                  />
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <button
                      type="button"
                      disabled={loadingAction === "wa-ai"}
                      onClick={handleDraftReply}
                      className="inline-flex items-center gap-1.5 rounded-lg border border-[#D4D8DF] px-3.5 py-2 text-xs font-medium text-[#11161A] hover:bg-[#F6F7F8] disabled:opacity-60"
                    >
                      <Sparkles className="h-3.5 w-3.5" />
                      {loadingAction === "wa-ai" ? "Gerando rascunho..." : "Sugerir resposta (IA + Guardião)"}
                    </button>
                    <button
                      type="button"
                      disabled={loadingAction === "wa-send" || !msgText.trim()}
                      onClick={handleSendMessage}
                      className="inline-flex items-center gap-1.5 rounded-lg bg-[#11161A] px-4 py-2 text-xs font-medium text-white hover:bg-[#232B33] disabled:opacity-60"
                    >
                      <Send className="h-3.5 w-3.5" />
                      Enviar mensagem
                    </button>
                  </div>
                </div>
              </>
            ) : (
              <p className="text-sm text-[#64707D]">Nenhum lead registrado para este cliente.</p>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
