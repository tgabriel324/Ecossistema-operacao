/**
 * Fonte única Nyroh no projeto original (Ecossistema-operacao).
 *
 * Espelho executável da fonte selada do mecanismo em
 * `packages/nyroh-core/src/nyroh_core/fonte_supervisor.py`
 * (FonteUnica v1). Preço, suporte e SLA moram aqui e só aqui no app
 * TypeScript: server.ts, server/db.ts e qualquer peça nova leem deste
 * módulo, nunca de número solto no código.
 *
 * Mudar preço, horário ou SLA exige nova versão da fonte no mecanismo
 * Python e atualização deste espelho no mesmo commit. O gate
 * `scripts/verify_integracao_nyroh.py` reprova divergência conhecida
 * (R$ 550 de recorrência, R$ 380 como entrada, suporte 8h30-18h30)
 * fora de arquivo marcado como histórico ou hipótese.
 */

export const FONTE_UNICA = {
  versao: 1,
  vigenteDesde: "2026-12-27",
  ofertaCentavos: 100_000, // R$ 1.000, entrada direta, sem R$ 380 antes
  downsellCentavos: 38_000, // R$ 380, só após recusa ou objeção de preço
  fidelidadeMeses: 0,
  promessaResultado: false,
  suporte: {
    diasSemana: [0, 1, 2, 3, 4, 5], // seg=0 .. sab=5, domingo fora
    inicioHora: 8,
    fimHora: 18,
    rotulo: "segunda a sábado, das 8h às 18h",
  },
  slaMinutos: {
    primeiraRespostaSuporte: 60,
    leadQuenteParaCloser: 5,
    onboardingInicio: 24 * 60,
    checkpointMissao: 5,
  },
  slaSuporteMinutos: {
    critica: { primeiraResposta: 60, resolucao: 480 },
    alta: { primeiraResposta: 240, resolucao: 1440 },
    normal: { primeiraResposta: 480, resolucao: 4320 },
    baixa: { primeiraResposta: 1440, resolucao: 7200 },
  },
  supervisor: {
    silencioAcordarMinutos: 5,
    silencioSubstituirMinutos: 10,
  },
} as const;

export type PlanoNyroh = "operacao_1000" | "downsell_380";

/** Valor em reais do plano. O cadastro de cliente lê do núcleo; isto é o espelho. */
export function precoPlanoBrl(plano: PlanoNyroh): number {
  return plano === "downsell_380"
    ? FONTE_UNICA.downsellCentavos / 100
    : FONTE_UNICA.ofertaCentavos / 100;
}

/** True se o instante cai no horário de suporte da fonte (hora local do servidor). */
export function dentroHorarioSuporte(quando: Date): boolean {
  const dia = (quando.getDay() + 6) % 7; // JS dom=0 -> seg=0 .. dom=6
  if (!(FONTE_UNICA.suporte.diasSemana as readonly number[]).includes(dia)) return false;
  const hora = quando.getHours();
  return hora >= FONTE_UNICA.suporte.inicioHora && hora < FONTE_UNICA.suporte.fimHora;
}
