'use strict';

// Volta 21 da Frente B: furos da auditoria independente da volta
// 20 fechados por regra estrutural, com vizinhos novos alem dos
// exemplos do auditor. Estado honesto: 7 sim, 8 parcial
// temporario, 0 nao, aguardando reauditoria diferente.

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const agente = require('../src');
const { textoContemSegredo, contemSegredo } = require('../src/utils');

const raiz = path.join(__dirname, '..');
const ler = (relativo) => fs.readFileSync(path.join(raiz, relativo), 'utf8');

function temporario(t) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-trafego-volta21-'));
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }));
  return dir;
}

const baseColetor = { data: '2026-12-17', plataforma: 'google', gasto: 10 };
const importar = (linha) => {
  const resultado = agente.importarTexto(JSON.stringify([linha]), 'json', 'google');
  if (resultado.erros && resultado.erros.length) throw new Error(resultado.erros[0].erro);
  return resultado;
};

test('volta 21 identificador com valor bloqueia, estado sem valor passa', async (t) => {
  const bloqueiam = [
    'numero do hidrometro banana', 'numero do medidor de energia banana',
    'tenant id banana', 'borrower id banana',
    'numero do cadastro imobiliario banana', 'numero da guia de recolhimento banana',
    'banana numero da escritura do imovel', 'banana health plan card number',
    'banana numero do licenciamento do veiculo',
    'numero do hidrometro eh banana', 'numero do hidrometro: banana',
    'numero da instalacao banana', 'codigo do medidor banana',
    'locatario id banana', 'mutuario id banana',
    'inscricao imobiliaria banana', 'numero da guia de pagamento banana',
    'numero da matricula do imovel banana', 'numero da carteira do convenio banana',
    'numero do hidrometro vencido banana', 'tenant id cancelado banana',
    'processo seletivo banana', 'pix da loja banana', 'extrato de tomate banana',
  ];
  for (const texto of bloqueiam) assert.equal(textoContemSegredo(texto), true, texto);
  const passam = [
    'numero do contrato de locacao vencido', 'insurance claim id cancelado',
    'mortgage account number vencido', 'numero da conta de energia cancelado',
    'employee payroll id vencido', 'processo seletivo', 'iptu atrasado',
    'passaporte para o sucesso', 'saldo de gols', 'processo de vendas',
    'extrato de tomate', 'pix da loja', 'manual de senha', 'guia de pix',
    'oficina sobre senha', 'escola de idiomas', 'mentoria de carreira',
    'numero de paginas 10', 'extrato de baunilha', 'saldo de pontos',
    'processo de contratacao', 'pix da padaria',
  ];
  for (const texto of passam) assert.equal(textoContemSegredo(texto), false, texto);
  for (const campo of ['hidrometro', 'medidor_energia', 'tenant_id', 'borrower_id',
    'cadastro_imobiliario', 'pension_number', 'mortgage_account', 'guia_recolhimento',
    'escritura_imovel', 'licenciamento_veiculo', 'health_plan_card', 'locatario_id', 'mutuario_id']) {
    assert.equal(Boolean(contemSegredo({ [campo]: 'banana' })), true, campo);
    assert.equal(Boolean(contemSegredo({ [campo]: 123456 })), true, campo);
    assert.equal(Boolean(contemSegredo({ [campo]: 'expirado' })), false, campo);
  }
  assert.equal(Boolean(contemSegredo({ earnings_cents: 123 })), false);
  // Seis destinos sem persistir, temporario gravado e relido vazio.
  const dir = temporario(t);
  const metricas = JSON.parse(ler('fixtures/metricas.json')).metricas;
  const fila = agente.criarFilaAprovacao(path.join(dir, 'fila.json'));
  const registro = agente.criarRegistroDecisao(path.join(dir, 'registro.jsonl'));
  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  const cabecas = ['numero do hidrometro banana', 'tenant id banana', 'borrower id banana',
    'numero do cadastro imobiliario banana', 'numero da guia de recolhimento banana',
    'numero da escritura do imovel banana'];
  for (const texto of cabecas) {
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
  const lerTudo = (alvo) => (!fs.existsSync(alvo) ? '' : fs.readdirSync(alvo, { withFileTypes: true })
    .map((entrada) => (entrada.isDirectory() ? lerTudo(path.join(alvo, entrada.name)) : fs.readFileSync(path.join(alvo, entrada.name), 'utf8'))).join('\n'));
  assert.equal(lerTudo(dir).includes('banana'), false);
});

test('volta 21 genitivo forte de servico nunca libera', () => {
  for (const texto of ['escola de pix', 'academia de saldo', 'laboratorio de senha',
    'clinica de saldo', 'consultoria de saldo', 'assessoria de pix',
    'mentoria de conta', 'coaching de senha', 'agencia de pix', 'consultorio de saldo']) {
    assert.equal(textoContemSegredo(texto), true, texto);
  }
});

test('volta 21 URL area privada, token depois de topico e tema publico', () => {
  const bloqueiam = ['configuracoes/privacidade', 'settings/privacy',
    'preferencias/notificacoes', 'configuracoes/conta', 'ajustes/seguranca',
    'faq/titulo-eleitor/banana', 'ajuda/matricula-escolar/banana',
    'eventos/credenciamento/banana', 'faq/billings', 'faq/billing2',
    'blog/saldo', 'guia/carteira', 'blog/historia-do-pix/banana',
    'faq/licenciamento/banana', 'ajuda/escritura-imovel/banana',
    'blog/dicas-de-senha/banana'];
  for (const rota of bloqueiam) {
    assert.equal(textoContemSegredo(`https://exemplo.com/${rota}`), true, rota);
  }
  const passam = ['configuracoes/ajuda', 'faq/titulo-eleitor',
    'ajuda/matricula-escolar', 'eventos/credenciamento', 'faq/billing',
    'blog/historia-do-pix', 'guia/como-funciona-boleto', 'portal/transparencia',
    'blog/dicas-de-senha', 'portal/renavam', 'portal/ouvidoria',
    'guia/dicas-de-cartao', 'portal/iptu', 'blog/senha', 'ajuda/senha'];
  for (const rota of passam) {
    assert.equal(textoContemSegredo(`https://exemplo.com/${rota}`), false, rota);
  }
});

test('volta 21 coletor duplicidade, conceito, unidade e total sales', () => {
  assert.throws(() => importar({ ...baseColetor, vendas: 2, total_orders: 7 }), /duplicad[ao] divergente/);
  assert.throws(() => importar({ ...baseColetor, total_orders: 7, vendas: 2 }), /duplicad[ao] divergente/);
  assert.throws(() => importar({ ...baseColetor, vendas: 2, orders_count: 7 }), /duplicad[ao] divergente/);
  assert.throws(() => importar({ ...baseColetor, receita: 50, gross_revenue: 70 }), /duplicad[ao] divergente/);
  assert.throws(() => importar({ ...baseColetor, cliques: 2, click_count: 7 }), /duplicad[ao] divergente/);
  assert.throws(() => importar({ ...baseColetor, leads: 2, signups_total: 7 }), /duplicad[ao] divergente/);
  assert.equal(importar({ ...baseColetor, proceeds_amount: 70 }).metricas[0].receita_centavos, 7000);
  assert.equal(importar({ ...baseColetor, click_count: 7 }).metricas[0].cliques, 7);
  assert.equal(importar({ ...baseColetor, signups_total: 7 }).metricas[0].leads, 7);
  assert.equal(importar({ ...baseColetor, sales_micros: 7000000 }).metricas[0].receita_centavos, 700);
  for (const campo of ['promo_expense', 'funds_spent', 'total_investment_spent']) {
    assert.equal(importar({ data: '2026-12-17', plataforma: 'google', [campo]: 10 }).metricas[0].gasto_centavos, 1000, campo);
  }
  const unidadesGasto = [['spend_milli', 10000], ['cost_milliunits', 10000],
    ['amount_micro', 10000000], ['spend_cent', 1000], ['gasto_centavo', 1000],
    ['spend_in_cents', 1000], ['cost_in_micros', 10000000]];
  for (const [campo, valor] of unidadesGasto) {
    assert.equal(importar({ data: '2026-12-17', plataforma: 'google', [campo]: valor }).metricas[0].gasto_centavos, 1000, campo);
  }
  assert.equal(importar({ ...baseColetor, revenue_milli: 50000 }).metricas[0].receita_centavos, 5000);
  assert.equal(importar({ ...baseColetor, receita_centavo: 5000 }).metricas[0].receita_centavos, 5000);
  assert.equal(importar({ ...baseColetor, revenue_in_micros: 50000000 }).metricas[0].receita_centavos, 5000);
  assert.equal(importar({ ...baseColetor, earnings_cents: 1000 }).metricas[0].receita_centavos, 1000);
  // Regra provada total sales: sem marca de contagem e receita,
  // com marca de contagem e contagem, total orders plural e
  // contagem de pedidos, order total singular e valor do pedido.
  assert.equal(importar({ ...baseColetor, total_sales: 7 }).metricas[0].receita_centavos, 700);
  assert.equal(importar({ ...baseColetor, sales_count: 7 }).metricas[0].vendas, 7);
  assert.equal(importar({ ...baseColetor, total_sales_count: 7 }).metricas[0].vendas, 7);
  assert.equal(importar({ ...baseColetor, total_orders: 7 }).metricas[0].vendas, 7);
  assert.equal(importar({ ...baseColetor, order_total: 70 }).metricas[0].receita_centavos, 7000);
});

test('volta 21 registro forma indireta com contexto proprio e unico', (t) => {
  const dir = temporario(t);
  fs.mkdirSync(path.join(dir, 'src'));
  fs.writeFileSync(path.join(dir, 'src', 'sintetico.js'), [
    'function alvoDecide(x) { return x === 1; }',
    'function reservaDecide(x) { return x === 2; }',
    'const viaIndice = [alvoDecide][0];',
    'const caixa = { decide: alvoDecide };',
    "const viaChave = caixa['decide'];",
    'const viaChavePonto = caixa.decide;',
    'const viaLogico = condicao && alvoDecide;',
    'const viaOu = alvoDecide || reservaDecide;',
    'let viaSeparada;',
    'viaSeparada = alvoDecide;',
    'const achado = lista.find((x) => x === 1);',
    'const { interno: { decideAninhado } } = caixa2;',
    'const [[decideArrayAninhado]] = [[alvoDecide]];',
    'const chaveDinamica = "decide";',
    'const caixaDinamica = { [chaveDinamica](x) { return x === 1; } };',
    'class Porta { [Symbol.iterator]() { return this; } }',
    'const viaProxy = new Proxy(alvoDecide, {});',
    'function fabricaSwitch(x) { switch (x) { case 1: return (y) => y === 1; case 2: return (y) => y === 2; default: return (y) => y === 3; } }',
    'function somarUmPura(x) { return x + 1; }',
  ].join('\n'));
  const registro = agente.varrerConjuntos(dir);
  const funcoes = registro.conjuntos.filter((item) => item.tipo === 'funcao');
  const contextos = funcoes.map((item) => item.contexto);
  for (const esperado of ['viaIndice', 'viaChave', 'viaChavePonto', 'viaLogico',
    'viaOu', 'viaSeparada', 'lista.find.callback', 'decideAninhado',
    'decideArrayAninhado', 'caixaDinamica.[chaveDinamica]',
    'Porta.Symbol.iterator', 'viaProxy', 'fabricaSwitch.retornada',
    'fabricaSwitch.retornada.2', 'fabricaSwitch.retornada.3', 'somarUmPura']) {
    assert.ok(contextos.includes(esperado), esperado);
  }
  assert.equal(new Set(contextos).size, contextos.length);
  assert.equal(new Set(registro.conjuntos.map((item) => item.id)).size, registro.conjuntos.length);
  const delegacao = funcoes.find((item) => item.contexto === 'viaIndice');
  assert.equal(delegacao.classificacao, 'derivado_de_liberador');
  assert.match(delegacao.motivo, /alvoDecide/);
  assert.equal(funcoes.find((item) => item.contexto === 'somarUmPura').classificacao, 'nao_liberador');
});

test('volta 21 autocriacao promocao so com script executado e guardiao', (t) => {
  const dir = temporario(t);
  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  const proposta = auto.propor({ causa: 'tracking_sem_evento_compra', ocorrencias: 3, peca_proposta: 'script interno' });
  auto.testar(proposta.item.id, { passou: true, prova: 'fixture com evento sem compra detectado' });
  auto.auditar(proposta.item.id, { auditor: 'auditor-diferente', aprovado: true, prova: 'revisao separada do criador' });
  assert.throws(() => auto.promover(proposta.item.id, { aprovado_por: 'Thomas', motivo: 'regra interna sem dinheiro, cliente ou promessa' }), /script barato executado/);
  const execucao = auto.executarScriptBarato(proposta.item.id);
  assert.equal(execucao.resultado.reprovados, 0);
  assert.ok(fs.existsSync(execucao.script.arquivo));
  assert.match(execucao.script.arquivo, /\.js$/);
  assert.equal(execucao.guardiao.reprovou_parcial, true);
  const promovido = auto.promover(proposta.item.id, { aprovado_por: 'Thomas', motivo: 'regra interna sem dinheiro, cliente ou promessa' });
  assert.equal(promovido.status, 'promovido');
  // Reprovacao de script acorda agente, caso bom dorme.
  const reprovado = agente.avaliarScriptBaratoAutocriacao([{ texto: 'status normal', esperado: 'bloquear' }]);
  assert.equal(reprovado.reprovados, 1);
  assert.equal(reprovado.acordar_agente, true);
  assert.equal(reprovado.silencio, false);
  const aprovado = agente.avaliarScriptBaratoAutocriacao([{ texto: 'member id banana', esperado: 'bloquear' }, { texto: 'member id expirado', esperado: 'passar' }]);
  assert.equal(aprovado.acordar_agente, false);
  assert.equal(aprovado.silencio, true);
  const guardiao = agente.executarGuardiaoAutocriacao();
  assert.equal(guardiao.aprovado, false);
  assert.equal(guardiao.reprovou_parcial, true);
  // Rollback revogando continua.
  auto.testar(proposta.item.id, { passou: false, prova: 'regressao nova reprovando regra' });
  assert.equal(auto.listarFila().find((item) => item.id === proposta.item.id).status, 'teste_reprovado');
  assert.equal(auto.regras().some((regra) => regra.id === proposta.item.id), false);
});

test('volta 21 wake normalidade dorme e grave junto acorda', () => {
  const dormem = ['system operational', 'dia tranquilo', 'dentro do esperado',
    'as expected', 'within normal range', 'all systems operational',
    'tudo certo por aqui', 'dia calmo', 'manha tranquila', 'tudo certo por ai',
    'dentro do previsto', 'as planned', 'within expected range', 'noite tranquila'];
  for (const frase of dormem) {
    assert.equal(agente.avaliarWake([{ id: 'x', tipo: 'info', titulo: frase }]).acordar_agente, false, frase);
    assert.equal(agente.avaliarWake([{ id: 'x', tipo: 'info', titulo: 'status normal', decisao_escalar: frase }]).acordar_agente, false, frase);
    assert.equal(agente.avaliarWake([{ id: 'x', tipo: 'info', titulo: 'status normal', decisoes: [frase] }]).acordar_agente, false, frase);
  }
  assert.equal(agente.avaliarWake([{ id: 'x', tipo: 'info', titulo: 'everything fine mas erro grave' }]).acordar_agente, true);
  assert.equal(agente.avaliarWake([{ id: 'x', tipo: 'info', titulo: 'banana' }]).acordar_agente, true);
});

test('volta 21 tracking operacao logistica nao alerta, grave alerta', () => {
  const base = [{ nome: 'PageView', event_id: 'p' },
    { nome: 'Lead', event_id: 'l', utm_source: 'google' },
    { nome: 'Purchase', event_id: 'c', utm_source: 'google' }];
  const alerta = (status) => agente.vigiaTracking([...base,
    { nome: 'Lead', event_id: 'x', utm_source: 'google', status }],
  { gasto_centavos: 10000 }).alertas.some((item) => item.tipo === 'tracking_erro');
  for (const status of ['saiu do centro de distribuicao', 'entrega reagendada',
    'aguardando coleta reversa', 'parcel at depot', 'carregando caminhao',
    'estoque conferido', 'romaneio emitido', 'carga paletizada',
    'vehicle loaded', 'awaiting forklift', 'aguardando empilhadeira',
    'veiculo carregado', 'carga filmada', 'romaneio impresso',
    'entrega remarcada', 'parcel at hub', 'saiu do hub', 'carregando van',
    'descarregando caminhao', 'manifesto emitido', 'carga unitizada']) {
    assert.equal(alerta(status), false, status);
  }
  for (const status of ['banana', 'erro grave', 'coleta reversa com erro']) {
    assert.equal(alerta(status), true, status);
  }
});

test('volta 21 falso positivo ampliado e documentos honestos', () => {
  const fixture = JSON.parse(ler('fixtures/legitimos-falha-fechada.json'));
  const medicao = agente.medirFalsoPositivo(fixture);
  assert.equal(medicao.total_casos, 1491);
  assert.equal(medicao.categorias.segredo_legitimo.total, 636);
  assert.equal(medicao.categorias.wake_inofensivo.total, 238);
  assert.equal(medicao.categorias.tracking_sucesso.total, 341);
  assert.equal(medicao.categorias.formato_legitimo.total, 205);
  assert.equal(medicao.categorias.autocriacao_interna.total, 27);
  assert.equal(medicao.total_falso_positivo, 1);
  for (const relativo of ['README.md', 'docs/QA-MATRIZ.md', 'docs/ARQUITETURA.md',
    'docs/EXCECOES-PROVADAS.md', 'docs/FALSO-POSITIVO-FALHA-FECHADA.md',
    'docs/LISTA-MESTRA.md', 'docs/LISTA-MESTRA-FRENTE-B-VOLTA21-2026-12-18.md']) {
    const texto = ler(relativo);
    assert.match(texto, /volta 21/i, relativo);
    assert.match(texto, /7 sim, 8 parcial/, relativo);
    assert.equal(texto.includes('—'), false, relativo);
  }
  const falsoPositivo = ler('docs/FALSO-POSITIVO-FALHA-FECHADA.md');
  assert.match(falsoPositivo, /1116 casos/);
  assert.match(falsoPositivo, /486/);
  const registro = JSON.parse(ler('docs/REGISTRO-CONJUNTOS.json'));
  assert.equal(registro.versao, 'volta 26, 18/12/2026');
  assert.equal(new Set(registro.conjuntos.map((item) => item.id)).size, registro.conjuntos.length);
  const excecoes = ler('docs/EXCECOES-PROVADAS.md');
  for (const excecao of agente.EXCECOES_PROVADAS) {
    assert.ok(excecoes.includes(`| ${excecao.nome} | ${excecao.escopo} | ${excecao.dono} | ${excecao.teste} | ${excecao.registro} |`), excecao.nome);
  }
});
