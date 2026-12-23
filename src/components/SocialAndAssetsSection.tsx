import { useState } from "react";
import { Check, CheckCheck, Film, Layers, FileText, MessageSquare, Pencil, Plus, ShieldAlert, ShieldCheck, Sparkles } from "lucide-react";
import type { BootstrapPayload, ContentAsset } from "../../shared/types.ts";
import { api, formatDateTime } from "../lib/api.ts";

interface Props {
  tenantId: string;
  assets: ContentAsset[];
  mode: "client" | "internal";
  canApprove: boolean;
  canWrite: boolean;
  canUseAi?: boolean;
  onBootstrapUpdate: (next: BootstrapPayload) => void;
  onToast: (msg: string) => void;
  onError: (msg: string) => void;
}

const FRENTE_LABELS: Record<ContentAsset["frente"], string> = {
  social: "Rede social",
  site_seo_geo: "Site & GEO",
  reputacao: "Reputação",
  reativacao: "Reativação",
};

const TIPO_LABELS: Record<ContentAsset["tipo"], string> = {
  reels_roteiro: "Roteiro de Reels",
  carrossel: "Carrossel",
  post: "Post estático",
  landing: "Landing page",
  schema_jsonld: "Schema JSON-LD",
  pedido_avaliacao: "Pedido de avaliação",
  reativacao_msg: "Mensagem de reativação",
};

const STATUS_STYLE: Record<ContentAsset["status"], { label: string; cls: string }> = {
  rascunho: { label: "Rascunho (aguarda aprovação)", cls: "bg-[#FFF6E5] text-[#8A5A00] border-[#F2DCAB]" },
  ajuste_pedido: { label: "Ajuste pedido", cls: "bg-[#FDF3F2] text-[#9E2A22] border-[#F0CBC6]" },
  aprovado: { label: "Aprovado", cls: "bg-[#ECF7F1] text-[#1D6F4B] border-[#BFE3CE]" },
  publicado: { label: "Publicado", cls: "bg-[#EEF2F6] text-[#1E3A5F] border-[#CBD5E1]" },
};

function TipoIcon({ tipo }: { tipo: ContentAsset["tipo"] }) {
  if (tipo === "reels_roteiro") return <Film className="h-3.5 w-3.5" />;
  if (tipo === "carrossel") return <Layers className="h-3.5 w-3.5" />;
  if (tipo === "reativacao_msg" || tipo === "pedido_avaliacao") return <MessageSquare className="h-3.5 w-3.5" />;
  return <FileText className="h-3.5 w-3.5" />;
}

export function SocialAndAssetsSection({
  tenantId,
  assets,
  mode,
  canApprove,
  canWrite,
  canUseAi = false,
  onBootstrapUpdate,
  onToast,
  onError,
}: Props) {
  const [filter, setFilter] = useState<"todos" | ContentAsset["frente"]>("social");
  const [comments, setComments] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState<string | null>(null);
  const [showNew, setShowNew] = useState(false);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editForm, setEditForm] = useState({ titulo: "", resumo: "", conteudo: "" });
  const [newForm, setNewForm] = useState<{
    frente: ContentAsset["frente"];
    tipo: ContentAsset["tipo"];
    titulo: string;
    resumo: string;
    conteudo: string;
  }>({
    frente: "social",
    tipo: "post",
    titulo: "",
    resumo: "",
    conteudo: "",
  });

  const filtered = filter === "todos" ? assets : assets.filter((a) => a.frente === filter);
  const draftCount = filtered.filter((a) => a.status === "rascunho" || a.status === "ajuste_pedido").length;

  async function exec(key: string, fn: () => Promise<void>, okMsg: string) {
    setBusy(key);
    try {
      await fn();
      onToast(okMsg);
    } catch (err) {
      onError(err instanceof Error ? err.message : "Erro ao processar peça.");
    } finally {
      setBusy(null);
    }
  }

  function startEdit(asset: ContentAsset) {
    setEditingId(asset.id);
    setEditForm({ titulo: asset.titulo, resumo: asset.resumo, conteudo: asset.conteudo });
  }

  return (
    <div className="space-y-4 rounded-2xl border border-[#E2E5E9] bg-white p-5">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h3 className="font-display text-base font-semibold text-[#11161A]">
            {mode === "client" ? "Posts, criativos e mensagens para sua empresa" : "Central de Social Media, Posts & Criativos"}
          </h3>
          <p className="text-xs text-[#64707D]">
            {mode === "client"
              ? "Veja o texto exato de cada post, roteiro de Reels e carrossel. Nada vai ao ar sem seu sim."
              : "Crie, edite, audite no Guardião e aprove peças em lote (funciona mesmo sem chave Gemini)."}
          </p>
        </div>

        <div className="flex flex-wrap gap-2">
          {canApprove && draftCount > 0 && (
            <button
              type="button"
              disabled={busy === "batch"}
              onClick={() =>
                exec(
                  "batch",
                  async () => {
                    const res = await api.approveAssetsBatch(tenantId, filter === "todos" ? undefined : filter);
                    onBootstrapUpdate(res.bootstrap);
                  },
                  "Lote aprovado com sucesso!"
                )
              }
              className="inline-flex items-center gap-1.5 rounded-lg border border-[#BFE3CE] bg-[#ECF7F1] px-3 py-1.5 text-xs font-medium text-[#1D6F4B] hover:bg-[#DFF2E7]"
            >
              <CheckCheck className="h-3.5 w-3.5" />
              Aprovar lote ({draftCount})
            </button>
          )}
          {canWrite && (
            <button
              type="button"
              onClick={() => setShowNew((v) => !v)}
              className="inline-flex items-center gap-1.5 rounded-lg border border-[#D4D8DF] px-3 py-1.5 text-xs font-medium hover:bg-[#F6F7F8]"
            >
              <Plus className="h-3.5 w-3.5" />
              Nova peça
            </button>
          )}
          {mode === "internal" && canUseAi && (
            <button
              type="button"
              disabled={busy === "ai-social"}
              onClick={() =>
                exec(
                  "ai-social",
                  async () => {
                    const res = await api.aiSocialPack(tenantId);
                    onBootstrapUpdate(res.bootstrap);
                    setFilter("social");
                  },
                  "Lote social gerado pela IA em rascunho!"
                )
              }
              className="inline-flex items-center gap-1.5 rounded-lg bg-[#11161A] px-3 py-1.5 text-xs font-medium text-white hover:bg-[#232B33]"
            >
              <Sparkles className="h-3.5 w-3.5" />
              Gerar lote (IA)
            </button>
          )}
        </div>
      </div>

      {/* Filters */}
      <div className="flex flex-wrap gap-1.5 border-b border-[#ECEEF1] pb-3">
        {(["social", "site_seo_geo", "reativacao", "reputacao", "todos"] as const).map((f) => {
          const count = f === "todos" ? assets.length : assets.filter((a) => a.frente === f).length;
          return (
            <button
              key={f}
              type="button"
              onClick={() => setFilter(f)}
              className={`rounded-md px-3 py-1 text-xs font-medium transition ${
                filter === f ? "bg-[#11161A] text-white" : "bg-[#F4F5F7] text-[#4B5563] hover:bg-[#E7E9ED]"
              }`}
            >
              {f === "todos" ? "Todas" : FRENTE_LABELS[f]} ({count})
            </button>
          );
        })}
      </div>

      {/* New Asset Form (Internal) */}
      {showNew && canWrite && (
        <div className="rounded-xl border border-[#DCE0E6] bg-[#FAFAFB] p-4 space-y-3">
          <p className="text-xs font-semibold text-[#11161A]">Criar nova peça em rascunho (validada pelo Guardião)</p>
          <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
            <select
              value={newForm.frente}
              onChange={(e) => setNewForm((p) => ({ ...p, frente: e.target.value as ContentAsset["frente"] }))}
              className="rounded-lg border border-[#D4D8DF] bg-white px-3 py-1.5 text-xs"
            >
              <option value="social">Rede social</option>
              <option value="site_seo_geo">Site & GEO</option>
              <option value="reativacao">Reativação</option>
              <option value="reputacao">Reputação</option>
            </select>
            <select
              value={newForm.tipo}
              onChange={(e) => setNewForm((p) => ({ ...p, tipo: e.target.value as ContentAsset["tipo"] }))}
              className="rounded-lg border border-[#D4D8DF] bg-white px-3 py-1.5 text-xs"
            >
              <option value="post">Post estático</option>
              <option value="carrossel">Carrossel</option>
              <option value="reels_roteiro">Roteiro de Reels</option>
              <option value="landing">Landing page</option>
              <option value="reativacao_msg">Mensagem de reativação</option>
              <option value="pedido_avaliacao">Pedido de avaliação</option>
            </select>
          </div>
          <input
            value={newForm.titulo}
            onChange={(e) => setNewForm((p) => ({ ...p, titulo: e.target.value }))}
            placeholder="Título da peça (ex: Antes e depois da instalação no Buritis)"
            className="w-full rounded-lg border border-[#D4D8DF] bg-white px-3 py-1.5 text-xs"
          />
          <input
            value={newForm.resumo}
            onChange={(e) => setNewForm((p) => ({ ...p, resumo: e.target.value }))}
            placeholder="Resumo curto (formato, objetivo ou foto sugerida)"
            className="w-full rounded-lg border border-[#D4D8DF] bg-white px-3 py-1.5 text-xs"
          />
          <textarea
            rows={4}
            value={newForm.conteudo}
            onChange={(e) => setNewForm((p) => ({ ...p, conteudo: e.target.value }))}
            placeholder="Legenda completa, slides do carrossel ou roteiro do vídeo..."
            className="w-full rounded-lg border border-[#D4D8DF] bg-white p-2.5 text-xs"
          />
          <div className="flex gap-2">
            <button
              type="button"
              disabled={busy === "create-asset"}
              onClick={() =>
                exec(
                  "create-asset",
                  async () => {
                    const res = await api.createAsset({ tenantId, ...newForm });
                    onBootstrapUpdate(res.bootstrap);
                    setNewForm({ frente: "social", tipo: "post", titulo: "", resumo: "", conteudo: "" });
                    setShowNew(false);
                    setFilter(newForm.frente);
                  },
                  "Nova peça criada em rascunho!"
                )
              }
              className="rounded-lg bg-[#11161A] px-3.5 py-1.5 text-xs font-medium text-white"
            >
              Salvar rascunho
            </button>
            <button
              type="button"
              onClick={() => setShowNew(false)}
              className="rounded-lg border border-[#D4D8DF] px-3 py-1.5 text-xs"
            >
              Cancelar
            </button>
          </div>
        </div>
      )}

      {/* Cards Grid */}
      {filtered.length === 0 ? (
        <p className="rounded-xl border border-dashed border-[#D4D8DF] p-6 text-center text-xs text-[#64707D]">
          Nenhuma peça cadastrada neste filtro ainda.
        </p>
      ) : (
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
          {filtered.map((asset) => {
            const st = STATUS_STYLE[asset.status];
            const isEditing = editingId === asset.id;
            return (
              <div key={asset.id} className="flex flex-col justify-between rounded-xl border border-[#E2E5E9] bg-[#FCFCFD] p-4">
                <div>
                  <div className="flex flex-wrap items-center justify-between gap-2 text-[11px]">
                    <span className="inline-flex items-center gap-1 font-medium text-[#4B5563]">
                      <TipoIcon tipo={asset.tipo} />
                      {TIPO_LABELS[asset.tipo]} · {asset.origem}
                    </span>
                    <span className={`rounded border px-2 py-0.5 font-medium ${st.cls}`}>{st.label}</span>
                  </div>

                  {isEditing ? (
                    <div className="mt-3 space-y-2">
                      <input
                        value={editForm.titulo}
                        onChange={(e) => setEditForm((p) => ({ ...p, titulo: e.target.value }))}
                        className="w-full rounded-lg border border-[#D4D8DF] bg-white px-2.5 py-1.5 text-xs font-medium"
                      />
                      <input
                        value={editForm.resumo}
                        onChange={(e) => setEditForm((p) => ({ ...p, resumo: e.target.value }))}
                        className="w-full rounded-lg border border-[#D4D8DF] bg-white px-2.5 py-1.5 text-xs"
                      />
                      <textarea
                        rows={5}
                        value={editForm.conteudo}
                        onChange={(e) => setEditForm((p) => ({ ...p, conteudo: e.target.value }))}
                        className="w-full rounded-lg border border-[#D4D8DF] bg-white p-2.5 text-xs"
                      />
                      <div className="flex gap-2">
                        <button
                          type="button"
                          disabled={busy === `edit-${asset.id}`}
                          onClick={() =>
                            exec(
                              `edit-${asset.id}`,
                              async () => {
                                const res = await api.updateAsset(asset.id, editForm);
                                onBootstrapUpdate(res.bootstrap);
                                setEditingId(null);
                              },
                              "Peça atualizada e reavaliada pelo Guardião!"
                            )
                          }
                          className="rounded-lg bg-[#11161A] px-3 py-1 text-xs font-medium text-white"
                        >
                          Salvar edição
                        </button>
                        <button
                          type="button"
                          onClick={() => setEditingId(null)}
                          className="rounded-lg border border-[#D4D8DF] px-3 py-1 text-xs"
                        >
                          Cancelar
                        </button>
                      </div>
                    </div>
                  ) : (
                    <>
                      <h4 className="mt-2 font-display text-sm font-semibold text-[#11161A]">{asset.titulo}</h4>
                      <p className="mt-0.5 text-xs text-[#64707D]">{asset.resumo}</p>
                      <div className="mt-3 whitespace-pre-line rounded-lg border border-[#ECEEF1] bg-white p-3 text-xs leading-relaxed text-[#1F2937]">
                        {asset.conteudo}
                      </div>
                    </>
                  )}

                  {/* Guardião QA */}
                  {asset.qaResultado && (
                    <div className="mt-2.5 flex items-start gap-1.5 text-[11px]">
                      {asset.qaResultado.aprovado ? (
                        <span className="inline-flex items-center gap-1 text-[#1D6F4B]">
                          <ShieldCheck className="h-3.5 w-3.5" /> Guardião OK (sem promessas proibidas)
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 text-[#9E2A22]">
                          <ShieldAlert className="h-3.5 w-3.5" /> Guardião alertou: {asset.qaResultado.avisos.join("; ")}
                        </span>
                      )}
                    </div>
                  )}

                  {asset.comentarioCliente && (
                    <p className="mt-2 rounded-md bg-[#F3F4F6] px-2.5 py-1.5 text-[11px] text-[#374151]">
                      <strong>Comentário:</strong> {asset.comentarioCliente}
                    </p>
                  )}
                </div>

                {/* Actions */}
                <div className="mt-3 space-y-2 border-t border-[#ECEEF1] pt-3">
                  <p className="text-[10px] text-[#64707D]">Criado em {formatDateTime(asset.criadoEm)}</p>
                  {canApprove && asset.status !== "publicado" && (
                    <input
                      placeholder="Comentário se pedir ajuste..."
                      value={comments[asset.id] || ""}
                      onChange={(e) => setComments((p) => ({ ...p, [asset.id]: e.target.value }))}
                      className="w-full rounded-lg border border-[#D4D8DF] bg-white px-2.5 py-1.5 text-xs"
                    />
                  )}
                  <div className="flex flex-wrap gap-2">
                    {canApprove && asset.status !== "aprovado" && asset.status !== "publicado" && (
                      <button
                        type="button"
                        disabled={busy === `ok-${asset.id}`}
                        onClick={() =>
                          exec(
                            `ok-${asset.id}`,
                            async () => {
                              const res = await api.reviewAsset(asset.id, "aprovado", comments[asset.id]);
                              onBootstrapUpdate(res.bootstrap);
                            },
                            "Peça aprovada!"
                          )
                        }
                        className="inline-flex items-center gap-1 rounded-lg bg-[#11161A] px-3 py-1.5 text-xs font-medium text-white hover:bg-[#232B33]"
                      >
                        <Check className="h-3.5 w-3.5" /> Aprovar
                      </button>
                    )}
                    {canApprove && asset.status !== "publicado" && (
                      <button
                        type="button"
                        disabled={busy === `adj-${asset.id}`}
                        onClick={() =>
                          exec(
                            `adj-${asset.id}`,
                            async () => {
                              const res = await api.reviewAsset(
                                asset.id,
                                "ajuste_pedido",
                                comments[asset.id] || "Precisa de ajuste antes de publicar"
                              );
                              onBootstrapUpdate(res.bootstrap);
                            },
                            "Ajuste registrado!"
                          )
                        }
                        className="rounded-lg border border-[#D4D8DF] bg-white px-3 py-1.5 text-xs font-medium hover:bg-[#F6F7F8]"
                      >
                        Pedir ajuste
                      </button>
                    )}
                    {canWrite && !isEditing && (
                      <button
                        type="button"
                        onClick={() => startEdit(asset)}
                        className="inline-flex items-center gap-1 rounded-lg border border-[#D4D8DF] bg-white px-3 py-1.5 text-xs hover:bg-[#F6F7F8]"
                      >
                        <Pencil className="h-3 w-3" /> Editar
                      </button>
                    )}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
