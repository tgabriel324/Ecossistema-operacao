import { useState } from "react";
import { Sparkles } from "lucide-react";
import type { LeadItem, RelatorioMensal } from "../../shared/types.ts";
import { formatBrl } from "../lib/api.ts";

const TEMPERATURA = { frio: "Frio", morno: "Morno", quente: "Quente", risco: "Atenção" } as const;

/** Texto preparado pela IA. Nada sai daqui sem alguém apertar enviar. */
export function SugestaoCard({ lead, iaLigada, ocupado, onPedir, onUsar, onDescartar }: {
  lead: LeadItem;
  iaLigada: boolean;
  ocupado: boolean;
  onPedir: () => void;
  onUsar: (texto: string, id: string) => void;
  onDescartar: (id: string) => void;
}) {
  const s = lead.sugestao;
  if (lead.optOut) return <p className="rounded-xl bg-[#FDF3F2] p-3.5 text-sm text-[#9E2A22]">Esta pessoa pediu para não receber mais mensagens.</p>;
  if (!iaLigada && !s) return null;
  if (!s || s.estado === "falhou") {
    return (
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-[#E2E5E9] bg-[#FAFAFB] p-3.5">
        <p className="min-w-0 flex-1 text-sm text-[#4B5563]">{s ? `Sem sugestão desta vez. ${s.motivo}` : "Quer ajuda com a próxima resposta?"}</p>
        {iaLigada && (
          <button type="button" disabled={ocupado} onClick={onPedir} className="inline-flex items-center gap-1.5 rounded-lg border border-[#D4D8DF] bg-white px-3.5 py-2 text-xs font-medium hover:bg-[#F6F7F8] disabled:opacity-60">
            <Sparkles className="h-3.5 w-3.5" /> {ocupado ? "Preparando..." : "Preparar resposta"}
          </button>
        )}
      </div>
    );
  }
  return (
    <div className="space-y-3 rounded-xl border border-[#D4E2DB] bg-[#F7FAF8] p-4">
      <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
        <span className="inline-flex items-center gap-1.5 font-semibold text-[#1D6F4B]"><Sparkles className="h-3.5 w-3.5" /> Resposta sugerida</span>
        <span className={s.temperatura === "risco" ? "font-semibold text-[#9E2A22]" : "text-[#64707D]"}>{TEMPERATURA[s.temperatura]}</span>
      </div>
      <p className="whitespace-pre-wrap text-sm">{s.resposta}</p>
      <p className="text-xs text-[#64707D]">{s.motivo}</p>
      {(s.precisaHumano || s.avisos.length > 0) && (
        <div className="rounded-lg bg-[#FFF6E5] p-3 text-xs text-[#8A5A00]">
          <strong>Leia com calma antes de usar.</strong>
          {s.avisos.map((a) => <p key={a} className="mt-0.5">{a}</p>)}
        </div>
      )}
      <div className="flex flex-wrap gap-2">
        <button type="button" onClick={() => onUsar(s.resposta, s.id)} className="rounded-lg bg-[#11161A] px-3.5 py-2 text-xs font-medium text-white hover:bg-[#232B33]">Pôr na resposta</button>
        <button type="button" disabled={ocupado} onClick={() => onDescartar(s.id)} className="rounded-lg border border-[#D4D8DF] bg-white px-3.5 py-2 text-xs font-medium hover:bg-[#F6F7F8]">Descartar</button>
      </div>
    </div>
  );
}

export function nomeDoMes(competencia: string): string {
  const [a, m] = competencia.split("-").map(Number);
  return new Date(a!, m! - 1, 1).toLocaleDateString("pt-BR", { month: "long", year: "numeric" });
}

export function CartoesDoMes({ mes }: { mes: RelatorioMensal }) {
  const itens = [
    ["Contatos", String(mes.contatos), mes.respostaMediaMin === null ? "sem tempo de resposta medido" : `primeira resposta em ${mes.respostaMediaMin.toLocaleString("pt-BR")} min`],
    ["Orçamentos", String(mes.orcamentos), formatBrl(mes.valorOrcadoBrl)],
    ["Vendas", String(mes.vendas), mes.perdas === 1 ? "1 perdida" : `${mes.perdas} perdidas`],
    ["Valor vendido", formatBrl(mes.valorVendidoBrl), mes.gastoAnunciosBrl === null ? "anúncios ainda não ligados" : `${formatBrl(mes.gastoAnunciosBrl)} em anúncios`],
  ];
  return (
    <div className="grid grid-cols-2 gap-3 sm:gap-4 lg:grid-cols-4">
      {itens.map(([rotulo, valor, apoio], i) => (
        <div key={rotulo} className="rounded-2xl border border-[#E2E5E9] bg-white p-4 sm:p-5">
          <p className="text-xs font-medium text-[#64707D]">{rotulo}</p>
          <p className={`mt-1.5 font-display text-2xl font-semibold tabular-nums sm:text-3xl ${i === 3 ? "text-[#1D6F4B]" : ""}`}>{valor}</p>
          <p className="mt-1 text-xs text-[#64707D]">{apoio}</p>
        </div>
      ))}
    </div>
  );
}

const plural = (n: number, s: string) => `${n} ${s}${n === 1 ? "" : "s"}`;
const diferenca = (agora: number, antes: number) => {
  if (agora === antes) return "igual ao mês anterior";
  if (!antes) return "mês anterior sem registro";
  const p = Math.round(((agora - antes) / antes) * 100);
  return p > 0 ? `${p}% acima do mês anterior` : `${-p}% abaixo do mês anterior`;
};

/** O mês corrente e os que já fecharam. A comparação só aparece entre meses fechados. */
export function RelatorioDoMes({ atual, fechados }: { atual: RelatorioMensal; fechados: RelatorioMensal[] }) {
  const [qual, setQual] = useState(atual.competencia);
  const lista = [atual, ...fechados.filter((f) => f.competencia !== atual.competencia)];
  const i = Math.max(0, lista.findIndex((r) => r.competencia === qual));
  const r = lista[i]!;
  const antes = i > 0 ? lista[i + 1] : undefined;
  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="font-display text-xl font-semibold first-letter:uppercase">{nomeDoMes(r.competencia)}</h2>
          <p className="text-xs text-[#64707D]">
            {i === 0 ? "Mês em andamento. Fecha sozinho no dia 1º." : antes ? `Valor vendido: ${diferenca(r.valorVendidoBrl, antes.valorVendidoBrl)}. Contatos: ${diferenca(r.contatos, antes.contatos)}.` : "Mês fechado. Ainda não há um mês anterior para comparar."}
          </p>
        </div>
        {lista.length > 1 && (
          <label className="text-xs text-[#64707D]">
            Ver mês{" "}
            <select value={r.competencia} onChange={(e) => setQual(e.target.value)} className="ml-1 rounded-lg border border-[#D4D8DF] bg-white px-3 py-2 text-sm text-[#11161A]">
              {lista.map((x) => <option key={x.competencia} value={x.competencia}>{nomeDoMes(x.competencia)}</option>)}
            </select>
          </label>
        )}
      </div>
      <CartoesDoMes mes={r} />
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-12">
        <div className="rounded-2xl border border-[#E2E5E9] bg-white p-5 lg:col-span-7">
          <h3 className="font-display text-sm font-semibold">De onde vieram</h3>
          {r.origens.length === 0 ? <p className="mt-2 text-sm text-[#64707D]">Nenhum contato registrado neste mês.</p> : (
            <ul className="mt-2 divide-y divide-[#ECEEF1] text-sm">
              {r.origens.map((o) => (
                <li key={o.origem} className="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-0.5 py-2.5">
                  <span className="min-w-0 break-words font-medium">{o.origem}</span>
                  <span className="text-xs tabular-nums text-[#4B5563]">
                    {plural(o.contatos, "contato")} · {plural(o.vendas, "venda")} · {formatBrl(o.valorBrl)}{o.gastoBrl !== null && ` · gastou ${formatBrl(o.gastoBrl)}`}
                  </span>
                </li>
              ))}
            </ul>
          )}
        </div>
        <div className="space-y-4 rounded-2xl border border-[#E2E5E9] bg-white p-5 lg:col-span-5">
          {([["Por que compraram", r.motivosVenda], ["Por que não compraram", r.motivosPerda]] as const).map(([titulo, motivos]) => (
            <div key={titulo}>
              <h3 className="font-display text-sm font-semibold">{titulo}</h3>
              {motivos.length === 0 ? <p className="mt-1 text-sm text-[#64707D]">Nada registrado.</p> : (
                <ul className="mt-1.5 space-y-1 text-sm">{motivos.map((m) => <li key={m.motivo} className="flex justify-between gap-3"><span>{m.motivo}</span><span className="tabular-nums text-[#64707D]">{m.vezes}</span></li>)}</ul>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
