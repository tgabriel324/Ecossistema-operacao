'use strict';

// Testes da Frente B volta 17 de 18/12/2026. Auditor diferente da
// volta 16 fechou 7 sim, 8 parcial, 0 nao. Estrutura por categoria
// financeira e de identidade completa, complemento benigno nunca
// liberando cabeca forte, frase benigna com valor extra bloqueando,
// URL por conceito de documento e area, coletor por conceito com
// conector e plataforma, ausencia por gramatica com participio e
// ingles, tracking por papel e objeto bilingue e registro de regra
// efetiva incluindo runtime, condicao numerica, regex dinamica e
// metodo. Segredos sao fixtures falsas. Quem corrigiu nao muda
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
function tmp() { return fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-trafego-frente-b17-')); }
function lerTudo(dir) {
  if (!fs.existsSync(dir)) return '';
  return fs.readdirSync(dir, { withFileTypes: true }).map((entrada) => {
    const alvo = path.join(dir, entrada.name);
    return entrada.isDirectory() ? lerTudo(alvo) : fs.readFileSync(alvo, 'utf8');
  }).join('\n');
}
function importar(linha) {
  return agente.importarTexto(JSON.stringify([linha]), 'json', 'google');
}
const baseMetrica = { data: '2026-12-17', plataforma: 'google', gasto: 10 };

test('volta 17 categoria financeira e identidade completa com valor bloqueia, estado passa', () => {
  for (const cabeca of [
    'pensao', 'holerite', 'reembolso', 'fgts', 'comissao', 'juros',
    'multa', 'cnh', 'biometria', 'inss', 'previdencia', 'contracheque',
    'payslip', 'refund', 'cashback', 'dividendo', 'indenizacao',
    'titulo de eleitor', 'conta corrente', 'documento de identidade',
    // Vizinhos novos do construtor, mesma categoria.
    'beneficio', 'aposentadoria', 'estorno', 'chargeback', 'paycheck',
    'pension', 'benefit', 'dividend', 'biometric', 'habilitacao',
  ]) {
    assert.equal(textoContemSegredo(`${cabeca} banana`), true, cabeca);
    assert.equal(textoContemSegredo(`${cabeca} abc123`), true, cabeca);
    assert.equal(textoContemSegredo(`banana ${cabeca}`), true, cabeca);
    assert.equal(textoContemSegredo(`${cabeca} expirado`), false, cabeca);
    assert.equal(textoContemSegredo(`${cabeca} expirado banana`), true, cabeca);
  }
  for (const campo of [
    'pensao', 'reembolso', 'fgts', 'holerite', 'cnh', 'biometria',
    'comissao', 'conta_corrente', 'titulo_eleitor', 'inss',
  ]) {
    assert.ok(contemSegredo({ [campo]: 'banana' }), campo);
    assert.equal(contemSegredo({ [campo]: 'expirado' }), null, campo);
  }
  for (const campo of ['cnh', 'biometria', 'puk', 'fgts', 'conta_corrente']) {
    assert.ok(contemSegredo({ [campo]: 123 }), campo);
  }
  for (const texto of [
    'chave ssh expirado', 'refresh token expirado',
    'session cookie expirado', 'private key expired',
    'token expired', 'password expired', 'pensao alimenticia',
    'pensao por morte', 'folha de papel', 'juros compostos',
    'multa de transito', 'comissao de vendas',
  ]) assert.equal(textoContemSegredo(texto), false, texto);
  for (const texto of [
    'chave ssh banana', 'refresh token banana', 'private key banana',
    'token expired banana',
  ]) assert.equal(textoContemSegredo(texto), true, texto);
  assert.equal(contemSegredo({ chave_ssh: 'expirado' }), null);
  assert.equal(contemSegredo({ assinatura_digital: 'expirado' }), null);
  assert.ok(contemSegredo({ chave_ssh: 'banana' }));
});

test('volta 17 complemento benigno nunca libera cabeca forte e frase com valor bloqueia', () => {
  for (const texto of [
    'senha politica', 'senha aplicativo', 'token aplicativo',
    'cvv aplicativo', 'iban politica', 'pix publico', 'saldo aplicativo',
    'cobranca politica', 'checkout aplicativo', 'authorization politica',
    'senha usa', 'token recebe', 'cvv fecha', 'loan policy',
    'balance app', 'senha politica publica', 'chave privada politica',
    'nota de aula banana', 'nota de aula abc123',
    'titulo de livro banana', 'titulo de livro abc123',
    // Vizinhos novos do construtor, mesma estrutura.
    'token politica', 'pix aplicativo', 'saldo politica',
    'documento comum banana', 'plano de voo banana',
    'banco de areia banana',
  ]) assert.equal(textoContemSegredo(texto), true, texto);
  for (const texto of [
    'banco de areia', 'endereco da escola', 'plano de voo',
    'taxonomia vegetal', 'documentacao da campanha',
    'bicicletario publico', 'documentario novo', 'tedioso demais',
    'nota de aula', 'titulo de livro', 'documento comum',
    'politica de senha', 'password policy', 'wallet app',
    'balance sheet', 'token economy', 'session length',
    'access control', 'billing cycle', 'saldo total',
    'acesso publico', 'link publico',
  ]) assert.equal(textoContemSegredo(texto), false, texto);
  for (const texto of ['taxbanana', 'docbanana', 'pixbanana']) {
    assert.equal(textoContemSegredo(texto), true, texto);
  }
});

test('volta 17 segredo novo nao persiste nos 6 destinos', async () => {
  const dir = tmp();
  const fila = agente.criarFilaAprovacao(path.join(dir, 'fila.json'));
  const registro = agente.criarRegistroDecisao(path.join(dir, 'decisoes.jsonl'));
  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  for (const texto of [
    'pensao banana', 'holerite banana', 'senha politica',
    'cvv aplicativo', 'nota de aula banana', 'reembolso abc123',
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

test('volta 17 URL documento area e informativa por conceito', () => {
  const url = (caminho) => textoContemSegredo(`https://exemplo.com/${caminho}`);
  for (const caminho of [
    'biblioteca/fatura', 'universidade/boleto', 'treinamentos/fatura',
    'helpcenter/boleto', 'centro-ajuda/boleto',
    'base-de-conhecimento/fatura', 'investidores', 'sustentabilidade',
    'ajuda?assunto=holerite', 'biblioteca/reembolso',
    'centro-de-ajuda/fatura', 'base-conhecimento/fatura',
    'help-center/boleto', 'empresa/investidores',
    'empresa/sustentabilidade', 'ajuda/reembolso',
    'universidade/reembolso', 'treinamentos/boleto',
    'ajuda?assunto=reembolso', 'ajuda?tema=holerite',
  ]) assert.equal(url(caminho), false, caminho);
  for (const caminho of [
    'loja/reembolso', 'ajuda/area-restrita', 'ajuda/area-do-cliente',
    'ajuda/minha-conta', 'loja/refund', 'ajuda/painel',
    'ajuda/dashboard', 'ajuda/portal', 'ajuda/private', 'loja/holerite',
    'loja/fatura', 'comunidade/boleto/banana', 'ajuda?assunto=senha',
    'ajuda?assunto=pix', 'ajuda?assunto=token', 'ajuda?assunto=cvv',
    'investidores/abc123',
  ]) assert.equal(url(caminho), true, caminho);
});

test('volta 17 coletor receita por conceito com conector e plataforma', () => {
  for (const campo of [
    'valor_faturado', 'quantia_recebida', 'valor_liquidado',
    'valor_creditado', 'valor_arrecadado', 'arrecadacao',
    'total_vendido', 'operating_income', 'onsite_conversion_value',
    'offsite_conversion_value', 'estimated_revenue',
    'estimated_partner_revenue', 'publisher_revenue', 'ad_revenue',
    'ads_revenue', 'youtube_revenue',
    // Vizinhos novos do construtor, mesmo conceito.
    'valor_faturado_total', 'quantia_faturada', 'montante_recebido',
    'total_arrecadado', 'arrecadacao_total', 'operating_revenue',
    'partner_revenue', 'onsite_revenue', 'offsite_revenue',
  ]) {
    const resultado = importar({ ...baseMetrica, [campo]: 100 });
    assert.equal(resultado.erros.length, 0, campo);
    assert.equal(resultado.metricas[0].receita_centavos, 10000, campo);
    assert.deepEqual(resultado.metricas[0].metricas_extras, {}, campo);
  }
  for (const campo of ['sales_total_centavos', 'total_sales_centavos']) {
    const resultado = importar({ ...baseMetrica, [campo]: 10000 });
    assert.equal(resultado.erros.length, 0, campo);
    assert.equal(resultado.metricas[0].receita_centavos, 10000, campo);
  }
  const divergente = importar({ ...baseMetrica, receita: 100, valor_faturado: 200 });
  assert.equal(divergente.metricas.length, 0);
  assert.match(divergente.erros[0].erro, /receita duplicada divergente/);
  const divergentePlataforma = importar({ ...baseMetrica, receita: 100, estimated_revenue: 200 });
  assert.equal(divergentePlataforma.metricas.length, 0);
  assert.match(divergentePlataforma.erros[0].erro, /receita duplicada divergente/);
  const igual = importar({ ...baseMetrica, receita: 100, valor_faturado: 100 });
  assert.equal(igual.erros.length, 0);
  assert.equal(igual.metricas[0].receita_centavos, 10000);
  const invalido = importar({ ...baseMetrica, valor_faturado: 'abc' });
  assert.equal(invalido.metricas.length, 0);
  assert.match(invalido.erros[0].erro, /valor invalido/);
  assert.equal(JSON.stringify(invalido).includes('abc'), false);
});

test('volta 17 coletor contagem e custo por conceito sem sumir', () => {
  for (const campo of [
    'total_de_vendas', 'numero_de_vendas', 'quantidade_vendas',
    'vendas_realizadas', 'sales_count', 'number_of_sales',
    'total_sales_count', 'orders_count', 'pedidos_realizados',
    'total_das_vendas', 'quantidade_de_pedidos', 'numero_pedidos',
    'compras_totais', 'total_compras',
    // Vizinhos novos do construtor, mesmo conceito.
    'quantidade_de_compras', 'number_of_orders', 'pedidos_totais',
    'vendas_totais',
  ]) {
    const resultado = importar({ ...baseMetrica, [campo]: 7 });
    assert.equal(resultado.erros.length, 0, campo);
    assert.equal(resultado.metricas[0].vendas, 7, campo);
    assert.equal(resultado.metricas[0].receita_centavos, null, campo);
    assert.deepEqual(resultado.metricas[0].metricas_extras, {}, campo);
  }
  const csv = agente.importarTexto(
    'data;plataforma;gasto;total_de_vendas\n2026-12-17;google;10;7', 'csv', 'google',
  );
  assert.equal(csv.erros.length, 0);
  assert.equal(csv.metricas[0].vendas, 7);
  const divergente = importar({ ...baseMetrica, vendas: 5, total_de_vendas: 7 });
  assert.equal(divergente.metricas.length, 0);
  assert.match(divergente.erros[0].erro, /duplicado divergente/);
  const subconjunto = importar({ ...baseMetrica, vendas_totais: 100, pedidos_pagos: 3 });
  assert.equal(subconjunto.metricas[0].vendas, 100);
  const fracionaria = importar({ ...baseMetrica, total_de_vendas: '1.5' });
  assert.equal(fracionaria.metricas.length, 0);
  assert.match(fracionaria.erros[0].erro, /contagem fracionaria/);
  assert.equal(importar({ ...baseMetrica, total_vendas: 100 }).metricas[0].receita_centavos, 10000);
  for (const campo of [
    'media_buying_cost', 'investimento_publicitario',
    'custo_de_aquisicao_total', 'valor_aplicado', 'aplicacao_total',
    // Vizinhos novos do construtor, mesmo conceito.
    'media_buying_spend', 'custo_publicitario', 'total_aplicado',
    'acquisition_cost_total', 'gasto_publicitario',
  ]) {
    const resultado = importar({ data: '2026-12-17', plataforma: 'google', [campo]: 10 });
    assert.equal(resultado.erros.length, 0, campo);
    assert.equal(resultado.metricas[0].gasto_centavos, 1000, campo);
  }
  const unitario = importar({ data: '2026-12-17', plataforma: 'google', custo_de_aquisicao: 10 });
  assert.equal(unitario.metricas.length, 0);
  assert.match(unitario.erros[0].erro, /gasto unitario/);
  const gastoDivergente = importar({ ...baseMetrica, media_buying_cost: 20 });
  assert.equal(gastoDivergente.metricas.length, 0);
  assert.match(gastoDivergente.erros[0].erro, /gasto duplicado divergente/);
});

test('volta 17 wake ausencia com participio e ingles dorme nos tres campos', () => {
  const frases = [
    'sem problemas detectados', 'no errors found', 'nothing to report',
    'zero issues', 'sem intercorrencias', 'sem anormalidades',
    'nenhuma intercorrencia',
    // Vizinhos novos do construtor, mesma gramatica.
    'no issues found', 'nothing found', 'sem anormalidade alguma',
    'sem intercorrencias detectadas', 'nenhuma anormalidade encontrada',
    'zero intercorrencias', 'nothing to declare',
  ];
  for (const frase of frases) {
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: frase }]).acordar_agente, false, frase);
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', decisao: frase }]).acordar_agente, false, frase);
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', decisao: [frase] }]).acordar_agente, false, frase);
  }
  for (const frase of [
    'sem problemas detectados cliente quente', 'sem intercorrencias erro',
    'zero issues bloqueio', 'problemas detectados', 'nenhum', 'nenhuma',
  ]) {
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: frase }]).acordar_agente, true, frase);
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', decisao: frase }]).acordar_agente, true, frase);
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', decisao: [frase] }]).acordar_agente, true, frase);
  }
});

test('volta 17 tracking papel e objeto bilingue nao alerta', () => {
  const base = [
    { nome: 'PageView', event_id: 'p' },
    { nome: 'Lead', event_id: 'l', utm_source: 'google' },
    { nome: 'Purchase', event_id: 'c', utm_source: 'google' },
  ];
  const alerta = (status) => agente.vigiaTracking(
    [...base, { nome: 'Lead', event_id: 'x', utm_source: 'google', status }],
    { gasto_centavos: 10000 },
  ).alertas.some((item) => item.tipo === 'tracking_erro');
  for (const status of [
    'conferencia certificado cliente', 'despacho mercadoria',
    'estoque insumo', 'pending accountant review',
    'em analise consultoria', 'waiting consultant feedback',
    'pending carrier pickup',
    // Vizinhos novos do construtor, mesma categoria.
    'coleta mercadoria cliente', 'waiting carrier feedback',
    'em conferencia insumo', 'waiting accountant approval',
    'pending consultant review',
  ]) assert.equal(alerta(status), false, status);
  for (const status of [
    'aguardando feedback banana', 'despacho mercadoria bloqueado',
    'estoque insumo erro', 'pending accountant review erro',
    'despacho banana',
  ]) assert.equal(alerta(status), true, status);
});

test('volta 17 registro de regra efetiva runtime numerica regex dinamica e metodo', () => {
  const registro = JSON.parse(fs.readFileSync(path.join(raiz, 'docs/REGISTRO-CONJUNTOS.json'), 'utf8'));
  const varredura = agente.varrerConjuntos(raiz);
  assert.deepEqual(varredura, registro);
  assert.ok(registro.total > 3000, `total ${registro.total}`);
  for (const tipo of [
    'set', 'map', 'lista', 'objeto', 'objeto_geral', 'regex',
    'teste_regex', 'comparacao_texto', 'includes_texto', 'condicao',
    'ternario', 'funcao', 'regex_dinamica', 'condicao_numerica',
    'metodo_decisao', 'preenchimento_runtime', 'comparacao_indireta',
    'atribuicao_runtime',
  ]) assert.ok(registro.por_tipo[tipo] > 0, tipo);
  const ids = new Set(registro.conjuntos.map((item) => item.id));
  assert.equal(ids.size, registro.conjuntos.length);
  for (const item of registro.conjuntos) {
    assert.ok(item.escopo && item.dono && item.prova && item.teste && item.motivo, item.id);
    assert.ok(Number.isInteger(item.linha) && item.linha >= 1, item.id);
    assert.match(item.hash_sha256, /^[a-f0-9]{64}$/, item.id);
    if (item.tipo === 'set' || item.tipo === 'map') {
      assert.notEqual(item.classificacao, 'nao_liberador', item.id);
    }
  }
  assert.ok(new Set(registro.conjuntos.map((item) => item.prova)).size > 1000);
  assert.ok(new Set(registro.conjuntos.map((item) => item.motivo)).size > 100);
  const docExcecoes = fs.readFileSync(path.join(raiz, 'docs/EXCECOES-PROVADAS.md'), 'utf8');
  for (const nome of agente.CONSTANTES_LIBERADORAS_REGISTRADAS) {
    assert.ok(docExcecoes.includes(nome), `constante fora do registro ${nome}`);
  }
  for (const excecao of agente.EXCECOES_PROVADAS) {
    assert.ok(docExcecoes.includes(`| ${excecao.nome} | ${excecao.escopo} | ${excecao.dono} | ${excecao.teste} | ${excecao.registro} |`), excecao.nome);
  }
  const linhasTabela = docExcecoes.split('\n').filter((linha) => linha.startsWith('| ') && !linha.startsWith('| Excecao') && !linha.startsWith('|---'));
  assert.equal(linhasTabela.length, agente.EXCECOES_PROVADAS.length);
  // Sonda sintetica: runtime, metodo, fromEntries, indireta,
  // numerica e regex dinamica com contexto proprio.
  const dir = tmp();
  fs.mkdirSync(path.join(dir, 'src'));
  const longa = `function longa(x){${'const a=1;'.repeat(400)} if(x==="banana") return true; return false;}`;
  fs.writeFileSync(path.join(dir, 'src', 'sintetico.js'), [
    "const vistos=new Set(); vistos.add('a');",
    "const mapa=new Map(); mapa.set('k',1); mapa.get('k'); vistos.has('a');",
    'const lista=[]; lista.push(1);',
    "const dePares=Object.fromEntries([['a',1],['b',2]]);",
    "const montada='ban'+'ana'; function compara(x){ return x===montada; }",
    'function tamanho(c){ if(c.size>1) return true; return false; }',
    "const padrao=new RegExp('senha'+'\\\\s+\\\\S+');",
    "function busca(t){ return t.indexOf('x')>=0 && t.match(/y/); }",
    "class Porta { abrir(x){ if(x==='sim') return true; return false; } }",
    "const caixa={ fechar(x){ if(x==='nao') return true; return false; } };",
    longa,
    'const estado={}; estado.chave=1;',
    'switch(1){ case 2: break; default: break; }',
  ].join('\n'));
  const sintetico = agente.varrerConjuntos(dir);
  for (const tipo of [
    'regex_dinamica', 'condicao_numerica', 'metodo_decisao',
    'preenchimento_runtime', 'from_entries', 'comparacao_indireta',
    'caso_outro', 'atribuicao_runtime',
  ]) assert.ok(sintetico.por_tipo[tipo] > 0, tipo);
  const porContexto = (contexto, tipo) => sintetico.conjuntos
    .find((item) => item.contexto === contexto && item.tipo === tipo);
  assert.equal(porContexto('vistos', 'set').classificacao, 'derivado_de_liberador');
  assert.equal(porContexto('mapa', 'map').classificacao, 'derivado_de_liberador');
  assert.equal(porContexto('longa', 'funcao').classificacao, 'derivado_de_liberador');
  assert.ok(porContexto('Porta.abrir', 'funcao'));
  assert.ok(porContexto('caixa.fechar', 'funcao'));
  assert.ok(porContexto('compara', 'comparacao_indireta'));
  assert.ok(porContexto('tamanho', 'condicao_numerica'));
  fs.rmSync(dir, { recursive: true, force: true });
});

test('volta 17 falso positivo medido na fixture ampliada e documentos honestos', () => {
  const fixture = JSON.parse(fs.readFileSync(path.join(raiz, 'fixtures/legitimos-falha-fechada.json'), 'utf8'));
  const relatorio = agente.medirFalsoPositivo(fixture);
  assert.equal(relatorio.total_casos, 1491);
  assert.equal(relatorio.total_falso_positivo, 1);
  assert.equal(relatorio.taxa_geral_percentual, 0.1);
  assert.equal(relatorio.categorias.segredo_legitimo.total, 636);
  assert.equal(relatorio.categorias.segredo_legitimo.falso_positivo, 1);
  assert.equal(relatorio.categorias.pix_mencao.total, 31);
  assert.equal(relatorio.categorias.wake_inofensivo.total, 238);
  assert.equal(relatorio.categorias.wake_inofensivo.falso_positivo, 0);
  assert.equal(relatorio.categorias.tracking_sucesso.total, 341);
  assert.equal(relatorio.categorias.tracking_sucesso.falso_positivo, 0);
  assert.equal(relatorio.categorias.fila_interna.total, 13);
  assert.equal(relatorio.categorias.autocriacao_interna.total, 27);
  assert.equal(relatorio.categorias.formato_legitimo.total, 205);
  assert.equal(relatorio.categorias.formato_legitimo.falso_positivo, 0);
  for (const arquivo of [
    'README.md', 'docs/QA-MATRIZ.md', 'docs/ARQUITETURA.md',
    'docs/EXCECOES-PROVADAS.md', 'docs/FALSO-POSITIVO-FALHA-FECHADA.md',
    'docs/LISTA-MESTRA.md', 'docs/LISTA-MESTRA-FRENTE-B-VOLTA17-2026-12-18.md',
  ]) {
    const texto = fs.readFileSync(path.join(raiz, arquivo), 'utf8');
    assert.ok(texto.includes('volta 17'), arquivo);
    assert.ok(texto.includes('volta 16'), arquivo);
    assert.ok(texto.includes('7 sim, 8 parcial, 0 nao'), arquivo);
    assert.equal(texto.includes('\u2014'), false, arquivo);
  }
});
