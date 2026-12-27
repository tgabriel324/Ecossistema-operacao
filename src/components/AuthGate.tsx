import { useState, type FormEvent } from "react";
import { ArrowRight, KeyRound, ShieldCheck } from "lucide-react";
import type { AuthSession } from "../../shared/types.ts";
import { api, ApiError } from "../lib/api.ts";
import { CadastroSegundaEtapa, CodigoSegundaEtapa } from "./SegundaEtapa.tsx";

interface AuthGateProps {
  auth: AuthSession;
  onAuthenticated: () => void;
}

export function AuthGate({ auth, onAuthenticated }: AuthGateProps) {
  const [mode, setMode] = useState<"login" | "setup" | "reset">(auth.needsSetup ? "setup" : "login");
  const [email, setEmail] = useState("");
  const [nome, setNome] = useState("Thomas Gabriel");
  const [password, setPassword] = useState("");
  const [setupCode, setSetupCode] = useState("");
  const [resetToken, setResetToken] = useState("");
  const [resetMsg, setResetMsg] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [desafio, setDesafio] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      if (mode === "setup") {
        await api.setupAuth({ email, nome, password, setupCode: setupCode || undefined });
        onAuthenticated();
      } else if (mode === "login") {
        const r = await api.loginAuth(email, password);
        if (r.desafio) setDesafio(r.desafio);
        else onAuthenticated();
      } else {
        if (!resetToken.trim()) {
          const r = await api.requestPasswordReset(email);
          setResetMsg(r.resetToken ? `${r.message} Código demo: ${r.resetToken}` : r.message);
        } else {
          await api.confirmPasswordReset(resetToken, password);
          setResetMsg("Senha redefinida. Agora faça login.");
          setMode("login");
          setPassword("");
          setResetToken("");
        }
      }
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Erro ao autenticar.");
    } finally {
      setLoading(false);
    }
  }

  async function handleDemoSwitch(targetEmail: string) {
    setError(null);
    setLoading(true);
    try {
      await api.demoSwitch(targetEmail);
      onAuthenticated();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Não foi possível entrar na conta demo.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen bg-[#F6F7F8] text-[#11161A]">
      <div className="border-b border-[#E2E5E9] bg-white">
        <div className="mx-auto flex h-14 max-w-5xl items-center justify-between px-4 sm:px-6">
          <span className="font-display text-lg font-semibold tracking-tight">Nyroh</span>
          <span className="text-xs text-[#64707D]">
            {auth.envMode === "demo"
              ? "AMBIENTE DEMO · Dados marcados como EXEMPLO"
              : "Ambiente de produção"}
          </span>
        </div>
      </div>

      <main className="mx-auto grid max-w-5xl grid-cols-1 gap-8 px-4 py-10 sm:px-6 lg:grid-cols-12 lg:py-16">
        <div className="flex flex-col justify-center lg:col-span-6">
          <div className="inline-flex w-fit items-center gap-2 text-xs font-medium text-[#1D6F4B]">
            <ShieldCheck className="h-4 w-4" />
            Acesso protegido por papel e empresa
          </div>
          <h1 className="mt-3 font-display text-3xl font-semibold tracking-tight text-[#11161A] sm:text-4xl">
            Seus clientes, suas vendas e o que precisa do seu sim.
          </h1>
          <p className="mt-3 text-sm leading-relaxed text-[#4B5563]">
            Cada empresa vê só o que é dela. Nada é gasto, publicado ou enviado sem a sua aprovação.
          </p>

          <div className="mt-6 grid grid-cols-2 gap-3 text-xs">
            <div className="rounded-xl border border-[#E2E5E9] bg-white p-4">
              <p className="font-semibold text-[#11161A]">Operação completa</p>
              <p className="mt-1 font-display text-xl font-semibold tabular-nums text-[#11161A]">R$ 1.000</p>
              <p className="mt-0.5 text-[#64707D]">Por mês · sem fidelidade</p>
            </div>
            <div className="rounded-xl border border-[#E2E5E9] bg-white p-4">
              <p className="font-semibold text-[#11161A]">Oferta de entrada</p>
              <p className="mt-1 font-display text-xl font-semibold tabular-nums text-[#11161A]">R$ 380</p>
              <p className="mt-0.5 text-[#64707D]">Pagamento único · 1 frente</p>
            </div>
          </div>
        </div>

        <div className="space-y-4 lg:col-span-6">
          {(auth.mfaPendente || desafio) && (
            <div className="rounded-2xl border border-[#E2E5E9] bg-white p-6 shadow-sm">
              {desafio ? (
                <CodigoSegundaEtapa desafio={desafio} onEntrou={onAuthenticated} onVoltar={() => setDesafio(null)} />
              ) : (
                <CadastroSegundaEtapa onPronto={onAuthenticated} />
              )}
            </div>
          )}
          <div className={`rounded-2xl border border-[#E2E5E9] bg-white p-6 shadow-sm ${auth.mfaPendente || desafio ? "hidden" : ""}`}>
            <div className="flex items-center gap-2.5">
              <div className="flex h-9 w-9 items-center justify-center rounded-lg border border-[#E2E5E9] bg-[#F6F7F8]">
                <KeyRound className="h-4 w-4 text-[#11161A]" />
              </div>
              <div>
                <h2 className="font-display text-base font-semibold text-[#11161A]">
                  {mode === "setup"
                    ? "Configurar primeiro acesso (Thomas)"
                    : mode === "reset"
                      ? "Recuperar acesso"
                      : "Entrar na sua área"}
                </h2>
                <p className="text-xs text-[#64707D]">
                  A sessão dura 12 horas e termina ao fechar a aba.
                </p>
              </div>
            </div>

            <form onSubmit={handleSubmit} className="mt-5 space-y-3.5">
              {mode === "setup" && (
                <div>
                  <label className="block text-xs font-medium text-[#374151]">Nome</label>
                  <input
                    required
                    value={nome}
                    onChange={(e) => setNome(e.target.value)}
                    className="mt-1 w-full rounded-lg border border-[#D4D8DF] px-3 py-2 text-sm focus:border-[#11161A] focus:outline-none"
                  />
                </div>
              )}

              <div>
                <label className="block text-xs font-medium text-[#374151]">E-mail</label>
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="seu@email.com"
                  className="mt-1 w-full rounded-lg border border-[#D4D8DF] px-3 py-2 text-sm focus:border-[#11161A] focus:outline-none"
                />
              </div>

              {mode === "reset" && resetMsg && (
                <div>
                  <label className="block text-xs font-medium text-[#374151]">Código recebido</label>
                  <input
                    value={resetToken}
                    onChange={(e) => setResetToken(e.target.value)}
                    placeholder="Cole o código de recuperação"
                    className="mt-1 w-full rounded-lg border border-[#D4D8DF] px-3 py-2 font-mono text-xs focus:border-[#11161A] focus:outline-none"
                  />
                </div>
              )}

              {(mode !== "reset" || Boolean(resetToken.trim())) && (
                <div>
                  <label className="block text-xs font-medium text-[#374151]">
                    {mode === "reset" ? "Nova senha" : "Senha"}
                  </label>
                  <input
                    type="password"
                    required
                    minLength={mode === "login" ? 1 : 12}
                    autoComplete={mode === "login" ? "current-password" : "new-password"}
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder={mode === "login" ? "" : "12 caracteres ou mais"}
                    className="mt-1 w-full rounded-lg border border-[#D4D8DF] px-3 py-2 text-sm focus:border-[#11161A] focus:outline-none"
                  />
                </div>
              )}

              {mode === "setup" && auth.envPasscodeActive && (
                <div>
                  <label className="block text-xs font-medium text-[#374151]">
                    Código de proteção (NYROH_ADMIN_PASSCODE)
                  </label>
                  <input
                    type="password"
                    required
                    value={setupCode}
                    onChange={(e) => setSetupCode(e.target.value)}
                    className="mt-1 w-full rounded-lg border border-[#D4D8DF] px-3 py-2 text-sm focus:border-[#11161A] focus:outline-none"
                  />
                </div>
              )}

              {resetMsg && (
                <p className="rounded-lg border border-[#DCE8E2] bg-[#F4F9F6] px-3 py-2 text-xs text-[#1D6F4B]">
                  {resetMsg}
                </p>
              )}

              {error && (
                <p className="rounded-lg border border-[#F0CBC6] bg-[#FDF3F2] px-3 py-2 text-xs text-[#9E2A22]">
                  {error}
                </p>
              )}

              <button
                type="submit"
                disabled={loading}
                className="flex w-full items-center justify-center gap-2 rounded-lg bg-[#11161A] px-4 py-2.5 text-sm font-medium text-white hover:bg-[#232B33] disabled:opacity-60"
              >
                {loading
                  ? "Validando..."
                  : mode === "setup"
                    ? "Criar acesso de Thomas"
                    : mode === "reset"
                      ? resetToken.trim()
                        ? "Salvar nova senha"
                        : "Gerar código de recuperação"
                      : "Entrar"}
                <ArrowRight className="h-4 w-4" />
              </button>
            </form>

            <div className="mt-4 flex items-center justify-between text-xs text-[#64707D]">
              {!auth.needsSetup && (
                <button
                  type="button"
                  onClick={() => {
                    setError(null);
                    setResetMsg(null);
                    setMode(mode === "reset" ? "login" : "reset");
                  }}
                  className="hover:text-[#11161A] hover:underline"
                >
                  {mode === "reset" ? "Voltar ao login" : "Esqueci minha senha"}
                </button>
              )}
              {auth.envMode === "demo" && (
                <span className="ml-auto">Senha demo: <code className="font-mono">nyroh-demo-2026</code></span>
              )}
            </div>
          </div>

          {auth.envMode === "demo" && auth.demoQuickAccounts && auth.demoQuickAccounts.length > 0 && (
            <div className="rounded-2xl border border-[#E2E5E9] bg-white p-5">
              <p className="text-xs font-semibold text-[#11161A]">
                EXEMPLO · Acesso rápido por papel (somente modo demo)
              </p>
              <p className="mt-0.5 text-xs text-[#64707D]">
                Clique em qualquer perfil para testar permissões reais e isolamento entre clientes.
              </p>
              <div className="mt-3 grid grid-cols-1 gap-2 sm:grid-cols-2">
                {auth.demoQuickAccounts.map((acc) => (
                  <button
                    key={acc.email}
                    type="button"
                    disabled={loading}
                    onClick={() => handleDemoSwitch(acc.email)}
                    className="rounded-lg border border-[#E2E5E9] px-3 py-2 text-left text-xs transition-colors hover:border-[#11161A] hover:bg-[#FAFAFB] disabled:opacity-60"
                  >
                    <span className="block font-medium text-[#11161A]">{acc.label}</span>
                    <span className="block text-[11px] text-[#64707D]">{acc.email}</span>
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
