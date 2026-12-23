'use strict';

// Testes da Frente B volta 6 de 18/12/2026. Auditor diferente fechou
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
function tmp() { return fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-trafego-frente-b6-')); }
function lerTudo(dir) {
  if (!fs.existsSync(dir)) return '';
  return fs.readdirSync(dir, { withFileTypes: true }).map((entrada) => {
    const alvo = path.join(dir, entrada.name);
    return entrada.isDirectory() ? lerTudo(alvo) : fs.readFileSync(alvo, 'utf8');
  }).join('\n');
}

test('volta 6 palavra sensivel com separador novo e leet euro bloqueia', () => {
  for (const separador of ['~', '+', '·', ',', ':', '|']) {
    for (const palavra of ['senha', 'token', 'codigo', 'password']) {
      const texto = `${palavra.split('').join(separador)} abc123`;
      assert.equal(textoContemSegredo(texto), true, texto);
    }
  }
  assert.equal(textoContemSegredo('s€nha abc123'), true);
  assert.equal(textoContemSegredo('s€nha banana'), true);
});

test('volta 6 plural e sinonimo com valor bloqueia, expirado e desconto de cupom passa', () => {
  const contextos = [
    'senhas', 'tokens', 'codigos', 'passwords', 'cupons', 'vouchers',
    'palavras passe', 'frases secretas', 'chaves seguranca',
    'chaves de seguranca', 'chave', 'chave mestra', 'chave descartavel',
    'chave entrada', 'chave de entrada', 'palavra entrada',
    'palavra de entrada', 'frase recuperacao', 'frase de recuperacao',
    'passkey', 'auth', 'acesso', 'credencial temporaria',
    'chave liberacao', 'chave de liberacao', 'backup codes',
    'recovery key', 'public key',
  ];
  for (const contexto of contextos) {
    assert.equal(textoContemSegredo(`${contexto} abc123`), true, contexto);
    assert.equal(textoContemSegredo(`${contexto} banana`), true, contexto);
    assert.ok(contemSegredo({ [contexto.replaceAll(' ', '_')]: 'banana' }), contexto);
  }
  for (const campo of ['codigos', 'cupons', 'vouchers', 'palavra_entrada', 'frase_recuperacao', 'backup_codes', 'public_key']) {
    assert.equal(contemSegredo({ [campo]: 'expirado' }), null, campo);
  }
  for (const texto of [
    'cupom expirado ABC123', 'cupom de desconto ABC123',
    'cupons expirados ABC123', 'desconto cupom ABC123',
    'voucher expirado ABC123', 'fator risco alto',
    'codigo produto azul', 'acesso portal', 'auth google',
    'chave pix cadastrada',
  ]) assert.equal(textoContemSegredo(texto), false, texto);
  // Expirado fora de cupom nao libera valor.
  assert.equal(textoContemSegredo('codigo expirado 123456'), true);
  assert.equal(textoContemSegredo('token expirado abc123'), true);
});

test('volta 6 URL rota nova com token e palavra em subdominio ou usuario bloqueia', () => {
  const rotas = [
    'pagamento', 'assinaturas', 'financeiro', 'pedido', 'pedidos',
    'compra', 'venda', 'portal', 'account', 'profile', 'customer',
    'user', 'order',
  ];
  for (const rota of rotas) {
    assert.equal(textoContemSegredo(`https://exemplo.com/${rota}/palavra`), true, rota);
    assert.equal(textoContemSegredo(`https://exemplo.com/${rota}/abc123`), true, rota);
    assert.equal(textoContemSegredo(`https://exemplo.com/${rota}/ajuda`), false, rota);
  }
  for (const url of [
    'https://palavra.exemplo.com/produto/azul',
    'https://redigido@example.com/produto/azul',
    'https://token.exemplo.com/produto',
    'https://redigido@example.com/inicio',
  ]) assert.equal(textoContemSegredo(url), true, url);
  for (const url of [
    'https://www.exemplo.com/produto/azul',
    'https://loja.exemplo.com/produto/azul',
    'https://api.exemplo.com/dados',
    'https://redigido@example.com/perfil',
    'https://redigido@example.com/inicio',
    'https://exemplo.com/produto/azul',
    'https://exemplo.com/acesso/portal',
    'https://exemplo.com/auth/google',
  ]) assert.equal(textoContemSegredo(url), false, url);
});

test('volta 6 segredo novo nao persiste nos 6 destinos', async () => {
  const dir = tmp();
  const fila = agente.criarFilaAprovacao(path.join(dir, 'fila.json'));
  const registro = agente.criarRegistroDecisao(path.join(dir, 'decisoes.jsonl'));
  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  const texto = 'backup codes abc123';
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

test('volta 6 coletor cabecalho moeda, reporting starts e ndjson em csv com erro claro', () => {
  for (const cabecalho of [
    'Valor gasto (R$)', 'Custo (R$)', 'Cost (USD)', 'Investimento (R$)',
    'Total cost (BRL)', 'Gasto total (R$)',
  ]) {
    const resultado = agente.importarTexto(`Data;${cabecalho}\n2026-12-17;10`, 'text/csv', 'google');
    assert.equal(resultado.metricas.length, 1, cabecalho);
    assert.equal(resultado.metricas[0].gasto_centavos, 1000, cabecalho);
    assert.equal(resultado.erros.length, 0, cabecalho);
  }
  for (const conteudo of [
    'Reporting starts;Amount spent\n2026-12-17;10',
    'Reporting starts,Amount spent\n2026-12-17,10',
  ]) {
    const resultado = agente.importarTexto(conteudo, 'text/csv', 'meta');
    assert.equal(resultado.metricas.length, 1, conteudo);
    assert.equal(resultado.metricas[0].gasto_centavos, 1000, conteudo);
    assert.equal(resultado.erros.length, 0, conteudo);
  }
  const ndjson = '{"data":"2026-12-17","plataforma":"google","campanha":"Busca","gasto":10}\n{"data":"2026-12-18","plataforma":"google","campanha":"Busca","gasto":20}';
  assert.throws(() => agente.importarTexto(ndjson, 'text/csv', 'google'), /NDJSON/);
  assert.throws(() => agente.importarTexto(ndjson, 'csv', 'google'), /NDJSON/);
});

test('volta 6 wake array de nulo qualquer chave e vazio acorda, feriado amanha dorme', () => {
  const wake = (extra) => agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', ...extra }]).acordar_agente;
  for (const campo of ['qualquer', 'xyz', 'acao', 'decisao', 'metadados', 'parametros', 'extra']) {
    assert.equal(wake({ [campo]: [null] }), true, `${campo} [null]`);
  }
  for (const campo of ['acao', 'decisao', 'metadados', 'parametros']) {
    for (const valor of [{}, []]) {
      assert.equal(wake({ [campo]: valor }), true, `${campo} ${JSON.stringify(valor)}`);
    }
  }
  assert.equal(wake({ titulo: 'feriado nacional amanha' }), false);
  assert.equal(wake({ titulo: 'feriado nacional' }), false);
});

test('volta 6 tracking resolvido e aguardando provado nao alerta, negacao alerta', () => {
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
    'erro resolvido', 'falha corrigida', 'bloqueio liberado',
    'problema resolvido', 'error resolved', 'issue fixed',
    'aguardando retorno', 'pending review', 'in review', 'waiting',
  ]) assert.equal(alerta({ status }), false, status);
  for (const status of ['erro', 'erro nao resolvido', 'falha nao corrigida', 'pending']) {
    assert.equal(alerta({ status }), true, status);
  }
});

test('volta 6 falso positivo medido na fixture expandida', () => {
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

test('volta 6 documentos honestos em 7 sim e 8 parcial com fadiga sim nomeado', () => {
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
    path.join(raiz, 'docs/LISTA-MESTRA-FRENTE-B-VOLTA6-2026-12-18.md'),
    'utf8',
  );
  assert.match(lista, /Frente B volta 6/);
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
