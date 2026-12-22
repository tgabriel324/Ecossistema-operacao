#!/usr/bin/env node
'use strict';

const fs = require('node:fs');
const path = require('node:path');
const agente = require('../src');
const { gravarJson, lerJson } = require('../src/store');

const raiz = path.join(__dirname, '..');

async function demo() {
  const entrada = JSON.parse(fs.readFileSync(path.join(raiz, 'fixtures/entrada-ronda.json'), 'utf8'));
  const resultado = await agente.executarRonda(entrada);
  const fila = agente.criarFilaAprovacao(path.join(raiz, 'state/fila-aprovacao.json'));
  const aprovacao = fila.adicionar({
    tipo: 'decisao_trafego',
    titulo: `Aprovar decisao sugerida: ${resultado.decisao.decisao}`,
    detalhe: resultado.decisao.motivo,
    valor_centavos: resultado.gasto.resumo.gasto_centavos,
    canal: 'google e meta fixture',
    risco: 'dinheiro',
  }, '2026-12-18T12:00:00.000Z');
  const registro = agente.criarRegistroDecisao(path.join(raiz, 'state/registro-decisoes.jsonl'));
  const decisaoGravada = registro.registrar({
    id: 'decisao_fixture_2026_12_18',
    cliente: 'Cliente fixture',
    plataforma: 'google e meta',
    campanha: 'fixture',
    decisao: resultado.decisao.decisao,
    motivo: resultado.decisao.motivo,
    numero_antes: resultado.gasto.resumo,
    dono: 'Kael',
    aprovacao_id: aprovacao.item.id,
  }, '2026-12-18T12:00:00.000Z');
  const autocriacao = agente.criarAutocriacao(path.join(raiz, 'state/autocriacao'));
  const proposta = autocriacao.propor({ causa: 'tracking_sem_origem', ocorrencias: 3, peca_proposta: 'checklist interno' }, '2026-12-18T12:00:00.000Z');
  autocriacao.testar(proposta.item.id, { passou: true, prova: 'fixture com evento sem origem detectado' }, '2026-12-18T12:01:00.000Z');
  autocriacao.auditar(proposta.item.id, { auditor: 'auditor-diferente', aprovado: true, prova: 'revisao separada do criador' }, '2026-12-18T12:02:00.000Z');
  autocriacao.executarScriptBarato(proposta.item.id);
  const promovido = autocriacao.promover(proposta.item.id, { aprovado_por: 'Kael', motivo: 'regra interna sem dinheiro, cliente ou promessa' }, '2026-12-18T12:03:00.000Z');
  const saida = {
    integracao: resultado.integracao,
    coleta: resultado.coleta.resultados.map((r) => ({ plataforma: r.plataforma, status: r.status, metricas: r.metricas.length, pendencia: r.pendencia || null })),
    resumo: resultado.gasto.resumo,
    alertas_gasto: resultado.gasto.alertas,
    tracking: resultado.tracking,
    leads: resultado.leads,
    economia: resultado.economia,
    decisao: resultado.decisao,
    fadiga: resultado.fadiga,
    pagina: resultado.pagina,
    wake: resultado.wake,
    problemas_repetidos: resultado.problemas_repetidos,
    aprovacao: aprovacao.item,
    decisao_gravada: decisaoGravada,
    autocriacao_promovida: promovido,
    conferencia_modulo_existente: resultado.conferencia_modulo_existente,
    reconciliacao_decisao: resultado.reconciliacao_decisao,
    limites: resultado.limites,
  };
  gravarJson(path.join(raiz, 'examples/saida-demo.json'), saida);
  fs.writeFileSync(path.join(raiz, 'examples/relatorio-diario.md'), resultado.relatorios.diario.markdown);
  fs.writeFileSync(path.join(raiz, 'examples/relatorio-semanal.md'), resultado.relatorios.semanal.markdown);
  fs.writeFileSync(path.join(raiz, 'examples/relatorio-mensal.md'), resultado.relatorios.mensal.markdown);
  const relido = lerJson(path.join(raiz, 'examples/saida-demo.json'), null);
  console.log(JSON.stringify({ ok: true, prova_relida: Boolean(relido), wake: relido.wake.resumo, decisao: relido.decisao.decisao, aprovacao_status: relido.aprovacao.status }, null, 2));
}

async function qa() {
  const { execFileSync } = require('node:child_process');
  const testes = fs.readdirSync(path.join(raiz, 'tests')).filter((n) => n.endsWith('.test.js')).map((n) => path.join('tests', n));
  const saida = execFileSync(process.execPath, ['--test', ...testes], { cwd: raiz, encoding: 'utf8' });
  fs.writeFileSync(path.join(raiz, 'docs/qa-testes.txt'), saida);
  console.log(saida);
}

async function falsoPositivo() {
  const fixture = JSON.parse(fs.readFileSync(path.join(raiz, 'fixtures/legitimos-falha-fechada.json'), 'utf8'));
  console.log(JSON.stringify(agente.medirFalsoPositivo(fixture), null, 2));
}

async function main() {
  const comando = process.argv[2] || 'demo';
  if (comando === 'demo') return demo();
  if (comando === 'qa') return qa();
  if (comando === 'falso-positivo') return falsoPositivo();
  console.error('Uso: node bin/gestor-trafego.js demo|qa|falso-positivo');
  process.exitCode = 2;
}

main().catch((erro) => {
  console.error(erro.stack || erro.message);
  process.exitCode = 1;
});
