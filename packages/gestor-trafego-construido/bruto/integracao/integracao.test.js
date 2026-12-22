'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { criarBanco } = require('../frente-a-contas-dados/src/banco');
const { gerarDadosFront, ingerirExportDestino } = require('./integracao');

function bancoTemp() {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-integracao-'));
  const banco = criarBanco({ dir });
  banco.ingerirLote([
    { id: 'g1', tipo: 'gasto', ocorrido_em: '2026-12-18T12:00:00.000Z', cliente: 'lara', canal: 'meta', valor_centavos: 10000, origem: { codigo: 'LRA-1' } },
    { id: 'lq1', tipo: 'lead_qualificado', ocorrido_em: '2026-12-18T12:05:00.000Z', cliente: 'lara', canal: 'meta', origem: { codigo: 'LRA-1' } },
    { id: 'v1', tipo: 'venda', ocorrido_em: '2026-12-18T13:00:00.000Z', cliente: 'lara', canal: 'meta', valor_centavos: 38000, origem: { codigo: 'LRA-1' } },
  ]);
  return dir;
}

test('banco relido vira dados do front com numero batendo', () => {
  const dados = gerarDadosFront({ dirBanco: bancoTemp(), exemplo: true });
  assert.equal(dados.exemplo, true);
  assert.equal(dados.resumo.todos.gastou, 100);
  assert.equal(dados.resumo.todos.voltou, 380);
  assert.equal(dados.resumo.todos.lucro, 280);
  assert.equal(dados.resumo.lara.conversasQualificadas, 1);
  assert.equal(dados.resumo.lara.reservasVendas, 1);
});

test('export do destino entra como conversa idempotente, nunca venda', () => {
  const dir = bancoTemp();
  const exportDestino = [{ id: 'e1', tipo: 'clique_whatsapp', em: '2026-12-18T14:00:00.000Z', codigo: 'LRA-INS-1', utm: { utm_source: 'instagram' }, ocasiao: 'noiva', bairro: 'Savassi', data: '2027-03-14' }];
  ingerirExportDestino({ dirBanco: dir, eventosDestino: exportDestino });
  ingerirExportDestino({ dirBanco: dir, eventosDestino: exportDestino });
  const banco = criarBanco({ dir });
  const rel = banco.relatorio();
  assert.equal(rel.conversas, 1);
  assert.equal(rel.vendas, 1);
});

test('decisao do front completa vira aprovacao consumivel com expiracao, incompleta nao inventa', () => {
  const { converterDecisaoFrontParaAprovacao } = require('./integracao');
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-aprov-'));
  const incompleta = converterDecisaoFrontParaAprovacao({ decisao: 'aprovado', canal: 'Meta Ads', valor: 50, publico: 'BH', textoExato: 'x' }, dir);
  assert.equal(incompleta.convertida, false);
  const completa = converterDecisaoFrontParaAprovacao({ decisao: 'aprovado', acao: 'publicar', canal: 'Meta Ads', conta_ref: 'act_1', campanha_ref: 'camp_1', valor: 50, publico: 'mulheres BH', textoExato: 'texto exato' }, dir);
  assert.equal(completa.convertida, true);
  assert.ok(completa.aprovacao_id);
  assert.ok(completa.expira_em);
});

test('exemplo false sem prova real e recusado', () => {
  assert.throws(() => gerarDadosFront({ dirBanco: bancoTemp(), exemplo: false }), /provaReal/);
});
