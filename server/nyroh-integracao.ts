/**
 * Ponte de decisão do mecanismo Nyroh dentro do app original.
 *
 * Funções puras, sem banco e sem rede, espelhando as regras provadas
 * no mecanismo Python (`nyroh-ecossistema-roadmap-2026-12-27`):
 * supervisor e vigia de silêncio, tráfego matar/manter/escalar,
 * placar de dinheiro, retenção, cobrança e WhatsApp.
 * Quem chama continua sendo o app original (server.ts, worker,
 * fila em queue_jobs): esta ponte só decide, nunca gasta, envia,
 * apaga ou fecha negócio.
 */
import { FONTE_UNICA } from "../shared/nyroh-fonte-unica.ts";

/** 2. Supervisor mecânico: vigia de silêncio de missão. */
export type DecisaoVigia = "ok" | "acordar" | "substituir_do_checkpoint" | "defeito_sem_checkpoint";

export function decisaoVigiaSilencio(input: {
  minutosSemCheckpoint: number;
  temCheckpoint: boolean;
  jaAcordado: boolean;
}): DecisaoVigia {
  const { silencioAcordarMinutos, silencioSubstituirMinutos } = FONTE_UNICA.supervisor;
  if (!input.temCheckpoint && input.minutosSemCheckpoint >= silencioAcordarMinutos) {
    return "defeito_sem_checkpoint";
  }
  if (input.minutosSemCheckpoint >= silencioSubstituirMinutos) {
    return "substituir_do_checkpoint";
  }
  if (input.minutosSemCheckpoint >= silencioAcordarMinutos) return "acordar";
  return "ok";
}

/** 7. Tráfego: um motor de decisão, regra pré-registrada antes de gastar. */
export type DecisaoTrafego = "matar" | "manter" | "escalar" | "aguardar";

export function decisaoTrafego(input: {
  gastoCentavos: number;
  cplMaximoCentavos: number;
  conversasQualificadas: number;
  conversasCuriosas: number;
  orcamentosEnviados: number;
  fechamentos: number;
  diasCplAbaixoDoMaximo: number;
}): DecisaoTrafego {
  if (input.cplMaximoCentavos <= 0) return "aguardar"; // sem ticket e margem, sem CPL honesto
  if (input.conversasQualificadas === 0 && input.gastoCentavos >= input.cplMaximoCentavos) return "matar";
  if (input.conversasQualificadas === 0 && input.conversasCuriosas >= 3) return "matar";
  if (
    input.fechamentos > 0 &&
    input.orcamentosEnviados > 0 &&
    input.diasCplAbaixoDoMaximo >= 3
  ) {
    return "escalar"; // subir 20% por vez, nunca dobrar, decisão de quem opera
  }
  if (input.conversasQualificadas > 0) return "manter";
  return "aguardar";
}

/** 11. Placar único de dinheiro: gargalo nomeado, sem somar canal duas vezes. */
export interface PlacarDinheiro {
  gastoCentavos: number;
  conversas: number;
  conversasQualificadas: number;
  orcamentos: number;
  vendas: number;
  receitaCentavos: number;
  inadimplenciaCentavos: number;
  gargalo: "gasto_sem_conversa" | "conversa_sem_qualificacao" | "qualificada_sem_orcamento" | "orcamento_sem_venda" | "inadimplencia" | "sem_gargalo";
}

export function placarDinheiro(input: Omit<PlacarDinheiro, "gargalo">): PlacarDinheiro {
  let gargalo: PlacarDinheiro["gargalo"] = "sem_gargalo";
  if (input.gastoCentavos > 0 && input.conversas === 0) gargalo = "gasto_sem_conversa";
  else if (input.conversas > 0 && input.conversasQualificadas === 0) gargalo = "conversa_sem_qualificacao";
  else if (input.conversasQualificadas > 0 && input.orcamentos === 0) gargalo = "qualificada_sem_orcamento";
  else if (input.orcamentos > 0 && input.vendas === 0) gargalo = "orcamento_sem_venda";
  else if (input.inadimplenciaCentavos > 0) gargalo = "inadimplencia";
  return { ...input, gargalo };
}

/** 12. Retenção como máquina de estados. */
export type EstadoRetencao = "saudavel" | "atencao" | "risco" | "save_play" | "pausa" | "renovacao" | "cancelamento" | "reativacao";

export function estadoRetencao(input: {
  diasParaVencimento: number;
  pagamentoAtrasado: boolean;
  semResultadoRegistrado: boolean;
  pediuCancelamento: boolean;
  pausado: boolean;
}): EstadoRetencao {
  if (input.pediuCancelamento) return "save_play";
  if (input.pausado) return "pausa";
  if (input.pagamentoAtrasado && input.semResultadoRegistrado) return "risco";
  if (input.pagamentoAtrasado || input.semResultadoRegistrado) return "atencao";
  if (input.diasParaVencimento <= 30) return "renovacao";
  return "saudavel";
}

/** 13. Cobrança: régua por dias de atraso, cobrança dura nunca sozinha. */
export type EtapaCobranca = "antes_vencimento" | "dia_vencimento" | "atraso_1_3" | "atraso_4_7" | "atraso_8_15" | "escalar_thomas";

export function etapaCobranca(diasAtraso: number): EtapaCobranca {
  if (diasAtraso < 0) return "antes_vencimento";
  if (diasAtraso === 0) return "dia_vencimento";
  if (diasAtraso <= 3) return "atraso_1_3";
  if (diasAtraso <= 7) return "atraso_4_7";
  if (diasAtraso <= 15) return "atraso_8_15";
  return "escalar_thomas";
}

/** 9. WhatsApp: opt-out e negação mandam, rascunho sempre supervisionado. */
export function whatsappPodeResponder(input: {
  textoCliente: string;
  horasDesdeUltimaMensagemCliente: number;
  templateAprovado: boolean;
}): { pode: boolean; motivo: string } {
  const texto = input.textoCliente.toLowerCase();
  if (/\b(parar|pare|sair|cancelar|não quero|nao quero|sem interesse)\b/.test(texto)) {
    return { pode: false, motivo: "opt_out_ou_sem_interesse" };
  }
  if (input.horasDesdeUltimaMensagemCliente > 24 && !input.templateAprovado) {
    return { pode: false, motivo: "janela_24h_expirada_sem_template" };
  }
  return { pode: true, motivo: "rascunho_supervisionado" };
}

/** Resumo da integração para a rota interna, só fato de código. */
export function resumoIntegracaoNyroh() {
  return {
    fonteVersao: FONTE_UNICA.versao,
    ofertaBrl: FONTE_UNICA.ofertaCentavos / 100,
    downsellBrl: FONTE_UNICA.downsellCentavos / 100,
    suporte: FONTE_UNICA.suporte.rotulo,
    promessaResultado: FONTE_UNICA.promessaResultado,
    mecanismo: "nyroh-ecossistema-roadmap-2026-12-27",
    ponte: "server/nyroh-integracao.ts",
    gate: "scripts/verify_integracao_nyroh.py",
  };
}
