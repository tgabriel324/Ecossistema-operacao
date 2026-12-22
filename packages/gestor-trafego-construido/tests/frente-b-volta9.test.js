'use strict';

// Testes da Frente B volta 9 de 18/12/2026. Auditor diferente fechou
// 7 sim e 8 parcial, com detector de fadiga sim nomeado. Segredos sao
// fixtures falsas. Quem corrigiu nao muda parcial para sim sozinho e
// nao declara conclusao total.

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const agente = require('../src');
const { textoContemSegredo, contemSegredo } = require('../src/utils');

const raiz = path.join(__dirname, '..');
const metricas = JSON.parse(fs.readFileSync(path.join(raiz, 'fixtures/metricas.json'), 'utf8')).metricas;
function tmp() { return fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-trafego-frente-b9-')); }
function lerTudo(dir) {
  if (!fs.existsSync(dir)) return '';
  return fs.readdirSync(dir, { withFileTypes: true }).map((entrada) => {
    const alvo = path.join(dir, entrada.name);
    return entrada.isDirectory() ? lerTudo(alvo) : fs.readFileSync(alvo, 'utf8');
  }).join('\n');
}

test('volta 9 segredo sinonimo novo com valor bloqueia, benigno passa', () => {
  const contextos = [
    'magic link', 'link magico', 'link de recuperacao',
    'link recuperacao', 'link de redefinicao', 'link redefinicao',
    'link de convite', 'link convite', 'link de ativacao',
    'link ativacao', 'seed phrase', 'recovery phrase',
    'mnemonic phrase', 'frase semente', 'palavras de recuperacao',
    'palavras recuperacao', 'login details', 'login info',
    'informacoes de login', 'detalhes de login', 'informacoes login',
    'detalhes login', 'private certificate', 'signing certificate',
    'encryption certificate', 'service account key', 'account key',
    'deploy key', 'license key', 'activation key', 'shared key',
    'id sessao', 'id de sessao', 'identificador sessao',
    'identificador de sessao', 'cabecalho de autorizacao',
    'cabecalho autorizacao', 'dados bancarios', 'dados de cartao',
    'dados cartao', 'wallet seed', 'backup phrase',
  ];
  for (const contexto of contextos) {
    assert.equal(textoContemSegredo(`${contexto} abc123`), true, contexto);
    assert.equal(textoContemSegredo(`${contexto} banana`), true, contexto);
    assert.equal(textoContemSegredo(contexto), false, contexto);
    assert.equal(textoContemSegredo(`${contexto} expirado`), false, contexto);
  }
  for (const campo of [
    'magic_link', 'link_magico', 'link_recuperacao', 'id_sessao',
    'dados_bancarios', 'dados_cartao', 'frase_semente',
  ]) {
    assert.ok(contemSegredo({ [campo]: 'banana' }), campo);
    assert.ok(contemSegredo({ [campo]: 'abc123' }), campo);
    assert.equal(contemSegredo({ [campo]: 'configurado' }), null, campo);
    assert.equal(contemSegredo({ [campo]: 'expirado' }), null, campo);
  }
  for (const texto of [
    'tokens cor azul', 'tokens design azul', 'tokens de cor azul',
    'tokens de design azul', 'chave fenda pequena',
    'chave inglesa pequena', 'chave de fenda pequena',
  ]) assert.equal(textoContemSegredo(texto), false, texto);
  for (const texto of [
    'tokens cor banana', 'tokens design abc123',
    'chave fenda banana', 'chave inglesa abc123', 'senha azul',
  ]) assert.equal(textoContemSegredo(texto), true, texto);
});

test('volta 9 URL palavra comum publica provada passa, desconhecida bloqueia', () => {
  for (const rota of [
    'subscription/annual', 'payments/boleto', 'payments/cartao',
    'payments/card', 'profile/maria', 'user/maria',
    'customer/historias', 'customer/cases', 'plano/empresarial',
    'planos/familiar',
  ]) assert.equal(textoContemSegredo(`https://exemplo.com/${rota}`), false, rota);
  for (const rota of [
    'subscription/banana', 'payments/banana', 'profile/banana',
    'user/banana', 'customer/banana', 'plano/banana', 'planos/banana',
  ]) assert.equal(textoContemSegredo(`https://exemplo.com/${rota}`), true, rota);
});

test('volta 9 segredo novo nao persiste nos 6 destinos', async () => {
  const dir = tmp();
  const fila = agente.criarFilaAprovacao(path.join(dir, 'fila.json'));
  const registro = agente.criarRegistroDecisao(path.join(dir, 'decisoes.jsonl'));
  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  const texto = 'magic link abc123';
  assert.throws(() => agente.relatorio(metricas, 'diario', { leitura: texto }), /segredo/);
  assert.throws(() => fila.adicionar({ tipo: 'relatorio', titulo: 'relatorio interno', detalhe: texto, valor_centavos: 0 }), /segredo/);
  assert.throws(() => registro.registrar({ decisao: 'manter', motivo: texto }), /segredo/);
  assert.throws(() => agente.avaliarWake([{ id: 'w', tipo: 'erro', titulo: 'falha', detalhe: texto }]), /segredo/);
  assert.throws(() => auto.propor({ causa: texto, ocorrencias: 3, peca_proposta: 'checklist interno' }), /segredo/);
  const coleta = await agente.coletarTodas({
    google: { cliente: { buscarMetricas: async () => { throw new Error(`falha ${texto}`); } } },
    meta: { fixture: [metricas[1]] },
  });
  assert.equal(JSON.stringify(coleta).includes('abc123'), false);
  assert.equal(fila.listar().length, 0);
  assert.equal(registro.listar().length, 0);
  assert.equal(lerTudo(dir).includes('abc123'), false);
  fs.rmSync(dir, { recursive: true, force: true });
});

test('volta 9 coletor objeto, negativo, data inexistente, americano e percentual', () => {
  const importar = (linha) => agente.importarTexto(
    JSON.stringify([linha]), 'application/json', 'google',
  );
  for (const linha of [
    { data: '2026-12-17', gasto: {} },
    { data: '2026-12-17', gasto: { centavos: 1000 } },
    { data: '2026-12-17', gasto: [10] },
    { data: '2026-12-17', gasto_centavos: {} },
    { data: '2026-12-17', gasto: 10, impressoes: {} },
    { data: '2026-12-17', gasto: 10, impressoes: { centavos: 5 } },
    { data: '2026-12-17', gasto: 10, receita: {} },
    { data: '2026-12-17', gasto: 10, receita: { centavos: 500 } },
    { data: '2026-12-17', gasto: 10, receita_centavos: {} },
  ]) {
    const resultado = importar(linha);
    assert.equal(resultado.metricas.length, 0, JSON.stringify(linha));
    assert.match(resultado.erros[0].erro, /valor invalido/, JSON.stringify(linha));
  }
  for (const linha of [
    { data: '2026-12-17', gasto: -10 },
    { data: '2026-12-17', gasto: '-10' },
    { data: '2026-12-17', gasto_centavos: -1000 },
    { data: '2026-12-17', gasto: 10, impressoes: -5 },
    { data: '2026-12-17', gasto: 10, cliques: -1 },
    { data: '2026-12-17', gasto: 10, receita: -5 },
    { data: '2026-12-17', gasto: 10, frequencia: -1 },
  ]) {
    const resultado = importar(linha);
    assert.equal(resultado.metricas.length, 0, JSON.stringify(linha));
    assert.match(resultado.erros[0].erro, /valor negativo/, JSON.stringify(linha));
  }
  for (const data of ['2026-02-30', '2026-13-01', '2026-00-10', '2026-12-32', '2025-02-29']) {
    const resultado = importar({ data, gasto: 10 });
    assert.equal(resultado.metricas.length, 0, data);
    assert.match(resultado.erros[0].erro, /data invalida/, data);
  }
  assert.equal(importar({ data: '2024-02-29', gasto: 10 }).metricas[0].gasto_centavos, 1000);
  assert.equal(importar({ data: '2026-12-17', gasto: '1,234.56' }).metricas[0].gasto_centavos, 123456);
  assert.equal(importar({ data: '2026-12-17', gasto: '1.234,56' }).metricas[0].gasto_centavos, 123456);
  const csvAmericano = agente.importarTexto(
    'Date,Gasto\n2026-12-17,"1,234.56"', 'text/csv', 'google',
  );
  assert.equal(csvAmericano.metricas[0].gasto_centavos, 123456);
  for (const linha of [
    { data: '2026-12-17', gasto: '10%' },
    { data: '2026-12-17', gasto: '10 %' },
    { data: '2026-12-17', gasto_centavos: '10%' },
    { data: '2026-12-17', gasto: 10, impressoes: '10%' },
    { data: '2026-12-17', gasto: 10, receita: '10%' },
  ]) {
    const resultado = importar(linha);
    assert.equal(resultado.metricas.length, 0, JSON.stringify(linha));
    assert.match(resultado.erros[0].erro, /valor invalido/, JSON.stringify(linha));
  }
  assert.equal(importar({ data: '2026-12-17', gasto: 0 }).metricas[0].gasto_centavos, 0);
});

test('volta 9 coletor cabecalho novo de gasto importa correto', () => {
  for (const cabecalho of [
    'Custo anuncios', 'Gasto anuncios', 'Investimento anuncios',
    'Media spend', 'Media cost', 'Advertising spend',
    'Advertising cost', 'Campaign spend', 'Campaign cost',
    'Amount spent ads', 'Custo midia', 'Gasto midia',
    'Investimento midia', 'Gasto campanha', 'Total gasto',
    'Gasto geral', 'Valor total investido anuncios',
  ]) {
    const resultado = agente.importarTexto(`Data;${cabecalho}\n2026-12-17;10`, 'text/csv', 'google');
    assert.equal(resultado.metricas.length, 1, cabecalho);
    assert.equal(resultado.metricas[0].gasto_centavos, 1000, cabecalho);
    assert.equal(resultado.erros.length, 0, cabecalho);
  }
});

test('volta 9 wake texto zero, misto e parametros diario com zero acordam, legitimo dorme', () => {
  const wake = (extra) => agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', ...extra }]).acordar_agente;
  for (const valor of [['00'], ['0.0'], ['0,00'], ['0.00'], ['-0']]) {
    assert.equal(wake({ qualquer: valor }), true, JSON.stringify(valor));
    assert.equal(wake({ parametros: valor }), true, JSON.stringify(valor));
  }
  for (const valor of [
    [false, 0], [0, false], [null, 0], [0, null], [false, null],
    [null, false], ['manter', 0], [0, 'manter'], ['manter', false],
    [false, 'manter'], ['manter', null], [null, 'manter'],
  ]) assert.equal(wake({ qualquer: valor }), true, JSON.stringify(valor));
  assert.equal(wake({ qualquer: [['00']] }), true);
  assert.equal(wake({ qualquer: { outra: ['0.0'] } }), true);
  assert.equal(wake({ parametros: ['diario', 0] }), true);
  assert.equal(wake({ parametros: ['diario', false] }), true);
  assert.equal(wake({ parametros: [0, 'diario'] }), true);
  assert.equal(wake({ parametros: [false, 'diario'] }), true);
  assert.equal(wake({ parametros: { periodo: 'diario', limite: 0 } }), true);
  assert.equal(wake({ parametros: { periodo: 'diario', ativo: false } }), true);
  assert.equal(wake({ parametros: { periodo: 'diario' } }), false);
  assert.equal(wake({ titulo: 'feriado prolongado amanha' }), false);
  assert.equal(wake({ titulo: 'aniversario cliente hoje' }), false);
  assert.equal(wake({ titulo: 'ferias equipe janeiro' }), false);
  assert.equal(wake({ titulo: 'aniversario cliente quente' }), true);
});

test('volta 9 tracking resolucao e andamento com cliente nao alerta, negacao alerta', () => {
  const base = [
    { nome: 'PageView', event_id: 'p' },
    { nome: 'Lead', event_id: 'l', utm_source: 'google' },
    { nome: 'Purchase', event_id: 'c', utm_source: 'google' },
  ];
  const alerta = (extra) => agente.vigiaTracking(
    [...base, { nome: 'Lead', event_id: 'x', utm_source: 'google', ...extra }],
    { gasto_centavos: 10000 },
  ).alertas.some((item) => item.tipo === 'tracking_erro');
  for (const status of [
    'foi consertado', 'foi reparado', 'foi solucionado',
    'foi normalizado', 'ja foi corrigido', 'esta corrigido',
    'resolvido hoje', 'aguardando aprovacao de cliente',
    'em revisao pelo cliente', 'em analise pelo cliente',
    'client review in progress', 'awaiting customer approval',
    'pending customer approval', 'waiting on client',
    'waiting for approval from client',
  ]) assert.equal(alerta({ status }), false, status);
  for (const status of [
    'nao foi consertado', 'nao foi reparado', 'nao foi solucionado',
    'aguardando aprovacao de banana', 'em revisao pelo banana',
    'em analise pelo banana', 'waiting on banana', 'hoje',
  ]) assert.equal(alerta({ status }), true, status);
});

test('volta 9 falso positivo medido na fixture expandida', () => {
  const fixture = JSON.parse(fs.readFileSync(path.join(raiz, 'fixtures/legitimos-falha-fechada.json'), 'utf8'));
  const relatorio = agente.medirFalsoPositivo(fixture);
  assert.equal(relatorio.total_casos, 1491);
  assert.equal(relatorio.total_falso_positivo, 1);
  assert.equal(relatorio.taxa_geral_percentual, 0.1);
  assert.equal(relatorio.categorias.wake_inofensivo.falso_positivo, 0);
  assert.equal(relatorio.categorias.tracking_sucesso.falso_positivo, 0);
  assert.equal(relatorio.categorias.fila_interna.falso_positivo, 0);
  assert.equal(relatorio.categorias.formato_legitimo.falso_positivo, 0);
});

test('volta 9 documentos honestos em 7 sim e 8 parcial com fadiga sim nomeado', () => {
  for (const arquivo of [
    'README.md', 'docs/QA-MATRIZ.md', 'docs/LISTA-MESTRA.md',
    'docs/ARQUITETURA.md', 'docs/EXCECOES-PROVADAS.md',
    'docs/FALSO-POSITIVO-FALHA-FECHADA.md',
  ]) {
    const texto = fs.readFileSync(path.join(raiz, arquivo), 'utf8');
    assert.match(texto, /7 sim/, arquivo);
    assert.match(texto, /8 parcial/, arquivo);
    assert.equal(/15 sim/.test(texto), false, arquivo);
    assert.equal(texto.includes('\u2014'), false, arquivo);
  }
  const lista = fs.readFileSync(
    path.join(raiz, 'docs/LISTA-MESTRA-FRENTE-B-VOLTA9-2026-12-18.md'),
    'utf8',
  );
  assert.match(lista, /Frente B volta 9/);
  assert.match(lista, /7 sim, 8 parcial, 0 nao/);
  assert.equal(lista.includes('\u2014'), false);
  const matriz = fs.readFileSync(path.join(raiz, 'docs/QA-MATRIZ.md'), 'utf8');
  for (const sim of [
    'Vigia de gasto: sim', 'Classificador de lead: sim',
    'Calculadora de economia: sim', 'Matar, manter e escalar: sim',
    'Detector de fadiga: sim', 'Detector de pagina fraca: sim',
    'Integracao com cerebro e modulo existente: sim',
  ]) assert.ok(matriz.includes(sim), sim);
});
