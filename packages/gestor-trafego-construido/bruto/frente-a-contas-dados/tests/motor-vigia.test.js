'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { criarMotorTeste, avaliarTeste, criarVigia, avaliarVigia } = require('../src');

function dirTemp() {
  return fs.mkdtempSync(path.join(os.tmpdir(), 'frente-a-motor-'));
}

const TESTE = {
  id: 'teste-criativo-1',
  hipotese: 'criativo de prova local gera venda com CPA abaixo do alvo',
  variavel_unica: 'criativo',
  canal: 'meta',
  campanha_ref: 'c1',
  verba_total_centavos: 30000,
  diferenca_grossa_percentual: 50,
  corte: { gasto_minimo_centavos: 10000, cpa_maximo_centavos: 10000, cpl_maximo_centavos: 5000 },
  escala: { gasto_minimo_centavos: 10000, conversoes_minimas: 2, cpa_maximo_centavos: 20000, percentual_aumento: 20 },
};

test('motor pre-registra, grava, rele e regra adulterada ou trocada recusa', () => {
  const dir = dirTemp();
  const motor = criarMotorTeste({ dir });
  const { teste, duplicado } = motor.registrar(TESTE);
  assert.equal(duplicado, false);
  assert.ok(teste.hash);
  assert.equal(criarMotorTeste({ dir }).listar()[0].hash, teste.hash);
  assert.throws(
    () => motor.registrar({ ...TESTE, verba_total_centavos: 99999 }),
    /regra diferente/,
  );
  assert.throws(
    () => avaliarTeste({ ...teste, verba_total_centavos: 99999 }, { gasto_centavos: 10000 }),
    /adulterada/,
  );
  assert.throws(() => motor.avaliar('nao-existe', {}), /nao pre-registrado/);
});

test('simulacao mata, mantem e escala nos limiares grossos', () => {
  const motor = criarMotorTeste({ dir: dirTemp() });
  const { teste } = motor.registrar(TESTE);
  const cenarios = motor.simular(teste, [
    { nome: 'mata sem sinal', metricas: { gasto_centavos: 10000, leads_qualificados: 0, vendas: 0 } },
    { nome: 'mata cpa grosso', metricas: { gasto_centavos: 16000, leads_qualificados: 10, vendas: 1 } },
    { nome: 'mantem pouco gasto', metricas: { gasto_centavos: 5000, leads_qualificados: 0, vendas: 0 } },
    { nome: 'mantem banda morta', metricas: { gasto_centavos: 24000, leads_qualificados: 6, vendas: 2 } },
    { nome: 'escala no limiar', metricas: { gasto_centavos: 20000, leads_qualificados: 5, vendas: 2, receita_centavos: 76000 } },
  ]);
  const porNome = Object.fromEntries(cenarios.map((c) => [c.nome, c]));
  assert.equal(porNome['mata sem sinal'].decisao, 'matar');
  assert.equal(porNome['mata cpa grosso'].decisao, 'matar');
  assert.equal(porNome['mantem pouco gasto'].decisao, 'manter');
  // CPA 12000 fica entre o limiar de escala, 10000, e o de corte
  // grosso, 15000. Banda morta mantem.
  assert.equal(porNome['mantem banda morta'].decisao, 'manter');
  assert.equal(porNome['escala no limiar'].decisao, 'escalar');
  assert.equal(porNome['escala no limiar'].percentual_aumento_sugerido, 20);
  for (const cenario of cenarios) {
    assert.equal(cenario.acao_automatica, false);
    assert.equal(cenario.exige_aprovacao, cenario.decisao !== 'manter');
  }
});

test('verba esgotada sem escala mata, escala sem conversao minima nao escala', () => {
  const semEscala = avaliarTeste(TESTE, { gasto_centavos: 30000, leads_qualificados: 3, vendas: 1 });
  assert.equal(semEscala.decisao, 'matar');
  const poucaConversao = avaliarTeste(TESTE, { gasto_centavos: 10000, leads_qualificados: 3, vendas: 1, receita_centavos: 38000 });
  assert.notEqual(poucaConversao.decisao, 'escalar');
});

test('vigia sem fogo fica em silencio e nao grava alerta', () => {
  const vigia = criarVigia({ dir: dirTemp() });
  const resultado = vigia.verificar({
    campanhas: [{ campanha_ref: 'c1', gasto_centavos: 5000, conversas: 2, leads_qualificados: 1, vendas: 0, orcamento_diario_centavos: 20000 }],
    leads: [{ lead_ref: 'l1', quente: true, ultima_mensagem_em: '2026-12-18T12:00:00Z', resposta_em: '2026-12-18T12:03:00Z' }],
    hora_local: '12:00',
  }, new Date('2026-12-18T15:00:00Z'));
  assert.equal(resultado.silencio, true);
  assert.equal(resultado.alertas.length, 0);
  assert.equal(vigia.listarAlertas().length, 0);
});

test('vigia acorda em cada fogo, grava, rele e nao reacorda o mesmo fogo', () => {
  const dir = dirTemp();
  const vigia = criarVigia({ dir });
  const entrada = {
    campanhas: [
      { campanha_ref: 'sem-sinal', canal: 'meta', gasto_centavos: 20000, conversas: 0, leads_qualificados: 0, vendas: 0 },
      { campanha_ref: 'comendo', canal: 'meta', gasto_centavos: 9500, orcamento_diario_centavos: 10000, conversas: 1, leads_qualificados: 0, vendas: 0 },
      { campanha_ref: 'caindo', canal: 'google', gasto_centavos: 5000, leads_qualificados: 1, impressoes: 5000, ctr_atual_percentual: 1, ctr_anterior_percentual: 3 },
      { campanha_ref: 'reprovada', canal: 'meta', gasto_centavos: 0, status: 'disapproved' },
    ],
    anuncios: [{ anuncio_ref: 'ad1', status: 'reprovado' }],
    leads: [{ lead_ref: 'quente1', quente: true, ultima_mensagem_em: '2026-12-18T14:50:00Z' }],
    hora_local: '12:00',
  };
  const agora = new Date('2026-12-18T15:00:00Z');
  const resultado = vigia.verificar(entrada, agora);
  const tipos = resultado.alertas.map((a) => a.tipo).sort();
  assert.deepEqual(tipos, [
    'campanha_comendo_verba', 'gasto_sem_sinal', 'lead_quente_sem_resposta',
    'queda', 'reprovado', 'reprovado',
  ]);
  assert.equal(resultado.silencio, false);
  assert.equal(criarVigia({ dir }).listarAlertas().length, 6);
  const deNovo = vigia.verificar(entrada, agora);
  assert.equal(deNovo.novos.length, 0);
  assert.equal(deNovo.silencio, true);
});

test('lead quente no limite de 5 minutos nao acorda, passou acorda', () => {
  const base = { leads: [{ lead_ref: 'l1', quente: true, ultima_mensagem_em: '2026-12-18T12:00:00Z' }], hora_local: '12:05' };
  const noLimite = avaliarVigia(base, {}, new Date('2026-12-18T12:05:00Z'));
  assert.equal(noLimite.alertas.length, 0);
  const passou = avaliarVigia(base, {}, new Date('2026-12-18T12:05:01Z'));
  assert.equal(passou.alertas[0].tipo, 'lead_quente_sem_resposta');
});

test('fora da janela o fogo grava e fica retido, dentro acorda', () => {
  const dir = dirTemp();
  const vigia = criarVigia({ dir, config: { janela: { inicio: '08:00', fim: '21:00' } } });
  const entrada = {
    campanhas: [{ campanha_ref: 'c1', gasto_centavos: 20000, conversas: 0, leads_qualificados: 0, vendas: 0 }],
    hora_local: '23:30',
  };
  const resultado = vigia.verificar(entrada, new Date('2026-12-18T02:30:00Z'));
  assert.equal(resultado.dentro_janela, false);
  assert.equal(resultado.alertas.length, 1);
  assert.equal(resultado.retidos_fora_janela.length, 1);
  assert.equal(resultado.silencio, true);
  assert.equal(criarVigia({ dir }).listarAlertas().length, 1);
});
