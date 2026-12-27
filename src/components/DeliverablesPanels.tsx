import { useState, type ChangeEvent } from "react";
import { AlertTriangle, CheckCircle2, Download, Globe, Plus, Star, Upload } from "lucide-react";
import type {
  BootstrapPayload,
  CampaignItem,
  DiagnosisRecord,
  FileItem,
  QuoteItem,
  ReviewItem,
  SitePageItem,
  WorkOrderItem,
} from "../../shared/types.ts";
import { api, formatBrl, formatDateTime } from "../lib/api.ts";

function isSafeHttpUrl(url: string): boolean {
  try {
    const parsed = new URL(url);
    return parsed.protocol === "https:" || parsed.protocol === "http:";
  } catch {
    return false;
  }
}

export function CampaignsPanel({ campaigns }: { campaigns: CampaignItem[] }) {
  return (
    <div className="rounded-2xl border border-[#E2E5E9] bg-white p-5 space-y-3">
      <div>
        <h3 className="font-display text-base font-semibold text-[#11161A]">Campanhas de tráfego (Google & Meta)</h3>
        <p className="text-xs text-[#64707D]">
          Nenhuma verba sobe sem aprovação. Gasto e receita aparecem só quando registrados.
        </p>
      </div>
      {campaigns.length === 0 ? (
        <p className="text-xs text-[#64707D]">Nenhuma campanha registrada ainda.</p>
      ) : (
        <div className="grid grid-cols-1 gap-3 lg:grid-cols-2">
          {campaigns.map((c) => {
            const roas = c.gastoTotalBrl > 0 ? (c.receitaBrl / c.gastoTotalBrl).toFixed(2) : null;
            return (
              <div key={c.id} className="rounded-xl border border-[#E2E5E9] bg-[#FCFCFD] p-4 text-xs space-y-2.5">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="font-medium text-[#64707D]">{c.canal} · {c.origem}</span>
                  <span className={
                    c.status === "ativa"
                      ? "font-semibold text-[#1D6F4B]"
                      : c.status === "pausada"
                      ? "font-semibold text-[#9E2A22]"
                      : "font-semibold text-[#8A5A00]"
                  }>
                    {c.status.replace("_", " ")}
                  </span>
                </div>
                <h4 className="font-display text-sm font-semibold text-[#11161A]">{c.nome}</h4>
                <div className="grid grid-cols-3 gap-2 rounded-lg bg-white border border-[#ECEEF1] p-2.5 tabular-nums">
                  <div>
                    <p className="text-[10px] text-[#64707D]">Verba/dia</p>
                    <p className="font-semibold">{formatBrl(c.orcamentoDiarioBrl)}</p>
                  </div>
                  <div>
                    <p className="text-[10px] text-[#64707D]">Gasto</p>
                    <p className="font-semibold">{formatBrl(c.gastoTotalBrl)}</p>
                  </div>
                  <div>
                    <p className="text-[10px] text-[#64707D]">Receita</p>
                    <p className="font-semibold text-[#1D6F4B]">{formatBrl(c.receitaBrl)}</p>
                  </div>
                  <div>
                    <p className="text-[10px] text-[#64707D]">Conversas qual.</p>
                    <p className="font-semibold">{c.conversasQualificadas}</p>
                  </div>
                  <div>
                    <p className="text-[10px] text-[#64707D]">Vendas</p>
                    <p className="font-semibold">{c.vendas}</p>
                  </div>
                  <div>
                    <p className="text-[10px] text-[#64707D]">CPC / Freq.</p>
                    <p className="font-semibold">{formatBrl(c.cpcBrl)} · {c.frequencia}x</p>
                  </div>
                </div>
                <div className="flex flex-wrap items-center justify-between gap-2 text-[11px]">
                  <span className={c.pixelOk ? "inline-flex items-center gap-1 text-[#1D6F4B]" : "inline-flex items-center gap-1 font-medium text-[#9E2A22]"}>
                    {c.pixelOk ? <CheckCircle2 className="h-3.5 w-3.5" /> : <AlertTriangle className="h-3.5 w-3.5" />}
                    {c.pixelOk ? "Pixel / rastreamento OK" : "Alerta no Pixel"}
                  </span>
                  <span className="text-[#4B5563] tabular-nums">ROAS: {roas ? `${roas}x` : "sem dado"}</span>
                </div>
                <p className="text-[#4B5563]"><strong>Criativo:</strong> {c.criativoPrincipal}</p>
                <p className="text-[#64707D]">{c.diagnostico}</p>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}

export function SitePagesPanel({ pages, acoes }: { pages: SitePageItem[]; acoes?: { busy: string | null; onPedir: (id: string, url: string) => void; onNoAr: (id: string) => void } }) {
  const [urls, setUrls] = useState<Record<string, string>>({});
  return (
    <div className="rounded-2xl border border-[#E2E5E9] bg-white p-5 space-y-3">
      <div>
        <h3 className="font-display text-base font-semibold text-[#11161A]">Site, SEO Local e prontidão para IAs (GEO)</h3>
        <p className="text-xs text-[#64707D]">Acompanhe SSL, estrutura SEO e Schema.org JSON-LD de cada página.</p>
      </div>
      {pages.length === 0 ? (
        <p className="text-xs text-[#64707D]">Nenhuma página cadastrada ainda.</p>
      ) : (
        <div className="divide-y divide-[#ECEEF1] text-xs">
          {pages.map((p) => (
            <div key={p.id} className="flex flex-wrap items-center justify-between gap-3 py-3">
              <div>
                <div className="flex items-center gap-1.5 font-semibold text-[#11161A]">
                  <Globe className="h-3.5 w-3.5 text-[#64707D]" />
                  <span>{p.titulo}</span>
                  <span className="font-normal text-[#64707D]">({p.slug})</span>
                </div>
                <p className="mt-0.5 text-[#64707D]">
                  {isSafeHttpUrl(p.url) ? (
                    <a href={p.url} target="_blank" rel="noopener noreferrer" className="underline hover:text-[#11161A]">
                      {p.url}
                    </a>
                  ) : (
                    p.url
                  )}{" "}
                  · {p.origem} · Última checagem: {formatDateTime(p.ultimaChecagemEm)}
                </p>
              </div>
              <div className="flex flex-wrap gap-2">
                <span className={p.sslOk ? "rounded bg-[#ECF7F1] px-2 py-0.5 text-[#1D6F4B]" : "rounded bg-[#FDF3F2] px-2 py-0.5 text-[#9E2A22]"}>
                  SSL {p.sslOk ? "OK" : "Pendente"}
                </span>
                <span className={p.seoOk ? "rounded bg-[#ECF7F1] px-2 py-0.5 text-[#1D6F4B]" : "rounded bg-[#FFF6E5] px-2 py-0.5 text-[#8A5A00]"}>
                  SEO {p.seoOk ? "OK" : "Pendente"}
                </span>
                <span className={p.geoSchemaOk ? "rounded bg-[#ECF7F1] px-2 py-0.5 text-[#1D6F4B]" : "rounded bg-[#FFF6E5] px-2 py-0.5 text-[#8A5A00]"}>
                  GEO {p.geoSchemaOk ? "OK" : "Pendente"}
                </span>
                <span className="rounded bg-[#F4F5F7] px-2 py-0.5 font-medium text-[#374151]">
                  {{ rascunho: "rascunho", pronta_publicar: "aprovada, falta publicar", no_ar: "no ar" }[p.status]}
                </span>
              </div>
              {acoes && p.status !== "no_ar" && (
                <div className="flex w-full flex-wrap gap-2">
                  {p.status === "rascunho" ? (
                    <>
                      <input
                        aria-label={`Endereço de ${p.titulo}`}
                        value={urls[p.id] ?? (isSafeHttpUrl(p.url) ? p.url : "")}
                        onChange={(e) => setUrls((u) => ({ ...u, [p.id]: e.target.value }))}
                        placeholder="https://endereço onde a página vai ficar"
                        className="min-w-0 flex-1 basis-56 rounded-lg border border-[#D4D8DF] px-3 py-1.5"
                      />
                      <button
                        type="button"
                        disabled={acoes.busy === p.id || !isSafeHttpUrl(urls[p.id] ?? p.url)}
                        onClick={() => acoes.onPedir(p.id, urls[p.id] ?? p.url)}
                        className="rounded-lg border border-[#D4D8DF] px-3 py-1.5 font-medium disabled:opacity-50"
                      >
                        Pedir o sim do cliente
                      </button>
                    </>
                  ) : (
                    <button type="button" disabled={acoes.busy === p.id} onClick={() => acoes.onNoAr(p.id)} className="rounded-lg bg-[#11161A] px-3 py-1.5 font-medium text-white disabled:opacity-50">
                      Conferir se está no ar
                    </button>
                  )}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export function ReviewsPanel({
  tenantId,
  reviews,
  canRequest,
  onBootstrapUpdate,
  onToast,
  onError,
}: {
  tenantId: string;
  reviews: ReviewItem[];
  canRequest: boolean;
  onBootstrapUpdate: (next: BootstrapPayload) => void;
  onToast: (msg: string) => void;
  onError: (msg: string) => void;
}) {
  const [name, setName] = useState("");
  const [busy, setBusy] = useState(false);

  async function request() {
    if (!name.trim()) return;
    setBusy(true);
    try {
      const res = await api.requestReview(tenantId, name.trim());
      onBootstrapUpdate(res.bootstrap);
      setName("");
      onToast("Pedido honesto de avaliação registrado (sem review gating).");
    } catch (err) {
      onError(err instanceof Error ? err.message : "Erro ao registrar pedido.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="rounded-2xl border border-[#E2E5E9] bg-white p-5 space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h3 className="font-display text-base font-semibold text-[#11161A]">Reputação e avaliações ({reviews.length})</h3>
          <p className="text-xs text-[#64707D]">Convite enviado para todo cliente atendido. Nunca filtramos notas.</p>
        </div>
        {canRequest && (
          <div className="flex gap-1.5">
            <input
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="Nome do cliente atendido"
              className="rounded-lg border border-[#D4D8DF] px-2.5 py-1.5 text-xs"
            />
            <button
              type="button"
              disabled={busy || !name.trim()}
              onClick={request}
              className="rounded-lg bg-[#11161A] px-3 py-1.5 text-xs font-medium text-white disabled:opacity-50"
            >
              Pedir avaliação
            </button>
          </div>
        )}
      </div>
      {reviews.length === 0 ? (
        <p className="text-xs text-[#64707D]">Nenhuma avaliação registrada ainda.</p>
      ) : (
        <div className="divide-y divide-[#ECEEF1] text-xs">
          {reviews.map((r) => (
            <div key={r.id} className="flex flex-wrap items-start justify-between gap-2 py-2.5">
              <div>
                <p className="font-semibold text-[#11161A]">
                  {r.clienteNome}{" "}
                  <span className="font-normal text-[#64707D]">· {r.origem} · {formatDateTime(r.criadoEm)}</span>
                </p>
                <p className="mt-0.5 text-[#4B5563]">{r.comentario}</p>
              </div>
              <div className="flex items-center gap-2">
                {r.nota !== null && (
                  <span className="inline-flex items-center gap-0.5 font-semibold text-[#8A5A00]">
                    <Star className="h-3.5 w-3.5 fill-current" /> {r.nota}/5
                  </span>
                )}
                <span className="rounded bg-[#F4F5F7] px-2 py-0.5 text-[#374151]">{r.status.replace("_", " ")}</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export function QuotesAndWorkOrdersPanel({
  tenantId,
  quotes,
  workOrders,
  canWrite,
  onBootstrapUpdate,
  onToast,
  onError,
}: {
  tenantId: string;
  quotes: QuoteItem[];
  workOrders: WorkOrderItem[];
  canWrite: boolean;
  onBootstrapUpdate: (next: BootstrapPayload) => void;
  onToast: (msg: string) => void;
  onError: (msg: string) => void;
}) {
  const [titulo, setTitulo] = useState("");
  const [responsavel, setResponsavel] = useState("");
  const [prazo, setPrazo] = useState("Esta semana");
  const [busy, setBusy] = useState<string | null>(null);

  async function addWo() {
    if (!titulo.trim() || !responsavel.trim()) return;
    setBusy("add-wo");
    try {
      const res = await api.createWorkOrder({ tenantId, titulo, responsavel, prazo });
      onBootstrapUpdate(res.bootstrap);
      setTitulo("");
      setResponsavel("");
      onToast("Ordem de serviço criada!");
    } catch (err) {
      onError(err instanceof Error ? err.message : "Erro ao criar OS.");
    } finally {
      setBusy(null);
    }
  }

  async function setWoStatus(id: string, status: WorkOrderItem["status"]) {
    setBusy(id);
    try {
      const res = await api.updateWorkOrderStatus(id, status);
      onBootstrapUpdate(res.bootstrap);
      onToast("Status da OS atualizado.");
    } catch (err) {
      onError(err instanceof Error ? err.message : "Erro ao atualizar OS.");
    } finally {
      setBusy(null);
    }
  }

  return (
    <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
      <div className="rounded-2xl border border-[#E2E5E9] bg-white p-5 space-y-3">
        <h3 className="font-display text-sm font-semibold text-[#11161A]">Orçamentos enviados ({quotes.length})</h3>
        {quotes.length === 0 ? (
          <p className="text-xs text-[#64707D]">Nenhum orçamento registrado.</p>
        ) : (
          <div className="divide-y divide-[#ECEEF1] text-xs">
            {quotes.map((q) => (
              <div key={q.id} className="flex flex-wrap justify-between gap-2 py-2.5">
                <div>
                  <p className="font-medium text-[#11161A]">{q.descricao}</p>
                  <p className="text-[#64707D]">{q.status} · {q.origem} · {formatDateTime(q.criadoEm)}</p>
                </div>
                <span className="font-semibold tabular-nums text-[#11161A]">{formatBrl(q.valorBrl)}</span>
              </div>
            ))}
          </div>
        )}
      </div>

      <div className="rounded-2xl border border-[#E2E5E9] bg-white p-5 space-y-3">
        <h3 className="font-display text-sm font-semibold text-[#11161A]">Ordens de serviço ({workOrders.length})</h3>
        {canWrite && (
          <div className="grid grid-cols-1 gap-2 sm:grid-cols-3">
            <input
              value={titulo}
              onChange={(e) => setTitulo(e.target.value)}
              placeholder="Nova OS / serviço"
              className="rounded-lg border border-[#D4D8DF] px-2.5 py-1.5 text-xs"
            />
            <input
              value={responsavel}
              onChange={(e) => setResponsavel(e.target.value)}
              placeholder="Responsável"
              className="rounded-lg border border-[#D4D8DF] px-2.5 py-1.5 text-xs"
            />
            <div className="flex gap-1.5">
              <input
                value={prazo}
                onChange={(e) => setPrazo(e.target.value)}
                placeholder="Prazo"
                className="min-w-0 flex-1 rounded-lg border border-[#D4D8DF] px-2.5 py-1.5 text-xs"
              />
              <button
                type="button"
                disabled={busy === "add-wo"}
                onClick={addWo}
                className="inline-flex items-center rounded-lg bg-[#11161A] px-2.5 py-1.5 text-xs text-white"
              >
                <Plus className="h-3.5 w-3.5" />
              </button>
            </div>
          </div>
        )}
        {workOrders.length === 0 ? (
          <p className="text-xs text-[#64707D]">Nenhuma ordem de serviço cadastrada.</p>
        ) : (
          <div className="divide-y divide-[#ECEEF1] text-xs">
            {workOrders.map((wo) => (
              <div key={wo.id} className="flex flex-wrap items-center justify-between gap-2 py-2.5">
                <div>
                  <p className="font-medium text-[#11161A]">{wo.titulo}</p>
                  <p className="text-[#64707D]">{wo.responsavel} · Prazo: {wo.prazo}</p>
                </div>
                {canWrite ? (
                  <select
                    disabled={busy === wo.id}
                    value={wo.status}
                    onChange={(e) => setWoStatus(wo.id, e.target.value as WorkOrderItem["status"])}
                    className="rounded border border-[#D4D8DF] bg-white px-2 py-1 text-[11px]"
                  >
                    <option value="aberta">aberta</option>
                    <option value="em_andamento">em andamento</option>
                    <option value="concluida">concluída</option>
                    <option value="cancelada">cancelada</option>
                  </select>
                ) : (
                  <span className="rounded bg-[#F4F5F7] px-2 py-0.5 text-[11px]">{wo.status.replace("_", " ")}</span>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export function DiagnosesPanel({ diagnoses }: { diagnoses: DiagnosisRecord[] }) {
  return (
    <div className="rounded-2xl border border-[#E2E5E9] bg-white p-5 space-y-3">
      <h3 className="font-display text-base font-semibold text-[#11161A]">Diagnósticos e roadmap priorizado ({diagnoses.length})</h3>
      {diagnoses.length === 0 ? (
        <p className="text-xs text-[#64707D]">Nenhum diagnóstico registrado ainda.</p>
      ) : (
        <div className="space-y-4">
          {diagnoses.map((d) => (
            <div key={d.id} className="rounded-xl border border-[#ECEEF1] bg-[#FCFCFD] p-4 text-xs space-y-2">
              <div className="flex flex-wrap justify-between gap-2 text-[#64707D]">
                <span className="font-semibold text-[#11161A]">{d.url}</span>
                <span>{d.origem} · {formatDateTime(d.criadoEm)}</span>
              </div>
              {d.analiseIa && <p className="text-[#374151]">{d.analiseIa}</p>}
              {d.roadmap.length > 0 && (
                <div className="space-y-1.5 border-t border-[#ECEEF1] pt-2">
                  {d.roadmap.map((r, i) => (
                    <div key={`${d.id}-${i}`} className="flex flex-wrap items-start justify-between gap-2">
                      <span>
                        <strong className={r.prioridade === "alta" ? "text-[#9E2A22]" : "text-[#8A5A00]"}>
                          [{r.prioridade}]
                        </strong>{" "}
                        {r.acao}: <span className="text-[#64707D]">{r.impacto}</span>
                      </span>
                      <span className="text-[#64707D]">{r.frente}</span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export function FileUploadAndListPanel({
  tenantId,
  files,
  canUpload,
  defaultCategoria = "foto_real",
  title = "Arquivos, fotos reais e logo",
  onBootstrapUpdate,
  onToast,
  onError,
}: {
  tenantId: string;
  files: FileItem[];
  canUpload: boolean;
  defaultCategoria?: FileItem["categoria"];
  title?: string;
  onBootstrapUpdate: (next: BootstrapPayload) => void;
  onToast: (msg: string) => void;
  onError: (msg: string) => void;
}) {
  const [categoria, setCategoria] = useState<FileItem["categoria"]>(defaultCategoria);
  const [titulo, setTitulo] = useState("");
  const [resumo, setResumo] = useState("");
  const [busy, setBusy] = useState(false);

  async function handleFileChange(e: ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    if (file.size > 4 * 1024 * 1024) {
      onError("Arquivo excede o limite de 4 MB.");
      e.target.value = "";
      return;
    }
    setBusy(true);
    try {
      const base64Data = await new Promise<string>((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(String(reader.result || ""));
        reader.onerror = () => reject(new Error("Erro ao ler arquivo selecionado."));
        reader.readAsDataURL(file);
      });
      const res = await api.uploadFile({
        tenantId,
        categoria,
        titulo: titulo.trim() || file.name,
        resumo: resumo.trim() || file.name,
        fileName: file.name,
        mimeType: file.type || "application/octet-stream",
        base64Data,
      });
      onBootstrapUpdate(res.bootstrap);
      setTitulo("");
      setResumo("");
      onToast("Arquivo enviado e salvo com validação de segurança!");
    } catch (err) {
      onError(err instanceof Error ? err.message : "Erro ao enviar arquivo.");
    } finally {
      setBusy(false);
      e.target.value = "";
    }
  }

  async function handleDownload(f: FileItem) {
    try {
      await api.downloadFile(f.id, f.originalName || `${f.titulo}.bin`);
    } catch (err) {
      onError(err instanceof Error ? err.message : "Erro ao baixar arquivo.");
    }
  }

  return (
    <div className="rounded-2xl border border-[#E2E5E9] bg-white p-5 space-y-4">
      <div>
        <h3 className="font-display text-base font-semibold text-[#11161A]">{title}</h3>
        <p className="text-xs text-[#64707D]">
          Aceita PNG, JPG, WEBP, PDF ou TXT (até 4 MB), isolado por empresa com download autenticado.
        </p>
      </div>

      {canUpload && (
        <div className="grid grid-cols-1 gap-2 rounded-xl border border-[#ECEEF1] bg-[#FAFAFB] p-3.5 sm:grid-cols-12">
          <select
            value={categoria}
            onChange={(e) => setCategoria(e.target.value as FileItem["categoria"])}
            className="rounded-lg border border-[#D4D8DF] bg-white px-2.5 py-1.5 text-xs sm:col-span-3"
          >
            <option value="logo">Logo</option>
            <option value="foto_real">Foto real</option>
            <option value="criativo">Criativo</option>
            <option value="contrato">Contrato</option>
            <option value="comprovante">Comprovante</option>
            <option value="relatorio">Relatório</option>
            <option value="diagnostico">Diagnóstico</option>
          </select>
          <input
            value={titulo}
            onChange={(e) => setTitulo(e.target.value)}
            placeholder="Título (opcional)"
            className="rounded-lg border border-[#D4D8DF] bg-white px-2.5 py-1.5 text-xs sm:col-span-4"
          />
          <input
            value={resumo}
            onChange={(e) => setResumo(e.target.value)}
            placeholder="Descrição curta"
            className="rounded-lg border border-[#D4D8DF] bg-white px-2.5 py-1.5 text-xs sm:col-span-3"
          />
          <label className="inline-flex cursor-pointer items-center justify-center gap-1.5 rounded-lg bg-[#11161A] px-3 py-1.5 text-xs font-medium text-white hover:bg-[#232B33] sm:col-span-2">
            <Upload className="h-3.5 w-3.5" />
            {busy ? "Enviando..." : "Enviar"}
            <input
              type="file"
              disabled={busy}
              accept=".png,.jpg,.jpeg,.webp,.pdf,.txt"
              onChange={handleFileChange}
              className="hidden"
            />
          </label>
        </div>
      )}

      <div className="divide-y divide-[#ECEEF1] text-sm">
        {files.length === 0 ? (
          <p className="py-3 text-xs text-[#64707D]">Nenhum arquivo registrado ainda.</p>
        ) : (
          files.map((f) => (
            <div key={f.id} className="flex flex-wrap items-center justify-between gap-3 py-3">
              <div>
                <p className="font-medium text-[#11161A]">
                  {f.titulo}{" "}
                  <span className="ml-1 rounded bg-[#F4F5F7] px-1.5 py-0.5 text-[10px] font-medium text-[#4B5563]">
                    {f.categoria.replace("_", " ")}
                  </span>
                </p>
                <p className="text-xs text-[#64707D]">
                  {f.resumo} · {f.tamanhoLabel} · {f.origem} · {formatDateTime(f.criadoEm)}
                  {f.uploadedBy ? ` · por ${f.uploadedBy}` : ""}
                </p>
              </div>
              {f.hasBinary ? (
                <button
                  type="button"
                  onClick={() => handleDownload(f)}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-[#D4D8DF] px-3 py-1.5 text-xs font-medium hover:bg-[#F6F7F8]"
                >
                  <Download className="h-3.5 w-3.5" /> Baixar
                </button>
              ) : (
                <span className="text-[11px] text-[#64707D]">Registro {f.origem}</span>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
}
