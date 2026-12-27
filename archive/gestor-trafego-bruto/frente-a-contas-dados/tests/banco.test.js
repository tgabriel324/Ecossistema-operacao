'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { criarBanco } = require('../src');

function dirTemp() {
  return fs.mkdtempSync(path.join(os.tmpdir(), 'frente-a-banco-'));
}

const EVENTOS = [
  { id: 'g1', tipo: 'gasto', ocorrido_em: '2026-12-18T12:00:00Z', canal: 'meta', campanha_ref: 'c1', valor_centavos: 10000, origem: { utm_source: 'meta', utm_medium: 'cpc', utm_campaign: 'busca-bh', codigo: 'BH1' } },
  { id: 'cl1', tipo: 'clique', ocorrido_em: '2026-12-18T12:05:00Z', canal: 'meta', campanha_ref: 'c1', quantidade: 40, origem_url: 'https://exemplo.com.br/?utm_source=meta&utm_campaign=busca-bh&codigo=BH1' },
  { id: 'cv1', tipo: 'conversa', ocorrido_em: '2026-12-18T12:10:00Z', canal: 'meta', campanha_ref: 'c1', quantidade: 4, origem: { codigo: 'BH1' } },
  { id: 'lq1', tipo: 'lead_qualificado', ocorrido_em: '2026-12-18T12:20:00Z', canal: 'meta', campanha_ref: 'c1', quantidade: 2, origem: { codigo: 'BH1' } },
  { id: 'r1', tipo: 'reserva', ocorrido_em: '2026-12-18T13:00:00Z', canal: 'meta', campanha_ref: 'c1', valor_centavos: 5000, origem: { codigo: 'BH1' } },
  { id: 'v1', tipo: 'venda', ocorrido_em: '2026-12-18T15:00:00Z', canal: 'meta', campanha_ref: 'c1', valor_centavos: 38000, origem: { codigo: 'BH1' } },
  { id: 'ca1', tipo: 'cancelamento', ocorrido_em: '2026-12-18T16:00:00Z', canal: 'meta', campanha_ref: 'c1', valor_centavos: 8000, origem: { codigo: 'BH1' } },
];

test('ingere todos os tipos, grava, rele em instancia nova e relatorio bate', () => {
  const dir = dirTemp();
  const banco = criarBanco({ dir });
  const resultado = banco.ingerirLote(EVENTOS);
  assert.equal(resultado.gravados, 7);
  assert.equal(resultado.total, 7);

  const relido = criarBanco({ dir });
  const relatorio = relido.relatorio();
  assert.equal(relatorio.eventos_lidos, 7);
  assert.equal(relatorio.gasto_centavos, 10000);
  assert.equal(relatorio.cliques, 40);
  assert.equal(relatorio.conversas, 4);
  assert.equal(relatorio.leads_qualificados, 2);
  assert.equal(relatorio.reservas, 1);
  assert.equal(relatorio.vendas, 1);
  assert.equal(relatorio.cancelamentos, 1);
  assert.equal(relatorio.voltou_centavos, 30000);
  assert.equal(relatorio.saldo_centavos, 20000);
  assert.equal(relatorio.roas, 3);
  assert.equal(relatorio.custo_por_lead_qualificado_centavos, 5000);
  assert.equal(relatorio.cpa_centavos, 10000);
  assert.equal(relatorio.por_origem.BH1.gasto_centavos, 10000);
  assert.equal(relatorio.por_origem.BH1.voltou_centavos, 30000);
  assert.equal(relatorio.prova.total_bate, true);
  assert.equal(relatorio.prova.hash_bate, true);
  assert.equal(relatorio.prova.sem_duplicidade, true);

  const clique = relido.listar({ tipo: 'clique' })[0];
  assert.equal(clique.origem.utm_campaign, 'busca-bh');
  assert.equal(clique.origem.codigo, 'BH1');
});

test('idempotencia: mesmo id e mesmo conteudo nao duplica, conteudo diferente conflita', () => {
  const banco = criarBanco({ dir: dirTemp() });
  banco.ingerirLote(EVENTOS);
  const deNovo = banco.ingerirLote(EVENTOS);
  assert.equal(deNovo.gravados, 0);
  assert.equal(deNovo.duplicados, 7);
  assert.equal(banco.relatorio().gasto_centavos, 10000);
  assert.throws(
    () => banco.ingerir({ ...EVENTOS[0], valor_centavos: 99999 }),
    /conflito de idempotencia/,
  );
  assert.equal(banco.relatorio().gasto_centavos, 10000);
});

test('lote invalido nao grava nada, segredo e dado pessoal recusados', () => {
  const banco = criarBanco({ dir: dirTemp() });
  assert.throws(
    () => banco.ingerirLote([EVENTOS[0], { id: 'x', tipo: 'venda', ocorrido_em: '2026-12-18T12:00:00Z', valor_centavos: -1 }]),
    /valor_centavos/,
  );
  assert.equal(banco.listar().length, 0);
  assert.throws(
    () => banco.ingerir({ ...EVENTOS[0], id: 's1', metadados: { access_token: 'qualquer' } }),
    /campo proibido/,
  );
  assert.throws(
    () => banco.ingerir({ ...EVENTOS[0], id: 's2', email: 'redigido@example.com' }),
    /campo proibido|campo extra/,
  );
  assert.equal(banco.listar().length, 0);
});

test('arquivos locais existem em data da frente e estado confere com o jsonl', () => {
  const dir = dirTemp();
  const banco = criarBanco({ dir });
  const { evento, duplicado } = banco.ingerir(EVENTOS[0]);
  assert.equal(duplicado, false);
  assert.equal(evento.id, 'g1');
  assert.ok(fs.existsSync(path.join(dir, 'eventos.jsonl')));
  assert.ok(fs.existsSync(path.join(dir, 'estado.json')));
  const prova = banco.conferir();
  assert.equal(prova.total_bate, true);
  assert.equal(prova.hash_bate, true);
});
