import { useMemo } from "react";
import { ArrowRight, Check, PauseCircle, ShieldCheck, X } from "lucide-react";
import type { BootstrapPayload } from "../../shared/types.ts";
import { formatBrl, formatDateTime, formatRelativeTime } from "../lib/api.ts";
import { TENANT_IMAGE_ALT, TENANT_IMAGES } from "../lib/images.ts";

interface OwnerViewProps {
  data: BootstrapPayload;
  selectedTenantId: string;
  onSelectTenant: (id: string) => void;
  onDecideApproval: (id: string, status: "aprovado" | "recusado") => Promise<void>;
  onJumpToLead: (tenantId: string, leadId: string) => void;
  onJumpToFront: (tenantId: string, front: string) => void;
  busyId: string | null;
}

const APPROVAL_TYPE_LABEL: Record<string, string> = {
  gastar: "Verba de mídia",
  publicar: "Publicação",
  apagar: "Exclusão",
  fechar: "Fechamento comercial",
  mudar_preco: "Ajuste de preço",
};

export function OwnerView({
  data,
  selectedTenantId,
  onSelectTenant,
  onDecideApproval,
  onJumpToLead,
  onJumpToFront,
  busyId,
}: OwnerViewProps) {
  const { store } = data;
  const isAll = selectedTenantId === "todos";

  const scopedCampaigns = useMemo(
    () => (isAll ? store.campaigns : store.campaigns.filter((c) => c.tenantId === selectedTenantId)),
    [store.campaigns, selectedTenantId, isAll]
  );

  const scopedApprovals = useMemo(
    () => (isAll ? store.approvals : store.approvals.filter((a) => a.tenantId === selectedTenantId)),
    [store.approvals, selectedTenantId, isAll]
  );

  const scopedLeads = useMemo(
    () => (isAll ? store.leads : store.leads.filter((l) => l.tenantId === selectedTenantId)),
    [store.leads, selectedTenantId, isAll]
  );

  const scopedAssets = useMemo(
    () => (isAll ? store.contentAssets : store.contentAssets.filter((a) => a.tenantId === selectedTenantId)),
    [store.contentAssets, selectedTenantId, isAll]
  );

  const totals = useMemo(() => {
    const gastou = scopedCampaigns.reduce((acc, c) => acc + c.gastoTotalBrl, 0);
    const voltou = scopedCampaigns.reduce((acc, c) => acc + c.receitaBrl, 0);
    const vendas = scopedCampaigns.reduce((acc, c) => acc + c.vendas, 0);
    const conversas = scopedCampaigns.reduce((acc, c) => acc + c.conversasQualificadas, 0);
    const roas = gastou > 0 ? voltou / gastou : 0;
    return { gastou, voltou, lucro: voltou - gastou, vendas, conversas, roas };
  }, [scopedCampaigns]);

  const pendingApprovals = scopedApprovals.filter((a) => a.status === "pendente");
  const primaryApproval = pendingApprovals[0] || null;
  const recentDecisions = scopedApprovals.filter((a) => a.status !== "pendente").slice(0, 3);

  const hotLeads = useMemo(
    () =>
      scopedLeads
        .filter((l) => l.status === "quente" || l.status === "proposta" || l.status === "risco")
        .sort((a, b) => (a.status === "risco" ? -1 : b.status === "risco" ? 1 : b.valorEstimadoBrl - a.valorEstimadoBrl)),
    [scopedLeads]
  );

  const spotlightTenant =
    store.tenants.find((t) => t.id === selectedTenantId) ||
    store.tenants.find((t) => t.id === primaryApproval?.tenantId) ||
    store.tenants[0];

  const pausedDraftCampaign = scopedCampaigns.find((c) => c.status === "rascunho_pausado") || null;
  const pixelAlerts = scopedCampaigns.filter((c) => !c.pixelOk && c.status === "ativa").length;
  const draftAssetsCount = scopedAssets.filter((a) => a.status === "rascunho").length;

  function tenantName(tenantId: string): string {
    return store.tenants.find((t) => t.id === tenantId)?.nome || tenantId;
  }

  return (
    <div className="space-y-6">
      {/* Tenant switcher */}
      <div className="flex flex-wrap items-center justify-between gap-4 border-b border-[#E2E5E9] pb-4">
        <div>
          <h1 className="font-display text-2xl font-semibold tracking-tight text-[#11161A]">
            {isAll ? "Visão executiva da operação" : spotlightTenant.nome}
          </h1>
          <p className="mt-1 text-sm text-[#64707D]">
            {isAll
              ? `${store.tenants.length} operações monitoradas · valores de referência marcados como EXEMPLO`
              : `${spotlightTenant.cidade} · ${spotlightTenant.marca} · resposta rápida e aprovação em um toque`}
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-1 rounded-lg border border-[#E2E5E9] bg-white p-1">
          <button
            type="button"
            onClick={() => onSelectTenant("todos")}
            className={`rounded-md px-3 py-1.5 text-sm font-medium transition-colors ${
              isAll ? "bg-[#11161A] text-white" : "text-[#4B5563] hover:text-[#11161A]"
            }`}
          >
            Todos
          </button>
          {store.tenants.map((t) => (
            <button
              key={t.id}
              type="button"
              onClick={() => onSelectTenant(t.id)}
              className={`rounded-md px-3 py-1.5 text-sm font-medium transition-colors ${
                selectedTenantId === t.id ? "bg-[#11161A] text-white" : "text-[#4B5563] hover:text-[#11161A]"
              }`}
            >
              {t.nome.split(" ")[0]}
            </button>
          ))}
        </div>
      </div>

      {/* Hero Row: Gastou / Voltou / Lucro */}
      <section className="grid grid-cols-1 gap-4 md:grid-cols-3">
        <div className="rounded-xl border border-[#E2E5E9] bg-white p-6">
          <p className="text-xs font-medium uppercase tracking-wider text-[#64707D]">Gastou em mídia</p>
          <p className="mt-2 font-display text-3xl font-semibold tracking-tight text-[#11161A] tabular-nums">
            {formatBrl(totals.gastou)}
          </p>
          <p className="mt-2 text-xs text-[#64707D]">
            {totals.conversas} conversas qualificadas · {totals.vendas} vendas atribuídas
          </p>
        </div>

        <div className="rounded-xl border border-[#E2E5E9] bg-white p-6">
          <p className="text-xs font-medium uppercase tracking-wider text-[#64707D]">Voltou em receita</p>
          <p className="mt-2 font-display text-3xl font-semibold tracking-tight text-[#11161A] tabular-nums">
            {formatBrl(totals.voltou)}
          </p>
          <p className="mt-2 text-xs text-[#1D6F4B] tabular-nums">
            Retorno bruto {totals.roas.toFixed(1)}x sobre mídia · EXEMPLO
          </p>
        </div>

        <div className="rounded-xl border border-[#E2E5E9] bg-white p-6">
          <p className="text-xs font-medium uppercase tracking-wider text-[#64707D]">Lucro bruto de mídia</p>
          <p
            className={`mt-2 font-display text-3xl font-semibold tracking-tight tabular-nums ${
              totals.lucro >= 0 ? "text-[#1D6F4B]" : "text-[#9E2A22]"
            }`}
          >
            {formatBrl(totals.lucro)}
          </p>
          <p className="mt-2 text-xs text-[#64707D]">
            {pendingApprovals.length} {pendingApprovals.length === 1 ? "decisão pendente" : "decisões pendentes"} ·{" "}
            {draftAssetsCount} rascunhos de conteúdo
          </p>
        </div>
      </section>

      {/* Main Split: Decisão esperando seu sim + Spotlight criativo */}
      <section className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <div className="space-y-6 lg:col-span-7">
          {/* Primary Approval Card */}
          <div className="rounded-xl border border-[#E2E5E9] bg-white p-6">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 className="font-display text-base font-semibold text-[#11161A]">
                Decisão esperando seu sim
              </h2>
              <span className="text-xs font-medium text-[#64707D]">
                {pendingApprovals.length} pendente{pendingApprovals.length === 1 ? "" : "s"} · falha fechada
              </span>
            </div>

            {primaryApproval ? (
              <div className="mt-4">
                <div className="text-xs text-[#64707D]">
                  #{primaryApproval.numero} · {tenantName(primaryApproval.tenantId)} ·{" "}
                  {APPROVAL_TYPE_LABEL[primaryApproval.tipo] || primaryApproval.tipo} · {primaryApproval.canal} ·{" "}
                  {primaryApproval.origem}
                </div>
                <h3 className="mt-1.5 font-display text-xl font-semibold text-[#11161A]">
                  {primaryApproval.titulo}
                </h3>
                <p className="mt-2 text-sm leading-relaxed text-[#374151]">{primaryApproval.detalhe}</p>
                {primaryApproval.valorBrl !== null && (
                  <p className="mt-3 text-sm font-medium text-[#11161A] tabular-nums">
                    Valor envolvido: {formatBrl(primaryApproval.valorBrl)}
                  </p>
                )}
                <p className="mt-2 border-t border-[#ECEEF1] pt-3 text-xs text-[#64707D]">
                  Recomendação: {primaryApproval.recomendacao}
                </p>

                <div className="mt-5 flex flex-wrap items-center gap-3">
                  <button
                    type="button"
                    disabled={busyId === primaryApproval.id}
                    onClick={() => onDecideApproval(primaryApproval.id, "aprovado")}
                    className="inline-flex items-center gap-2 rounded-lg bg-[#11161A] px-4 py-2 text-sm font-medium text-white hover:bg-[#232B33] disabled:opacity-60"
                  >
                    <Check className="h-4 w-4" />
                    Aprovar #{primaryApproval.numero}
                  </button>
                  <button
                    type="button"
                    disabled={busyId === primaryApproval.id}
                    onClick={() => onDecideApproval(primaryApproval.id, "recusado")}
                    className="inline-flex items-center gap-2 rounded-lg border border-[#D4D8DF] bg-white px-4 py-2 text-sm font-medium text-[#374151] hover:bg-[#F6F7F8] disabled:opacity-60"
                  >
                    <X className="h-4 w-4" />
                    Recusar
                  </button>
                </div>

                {pendingApprovals.length > 1 && (
                  <div className="mt-5 border-t border-[#ECEEF1] pt-4">
                    <p className="text-xs font-medium text-[#64707D]">Outras decisões na fila</p>
                    <div className="mt-2 divide-y divide-[#ECEEF1]">
                      {pendingApprovals.slice(1).map((item) => (
                        <div key={item.id} className="flex flex-wrap items-center justify-between gap-3 py-2.5">
                          <div className="min-w-0 flex-1">
                            <p className="truncate text-sm font-medium text-[#11161A]">
                              #{item.numero} · {item.titulo}
                            </p>
                            <p className="text-xs text-[#64707D]">
                              {tenantName(item.tenantId)} · {APPROVAL_TYPE_LABEL[item.tipo] || item.tipo}
                              {item.valorBrl !== null ? ` · ${formatBrl(item.valorBrl)}` : ""}
                            </p>
                          </div>
                          <div className="flex items-center gap-2">
                            <button
                              type="button"
                              disabled={busyId === item.id}
                              onClick={() => onDecideApproval(item.id, "aprovado")}
                              className="rounded-md border border-[#11161A] px-2.5 py-1 text-xs font-medium text-[#11161A] hover:bg-[#11161A] hover:text-white disabled:opacity-50"
                            >
                              Aprovar
                            </button>
                            <button
                              type="button"
                              disabled={busyId === item.id}
                              onClick={() => onDecideApproval(item.id, "recusado")}
                              className="rounded-md border border-[#D4D8DF] px-2.5 py-1 text-xs font-medium text-[#4B5563] hover:bg-[#F6F7F8] disabled:opacity-50"
                            >
                              Recusar
                            </button>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            ) : (
              <div className="mt-4 flex items-center gap-3 rounded-lg border border-[#DCE8E2] bg-[#F4F9F6] px-4 py-4 text-sm text-[#1D6F4B]">
                <ShieldCheck className="h-5 w-5 shrink-0" />
                <span>Nenhuma decisão pendente. Toda ação de gasto ou publicação continua travada até o próximo pedido.</span>
              </div>
            )}

            {recentDecisions.length > 0 && (
              <div className="mt-5 border-t border-[#ECEEF1] pt-4">
                <p className="text-xs font-medium text-[#64707D]">Últimas decisões registradas</p>
                <div className="mt-2 space-y-1.5">
                  {recentDecisions.map((d) => (
                    <div key={d.id} className="flex flex-wrap items-center justify-between gap-2 text-xs text-[#4B5563]">
                      <span className="truncate">
                        #{d.numero} · {d.titulo}
                      </span>
                      <span className="shrink-0 tabular-nums text-[#64707D]">
                        {d.status === "aprovado" ? "Aprovado" : "Recusado"} · {formatDateTime(d.decididoEm)}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Hot Leads */}
          <div className="rounded-xl border border-[#E2E5E9] bg-white p-6">
            <div className="flex items-center justify-between gap-3">
              <div>
                <h2 className="font-display text-base font-semibold text-[#11161A]">Leads quentes agora</h2>
                <p className="mt-0.5 text-xs text-[#64707D]">
                  Resumo direto para assumir no WhatsApp apenas quando precisa de humano.
                </p>
              </div>
              <button
                type="button"
                onClick={() => onJumpToFront(spotlightTenant.id, "whatsapp")}
                className="inline-flex items-center gap-1 text-xs font-medium text-[#11161A] hover:underline"
              >
                Abrir inbox <ArrowRight className="h-3.5 w-3.5" />
              </button>
            </div>

            <div className="mt-4 divide-y divide-[#ECEEF1]">
              {hotLeads.length === 0 ? (
                <p className="py-4 text-sm text-[#64707D]">Nenhum lead quente ou em risco neste filtro.</p>
              ) : (
                hotLeads.map((lead) => (
                  <div key={lead.id} className="flex flex-wrap items-center justify-between gap-4 py-3.5">
                    <div className="min-w-0 flex-1">
                      <div className="flex flex-wrap items-center gap-2 text-xs">
                        <span className="font-semibold text-[#11161A]">{lead.nome}</span>
                        <span className="text-[#64707D]">
                          {tenantName(lead.tenantId)} · {lead.bairro} · {formatRelativeTime(lead.ultimaMsgClienteEm)}
                        </span>
                        <span
                          className={
                            lead.status === "risco"
                              ? "font-medium text-[#9E2A22]"
                              : "font-medium text-[#1D6F4B]"
                          }
                        >
                          {lead.status === "risco"
                            ? "Risco"
                            : lead.status === "proposta"
                              ? "Proposta"
                              : "Quente"}
                        </span>
                      </div>
                      <p className="mt-1 text-sm text-[#374151]">{lead.resumo}</p>
                      <p className="mt-1 text-xs text-[#64707D] tabular-nums">
                        Estimado {formatBrl(lead.valorEstimadoBrl)} · 1ª resposta em {lead.primeiraRespostaMin} min ·{" "}
                        {lead.assumidoPorHumano ? "Com humano" : "Com agente"}
                      </p>
                    </div>
                    <button
                      type="button"
                      onClick={() => onJumpToLead(lead.tenantId, lead.id)}
                      className="rounded-lg border border-[#D4D8DF] px-3 py-1.5 text-xs font-medium text-[#11161A] hover:bg-[#F6F7F8]"
                    >
                      {lead.assumidoPorHumano ? "Ver conversa" : "Assumir"}
                    </button>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>

        {/* Right Column: Editorial Creative Spotlight & Paused Guardrail */}
        <div className="space-y-6 lg:col-span-5">
          <div className="overflow-hidden rounded-xl border border-[#E2E5E9] bg-white">
            <img
              src={TENANT_IMAGES[spotlightTenant.imagemSlot]}
              alt={TENANT_IMAGE_ALT[spotlightTenant.imagemSlot]}
              className="aspect-[16/10] w-full object-cover"
            />
            <div className="p-5">
              <p className="text-xs text-[#64707D]">
                Destaque visual · {spotlightTenant.nome} · {spotlightTenant.cidade}
              </p>
              <h3 className="mt-1 font-display text-base font-semibold text-[#11161A]">
                {spotlightTenant.marca}
              </h3>
              <p className="mt-1.5 text-sm text-[#4B5563]">
                Ativos editoriais e anúncios partem da foto real e do Cérebro do Cliente — nada genérico entra no ar sem aprovação.
              </p>
              <button
                type="button"
                onClick={() => onJumpToFront(spotlightTenant.id, "social")}
                className="mt-4 inline-flex items-center gap-1.5 text-xs font-medium text-[#11161A] hover:underline"
              >
                Revisar lote de social & criativos <ArrowRight className="h-3.5 w-3.5" />
              </button>
            </div>
          </div>

          <div className="rounded-xl border border-[#E2E5E9] bg-white p-5">
            <div className="flex items-start gap-3">
              <PauseCircle className="mt-0.5 h-5 w-5 shrink-0 text-[#8A5A00]" />
              <div className="min-w-0 flex-1">
                <h3 className="font-display text-sm font-semibold text-[#11161A]">
                  Campanha pausada por segurança
                </h3>
                {pausedDraftCampaign ? (
                  <>
                    <p className="mt-1 text-sm font-medium text-[#374151]">{pausedDraftCampaign.nome}</p>
                    <p className="mt-1 text-xs leading-relaxed text-[#64707D]">
                      {pausedDraftCampaign.canal} · {formatBrl(pausedDraftCampaign.orcamentoDiarioBrl)}/dia sugeridos.{" "}
                      {pausedDraftCampaign.diagnostico}
                    </p>
                    <button
                      type="button"
                      onClick={() => onJumpToFront(pausedDraftCampaign.tenantId, "trafego")}
                      className="mt-3 inline-flex items-center gap-1 text-xs font-medium text-[#11161A] hover:underline"
                    >
                      Inspecionar no módulo de Tráfego <ArrowRight className="h-3.5 w-3.5" />
                    </button>
                  </>
                ) : (
                  <p className="mt-1 text-xs text-[#64707D]">
                    Nenhum rascunho pausado neste cliente. Toda nova campanha criada pela IA nasce pausada e gera pedido de aprovação.
                  </p>
                )}
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Bottom Vigia Status Line (derived live from campaigns) */}
      <footer className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-[#E2E5E9] bg-white px-5 py-3.5 text-xs text-[#4B5563]">
        <span>
          <strong className="font-semibold text-[#11161A]">Vigia de Tráfego:</strong>{" "}
          {pixelAlerts > 0
            ? `${pixelAlerts} campanha ativa com alerta de Pixel/tracking — confira no Cockpit.`
            : `${scopedCampaigns.filter((c) => c.status === "ativa").length} campanhas ativas sem queda de Pixel registrada.`}
        </span>
        <span className="text-[#64707D]">
          {scopedCampaigns.length} campanhas monitoradas · aprovação humana obrigatória para gasto
        </span>
      </footer>
    </div>
  );
}
