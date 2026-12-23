import { useCallback, useEffect, useState } from "react";
import { Lock, LogOut } from "lucide-react";
import type { BootstrapPayload } from "../shared/types.ts";
import { api, ApiError, setSessionToken } from "./lib/api.ts";
import { AuthModal } from "./components/AuthModal.tsx";
import { OwnerView } from "./components/OwnerView.tsx";
import { CockpitView } from "./components/CockpitView.tsx";
import { FunnelView } from "./components/FunnelView.tsx";
import { FrontsView, type FrontTab } from "./components/FrontsView.tsx";

type ViewId = "dono" | "cockpit" | "funil" | "frentes";

const NAV_ITEMS: Array<{ id: ViewId; label: string }> = [
  { id: "dono", label: "Dono" },
  { id: "cockpit", label: "Cockpit" },
  { id: "funil", label: "Funil" },
  { id: "frentes", label: "Frentes" },
];

export default function App() {
  const [data, setData] = useState<BootstrapPayload | null>(null);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);

  const [view, setView] = useState<ViewId>("dono");
  const [selectedTenantId, setSelectedTenantId] = useState<string>("todos");
  const [frontTab, setFrontTab] = useState<FrontTab>("cerebros");
  const [focusedLeadId, setFocusedLeadId] = useState<string | null>(null);

  const [authOpen, setAuthOpen] = useState(false);
  const [authContextMsg, setAuthContextMsg] = useState<string | null>(null);
  const [busyId, setBusyId] = useState<string | null>(null);
  const [toast, setToast] = useState<{ message: string; tone: "ok" | "error" } | null>(null);

  const notify = useCallback((message: string, tone: "ok" | "error" = "ok") => {
    setToast({ message, tone });
    window.setTimeout(() => {
      setToast((curr) => (curr?.message === message ? null : curr));
    }, 3800);
  }, []);

  const loadBootstrap = useCallback(async () => {
    try {
      const payload = await api.bootstrap();
      setData(payload);
      setLoadError(null);
    } catch (err) {
      setLoadError(err instanceof Error ? err.message : "Erro ao conectar ao servidor Nyroh.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadBootstrap();
  }, [loadBootstrap]);

  function openAuth(message?: string) {
    setAuthContextMsg(message || null);
    setAuthOpen(true);
  }

  function handleLogout() {
    setSessionToken(null);
    void loadBootstrap();
    notify("Sessão encerrada.");
  }

  async function handleDecideApproval(id: string, status: "aprovado" | "recusado") {
    setBusyId(id);
    try {
      const res = await api.decideApproval(id, status);
      setData(res.bootstrap);
      notify(
        status === "aprovado"
          ? "Aprovação registrada e relida no servidor."
          : "Decisão recusada e gravada no histórico."
      );
    } catch (err) {
      if (err instanceof ApiError && err.needsAuth) {
        openAuth("Entre como operador para aprovar ou recusar decisões.");
      } else {
        notify(err instanceof Error ? err.message : "Falha ao registrar decisão.", "error");
      }
    } finally {
      setBusyId(null);
    }
  }

  function handleJumpToLead(tenantId: string, leadId: string) {
    setSelectedTenantId(tenantId);
    setFocusedLeadId(leadId);
    setFrontTab("whatsapp");
    setView("frentes");
  }

  function handleJumpToFront(tenantId: string, front: string) {
    setSelectedTenantId(tenantId);
    setFrontTab(front as FrontTab);
    setView("frentes");
  }

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[#F6F7F8] text-sm text-[#64707D]">
        Carregando Nyroh OS...
      </div>
    );
  }

  if (loadError || !data) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[#F6F7F8] p-6">
        <div className="max-w-md rounded-xl border border-[#E2E5E9] bg-white p-6 text-center">
          <h1 className="font-display text-lg font-semibold text-[#11161A]">Não foi possível carregar o servidor</h1>
          <p className="mt-2 text-sm text-[#64707D]">{loadError || "Resposta vazia do servidor."}</p>
          <button
            type="button"
            onClick={() => {
              setLoading(true);
              void loadBootstrap();
            }}
            className="mt-4 rounded-lg bg-[#11161A] px-4 py-2 text-sm font-medium text-white hover:bg-[#232B33]"
          >
            Tentar novamente
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#F6F7F8] text-[#11161A]">
      {/* 3-zone Top Bar */}
      <header className="sticky top-0 z-30 border-b border-[#E2E5E9] bg-white">
        <div className="mx-auto flex h-14 max-w-[1320px] items-center justify-between gap-4 px-4 sm:px-6">
          <button
            type="button"
            onClick={() => setView("dono")}
            className="font-display text-lg font-semibold tracking-tight text-[#11161A]"
          >
            Nyroh
          </button>

          <nav className="flex items-center gap-1" aria-label="Navegação principal">
            {NAV_ITEMS.map((item) => (
              <button
                key={item.id}
                type="button"
                onClick={() => setView(item.id)}
                className={`whitespace-nowrap rounded-md px-3 py-1.5 text-sm font-medium transition-colors ${
                  view === item.id
                    ? "bg-[#11161A] text-white"
                    : "text-[#4B5563] hover:bg-[#F6F7F8] hover:text-[#11161A]"
                }`}
              >
                {item.label}
              </button>
            ))}
          </nav>

          {data.auth.authenticated ? (
            <button
              type="button"
              onClick={handleLogout}
              className="inline-flex items-center gap-1.5 whitespace-nowrap rounded-lg border border-[#D4D8DF] px-3 py-1.5 text-xs font-medium text-[#11161A] hover:bg-[#F6F7F8]"
            >
              <LogOut className="h-3.5 w-3.5" />
              Sair
            </button>
          ) : (
            <button
              type="button"
              onClick={() => openAuth()}
              className="inline-flex items-center gap-1.5 whitespace-nowrap rounded-lg bg-[#11161A] px-3.5 py-1.5 text-xs font-medium text-white hover:bg-[#232B33]"
            >
              <Lock className="h-3.5 w-3.5" />
              {data.auth.needsSetup && !data.auth.envPasscodeActive ? "Configurar acesso" : "Entrar"}
            </button>
          )}
        </div>
      </header>

      {/* Honest Data Origin Bar */}
      <div className="border-b border-[#E8EAED] bg-[#FAFAFB]">
        <div className="mx-auto flex max-w-[1320px] flex-wrap items-center justify-between gap-2 px-4 py-2 text-xs text-[#64707D] sm:px-6">
          <span>
            <strong className="font-semibold text-[#374151]">EXEMPLO</strong> · Dados locais de demonstração com
            persistência em disco. Aprovações, scripts e cérebros são gravados de verdade no servidor.
          </span>
          <span>
            {data.aiConfigured
              ? "IA server-side ativa"
              : "Para usar botões de IA, configure GEMINI_API_KEY em Secrets"}
          </span>
        </div>
      </div>

      {/* Main Content */}
      <main className="mx-auto max-w-[1320px] px-4 py-6 sm:px-6">
        {view === "dono" && (
          <OwnerView
            data={data}
            selectedTenantId={selectedTenantId}
            onSelectTenant={setSelectedTenantId}
            onDecideApproval={handleDecideApproval}
            onJumpToLead={handleJumpToLead}
            onJumpToFront={handleJumpToFront}
            busyId={busyId}
          />
        )}

        {view === "cockpit" && (
          <CockpitView
            data={data}
            onBootstrapUpdate={setData}
            onRequireAuth={openAuth}
            onNotify={notify}
          />
        )}

        {view === "funil" && (
          <FunnelView
            data={data}
            selectedTenantId={selectedTenantId}
            onSelectTenant={setSelectedTenantId}
          />
        )}

        {view === "frentes" && (
          <FrontsView
            data={data}
            selectedTenantId={selectedTenantId}
            onSelectTenant={setSelectedTenantId}
            activeTab={frontTab}
            onTabChange={setFrontTab}
            focusedLeadId={focusedLeadId}
            onBootstrapUpdate={setData}
            onRequireAuth={openAuth}
            onNotify={notify}
          />
        )}
      </main>

      {/* Toast Notification */}
      {toast && (
        <div
          role="status"
          className={`fixed bottom-5 right-5 z-40 max-w-sm rounded-lg border px-4 py-3 text-sm shadow-lg ${
            toast.tone === "error"
              ? "border-[#F0CBC6] bg-[#FDF3F2] text-[#9E2A22]"
              : "border-[#DCE8E2] bg-white text-[#11161A]"
          }`}
        >
          {toast.message}
        </div>
      )}

      {/* Operator Auth Modal */}
      <AuthModal
        open={authOpen}
        auth={data.auth}
        contextMessage={authContextMsg}
        onClose={() => setAuthOpen(false)}
        onSuccess={() => {
          setAuthOpen(false);
          setAuthContextMsg(null);
          void loadBootstrap();
          notify("Acesso de operador liberado nesta aba.");
        }}
      />
    </div>
  );
}
