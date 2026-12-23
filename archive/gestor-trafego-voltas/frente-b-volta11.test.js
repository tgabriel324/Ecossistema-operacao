'use strict';

// Testes da Frente B volta 11 de 18/12/2026. Auditor diferente fechou
// 7 sim e 8 parcial, com detector de fadiga sim nomeado. Regra
// estrutural, nao lista de frase: conector, valor antes, enchimento
// de estado, colado, uso unico, plural e camelCase sao a mesma
// familia. Segredos sao fixtures falsas. Quem corrigiu nao muda
// parcial para sim sozinho e nao declara conclusao total.

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const agente = require('../src');
const { textoContemSegredo, contemSegredo } = require('../src/utils');

const raiz = path.join(__dirname, '..');
const metricas = JSON.parse(fs.readFileSync(path.join(raiz, 'fixtures/metricas.json'), 'utf8')).metricas;
function tmp() { return fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-trafego-frente-b11-')); }
function lerTudo(dir) {
  if (!fs.existsSync(dir)) return '';
  return fs.readdirSync(dir, { withFileTypes: true }).map((entrada) => {
    const alvo = path.join(dir, entrada.name);
    return entrada.isDirectory() ? lerTudo(alvo) : fs.readFileSync(alvo, 'utf8');
  }).join('\n');
}

test('volta 11 segredo conector destinado referentes sobre e referente nao esconde valor', () => {
  for (const contexto of [
    'link destinado a recuperacao', 'link destinado ao acesso',
    'dados referentes a pagamento', 'dados referente ao pagamento',
    'link sobre acesso', 'dados sobre pagamento',
    'url referente a acesso', 'endereco destinado ao login',
    'payment referentes a details', 'recovery sobre words',
    'frase referente a carteira', 'link acesso destinado a',
    'dados pagamento referentes a', 'link temporario sobre',
  ]) {
    assert.equal(textoContemSegredo(`${contexto} banana`), true, contexto);
    assert.equal(textoContemSegredo(`${contexto} abc123`), true, contexto);
  }
  for (const texto of [
    'link destinado a acesso', 'dados referentes a pagamento expirado',
    'link sobre acesso expirado', 'link acesso destinado ao cliente',
    'dados pagamento referentes ao cliente',
  ]) assert.equal(textoContemSegredo(texto), false, texto);
});

test('volta 11 segredo valor antes do par e depois de enchimento de estado bloqueia', () => {
  for (const texto of [
    'banana link temporario', 'banana dados pagamento',
    'banana url privada', 'banana payment details',
    'banana recovery words', 'banana links temporarios',
    'banana expirado link temporario',
    'link temporario expirado ontem registrado hoje banana',
    'dados pagamento configurado registrado atualizado confirmado banana',
    'token expirado banana', 'banana token',
  ]) assert.equal(textoContemSegredo(texto), true, texto);
  for (const texto of [
    'cliente link temporario', 'relatorio link acesso portal registrado',
    'token expirado na leitura anterior',
    'senha expirada e trocada pelo cliente',
    'link temporario expirado ontem registrado hoje',
  ]) assert.equal(textoContemSegredo(texto), false, texto);
});

test('volta 11 segredo colado uso unico e plural links acessos bloqueia', () => {
  for (const contexto of [
    'linktemporario', 'urlprivada', 'dadospagamento',
    'paymentdetails', 'recoverywords', 'temporariolink',
    'privadaurl', 'pagamentodados', 'detailspayment', 'wordsrecovery',
    'link uso unico', 'link de uso unico', 'link uso temporario',
    'url uso unico', 'acessos de uso unico', 'uso unico link',
    'links temporarios', 'links de acesso', 'acessos temporarios',
    'urls privadas', 'links privados', 'acessos privados',
    'enderecos temporarios', 'links acessos',
  ]) {
    assert.equal(textoContemSegredo(`${contexto} banana`), true, contexto);
    assert.equal(textoContemSegredo(contexto), false, contexto);
    assert.equal(textoContemSegredo(`${contexto} expirado`), false, contexto);
  }
});

test('volta 11 campo camelCase e plural com valor bloqueia, estado passa', () => {
  for (const campo of [
    'linkTemporario', 'temporarioLink', 'urlPrivada', 'paymentDetails',
    'detailsPayment', 'backupWord', 'carteiraFrase', 'urlOneTime',
    'signInEndereco', 'enderecoSignIn', 'links_temporarios',
    'urls_privadas', 'LinkTemporario', 'UrlPrivada', 'PaymentDetails',
    'linktemporario', 'urlprivada', 'dadospagamento',
    'paymentdetails', 'recoverywords', 'acessos_temporarios',
    'linksAcesso',
  ]) {
    assert.ok(contemSegredo({ [campo]: 'banana' }), campo);
    assert.ok(contemSegredo({ [campo]: 'abc123' }), campo);
    assert.equal(contemSegredo({ [campo]: 'expirado' }), null, campo);
    assert.equal(contemSegredo({ [campo]: 'configurado' }), null, campo);
  }
});

test('volta 11 benigno chave boca tokens design e link portal registrado passa', () => {
  for (const texto of [
    'chave boca ajustavel', 'chave boca fixa',
    'chave de boca ajustavel', 'chave de boca fixa',
    'tokens tipografia serifada', 'tokens cor primaria',
    'tokens de cor primaria', 'link acesso portal registrado',
    'link de acesso ao portal registrado',
  ]) assert.equal(textoContemSegredo(texto), false, texto);
  for (const texto of [
    'chave boca ajustavel banana', 'chave boca fixa banana',
    'tokens tipografia serifada banana', 'tokens cor primaria banana',
    'link acesso portal registrado banana',
  ]) assert.equal(textoContemSegredo(texto), true, texto);
});

test('volta 11 URL camelCase restrita bloqueia, quinzenal e bimestral passa', () => {
  for (const rota of [
    'userAdmin', 'profileAdmin', 'customerPrivate',
    'paymentsCheckout', 'planoContrato', 'UserAdmin',
    'profilePrivado', 'contaPerfil',
  ]) assert.equal(textoContemSegredo(`https://exemplo.com/${rota}`), true, rota);
  for (const rota of [
    'subscription/quinzenal', 'plano/quinzenal',
    'subscription/bimestral', 'plano/bimestral',
    'planos/quinzenal', 'subscription/quinzenais',
    'plano/bimestrais',
  ]) assert.equal(textoContemSegredo(`https://exemplo.com/${rota}`), false, rota);
  assert.equal(textoContemSegredo('https://exemplo.com/subscription/banana'), true);
});

test('volta 11 segredo estrutural nao persiste nos 6 destinos', async () => {
  const dir = tmp();
  const fila = agente.criarFilaAprovacao(path.join(dir, 'fila.json'));
  const registro = agente.criarRegistroDecisao(path.join(dir, 'decisoes.jsonl'));
  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  const texto = 'dados referentes a pagamento banana';
  assert.throws(() => agente.relatorio(metricas, 'diario', { leitura: texto }), /segredo/);
  assert.throws(() => fila.adicionar({ tipo: 'relatorio', titulo: 'relatorio interno', detalhe: texto, valor_centavos: 0 }), /segredo/);
  assert.throws(() => registro.registrar({ decisao: 'manter', motivo: texto }), /segredo/);
  assert.throws(() => agente.avaliarWake([{ id: 'w', tipo: 'erro', titulo: 'falha', detalhe: texto }]), /segredo/);
  assert.throws(() => auto.propor({ causa: texto, ocorrencias: 3, peca_proposta: 'checklist interno' }), /segredo/);
  const coleta = await agente.coletarTodas({
    google: { cliente: { buscarMetricas: async () => { throw new Error(`falha ${texto}`); } } },
    meta: { fixture: [metricas[1]] },
  });
  assert.equal(JSON.stringify(coleta).includes('banana'), false);
  assert.equal(fila.listar().length, 0);
  assert.equal(registro.listar().length, 0);
  assert.equal(lerTudo(dir).includes('banana'), false);
  fs.rmSync(dir, { recursive: true, force: true });
});

test('volta 11 coletor campo numerico estrutural objeto array negativo abc e erro claro', () => {
  const importar = (linha) => agente.importarTexto(
    JSON.stringify([linha]), 'application/json', 'google',
  );
  for (const campo of [
    'ctr_medio', 'alcance_unico', 'conversoes_unicas',
    'total_conversions', 'conversion_rate', 'impressoes', 'cliques',
    'leads', 'vendas_totais', 'impressoes_totais', 'cliques_totais',
    'leads_totais',
  ]) {
    for (const valor of [{}, { total: 5 }, [1], 'abc', 'N/A']) {
      const resultado = importar({ data: '2026-12-17', gasto: 10, [campo]: valor });
      assert.equal(resultado.metricas.length, 0, `${campo} ${JSON.stringify(valor)}`);
      assert.match(resultado.erros[0].erro, /valor invalido/, `${campo} ${JSON.stringify(valor)}`);
    }
    for (const valor of [-1, '-1']) {
      const resultado = importar({ data: '2026-12-17', gasto: 10, [campo]: valor });
      assert.equal(resultado.metricas.length, 0, `${campo} ${valor}`);
      assert.match(resultado.erros[0].erro, /valor negativo/, `${campo} ${valor}`);
    }
    const valido = importar({ data: '2026-12-17', gasto: 10, [campo]: 5 });
    assert.equal(valido.metricas.length, 1, campo);
    assert.equal(valido.erros.length, 0, campo);
  }
  assert.equal(importar({ data: '2026-12-17', gasto: 10, vendas_totais: 5 }).metricas[0].vendas, 5);
  assert.equal(importar({ data: '2026-12-17', gasto: 10, impressoes_totais: 7 }).metricas[0].impressoes, 7);
});

test('volta 11 coletor gasto fracionario duplicado divergente e unitario e erro claro', () => {
  const importar = (linha) => agente.importarTexto(
    JSON.stringify([linha]), 'application/json', 'google',
  );
  for (const valor of [100.5, '100,5', '100.5']) {
    const resultado = importar({ data: '2026-12-17', gasto_centavos: valor });
    assert.equal(resultado.metricas.length, 0, String(valor));
    assert.match(resultado.erros[0].erro, /fracionario/, String(valor));
  }
  assert.equal(importar({ data: '2026-12-17', gasto_centavos: 1000 }).metricas[0].gasto_centavos, 1000);
  for (const linha of [
    { data: '2026-12-17', gasto: 10, custo: 20 },
    { data: '2026-12-17', gasto: 10, gasto_centavos: 2000 },
    { data: '2026-12-17', investimento: 10, despesa: 20 },
  ]) {
    const resultado = importar(linha);
    assert.equal(resultado.metricas.length, 0, JSON.stringify(linha));
    assert.match(resultado.erros[0].erro, /gasto duplicado divergente/, JSON.stringify(linha));
  }
  assert.equal(importar({ data: '2026-12-17', gasto: 10, custo: 10 }).metricas.length, 1);
  const csvDuplicado = agente.importarTexto('Data;Gasto;Gasto\n2026-12-17;10;20', 'text/csv', 'google');
  assert.equal(csvDuplicado.metricas.length, 0);
  assert.match(csvDuplicado.erros[0].erro, /gasto duplicado divergente/);
  assert.equal(agente.importarTexto('Data;Gasto;Gasto\n2026-12-17;10;10', 'text/csv', 'google').metricas.length, 1);
  for (const cabecalho of [
    'Custo por anuncio', 'Valor investido por anuncio',
    'Custo unitario anuncio', 'Valor investido unitario',
    'Investimento por anuncio', 'Gasto por anuncio',
  ]) {
    const resultado = agente.importarTexto(`Data;${cabecalho}\n2026-12-17;10`, 'text/csv', 'google');
    assert.equal(resultado.metricas.length, 0, cabecalho);
    assert.match(resultado.erros[0].erro, /unitario nao e gasto total/, cabecalho);
  }
});

test('volta 11 coletor cabecalho publicidade midia paga e data com ponto importa', () => {
  for (const cabecalho of [
    'Despesas totais anuncios', 'Despesas totais com anuncios',
    'Gasto publicidade', 'Investimento publicidade',
    'Custo publicidade', 'Gasto com publicidade',
    'Valor investido midia paga', 'Valor investido em midia paga',
  ]) {
    const resultado = agente.importarTexto(`Data;${cabecalho}\n2026-12-17;10`, 'text/csv', 'google');
    assert.equal(resultado.metricas.length, 1, cabecalho);
    assert.equal(resultado.metricas[0].gasto_centavos, 1000, cabecalho);
    assert.equal(resultado.erros.length, 0, cabecalho);
  }
  const importar = (linha) => agente.importarTexto(
    JSON.stringify([linha]), 'application/json', 'google',
  );
  assert.equal(importar({ data: '17.12.2026', gasto: 10 }).metricas[0].data, '2026-12-17');
  const csv = agente.importarTexto('Data;Gasto\n17.12.2026;10', 'text/csv', 'google');
  assert.equal(csv.metricas[0].data, '2026-12-17');
  assert.equal(importar({ data: '32.12.2026', gasto: 10 }).metricas.length, 0);
});

test('volta 11 wake nenhumas em qualquer chave acorda, festa empresa sexta dorme', () => {
  const wake = (extra) => agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', ...extra }]).acordar_agente;
  for (const extra of [
    { decisao: ['nenhumas'] }, { qualquer: ['nenhumas'] },
    { qualquer: ['nenhuns'] }, { parametros: ['nenhumas'] },
    { titulo: ['nenhumas'] }, { qualquer: [['nenhumas']] },
    { qualquer: { outra: ['nenhumas'] } },
    { qualquer: ['diario', 'nenhumas'] },
    { qualquer: ['nenhumas', 'manter'] },
  ]) assert.equal(wake(extra), true, JSON.stringify(extra));
  assert.equal(wake({ decisao: ['nenhumas decisoes'] }), false);
  assert.equal(wake({ decisao: ['nenhuma decisao'] }), false);
  assert.equal(wake({ titulo: 'festa empresa sexta' }), false);
  assert.equal(wake({ titulo: 'festa da empresa sexta' }), false);
  assert.equal(wake({ titulo: 'festa empresa quente' }), true);
  assert.equal(wake({ titulo: 'empresa bloqueada' }), true);
});

test('volta 11 tracking ator e objeto estruturais nao alerta, desconhecido alerta', () => {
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
    'aguardando feedback anunciante', 'em aprovacao anunciante',
    'em aprovacao pelo anunciante', 'waiting advertiser approval',
    'waiting for advertiser approval', 'aguardando validacao cliente',
    'em conferencia cliente', 'waiting customer confirmation',
    'waiting for customer confirmation', 'aguardando confirmacao cliente',
    'aguardando feedback conta', 'aguardando feedback da conta',
    'em aprovacao empresa', 'em aprovacao pela empresa',
  ]) assert.equal(alerta({ status }), false, status);
  for (const status of [
    'aguardando feedback banana', 'waiting banana approval',
    'em aprovacao banana', 'aguardando validacao banana',
    'nao aguardando feedback anunciante',
    'erro aguardando feedback anunciante',
  ]) assert.equal(alerta({ status }), true, status);
});

test('volta 11 falso positivo medido na fixture expandida', () => {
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

test('volta 11 documentos honestos em 7 sim e 8 parcial com fadiga sim nomeado', () => {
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
    path.join(raiz, 'docs/LISTA-MESTRA-FRENTE-B-VOLTA11-2026-12-18.md'),
    'utf8',
  );
  assert.match(lista, /Frente B volta 11/);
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
