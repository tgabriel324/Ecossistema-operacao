import { useMemo, useState } from "react";
import { ChevronRight } from "lucide-react";
import type { BootstrapPayload, FunnelNode } from "../../shared/types.ts";
import { formatBrl } from "../lib/api.ts";

interface FunnelViewProps {
  data: BootstrapPayload;
  selectedTenantId: string;
  onSelectTenant: (id: string) => void;
}

const ZONE_ORDER: FunnelNode["zona"][] = [
  "Descoberta",
  "Interesse",
  "Conversa",
  "Fechamento",
  "Entrega",
  "Retencao",
];

const ZONE_LABEL: Record<FunnelNode["zona"], string> = {
  Descoberta: "Descoberta",
  Interesse: "Interesse",
  Conversa: "Conversa",
  Fechamento: "Fechamento",
  Entrega: "Entrega",
  Retencao: "Retenção",
};

export function FunnelView({ data, selectedTenantId, onSelectTenant }: FunnelViewProps) {
  const { store } = data;
  const activeTenantId =
    selectedTenantId !== "todos" ? selectedTenantId : store.tenants[0]?.id || "alpha-peliculas";

  const nodes = useMemo(
    () =>
      store.funnelNodes
        .filter((n) => n.tenantId === activeTenantId)
        .sort((a, b) => ZONE_ORDER.indexOf(a.zona) - ZONE_ORDER.indexOf(b.zona) || a.ordem - b.ordem),
    [store.funnelNodes, activeTenantId]
  );

  const [selectedNodeId, setSelectedNodeId] = useState<string | null>(null);
  const activeNode = nodes.find((n) => n.id === selectedNodeId) || nodes[0] || null;
  const tenant = store.tenants.find((t) => t.id === activeTenantId);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4 border-b border-[#E2E5E9] pb-4">
        <div>
          <h1 className="font-display text-2xl font-semibold tracking-tight text-[#11161A]">
            Mapa de funil Vektor
          </h1>
          <p className="mt-1 text-sm text-[#64707D]">
            Um nível por vez: Descoberta → Interesse → Conversa → Fechamento → Entrega → Retenção. Clique em qualquer etapa para abrir o subfunil.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-1 rounded-lg border border-[#E2E5E9] bg-white p-1">
          {store.tenants.map((t) => (
            <button
              key={t.id}
              type="button"
              onClick={() => {
                onSelectTenant(t.id);
                setSelectedNodeId(null);
              }}
              className={`rounded-md px-3 py-1.5 text-sm font-medium transition-colors ${
                activeTenantId === t.id ? "bg-[#11161A] text-white" : "text-[#4B5563] hover:text-[#11161A]"
              }`}
            >
              {t.nome.split(" ")[0]}
            </button>
          ))}
        </div>
      </div>

      {/* Horizontal 1-level Funnel Row */}
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6">
        {nodes.map((node, idx) => {
          const conv = node.entrada > 0 ? Math.round((node.saida / node.entrada) * 100) : 0;
          const isSelected = activeNode?.id === node.id;
          return (
            <button
              key={node.id}
              type="button"
              onClick={() => setSelectedNodeId(node.id)}
              className={`group flex flex-col justify-between rounded-xl border p-4 text-left transition-colors ${
                isSelected
                  ? "border-[#11161A] bg-white shadow-sm"
                  : "border-[#E2E5E9] bg-white hover:border-[#B6BEC8]"
              }`}
            >
              <div>
                <div className="flex items-center justify-between text-xs text-[#64707D]">
                  <span>
                    {idx + 1}. {ZONE_LABEL[node.zona]}
                  </span>
                  <ChevronRight className={`h-3.5 w-3.5 ${isSelected ? "text-[#11161A]" : "text-[#9CA3AF]"}`} />
                </div>
                <p className="mt-2 font-display text-sm font-semibold text-[#11161A]">{node.titulo}</p>
              </div>

              <div className="mt-4 space-y-1 border-t border-[#ECEEF1] pt-3 text-xs tabular-nums">
                <div className="flex justify-between">
                  <span className="text-[#64707D]">Taxa</span>
                  <span className="font-semibold text-[#11161A]">{conv}%</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-[#64707D]">Custo</span>
                  <span className="text-[#374151]">{formatBrl(node.custoBrl)}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-[#64707D]">Receita</span>
                  <span className={node.receitaBrl > 0 ? "font-medium text-[#1D6F4B]" : "text-[#64707D]"}>
                    {formatBrl(node.receitaBrl)}
                  </span>
                </div>
                <p className="pt-1 text-[11px] text-[#64707D]">Dono: {node.dono}</p>
              </div>
            </button>
          );
        })}
      </div>

      {/* Subfunnel Drilldown */}
      {activeNode && (
        <section className="grid grid-cols-1 gap-6 rounded-xl border border-[#E2E5E9] bg-white p-6 lg:grid-cols-12">
          <div className="lg:col-span-5">
            <p className="text-xs font-medium uppercase tracking-wider text-[#64707D]">
              Subfunil · {tenant?.nome} · {ZONE_LABEL[activeNode.zona]}
            </p>
            <h2 className="mt-1 font-display text-xl font-semibold text-[#11161A]">{activeNode.titulo}</h2>
            <p className="mt-2 text-sm text-[#4B5563]">
              Volume: <strong className="tabular-nums text-[#11161A]">{activeNode.entrada}</strong> entradas →{" "}
              <strong className="tabular-nums text-[#11161A]">{activeNode.saida}</strong> saídas · Responsável:{" "}
              <strong className="text-[#11161A]">{activeNode.dono}</strong>
            </p>

            <div className="mt-5 border-t border-[#ECEEF1] pt-4">
              <p className="text-xs font-medium text-[#64707D]">Peças conectadas nesta etapa</p>
              <ul className="mt-2 space-y-1.5 text-sm text-[#374151]">
                {activeNode.pecas.map((peca) => (
                  <li key={peca} className="flex items-start gap-2">
                    <span className="mt-2 h-1 w-1 shrink-0 rounded-full bg-[#11161A]" />
                    <span>{peca}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="mt-5 rounded-lg border border-[#E2E5E9] bg-[#FAFAFB] p-3.5 text-xs text-[#374151]">
              <strong className="font-semibold text-[#11161A]">Próximo passo sugerido:</strong>{" "}
              {activeNode.proximoPasso}
            </div>
          </div>

          <div className="lg:col-span-7">
            <h3 className="font-display text-sm font-semibold text-[#11161A]">Etapas internas deste nó</h3>
            <div className="mt-3 divide-y divide-[#ECEEF1] rounded-lg border border-[#ECEEF1]">
              {activeNode.subfunil.map((step) => (
                <div key={step.etapa} className="flex flex-wrap items-center justify-between gap-3 px-4 py-3.5">
                  <div>
                    <p className="text-sm font-medium text-[#11161A]">{step.etapa}</p>
                    <p className="mt-0.5 text-xs text-[#64707D]">{step.nota}</p>
                  </div>
                  <span className="font-mono text-sm font-semibold tabular-nums text-[#11161A]">{step.taxa}</span>
                </div>
              ))}
            </div>
          </div>
        </section>
      )}
    </div>
  );
}
