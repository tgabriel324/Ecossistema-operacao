'use strict';

// Testes da Frente B volta 7 de 18/12/2026. Auditor diferente fechou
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
function tmp() { return fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-trafego-frente-b7-')); }
function lerTudo(dir) {
  if (!fs.existsSync(dir)) return '';
  return fs.readdirSync(dir, { withFileTypes: true }).map((entrada) => {
    const alvo = path.join(dir, entrada.name);
    return entrada.isDirectory() ? lerTudo(alvo) : fs.readFileSync(alvo, 'utf8');
  }).join('\n');
}

test('volta 7 segredo plural e sinonimo novo com valor bloqueia, benigno passa', () => {
  const contextos = [
    'segredo', 'segredos', 'secrets', 'pins', 'OTPs',
    'private keys', 'api keys', 'secret keys', 'access keys',
    'master keys', 'recovery keys', 'session keys',
    'api secrets', 'client secrets', 'recovery codes',
    'palavra secreta', 'palavras secretas',
    'segredo cliente', 'segredos cliente', 'segredo do cliente',
  ];
  for (const contexto of contextos) {
    assert.equal(textoContemSegredo(`${contexto} abc123`), true, contexto);
    assert.equal(textoContemSegredo(`${contexto} banana`), true, contexto);
    assert.ok(contemSegredo({ [contexto.replaceAll(' ', '_')]: 'banana' }), contexto);
  }
  for (const campo of ['api_keys', 'credenciais', 'autenticacao']) {
    assert.ok(contemSegredo({ [campo]: 'banana' }), campo);
    assert.ok(contemSegredo({ [campo]: 'abc123' }), campo);
    assert.equal(contemSegredo({ [campo]: 'configurada' }), null, campo);
    assert.equal(contemSegredo({ [campo]: 'expirada' }), null, campo);
  }
  for (const texto of [
    'codigo desconto ABC123', 'codigo promocional ABC123',
    'codigo de desconto ABC123', 'desconto ABC123',
    'cupom vencido ABC123', 'voucher vencido ABC123',
    'cupons vencidos ABC123', 'chave fenda', 'chave casa',
    'chave de fenda', 'chave da casa', 'acesso livre',
    'tokens design', 'tokens de design', 'codigo fonte aberto',
    'segredo cliente', 'palavra secreta', 'private keys',
    'pins expirados',
  ]) assert.equal(textoContemSegredo(texto), false, texto);
  for (const texto of [
    'codigo vencido ABC123', 'token desconto ABC123',
    'chave fenda abc123', 'acesso livre abc123',
    'tokens design abc123', 'codigo fonte aberto abc123',
    'pins expirados 1234',
  ]) assert.equal(textoContemSegredo(texto), true, texto);
});

test('volta 7 URL subscription payments plano e plan com palavra bloqueia, publica passa', () => {
  const rotas = [
    'subscription', 'subscriptions', 'payments',
    'plano', 'planos', 'plan', 'plans',
  ];
  for (const rota of rotas) {
    assert.equal(textoContemSegredo(`https://exemplo.com/${rota}/palavra`), true, rota);
    assert.equal(textoContemSegredo(`https://exemplo.com/${rota}/banana`), true, rota);
    assert.equal(textoContemSegredo(`https://exemplo.com/${rota}/ajuda`), false, rota);
  }
  for (const url of [
    'https://exemplo.com/portal/noticias',
    'https://exemplo.com/profile/publico',
    'https://exemplo.com/customer/stories',
    'https://exemplo.com/user/guide',
    'https://exemplo.com/compra/guia',
    'https://exemplo.com/venda/guia',
    'https://exemplo.com/subscription/ajuda',
    'https://exemplo.com/plano/noticias',
  ]) assert.equal(textoContemSegredo(url), false, url);
});

test('volta 7 segredo novo nao persiste nos 6 destinos', async () => {
  const dir = tmp();
  const fila = agente.criarFilaAprovacao(path.join(dir, 'fila.json'));
  const registro = agente.criarRegistroDecisao(path.join(dir, 'decisoes.jsonl'));
  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  const texto = 'recovery codes abc123';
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

test('volta 7 coletor investimento total e familia com gasto correto ou erro claro', () => {
  const cabecalhos = [
    'Investimento total', 'Investimento total (R$)',
    'Investimento total (USD)', 'Investimento total (BRL)',
    'Investimento total (EUR)', 'Investimento total (GBP)',
    'Investimento total (JPY)', 'Investimento total em BRL',
    'Investimento total em euros', 'Total investimento',
    'Total investimento (R$)', 'Valor total gasto',
    'Valor total gasto (R$)', 'Ad spend', 'Ad spend (USD)',
    'Spend total', 'Total ad spend', 'Amount spent total',
    'Amount spent (total)', 'Total amount spent',
  ];
  for (const cabecalho of cabecalhos) {
    const resultado = agente.importarTexto(`Data;${cabecalho}\n2026-12-17;10`, 'text/csv', 'google');
    assert.equal(resultado.metricas.length, 1, cabecalho);
    assert.equal(resultado.metricas[0].gasto_centavos, 1000, cabecalho);
    assert.equal(resultado.erros.length, 0, cabecalho);
  }
  const semGasto = agente.importarTexto('Data;Coluna estranha\n2026-12-17;10', 'text/csv', 'google');
  assert.equal(semGasto.metricas.length, 0);
  assert.match(semGasto.erros[0].erro, /coluna de gasto nao reconhecida/);
  const zero = agente.importarTexto('Data;Investimento total\n2026-12-17;0', 'text/csv', 'google');
  assert.equal(zero.metricas[0].gasto_centavos, 0);
});

test('volta 7 wake array de false qualquer chave acorda, legitimo dorme', () => {
  const wake = (extra) => agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', ...extra }]).acordar_agente;
  for (const campo of ['qualquer', 'xyz', 'acao', 'decisao', 'metadados', 'parametros', 'extra', 'online', 'erro']) {
    assert.equal(wake({ [campo]: [false] }), true, `${campo} [false]`);
  }
  assert.equal(wake({ qualquer: { outra: [false] } }), true);
  assert.equal(wake({ qualquer: [[false]] }), true);
  assert.equal(wake({ titulo: 'feriado municipal amanha' }), false);
  assert.equal(wake({ titulo: 'ponto facultativo amanha' }), false);
  assert.equal(wake({ parametros: { periodo: 'diario' } }), false);
  assert.equal(wake({ parametros: 'periodo diario' }), false);
  assert.equal(wake({ decisao: 'manter' }), false);
  assert.equal(wake({ titulo: 'decisao manter' }), false);
  assert.equal(wake({ parametros: {} }), true);
  assert.equal(wake({ decisao: 'banana' }), true);
});

test('volta 7 tracking resolvido e andamento com cliente nao alerta, negacao alerta', () => {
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
    'falha ja corrigida', 'bloqueio ja liberado',
    'error has been resolved', 'issue has been fixed',
    'aguardando retorno cliente', 'aguardando retorno do cliente',
    'pending client review', 'awaiting review', 'under review',
    'waiting for client', 'waiting for client review',
  ]) assert.equal(alerta({ status }), false, status);
  for (const status of [
    'pending', 'awaiting', 'under', 'waiting for banana',
    'error has not been resolved', 'falha ja nao corrigida',
    'issue has not been fixed',
  ]) assert.equal(alerta({ status }), true, status);
});

test('volta 7 falso positivo medido na fixture expandida', () => {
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

test('volta 7 documentos honestos em 7 sim e 8 parcial com fadiga sim nomeado', () => {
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
    path.join(raiz, 'docs/LISTA-MESTRA-FRENTE-B-VOLTA7-2026-12-18.md'),
    'utf8',
  );
  assert.match(lista, /Frente B volta 7/);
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
