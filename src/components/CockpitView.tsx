import { useState } from "react";
import { CheckCircle2, Play, RotateCcw, Sparkles, Terminal } from "lucide-react";
import type { BootstrapPayload, ScriptItem, ScriptTestCase } from "../../shared/types.ts";
import { api, ApiError, formatBrl, formatBrlExact, formatDateTime, formatRelativeTime } from "../lib/api.ts";

interface CockpitViewProps {
  data: BootstrapPayload;
  onBootstrapUpdate: (b: BootstrapPayload) => void;
  onRequireAuth: (message?: string) => void;
  onNotify: (message: string, tone?: "ok" | "error") => void;
}

const EXAMPLE_AUTOCREATE = {
  nome: "checar-horario-comercial",
  frente: "WhatsApp",
  descricao: "Valida se uma hora (0-23) está dentro do horário comercial sem acionar LLM.",
  codigo: `function executar(entrada) {
  const h = Number(entrada.hora);
  if (!Number.isFinite(h) || h < 0 || h > 23) {
    return { ok: false, motivo: "hora invalida" };
  }
  const dentro = h >= 8 && h < 19;
  return { ok: dentro, status: dentro ? "comercial" : "fora_do_horario" };
}`,
  testes: [
    { nome: "Meio-dia comercial", entrada: { hora: 12 }, esperadoOk: true, esperadoCampo: "status", esperadoValor: "comercial" },
    { nome: "22h fora do horário", entrada: { hora: 22 }, esperadoOk: false, esperadoCampo: "status", esperadoValor: "fora_do_horario" },
  ] satisfies ScriptTestCase[],
};

export function CockpitView({ data, onBootstrapUpdate, onRequireAuth, onNotify }: CockpitViewProps) {
  const { store, marginReports } = data;
  const [hoursDraft, setHoursDraft] = useState<Record<string, string>>({});
  const [savingHours, setSavingHours] = useState<string | null>(null);
  const [runningScript, setRunningScript] = useState<string | null>(null);
  const [scriptOutput, setScriptOutput] = useState<{ scriptId: string; output: Record<string, unknown> } | null>(null);
  const [resolvingJob, setResolvingJob] = useState<string | null>(null);

  const [problema, setProblema] = useState(
    "Verificar se um orçamento em reais já ultrapassou a alçada de R$ 2.500 e exigir aprovação humana"
  );
  const [aiCandidate, setAiCandidate] = useState<{
    nome: string;
    frente: string;
    descricao: string;
    codigo: string;
    testes: ScriptTestCase[];
    sandbox?: { passed: boolean; summary: string; results: Array<{ nome: string; ok: boolean; erro?: string }> };
  } | null>(null);
  const [generatingScript, setGeneratingScript] = useState(false);
  const [promotingScript, setPromotingScript] = useState(false);

  const totalLlm = marginReports.reduce((acc, m) => acc + m.custoLlmBrl, 0);
  const totalScript = marginReports.reduce((acc, m) => acc + m.custoScriptBrl, 0);
  const totalExecs = store.scriptsLibrary.reduce((acc, s) => acc + s.execucoes, 0);
  const fireJobs = store.queueJobs.filter((j) => j.status === "pending" && j.fogo);
  const otherJobs = store.queueJobs.filter((j) => j.status === "pending" && !j.fogo);

  async function handleResolveJob(jobId: string) {
    setResolvingJob(jobId);
    try {
      const res = await api.resolveQueueJob(jobId);
      onBootstrapUpdate(res.bootstrap);
      onNotify("Item da fila marcado como concluído.");
    } catch (err) {
      if (err instanceof ApiError && err.needsAuth) onRequireAuth("Entre como operador para resolver itens da fila.");
      else onNotify(err instanceof Error ? err.message : "Erro ao resolver tarefa.", "error");
    } finally {
      setResolvingJob(null);
    }
  }

  async function handleSaveHours(tenantId: string, fallback: number) {
    const raw = hoursDraft[tenantId];
    const parsed = raw !== undefined ? Number(raw.replace(",", ".")) : fallback;
    if (!Number.isFinite(parsed) || parsed < 0 || parsed > 200) {
      onNotify("Informe horas humanas válidas (0 a 200).", "error");
      return;
    }
    setSavingHours(tenantId);
    try {
      const res = await api.updateHours(tenantId, parsed);
      onBootstrapUpdate(res.bootstrap);
      onNotify("Horas atualizadas e margem recalculada no servidor.");
    } catch (err) {
      if (err instanceof ApiError && err.needsAuth) onRequireAuth("Entre como operador para editar horas humanas.");
      else onNotify(err instanceof Error ? err.message : "Erro ao atualizar horas.", "error");
    } finally {
      setSavingHours(null);
    }
  }

  async function handleRunScript(script: ScriptItem) {
    setRunningScript(script.id);
    try {
      const res = await api.runScript(script.id, { tenantId: store.tenants[0]?.id || "alpha-peliculas" });
      onBootstrapUpdate(res.bootstrap);
      setScriptOutput({ scriptId: script.id, output: res.output });
      onNotify(`Script ${script.nome} executado (~0 token).`);
    } catch (err) {
      if (err instanceof ApiError && err.needsAuth) onRequireAuth("Entre como operador para executar scripts.");
      else onNotify(err instanceof Error ? err.message : "Erro ao executar script.", "error");
    } finally {
      setRunningScript(null);
    }
  }

  async function handleRollback(scriptId: string) {
    try {
      const res = await api.rollbackScript(scriptId);
      onBootstrapUpdate(res.bootstrap);
      onNotify("Rollback concluído para a versão anterior.");
    } catch (err) {
      if (err instanceof ApiError && err.needsAuth) onRequireAuth("Entre como operador para fazer rollback.");
      else onNotify(err instanceof Error ? err.message : "Erro no rollback.", "error");
    }
  }

  async function handleGenerateAiScript() {
    setGeneratingScript(true);
    try {
      const res = await api.aiAutocreateScript(problema);
      onBootstrapUpdate(res.bootstrap);
      setAiCandidate({ ...res.candidate, sandbox: res.sandbox });
      onNotify(res.sandbox.passed ? "Candidato gerado e aprovado no sandbox." : "Candidato gerado com falhas no teste.", res.sandbox.passed ? "ok" : "error");
    } catch (err) {
      if (err instanceof ApiError && err.needsAuth) onRequireAuth("Entre como operador para acionar o arquiteto de scripts.");
      else onNotify(err instanceof Error ? err.message : "Erro ao gerar script via Gemini.", "error");
    } finally {
      setGeneratingScript(false);
    }
  }

  async function handlePromote(payload: {
    nome: string;
    frente: string;
    descricao: string;
    codigo: string;
    testes: ScriptTestCase[];
  }) {
    setPromotingScript(true);
    try {
      const res = await api.sandboxPromote(payload);
      onBootstrapUpdate(res.bootstrap);
      setAiCandidate(null);
      onNotify(`Script "${payload.nome}" validado no sandbox e promovido.`);
    } catch (err) {
      if (err instanceof ApiError && err.needsAuth) onRequireAuth("Entre como operador para promover scripts.");
      else onNotify(err instanceof Error ? err.message : "Sandbox reprovou o script.", "error");
    } finally {
      setPromotingScript(false);
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4 border-b border-[#E2E5E9] pb-4">
        <div>
          <h1 className="font-display text-2xl font-semibold tracking-tight text-[#11161A]">
            Cockpit interno Nyroh
          </h1>
          <p className="mt-1 text-sm text-[#64707D]">
            Fogo primeiro, margem real por cliente, biblioteca de scripts (~0 token) e histórico imutável.
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-6 text-xs text-[#4B5563]">
          <div>
            <span className="text-[#64707D]">LLM acumulado:</span>{" "}
            <strong className="font-semibold text-[#11161A] tabular-nums">{formatBrlExact(totalLlm)}</strong>
          </div>
          <div>
            <span className="text-[#64707D]">Scripts ({totalExecs}x):</span>{" "}
            <strong className="font-semibold text-[#1D6F4B] tabular-nums">{formatBrlExact(totalScript)}</strong>
          </div>
          <div>
            <span className="text-[#64707D]">Modelo ativo:</span>{" "}
            <strong className="font-mono text-[#11161A]">
              {data.aiConfigured ? data.activeModel : "GEMINI_API_KEY ausente"}
            </strong>
          </div>
        </div>
      </div>

      {/* Queue: Fogo Primeiro */}
      <section className="rounded-xl border border-[#E2E5E9] bg-white p-6">
        <div className="flex items-center justify-between gap-2">
          <h2 className="font-display text-base font-semibold text-[#11161A]">Fogo primeiro</h2>
          <span className="text-xs text-[#64707D]">
            {fireJobs.length} urgente{fireJobs.length === 1 ? "" : "s"} · {otherJobs.length} na fila normal
          </span>
        </div>

        <div className="mt-4 divide-y divide-[#ECEEF1]">
          {[...fireJobs, ...otherJobs].length === 0 ? (
            <p className="py-4 text-sm text-[#64707D]">Fila zerada. Nenhum incêndio aberto.</p>
          ) : (
            [...fireJobs, ...otherJobs].map((job) => {
              const tenant = store.tenants.find((t) => t.id === job.tenantId);
              return (
                <div key={job.id} className="flex flex-wrap items-center justify-between gap-3 py-3">
                  <div className="min-w-0 flex-1">
                    <div className="flex flex-wrap items-center gap-2 text-xs">
                      <span className={job.fogo ? "font-semibold text-[#9E2A22]" : "font-medium text-[#64707D]"}>
                        {job.fogo ? "Urgente" : job.tipo}
                      </span>
                      <span className="text-[#64707D]">
                        {tenant?.nome || job.tenantId} · Dono: {job.dono} · Prazo: {job.prazo}
                      </span>
                    </div>
                    <p className="mt-1 text-sm text-[#11161A]">{job.titulo}</p>
                  </div>
                  <button
                    type="button"
                    disabled={resolvingJob === job.id}
                    onClick={() => handleResolveJob(job.id)}
                    className="inline-flex items-center gap-1.5 rounded-lg border border-[#D4D8DF] px-3 py-1.5 text-xs font-medium text-[#11161A] hover:bg-[#F6F7F8] disabled:opacity-50"
                  >
                    <CheckCircle2 className="h-3.5 w-3.5" />
                    Resolver
                  </button>
                </div>
              );
            })
          )}
        </div>
      </section>

      {/* Margin Table */}
      <section className="overflow-hidden rounded-xl border border-[#E2E5E9] bg-white">
        <div className="border-b border-[#ECEEF1] px-6 py-4">
          <h2 className="font-display text-base font-semibold text-[#11161A]">Margem real por cliente</h2>
          <p className="mt-0.5 text-xs text-[#64707D]">
            Mensalidade menos LLM, scripts, infra e horas humanas. Edite as horas para recalcular na hora.
          </p>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full min-w-[780px] text-left text-sm">
            <thead>
              <tr className="border-b border-[#ECEEF1] bg-[#FAFAFB] text-xs font-medium text-[#64707D]">
                <th className="px-6 py-3">Cliente</th>
                <th className="px-4 py-3 text-right">Mensalidade</th>
                <th className="px-4 py-3 text-right">LLM</th>
                <th className="px-4 py-3 text-right">Scripts</th>
                <th className="px-4 py-3 text-right">Infra</th>
                <th className="px-4 py-3 text-right">Horas/mês</th>
                <th className="px-4 py-3 text-right">Margem</th>
                <th className="px-6 py-3 text-right">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#ECEEF1]">
              {marginReports.map((m) => (
                <tr key={m.tenantId} className="hover:bg-[#FAFAFB]">
                  <td className="px-6 py-3.5 font-medium text-[#11161A]">{m.nome}</td>
                  <td className="px-4 py-3.5 text-right tabular-nums text-[#374151]">{formatBrl(m.mensalidadeBrl)}</td>
                  <td className="px-4 py-3.5 text-right tabular-nums text-[#374151]">{formatBrlExact(m.custoLlmBrl)}</td>
                  <td className="px-4 py-3.5 text-right tabular-nums text-[#1D6F4B]">{formatBrlExact(m.custoScriptBrl)}</td>
                  <td className="px-4 py-3.5 text-right tabular-nums text-[#374151]">{formatBrl(m.infraBrl)}</td>
                  <td className="px-4 py-3.5 text-right">
                    <div className="inline-flex items-center justify-end gap-1.5">
                      <input
                        type="number"
                        min={0}
                        max={200}
                        step="0.5"
                        aria-label={`Horas humanas de ${m.nome}`}
                        value={hoursDraft[m.tenantId] ?? String(m.horasHumanas)}
                        onChange={(e) => setHoursDraft((prev) => ({ ...prev, [m.tenantId]: e.target.value }))}
                        className="w-16 rounded-md border border-[#D4D8DF] px-2 py-1 text-right text-xs tabular-nums text-[#11161A] focus:border-[#11161A] focus:outline-none"
                      />
                      <button
                        type="button"
                        disabled={savingHours === m.tenantId}
                        onClick={() => handleSaveHours(m.tenantId, m.horasHumanas)}
                        className="rounded-md border border-[#D4D8DF] px-2 py-1 text-xs font-medium text-[#11161A] hover:bg-[#F6F7F8] disabled:opacity-50"
                      >
                        Salvar
                      </button>
                    </div>
                  </td>
                  <td
                    className={`px-4 py-3.5 text-right font-semibold tabular-nums ${
                      m.margemBrl < 0 ? "text-[#9E2A22]" : m.status === "atencao" ? "text-[#8A5A00]" : "text-[#1D6F4B]"
                    }`}
                  >
                    {formatBrl(m.margemBrl)} ({m.margemPct.toFixed(0)}%)
                  </td>
                  <td className="px-6 py-3.5 text-right text-xs font-medium">
                    <span
                      className={
                        m.status === "prejuizo"
                          ? "text-[#9E2A22]"
                          : m.status === "atencao"
                            ? "text-[#8A5A00]"
                            : "text-[#1D6F4B]"
                      }
                    >
                      {m.status === "prejuizo" ? "Prejuízo" : m.status === "atencao" ? "Atenção" : "Saudável"}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {/* Scripts Library & Sandbox Autocriacao */}
      <section className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <div className="rounded-xl border border-[#E2E5E9] bg-white p-6 lg:col-span-7">
          <div className="flex items-center justify-between gap-2">
            <div>
              <h2 className="font-display text-base font-semibold text-[#11161A]">Biblioteca de scripts</h2>
              <p className="mt-0.5 text-xs text-[#64707D]">
                Cada rotina mecânica vira código testado de ~0 token com versionamento e rollback.
              </p>
            </div>
            <Terminal className="h-4 w-4 text-[#64707D]" />
          </div>

          <div className="mt-4 divide-y divide-[#ECEEF1]">
            {store.scriptsLibrary.map((sc) => (
              <div key={sc.id} className="py-3.5">
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div className="min-w-0 flex-1">
                    <div className="flex flex-wrap items-center gap-2 text-xs">
                      <span className="font-mono font-semibold text-[#11161A]">{sc.nome}</span>
                      <span className="text-[#64707D]">
                        v{sc.versao} · {sc.frente} · {sc.origem === "autocriado" ? "Autocriado" : "Nativo"} ·{" "}
                        {sc.execucoes} execuções
                      </span>
                    </div>
                    <p className="mt-1 text-xs text-[#4B5563]">{sc.descricao}</p>
                    <p className="mt-1 text-xs text-[#64707D]">
                      Última: {formatRelativeTime(sc.ultimaExecucaoEm)} · {sc.ultimoResultado || "Aguardando execução"}
                    </p>
                  </div>
                  <div className="flex items-center gap-2">
                    <button
                      type="button"
                      disabled={runningScript === sc.id}
                      onClick={() => handleRunScript(sc)}
                      className="inline-flex items-center gap-1 rounded-lg bg-[#11161A] px-3 py-1.5 text-xs font-medium text-white hover:bg-[#232B33] disabled:opacity-60"
                    >
                      <Play className="h-3 w-3" />
                      {runningScript === sc.id ? "Rodando..." : "Executar"}
                    </button>
                    {sc.versoesAnteriores.length > 0 && (
                      <button
                        type="button"
                        onClick={() => handleRollback(sc.id)}
                        className="inline-flex items-center gap-1 rounded-lg border border-[#D4D8DF] px-2.5 py-1.5 text-xs font-medium text-[#374151] hover:bg-[#F6F7F8]"
                      >
                        <RotateCcw className="h-3 w-3" />
                        Rollback
                      </button>
                    )}
                  </div>
                </div>

                {scriptOutput?.scriptId === sc.id && (
                  <pre className="mt-3 max-h-56 overflow-auto rounded-lg border border-[#E2E5E9] bg-[#F6F7F8] p-3 font-mono text-xs text-[#11161A]">
                    {JSON.stringify(scriptOutput.output, null, 2)}
                  </pre>
                )}
              </div>
            ))}
          </div>
        </div>

        {/* Autocriação em Sandbox */}
        <div className="rounded-xl border border-[#E2E5E9] bg-white p-6 lg:col-span-5">
          <div className="flex items-center gap-2">
            <Sparkles className="h-4 w-4 text-[#11161A]" />
            <h2 className="font-display text-base font-semibold text-[#11161A]">Autocriação em sandbox</h2>
          </div>
          <p className="mt-1 text-xs leading-relaxed text-[#64707D]">
            Quando uma tarefa mecânica repete demais na LLM, o arquiteto escreve um script isolado em{" "}
            <code className="font-mono">node:vm</code>, valida nos testes e só então promove.
          </p>

          <label htmlFor="problema-script" className="mt-4 block text-xs font-medium text-[#374151]">
            Descreva a tarefa repetida
          </label>
          <textarea
            id="problema-script"
            rows={3}
            value={problema}
            onChange={(e) => setProblema(e.target.value)}
            className="mt-1 w-full rounded-lg border border-[#D4D8DF] p-2.5 text-sm text-[#11161A] focus:border-[#11161A] focus:outline-none"
          />

          <div className="mt-3 flex flex-wrap gap-2">
            <button
              type="button"
              disabled={generatingScript}
              onClick={handleGenerateAiScript}
              className="rounded-lg bg-[#11161A] px-3.5 py-2 text-xs font-medium text-white hover:bg-[#232B33] disabled:opacity-60"
            >
              {generatingScript ? "Gerando e testando..." : "Gerar com Gemini"}
            </button>
            <button
              type="button"
              disabled={promotingScript}
              onClick={() => handlePromote(EXAMPLE_AUTOCREATE)}
              className="rounded-lg border border-[#D4D8DF] px-3.5 py-2 text-xs font-medium text-[#374151] hover:bg-[#F6F7F8] disabled:opacity-60"
            >
              Testar e promover exemplo
            </button>
          </div>

          {aiCandidate && (
            <div className="mt-4 rounded-lg border border-[#E2E5E9] bg-[#FAFAFB] p-4">
              <div className="flex items-center justify-between gap-2 text-xs">
                <strong className="font-mono text-[#11161A]">{aiCandidate.nome}</strong>
                <span className={aiCandidate.sandbox?.passed ? "font-medium text-[#1D6F4B]" : "font-medium text-[#9E2A22]"}>
                  {aiCandidate.sandbox?.summary || "Aguardando teste"}
                </span>
              </div>
              <p className="mt-1 text-xs text-[#4B5563]">{aiCandidate.descricao}</p>
              <pre className="mt-2 max-h-40 overflow-auto rounded-md border border-[#E2E5E9] bg-white p-2 font-mono text-[11px] text-[#11161A]">
                {aiCandidate.codigo}
              </pre>
              {aiCandidate.sandbox?.passed && (
                <button
                  type="button"
                  disabled={promotingScript}
                  onClick={() =>
                    handlePromote({
                      nome: aiCandidate.nome,
                      frente: aiCandidate.frente,
                      descricao: aiCandidate.descricao,
                      codigo: aiCandidate.codigo,
                      testes: aiCandidate.testes,
                    })
                  }
                  className="mt-3 rounded-lg bg-[#1D6F4B] px-3 py-1.5 text-xs font-medium text-white hover:bg-[#175B3D] disabled:opacity-60"
                >
                  Promover para biblioteca
                </button>
              )}
            </div>
          )}
        </div>
      </section>

      {/* Immutable History */}
      <section className="overflow-hidden rounded-xl border border-[#E2E5E9] bg-white">
        <div className="border-b border-[#ECEEF1] px-6 py-4">
          <h2 className="font-display text-base font-semibold text-[#11161A]">
            Histórico imutável de aprovações e variáveis
          </h2>
          <p className="mt-0.5 text-xs text-[#64707D]">
            Toda mudança em preço, alçada, cérebro ou horas grava autor, antes, depois e data.
          </p>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full min-w-[700px] text-left text-xs">
            <thead>
              <tr className="border-b border-[#ECEEF1] bg-[#FAFAFB] font-medium text-[#64707D]">
                <th className="px-6 py-2.5">Quando</th>
                <th className="px-4 py-2.5">Chave</th>
                <th className="px-4 py-2.5">Mudança</th>
                <th className="px-4 py-2.5">Autor</th>
                <th className="px-6 py-2.5">Motivo</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#ECEEF1]">
              {store.variablesHistory.slice(0, 12).map((h) => (
                <tr key={h.id}>
                  <td className="whitespace-nowrap px-6 py-2.5 tabular-nums text-[#64707D]">
                    {formatDateTime(h.criadoEm)}
                  </td>
                  <td className="px-4 py-2.5 font-mono text-[#11161A]">{h.chave}</td>
                  <td className="px-4 py-2.5 text-[#374151]">
                    <span className="text-[#64707D]">{h.valorAnterior}</span> → <strong>{h.valorNovo}</strong>
                  </td>
                  <td className="px-4 py-2.5 text-[#4B5563]">{h.autor}</td>
                  <td className="px-6 py-2.5 text-[#4B5563]">{h.motivo}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
