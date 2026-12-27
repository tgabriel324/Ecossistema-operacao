/**
 * QA da integração Nyroh no app original. Roda com tsx, sem banco,
 * sem rede, sem gasto. Ligado no `npm test` ao lado de tests/qa.ts.
 */
import assert from "node:assert/strict";
import { FONTE_UNICA, precoPlanoBrl, dentroHorarioSuporte } from "../shared/nyroh-fonte-unica.ts";
import {
  decisaoVigiaSilencio,
  decisaoTrafego,
  placarDinheiro,
  estadoRetencao,
  etapaCobranca,
  whatsappPodeResponder,
  resumoIntegracaoNyroh,
} from "../server/nyroh-integracao.ts";

// 1. Fonte única
assert.equal(precoPlanoBrl("operacao_1000"), 1000);
assert.equal(precoPlanoBrl("downsell_380"), 380);
assert.equal(FONTE_UNICA.promessaResultado, false);
assert.equal(FONTE_UNICA.fidelidadeMeses, 0);
// 2026-12-28 é segunda, 2026-12-27 é domingo
assert.equal(dentroHorarioSuporte(new Date(2026, 11, 28, 10, 0)), true);
assert.equal(dentroHorarioSuporte(new Date(2026, 11, 27, 10, 0)), false);
assert.equal(dentroHorarioSuporte(new Date(2026, 11, 28, 19, 0)), false);

// 2. Supervisor, vigia de silêncio
assert.equal(decisaoVigiaSilencio({ minutosSemCheckpoint: 3, temCheckpoint: true, jaAcordado: false }), "ok");
assert.equal(decisaoVigiaSilencio({ minutosSemCheckpoint: 6, temCheckpoint: true, jaAcordado: false }), "acordar");
assert.equal(decisaoVigiaSilencio({ minutosSemCheckpoint: 11, temCheckpoint: true, jaAcordado: true }), "substituir_do_checkpoint");
assert.equal(decisaoVigiaSilencio({ minutosSemCheckpoint: 6, temCheckpoint: false, jaAcordado: false }), "defeito_sem_checkpoint");

// 7. Tráfego, matar manter escalar aguardar
const base = { gastoCentavos: 0, cplMaximoCentavos: 12000, conversasQualificadas: 0, conversasCuriosas: 0, orcamentosEnviados: 0, fechamentos: 0, diasCplAbaixoDoMaximo: 0 };
assert.equal(decisaoTrafego({ ...base, gastoCentavos: 12000 }), "matar");
assert.equal(decisaoTrafego({ ...base, conversasCuriosas: 3 }), "matar");
assert.equal(decisaoTrafego({ ...base, conversasQualificadas: 2 }), "manter");
assert.equal(decisaoTrafego({ ...base, conversasQualificadas: 5, orcamentosEnviados: 3, fechamentos: 1, diasCplAbaixoDoMaximo: 3 }), "escalar");
assert.equal(decisaoTrafego({ ...base, cplMaximoCentavos: 0, gastoCentavos: 99999 }), "aguardar");

// 11. Placar de dinheiro
assert.equal(placarDinheiro({ gastoCentavos: 100, conversas: 0, conversasQualificadas: 0, orcamentos: 0, vendas: 0, receitaCentavos: 0, inadimplenciaCentavos: 0 }).gargalo, "gasto_sem_conversa");
assert.equal(placarDinheiro({ gastoCentavos: 100, conversas: 5, conversasQualificadas: 3, orcamentos: 2, vendas: 1, receitaCentavos: 100000, inadimplenciaCentavos: 0 }).gargalo, "sem_gargalo");

// 12 e 13. Retenção e cobrança
assert.equal(estadoRetencao({ diasParaVencimento: 10, pagamentoAtrasado: false, semResultadoRegistrado: false, pediuCancelamento: false, pausado: false }), "renovacao");
assert.equal(estadoRetencao({ diasParaVencimento: 10, pagamentoAtrasado: true, semResultadoRegistrado: true, pediuCancelamento: false, pausado: false }), "risco");
assert.equal(etapaCobranca(-2), "antes_vencimento");
assert.equal(etapaCobranca(5), "atraso_4_7");
assert.equal(etapaCobranca(20), "escalar_thomas");

// 9. WhatsApp
assert.equal(whatsappPodeResponder({ textoCliente: "não quero, parar", horasDesdeUltimaMensagemCliente: 1, templateAprovado: false }).pode, false);
assert.equal(whatsappPodeResponder({ textoCliente: "quero orçamento", horasDesdeUltimaMensagemCliente: 30, templateAprovado: false }).pode, false);
assert.equal(whatsappPodeResponder({ textoCliente: "quero orçamento", horasDesdeUltimaMensagemCliente: 2, templateAprovado: false }).pode, true);

assert.equal(resumoIntegracaoNyroh().ofertaBrl, 1000);
console.log("nyroh-integracao-qa OK");
