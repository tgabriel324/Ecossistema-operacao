import { useEffect, useState, type FormEvent } from "react";
import { api, ApiError } from "../lib/api.ts";

const campo = "mt-1 w-full rounded-lg border border-[#C5CBD3] px-3 py-3 text-center font-mono text-lg tracking-[0.3em] focus:border-[#11161A] focus:outline-none focus:ring-2 focus:ring-[#11161A]/20";
const botao = "w-full rounded-lg bg-[#11161A] px-4 py-3 text-sm font-medium text-white hover:bg-[#232B33] disabled:opacity-60";

/** Cadastro da segunda etapa: ler o QR, confirmar um código e guardar as reservas. */
export function CadastroSegundaEtapa({ onPronto }: { onPronto: () => void }) {
  const [dados, setDados] = useState<{ segredo: string; qr: string } | null>(null);
  const [codigo, setCodigo] = useState("");
  const [reservas, setReservas] = useState<string[] | null>(null);
  const [erro, setErro] = useState<string | null>(null);
  const [ocupado, setOcupado] = useState(false);

  useEffect(() => {
    api.mfaIniciar().then(setDados).catch((e: unknown) => setErro(e instanceof ApiError ? e.message : "Não foi possível iniciar."));
  }, []);

  async function confirmar(e: FormEvent) {
    e.preventDefault();
    setErro(null);
    setOcupado(true);
    try {
      setReservas(await api.mfaConfirmar(codigo));
    } catch (err) {
      setErro(err instanceof ApiError ? err.message : "Não foi possível confirmar.");
    } finally {
      setOcupado(false);
    }
  }

  if (reservas) {
    return (
      <div className="space-y-4">
        <h2 className="font-display text-lg font-semibold">Guarde estes códigos</h2>
        <p className="text-sm text-[#4B5563]">Cada um entra no lugar do celular uma única vez. Eles não aparecem de novo.</p>
        <ul className="grid grid-cols-2 gap-2 rounded-lg border border-[#E2E5E9] bg-[#F6F7F8] p-4 font-mono text-sm">
          {reservas.map((r) => <li key={r}>{r}</li>)}
        </ul>
        <button type="button" onClick={onPronto} className={botao}>Já guardei, entrar</button>
      </div>
    );
  }
  return (
    <form onSubmit={confirmar} className="space-y-4">
      <h2 className="font-display text-lg font-semibold">Proteja seu acesso</h2>
      <p className="text-sm text-[#4B5563]">Abra o Google Authenticator (ou outro parecido) no celular e leia o código abaixo.</p>
      {dados && (
        <>
          <img src={dados.qr} alt="Código QR para o aplicativo autenticador" width={220} height={220} className="mx-auto rounded-lg border border-[#E2E5E9]" />
          <p className="break-all text-center text-xs text-[#5A6572]">Sem câmera? Digite no aplicativo: <span className="font-mono text-[#11161A]">{dados.segredo}</span></p>
        </>
      )}
      <label className="block text-sm font-medium">
        Código de 6 números
        <input value={codigo} onChange={(e) => setCodigo(e.target.value)} inputMode="numeric" autoComplete="one-time-code" maxLength={7} required className={campo} />
      </label>
      {erro && <p role="alert" className="text-sm text-[#9E2A22]">{erro}</p>}
      <button type="submit" disabled={ocupado || !dados} className={botao}>Ativar segunda etapa</button>
    </form>
  );
}

export function CodigoSegundaEtapa({ desafio, onEntrou, onVoltar }: { desafio: string; onEntrou: () => void; onVoltar: () => void }) {
  const [codigo, setCodigo] = useState("");
  const [erro, setErro] = useState<string | null>(null);
  const [ocupado, setOcupado] = useState(false);
  async function enviar(e: FormEvent) {
    e.preventDefault();
    setErro(null);
    setOcupado(true);
    try {
      await api.mfaEntrar(desafio, codigo);
      onEntrou();
    } catch (err) {
      setErro(err instanceof ApiError ? err.message : "Não foi possível entrar.");
      setOcupado(false);
    }
  }
  return (
    <form onSubmit={enviar} className="space-y-4">
      <h2 className="font-display text-lg font-semibold">Digite o código do celular</h2>
      <label className="block text-sm font-medium">
        6 números do aplicativo, ou um código de reserva
        <input autoFocus value={codigo} onChange={(e) => setCodigo(e.target.value)} autoComplete="one-time-code" maxLength={12} required className={campo} />
      </label>
      {erro && <p role="alert" className="text-sm text-[#9E2A22]">{erro}</p>}
      <button type="submit" disabled={ocupado} className={botao}>Entrar</button>
      <button type="button" onClick={onVoltar} className="w-full py-2 text-sm text-[#5A6572] hover:underline">Voltar</button>
    </form>
  );
}
