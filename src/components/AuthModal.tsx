import { useState, type FormEvent } from "react";
import { Lock, X } from "lucide-react";
import type { AuthSession } from "../../shared/types.ts";
import { api, ApiError } from "../lib/api.ts";

interface AuthModalProps {
  open: boolean;
  auth: AuthSession;
  contextMessage?: string | null;
  onClose: () => void;
  onSuccess: () => void;
}

export function AuthModal({ open, auth, contextMessage, onClose, onSuccess }: AuthModalProps) {
  const [email, setEmail] = useState("thomas@nyroh.local");
  const [password, setPassword] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  if (!open) return null;

  const isSetup = auth.needsSetup && !auth.envPasscodeActive;

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      if (isSetup) {
        await api.setupAuth(email.trim() || "thomas@nyroh.local", password);
      } else {
        await api.loginAuth(password);
      }
      setPassword("");
      onSuccess();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Não foi possível autenticar.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/35 p-4"
      role="dialog"
      aria-modal="true"
      aria-labelledby="auth-modal-title"
    >
      <div className="w-full max-w-md rounded-xl border border-[#E2E5E9] bg-white p-6 shadow-xl">
        <div className="flex items-start justify-between gap-4">
          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-lg border border-[#E2E5E9] bg-[#F6F7F8] text-[#11161A]">
              <Lock className="h-4 w-4" />
            </div>
            <div>
              <h2 id="auth-modal-title" className="font-display text-base font-semibold text-[#11161A]">
                {isSetup ? "Definir acesso do operador" : "Entrar como operador"}
              </h2>
              <p className="text-xs text-[#64707D]">
                {isSetup
                  ? "Primeiro acesso local. A sessão fica apenas na memória desta aba."
                  : auth.envPasscodeActive
                    ? "Use a senha definida em NYROH_ADMIN_PASSCODE."
                    : "Acesso necessário para aprovar, editar cérebros ou rodar IA."}
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Fechar"
            className="rounded-md p-1.5 text-[#64707D] hover:bg-[#F6F7F8] hover:text-[#11161A]"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {contextMessage && (
          <div className="mt-4 rounded-lg border border-[#E6DFC5] bg-[#FBF8EE] px-3 py-2 text-xs text-[#70550D]">
            {contextMessage}
          </div>
        )}

        <form onSubmit={handleSubmit} className="mt-5 space-y-4">
          {isSetup && (
            <div>
              <label htmlFor="op-email" className="block text-xs font-medium text-[#374151]">
                E-mail do operador
              </label>
              <input
                id="op-email"
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="mt-1 w-full rounded-lg border border-[#D4D8DF] bg-white px-3 py-2 text-sm text-[#11161A] focus:border-[#11161A] focus:outline-none"
                placeholder="thomas@nyroh.local"
              />
            </div>
          )}

          <div>
            <label htmlFor="op-password" className="block text-xs font-medium text-[#374151]">
              {isSetup ? "Crie uma senha (mínimo 6 caracteres)" : "Senha do operador"}
            </label>
            <input
              id="op-password"
              type="password"
              required
              minLength={isSetup ? 6 : 1}
              autoFocus
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="mt-1 w-full rounded-lg border border-[#D4D8DF] bg-white px-3 py-2 text-sm text-[#11161A] focus:border-[#11161A] focus:outline-none"
              placeholder="••••••"
            />
          </div>

          {error && (
            <p className="rounded-lg border border-[#F0CBC6] bg-[#FDF3F2] px-3 py-2 text-xs text-[#9E2A22]">
              {error}
            </p>
          )}

          <div className="flex items-center justify-end gap-2 pt-1">
            <button
              type="button"
              onClick={onClose}
              className="rounded-lg border border-[#D4D8DF] px-3.5 py-2 text-sm font-medium text-[#374151] hover:bg-[#F6F7F8]"
            >
              Cancelar
            </button>
            <button
              type="submit"
              disabled={submitting}
              className="rounded-lg bg-[#11161A] px-4 py-2 text-sm font-medium text-white hover:bg-[#232B33] disabled:opacity-60"
            >
              {submitting ? "Validando..." : isSetup ? "Criar acesso" : "Entrar"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
