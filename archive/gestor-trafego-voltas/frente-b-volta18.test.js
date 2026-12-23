'use strict';

// Testes da Frente B volta 18 de 18/12/2026. Auditor diferente da
// volta 17 fechou 7 sim, 8 parcial, 0 nao. Estrutura por identidade
// e financas por categoria completa, complemento de conteudo nunca
// liberando cabeca forte, URL privada por conceito e token depois
// de topico sempre bloqueando, coletor por unidade e conceito de
// plataforma, ausencia inglesa por gramatica, tracking por papel e
// objeto bilingue e registro de decisao por efeito, nao por forma.
// Segredos sao fixtures falsas. Quem corrigiu nao muda parcial
// para sim sozinho e nao declara conclusao total.

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const agente = require('../src');
const { textoContemSegredo, contemSegredo } = require('../src/utils');

const raiz = path.join(__dirname, '..');
const metricas = JSON.parse(fs.readFileSync(path.join(raiz, 'fixtures/metricas.json'), 'utf8')).metricas;
function tmp() { return fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-trafego-frente-b18-')); }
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

test('volta 18 identidade e financas categoria completa com valor bloqueia, estado passa', () => {
  for (const cabeca of [
    'ctps', 'pis pasep', 'nis', 'ssn', 'social security number',
    'driver license number', 'data de nascimento', 'date of birth',
    'honorarios', 'honorarios medicos', 'irpf', 'declaracao irpf',
    'overdraft limit', 'prontuario medico', 'medical record',
    'linha digitavel', 'nosso numero', 'numero da carteirinha',
    // Vizinhos novos do construtor, mesma categoria.
    'nit', 'darf', 'birth date', 'health record', 'patient record',
    'carteira de trabalho', 'numero do sus', 'license', 'licenca',
    'prontuario', 'carteirinha',
  ]) {
    assert.equal(textoContemSegredo(`${cabeca} banana`), true, cabeca);
    assert.equal(textoContemSegredo(`${cabeca} abc123`), true, cabeca);
    assert.equal(textoContemSegredo(`banana ${cabeca}`), true, cabeca);
  }
  for (const texto of [
    'ctps expirado', 'ssn expired', 'data de nascimento expirado',
    'honorarios expirado', 'driver license expired',
    'medical record expired', 'nosso numero expirado',
    'social security number expired', 'linha digitavel expirada',
  ]) assert.equal(textoContemSegredo(texto), false, texto);
  for (const campo of [
    'ctps', 'pis', 'nis', 'ssn', 'honorarios', 'linha_digitavel',
    'data_nascimento', 'nosso_numero', 'social_security_number',
    'driver_license', 'medical_record', 'prontuario_medico',
    'carteirinha', 'irpf',
  ]) {
    assert.ok(contemSegredo({ [campo]: 'banana' }), campo);
    assert.equal(contemSegredo({ [campo]: 'expirado' }), null, campo);
  }
  for (const campo of [
    'ctps', 'pis', 'nis', 'ssn', 'linha_digitavel', 'data_nascimento',
    'nosso_numero', 'social_security_number', 'driver_license',
    'medical_record', 'prontuario_medico', 'carteirinha',
  ]) assert.ok(contemSegredo({ [campo]: 12345 }), campo);
  // Metrica financeira comum numerica continua metrica.
  for (const campo of ['pensao', 'holerite', 'saldo', 'balance', 'salario', 'mortgage', 'honorarios', 'irpf']) {
    assert.equal(contemSegredo({ [campo]: 12345 }), null, campo);
  }
});

test('volta 18 mencao comum periodo estado pago processo e evento passa sem valor', () => {
  for (const texto of [
    'balanceamento de carga', 'tokenizacao de cartao',
    'contracheque mensal', 'conta corrente empresarial',
    'holerite mensal', 'pensao mensal', 'folha de pagamento mensal',
    'comissao paga', 'juros altos', 'dividendo pago',
    'podcast de balance', 'palestra sobre senha', 'treinamento sobre token',
    'workshop sobre cvv',
    // Vizinhos novos do construtor, mesma estrutura.
    'curso sobre senha', 'aula sobre token', 'live sobre pix',
    'seminario sobre saldo', 'contracheque anual', 'pensao anual',
    'comissao mensal', 'juros baixos', 'saldo alto',
    'conta corrente familiar', 'balanceamento de rede',
  ]) {
    assert.equal(textoContemSegredo(texto), false, texto);
    assert.equal(textoContemSegredo(`${texto} banana`), true, texto);
    assert.equal(textoContemSegredo(`${texto} abc123`), true, texto);
  }
});

test('volta 18 complemento de conteudo nunca libera cabeca forte, topico passa', () => {
  for (const texto of [
    'senha manual', 'token manual', 'cvv tutorial', 'saldo tutorial',
    'loan tutorial', 'pix guia', 'cvv artigo', 'iban artigo',
    'chave privada manual', 'senha politica', 'senha guia',
    'pix manual', 'cobranca manual',
    // Vizinhos novos do construtor, mesma estrutura.
    'token tutorial', 'senha artigo', 'pix tutorial',
    'balance manual', 'senha podcast', 'token palestra',
    'cvv workshop', 'chave privada guia',
  ]) assert.equal(textoContemSegredo(texto), true, texto);
  for (const texto of [
    'manual de senha', 'guia de pix', 'tutorial de token',
    'artigo sobre saldo', 'manual de token', 'guia de senha',
  ]) {
    assert.equal(textoContemSegredo(texto), false, texto);
    assert.equal(textoContemSegredo(`${texto} banana`), true, texto);
  }
});

test('volta 18 segredo novo nao persiste nos 6 destinos', async () => {
  const dir = tmp();
  const fila = agente.criarFilaAprovacao(path.join(dir, 'fila.json'));
  const registro = agente.criarRegistroDecisao(path.join(dir, 'decisoes.jsonl'));
  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  for (const texto of [
    'ctps banana', 'ssn banana', 'data de nascimento banana',
    'honorarios banana', 'senha manual', 'cvv tutorial',
    'https://exemplo.com/ajuda/minha-area',
    'https://exemplo.com/ajuda/reembolso/banana',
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

test('volta 18 URL area privada token depois de topico e fragmento', () => {
  const url = (caminho) => textoContemSegredo(`https://exemplo.com/${caminho}`);
  for (const caminho of [
    'ajuda/minha-area', 'ajuda/area-logada', 'ajuda/conta',
    'ajuda/perfil', 'ajuda/configuracoes', 'ajuda/settings',
    'ajuda/backoffice', 'ajuda/intranet', 'ajuda/console',
    'ajuda/workspace', 'ajuda/reembolso/banana',
    'investidores/banana', 'investidores/abc123',
    'biblioteca/fatura/banana', 'ajuda#senha', 'loja#boleto',
    'biblioteca#fatura', 'ajuda#token=banana',
    // Vizinhos novos do construtor, mesma estrutura.
    'suporte/perfil', 'suporte/conta', 'faq/settings',
    'ajuda/workspace/banana', 'guia/boleto/banana',
    'sustentabilidade/banana', 'pagina#extrato', 'ajuda#pix',
    'ajuda?q=senha', 'ajuda/como-pagar-boleto/banana',
  ]) assert.equal(url(caminho), true, caminho);
  for (const caminho of [
    'faculdade/extrato', 'helpdesk/boleto', 'baseconhecimento/fatura',
    'capacitacao/boleto', 'ajuda?q=fatura', 'ajuda/como-pagar-boleto',
    'ajuda/como-emitir-fatura',
    // Vizinhos novos do construtor, mesma estrutura.
    'instituto/boleto', 'ouvidoria/fatura', 'guia/como-baixar-extrato',
    'suporte/como-emitir-recibo', 'faq/conta', 'blog/conta',
    'manual/conta', 'pagina#precos', 'ajuda?q=boleto',
    'ajuda/boleto', 'ajuda/reembolso', 'investidores',
    'empresa/investidores',
  ]) assert.equal(url(caminho), false, caminho);
});

test('volta 18 coletor unidade micros e conceito de plataforma', () => {
  for (const campo of ['cost_micros', 'spend_micros']) {
    const resultado = importar({ data: '2026-12-17', plataforma: 'google', [campo]: 10000000 });
    assert.equal(resultado.erros.length, 0, campo);
    assert.equal(resultado.metricas[0].gasto_centavos, 1000, campo);
    assert.deepEqual(resultado.metricas[0].metricas_extras, {}, campo);
  }
  const divergente = importar({ ...baseMetrica, cost_micros: 20000000 });
  assert.equal(divergente.metricas.length, 0);
  assert.match(divergente.erros[0].erro, /gasto duplicado divergente/);
  const igual = importar({ ...baseMetrica, cost_micros: 10000000 });
  assert.equal(igual.erros.length, 0);
  assert.equal(igual.metricas[0].gasto_centavos, 1000);
  assert.deepEqual(igual.metricas[0].metricas_extras, {});
  for (const campo of [
    'verba_gasta', 'verba_investida', 'verba_utilizada',
    'orcamento_gasto', 'orcamento_utilizado', 'budget_spent',
    'budget_used', 'amount_used', 'valor_utilizado',
    'investimento_realizado', 'gasto_realizado', 'custo_realizado',
    // Vizinhos novos do construtor, mesmo conceito.
    'verba_realizada', 'budget_realizado', 'amount_spent',
    'orcamento_investido', 'valor_realizado',
  ]) {
    const resultado = importar({ data: '2026-12-17', plataforma: 'google', [campo]: 10 });
    assert.equal(resultado.erros.length, 0, campo);
    assert.equal(resultado.metricas[0].gasto_centavos, 1000, campo);
    assert.deepEqual(resultado.metricas[0].metricas_extras, {}, campo);
  }
  for (const campo of ['sales_quantity', 'orders_quantity', 'purchase_quantity']) {
    const resultado = importar({ ...baseMetrica, [campo]: 7 });
    assert.equal(resultado.erros.length, 0, campo);
    assert.equal(resultado.metricas[0].vendas, 7, campo);
    assert.deepEqual(resultado.metricas[0].metricas_extras, {}, campo);
  }
  for (const campo of [
    'cross_device_conversion_value', 'view_through_conversion_value',
    'all_conversions_value', 'cross_device_conversions_value',
  ]) {
    const resultado = importar({ ...baseMetrica, [campo]: 100 });
    assert.equal(resultado.erros.length, 0, campo);
    assert.equal(resultado.metricas[0].receita_centavos, 10000, campo);
    assert.deepEqual(resultado.metricas[0].metricas_extras, {}, campo);
  }
  const receitaDivergente = importar({ ...baseMetrica, receita: 50, cross_device_conversion_value: 100 });
  assert.equal(receitaDivergente.metricas.length, 0);
  assert.match(receitaDivergente.erros[0].erro, /receita duplicada divergente/);
  const csv = agente.importarTexto(
    'data;plataforma;cost_micros;sales_quantity\n2026-12-17;google;10000000;7', 'csv', 'google',
  );
  assert.equal(csv.erros.length, 0);
  assert.equal(csv.metricas[0].gasto_centavos, 1000);
  assert.equal(csv.metricas[0].vendas, 7);
});

test('volta 18 wake ausencia inglesa por gramatica dorme nos tres campos', () => {
  const frases = [
    'nothing unusual', 'all clear', 'no updates', 'no errors recorded',
    'no alerts', 'no pending items', 'no discrepancies found',
    // Vizinhos novos do construtor, mesma gramatica.
    'nothing abnormal', 'no changes recorded', 'no issues noted',
    'all quiet', 'no pending tasks', 'nothing noteworthy',
    'tudo certo', 'no alerts reported',
  ];
  for (const frase of frases) {
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: frase }]).acordar_agente, false, frase);
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', decisao: frase }]).acordar_agente, false, frase);
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', decisao: [frase] }]).acordar_agente, false, frase);
  }
  for (const frase of [
    'nothing unusual erro', 'all clear bloqueio', 'no updates cliente quente',
    'nenhum', 'nenhuma',
  ]) {
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: frase }]).acordar_agente, true, frase);
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', decisao: frase }]).acordar_agente, true, frase);
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', decisao: [frase] }]).acordar_agente, true, frase);
  }
  for (const frase of ['sem', 'nada']) {
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: frase }]).acordar_agente, false, frase);
  }
});

test('volta 18 tracking papel e objeto bilingue nao alerta', () => {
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
    'pending courier pickup', 'despacho remessa',
    'estoque remessa cliente', 'pending bookkeeper review',
    'waiting warehouse feedback', 'pending warehouse pickup',
    'aguardando coleta motoboy',
    // Vizinhos novos do construtor, mesma categoria.
    'pending driver delivery', 'waiting dispatcher feedback',
    'pending clerk review', 'despacho encomenda',
    'estoque pacote cliente', 'aguardando retirada motoboy',
    'pending courier delivery',
  ]) assert.equal(alerta(status), false, status);
  for (const status of [
    'aguardando feedback banana', 'despacho remessa bloqueado',
    'pending courier pickup erro', 'despacho banana',
  ]) assert.equal(alerta(status), true, status);
});

test('volta 18 registro de decisao por efeito, nao por forma', () => {
  const registro = JSON.parse(fs.readFileSync(path.join(raiz, 'docs/REGISTRO-CONJUNTOS.json'), 'utf8'));
  const varredura = agente.varrerConjuntos(raiz);
  assert.deepEqual(varredura, registro);
  assert.ok(registro.total > 3000, `total ${registro.total}`);
  for (const tipo of [
    'set', 'map', 'weakset', 'lista', 'objeto',
    'objeto_geral', 'regex', 'teste_regex', 'comparacao_texto',
    'includes_texto', 'condicao', 'ternario', 'funcao',
    'regex_dinamica', 'condicao_numerica', 'metodo_decisao',
    'preenchimento_runtime', 'comparacao_indireta',
    'atribuicao_runtime', 'operador_in',
  ]) assert.ok(registro.por_tipo[tipo] > 0, tipo);
  const ids = new Set(registro.conjuntos.map((item) => item.id));
  assert.equal(ids.size, registro.conjuntos.length);
  for (const item of registro.conjuntos) {
    assert.ok(item.escopo && item.dono && item.prova && item.teste && item.motivo, item.id);
    assert.ok(Number.isInteger(item.linha) && item.linha >= 1, item.id);
    assert.match(item.hash_sha256, /^[a-f0-9]{64}$/, item.id);
    if (['set', 'map', 'weakset', 'weakmap'].includes(item.tipo)) {
      assert.notEqual(item.classificacao, 'nao_liberador', item.id);
    }
  }
  // Decisao real do src nao fica escondida como nao liberador.
  for (const contexto of ['mesmaIdentidadeQueCriador', 'normalizarNomeColunaCsv', 'inteiro', 'nomeEventoCanonico']) {
    const entrada = registro.conjuntos.find((item) => item.contexto === contexto && item.tipo === 'funcao');
    assert.ok(entrada, contexto);
    assert.notEqual(entrada.classificacao, 'nao_liberador', contexto);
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
  // Sonda sintetica: in, hasOwn, hasOwnProperty, Reflect, getter,
  // async, WeakSet, WeakMap, startsWith, endsWith e delegacao.
  const dir = tmp();
  fs.mkdirSync(path.join(dir, 'src'));
  fs.writeFileSync(path.join(dir, 'src', 'sintetico.js'), [
    "function liberaIn(chave, obj) { return chave in obj; }",
    "function liberaHasOwn(chave, obj) { return Object.hasOwn(obj, chave); }",
    "function liberaHop(chave, obj) { return Object.prototype.hasOwnProperty.call(obj, chave); }",
    "function liberaReflect(chave, obj) { return Reflect.has(obj, chave); }",
    "class Porta { get segredo() { return this.valor === 'x'; } async decide() { return this.valor === 'y'; } }",
    "const caixa = { get fechado() { return this.valor === 'a'; }, async confere() { return this.valor === 'b'; } };",
    'const vistos = new WeakSet();',
    'const mapaFraco = new WeakMap();',
    "function repassa(valor) { return liberaIn('a', valor); }",
    'function comeca(valor, prefixo) { return valor.startsWith(prefixo); }',
    'function termina(valor, sufixo) { return valor.endsWith(sufixo); }',
    'function pura(valor) { return valor + 1; }',
  ].join('\n'));
  const sintetico = agente.varrerConjuntos(dir);
  for (const tipo of ['operador_in', 'metodo_decisao', 'weakset', 'weakmap', 'includes_texto']) {
    assert.ok(sintetico.por_tipo[tipo] > 0, tipo);
  }
  const porContexto = (contexto, tipo) => sintetico.conjuntos
    .find((item) => item.contexto === contexto && item.tipo === tipo);
  for (const contexto of [
    'liberaIn', 'liberaHasOwn', 'liberaHop', 'liberaReflect',
    'Porta.segredo', 'Porta.decide', 'caixa.fechado', 'caixa.confere',
    'repassa', 'comeca', 'termina',
  ]) {
    assert.ok(porContexto(contexto, 'funcao'), contexto);
    assert.notEqual(porContexto(contexto, 'funcao').classificacao, 'nao_liberador', contexto);
  }
  assert.ok(porContexto('liberaIn', 'operador_in'));
  assert.ok(porContexto('liberaHasOwn', 'metodo_decisao'));
  assert.ok(porContexto('liberaHop', 'metodo_decisao'));
  assert.ok(porContexto('vistos', 'weakset'));
  assert.ok(porContexto('mapaFraco', 'weakmap'));
  assert.match(porContexto('repassa', 'funcao').motivo, /liberaIn/);
  assert.equal(porContexto('pura', 'funcao').classificacao, 'nao_liberador');
  fs.rmSync(dir, { recursive: true, force: true });
});

test('volta 18 falso positivo medido na fixture ampliada e documentos honestos', () => {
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
    'docs/LISTA-MESTRA.md', 'docs/LISTA-MESTRA-FRENTE-B-VOLTA18-2026-12-18.md',
  ]) {
    const texto = fs.readFileSync(path.join(raiz, arquivo), 'utf8');
    assert.ok(texto.includes('volta 18'), arquivo);
    assert.ok(texto.includes('volta 17'), arquivo);
    assert.ok(texto.includes('7 sim, 8 parcial, 0 nao'), arquivo);
    assert.equal(texto.includes('\u2014'), false, arquivo);
  }
});
