import { useState } from "react";
import {
  Check,
  Download,
  HelpCircle,
  Home,
  LayoutGrid,
  LogOut,
  MessageSquare,
  Send,
  ShieldCheck,
  TrendingUp,
  UserCheck,
  FileText,
  Info,
} from "lucide-react";
import type { ClientPortalBootstrap } from "../../shared/types.ts";
import { api, formatBrl, formatDateTime, formatRelativeTime } from "../lib/api.ts";
import { TENANT_IMAGE_ALT, TENANT_IMAGES } from "../lib/images.ts";
import { SocialAndAssetsSection } from "./SocialAndAssetsSection.tsx";
import {
  CampaignsPanel,
  DiagnosesPanel,
  FileUploadAndListPanel,
  QuotesAndWorkOrdersPanel,
  ReviewsPanel,
  SitePagesPanel,
} from "./DeliverablesPanels.tsx";

type ClientTab =
  | "hoje"
  | "leads"
  | "operacao"
  | "aprovacoes"
  | "resultado"
  | "informacoes"
  | "arquivos"
  | "ajuda";

const TABS: Array<{ id: ClientTab; label: string; short: string; icon: typeof Home }> = [
  { id: "hoje", label: "Hoje", short: "Hoje", icon: Home },
  { id: "leads", label: "Clientes e leads", short: "Leads", icon: MessageSquare },
  { id: "operacao", label: "Operação", short: "Operação", icon: LayoutGrid },
  { id: "aprovacoes", label: "Aprovações", short: "Aprovar", icon: ShieldCheck },
  { id: "resultado", label: "Resultado", short: "Resultado", icon: TrendingUp },
  { id: "informacoes", label: "Informações essenciais", short: "Empresa", icon: Info },
  { id: "arquivos", label: "Arquivos e conta", short: "Conta", icon: FileText },
  { id: "ajuda", label: "Ajuda", short: "Ajuda", icon: HelpCircle },
];

interface ClientPortalProps {
  data: ClientPortalBootstrap;
  onBootstrapUpdate: (b: ClientPortalBootstrap) => void;
  onLogout: () => void;
  onNotify: (msg: string, tone?: "ok" | "error") => void;
}

export function ClientPortal({ data, onBootstrapUpdate, onLogout, onNotify }: ClientPortalProps) {
  const { tenant, brain, auth } = data;
  const canApprove = auth.permissions.includes("approvals:decide_client");
  const canEditBrain = auth.permissions.includes("brain:write");

  const [tab, setTab] = useState<ClientTab>("hoje");
  const [busy, setBusy] = useState<string | null>(null);
  const [selectedLeadId, setSelectedLeadId] = useState<string | null>(data.leads[0]?.id || null);
  const [replyText, setReplyText] = useState("");
  const [outcomeType, setOutcomeType] = useState<"orcamento" | "venda" | "perda">("orcamento");
  const [outcomeValor, setOutcomeValor] = useState("");
  const [outcomeDesc, setOutcomeDesc] = useState("");
  const [lossReason, setLossReason] = useState("Preço");
  const [adjustComment, setAdjustComment] = useState<Record<string, string>>({});

  // Brain edit
  const [brainForm, setBrainForm] = useState({
    faixaPreco: brain.faixaPreco,
    capacidadeDiaria: brain.capacidadeDiaria,
    horarios: brain.horarios,
    garantia: brain.garantia,
    formaPagamento: brain.formaPagamento,
    regrasComerciais: brain.regrasComerciais,
    responsavelLeadQuente: brain.responsavelLeadQuente,
    nuncaPrometer: brain.nuncaPrometer.join("\n"),
    servicos: brain.servicos.join("\n"),
  });

  // Support ticket
  const [ticketTitle, setTicketTitle] = useState("");
  const [ticketDesc, setTicketDesc] = useState("");
  const [ticketPriority, setTicketPriority] = useState<"normal" | "alta" | "crise">("normal");

  const pendingApprovals = data.approvals.filter((a) => a.status === "pendente");
  const hotLeads = data.leads.filter((l) => l.status === "quente" || l.status === "risco" || l.status === "proposta");
  const qualifiedLeads = data.leads.filter((l) => l.qualificado);
  const totalVendasBrl = data.sales.reduce((acc, s) => acc + s.valorFechadoBrl, 0);
  const totalVerbaBrl = data.campaigns.reduce((acc, c) => acc + c.gastoTotalBrl, 0);
  const cplReal = qualifiedLeads.length > 0 && totalVerbaBrl > 0 ? totalVerbaBrl / qualifiedLeads.length : null;
  const activeLead = data.leads.find((l) => l.id === selectedLeadId) || data.leads[0] || null;

  async function decide(id: string, status: "aprovado" | "ajuste_pedido", comment?: string) {
    setBusy(id);
    try {
      const res = await api.decideApproval(id, status, comment);
      onBootstrapUpdate(res.bootstrap as ClientPortalBootstrap);
      onNotify(status === "aprovado" ? "Aprovado e registrado!" : "Pedido de ajuste enviado para a equipe Nyroh.");
    } catch (err) {
      onNotify(err instanceof Error ? err.message : "Erro ao registrar decisão.", "error");
    } finally {
      setBusy(null);
    }
  }

  async function assume(leadId: string) {
    setBusy(leadId);
    try {
      const res = await api.assumeLead(leadId);
      onBootstrapUpdate(res.bootstrap as ClientPortalBootstrap);
      onNotify("Você assumiu este cliente quente.");
    } catch (err) {
      onNotify(err instanceof Error ? err.message : "Erro ao assumir lead.", "error");
    } finally {
      setBusy(null);
    }
  }

  async function sendMsg() {
    if (!activeLead || !replyText.trim()) return;
    setBusy("send-msg");
    try {
      const res = await api.sendLeadMessage(activeLead.id, replyText.trim());
      onBootstrapUpdate(res.bootstrap as ClientPortalBootstrap);
      setReplyText("");
      onNotify("Resposta registrada na conversa.");
    } catch (err) {
      onNotify(err instanceof Error ? err.message : "Erro ao enviar mensagem.", "error");
    } finally {
      setBusy(null);
    }
  }

  async function saveOutcome() {
    if (!activeLead || !outcomeDesc.trim()) {
      onNotify("Informe a descrição para registrar.", "error");
      return;
    }
    const val = Number(outcomeValor.replace(",", ".")) || 0;
    setBusy("outcome");
    try {
      const res = await api.recordLeadOutcome(activeLead.id, {
        tipo: outcomeType,
        valorBrl: val,
        descricao: outcomeDesc.trim(),
        motivo: outcomeType === "orcamento" ? undefined : lossReason,
      });
      onBootstrapUpdate(res.bootstrap as ClientPortalBootstrap);
      setOutcomeValor("");
      setOutcomeDesc("");
      onNotify(`Registro de ${outcomeType} salvo no servidor.`);
    } catch (err) {
      onNotify(err instanceof Error ? err.message : "Erro ao salvar registro.", "error");
    } finally {
      setBusy(null);
    }
  }

  async function saveBrain() {
    setBusy("brain");
    try {
      const res = await api.updateBrain(tenant.id, {
        faixaPreco: brainForm.faixaPreco,
        capacidadeDiaria: brainForm.capacidadeDiaria,
        horarios: brainForm.horarios,
        garantia: brainForm.garantia,
        formaPagamento: brainForm.formaPagamento,
        regrasComerciais: brainForm.regrasComerciais,
        responsavelLeadQuente: brainForm.responsavelLeadQuente,
        nuncaPrometer: brainForm.nuncaPrometer.split("\n").map((s) => s.trim()).filter(Boolean),
        servicos: brainForm.servicos.split("\n").map((s) => s.trim()).filter(Boolean),
        motivo: "Atualização pela Área do Cliente",
      });
      onBootstrapUpdate(res.bootstrap as ClientPortalBootstrap);
      onNotify("Informações da empresa atualizadas.");
    } catch (err) {
      onNotify(err instanceof Error ? err.message : "Erro ao salvar informações.", "error");
    } finally {
      setBusy(null);
    }
  }

  async function openTicket() {
    if (!ticketTitle.trim() || !ticketDesc.trim()) {
      onNotify("Preencha título e descrição.", "error");
      return;
    }
    setBusy("ticket");
    try {
      const res = await api.createTicket({
        tenantId: tenant.id,
        titulo: ticketTitle.trim(),
        descricao: ticketDesc.trim(),
        prioridade: ticketPriority,
      });
      onBootstrapUpdate(res.bootstrap as ClientPortalBootstrap);
      setTicketTitle("");
      setTicketDesc("");
      onNotify(
        ticketPriority === "crise"
          ? "Chamado de crise escalado para Thomas e Raphael."
          : "Pedido enviado para Raphael e Luiz."
      );
    } catch (err) {
      onNotify(err instanceof Error ? err.message : "Erro ao abrir chamado.", "error");
    } finally {
      setBusy(null);
    }
  }

  async function exportMyData() {
    try {
      const payload = await api.exportLgpd(tenant.id);
      const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `dados-${tenant.id}.json`;
      a.click();
      URL.revokeObjectURL(url);
      onNotify("Exportação LGPD baixada.");
    } catch (err) {
      onNotify(err instanceof Error ? err.message : "Erro ao exportar.", "error");
    }
  }

  async function requestDelete() {
    try {
      const res = await api.requestLgpdDelete(tenant.id);
      onBootstrapUpdate(res.bootstrap as ClientPortalBootstrap);
      onNotify("Pedido formal de exclusão registrado para revisão de Thomas.");
    } catch (err) {
      onNotify(err instanceof Error ? err.message : "Erro ao registrar pedido.", "error");
    }
  }

  return (
    <div className="min-h-screen bg-[#F6F7F8] pb-20 text-[#11161A] md:pb-8">
      {/* Header */}
      <header className="sticky top-0 z-30 border-b border-[#E2E5E9] bg-white">
        <div className="mx-auto flex h-14 max-w-6xl items-center justify-between gap-4 px-4 sm:px-6">
          <div className="flex items-center gap-3 min-w-0">
            <span className="font-display text-base font-semibold tracking-tight">{tenant.nome}</span>
            <span className="hidden text-xs text-[#64707D] sm:inline">Operado por Nyroh</span>
          </div>
          <div className="flex items-center gap-3">
            <span className="hidden text-xs text-[#64707D] sm:inline">{auth.user?.nome}</span>
            <button
              type="button"
              onClick={onLogout}
              className="inline-flex items-center gap-1.5 rounded-lg border border-[#D4D8DF] px-3 py-1.5 text-xs font-medium text-[#11161A] hover:bg-[#F6F7F8]"
            >
              <LogOut className="h-3.5 w-3.5" />
              Sair
            </button>
          </div>
        </div>

        {/* Desktop Tabs */}
        <nav className="hidden border-t border-[#ECEEF1] md:block">
          <div className="mx-auto flex max-w-6xl gap-1 overflow-x-auto px-4 sm:px-6">
            {TABS.map((t) => (
              <button
                key={t.id}
                type="button"
                onClick={() => setTab(t.id)}
                className={`whitespace-nowrap border-b-2 px-3 py-2.5 text-xs font-medium transition-colors ${
                  tab === t.id
                    ? "border-[#11161A] text-[#11161A]"
                    : "border-transparent text-[#64707D] hover:text-[#11161A]"
                }`}
              >
                {t.label}
                {t.id === "aprovacoes" && pendingApprovals.length > 0 ? ` (${pendingApprovals.length})` : ""}
              </button>
            ))}
          </div>
        </nav>
      </header>

      {/* Honest Data Notice */}
      {auth.envMode === "demo" && (
        <div className="border-b border-[#E8EAED] bg-[#FAFAFB]">
          <div className="mx-auto max-w-6xl px-4 py-2 text-xs text-[#64707D] sm:px-6">
            <strong className="font-semibold text-[#374151]">EXEMPLO</strong> · Dados de demonstração isolados exclusivamente para <strong>{tenant.nome}</strong>. Você nunca vê outra empresa nem custos internos da Nyroh.
          </div>
        </div>
      )}

      <main className="mx-auto max-w-6xl space-y-6 px-4 py-6 sm:px-6">
        {/* 1. HOJE */}
        {tab === "hoje" && (
          <div className="space-y-6">
            <div>
              <h1 className="font-display text-2xl font-semibold tracking-tight">Olá, {auth.user?.nome?.split(" ")[0]}</h1>
              <p className="mt-1 text-sm text-[#64707D]">
                Veja em cinco segundos o que depende de você, quem está quente e quanto está entrando.
              </p>
            </div>

            {data.notifications.filter((n) => !n.lida).length > 0 && (
              <div className="space-y-2">
                {data.notifications.filter((n) => !n.lida).slice(0, 3).map((n) => (
                  <div
                    key={n.id}
                    className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-[#F2DCAB] bg-[#FFFBEB] px-4 py-2.5 text-xs"
                  >
                    <div>
                      <strong className="text-[#8A5A00]">{n.titulo}:</strong>{" "}
                      <span className="text-[#4B5563]">{n.texto}</span>
                    </div>
                    <button
                      type="button"
                      onClick={async () => {
                        try {
                          const res = await api.markNotificationRead(n.id);
                          onBootstrapUpdate(res.bootstrap as ClientPortalBootstrap);
                        } catch {
                          // ignore
                        }
                      }}
                      className="rounded border border-[#E6CA8A] bg-white px-2 py-0.5 font-medium text-[#8A5A00]"
                    >
                      Ok, visto
                    </button>
                  </div>
                ))}
              </div>
            )}

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
              <div className="rounded-2xl border border-[#E2E5E9] bg-white p-5">
                <p className="text-xs font-medium uppercase tracking-wider text-[#64707D]">Vendas registradas</p>
                <p className="mt-2 font-display text-3xl font-semibold tabular-nums text-[#1D6F4B]">
                  {formatBrl(totalVendasBrl)}
                </p>
                <p className="mt-1 text-xs text-[#64707D]">{data.sales.length} venda(s) atribuída(s) · {tenant.origem}</p>
              </div>
              <div className="rounded-2xl border border-[#E2E5E9] bg-white p-5">
                <p className="text-xs font-medium uppercase tracking-wider text-[#64707D]">Depende de você</p>
                <p className="mt-2 font-display text-3xl font-semibold tabular-nums text-[#11161A]">
                  {pendingApprovals.length}
                </p>
                <p className="mt-1 text-xs text-[#64707D]">decisão(ões) aguardando seu sim</p>
              </div>
              <div className="rounded-2xl border border-[#E2E5E9] bg-white p-5">
                <p className="text-xs font-medium uppercase tracking-wider text-[#64707D]">Clientes quentes agora</p>
                <p className="mt-2 font-display text-3xl font-semibold tabular-nums text-[#11161A]">
                  {hotLeads.length}
                </p>
                <p className="mt-1 text-xs text-[#64707D]">prontos para orçamento ou fechamento</p>
              </div>
            </div>

            {pendingApprovals[0] && (
              <section className="rounded-2xl border border-[#E2E5E9] bg-white p-6">
                <p className="text-xs font-medium uppercase tracking-wider text-[#8A5A00]">
                  Ação principal agora · {pendingApprovals[0].canal}
                </p>
                <h2 className="mt-1.5 font-display text-xl font-semibold">{pendingApprovals[0].titulo}</h2>
                <p className="mt-2 text-sm text-[#4B5563]">{pendingApprovals[0].detalhe}</p>
                <div className="mt-3 rounded-lg bg-[#F6F7F8] p-3.5 text-xs text-[#11161A]">
                  {pendingApprovals[0].previewExato}
                </div>
                <div className="mt-4 flex flex-wrap gap-2">
                  {canApprove ? (
                    <button
                      type="button"
                      disabled={busy === pendingApprovals[0].id}
                      onClick={() => decide(pendingApprovals[0].id, "aprovado")}
                      className="inline-flex items-center gap-1.5 rounded-lg bg-[#11161A] px-4 py-2 text-sm font-medium text-white hover:bg-[#232B33]"
                    >
                      <Check className="h-4 w-4" />
                      Aprovar agora
                    </button>
                  ) : (
                    <span className="text-xs text-[#64707D]">Somente o dono da empresa pode aprovar.</span>
                  )}
                  <button
                    type="button"
                    onClick={() => setTab("aprovacoes")}
                    className="rounded-lg border border-[#D4D8DF] px-4 py-2 text-sm font-medium text-[#374151] hover:bg-[#F6F7F8]"
                  >
                    Ver todas as aprovações
                  </button>
                </div>
              </section>
            )}

            <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
              <section className="rounded-2xl border border-[#E2E5E9] bg-white p-6 lg:col-span-7">
                <h2 className="font-display text-base font-semibold">Quem está quente agora</h2>
                <div className="mt-3 divide-y divide-[#ECEEF1]">
                  {hotLeads.length === 0 ? (
                    <p className="py-4 text-sm text-[#64707D]">Nenhum cliente quente neste momento.</p>
                  ) : (
                    hotLeads.map((l) => (
                      <div key={l.id} className="flex flex-wrap items-center justify-between gap-3 py-3.5">
                        <div className="min-w-0 flex-1">
                          <p className="text-sm font-semibold text-[#11161A]">
                            {l.nome} · <span className="font-normal text-[#64707D]">{l.bairro}</span>
                          </p>
                          <p className="mt-0.5 text-xs text-[#4B5563]">{l.resumo}</p>
                          <p className="mt-1 text-xs text-[#64707D] tabular-nums">
                            Estimado {formatBrl(l.valorEstimadoBrl)} · Próximo passo: {l.proximoPasso}
                          </p>
                        </div>
                        <button
                          type="button"
                          onClick={() => {
                            setSelectedLeadId(l.id);
                            setTab("leads");
                          }}
                          className="rounded-lg border border-[#D4D8DF] px-3 py-1.5 text-xs font-medium hover:bg-[#F6F7F8]"
                        >
                          {l.assumidoPorHumano ? "Abrir" : "Assumir"}
                        </button>
                      </div>
                    ))
                  )}
                </div>
              </section>

              <section className="overflow-hidden rounded-2xl border border-[#E2E5E9] bg-white lg:col-span-5">
                <img
                  src={TENANT_IMAGES[tenant.imagemSlot]}
                  alt={TENANT_IMAGE_ALT[tenant.imagemSlot]}
                  className="aspect-[16/9] w-full object-cover"
                />
                <div className="p-5">
                  <p className="text-xs font-medium uppercase tracking-wider text-[#64707D]">
                    O que a Nyroh está fazendo agora
                  </p>
                  <p className="mt-1.5 text-sm text-[#374151]">
                    {data.diagnoses[0]?.analiseIa || "Monitorando atendimento rápido, presença no Google e rastreamento de campanhas."}
                  </p>
                  <button
                    type="button"
                    onClick={() => setTab("operacao")}
                    className="mt-3 text-xs font-medium text-[#11161A] underline"
                  >
                    Ver todas as frentes
                  </button>
                </div>
              </section>
            </div>
          </div>
        )}

        {/* 2. CLIENTES E LEADS */}
        {tab === "leads" && (
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
            <div className="rounded-2xl border border-[#E2E5E9] bg-white p-4 lg:col-span-4">
              <h2 className="font-display text-sm font-semibold">Clientes e leads ({data.leads.length})</h2>
              <div className="mt-3 divide-y divide-[#ECEEF1]">
                {data.leads.map((l) => (
                  <button
                    key={l.id}
                    type="button"
                    onClick={() => setSelectedLeadId(l.id)}
                    className={`w-full py-3 text-left ${activeLead?.id === l.id ? "text-[#11161A]" : "text-[#4B5563]"}`}
                  >
                    <div className="flex items-center justify-between text-xs">
                      <span className="font-semibold">{l.nome}</span>
                      <span className={l.status === "risco" ? "text-[#9E2A22]" : "text-[#64707D]"}>{l.status}</span>
                    </div>
                    <p className="mt-0.5 truncate text-xs text-[#64707D]">{l.servicoInteresse}</p>
                    <p className="mt-0.5 text-[11px] text-[#64707D] tabular-nums">
                      {l.origem} · {formatBrl(l.valorEstimadoBrl)}
                    </p>
                  </button>
                ))}
              </div>
            </div>

            <div className="space-y-4 lg:col-span-8">
              {activeLead ? (
                <>
                  <div className="rounded-2xl border border-[#E2E5E9] bg-white p-6">
                    <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#ECEEF1] pb-4">
                      <div>
                        <h2 className="font-display text-lg font-semibold">{activeLead.nome}</h2>
                        <p className="text-xs text-[#64707D]">
                          {activeLead.origem} · {activeLead.bairro} · Responsável: {activeLead.responsavel} · {formatRelativeTime(activeLead.ultimaMsgClienteEm)}
                        </p>
                      </div>
                      {!activeLead.assumidoPorHumano && (
                        <button
                          type="button"
                          disabled={busy === activeLead.id}
                          onClick={() => assume(activeLead.id)}
                          className="inline-flex items-center gap-1.5 rounded-lg bg-[#11161A] px-3.5 py-2 text-xs font-medium text-white hover:bg-[#232B33]"
                        >
                          <UserCheck className="h-3.5 w-3.5" />
                          Assumir agora
                        </button>
                      )}
                    </div>

                    <div className="my-4 max-h-64 space-y-2.5 overflow-y-auto">
                      {activeLead.mensagens.map((m) => (
                        <div
                          key={m.id}
                          className={`max-w-[85%] rounded-xl border px-3.5 py-2.5 text-sm ${
                            m.autor === "cliente"
                              ? "border-[#E2E5E9] bg-[#F6F7F8]"
                              : "ml-auto border-[#D4E2DB] bg-[#F2F7F4]"
                          }`}
                        >
                          <div className="mb-1 flex justify-between gap-4 text-[11px] text-[#64707D]">
                            <span className="capitalize">{m.autor}</span>
                            <span className="tabular-nums">{m.hora}</span>
                          </div>
                          <p>{m.texto}</p>
                        </div>
                      ))}
                    </div>

                    <div className="flex gap-2 border-t border-[#ECEEF1] pt-3">
                      <input
                        value={replyText}
                        onChange={(e) => setReplyText(e.target.value)}
                        placeholder="Escrever resposta para este cliente..."
                        className="min-w-0 flex-1 rounded-lg border border-[#D4D8DF] px-3 py-2 text-sm focus:border-[#11161A] focus:outline-none"
                      />
                      <button
                        type="button"
                        disabled={busy === "send-msg" || !replyText.trim()}
                        onClick={sendMsg}
                        className="inline-flex items-center gap-1.5 rounded-lg bg-[#11161A] px-4 py-2 text-xs font-medium text-white hover:bg-[#232B33] disabled:opacity-60"
                      >
                        <Send className="h-3.5 w-3.5" />
                        Enviar
                      </button>
                    </div>
                  </div>

                  {/* Registro simples de orçamento / venda / perda */}
                  <div className="rounded-2xl border border-[#E2E5E9] bg-white p-6">
                    <h3 className="font-display text-sm font-semibold">Registrar resultado deste contato</h3>
                    <div className="mt-3 grid grid-cols-1 gap-3 sm:grid-cols-3">
                      <select
                        value={outcomeType}
                        onChange={(e) => setOutcomeType(e.target.value as "orcamento" | "venda" | "perda")}
                        className="rounded-lg border border-[#D4D8DF] bg-white px-3 py-2 text-sm"
                      >
                        <option value="orcamento">Orçamento enviado</option>
                        <option value="venda">Venda fechada</option>
                        <option value="perda">Perda</option>
                      </select>
                      <input
                        type="number"
                        min={0}
                        placeholder="Valor em R$"
                        value={outcomeValor}
                        onChange={(e) => setOutcomeValor(e.target.value)}
                        className="rounded-lg border border-[#D4D8DF] px-3 py-2 text-sm"
                      />
                      {outcomeType === "perda" ? (
                        <input
                          placeholder="Motivo (ex: preço, prazo)"
                          value={lossReason}
                          onChange={(e) => setLossReason(e.target.value)}
                          className="rounded-lg border border-[#D4D8DF] px-3 py-2 text-sm"
                        />
                      ) : (
                        <input
                          placeholder="Resumo curto"
                          value={outcomeDesc}
                          onChange={(e) => setOutcomeDesc(e.target.value)}
                          className="rounded-lg border border-[#D4D8DF] px-3 py-2 text-sm"
                        />
                      )}
                    </div>
                    {outcomeType === "perda" && (
                      <input
                        placeholder="Detalhe da perda"
                        value={outcomeDesc}
                        onChange={(e) => setOutcomeDesc(e.target.value)}
                        className="mt-3 w-full rounded-lg border border-[#D4D8DF] px-3 py-2 text-sm"
                      />
                    )}
                    <button
                      type="button"
                      disabled={busy === "outcome"}
                      onClick={saveOutcome}
                      className="mt-3 rounded-lg bg-[#11161A] px-4 py-2 text-xs font-medium text-white hover:bg-[#232B33]"
                    >
                      Salvar registro
                    </button>
                  </div>
                </>
              ) : (
                <p className="text-sm text-[#64707D]">Nenhum lead registrado.</p>
              )}
            </div>

            <div className="lg:col-span-12">
              <QuotesAndWorkOrdersPanel
                tenantId={tenant.id}
                quotes={data.quotes}
                workOrders={data.workOrders}
                canWrite={auth.permissions.includes("leads:write")}
                onBootstrapUpdate={(next) => onBootstrapUpdate(next as ClientPortalBootstrap)}
                onToast={(m) => onNotify(m, "ok")}
                onError={(m) => onNotify(m, "error")}
              />
            </div>
          </div>
        )}

        {/* 3. OPERAÇÃO */}
        {tab === "operacao" && (
          <div className="space-y-6">
            <SocialAndAssetsSection
              tenantId={tenant.id}
              assets={data.contentAssets}
              mode="client"
              canApprove={canApprove}
              canWrite={false}
              onBootstrapUpdate={(next) => onBootstrapUpdate(next as ClientPortalBootstrap)}
              onToast={(m) => onNotify(m, "ok")}
              onError={(m) => onNotify(m, "error")}
            />

            <CampaignsPanel campaigns={data.campaigns} />

            <SitePagesPanel pages={data.sitePages} />

            <ReviewsPanel
              tenantId={tenant.id}
              reviews={data.reviews}
              canRequest={false}
              onBootstrapUpdate={(next) => onBootstrapUpdate(next as ClientPortalBootstrap)}
              onToast={(m) => onNotify(m, "ok")}
              onError={(m) => onNotify(m, "error")}
            />

            <DiagnosesPanel diagnoses={data.diagnoses} />
          </div>
        )}

        {/* 4. APROVAÇÕES */}
        {tab === "aprovacoes" && (
          <div className="space-y-4">
            {data.approvals.length === 0 ? (
              <p className="rounded-2xl border border-[#E2E5E9] bg-white p-6 text-sm text-[#64707D]">
                Nenhuma aprovação registrada.
              </p>
            ) : (
              data.approvals.map((item) => (
                <div key={item.id} className="rounded-2xl border border-[#E2E5E9] bg-white p-6">
                  <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-[#64707D]">
                    <span>#{item.numero} · {item.canal} · {item.tipo} · {item.origem}</span>
                    <span className={item.status === "pendente" ? "font-semibold text-[#8A5A00]" : "font-medium text-[#1D6F4B]"}>
                      {item.status.replace("_", " ")}
                    </span>
                  </div>
                  <h3 className="mt-1.5 font-display text-lg font-semibold">{item.titulo}</h3>
                  <p className="mt-1 text-sm text-[#4B5563]">{item.detalhe}</p>
                  <div className="mt-3 rounded-lg bg-[#F6F7F8] p-3.5 text-xs text-[#11161A]">
                    <strong className="block mb-1 text-[#64707D]">Exatamente o que será feito/gasto:</strong>
                    {item.previewExato}
                  </div>
                  {item.valorBrl !== null && (
                    <p className="mt-2 text-sm font-medium tabular-nums">Valor: {formatBrl(item.valorBrl)}</p>
                  )}

                  {item.status === "pendente" && canApprove && (
                    <div className="mt-4 space-y-2.5">
                      <input
                        placeholder="Comentário opcional se pedir ajuste..."
                        value={adjustComment[item.id] || ""}
                        onChange={(e) => setAdjustComment((p) => ({ ...p, [item.id]: e.target.value }))}
                        className="w-full rounded-lg border border-[#D4D8DF] px-3 py-2 text-xs"
                      />
                      <div className="flex flex-wrap gap-2">
                        <button
                          type="button"
                          disabled={busy === item.id}
                          onClick={() => decide(item.id, "aprovado")}
                          className="inline-flex items-center gap-1.5 rounded-lg bg-[#11161A] px-4 py-2 text-xs font-medium text-white hover:bg-[#232B33]"
                        >
                          <Check className="h-3.5 w-3.5" />
                          Aprovar
                        </button>
                        <button
                          type="button"
                          disabled={busy === item.id}
                          onClick={() => decide(item.id, "ajuste_pedido", adjustComment[item.id] || "Precisa de ajuste")}
                          className="rounded-lg border border-[#D4D8DF] px-4 py-2 text-xs font-medium hover:bg-[#F6F7F8]"
                        >
                          Pedir ajuste
                        </button>
                      </div>
                    </div>
                  )}
                  {item.comentario && (
                    <p className="mt-3 text-xs text-[#64707D]">Comentário: {item.comentario}</p>
                  )}
                </div>
              ))
            )}
          </div>
        )}

        {/* 5. RESULTADO */}
        {tab === "resultado" && (
          <div className="space-y-6">
            <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
              <div className="rounded-2xl border border-[#E2E5E9] bg-white p-5">
                <p className="text-xs text-[#64707D]">Leads totais</p>
                <p className="mt-1 font-display text-2xl font-semibold tabular-nums">{data.leads.length}</p>
              </div>
              <div className="rounded-2xl border border-[#E2E5E9] bg-white p-5">
                <p className="text-xs text-[#64707D]">Qualificados</p>
                <p className="mt-1 font-display text-2xl font-semibold tabular-nums">{qualifiedLeads.length}</p>
              </div>
              <div className="rounded-2xl border border-[#E2E5E9] bg-white p-5">
                <p className="text-xs text-[#64707D]">Orçamentos</p>
                <p className="mt-1 font-display text-2xl font-semibold tabular-nums">{data.quotes.length}</p>
              </div>
              <div className="rounded-2xl border border-[#E2E5E9] bg-white p-5">
                <p className="text-xs text-[#64707D]">Vendas fechadas</p>
                <p className="mt-1 font-display text-2xl font-semibold tabular-nums text-[#1D6F4B]">
                  {data.sales.length} · {formatBrl(totalVendasBrl)}
                </p>
              </div>
            </div>

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-4">
              <div className="rounded-2xl border border-[#E2E5E9] bg-white p-5">
                <p className="text-xs text-[#64707D]">Verba usada nas campanhas</p>
                <p className="mt-1 font-display text-xl font-semibold tabular-nums">{formatBrl(totalVerbaBrl)}</p>
              </div>
              <div className="rounded-2xl border border-[#E2E5E9] bg-white p-5">
                <p className="text-xs text-[#64707D]">Custo por lead qualificado</p>
                <p className="mt-1 font-display text-xl font-semibold tabular-nums">
                  {cplReal !== null ? formatBrl(cplReal) : "Sem dado suficiente"}
                </p>
              </div>
              <div className="rounded-2xl border border-[#E2E5E9] bg-white p-5">
                <p className="text-xs text-[#64707D]">Taxa qualificação → venda</p>
                <p className="mt-1 font-display text-xl font-semibold tabular-nums">
                  {qualifiedLeads.length > 0
                    ? `${Math.round((data.sales.length / qualifiedLeads.length) * 100)}%`
                    : "Sem dado"}
                </p>
              </div>
              <div className="rounded-2xl border border-[#E2E5E9] bg-white p-5">
                <p className="text-xs text-[#64707D]">Perdas registradas</p>
                <p className="mt-1 font-display text-xl font-semibold tabular-nums text-[#9E2A22]">
                  {data.losses.length}
                </p>
              </div>
            </div>

            <div className="rounded-2xl border border-[#E2E5E9] bg-[#FAFAFB] px-5 py-3.5 text-xs text-[#4B5563]">
              <strong>Comparação com período anterior:</strong> ainda não há fechamento mensal anterior salvo para esta empresa. A comparação percentual será exibida automaticamente quando houver dado real do período anterior (nunca inventamos número).
            </div>

            {data.losses.length > 0 && (
              <div className="rounded-2xl border border-[#E2E5E9] bg-white p-6">
                <h3 className="font-display text-sm font-semibold">Motivos de perda registrados</h3>
                <div className="mt-3 divide-y divide-[#ECEEF1] text-sm">
                  {data.losses.map((ls) => (
                    <div key={ls.id} className="flex flex-wrap justify-between gap-2 py-2.5">
                      <span><strong>{ls.motivo}</strong> — {ls.detalhe}</span>
                      <span className="tabular-nums text-[#64707D]">{formatBrl(ls.valorPerdidoBrl)}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {/* 6. INFORMAÇÕES ESSENCIAIS */}
        {tab === "informacoes" && (
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
            <div className="rounded-2xl border border-[#E2E5E9] bg-white p-6 lg:col-span-7">
              <div className="flex items-center justify-between gap-3">
                <div>
                  <h2 className="font-display text-base font-semibold">Informações essenciais da empresa</h2>
                  <p className="text-xs text-[#64707D]">Só você conhece esses fatos. A Nyroh usa isso para não inventar nada.</p>
                </div>
                {canEditBrain && (
                  <button
                    type="button"
                    disabled={busy === "brain"}
                    onClick={saveBrain}
                    className="rounded-lg bg-[#11161A] px-4 py-2 text-xs font-medium text-white hover:bg-[#232B33]"
                  >
                    Salvar
                  </button>
                )}
              </div>

              <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div>
                  <label className="block text-xs font-medium text-[#374151]">Faixa de preço</label>
                  <input
                    disabled={!canEditBrain}
                    value={brainForm.faixaPreco}
                    onChange={(e) => setBrainForm((p) => ({ ...p, faixaPreco: e.target.value }))}
                    className="mt-1 w-full rounded-lg border border-[#D4D8DF] px-3 py-2 text-sm disabled:bg-[#F6F7F8]"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-[#374151]">Capacidade diária</label>
                  <input
                    disabled={!canEditBrain}
                    value={brainForm.capacidadeDiaria}
                    onChange={(e) => setBrainForm((p) => ({ ...p, capacidadeDiaria: e.target.value }))}
                    className="mt-1 w-full rounded-lg border border-[#D4D8DF] px-3 py-2 text-sm disabled:bg-[#F6F7F8]"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-[#374151]">Horários</label>
                  <input
                    disabled={!canEditBrain}
                    value={brainForm.horarios}
                    onChange={(e) => setBrainForm((p) => ({ ...p, horarios: e.target.value }))}
                    className="mt-1 w-full rounded-lg border border-[#D4D8DF] px-3 py-2 text-sm disabled:bg-[#F6F7F8]"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-[#374151]">Quem assume lead quente</label>
                  <input
                    disabled={!canEditBrain}
                    value={brainForm.responsavelLeadQuente}
                    onChange={(e) => setBrainForm((p) => ({ ...p, responsavelLeadQuente: e.target.value }))}
                    className="mt-1 w-full rounded-lg border border-[#D4D8DF] px-3 py-2 text-sm disabled:bg-[#F6F7F8]"
                  />
                </div>
                <div className="sm:col-span-2">
                  <label className="block text-xs font-medium text-[#374151]">Garantia</label>
                  <input
                    disabled={!canEditBrain}
                    value={brainForm.garantia}
                    onChange={(e) => setBrainForm((p) => ({ ...p, garantia: e.target.value }))}
                    className="mt-1 w-full rounded-lg border border-[#D4D8DF] px-3 py-2 text-sm disabled:bg-[#F6F7F8]"
                  />
                </div>
                <div className="sm:col-span-2">
                  <label className="block text-xs font-medium text-[#374151]">Serviços (1 por linha)</label>
                  <textarea
                    rows={3}
                    disabled={!canEditBrain}
                    value={brainForm.servicos}
                    onChange={(e) => setBrainForm((p) => ({ ...p, servicos: e.target.value }))}
                    className="mt-1 w-full rounded-lg border border-[#D4D8DF] px-3 py-2 text-sm disabled:bg-[#F6F7F8]"
                  />
                </div>
                <div className="sm:col-span-2">
                  <label className="block text-xs font-medium text-[#9E2A22]">O que NUNCA podemos prometer (1 por linha)</label>
                  <textarea
                    rows={3}
                    disabled={!canEditBrain}
                    value={brainForm.nuncaPrometer}
                    onChange={(e) => setBrainForm((p) => ({ ...p, nuncaPrometer: e.target.value }))}
                    className="mt-1 w-full rounded-lg border border-[#F0CBC6] bg-[#FDF9F8] px-3 py-2 text-sm disabled:bg-[#F6F7F8]"
                  />
                </div>
              </div>
            </div>

            <div className="rounded-2xl border border-[#E2E5E9] bg-white p-6 lg:col-span-5">
              <h3 className="font-display text-sm font-semibold">Acessos oficiais (sem senha)</h3>
              <p className="mt-1 text-xs text-[#64707D]">A Nyroh nunca pede sua senha pelo WhatsApp.</p>
              <div className="mt-3 divide-y divide-[#ECEEF1] text-xs">
                {brain.acessosOficiais.map((acc) => (
                  <div key={acc.canal} className="flex items-center justify-between gap-2 py-2.5">
                    <div>
                      <p className="font-medium text-[#11161A]">{acc.canal}</p>
                      <p className="text-[#64707D]">{acc.nota}</p>
                    </div>
                    <span className={acc.status === "conectado" ? "text-[#1D6F4B] font-medium" : "text-[#8A5A00]"}>
                      {acc.status.replace("_", " ")}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* 7. ARQUIVOS E CONTA */}
        {tab === "arquivos" && (
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
            <div className="lg:col-span-7">
              <FileUploadAndListPanel
                tenantId={tenant.id}
                files={data.files}
                canUpload={canEditBrain || auth.permissions.includes("leads:write")}
                defaultCategoria="foto_real"
                title="Arquivos, fotos reais, logo e relatórios"
                onBootstrapUpdate={(next) => onBootstrapUpdate(next as ClientPortalBootstrap)}
                onToast={(m) => onNotify(m, "ok")}
                onError={(m) => onNotify(m, "error")}
              />
            </div>

            <div className="space-y-4 lg:col-span-5">
              <div className="rounded-2xl border border-[#E2E5E9] bg-white p-6">
                <p className="text-xs text-[#64707D]">Plano atual</p>
                <p className="mt-1 font-display text-2xl font-semibold tabular-nums">
                  {data.contract?.cobranca === "unico" ? formatBrl(data.contract.valorUnicoBrl) : `${formatBrl(data.contract?.valorMensalBrl ?? tenant.mensalidadeBrl)} por mês`}
                </p>
                <p className="mt-1 text-xs text-[#64707D]">
                  {data.contract?.cobranca === "unico"
                    ? "Pagamento único · 1 frente prioritária · não vira mensalidade"
                    : "Operação completa · sem fidelidade · verba separada"}
                </p>
                <div className="mt-4 divide-y divide-[#ECEEF1] text-xs">
                  {data.payments.map((p) => (
                    <div key={p.id} className="flex justify-between py-2">
                      <span>{p.competencia} · {p.metodo.toUpperCase()}</span>
                      <span className={p.status === "pago" ? "text-[#1D6F4B]" : "text-[#9E2A22]"}>
                        {p.status} · {formatBrl(p.valorBrl)}
                      </span>
                    </div>
                  ))}
                </div>
              </div>

              {auth.permissions.includes("lgpd:export") && (
                <div className="rounded-2xl border border-[#E2E5E9] bg-white p-5 space-y-2.5">
                  <p className="text-xs font-semibold text-[#11161A]">Privacidade e seus dados (LGPD)</p>
                  <div className="flex flex-wrap gap-2">
                    <button
                      type="button"
                      onClick={exportMyData}
                      className="inline-flex items-center gap-1.5 rounded-lg border border-[#D4D8DF] px-3 py-1.5 text-xs font-medium hover:bg-[#F6F7F8]"
                    >
                      <Download className="h-3.5 w-3.5" />
                      Exportar JSON
                    </button>
                    <button
                      type="button"
                      onClick={requestDelete}
                      className="rounded-lg border border-[#F0CBC6] px-3 py-1.5 text-xs font-medium text-[#9E2A22] hover:bg-[#FDF3F2]"
                    >
                      Solicitar exclusão
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>
        )}

        {/* 8. AJUDA */}
        {tab === "ajuda" && (
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
            <div className="rounded-2xl border border-[#E2E5E9] bg-white p-6 lg:col-span-5">
              <h2 className="font-display text-base font-semibold">Falar com a Nyroh</h2>
              <p className="mt-1 text-xs text-[#64707D]">
                Raphael e Luiz acompanham no dia a dia. Crise não resolvida sobe direto para Thomas.
              </p>
              <div className="mt-4 space-y-3">
                <input
                  value={ticketTitle}
                  onChange={(e) => setTicketTitle(e.target.value)}
                  placeholder="Assunto curto"
                  className="w-full rounded-lg border border-[#D4D8DF] px-3 py-2 text-sm"
                />
                <select
                  value={ticketPriority}
                  onChange={(e) => setTicketPriority(e.target.value as "normal" | "alta" | "crise")}
                  className="w-full rounded-lg border border-[#D4D8DF] bg-white px-3 py-2 text-sm"
                >
                  <option value="normal">Normal (Raphael / Luiz)</option>
                  <option value="alta">Alta prioridade</option>
                  <option value="crise">Crise urgente (escala para Thomas)</option>
                </select>
                <textarea
                  rows={4}
                  value={ticketDesc}
                  onChange={(e) => setTicketDesc(e.target.value)}
                  placeholder="Conte o que precisa de ajuda..."
                  className="w-full rounded-lg border border-[#D4D8DF] p-3 text-sm"
                />
                <button
                  type="button"
                  disabled={busy === "ticket"}
                  onClick={openTicket}
                  className="w-full rounded-lg bg-[#11161A] px-4 py-2 text-sm font-medium text-white hover:bg-[#232B33]"
                >
                  Enviar pedido
                </button>
              </div>
            </div>

            <div className="rounded-2xl border border-[#E2E5E9] bg-white p-6 lg:col-span-7">
              <h3 className="font-display text-base font-semibold">Histórico de suporte ({data.supportTickets.length})</h3>
              <div className="mt-3 space-y-3">
                {data.supportTickets.map((t) => (
                  <div key={t.id} className="rounded-xl border border-[#ECEEF1] p-4 text-sm">
                    <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-[#64707D]">
                      <span className="font-semibold text-[#11161A]">{t.titulo}</span>
                      <span>{t.status.replace("_", " ")} · com {t.responsavelAtual}</span>
                    </div>
                    <p className="mt-1 text-xs text-[#4B5563]">{t.descricao}</p>
                    <div className="mt-2 space-y-1 border-t border-[#ECEEF1] pt-2 text-xs text-[#4B5563]">
                      {t.mensagens.map((m) => (
                        <p key={m.id}><strong>{m.autor}:</strong> {m.texto}</p>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </main>

      {/* Mobile Bottom Nav */}
      <nav className="fixed inset-x-0 bottom-0 z-30 flex items-center justify-around border-t border-[#E2E5E9] bg-white py-1.5 md:hidden">
        {TABS.slice(0, 5).map((t) => {
          const Icon = t.icon;
          return (
            <button
              key={t.id}
              type="button"
              onClick={() => setTab(t.id)}
              className={`flex flex-col items-center gap-0.5 px-2 py-1 text-[10px] font-medium ${
                tab === t.id ? "text-[#11161A]" : "text-[#64707D]"
              }`}
            >
              <Icon className="h-4 w-4" />
              <span>{t.short}</span>
            </button>
          );
        })}
      </nav>
    </div>
  );
}
