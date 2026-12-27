import { useCallback, useEffect, useState } from "react";
import type { AuthSession, BootstrapPayload } from "../shared/types.ts";
import { api, setSessionToken } from "./lib/api.ts";
import { AuthGate } from "./components/AuthGate.tsx";
import { ClientPortal } from "./components/ClientPortal.tsx";
import { InternalCockpit } from "./components/InternalCockpit.tsx";

export default function App() {
  const [authStatus, setAuthStatus] = useState<AuthSession | null>(null);
  const [bootstrap, setBootstrap] = useState<BootstrapPayload | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [toast, setToast] = useState<{ message: string; tone: "ok" | "error" } | null>(null);

  const notify = useCallback((message: string, tone: "ok" | "error" = "ok") => {
    setToast({ message, tone });
    window.setTimeout(() => {
      setToast((curr) => (curr?.message === message ? null : curr));
    }, 3800);
  }, []);

  const loadSessionAndData = useCallback(async () => {
    try {
      const status = await api.authStatus();
      setAuthStatus(status);
      if (status.authenticated) {
        const data = await api.bootstrap();
        setBootstrap(data);
      } else {
        setBootstrap(null);
      }
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Erro ao conectar ao servidor Nyroh.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadSessionAndData();
  }, [loadSessionAndData]);

  function handleLogout() {
    setSessionToken(null);
    setBootstrap(null);
    void loadSessionAndData();
    notify("Sessão encerrada.");
  }

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[#F6F7F8] text-sm text-[#64707D]">
        Carregando Nyroh OS...
      </div>
    );
  }

  if (error || !authStatus) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[#F6F7F8] p-6">
        <div className="max-w-md rounded-xl border border-[#E2E5E9] bg-white p-6 text-center">
          <h1 className="font-display text-lg font-semibold">Falha ao conectar</h1>
          <p className="mt-2 text-sm text-[#64707D]">{error || "Resposta vazia do servidor."}</p>
          <button
            type="button"
            onClick={() => {
              setLoading(true);
              void loadSessionAndData();
            }}
            className="mt-4 rounded-lg bg-[#11161A] px-4 py-2 text-sm font-medium text-white"
          >
            Tentar novamente
          </button>
        </div>
      </div>
    );
  }

  return (
    <>
      {!bootstrap ? (
        <AuthGate auth={authStatus} onAuthenticated={() => void loadSessionAndData()} />
      ) : bootstrap.mode === "client" ? (
        <ClientPortal
          data={bootstrap}
          onBootstrapUpdate={(b) => setBootstrap(b)}
          onLogout={handleLogout}
          onNotify={notify}
        />
      ) : (
        <InternalCockpit
          data={bootstrap}
          onBootstrapUpdate={(b) => setBootstrap(b)}
          onLogout={handleLogout}
          onNotify={notify}
        />
      )}

      {toast && (
        <div
          role="status"
          className={`fixed inset-x-4 bottom-[76px] z-50 md:inset-x-auto md:bottom-5 md:right-5 md:max-w-sm rounded-lg border px-4 py-3 text-sm shadow-lg ${
            toast.tone === "error"
              ? "border-[#F0CBC6] bg-[#FDF3F2] text-[#9E2A22]"
              : "border-[#DCE8E2] bg-white text-[#11161A]"
          }`}
        >
          {toast.message}
        </div>
      )}
    </>
  );
}
