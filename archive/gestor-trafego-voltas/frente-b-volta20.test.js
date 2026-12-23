'use strict';

// Testes da Frente B volta 20 de 18/12/2026. Auditor diferente da
// volta 19 fechou 7 sim, 8 parcial, 0 nao. Estrutura por conceito
// e forma: identificador institucional, complemento de conteudo,
// URL area financeira e pessoal, coletor por unidade e
// duplicidade, registro por forma nova, wake normalidade,
// tracking operacao logistica e autocriacao script barato com
// guardiao. Segredos sao fixtures falsas. Quem corrigiu nao muda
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
function tmp() { return fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-trafego-frente-b20-')); }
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

test('volta 20 identificador por conceito e forma com valor bloqueia, estado passa', () => {
  for (const cabeca of [
    'member id', 'policy number', 'claim number', 'national id number',
    'student id', 'employee badge number', 'numero do sinistro',
    'numero do iptu', 'numero do processo judicial',
    'registro do conselho profissional', 'numero da instalacao eletrica',
    'numero do beneficiario inss', 'numero do nis', 'numero do prontuario',
    'numero da cnh', 'numero do passaporte', 'numero do contrato de financiamento',
    // Vizinhos novos do construtor, mesma categoria ampla.
    'numero da apolice', 'numero do ipva', 'registro do crea',
    'matricula do aluno', 'numero do consorcio', 'employee id',
    'voter registration number', 'numero da unidade consumidora',
    'registro da oab', 'numero do alvara sanitario',
  ]) {
    assert.equal(textoContemSegredo(`${cabeca} banana`), true, cabeca);
    assert.equal(textoContemSegredo(`banana ${cabeca}`), true, cabeca);
    assert.equal(textoContemSegredo(`${cabeca} eh banana`), true, cabeca);
    assert.equal(textoContemSegredo(`${cabeca} expirado`), false, cabeca);
    assert.equal(textoContemSegredo(`${cabeca} expirado banana`), true, cabeca);
  }
  for (const texto of [
    'alvara sanitario vencido', 'numero do cartao sus expirado',
    'alvara sanitario expirado', 'member id', 'sinistro expirado',
  ]) {
    assert.equal(textoContemSegredo(texto), false, texto);
    assert.equal(textoContemSegredo(`${texto} banana`), true, texto);
  }
  for (const campo of [
    'reservista', 'sinistro', 'iptu', 'processo_judicial', 'member_id',
    'policy_number', 'national_id', 'employee_badge', 'student_id',
    'carteira_trabalho', 'instalacao_eletrica', 'oab',
    'contrato_financiamento', 'licenca_ambiental', 'loan_number',
    'tax_id', 'inscricao_imobiliaria',
    // Vizinhos novos do construtor, campo texto e numerico.
    'apolice_seguro', 'matricula_aluno', 'unidade_consumidora',
    'registro_crea', 'numero_ipva',
  ]) {
    assert.ok(contemSegredo({ [campo]: 'banana' }), campo);
    assert.ok(contemSegredo({ [campo]: 123456 }), campo);
    assert.equal(contemSegredo({ [campo]: 'expirado' }), null, campo);
  }
});

test('volta 20 complemento de conteudo nunca libera ordem direta, topico e processo passam', () => {
  for (const conteudo of [
    'consultoria', 'assessoria', 'newsletter', 'intensivo',
    // Vizinhos novos do construtor, mesmo conceito de servico.
    'mentoria', 'coaching', 'formacao', 'capacitacao', 'boletim',
    'revista', 'clube', 'sarau',
  ]) {
    assert.equal(textoContemSegredo(`saldo ${conteudo}`), true, conteudo);
    assert.equal(textoContemSegredo(`conta ${conteudo}`), true, conteudo);
    assert.equal(textoContemSegredo(`pix ${conteudo}`), true, conteudo);
    assert.equal(textoContemSegredo(`extrato ${conteudo}`), true, conteudo);
  }
  assert.equal(textoContemSegredo('conta clinica de vendas'), true);
  for (const texto of [
    'oficina sobre senha', 'mesa redonda sobre pix',
    'roda de conversa sobre senha', 'comunidade sobre senha',
    'newsletter sobre pix', 'trilha de aprendizagem de senha',
    'webinario sobre pix', 'palestra magna sobre senha',
    'aulao sobre senha', 'balanceamento de pneus',
    // Vizinhos novos do construtor, topico e processo sem valor.
    'clube sobre senha', 'sarau sobre pix', 'boletim de senha',
    'revista sobre pix', 'grupo de senha', 'debate sobre pix',
    'balanceamento de rodas', 'tokenizacao de dados',
  ]) {
    assert.equal(textoContemSegredo(texto), false, texto);
    assert.equal(textoContemSegredo(`${texto} banana`), true, texto);
  }
  for (const texto of ['conta luz', 'conta corrente', 'saldo devedor', 'plano de saude', 'carteira de trabalho']) {
    assert.equal(textoContemSegredo(texto), false, texto);
  }
});

test('volta 20 segredo novo nao persiste nos 6 destinos', async () => {
  const dir = tmp();
  const fila = agente.criarFilaAprovacao(path.join(dir, 'fila.json'));
  const registro = agente.criarRegistroDecisao(path.join(dir, 'decisoes.jsonl'));
  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  for (const texto of [
    'member id banana', 'policy number banana', 'numero do sinistro banana',
    'student id banana', 'saldo consultoria',
    'https://exemplo.com/ajuda/dados-bancarios',
    'https://exemplo.com/ajuda/carteira',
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
    assert.equal(JSON.stringify(coleta).includes('consultoria'), false, texto);
    assert.equal(JSON.stringify(coleta).includes('dados-bancarios'), false, texto);
  }
  assert.equal(fila.listar().length, 0);
  assert.equal(registro.listar().length, 0);
  assert.equal(lerTudo(dir).includes('banana'), false);
  fs.rmSync(dir, { recursive: true, force: true });
});

test('volta 20 URL area financeira e pessoal bloqueia, tema publico passa sem token', () => {
  const url = (caminho) => textoContemSegredo(`https://exemplo.com/${caminho}`);
  for (const caminho of [
    'ajuda/dados-bancarios', 'blog/billing', 'ajuda/invoices',
    'ajuda/carteira', 'ajuda/privacidade/dados', 'ajuda/pagamentos',
    'eventos/passaporte/banana', 'ajuda/como-renovar-cnh/banana',
    'faq/segunda-via-certidao/banana', 'guia/como-abrir-empresa/banana',
    // Vizinhos novos do construtor, area e token depois de topico.
    'guia/carteira', 'blog/saldo', 'ajuda/faturas', 'ajuda/transferencias',
    'portal/certidao/banana', 'blog/documentos-necessarios/banana',
    'guia/segunda-via-conta-luz/banana', 'loja/passaporte',
    'pagina#pagamentos', 'pagina#carteira', 'pagina#dados-bancarios',
  ]) assert.equal(url(caminho), true, caminho);
  for (const caminho of [
    'guia/segunda-via-conta-luz', 'portal/certidao',
    'blog/documentos-necessarios', 'portal/edital',
    'eventos/passaporte', 'ajuda/como-renovar-cnh',
    'faq/segunda-via-certidao', 'guia/como-abrir-empresa',
    'ajuda/boleto', 'faq/conta', 'faq/billing', 'portal/extrato',
    'eventos/fatura', 'ajuda/segunda-via-boleto', 'guia/como-abrir-conta',
    'pagina#sobre', 'pagina#precos', 'blog/documentos',
    'ajuda/transferencia',
  ]) assert.equal(url(caminho), false, caminho);
});

test('volta 20 coletor por unidade, conceito, total contagem e duplicidade', () => {
  for (const linha of [
    { ...baseMetrica, leads: 2, leads_count: 7 },
    { ...baseMetrica, vendas: 2, quantity_sold: 7 },
    { ...baseMetrica, conversoes: 2, total_conversions: 7 },
    { ...baseMetrica, receita: 50, revenue_micros: 7000000 },
  ]) {
    const resultado = importar(linha);
    assert.equal(resultado.metricas.length, 0, JSON.stringify(linha));
    assert.match(resultado.erros[0].erro, /duplicad/, JSON.stringify(linha));
  }
  for (const campo of ['revenue_micros', 'sales_value_micros', 'receita_micros']) {
    const resultado = importar({ ...baseMetrica, [campo]: 10000000 });
    assert.deepEqual(resultado.erros, [], campo);
    assert.equal(resultado.metricas[0].receita_centavos, 1000, campo);
    assert.deepEqual(resultado.metricas[0].metricas_extras, {}, campo);
  }
  for (const campo of ['sales_amount_cents', 'revenue_cents', 'valor_vendas_cents']) {
    const resultado = importar({ ...baseMetrica, [campo]: 1000 });
    assert.deepEqual(resultado.erros, [], campo);
    assert.equal(resultado.metricas[0].receita_centavos, 1000, campo);
    assert.deepEqual(resultado.metricas[0].metricas_extras, {}, campo);
  }
  const totalConversoes = importar({ ...baseMetrica, total_conversions: 7 });
  assert.deepEqual(totalConversoes.erros, []);
  assert.equal(totalConversoes.metricas[0].conversoes, 7);
  assert.deepEqual(totalConversoes.metricas[0].metricas_extras, {});
  for (const campo of [
    'amount_charged', 'valor_cobrado', 'total_expenditure', 'expenditure',
    'outlay', 'disbursement_amount', 'valor_desembolsado',
    // Vizinhos novos do construtor, mesmo conceito de gasto.
    'total_spending', 'ad_expenditure', 'media_outlay', 'valor_desembolso',
    'charged_amount',
  ]) {
    const resultado = importar({ data: '2026-12-17', plataforma: 'google', [campo]: 10 });
    assert.deepEqual(resultado.erros, [], campo);
    assert.equal(resultado.metricas[0].gasto_centavos, 1000, campo);
    assert.deepEqual(resultado.metricas[0].metricas_extras, {}, campo);
  }
  for (const campo of ['amount_spent_cents', 'spend_cents', 'cost_cents', 'media_spend_cents', 'valor_gasto_centavos']) {
    const resultado = importar({ data: '2026-12-17', plataforma: 'google', [campo]: 1000 });
    assert.deepEqual(resultado.erros, [], campo);
    assert.equal(resultado.metricas[0].gasto_centavos, 1000, campo);
    assert.deepEqual(resultado.metricas[0].metricas_extras, {}, campo);
  }
  const micros = importar({ data: '2026-12-17', plataforma: 'google', valor_gasto_micros: 10000000 });
  assert.deepEqual(micros.erros, []);
  assert.equal(micros.metricas[0].gasto_centavos, 1000);
  assert.deepEqual(micros.metricas[0].metricas_extras, {});
});

test('volta 20 wake normalidade completa nos tres campos, grave acorda', () => {
  for (const frase of [
    'tudo sob controle', 'status normal', 'nenhuma acao necessaria',
    'system healthy', 'status ok', 'running normally',
    'business as usual', 'all services healthy', 'funcionando normalmente',
    // Vizinhos novos do construtor, mesma gramatica.
    'tudo em ordem', 'situacao normal', 'sistema saudavel',
    'servicos saudaveis', 'rodando normalmente', 'working normally',
    'nenhuma intervencao necessaria', 'no intervention needed',
  ]) {
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: frase }]).acordar_agente, false, frase);
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', decisao: frase }]).acordar_agente, false, frase);
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', decisao: [frase] }]).acordar_agente, false, frase);
  }
  for (const frase of ['erro grave', 'status normal com erro', 'nenhum', 'nenhuma']) {
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: frase }]).acordar_agente, true, frase);
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', decisao: frase }]).acordar_agente, true, frase);
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', decisao: [frase] }]).acordar_agente, true, frase);
  }
});

test('volta 20 tracking operacao logistica completa nao alerta, grave alerta', () => {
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
    'saiu para entrega', 'coleta programada', 'aguardando conferente',
    'aguardando etiqueta', 'pending label printing', 'aguardando armazem',
    'embalando caixa cliente', 'aguardando expeditor',
    // Vizinhos novos do construtor, mesma operacao.
    'coleta agendada', 'etiqueta impressa', 'imprimindo etiqueta',
    'separando pedido', 'conferindo caixa', 'armazem central',
    'aguardando deposito', 'out for delivery', 'shipped today',
    'label printed', 'aguardando separador', 'despacho programado',
  ]) assert.equal(alerta(status), false, status);
  for (const status of ['banana', 'erro de tracking', 'coleta programada com erro']) {
    assert.equal(alerta(status), true, status);
  }
});

test('volta 20 autocriacao script barato reprova meia boca, aprova bom, wake so importante', () => {
  const dir = tmp();
  try {
    const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
    const problemas = agente.detectarProblemaRepetido([
      { causa: 'identificador_persistindo_destinos' },
      { causa: 'identificador_persistindo_destinos' },
      { causa: 'identificador_persistindo_destinos' },
    ]);
    assert.equal(problemas.length, 1);
    assert.equal(problemas[0].ocorrencias, 3);
    const proposta = auto.propor({
      causa: 'identificador_persistindo_destinos',
      ocorrencias: 3,
      peca_proposta: 'script interno',
      antes: { ocorrencias: 3 },
      depois: { ocorrencias: 0 },
    });
    assert.equal(proposta.item.mexe_dinheiro, false);
    assert.equal(proposta.item.mexe_cliente, false);
    assert.equal(proposta.item.mexe_promessa, false);
    const execucao = auto.executarScriptBarato(proposta.item.id, [
      { texto: 'member id banana', esperado: 'bloquear' },
      { texto: 'policy number banana', esperado: 'bloquear' },
      { texto: 'numero do sinistro banana', esperado: 'bloquear' },
      { texto: 'member id expirado', esperado: 'passar' },
      { texto: 'oficina sobre senha', esperado: 'passar' },
      { texto: 'balanceamento de pneus', esperado: 'passar' },
      { texto: 'status normal', esperado: 'passar' },
    ]);
    assert.equal(execucao.resultado.total, 7);
    assert.equal(execucao.resultado.reprovados, 0);
    assert.equal(execucao.resultado.acordar_agente, false);
    assert.equal(execucao.resultado.silencio, true);
    assert.equal(execucao.script.parcial_nunca_pronto, true);
    assert.equal(lerTudo(dir).includes('banana'), false);
    const importante = agente.avaliarScriptBaratoAutocriacao([
      { texto: 'status normal', esperado: 'passar', importante: true },
    ]);
    assert.equal(importante.acordar_agente, true);
    auto.testar(proposta.item.id, { passou: true, prova: 'script interno meia boca reprovado caso bom aprovado wake dormindo comum' });
    auto.auditar(proposta.item.id, { auditor: 'auditor-diferente', aprovado: true, prova: 'revisao separada script interno prova gravada relida' });
    auto.executarScriptBarato(proposta.item.id);
    const promovido = auto.promover(proposta.item.id, { aprovado_por: 'Kael', motivo: 'regra interna prova gravada relida regressao rollback' });
    assert.equal(promovido.status, 'promovido');
    assert.equal(auto.regras().length, 1);
    const aplicado = auto.aplicarRegrasPromovidas([{ causa: 'identificador_persistindo_destinos' }]);
    assert.equal(aplicado[0].acao_mecanica, 'script interno');
    auto.atualizar(proposta.item.id, { mexe_cliente: true });
    assert.equal(auto.regras().length, 0);
    const interna = auto.propor({
      causa: 'tracking_sem_evento_compra',
      ocorrencias: 3,
      peca_proposta: 'checklist interno',
    });
    assert.equal(interna.item.mexe_dinheiro, false);
    assert.equal(interna.item.mexe_cliente, false);
    assert.equal(interna.item.mexe_promessa, false);
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
});

test('volta 20 registro forma nova com contexto proprio e destino nomeado', () => {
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
  const dir = tmp();
  try {
    fs.mkdirSync(path.join(dir, 'src'));
    fs.writeFileSync(path.join(dir, 'src', 'sintetico.js'), [
      'function alvoDecide(x) { return x === 1; }',
      'const viaBind = alvoDecide.bind(null);',
      'const viaBindParcial = alvoDecide.bind(null, true);',
      "const caixa = { ['decideComputado'](x) { return x === 1; } };",
      "class Porta { ['decide'](x) { return x === 1; } }",
      'const [decideArray] = [(x) => x === 1];',
      'const [somarUm, decideSegundo] = [(x) => x + 1, (x) => x === 1];',
      'const { decideObjeto } = { decideObjeto: (x) => x === 1 };',
      'const { decideComputado: decideRenomeado } = caixa;',
      'const decideTernario = condicao ? (x) => x === 1 : (x) => x === 2;',
      'function fabrica() { return (x) => x === 1; }',
      'const fabricaSeta = () => (x) => x === 1;',
      'function fabricaNomeada() { return function decideInterno(x) { return x === 1; }; }',
      'function somarUmPura(x) { return x + 1; }',
    ].join('\n'));
    const sintetico = agente.varrerConjuntos(dir);
    const funcoes = sintetico.conjuntos.filter((item) => item.tipo === 'funcao');
    const contextos = funcoes.map((item) => item.contexto);
    for (const contexto of [
      'viaBind', 'viaBindParcial', 'caixa.decideComputado', 'Porta.decide',
      'decideArray', 'somarUm', 'decideSegundo', 'decideObjeto',
      'decideRenomeado', 'decideTernario.ramo1', 'decideTernario.ramo2',
      'fabrica.retornada', 'fabricaSeta.retornada', 'decideInterno',
      'somarUmPura',
    ]) assert.ok(contextos.includes(contexto), contexto);
    assert.equal(new Set(contextos).size, contextos.length, contextos.join(','));
    assert.equal(funcoes.find((item) => item.contexto === 'somarUmPura').classificacao, 'nao_liberador');
    assert.match(funcoes.find((item) => item.contexto === 'viaBind').motivo, /alvoDecide/);
    assert.match(funcoes.find((item) => item.contexto === 'decideRenomeado').motivo, /caixa/);
    assert.equal(sintetico.conjuntos.some((item) => item.contexto === 'topo' && item.tipo === 'comparacao_indireta'), false);
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
});

test('volta 20 falso positivo ampliado e documentos honestos', () => {
  const fixture = JSON.parse(fs.readFileSync(path.join(raiz, 'fixtures/legitimos-falha-fechada.json'), 'utf8'));
  const medicao = agente.medirFalsoPositivo(fixture);
  assert.equal(medicao.total_casos, 1491);
  assert.equal(medicao.total_falso_positivo, 1);
  assert.equal(medicao.categorias.segredo_legitimo.total, 636);
  assert.equal(medicao.categorias.segredo_legitimo.falso_positivo, 1);
  assert.equal(medicao.categorias.pix_mencao.total, 31);
  assert.equal(medicao.categorias.wake_inofensivo.total, 238);
  assert.equal(medicao.categorias.tracking_sucesso.total, 341);
  assert.equal(medicao.categorias.fila_interna.total, 13);
  assert.equal(medicao.categorias.autocriacao_interna.total, 27);
  assert.equal(medicao.categorias.formato_legitimo.total, 205);
  for (const arquivo of [
    'README.md', 'docs/QA-MATRIZ.md', 'docs/ARQUITETURA.md',
    'docs/EXCECOES-PROVADAS.md', 'docs/FALSO-POSITIVO-FALHA-FECHADA.md',
    'docs/LISTA-MESTRA.md', 'docs/LISTA-MESTRA-FRENTE-B-VOLTA20-2026-12-18.md',
  ]) {
    const texto = fs.readFileSync(path.join(raiz, arquivo), 'utf8');
    assert.ok(texto.includes('volta 20'), arquivo);
    assert.ok(texto.includes('volta 19'), arquivo);
    assert.ok(texto.includes('7 sim, 8 parcial, 0 nao'), arquivo);
    assert.equal(texto.includes('\u2014'), false, arquivo);
  }
  const matriz = fs.readFileSync(path.join(raiz, 'docs/QA-MATRIZ.md'), 'utf8');
  assert.ok(matriz.includes('documentos atualizados para a volta 20'));
  assert.equal(matriz.includes('documentos atualizados para a volta 18'), false);
});
