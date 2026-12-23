'use strict';

// Volta 22 da Frente B: furos da auditoria independente da volta
// 21 fechados por regra estrutural, com vizinhos novos alem dos
// exemplos do auditor. Estado honesto: 7 sim, 8 parcial
// temporario, 0 nao, aguardando reauditoria diferente.

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const crypto = require('node:crypto');
const agente = require('../src');
const { textoContemSegredo, contemSegredo } = require('../src/utils');

const raiz = path.join(__dirname, '..');
const ler = (relativo) => fs.readFileSync(path.join(raiz, relativo), 'utf8');

function temporario(t) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-trafego-volta22-'));
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }));
  return dir;
}

const baseColetor = { data: '2026-12-17', plataforma: 'google', gasto: 10 };
const importar = (linha) => {
  const resultado = agente.importarTexto(JSON.stringify([linha]), 'json', 'google');
  if (resultado.erros && resultado.erros.length) throw new Error(resultado.erros[0].erro);
  return resultado;
};

test('volta 22 identificador com valor bloqueia, estado e comum passam', async (t) => {
  const bloqueiam = [
    'subscriber id cancelado banana', 'numero da guia de internacao banana',
    'banana subscriber id cancelado', 'guia de internacao banana',
    'ficha cadastral banana', 'beneficiary number banana',
    'policyholder id banana', 'guarantor id banana',
    'numero do auto de infracao banana', 'ordem de servico banana',
    'custody account banana', 'benefit card number banana',
    'dependente id suspenso banana', 'numero da ficha do paciente banana',
    'assinante numero banana', 'titular conta banana',
  ];
  for (const texto of bloqueiam) assert.equal(textoContemSegredo(texto), true, texto);
  const passam = [
    'numero do auto de infracao arquivado', 'numero da ficha cadastral inativo',
    'policyholder id suspended', 'numero de visualizacoes 42',
    'codigo do produto banana', 'numero do pedido de compra banana',
    'subscriber id expirado', 'ficha cadastral arquivada',
    'guia de internacao', 'ordem de servico', 'numero de cliques 42',
    'codigo da peca banana', 'numero do pedido de venda banana',
    'dependente id suspenso', 'assinante numero expirado',
  ];
  for (const texto of passam) assert.equal(textoContemSegredo(texto), false, texto);
  for (const campo of ['ficha_cadastral', 'subscriber_id', 'guarantor_id',
    'policyholder_id', 'ordem_servico_numero', 'beneficiary_number',
    'guia_internacao', 'custody_account', 'benefit_card_number',
    'dependente_id', 'assinante_numero']) {
    assert.equal(Boolean(contemSegredo({ [campo]: 'banana' })), true, campo);
    assert.equal(Boolean(contemSegredo({ [campo]: 123456 })), true, campo);
    assert.equal(Boolean(contemSegredo({ [campo]: 'expirado' })), false, campo);
  }
  for (const campo of ['ponto_entrega_codigo', 'codigo_produto']) {
    assert.equal(Boolean(contemSegredo({ [campo]: 'banana' })), false, campo);
    assert.equal(Boolean(contemSegredo({ [campo]: 42 })), false, campo);
    assert.equal(Boolean(contemSegredo({ [campo]: 'expirado' })), false, campo);
  }
  // Seis destinos sem persistir, temporario gravado e relido vazio.
  const dir = temporario(t);
  const metricas = JSON.parse(ler('fixtures/metricas.json')).metricas;
  const fila = agente.criarFilaAprovacao(path.join(dir, 'fila.json'));
  const registro = agente.criarRegistroDecisao(path.join(dir, 'registro.jsonl'));
  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  for (const texto of ['subscriber id cancelado banana', 'numero da guia de internacao banana',
    'ficha cadastral banana', 'beneficiary number banana']) {
    assert.throws(() => agente.relatorio(metricas, 'diario', { leitura: texto }), /segredo/, texto);
    assert.throws(() => fila.adicionar({ tipo: 'relatorio', titulo: 'relatorio interno', detalhe: texto, valor_centavos: 0 }), /segredo/, texto);
    assert.throws(() => registro.registrar({ decisao: 'manter', motivo: texto }), /segredo/, texto);
    assert.throws(() => agente.avaliarWake([{ id: 'w', tipo: 'erro', titulo: 'falha', detalhe: texto }]), /segredo/, texto);
    assert.throws(() => auto.propor({ causa: texto, ocorrencias: 3, peca_proposta: 'script interno' }), /segredo/, texto);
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

test('volta 22 genitivo forte, artefato e comum plausivel', () => {
  for (const texto of ['seminario de pix', 'workshop de saldo', 'imersao de senha',
    'bootcamp de conta', 'masterclass de pix', 'fabrica de saldo', 'coletivo de conta',
    'curso de pix', 'oficina de senha', 'palestra de senha', 'comunidade de token',
    'clube de saldo', 'aulao de conta', 'cartilha sobre pix banana',
    'pix da feira banana', 'processo de devolucao banana', 'extrato de acai banana']) {
    assert.equal(textoContemSegredo(texto), true, texto);
  }
  for (const texto of ['cartilha sobre pix', 'palestra sobre senha segura',
    'manual de senha', 'guia de pix', 'seminario sobre pix', 'curso sobre pix',
    'oficina sobre senha', 'pix da feira', 'processo de devolucao',
    'passaporte para a leitura', 'plano de saude da empresa', 'extrato de acai',
    'pix da loja', 'processo de reembolso', 'extrato de tomate', 'saldo de gols']) {
    assert.equal(textoContemSegredo(texto), false, texto);
  }
});

test('volta 22 URL token, fragmento privado, excecao exata e tema publico', () => {
  const bloqueiam = ['faq/prontuario/banana', 'blog/auto-infracao/banana',
    'faq/ficha-cadastral/banana', 'portal/guia-internacao/banana',
    'ajuda/subscriber/banana', 'faq/billing-ajuda', 'faq/billingg',
    'settings#privacy', 'configuracoes#privacidade', 'ajustes#seguranca',
    'preferencias#notificacoes', 'settings#security'];
  for (const rota of bloqueiam) {
    assert.equal(textoContemSegredo(`https://exemplo.com/${rota}`), true, rota);
  }
  const passam = ['blog/dicas-de-cartao-credito', 'blog/dicas-de-cartao-debito',
    'portal/transparencia-fiscal', 'blog/guia-de-senha-segura',
    'portal/ouvidoria-geral', 'faq/billing', 'blog/cartilha-sobre-pix',
    'portal/transparencia', 'blog/dicas-de-senha', 'faq/prontuario',
    'blog/auto-infracao', 'portal/ouvidoria', 'guia/como-funciona-boleto',
    'blog/historia-do-pix'];
  for (const rota of passam) {
    assert.equal(textoContemSegredo(`https://exemplo.com/${rota}`), false, rota);
  }
});

test('volta 22 coletor dinheiro, contagem, total, duplicidade e extra', () => {
  // Dinheiro que nao e receita, volta 24: payout, settlement,
  // commission, refund, profit, bonus e cashback mapeiam
  // canonico proprio com sinal, nunca receita. Transacao,
  // compra e pedido total continuam receita.
  const dinheiroNaoReceita24 = {
    payout_amount: ['repasse_centavos', -700],
    settlement_amount: ['liquidacao_centavos', 700],
    commission_amount: ['comissao_centavos', -700],
    refund_amount: ['reembolso_centavos', -700],
    profit_amount: ['lucro_centavos', 700],
    bonus_payout_total: ['repasse_centavos', -700],
    cashback_amount: ['cashback_centavos', 700],
  };
  for (const [campo, [canonico, valor]] of Object.entries(dinheiroNaoReceita24)) {
    const metrica = importar({ ...baseColetor, [campo]: 7 }).metricas[0];
    assert.equal(metrica.receita_centavos, null, campo);
    assert.equal(metrica.metricas_extras[canonico], valor, campo);
  }
  for (const campo of ['transaction_total', 'purchase_total', 'order_total']) {
    const metrica = importar({ ...baseColetor, [campo]: 7 }).metricas[0];
    assert.equal(metrica.receita_centavos, 700, campo);
    assert.deepEqual(metrica.metricas_extras, {}, campo);
  }
  assert.equal(importar({ ...baseColetor, reach_count: 7 }).metricas[0].metricas_extras.alcance, 7);
  assert.equal(importar({ ...baseColetor, sign_up_count: 7 }).metricas[0].leads, 7);
  assert.equal(importar({ ...baseColetor, checkout_count: 7 }).metricas[0].conversoes, 7);
  assert.equal(importar({ ...baseColetor, total_checkouts: 7 }).metricas[0].conversoes, 7);
  for (const campo of ['items_sold', 'transactions_count', 'total_transactions']) {
    assert.equal(importar({ ...baseColetor, [campo]: 7 }).metricas[0].vendas, 7, campo);
  }
  for (const campo of ['banana_amount', 'banana_count', 'banana_total']) {
    assert.throws(() => importar({ ...baseColetor, [campo]: 7 }), /nao reconhecido/, campo);
  }
  assert.equal(importar({ ...baseColetor, session_count: 100 }).metricas[0].metricas_extras.session_count, 100);
  assert.equal(importar({ ...baseColetor, engajamento_total: 7 }).metricas[0].metricas_extras.engajamento_total, 7);
  assert.throws(() => importar({ ...baseColetor, alcance: 100, reach: 200 }), /duplicado divergente/);
  assert.equal(importar({ ...baseColetor, alcance: 100, reach: 100 }).metricas[0].metricas_extras.alcance, 100);
  const leadsConversoes = importar({ ...baseColetor, leads: 3, conversions: 8 }).metricas[0];
  assert.equal(leadsConversoes.leads, 3);
  assert.equal(leadsConversoes.conversoes, 8);
  assert.deepEqual(leadsConversoes.metricas_extras, {});
  assert.throws(() => importar({ ...baseColetor, vendas: 2, transactions_count: 7 }), /duplicad[ao] divergente/);
});

test('volta 22 autocriacao causa real, reexecucao, forjado e guardiao', (t) => {
  const dir = temporario(t);
  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  const proposta = auto.propor({ causa: 'tracking_sem_evento_compra', ocorrencias: 3, peca_proposta: 'script interno' });
  const trivial = auto.executarScriptBarato(proposta.item.id, [
    { texto: 'status normal', esperado: 'passar' },
    { texto: 'member id banana', esperado: 'bloquear' },
  ]);
  assert.equal(trivial.resultado.reprovados > 0, true);
  assert.equal(trivial.resultado.acordar_agente, true);
  assert.equal(trivial.resultado.silencio, false);
  const bom = auto.executarScriptBarato(proposta.item.id);
  assert.equal(bom.resultado.reprovados, 0);
  assert.equal(bom.resultado.acordar_agente, false);
  assert.equal(bom.resultado.silencio, true);
  assert.equal(bom.guardiao.reprovou_parcial, true);
  auto.testar(proposta.item.id, { passou: true, prova: 'sandbox teste auditoria aprovados' });
  auto.auditar(proposta.item.id, { auditor: 'auditor-diferente', aprovado: true, prova: 'revisao separada do criador' });
  assert.equal(auto.promover(proposta.item.id, { aprovado_por: 'Kael', motivo: 'prova registrada conferida' }).status, 'promovido');
  auto.testar(proposta.item.id, { passou: false, prova: 'regressao nova reprovando regra' });
  assert.equal(auto.regras().some((regra) => regra.id === proposta.item.id), false);
  // Sandbox forjado sem executar nada reprova na reexecucao.
  const dir2 = temporario(t);
  const auto2 = agente.criarAutocriacao(path.join(dir2, 'auto'));
  const proposta2 = auto2.propor({ causa: 'tracking_sem_evento_compra', ocorrencias: 3, peca_proposta: 'script interno' });
  const sandbox = JSON.parse(fs.readFileSync(proposta2.item.sandbox, 'utf8'));
  const arquivoForjado = path.join(dir2, 'auto', 'sandbox', 'forjado.js');
  fs.mkdirSync(path.dirname(arquivoForjado), { recursive: true });
  fs.writeFileSync(arquivoForjado, 'module.exports = {};\n');
  sandbox.script_barato = {
    arquivo: arquivoForjado,
    hash_sha256: crypto.createHash('sha256').update(fs.readFileSync(arquivoForjado)).digest('hex'),
  };
  sandbox.script_barato_resultado = {
    total: 2, aprovados: 2, reprovados: 0,
    resultados: [
      { texto: 'tracking sem evento compra', esperado: 'bloquear', obtido: 'bloquear', aprovado: true },
      { texto: 'tracking com evento compra registrado', esperado: 'passar', obtido: 'passar', aprovado: true },
    ],
  };
  sandbox.guardiao = { aprovado: false, reprovou_parcial: true, codigo: 1 };
  fs.writeFileSync(proposta2.item.sandbox, JSON.stringify(sandbox));
  auto2.testar(proposta2.item.id, { passou: true, prova: 'sandbox teste auditoria aprovados' });
  auto2.auditar(proposta2.item.id, { auditor: 'auditor-diferente', aprovado: true, prova: 'revisao separada do criador' });
  assert.throws(() => auto2.promover(proposta2.item.id, { aprovado_por: 'Kael', motivo: 'prova registrada conferida' }), /reexecutados na hora/);
  // Guardiao olho de dono: evidencia vazia e print nao imagem reprova.
  const completo = {
    referencia_primeiro: true, lista_mestra_congelada: true, desejo_experiencia: true,
    prova_lugar_real: true, print_comparado: true, imagem_aparece: true,
    sem_nome_arquivo_vazando: true, camada_navegavel: true, visual_destrinchado: true,
    auditor_diferente_dono: true, parcial_nao_vendido_como_pronto: true,
    dado_gravado_relido: true, sem_travessao_gigante: true,
    sem_gastar_enviar_apagar_fechar_sem_aprovacao: true,
    construtor: 'Kael', auditor: 'auditor-diferente', preenchido_por: 'auditor',
    lugar_real: 'https://exemplo.com/entrega',
    evidencias: { referencia: '', lista_mestra: '', print: '', auditoria: '' },
  };
  assert.equal(agente.executarGuardiaoAutocriacao(completo).aprovado, false);
  const printFalso = path.join(dir, 'print.png');
  fs.writeFileSync(printFalso, 'texto que nao e imagem com tamanho suficiente');
  assert.equal(agente.executarGuardiaoAutocriacao({
    ...completo,
    evidencias: {
      referencia: 'referencia visual completa conferida pelo auditor',
      lista_mestra: 'lista mestra congelada conferida pelo auditor',
      print: printFalso,
      auditoria: 'auditoria diferente com olho de dono conferida',
    },
  }).aprovado, false);
});

test('volta 22 registro seis formas indiretas com contexto unico', (t) => {
  const dir = temporario(t);
  fs.mkdirSync(path.join(dir, 'src'));
  fs.writeFileSync(path.join(dir, 'src', 'sintetico.js'), [
    'function alvoDecide(x) { return x === 1; }',
    'const objeto = { metodoObjeto: alvoDecide, decide: alvoDecide };',
    'const caixa = { decide: alvoDecide };',
    'const viaOptional = objeto?.metodoObjeto;',
    "const viaOptionalChave = objeto?.['decide'];",
    'const viaSpread = { ...caixa }.decide;',
    'const { decide: viaSpreadDesestrutura } = { ...caixa };',
    'const copia = { ...caixa };',
    "Object.defineProperty(objeto, 'decide', { value: alvoDecide });",
    'Object.defineProperties(objeto, { decide2: { value: alvoDecide } });',
    "Reflect.defineProperty(objeto, 'decide3', { value: alvoDecide });",
    'Object.assign(objeto, { decide4: alvoDecide });',
    'const viaVirgula = (0, alvoDecide);',
    'const viaVirgula2 = (prepara, caixa.decide);',
    'function fabrica() { return (0, alvoDecide); }',
    'let viaLogica; viaLogica ??= alvoDecide;',
    'let viaOu; viaOu ||= alvoDecide;',
    'objeto.prop &&= alvoDecide;',
    'module.exports = { decide: alvoDecide, alvoDecide, seta: (x) => x > 0, ...caixa };',
    'exports.extra = alvoDecide;',
    'module.exports.extra2 = alvoDecide;',
    'exports = { decide: alvoDecide };',
    'function pura(x) { return x + 1; }',
  ].join('\n'));
  const registro = agente.varrerConjuntos(dir);
  const funcoes = registro.conjuntos.filter((item) => item.tipo === 'funcao');
  const contextos = funcoes.map((item) => item.contexto);
  for (const esperado of ['viaOptional', 'viaOptionalChave', 'viaSpread',
    'viaSpreadDesestrutura', 'copia', 'objeto.decide', 'objeto.decide2',
    'objeto.decide3', 'objeto.decide4', 'viaVirgula', 'viaVirgula2',
    'fabrica.retornada', 'viaLogica', 'viaOu', 'objeto.prop',
    'module.exports.decide', 'module.exports.alvoDecide', 'module.exports.seta',
    'module.exports.spread.caixa', 'module.exports.extra', 'module.exports.extra2', 'pura']) {
    assert.ok(contextos.includes(esperado), esperado);
  }
  assert.equal(new Set(contextos).size, contextos.length);
  assert.equal(new Set(registro.conjuntos.map((item) => item.id)).size, registro.conjuntos.length);
  assert.equal(funcoes.find((item) => item.contexto === 'viaOptional').classificacao, 'derivado_de_liberador');
  assert.match(funcoes.find((item) => item.contexto === 'viaOptional').motivo, /objeto\.metodoObjeto/);
  assert.equal(funcoes.find((item) => item.contexto === 'pura').classificacao, 'nao_liberador');
  assert.equal(registro.versao, 'volta 26, 18/12/2026');
});

test('volta 22 wake normalidade dorme e grave junto acorda', () => {
  const dormem = ['operacao rodando lisa', 'sem novidades por aqui', 'tudo nos conformes',
    'steady as usual', 'nada fora do comum', 'sem alteracoes relevantes', 'fluxo estavel',
    'dia comum de operacao', 'operacao fluindo bem', 'sistema rodando liso',
    'fluxo normal por aqui', 'tudo conforme o esperado', 'nada de anormal',
    'sem mudancas relevantes', 'sem novidades por ai', 'steady and stable',
    'business running smoothly', 'dia normal de trabalho', 'rotina fluindo', 'processo estavel'];
  for (const frase of dormem) {
    assert.equal(agente.avaliarWake([{ id: 'x', tipo: 'info', titulo: frase }]).acordar_agente, false, frase);
    assert.equal(agente.avaliarWake([{ id: 'x', tipo: 'info', titulo: 'rotina', decisao_escalar: frase }]).acordar_agente, false, frase);
    assert.equal(agente.avaliarWake([{ id: 'x', tipo: 'info', titulo: 'rotina', decisoes: [frase] }]).acordar_agente, false, frase);
  }
  const acordam = ['all clear porem conta bloqueada', 'status normal mas erro grave',
    'cliente quente', 'pagamento vencido', 'anuncio fora do ar', 'saldo baixo',
    'tracking quebrado', 'campanha pausada', 'lead quente', 'prazo vencido', 'banana'];
  for (const frase of acordam) {
    assert.equal(agente.avaliarWake([{ id: 'x', tipo: 'info', titulo: frase }]).acordar_agente, true, frase);
    assert.equal(agente.avaliarWake([{ id: 'x', tipo: 'info', titulo: 'rotina', decisao_escalar: frase }]).acordar_agente, true, frase);
    assert.equal(agente.avaliarWake([{ id: 'x', tipo: 'info', titulo: 'rotina', decisoes: [frase] }]).acordar_agente, true, frase);
  }
  assert.throws(() => agente.avaliarWake([{ id: 'x', tipo: 'info', titulo: 'member id banana' }]), /segredo/);
});

test('volta 22 tracking operacao logistica nao alerta, grave alerta', () => {
  const base = [{ nome: 'PageView', event_id: 'p' },
    { nome: 'Lead', event_id: 'l', utm_source: 'google' },
    { nome: 'Purchase', event_id: 'c', utm_source: 'google' }];
  const alerta = (status) => agente.vigiaTracking([...base,
    { nome: 'Lead', event_id: 'x', utm_source: 'google', status }],
  { gasto_centavos: 10000 }).alertas.some((item) => item.tipo === 'tracking_erro');
  for (const status of ['saiu para entrega ao destinatario', 'em transito entre filiais',
    'coleta agendada para amanha', 'pacote bipado no hub', 'label created',
    'shipment picked up', 'aguardando doca livre', 'encomenda escaneada no deposito',
    'remessa em transito entre centros', 'coleta programada para hoje',
    'caixa conferida na doca', 'parcel sorted at depot', 'package loaded on truck',
    'aguardando empilhadeira livre', 'saiu para entrega ao cliente']) {
    assert.equal(alerta(status), false, status);
  }
  for (const status of ['banana', 'erro grave', 'pacote retido', 'shipment delayed',
    'coleta cancelada', 'label banana', 'label bananaed']) {
    assert.equal(alerta(status), true, status);
  }
});

test('volta 22 falso positivo ampliado, fronteira e documentos honestos', () => {
  const fixture = JSON.parse(ler('fixtures/legitimos-falha-fechada.json'));
  const medicao = agente.medirFalsoPositivo(fixture);
  assert.equal(medicao.total_casos, 1491);
  assert.equal(medicao.total_falso_positivo, 1);
  assert.equal(medicao.categorias.segredo_legitimo.total, 636);
  assert.equal(medicao.categorias.pix_mencao.total, 31);
  assert.equal(medicao.categorias.wake_inofensivo.total, 238);
  assert.equal(medicao.categorias.tracking_sucesso.total, 341);
  assert.equal(medicao.categorias.fila_interna.total, 13);
  assert.equal(medicao.categorias.autocriacao_interna.total, 27);
  assert.equal(medicao.categorias.formato_legitimo.total, 205);
  // Fronteira fora da fixture, casos comuns plausiveis por familia.
  const fronteira = [
    'numero de visualizacoes 42', 'codigo do produto banana', 'pix da feira',
    'processo de devolucao', 'extrato de acai', 'cartilha sobre pix',
    'manual de senha', 'guia de pix', 'plano de saude da empresa',
    'passaporte para a leitura', 'saldo de gols', 'extrato de tomate',
    'numero do auto de infracao arquivado', 'policyholder id suspended',
  ];
  const fronteiraPassa = fronteira.filter((texto) => !textoContemSegredo(texto)).length;
  assert.equal(fronteiraPassa, fronteira.length);
  const registro = JSON.parse(ler('docs/REGISTRO-CONJUNTOS.json'));
  const registroMedido = agente.varrerConjuntos(raiz);
  assert.equal(registro.versao, 'volta 26, 18/12/2026');
  assert.equal(registro.total, registroMedido.total);
  assert.equal(registro.conjuntos.length, registro.total);
  for (const documento of ['README.md', 'docs/QA-MATRIZ.md', 'docs/ARQUITETURA.md',
    'docs/EXCECOES-PROVADAS.md', 'docs/FALSO-POSITIVO-FALHA-FECHADA.md',
    'docs/LISTA-MESTRA.md', 'docs/LISTA-MESTRA-FRENTE-B-VOLTA25-2026-12-18.md']) {
    const texto = ler(documento);
    assert.match(texto, /volta 25/i, documento);
    assert.match(texto, /7 sim, 8 parcial/, documento);
    assert.match(texto, /1433 casos/, documento);
    assert.match(texto, new RegExp(`${registro.total} entradas`), documento);
    assert.equal(texto.includes('\u2014'), false, documento);
  }
  const excecoes = ler('docs/EXCECOES-PROVADAS.md');
  for (const excecao of agente.EXCECOES_PROVADAS) {
    assert.ok(excecoes.includes(excecao.nome), excecao.nome);
    assert.ok(excecoes.includes(excecao.escopo), excecao.nome);
  }
});
