'use strict';

// Testes da Frente B volta 13 de 18/12/2026. Auditor diferente fechou
// 7 sim e 8 parcial, com detector de fadiga sim nomeado. Regra
// estrutural, nao lista de frase: conector de finalidade, qualificador
// descartavel, posicao da rota restrita na URL, campo numerico com
// cara de metrica, negacao generica no wake e espera, objeto e ator
// no tracking sao a mesma familia das voltas anteriores. Segredos sao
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
function tmp() { return fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-trafego-frente-b13-')); }
function lerTudo(dir) {
  if (!fs.existsSync(dir)) return '';
  return fs.readdirSync(dir, { withFileTypes: true }).map((entrada) => {
    const alvo = path.join(dir, entrada.name);
    return entrada.isDirectory() ? lerTudo(alvo) : fs.readFileSync(alvo, 'utf8');
  }).join('\n');
}

test('volta 13 segredo conector concernente alusivo tocante visando finalidade efeito relacao e purpose nao esconde valor', () => {
  for (const contexto of [
    'dados concernentes a pagamento', 'dados concernente a pagamento',
    'dados alusivos a pagamento', 'dados alusivo a pagamento',
    'dados tocantes a pagamento', 'dados tocante a pagamento',
    'dados visando pagamento', 'dados com finalidade de pagamento',
    'dados para efeito de pagamento', 'dados em relacao a pagamento',
    'endereco concernente a login', 'frase concernente a carteira',
    'payment concernente a details', 'recovery concernentes a words',
    'link for the purpose of access', 'dados atinentes a pagamento',
    'dados associados a pagamento', 'dados vinculados a pagamento',
    'dados objetivando pagamento', 'link concernente a acesso',
    'link visando acesso', 'dados pagamento concernentes a',
  ]) {
    assert.equal(textoContemSegredo(`${contexto} banana`), true, contexto);
    assert.equal(textoContemSegredo(`${contexto} abc123`), true, contexto);
  }
  for (const texto of [
    'link concernente a acesso expirado',
    'link visando acesso expirado',
    'link concernente a acesso revogado',
    'link concernente a acesso usado',
    'link concernente a acesso antigo',
    'link concernente a acesso removido',
    'link concernente a acesso inativo',
    'dados em relacao a pagamento expirado',
    'dados com finalidade de pagamento expirado',
    'dados tocantes a pagamento expirado',
  ]) {
    assert.equal(textoContemSegredo(texto), false, texto);
    assert.equal(textoContemSegredo(`${texto} banana`), true, texto);
  }
});

test('volta 13 segredo descartavel perecivel volatil transitorio momentaneo fugaz expiravel e duracao curta bloqueia', () => {
  for (const contexto of [
    'link perecivel', 'url perecivel', 'link volatil', 'url volatil',
    'link transitorio', 'url transitoria', 'link momentaneo',
    'url momentanea', 'link fugaz', 'url fugaz', 'link expiravel',
    'url expiravel', 'link de curta duracao', 'link validade curta',
    'link validade limitada', 'endereco perecivel', 'expiring link',
    'short lived link', 'time limited link', 'limited time link',
    'links pereciveis', 'urls volateis', 'acesso perecivel',
    'perecivel link', 'volatil url', 'link fugidio', 'link interino',
  ]) {
    assert.equal(textoContemSegredo(`${contexto} banana`), true, contexto);
    assert.equal(textoContemSegredo(`${contexto} abc123`), true, contexto);
    assert.equal(textoContemSegredo(contexto), false, contexto);
    assert.equal(textoContemSegredo(`${contexto} expirado`), false, contexto);
    assert.equal(textoContemSegredo(`${contexto} expirado banana`), true, contexto);
  }
});

test('volta 13 campo camelCase descartavel com valor bloqueia, estado passa sem assimetria', () => {
  for (const campo of [
    'linkPerecivel', 'perecivelLink', 'urlVolatil', 'volatilUrl',
    'linkTransitorio', 'urlTransitoria', 'linkMomentaneo',
    'urlMomentanea', 'linkFugaz', 'linkExpiravel', 'urlExpiravel',
    'expiringLink', 'linkExpiring', 'shortLivedLink',
    'linkCurtaDuracao', 'urlValidadeCurta', 'linksPereciveis',
    'link_perecivel', 'url_volatil', 'acessoPerecivel',
  ]) {
    assert.ok(contemSegredo({ [campo]: 'banana' }), campo);
    assert.ok(contemSegredo({ [campo]: 'abc123' }), campo);
    assert.equal(contemSegredo({ [campo]: 'expirado' }), null, campo);
    assert.equal(contemSegredo({ [campo]: 'revogado' }), null, campo);
    assert.equal(contemSegredo({ [campo]: 'removido' }), null, campo);
  }
});

test('volta 13 benigno chave ferramenta tokens design e link portal publico passa, valor extra bloqueia', () => {
  for (const texto of [
    'chave catraca', 'chave soquete', 'chave de fenda cruzada',
    'tokens margem pagina', 'tokens raio borda', 'tokens sombra cartao',
    'tokens altura linha', 'link acesso portal publico',
    'tokens cor fundo', 'tokens fonte texto', 'chave catraca pequena',
    'chave de torque registrada', 'tokens largura container',
    'tokens elevacao cartao', 'tokens opacidade fundo',
  ]) {
    assert.equal(textoContemSegredo(texto), false, texto);
    assert.equal(textoContemSegredo(`${texto} banana`), true, texto);
    assert.equal(textoContemSegredo(`${texto} abc123`), true, texto);
  }
});

test('volta 13 URL restrita depois de cabeca publica bloqueia por posicao, legitima passa', () => {
  const cabecas = [
    'contato', 'sobre', 'inicio', 'precos', 'campanha', 'categoria',
    'ajuda', 'suporte', 'equipe', 'novidades', 'faq', 'termos',
    'privacidade', 'catalogo', 'ofertas', 'depoimentos', 'parceiros',
    'institucional', 'news', 'article', 'page', 'store', 'product',
    'service', 'about', 'contact', 'pricing', 'campaign', 'category',
    'help', 'support', 'team',
  ];
  for (const cabeca of cabecas) {
    assert.equal(textoContemSegredo(`https://exemplo.com/${cabeca}Admin`), true, cabeca);
  }
  for (const rota of [
    'noticiasPainel', 'blogDashboard', 'lojaConta', 'sitePerfil',
    'produtoPagamento', 'servicoFinanceiro', 'homePortal',
    'paginaUsuario', 'artigoCliente', 'noticias/dashboard',
    'blog/painel', 'loja/conta', 'site/perfil', 'home/portal',
    'noticiasCadastro', 'blogDocumento', 'lojaArquivo',
    'siteProposta', 'produtoOrcamento', 'servicoAssinatura',
    'homePedido', 'paginaCompra', 'artigoVenda', 'noticiasAccount',
    'blogProfile', 'lojaCustomer', 'siteUser', 'produtoOrder',
    'servicoPayment', 'homeRegister', 'paginaPlano',
    'noticiasSubscription', 'blogPayments', 'noticias-painel',
    'contato-admin', 'noticias/admin',
  ]) assert.equal(textoContemSegredo(`https://exemplo.com/${rota}`), true, rota);
  for (const rota of [
    'plano/vitalicio', 'subscription/lifetime', 'servicos/mentoria',
    'noticias/recentes', 'servico/instalacao', 'site/institucional',
    'cursos/online', 'eventos/online', 'parceiros/loja', 'termos/uso',
    'catalogo/produtos', 'plano/vitalicia', 'servicos/mentorias',
    'noticias/ultimas', 'servico/instalacoes', 'cursos/presencial',
    'eventos/presencial', 'parceiros/comercial', 'termos/privacidade',
    'catalogo/servicos', 'sobre/equipe', 'contato/ajuda',
    'planoMensal', 'profilePublic', 'userManual', 'ajuda/login',
    'acesso/portal', 'login/ajuda', 'portal/noticias',
    'sobre/empresa', 'servicos/consultoria', 'blog/artigo',
    'loja/produto',
  ]) assert.equal(textoContemSegredo(`https://exemplo.com/${rota}`), false, rota);
});

test('volta 13 segredo estrutural nao persiste nos 6 destinos', async () => {
  const dir = tmp();
  const fila = agente.criarFilaAprovacao(path.join(dir, 'fila.json'));
  const registro = agente.criarRegistroDecisao(path.join(dir, 'decisoes.jsonl'));
  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  for (const texto of [
    'dados concernentes a pagamento banana',
    'link perecivel abc123',
    'dados com finalidade de pagamento banana',
  ]) {
    assert.throws(() => agente.relatorio(metricas, 'diario', { leitura: texto }), /segredo/, texto);
    assert.throws(() => fila.adicionar({ tipo: 'relatorio', titulo: 'relatorio interno', detalhe: texto, valor_centavos: 0 }), /segredo/, texto);
    assert.throws(() => registro.registrar({ decisao: 'manter', motivo: texto }), /segredo/, texto);
    assert.throws(() => agente.avaliarWake([{ id: 'w', tipo: 'erro', titulo: 'falha', detalhe: texto }]), /segredo/, texto);
    assert.throws(() => auto.propor({ causa: texto, ocorrencias: 3, peca_proposta: 'checklist interno' }), /segredo/, texto);
    const coleta = await agente.coletarTodas({
      google: { cliente: { buscarMetricas: async () => { throw new Error(`falha ${texto}`); } } },
      meta: { fixture: [metricas[1]] },
    });
    assert.equal(JSON.stringify(coleta).includes('banana'), false, texto);
    assert.equal(JSON.stringify(coleta).includes('abc123'), false, texto);
  }
  assert.equal(fila.listar().length, 0);
  assert.equal(registro.listar().length, 0);
  assert.equal(lerTudo(dir).includes('banana'), false);
  assert.equal(lerTudo(dir).includes('abc123'), false);
  fs.rmSync(dir, { recursive: true, force: true });
});

test('volta 13 coletor campo numerico novo invalido e erro claro, valido nao some', () => {
  const importar = (linha) => agente.importarTexto(
    JSON.stringify([linha]), 'application/json', 'google',
  );
  for (const campo of [
    'receita_liquida', 'receita_bruta', 'faturamento_liquido',
    'faturamento_bruto', 'revenue_net', 'revenue_gross',
    'valor_conversao_liquido', 'usuarios_ativos', 'pedidos_pagos',
    'vendas_liquidas', 'conversoes_pagas', 'alcance_organico',
    'impressoes_organicas', 'leads_ativos', 'receitaTotal',
    'ticketMedio', 'cliquesLink', 'usuariosUnicos', 'sessoesTotais',
    'pedidosTotais', 'impressoesTotais', 'cliquesTotais',
  ]) {
    for (const valor of [{}, { total: 5 }, [1], 'abc', null]) {
      const resultado = importar({ data: '2026-12-17', gasto: 10, [campo]: valor });
      assert.equal(resultado.metricas.length, 0, `${campo} ${JSON.stringify(valor)}`);
      assert.match(resultado.erros[0].erro, /valor invalido/, `${campo} ${JSON.stringify(valor)}`);
    }
    for (const valor of [-1, '-1']) {
      const resultado = importar({ data: '2026-12-17', gasto: 10, [campo]: valor });
      assert.equal(resultado.metricas.length, 0, `${campo} ${valor}`);
      assert.match(resultado.erros[0].erro, /valor negativo/, `${campo} ${valor}`);
    }
    const valido = importar({ data: '2026-12-17', gasto: 10, [campo]: 100 });
    assert.equal(valido.metricas.length, 1, campo);
    assert.equal(valido.erros.length, 0, campo);
  }
  for (const campo of ['receita_liquida', 'receita_bruta', 'faturamento_liquido', 'receitaTotal', 'totalReceita']) {
    assert.equal(importar({ data: '2026-12-17', gasto: 10, [campo]: 100 }).metricas[0].receita_centavos, 10000, campo);
  }
  assert.equal(importar({ data: '2026-12-17', gasto: 10, cliquesLink: 7 }).metricas[0].cliques, 7);
  assert.equal(importar({ data: '2026-12-17', gasto: 10, pedidos_pagos: 3 }).metricas[0].vendas, 3);
  const csvInvalido = agente.importarTexto('Data;Gasto;Receita liquida\n2026-12-17;10;abc', 'text/csv', 'google');
  assert.equal(csvInvalido.metricas.length, 0);
  assert.match(csvInvalido.erros[0].erro, /valor invalido em receita_liquida/);
  assert.equal(agente.importarTexto('Data;Gasto;ReceitaTotal\n2026-12-17;10;100', 'text/csv', 'google').metricas[0].receita_centavos, 10000);
  assert.equal(agente.importarTexto('Data;Gasto;Receita liquida\n2026-12-17;10;100', 'text/csv', 'google').metricas[0].receita_centavos, 10000);
});

test('volta 13 coletor receita duplicada camelCase, conceito distinto e centavos sem multiplicar', () => {
  const importar = (linha) => agente.importarTexto(
    JSON.stringify([linha]), 'application/json', 'google',
  );
  const duplicada = importar({ data: '2026-12-17', gasto: 10, receita: 100, receitaTotal: 200 });
  assert.equal(duplicada.metricas.length, 0);
  assert.match(duplicada.erros[0].erro, /receita duplicada divergente/);
  const objetoVazio = importar({ data: '2026-12-17', gasto: 10, receitaTotal: {} });
  assert.equal(objetoVazio.metricas.length, 0);
  assert.match(objetoVazio.erros[0].erro, /valor invalido em receita_total/);
  assert.equal(importar({ data: '2026-12-17', gasto: 10, receita_centavos_total: 10000 }).metricas[0].receita_centavos, 10000);
  assert.equal(importar({ data: '2026-12-17', gasto: 10, receita_total_centavos: 10000 }).metricas[0].receita_centavos, 10000);
  assert.equal(importar({ data: '2026-12-17', gasto: 10, receita: 100, receita_liquida: 90 }).metricas[0].receita_centavos, 10000);
  assert.equal(importar({ data: '2026-12-17', gasto: 10, receita_bruta: 120, receita_liquida: 90 }).metricas[0].receita_centavos, 9000);
  const desconhecido = importar({ data: '2026-12-17', gasto: 10, receita_banana: 100 });
  assert.equal(desconhecido.metricas.length, 0);
  assert.match(desconhecido.erros[0].erro, /campo numerico nao reconhecido em receita_banana/);
  const invalidoVizinho = importar({ data: '2026-12-17', gasto: 10, usuarios_banana: 'abc' });
  assert.equal(invalidoVizinho.metricas.length, 0);
  assert.match(invalidoVizinho.erros[0].erro, /valor invalido em usuarios_banana/);
});

test('volta 13 wake negacao generica consistente, alteracoes recentes e festa junina dorme', () => {
  const wake = (extra) => agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', ...extra }]).acordar_agente;
  for (const extra of [
    { titulo: 'nenhum' }, { titulo: 'nenhuma' }, { titulo: 'nenhum.' },
    { titulo: 'nenhumas' }, { decisao: ['nenhum'] },
    { qualquer: ['nenhum'] }, { decisao: 'nenhum' },
    { decisao: 'nenhuma.' }, { decisao: ['nenhuma'] },
  ]) assert.equal(wake(extra), true, JSON.stringify(extra));
  for (const extra of [
    { titulo: 'nenhumas alteracoes recentes' },
    { titulo: 'nenhuma alteracao recente' },
    { titulo: 'sem alteracoes recentes' },
    { titulo: 'festa junina empresa' },
    { titulo: 'festa julina empresa' },
    { decisao: ['nenhumas alteracoes recentes'] },
    { decisao: 'sem decisao' },
    { decisao: 'nenhuma decisao' },
  ]) assert.equal(wake(extra), false, JSON.stringify(extra));
});

test('volta 13 tracking ator de papel departamento e plataforma nao alerta, desconhecido e erro alerta', () => {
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
    'aguardando feedback dono', 'em aprovacao dono',
    'waiting owner approval', 'pending legal review',
    'em analise compliance', 'aguardando aprovacao tiktok',
    'aguardando retorno atendimento', 'em aprovacao comercial',
    'aguardando validacao financeiro', 'em analise juridico',
    'waiting vendor approval', 'pending merchant review',
    'aguardando feedback lojista', 'em aprovacao vendedor',
    'aguardando retorno comprador', 'em conferencia operador',
    'aguardando validacao analista', 'em analise engenharia',
    'waiting engineering approval', 'pending security review',
    'aguardando aprovacao seguranca', 'em aprovacao marketing',
    'aguardando feedback midia', 'em analise trafego',
    'aguardando liberacao gestor', 'aguardando aceite cliente',
    'em homologacao cliente', 'aguardando parecer juridico',
    'aguardando posicionamento cliente', 'em teste cliente',
    'waiting qa approval', 'pending testing review',
    'aguardando configuracao cliente', 'em instalacao cliente',
    'aguardando assinatura cliente', 'em cadastro cliente',
    'aguardando feedback diretor', 'pending finance review',
    'aguardando retorno vendas', 'em conferencia estoque',
  ]) assert.equal(alerta({ status }), false, status);
  for (const status of [
    'aguardando feedback banana', 'erro em aprovacao dono',
    'em aprovacao agencia bloqueado', 'pending banana review',
    'em homologacao banana', 'aguardando banana cliente',
  ]) assert.equal(alerta({ status }), true, status);
});

test('volta 13 falso positivo medido na fixture ampliada', () => {
  const fixture = JSON.parse(fs.readFileSync(path.join(raiz, 'fixtures/legitimos-falha-fechada.json'), 'utf8'));
  const relatorio = agente.medirFalsoPositivo(fixture);
  assert.equal(relatorio.total_casos, 1491);
  assert.equal(relatorio.total_falso_positivo, 1);
  assert.equal(relatorio.taxa_geral_percentual, 0.1);
  assert.equal(relatorio.categorias.segredo_legitimo.total, 636);
  assert.equal(relatorio.categorias.segredo_legitimo.falso_positivo, 1);
  assert.equal(relatorio.categorias.wake_inofensivo.total, 238);
  assert.equal(relatorio.categorias.wake_inofensivo.falso_positivo, 0);
  assert.equal(relatorio.categorias.tracking_sucesso.total, 341);
  assert.equal(relatorio.categorias.tracking_sucesso.falso_positivo, 0);
  assert.equal(relatorio.categorias.formato_legitimo.total, 205);
  assert.equal(relatorio.categorias.formato_legitimo.falso_positivo, 0);
});

test('volta 13 documentos honestos em 7 sim e 8 parcial com fadiga sim nomeado', () => {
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
    path.join(raiz, 'docs/LISTA-MESTRA-FRENTE-B-VOLTA13-2026-12-18.md'),
    'utf8',
  );
  assert.match(lista, /Frente B volta 13/);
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
