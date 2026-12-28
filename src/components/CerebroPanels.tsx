import { useState } from "react";
import type { InternalBootstrap } from "../../shared/types.ts";
import { api, formatBrlExact, formatDateTime } from "../lib/api.ts";

type Rodar = (chave: string, fn: () => Promise<unknown>, ok: string) => Promise<void>;
interface Props {
  data: InternalBootstrap;
  busy: string | null;
  runAction: Rodar;
  onBootstrapUpdate: (b: InternalBootstrap) => void;
}
const caixa = "rounded-xl border border-[#E2E5E9] bg-white p-5 sm:p-6";
const botao = "rounded-lg border border-[#D4D8DF] px-3 py-2 text-xs font-medium hover:bg-[#F6F7F8] disabled:opacity-50";
const botaoForte = "rounded-lg bg-[#11161A] px-3 py-2 text-xs font-medium text-white disabled:opacity-50";
const campo = "rounded-lg border border-[#D4D8DF] bg-white px-3 py-2 text-xs";

/** Estado dos agentes: o que decidiram e o que travou. */
export function NucleoPanel({ data, busy, runAction, onBootstrapUpdate }: Props) {
  const { nucleo } = data;
  const nome = (id: string | null) => data.tenants.find((t) => t.id === id)?.nome ?? "Nyroh";
  const pode = data.auth.permissions.includes("queue:write");
  return (
    <section className={caixa}>
      <h2 className="font-display text-base font-semibold">Agentes em trabalho</h2>
      <p className="mt-0.5 text-xs text-[#64707D]">
        {nucleo.ligado ? "Núcleo ligado." : "Núcleo desligado: os avisos ficam guardados e saem quando ele voltar."} {nucleo.pendentes > 0 && `${nucleo.pendentes} aviso(s) na fila.`}
      </p>
      {nucleo.parados.length > 0 && (
        <ul className="mt-3 divide-y divide-[#F0CBC6] rounded-lg bg-[#FDF3F2] px-4 text-xs">
          {nucleo.parados.map((p) => (
            <li key={p.id} className="flex flex-wrap items-center justify-between gap-2 py-3">
              <span className="min-w-0 flex-1 break-words"><strong className="text-[#9E2A22]">Parou: {p.tipo}</strong> · {nome(p.tenantId)} · {p.erro}</span>
              {pode && (
                <button type="button" disabled={busy === p.id} className={`${botao} bg-white`} onClick={() => runAction(p.id, async () => onBootstrapUpdate((await api.reenviarEvento(p.id)).bootstrap as InternalBootstrap), "Tentei de novo. Veja se saiu da lista.")}>Tentar de novo</button>
              )}
            </li>
          ))}
        </ul>
      )}
      {nucleo.decisoes.length === 0 ? <p className="mt-3 text-sm text-[#64707D]">Nenhuma decisão registrada ainda. Ela aparece quando algo acontece com um cliente.</p> : (
        <ul className="mt-3 max-h-80 divide-y divide-[#ECEEF1] overflow-y-auto text-xs">
          {nucleo.decisoes.map((d, i) => (
            <li key={`${d.em}-${i}`} className="py-2.5">
              <p><strong>{d.agente}</strong> · {nome(d.tenantId)} · {d.decisao}</p>
              <p className="mt-0.5 text-[#64707D]">{d.motivo} · {formatDateTime(d.em)}</p>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

/** Gasto, acerto e autonomia da IA em cada cliente. */
export function IaPorClientePanel({ data, busy, runAction, onBootstrapUpdate }: Props) {
  const [limites, setLimites] = useState<Record<string, string>>({});
  const thomas = data.auth.user?.role === "thomas";
  if (!data.iaPorCliente.length) return null;
  const mudar = (id: string, corpo: { limiteBrl?: number; autonomia?: "sugerir" | "sozinha" }, ok: string) =>
    runAction(`ia-${id}`, async () => onBootstrapUpdate((await api.ajustarIa(id, corpo)).bootstrap as InternalBootstrap), ok);
  return (
    <section className={caixa}>
      <h2 className="font-display text-base font-semibold">IA no atendimento de cada cliente</h2>
      <p className="mt-0.5 text-xs text-[#64707D]">{data.iaFalta ? `Desligada. ${data.iaFalta}` : `Ligada em ${data.activeModel}. A IA prepara e a equipe envia.`}</p>
      <ul className="mt-3 divide-y divide-[#ECEEF1] text-xs">
        {data.iaPorCliente.map((c) => (
          <li key={c.tenantId} className="space-y-2 py-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <p className="text-sm font-semibold">{data.tenants.find((t) => t.id === c.tenantId)?.nome}</p>
                <p className="mt-0.5 tabular-nums text-[#64707D]">
                  {formatBrlExact(c.gastoBrl)} de {formatBrlExact(c.limiteBrl)} no mês · {c.usadas} usadas, {c.editadas} corrigidas, {c.descartadas} descartadas{c.falhas > 0 && `, ${c.falhas} falhas`}
                </p>
              </div>
              {thomas && (
                <div className="flex flex-wrap items-center gap-2">
                  <label className="text-[#64707D]">Limite R$ <input type="number" min={0} value={limites[c.tenantId] ?? String(c.limiteBrl)} onChange={(e) => setLimites((p) => ({ ...p, [c.tenantId]: e.target.value }))} className={`${campo} ml-1 w-20 tabular-nums`} /></label>
                  <button type="button" disabled={busy === `ia-${c.tenantId}`} className={botao} onClick={() => mudar(c.tenantId, { limiteBrl: Number(limites[c.tenantId] ?? c.limiteBrl) }, "Limite salvo.")}>Salvar limite</button>
                  {c.autonomia === "sozinha" ? (
                    <button type="button" className={botao} onClick={() => mudar(c.tenantId, { autonomia: "sugerir" }, "A IA voltou a só sugerir.")}>Voltar a só sugerir</button>
                  ) : (
                    <button type="button" disabled={!c.liberada} className={botaoForte} onClick={() => mudar(c.tenantId, { autonomia: "sozinha" }, "Liberada para dúvidas simples.")}>Deixar responder sozinha</button>
                  )}
                </div>
              )}
            </div>
            {c.faltam.length > 0 && <p className="text-[#8A5A00]">Para responder sozinha falta: {c.faltam.join("; ")}.</p>}
          </li>
        ))}
      </ul>
    </section>
  );
}

const PROVEDOR: Record<string, string> = { whatsapp: "WhatsApp (ID do número)", meta_ads: "Meta Ads (ID da conta)", google_ads: "Google Ads (ID da conta)" };

export function CanaisPanel({ data, busy, runAction, onBootstrapUpdate }: Props) {
  const [provider, setProvider] = useState("whatsapp");
  const [conta, setConta] = useState("");
  const [tenantId, setTenantId] = useState(data.tenants[0]?.id ?? "");
  const nome = (id: string) => data.tenants.find((t) => t.id === id)?.nome ?? id;
  return (
    <section className={caixa}>
      <h2 className="font-display text-base font-semibold">Contas ligadas aos clientes</h2>
      <p className="mt-0.5 text-xs text-[#64707D]">É isto que diz de quem é cada mensagem e cada gasto. Uma conta pertence a um cliente só.</p>
      {data.canais.length === 0 ? <p className="mt-3 text-sm text-[#64707D]">Nenhuma conta ligada. Sem isso, mensagem recebida fica parada até você dizer de quem é.</p> : (
        <ul className="mt-3 divide-y divide-[#ECEEF1] text-xs">
          {data.canais.map((c) => <li key={c.provider + c.contaExterna} className="flex flex-wrap justify-between gap-2 py-2"><span>{PROVEDOR[c.provider] ?? c.provider}: {c.contaExterna}</span><strong>{nome(c.tenantId)}</strong></li>)}
        </ul>
      )}
      {data.auth.user?.role === "thomas" && (
        <div className="mt-4 flex flex-wrap gap-2">
          <select aria-label="Tipo de conta" value={provider} onChange={(e) => setProvider(e.target.value)} className={campo}>{Object.entries(PROVEDOR).map(([v, r]) => <option key={v} value={v}>{r}</option>)}</select>
          <input aria-label="ID da conta" inputMode="numeric" value={conta} onChange={(e) => setConta(e.target.value.replace(/\D/g, ""))} placeholder="Só os números do ID" className={campo} />
          <select aria-label="Cliente" value={tenantId} onChange={(e) => setTenantId(e.target.value)} className={campo}>{data.tenants.map((t) => <option key={t.id} value={t.id}>{t.nome}</option>)}</select>
          <button type="button" disabled={conta.length < 5 || busy === "canal"} className={botaoForte} onClick={() => runAction("canal", async () => { onBootstrapUpdate((await api.ligarCanal(provider, conta, tenantId)).bootstrap as InternalBootstrap); setConta(""); }, "Conta ligada ao cliente.")}>Ligar conta</button>
        </div>
      )}
    </section>
  );
}

/** O que se repetiu em mais de uma empresa. Thomas escreve o que fazer. */
export function RegrasDeNichoPanel({ data, busy, runAction, onBootstrapUpdate }: Props) {
  const [texto, setTexto] = useState<Record<string, string>>({});
  const thomas = data.auth.user?.role === "thomas";
  const lista = data.regrasDeNicho.filter((r) => r.estado !== "recusada");
  const decidir = (id: string, corpo: { estado: "aprovada"; regra: string } | { estado: "recusada" }) =>
    runAction(id, async () => onBootstrapUpdate((await api.decidirRegra(id, corpo)).bootstrap as InternalBootstrap), corpo.estado === "aprovada" ? "Regra valendo para o nicho." : "Descartada.");
  return (
    <section className={caixa}>
      <h2 className="font-display text-base font-semibold">O que está se repetindo no nicho</h2>
      <p className="mt-0.5 text-xs text-[#64707D]">Aparece quando o mesmo motivo surge 5 vezes em pelo menos 2 empresas. Leva só o motivo, nunca o nome de ninguém.</p>
      {lista.length === 0 && <p className="mt-3 text-sm text-[#64707D]">Nada se repetiu o bastante ainda.</p>}
      <ul className="mt-2 divide-y divide-[#ECEEF1] text-xs">
        {lista.map((r) => (
          <li key={r.id} className="space-y-2 py-3">
            <p className="text-sm"><strong className="capitalize">{r.nicho}</strong> · {r.tipo === "venda" ? "Compram por" : "Perdem por"}: {r.motivo}</p>
            <p className="text-[#64707D]">Prova: {r.prova}</p>
            {r.estado === "aprovada" ? <p className="text-[#1D6F4B]">Regra: {r.regra}</p> : thomas && (
              <div className="flex flex-wrap gap-2">
                <input aria-label="O que fazer" value={texto[r.id] ?? ""} onChange={(e) => setTexto((p) => ({ ...p, [r.id]: e.target.value }))} placeholder="O que fazer quando isso acontecer?" className={`${campo} min-w-0 flex-1 basis-56`} />
                <button type="button" disabled={(texto[r.id] ?? "").trim().length < 10 || busy === r.id} className={botaoForte} onClick={() => decidir(r.id, { estado: "aprovada", regra: texto[r.id]!.trim() })}>Virar regra</button>
                <button type="button" disabled={busy === r.id} className={botao} onClick={() => decidir(r.id, { estado: "recusada" })}>Descartar</button>
              </div>
            )}
          </li>
        ))}
      </ul>
    </section>
  );
}
