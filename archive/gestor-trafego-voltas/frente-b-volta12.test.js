'use strict';

// Testes da Frente B volta 12 de 18/12/2026. Auditor diferente fechou
// 7 sim e 8 parcial, com detector de fadiga sim nomeado. Regra
// estrutural, nao lista de frase: conector pertinente, voltado,
// direcionado, destino e fins, qualificador descartavel, efemero,
// provisorio e passageiro, cabeca publica com restrita depois em
// URL, campo numerico de receita e afins, receita duplicada e
// nenhumas com pontuacao sao a mesma familia das voltas anteriores.
// Segredos sao fixtures falsas. Quem corrigiu nao muda parcial para
// sim sozinho e nao declara conclusao total.

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const agente = require('../src');
const { textoContemSegredo, contemSegredo } = require('../src/utils');

const raiz = path.join(__dirname, '..');
const metricas = JSON.parse(fs.readFileSync(path.join(raiz, 'fixtures/metricas.json'), 'utf8')).metricas;
function tmp() { return fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-trafego-frente-b12-')); }
function lerTudo(dir) {
  if (!fs.existsSync(dir)) return '';
  return fs.readdirSync(dir, { withFileTypes: true }).map((entrada) => {
    const alvo = path.join(dir, entrada.name);
    return entrada.isDirectory() ? lerTudo(alvo) : fs.readFileSync(alvo, 'utf8');
  }).join('\n');
}

test('volta 12 segredo conector pertinente voltado direcionado destino e fins nao esconde valor', () => {
  for (const contexto of [
    'link pertinentes a acesso', 'link pertinente a acesso',
    'links pertinentes a acesso', 'dados pertinentes a pagamento',
    'link voltado para acesso', 'links voltados para acesso',
    'dados voltados para pagamento', 'link direcionado para acesso',
    'links direcionados para acesso', 'dados direcionados para pagamento',
    'link com destino a acesso', 'links com destino a acesso',
    'dados com destino a pagamento', 'link para fins de acesso',
    'link para fim de acesso', 'links para fins de acesso',
    'dados para fins de pagamento', 'dados para fim de pagamento',
    'url direcionada para acesso', 'urls direcionadas para acesso',
    'endereco voltado para login', 'frase pertinentes a carteira',
    'payment pertinentes a details', 'recovery voltados para words',
    'link acesso pertinentes a', 'dados pagamento voltados para',
    'link temporario direcionados para', 'banana dados pertinentes a pagamento',
  ]) {
    assert.equal(textoContemSegredo(`${contexto} banana`), true, contexto);
    assert.equal(textoContemSegredo(`${contexto} abc123`), true, contexto);
  }
  for (const texto of [
    'link pertinentes a acesso expirado',
    'dados para fins de pagamento expirado',
    'link voltado para acesso', 'dados com destino a pagamento expirado',
  ]) assert.equal(textoContemSegredo(texto), false, texto);
});

test('volta 12 segredo link e url descartavel efemero provisorio e passageiro bloqueia', () => {
  for (const contexto of [
    'link descartavel', 'url descartavel', 'link efemero', 'url efemera',
    'link provisorio', 'url provisoria', 'link passageiro',
    'url passageira', 'links descartaveis', 'urls efemeras',
    'links provisorios', 'urls passageiras', 'acesso descartavel',
    'endereco provisorio', 'descartavel link', 'efemera url',
  ]) {
    assert.equal(textoContemSegredo(`${contexto} banana`), true, contexto);
    assert.equal(textoContemSegredo(contexto), false, contexto);
    assert.equal(textoContemSegredo(`${contexto} expirado`), false, contexto);
  }
});

test('volta 12 campo camelCase descartavel e afins com valor bloqueia, estado passa', () => {
  for (const campo of [
    'linkDescartavel', 'descartavelLink', 'urlDescartavel',
    'linkEfemero', 'urlEfemera', 'efemeroLink', 'linkProvisorio',
    'urlProvisoria', 'provisorioLink', 'linkPassageiro',
    'urlPassageira', 'passageiroUrl', 'linksDescartaveis',
    'urlsEfemeras', 'link_descartavel', 'url_provisoria',
    'LinkDescartavel', 'UrlEfemera',
  ]) {
    assert.ok(contemSegredo({ [campo]: 'banana' }), campo);
    assert.ok(contemSegredo({ [campo]: 'abc123' }), campo);
    assert.equal(contemSegredo({ [campo]: 'expirado' }), null, campo);
    assert.equal(contemSegredo({ [campo]: 'configurado' }), null, campo);
  }
});

test('volta 12 benigno chave allen tokens design link sistema senha recomendada e url removida passa', () => {
  for (const texto of [
    'chave allen sextavada', 'chave allen sextavada registrada',
    'tokens espacamento layout', 'tokens de espacamento layout',
    'tokens fonte titulo', 'tokens de fonte titulo',
    'link acesso sistema registrado', 'link de acesso ao sistema registrado',
    'senha forte recomendada', 'url privada removida',
  ]) assert.equal(textoContemSegredo(texto), false, texto);
  for (const texto of [
    'chave allen sextavada banana', 'tokens espacamento layout banana',
    'tokens fonte titulo banana', 'link acesso sistema registrado banana',
    'senha forte recomendada banana', 'url privada removida banana',
  ]) assert.equal(textoContemSegredo(texto), true, texto);
  for (const campo of ['chavePrivada', 'tokenAcesso', 'senhaTemporaria']) {
    assert.equal(contemSegredo({ [campo]: 'expirado' }), null, campo);
    assert.equal(contemSegredo({ [campo]: 'removido' }), null, campo);
    assert.ok(contemSegredo({ [campo]: 'banana' }), campo);
    assert.ok(contemSegredo({ [campo]: 'abc123' }), campo);
  }
});

test('volta 12 URL cabeca publica com restrita depois bloqueia, legitima passa', () => {
  for (const rota of [
    'noticiasAdmin', 'blogAdmin', 'artigoAdmin', 'paginaAdmin',
    'homeAdmin', 'siteAdmin', 'lojaAdmin', 'produtoAdmin',
    'servicoAdmin', 'noticiasPrivate', 'blogPrivate',
    'artigoCheckout', 'paginaContrato', 'homePrivate',
    'siteCheckout', 'lojaContrato', 'produtoPrivate',
    'servicoCheckout', 'NoticiasAdmin', 'blogPrivado',
    'sitePrivado', 'lojaPrivada', 'paginaPrivada',
    'produtoContrato', 'servicosAdmin', 'produtosAdmin',
    'noticiasCheckout', 'noticias/admin', 'blog-private',
  ]) assert.equal(textoContemSegredo(`https://exemplo.com/${rota}`), true, rota);
  for (const rota of [
    'plano/trimestral', 'plano/trimestrais', 'subscription/trimestral',
    'subscription/trimestrais', 'plano/semestral', 'plano/semestrais',
    'subscription/semestral', 'subscription/semestrais',
    'plano/mensal', 'plano/mensais', 'subscription/mensal',
    'subscription/mensais', 'profile/public', 'user/manual',
    'servicos/consultoria', 'sobre/empresa', 'servico/consultoria',
    'profile/publico', 'noticias', 'blog/artigo', 'loja/produto',
  ]) assert.equal(textoContemSegredo(`https://exemplo.com/${rota}`), false, rota);
  assert.equal(textoContemSegredo('https://exemplo.com/subscription/banana'), true);
  assert.equal(textoContemSegredo('https://exemplo.com/profile/banana'), true);
  assert.equal(textoContemSegredo('https://exemplo.com/servicos/banana'), true);
});

test('volta 12 segredo estrutural nao persiste nos 6 destinos', async () => {
  const dir = tmp();
  const fila = agente.criarFilaAprovacao(path.join(dir, 'fila.json'));
  const registro = agente.criarRegistroDecisao(path.join(dir, 'decisoes.jsonl'));
  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  const texto = 'dados pertinentes a pagamento banana';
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

test('volta 12 coletor campo numerico receita ticket cliques alcance usuarios sessoes pedidos e erro claro', () => {
  const importar = (linha) => agente.importarTexto(
    JSON.stringify([linha]), 'application/json', 'google',
  );
  for (const campo of [
    'receita_total', 'revenue_total', 'valor_conversao_total',
    'ticket_medio', 'cliques_link', 'link_clicks', 'reach_unique',
    'unique_reach', 'usuarios_unicos', 'sessoes', 'pedidos_totais',
    'sessoes_totais', 'pedidos', 'faturamento_total',
  ]) {
    for (const valor of [{}, { total: 5 }, [1], 'abc', 'N/A', null]) {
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
  assert.equal(importar({ data: '2026-12-17', gasto: 10, receita_total: 100 }).metricas[0].receita_centavos, 10000);
  assert.equal(importar({ data: '2026-12-17', gasto: 10, revenue_total: 100 }).metricas[0].receita_centavos, 10000);
  assert.equal(importar({ data: '2026-12-17', gasto: 10, valor_conversao_total: 100 }).metricas[0].receita_centavos, 10000);
  assert.equal(importar({ data: '2026-12-17', gasto: 10, cliques_link: 7 }).metricas[0].cliques, 7);
  assert.equal(importar({ data: '2026-12-17', gasto: 10, link_clicks: 7 }).metricas[0].cliques, 7);
  assert.equal(importar({ data: '2026-12-17', gasto: 10, pedidos_totais: 3 }).metricas[0].vendas, 3);
  const csv = agente.importarTexto(
    'Data;Gasto;Receita total;Ticket medio;Pedidos totais\n2026-12-17;10;100;50;2',
    'text/csv', 'google',
  );
  assert.equal(csv.metricas.length, 1);
  assert.equal(csv.metricas[0].receita_centavos, 10000);
  assert.equal(csv.metricas[0].vendas, 2);
});

test('volta 12 coletor receita duplicada divergente e erro claro, igual passa', () => {
  const importar = (linha) => agente.importarTexto(
    JSON.stringify([linha]), 'application/json', 'google',
  );
  for (const linha of [
    { data: '2026-12-17', gasto: 10, receita: 100, faturamento: 200 },
    { data: '2026-12-17', gasto: 10, receita: 100, receita_total: 200 },
    { data: '2026-12-17', gasto: 10, receita_centavos: 10000, receita: 200 },
    { data: '2026-12-17', gasto: 10, revenue: 100, receita: 200 },
    { data: '2026-12-17', gasto: 10, valor_conversao: 100, receita: 200 },
    { data: '2026-12-17', gasto: 10, receita_total: 100, revenue_total: 200 },
  ]) {
    const resultado = importar(linha);
    assert.equal(resultado.metricas.length, 0, JSON.stringify(linha));
    assert.match(resultado.erros[0].erro, /receita duplicada divergente/, JSON.stringify(linha));
  }
  assert.equal(importar({ data: '2026-12-17', gasto: 10, receita: 100, faturamento: 100 }).metricas.length, 1);
  assert.equal(importar({ data: '2026-12-17', gasto: 10, receita_centavos: 10000, receita_total: 100 }).metricas[0].receita_centavos, 10000);
  assert.equal(importar({ data: '2026-12-17', gasto: 10, receita_centavos: null }).metricas.length, 1);
  const csvDuplicado = agente.importarTexto('Data;Gasto;Receita;Receita\n2026-12-17;10;100;200', 'text/csv', 'google');
  assert.equal(csvDuplicado.metricas.length, 0);
  assert.match(csvDuplicado.erros[0].erro, /receita duplicada divergente/);
  assert.equal(agente.importarTexto('Data;Gasto;Receita;Receita\n2026-12-17;10;100;100', 'text/csv', 'google').metricas.length, 1);
});

test('volta 12 wake nenhumas com pontuacao e titulo nenhumas acorda sem erro, frase provada dorme', () => {
  const wake = (extra) => agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', ...extra }]).acordar_agente;
  for (const extra of [
    { decisao: ['nenhumas.'] }, { decisao: ['nenhumas,'] },
    { decisao: ['nenhumas!'] }, { decisao: ['nenhumas?'] },
    { decisao: ['(nenhumas)'] }, { decisao: 'nenhumas.' },
    { qualquer: ['nenhumas:'] }, { qualquer: ['"nenhumas"'] },
    { titulo: 'nenhumas' }, { titulo: 'nenhumas.' },
    { titulo: 'Nenhumas' }, { decisao: ['nenhuns.'] },
    { titulo: ['nenhumas.'] }, { qualquer: [['nenhumas.']] },
  ]) assert.equal(wake(extra), true, JSON.stringify(extra));
  for (const extra of [
    { decisao: ['nenhumas decisoes pendentes'] },
    { titulo: 'nenhumas decisoes pendentes' },
    { titulo: 'nenhumas alteracoes hoje' },
    { decisao: ['nenhumas alteracoes hoje'] },
    { titulo: 'nenhuma decisao pendente' },
    { decisao: ['nenhumas decisoes'] },
  ]) assert.equal(wake(extra), false, JSON.stringify(extra));
});

test('volta 12 tracking ator gestor agencia responsavel suporte plataforma e meta nao alerta', () => {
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
    'aguardando feedback gestor', 'em aprovacao agencia',
    'waiting agency approval', 'aguardando validacao responsavel',
    'aguardando retorno suporte', 'pending agency review',
    'awaiting platform approval', 'em analise plataforma',
    'aguardando aprovacao meta', 'em andamento cliente',
    'in progress client', 'aguardando feedback do gestor',
    'em aprovacao pela agencia', 'waiting for agency approval',
    'aguardando validacao do responsavel',
    'aguardando retorno do suporte', 'awaiting meta approval',
    'em analise pela plataforma', 'aguardando aprovacao da meta',
    'em andamento pelo cliente', 'in progress with client',
    'pending platform review', 'em analise meta',
  ]) assert.equal(alerta({ status }), false, status);
  for (const status of [
    'aguardando feedback banana', 'em aprovacao banana',
    'waiting banana approval', 'pending banana review',
    'em analise banana', 'em andamento banana',
    'in progress banana', 'nao aguardando feedback gestor',
    'erro em aprovacao agencia',
  ]) assert.equal(alerta({ status }), true, status);
});

test('volta 12 falso positivo medido na fixture expandida', () => {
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

test('volta 12 documentos honestos em 7 sim e 8 parcial com fadiga sim nomeado', () => {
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
    path.join(raiz, 'docs/LISTA-MESTRA-FRENTE-B-VOLTA12-2026-12-18.md'),
    'utf8',
  );
  assert.match(lista, /Frente B volta 12/);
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
