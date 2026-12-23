'use strict';

// Testes da Frente B volta 19 de 18/12/2026. Auditor diferente da
// volta 18 fechou 7 sim, 8 parcial, 0 nao. Estrutura por documento
// e identificador por categoria ampla, complemento de conteudo
// nunca liberando cabeca sensivel em ordem direta, area privada
// por conceito de dado pessoal e administracao, coletor por
// conceito e unidade, ausencia por gramatica de normalidade,
// tracking por operacao logistica e registro de funcao por efeito
// de retorno. Segredos sao fixtures falsas. Quem corrigiu nao muda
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
function tmp() { return fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-trafego-frente-b19-')); }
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

test('volta 19 documento e identificador por categoria ampla com valor bloqueia, estado passa', () => {
  for (const cabeca of [
    'renavam', 'inscricao estadual', 'voter id', 'ein', 'medicare',
    'inscricao municipal', 'alvara de funcionamento',
    'placa do veiculo', 'chassi', 'numero do imei', 'serial number',
    'numero de serie', 'matricula do funcionario', 'laudo medico',
    'receita medica', 'diagnostico medico', 'das do mei',
    'seguro de vida',
    // Vizinhos novos do construtor, mesma categoria ampla.
    'crlv', 'apolice de seguro', 'atestado medico', 'seguro saude',
    'life insurance', 'health insurance', 'vehicle plate',
    'license plate', 'medical prescription', 'medical diagnosis',
    'registro profissional', 'carteira de motorista', 'medicaid',
    'itin', 'vin',
  ]) {
    assert.equal(textoContemSegredo(`${cabeca} banana`), true, cabeca);
    assert.equal(textoContemSegredo(`${cabeca} abc123`), true, cabeca);
    assert.equal(textoContemSegredo(`banana ${cabeca}`), true, cabeca);
    assert.equal(textoContemSegredo(`${cabeca} eh banana`), true, cabeca);
  }
  for (const texto of [
    'renavam expirado', 'inscricao estadual expirada',
    'alvara de funcionamento expirado', 'placa do veiculo expirada',
    'laudo medico expirado', 'seguro de vida expirado',
    'voter id expirado', 'serial number expired',
    'score de credito expirado', 'chave da nota fiscal expirado',
    'codigo de barras do boleto expirado',
    // Vizinhos novos do construtor, estado sem valor.
    'crlv expirado', 'apolice de seguro expirada',
    'atestado medico expirado', 'chave do boleto expirado',
  ]) {
    assert.equal(textoContemSegredo(texto), false, texto);
    assert.equal(textoContemSegredo(`${texto} banana`), true, texto);
  }
  for (const campo of [
    'renavam', 'imei', 'chassi', 'matricula_funcionario', 'placa',
    'inscricao_estadual', 'inscricao_municipal', 'alvara', 'ein',
    'voter_id', 'medicare', 'laudo_medico', 'receita_medica',
    'diagnostico_medico', 'das_mei', 'seguro_vida', 'serial_number',
    'numero_serie',
  ]) {
    assert.ok(contemSegredo({ [campo]: 'banana' }), campo);
    assert.ok(contemSegredo({ [campo]: 123456 }), campo);
    assert.equal(contemSegredo({ [campo]: 'expirado' }), null, campo);
  }
  // Custo aceito: metrica financeira numerica continua metrica.
  for (const campo of ['pensao', 'holerite', 'saldo', 'balance', 'salario', 'mortgage', 'honorarios', 'irpf']) {
    assert.equal(contemSegredo({ [campo]: 12345 }), null, campo);
  }
});

test('volta 19 complemento de conteudo nunca libera ordem direta, topico passa', () => {
  const conteudos = [
    'checklist', 'roteiro', 'resumo', 'tutorial',
    'manual', 'guia', 'artigo', 'podcast', 'palestra', 'treinamento',
    'workshop', 'curso', 'aula', 'live', 'seminario', 'conferencia',
    'webinar', 'video', 'livro', 'apostila', 'imersao', 'bootcamp',
    'masterclass', 'planilha', 'template', 'entrevista',
    'documentario', 'ebook',
    // Vizinhos novos do construtor, mesmo conceito de conteudo.
    'formacao', 'capacitacao', 'congresso', 'meetup', 'mentorship', 'course', 'lesson', 'lecture', 'training',
  ];
  for (const conteudo of conteudos) {
    assert.equal(textoContemSegredo(`saldo ${conteudo}`), true, conteudo);
    assert.equal(textoContemSegredo(`senha ${conteudo}`), true, conteudo);
    assert.equal(textoContemSegredo(`conta ${conteudo}`), true, conteudo);
    assert.equal(textoContemSegredo(`${conteudo} de senha`), ['palestra', 'treinamento', 'workshop', 'curso', 'aula', 'live', 'seminario', 'conferencia', 'webinar', 'imersao', 'bootcamp', 'masterclass', 'formacao', 'capacitacao', 'congresso', 'meetup', 'mentorship', 'course', 'lesson', 'lecture', 'training'].includes(conteudo), conteudo);
    assert.equal(textoContemSegredo(`${conteudo} sobre pix`), false, conteudo);
    assert.equal(textoContemSegredo(`${conteudo} de senha banana`), true, conteudo);
  }
  // Genitivo de conteudo em cabeca fraca continua mencao comum.
  for (const texto of ['nota de aula', 'titulo de livro', 'link do video']) {
    assert.equal(textoContemSegredo(texto), false, texto);
    assert.equal(textoContemSegredo(`${texto} banana`), true, texto);
  }
});

test('volta 19 segredo novo nao persiste nos 6 destinos', async () => {
  const dir = tmp();
  const fila = agente.criarFilaAprovacao(path.join(dir, 'fila.json'));
  const registro = agente.criarRegistroDecisao(path.join(dir, 'decisoes.jsonl'));
  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  for (const texto of [
    'renavam banana', 'inscricao estadual banana', 'laudo medico banana',
    'saldo mentoria', 'saldo checklist',
    'https://exemplo.com/ajuda/meus-dados',
    'https://exemplo.com/pagina#perfil',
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
  }
  assert.equal(fila.listar().length, 0);
  assert.equal(registro.listar().length, 0);
  assert.equal(lerTudo(dir).includes('banana'), false);
  fs.rmSync(dir, { recursive: true, force: true });
});

test('volta 19 URL area privada dado pessoal fragmento e topico publico', () => {
  const url = (caminho) => textoContemSegredo(`https://exemplo.com/${caminho}`);
  for (const caminho of [
    'ajuda/meus-dados', 'ajuda/dados-pessoais', 'ajuda/administracao',
    'ajuda/financeiro', 'pagina#conta', 'pagina#perfil',
    'pagina#configuracoes',
    // Vizinhos novos do construtor, mesmo conceito.
    'ajuda/minhas-informacoes', 'blog/financeiro', 'portal/conta',
    'portal/admin', 'pagina#financeiro', 'pagina#meus-dados',
    'portal/boleto/banana', 'eventos/boleto/abc123',
    'ajuda/segunda-via-boleto/banana', 'guia/como-abrir-conta/banana',
  ]) assert.equal(url(caminho), true, caminho);
  for (const caminho of [
    'portal/boleto', 'eventos/boleto', 'ajuda/segunda-via-boleto',
    'guia/como-abrir-conta',
    // Vizinhos novos do construtor, mesmo conceito.
    'portal/extrato', 'eventos/fatura', 'ajuda/segunda-via-fatura',
    'guia/como-criar-conta', 'ajuda/segunda-via/boleto',
    'pagina#sobre', 'pagina#precos', 'ajuda/boleto', 'faq/conta',
  ]) assert.equal(url(caminho), false, caminho);
});

test('volta 19 coletor por conceito e unidade, contagem e total sales registrado', () => {
  for (const campo of [
    'orcamento_executado', 'budget_consumed', 'amount_invested',
    'amount_applied',
    // Vizinhos novos do construtor, mesmo conceito.
    'budget_executed', 'verba_executada', 'orcamento_consumido',
    'amount_disbursed', 'budget_invested', 'valor_aplicado_total',
  ]) {
    const resultado = importar({ data: '2026-12-17', plataforma: 'google', [campo]: 10 });
    assert.equal(resultado.erros.length, 0, campo);
    assert.equal(resultado.metricas[0].gasto_centavos, 1000, campo);
    assert.deepEqual(resultado.metricas[0].metricas_extras, {}, campo);
  }
  for (const campo of ['amount_spent_micros', 'budget_consumed_micros', 'orcamento_executado_micros']) {
    const resultado = importar({ data: '2026-12-17', plataforma: 'google', [campo]: 10000000 });
    assert.equal(resultado.erros.length, 0, campo);
    assert.equal(resultado.metricas[0].gasto_centavos, 1000, campo);
    assert.deepEqual(resultado.metricas[0].metricas_extras, {}, campo);
  }
  const contagens = [
    ['quantity_sold', 'vendas'], ['units_sold', 'vendas'],
    ['conversions_quantity', 'conversoes'], ['leads_quantity', 'leads'],
    ['qtd_vendas', 'vendas'],
    // Vizinhos novos do construtor, mesmo conceito.
    ['qtd_leads', 'leads'], ['units_purchased', 'vendas'],
    ['conversoes_quantidade', 'conversoes'], ['qtd_conversoes', 'conversoes'],
  ];
  for (const [campo, destino] of contagens) {
    const resultado = importar({ ...baseMetrica, [campo]: 7 });
    assert.equal(resultado.erros.length, 0, campo);
    assert.equal(resultado.metricas[0][destino], 7, campo);
    assert.equal(resultado.metricas[0].receita_centavos, null, campo);
    assert.deepEqual(resultado.metricas[0].metricas_extras, {}, campo);
  }
  // Regra registrada de total sales, volta 19: total sales e
  // receita valor, contagem exige count, quantity, qtd, units ou
  // sold. Nao some em extra e duplicada divergente para.
  const totalSales = importar({ ...baseMetrica, total_sales: 7 });
  assert.equal(totalSales.erros.length, 0);
  assert.equal(totalSales.metricas[0].receita_centavos, 700);
  assert.equal(totalSales.metricas[0].vendas, 0);
  assert.deepEqual(totalSales.metricas[0].metricas_extras, {});
  const divergente = importar({ ...baseMetrica, receita: 50, total_sales: 7 });
  assert.equal(divergente.metricas.length, 0);
  assert.match(divergente.erros[0].erro, /receita duplicada divergente/);
});

test('volta 19 wake normalidade inglesa por gramatica dorme nos tres campos', () => {
  const frases = [
    'all systems normal', 'everything ok', 'no action needed',
    'no updates available', 'all quiet here',
    // Vizinhos novos do construtor, mesma gramatica.
    'everything is fine', 'all is well', 'no action required',
    'no further updates', 'all normal', 'everything fine',
  ];
  for (const frase of frases) {
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: frase }]).acordar_agente, false, frase);
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', decisao: frase }]).acordar_agente, false, frase);
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', decisao: [frase] }]).acordar_agente, false, frase);
  }
  for (const frase of ['all systems normal erro', 'everything ok bloqueio', 'nenhum', 'nenhuma']) {
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: frase }]).acordar_agente, true, frase);
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', decisao: frase }]).acordar_agente, true, frase);
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', decisao: [frase] }]).acordar_agente, true, frase);
  }
});

test('volta 19 tracking operacao logistica por conceito nao alerta', () => {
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
    'pending shipment dispatch', 'aguardando expedicao caixa',
    'estoque caixa cliente', 'despacho caixa', 'coleta caixa',
    'waiting postman feedback', 'aguardando entregador',
    'estoque pallet cliente', 'despacho volume',
    // Vizinhos novos do construtor, mesmo conceito.
    'aguardando carteiro', 'pending mailman pickup', 'estoque caixa',
    'coleta volume', 'expedicao pallet cliente', 'despacho pallet',
  ]) assert.equal(alerta(status), false, status);
  for (const status of [
    'despacho caixa bloqueado', 'aguardando entregador erro',
    'despacho banana', 'aguardando feedback banana',
  ]) assert.equal(alerta(status), true, status);
});

test('volta 19 registro de funcao por efeito de retorno', () => {
  const registro = JSON.parse(fs.readFileSync(path.join(raiz, 'docs/REGISTRO-CONJUNTOS.json'), 'utf8'));
  const varredura = agente.varrerConjuntos(raiz);
  assert.deepEqual(varredura, registro);
  assert.ok(registro.total > 3000, `total ${registro.total}`);
  const ids = new Set(registro.conjuntos.map((item) => item.id));
  assert.equal(ids.size, registro.conjuntos.length);
  for (const item of registro.conjuntos) {
    assert.ok(item.escopo && item.dono && item.prova && item.teste && item.motivo, item.id);
    assert.ok(Number.isInteger(item.linha) && item.linha >= 1, item.id);
    assert.match(item.hash_sha256, /^[a-f0-9]{64}$/, item.id);
  }
  const docExcecoes = fs.readFileSync(path.join(raiz, 'docs/EXCECOES-PROVADAS.md'), 'utf8');
  for (const nome of agente.CONSTANTES_LIBERADORAS_REGISTRADAS) {
    assert.ok(docExcecoes.includes(nome), `constante fora do registro ${nome}`);
  }
  for (const excecao of agente.EXCECOES_PROVADAS) {
    assert.ok(docExcecoes.includes(`| ${excecao.nome} | ${excecao.escopo} | ${excecao.dono} | ${excecao.teste} | ${excecao.registro} |`), excecao.nome);
  }
  const linhasTabela = docExcecoes.split('\n').filter((linha) => linha.startsWith('| ') && !linha.startsWith('| Excecao') && !linha.startsWith('|---'));
  assert.equal(linhasTabela.length, agente.EXCECOES_PROVADAS.length);
  // Sonda sintetica por efeito de retorno, volta 19.
  const dir = tmp();
  fs.mkdirSync(path.join(dir, 'src'));
  fs.writeFileSync(path.join(dir, 'src', 'sintetico.js'), [
    'const funcDecide = function (x) { return x === 1; };',
    'const viaArrayIsArray = (x) => Array.isArray(x);',
    'function viaInteger(x) { return Number.isInteger(x); }',
    'function viaIncludesCall(x) { return [].includes.call(x, 1); }',
    'const viaHasOwn = function (o) { return Object.hasOwn(o, "a"); };',
    'async function viaAsync(x) { return x > 1; }',
    'function* viaGerador(x) { yield x === 1; }',
    'class Porta { #decide(x) { return x === 1; } get fechado() { return this.v === 1; } set valor(v) { this.ok = v === 1; } static decide(x) { return x !== 1; } }',
    'const caixa = { decide(x) { return x === 1; }, via: function (x) { return x === 2; } };',
    'const lista = [1].filter((item) => item === 1);',
    'function somarUm(x) { return x + 1; }',
  ].join('\n'));
  const sintetico = agente.varrerConjuntos(dir);
  const funcoes = sintetico.conjuntos.filter((item) => item.tipo === 'funcao');
  const porContexto = (contexto) => funcoes.find((item) => item.contexto === contexto);
  for (const contexto of [
    'funcDecide', 'viaArrayIsArray', 'viaInteger', 'viaIncludesCall',
    'viaHasOwn', 'viaAsync', 'viaGerador', 'Porta.decide',
    'Porta.fechado', 'Porta.valor', 'caixa.decide', 'caixa.via',
  ]) {
    assert.ok(porContexto(contexto), contexto);
    assert.notEqual(porContexto(contexto).classificacao, 'nao_liberador', contexto);
  }
  assert.equal(funcoes.filter((item) => item.contexto === 'funcDecide').length, 1);
  assert.equal(sintetico.conjuntos.some((item) => item.contexto === 'topo'
    && item.tipo === 'comparacao_indireta'), false);
  assert.equal(porContexto('somarUm').classificacao, 'nao_liberador');
  fs.rmSync(dir, { recursive: true, force: true });
});

test('volta 19 falso positivo cabeca curta e balanceamento, fixture e documentos honestos', () => {
  for (const texto of [
    'suspensao do carro', 'piscinao do clube', 'nitroglicerina proibida',
    'balanceamento contabil',
    // Vizinhos novos do construtor, mesma estrutura.
    'pistola proibida', 'nitrogenio gas', 'pistache verde',
    'balanceamento de carga',
  ]) {
    assert.equal(textoContemSegredo(texto), false, texto);
  }
  assert.equal(textoContemSegredo('balanceamento contabil banana'), true);
  assert.equal(textoContemSegredo('susbanana'), true);
  assert.equal(textoContemSegredo('pixbanana'), true);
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
    'docs/LISTA-MESTRA.md', 'docs/LISTA-MESTRA-FRENTE-B-VOLTA19-2026-12-18.md',
  ]) {
    const texto = fs.readFileSync(path.join(raiz, arquivo), 'utf8');
    assert.ok(texto.includes('volta 19'), arquivo);
    assert.ok(texto.includes('volta 18'), arquivo);
    assert.ok(texto.includes('7 sim, 8 parcial, 0 nao'), arquivo);
    assert.equal(texto.includes('\u2014'), false, arquivo);
  }
});
