'use strict';

// Testes da Frente B volta 8 de 18/12/2026. Auditor diferente fechou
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
function tmp() { return fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-trafego-frente-b8-')); }
function lerTudo(dir) {
  if (!fs.existsSync(dir)) return '';
  return fs.readdirSync(dir, { withFileTypes: true }).map((entrada) => {
    const alvo = path.join(dir, entrada.name);
    return entrada.isDirectory() ? lerTudo(alvo) : fs.readFileSync(alvo, 'utf8');
  }).join('\n');
}

test('volta 8 segredo sinonimo novo com valor bloqueia, benigno passa', () => {
  const contextos = [
    'signing keys', 'encryption keys', 'ssh keys', 'ssh key',
    'access codes', 'security codes', 'one time codes',
    'one-time codes', 'dados login', 'dados de login',
    'credentials', 'credential', 'jwt', 'cookie sessao',
    'cookies sessao', 'cookie de sessao', 'certificado privado',
    'certificados privados', 'autenticacoes',
  ];
  for (const contexto of contextos) {
    assert.equal(textoContemSegredo(`${contexto} abc123`), true, contexto);
    assert.equal(textoContemSegredo(`${contexto} banana`), true, contexto);
    assert.ok(contemSegredo({ [contexto.replaceAll(' ', '_').replaceAll('-', '_')]: 'banana' }), contexto);
  }
  for (const campo of ['autenticacoes', 'dados_login', 'jwt', 'credentials']) {
    assert.ok(contemSegredo({ [campo]: 'banana' }), campo);
    assert.ok(contemSegredo({ [campo]: 'abc123' }), campo);
  }
  assert.equal(contemSegredo({ autenticacoes: 'configurada' }), null);
  assert.equal(contemSegredo({ autenticacoes: 'expirada' }), null);
  for (const texto of [
    'cupom ativo ABC123', 'voucher ativo ABC123',
    'cupons ativos ABC123', 'chave fenda numero2',
    'chave de fenda numero 2', 'chave fenda numero 2',
    'acesso gratuito', 'acesso publico', 'tokens cor',
    'tokens de cor', 'codigo aberto', 'signing keys',
    'dados login', 'certificado privado',
  ]) assert.equal(textoContemSegredo(texto), false, texto);
  for (const texto of [
    'token ativo ABC123', 'codigo ativo ABC123',
    'chave fenda abc123', 'acesso gratuito abc123',
    'tokens cor abc123', 'codigo aberto abc123',
  ]) assert.equal(textoContemSegredo(texto), true, texto);
});

test('volta 8 URL palavra comum publica provada passa, desconhecida bloqueia', () => {
  for (const rota of [
    'plano/basico', 'planos/premium', 'plan/free', 'plans/pro',
    'subscription/monthly', 'payments/pix', 'profile/joao',
    'customer/depoimentos', 'user/joao', 'compra/segura',
    'plano/mensal', 'planos/anual',
  ]) assert.equal(textoContemSegredo(`https://exemplo.com/${rota}`), false, rota);
  for (const rota of [
    'plano/banana', 'planos/banana', 'plan/banana', 'plans/banana',
    'subscription/banana', 'payments/banana', 'profile/banana',
    'customer/banana', 'user/banana', 'compra/banana',
  ]) assert.equal(textoContemSegredo(`https://exemplo.com/${rota}`), true, rota);
});

test('volta 8 segredo novo nao persiste nos 6 destinos', async () => {
  const dir = tmp();
  const fila = agente.criarFilaAprovacao(path.join(dir, 'fila.json'));
  const registro = agente.criarRegistroDecisao(path.join(dir, 'decisoes.jsonl'));
  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  const texto = 'signing keys abc123';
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

test('volta 8 coletor cabecalho novo importa e valor invalido e erro claro', () => {
  for (const cabecalho of [
    'Gasto total anuncios', 'Gasto total anúncios',
    'Valor gasto total', 'AdSpend', 'Gasto anuncios',
    'Gasto anúncios', 'Valor investido total', 'Media spend',
    'Ad cost total', 'Total ad cost',
  ]) {
    const resultado = agente.importarTexto(`Data;${cabecalho}\n2026-12-17;10`, 'text/csv', 'google');
    assert.equal(resultado.metricas.length, 1, cabecalho);
    assert.equal(resultado.metricas[0].gasto_centavos, 1000, cabecalho);
    assert.equal(resultado.erros.length, 0, cabecalho);
  }
  for (const valor of ['abc', 'N/A', 'null', 'NULL', 'n/a', '-', 'NaN', 'undefined']) {
    const resultado = agente.importarTexto(`Data;Gasto\n2026-12-17;${valor}`, 'text/csv', 'google');
    assert.equal(resultado.metricas.length, 0, valor);
    assert.match(resultado.erros[0].erro, /valor invalido em gasto/, valor);
  }
  for (const valor of ['abc', 'N/A', 'null', null, true, '']) {
    const resultado = agente.importarTexto(
      JSON.stringify([{ data: '2026-12-17', gasto_centavos: valor }]),
      'application/json', 'google',
    );
    assert.equal(resultado.metricas.length, 0, String(valor));
    assert.match(resultado.erros[0].erro, /valor invalido em gasto_centavos/, String(valor));
  }
  const zero = agente.importarTexto('Data;Gasto\n2026-12-17;0', 'text/csv', 'google');
  assert.equal(zero.metricas[0].gasto_centavos, 0);
  const decimal = agente.importarTexto('Data;Gasto\n2026-12-17;10,50', 'text/csv', 'google');
  assert.equal(decimal.metricas[0].gasto_centavos, 1050);
});

test('volta 8 wake array de zero qualquer chave acorda, legitimo dorme', () => {
  const wake = (extra) => agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', ...extra }]).acordar_agente;
  for (const campo of ['qualquer', 'xyz', 'acao', 'decisao', 'metadados', 'parametros', 'extra', 'online', 'erro']) {
    assert.equal(wake({ [campo]: [0] }), true, `${campo} [0]`);
    assert.equal(wake({ [campo]: ['0'] }), true, `${campo} ["0"]`);
  }
  assert.equal(wake({ qualquer: { outra: [0] } }), true);
  assert.equal(wake({ qualquer: [['0']] }), true);
  assert.equal(wake({ titulo: 'ponto facultativo sexta' }), false);
  assert.equal(wake({ titulo: 'recesso amanha' }), false);
  assert.equal(wake({ titulo: 'folga coletiva amanha' }), false);
  assert.equal(wake({ decisao: ['manter'] }), false);
  assert.equal(wake({ decisao: ['banana'] }), true);
  assert.equal(wake({ qualquer: ['manter'] }), true);
});

test('volta 8 tracking foi corrigido e andamento com cliente nao alerta, negacao alerta', () => {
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
    'foi corrigido', 'foi resolvido', 'foi corrigida',
    'tracking foi corrigido', 'tracking foi resolvido',
    'aguardando aprovacao cliente', 'aguardando aprovacao do cliente',
    'in client review', 'client review pending',
  ]) assert.equal(alerta({ status }), false, status);
  for (const status of [
    'nao foi corrigido', 'nao foi resolvido',
    'tracking nao foi corrigido', 'aguardando aprovacao banana',
    'client review banana', 'in banana review',
  ]) assert.equal(alerta({ status }), true, status);
});

test('volta 8 falso positivo medido na fixture expandida', () => {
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

test('volta 8 documentos honestos em 7 sim e 8 parcial com fadiga sim nomeado', () => {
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
    path.join(raiz, 'docs/LISTA-MESTRA-FRENTE-B-VOLTA8-2026-12-18.md'),
    'utf8',
  );
  assert.match(lista, /Frente B volta 8/);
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
