'use strict';

// Volta 24 da Frente B: furos da auditoria independente da volta
// 23 fechados por regra estrutural, com vizinhos novos alem dos
// exemplos do auditor. Estado honesto: 7 sim, 8 parcial
// temporario, 0 nao, aguardando reauditoria diferente.

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const crypto = require('node:crypto');
const zlib = require('node:zlib');
const agente = require('../src');
const { textoContemSegredo, contemSegredo } = require('../src/utils');

const raiz = path.join(__dirname, '..');
const ler = (relativo) => fs.readFileSync(path.join(raiz, relativo), 'utf8');

function temporario(t) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-trafego-volta24-'));
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }));
  return dir;
}

const baseColetor = { data: '2026-12-17', plataforma: 'google', gasto: 10, impressoes: 100, cliques: 10, leads: 3 };
const importar = (linha) => agente.importarTexto(JSON.stringify([linha]), 'json', 'google');
const importarOk = (linha) => {
  const resultado = importar(linha);
  if (resultado.erros && resultado.erros.length) throw new Error(resultado.erros[0].erro);
  return resultado;
};

test('volta 24 identificador valor antes do papel bloqueia, objeto e estado passam', async (t) => {
  for (const texto of ['banana cotista', 'banana franqueado', 'maca permissionario',
    'xyz consorciado', 'azul assinante', 'banana ficha', 'banana contrato',
    'laranja herdeiro', 'uva locatario', 'banana cotista expirado',
    'locatario inadimplente banana', 'garrafa cotista', 'bicicleta vendor']) {
    assert.equal(textoContemSegredo(texto), true, texto);
  }
  for (const texto of ['numero da bicicleta', 'numero da bicicleta banana',
    'codigo do teclado banana', 'numero da garrafa banana',
    'numero do violao banana', 'codigo da guitarra banana',
    'numero do notebook banana', 'locatario inadimplente',
    'cliente adimplente', 'cotista solvente', 'novo cliente', 'bom aluno',
    'antigo socio', 'grande fornecedor', 'loja parceira', 'empresa cliente',
    'garrafa banana', 'violao azul', 'cotista expirado']) {
    assert.equal(textoContemSegredo(texto), false, texto);
  }
  for (const objeto of [{ banana_cotista: 'x' }, { cotista: 'banana' },
    { cotista: 111 }, { vendor: 'banana' }, { documento: 'banana' },
    { banana: { cotista: 111 } }, { cotista: { banana: 111 } },
    { detalhe: { banana: 111, cotista: 222 } },
    { detalhe: { antes: 111, cotista: 222 } },
    { antes: { cotista: 111 }, depois: { cotista: 222 } },
    { cotista: { antes: 111, depois: 222 } }, { franqueado: 123 }]) {
    assert.equal(Boolean(contemSegredo(objeto)), true, JSON.stringify(objeto));
  }
  for (const objeto of [{ codigo_bicicleta: 'banana' }, { numero_garrafa: 'banana' },
    { codigo_teclado: 'banana' }, { numero_violao: 3 },
    { bicicleta: { codigo: 'banana' } }, { banana_cotista: 'expirado' },
    { cotista: 'expirado' }, { vendor: 'Loja Central' }, { cliente: 'Fixture' },
    { valor_antes: 1, valor_depois: 2 },
    { ocorrencias_antes: 3, ocorrencias_depois: 1 },
    { valor: { antes: 1, depois: 2 } }]) {
    assert.equal(Boolean(contemSegredo(objeto)), false, JSON.stringify(objeto));
  }
  for (const rota of ['faq/banana-cotista', 'banana/cotista', 'cotista/banana',
    'faq/consorciado/banana', 'portal/maca-franqueado']) {
    assert.equal(textoContemSegredo(`https://exemplo.com/${rota}`), true, rota);
  }
  for (const rota of ['portal/calendario-de-feriados', 'blog/guia-de-museus',
    'portal/calendario-de-provas', 'blog/guia-de-parques', 'faq/guia-de-praias',
    'portal/agenda-de-eventos', 'portal/horario-de-aulas', 'blog/guia-de-hoteis',
    'ajuda/como-pagar-boleto', 'blog/cotista']) {
    assert.equal(textoContemSegredo(`https://exemplo.com/${rota}`), false, rota);
  }
  // Seis destinos sem persistir, temporario gravado e relido vazio.
  const dir = temporario(t);
  const metricas = JSON.parse(ler('fixtures/metricas.json')).metricas;
  const fila = agente.criarFilaAprovacao(path.join(dir, 'fila.json'));
  const registro = agente.criarRegistroDecisao(path.join(dir, 'registro.jsonl'));
  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  for (const texto of ['banana cotista', 'maca franqueado', 'xyz permissionario']) {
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

test('volta 24 coletor dinheiro nao receita, saldo, contagem, alias e duplicidade', () => {
  const dinheiro = {
    refund_amount: ['reembolso_centavos', -700], fee_amount: ['taxa_centavos', -700],
    commission_amount: ['comissao_centavos', -700], bonus_amount: ['bonus_centavos', 700],
    cashback_amount: ['cashback_centavos', 700], payout_amount: ['repasse_centavos', -700],
    withdrawal_amount: ['saque_centavos', -700], deposit_amount: ['deposito_centavos', 700],
    valor_reembolso: ['reembolso_centavos', -700], valor_comissao: ['comissao_centavos', -700],
    refund_value: ['reembolso_centavos', -700], total_refunds: ['reembolso_centavos', -700],
    valor_estorno: ['reembolso_centavos', -700], valor_taxa: ['taxa_centavos', -700],
    chargeback_amount: ['chargeback_centavos', -700], rebate_amount: ['rebate_centavos', 700],
  };
  for (const [campo, [canonico, valor]] of Object.entries(dinheiro)) {
    const metrica = importarOk({ ...baseColetor, [campo]: 7 }).metricas[0];
    assert.equal(metrica.receita_centavos, null, campo);
    assert.equal(metrica.metricas_extras[canonico], valor, campo);
    assert.equal(metrica.metricas_extras[campo], undefined, campo);
  }
  const comReceita = importarOk({ ...baseColetor, receita: 10, refund_amount: 7 }).metricas[0];
  assert.equal(comReceita.receita_centavos, 1000);
  assert.equal(comReceita.metricas_extras.reembolso_centavos, -700);
  assert.match(importar({ ...baseColetor, refund_amount: 7, valor_reembolso: 8 }).erros[0].erro, /duplicado divergente/);
  assert.equal(importarOk({ ...baseColetor, refund_amount: 7, valor_reembolso: 7 }).metricas[0].metricas_extras.reembolso_centavos, -700);
  const saldo = {
    remaining_balance: 'saldo_restante', available_credit: 'limite_disponivel',
    spending_limit: 'limite_gasto', outstanding_balance: 'saldo_pendente',
    current_balance: 'saldo_atual', saldo_atual: 'saldo_atual',
    limite_disponivel: 'limite_disponivel', prepaid_balance: 'saldo_prepago',
    bonus_balance: 'saldo_bonus', saldo_restante: 'saldo_restante',
    credit_remaining: 'saldo_restante', saldo_bloqueado: 'saldo_bloqueado',
    limite_total: 'limite_total', credito_disponivel: 'limite_disponivel',
  };
  for (const [campo, canonico] of Object.entries(saldo)) {
    const metrica = importarOk({ ...baseColetor, [campo]: 7 }).metricas[0];
    assert.equal(metrica.metricas_extras[canonico], 7, campo);
    assert.equal(metrica.metricas_extras[campo] === undefined || campo === canonico, true, campo);
  }
  const contagem = {
    like_count: 'curtidas', share_count: 'compartilhamentos',
    comment_count: 'comentarios', save_count: 'salvamentos',
    reaction_count: 'reacoes',
  };
  for (const [campo, canonico] of Object.entries(contagem)) {
    const metrica = importarOk({ ...baseColetor, [campo]: 7 }).metricas[0];
    assert.equal(metrica.metricas_extras[canonico], 7, campo);
    assert.equal(metrica.metricas_extras[campo], undefined, campo);
  }
  const alias = {
    ctr_percent: 'ctr', cost_per_impression: 'custo_por_impressao',
    cost_per_view: 'custo_por_visualizacao', cost_per_session: 'custo_por_sessao',
    conversion_rate: 'taxa_conversao', taxa_conversao: 'taxa_conversao',
    engagement_rate: 'taxa_engajamento', open_rate: 'taxa_abertura',
    bounce_rate: 'taxa_rejeicao', cost_per_engagement: 'custo_por_engajamento',
  };
  for (const [campo, canonico] of Object.entries(alias)) {
    const metrica = importarOk({ ...baseColetor, [campo]: 7 }).metricas[0];
    assert.equal(metrica.metricas_extras[canonico], 7, campo);
    assert.equal(metrica.metricas_extras[campo] === undefined || campo === canonico, true, campo);
  }
  assert.match(importar({ ...baseColetor, sessions: 100, session_count: 50 }).erros[0].erro, /duplicado divergente/);
  assert.deepEqual(importarOk({ ...baseColetor, sessions: 100, session_count: 100 }).metricas[0].metricas_extras, { session_count: 100 });
  assert.match(importar({ ...baseColetor, ctr: 0.1, ctr_percent: 0.2 }).erros[0].erro, /duplicado divergente/);
  assert.deepEqual(importarOk({ ...baseColetor, ctr: 0.1, ctr_percent: 0.1 }).metricas[0].metricas_extras, { ctr: 0.1 });
  assert.match(importar({ ...baseColetor, banana_count: 7 }).erros[0].erro, /nao reconhecido/);
  assert.match(importar({ ...baseColetor, banana_amount: 7 }).erros[0].erro, /nao reconhecido/);
});

function pngReal(idat) {
  const chunk = (tipo, dados) => {
    const len = Buffer.alloc(4);
    len.writeUInt32BE(dados.length);
    const corpo = Buffer.concat([Buffer.from(tipo), dados]);
    const tabela = [];
    for (let n = 0; n < 256; n += 1) {
      let x = n;
      for (let k = 0; k < 8; k += 1) x = x & 1 ? 0xedb88320 ^ (x >>> 1) : x >>> 1;
      tabela[n] = x >>> 0;
    }
    let crc = 0xffffffff;
    for (const byte of corpo) crc = tabela[(crc ^ byte) & 0xff] ^ (crc >>> 8);
    const crcBuf = Buffer.alloc(4);
    crcBuf.writeUInt32BE((crc ^ 0xffffffff) >>> 0);
    return Buffer.concat([len, corpo, crcBuf]);
  };
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(1, 0);
  ihdr.writeUInt32BE(1, 4);
  ihdr[8] = 8;
  ihdr[9] = 2;
  return Buffer.concat([
    Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]),
    chunk('IHDR', ihdr),
    chunk('IDAT', idat || zlib.deflateSync(Buffer.from([0, 255, 0, 0]))),
    chunk('IEND', Buffer.alloc(0)),
  ]);
}

test('volta 24 autocriacao memorizador, causa vazia e guardiao distinto', (t) => {
  const novaAuto = (causa) => {
    const dir = temporario(t);
    const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
    const proposta = auto.propor({ causa, ocorrencias: 3, peca_proposta: 'script interno' });
    auto.testar(proposta.item.id, { passou: true, prova: 'fixture legitima' });
    auto.auditar(proposta.item.id, { auditor: 'auditor-diferente', aprovado: true, prova: 'revisao separada' });
    return { dir, auto, id: proposta.item.id, item: proposta.item };
  };
  // Memorizador dos textos conhecidos reprova no caso nao visto.
  const memorizador = novaAuto('tracking_sem_evento_compra');
  memorizador.auto.executarScriptBarato(memorizador.id);
  const itemMemo = memorizador.auto.listarFila()[0];
  const sandboxMemo = JSON.parse(fs.readFileSync(itemMemo.sandbox, 'utf8'));
  const conteudoMemo = [
    "'use strict';",
    `const causa = ${JSON.stringify(itemMemo.causa)};`,
    "const categoria = 'tracking';",
    `const casosReferencia = ${JSON.stringify([
      { texto: 'tracking sem evento compra', esperado: 'bloquear' },
      { texto: 'evento compra sem origem detectado', esperado: 'bloquear' },
      { texto: 'tracking com evento compra registrado', esperado: 'passar' },
      { texto: 'evento compra registrado conferido', esperado: 'passar' },
    ])};`,
    'function detectorCausa(texto) {',
    "  return ['tracking sem evento compra', 'evento compra sem origem detectado', 'tracking sem evento lead', 'evento purchase sem origem'].includes(texto);",
    '}',
    'function avaliar(casos) {',
    '  const lista = Array.isArray(casos) && casos.length ? casos : casosReferencia;',
    '  const resultados = lista.map((caso, indice) => { const bloqueado = detectorCausa(caso.texto); const obtido = bloqueado ? \'bloquear\' : \'passar\'; return { indice, texto: caso.texto, esperado: caso.esperado, obtido, aprovado: obtido === caso.esperado, importante: Boolean(caso.importante) }; });',
    '  const reprovados = resultados.filter((item) => !item.aprovado).length;',
    '  return { total: resultados.length, aprovados: resultados.length - reprovados, reprovados, resultados, acordar_agente: reprovados > 0, silencio: reprovados === 0 };',
    '}',
    'module.exports = { avaliar, casosReferencia, causa, categoria, detectorCausa };',
    '',
  ].join('\n');
  fs.writeFileSync(sandboxMemo.script_barato.arquivo, conteudoMemo);
  sandboxMemo.script_barato.hash_sha256 = crypto.createHash('sha256').update(conteudoMemo).digest('hex');
  fs.writeFileSync(itemMemo.sandbox, JSON.stringify(sandboxMemo));
  assert.throws(() => memorizador.auto.promover(memorizador.id, { aprovado_por: 'Thomas' }), /reexecutados na hora/);
  assert.equal(memorizador.auto.regras().length, 0);
  // Causa sem conteudo real reprova mesmo com Thomas.
  for (const causa of ['banana', 'erro', 'problema_repetido', 'coisa_quebrada']) {
    const vazia = novaAuto(causa);
    vazia.auto.executarScriptBarato(vazia.id);
    assert.throws(() => vazia.auto.promover(vazia.id, { aprovado_por: 'Thomas' }), /reexecutados na hora/, causa);
    assert.equal(vazia.auto.regras().length, 0, causa);
  }
  // Causa real promove, reprova depois revoga e acorda.
  const boa = novaAuto('banner_quebrado_na_vitrine');
  boa.auto.executarScriptBarato(boa.id);
  assert.equal(boa.auto.promover(boa.id, { aprovado_por: 'Thomas' }).status, 'promovido');
  const revogacao = boa.auto.executarScriptBarato(boa.id, [{ texto: 'status normal', esperado: 'bloquear' }]);
  assert.equal(revogacao.revogou_regra_promovida, true);
  assert.equal(revogacao.resultado.acordar_agente, true);
  assert.equal(boa.auto.regras().length, 0);
  // Guardiao: mesmo arquivo, keyword stuffing e IDAT lixo reprovam.
  const dir = temporario(t);
  const referencia = path.join(dir, 'referencia.txt');
  const lista = path.join(dir, 'lista.txt');
  const auditoria = path.join(dir, 'auditoria.txt');
  const print = path.join(dir, 'vitrine-banner.png');
  fs.writeFileSync(referencia, 'referencia vitrine banner fonte comparada com a entrega vitrine');
  fs.writeFileSync(lista, 'lista mestra criterio vitrine banner congelada antes de codar');
  fs.writeFileSync(auditoria, 'auditoria auditor diferente aprovada vitrine banner clicando como dono');
  fs.writeFileSync(print, pngReal());
  const entrega = {
    referencia_primeiro: true, lista_mestra_congelada: true, desejo_experiencia: true,
    prova_lugar_real: true, print_comparado: true, imagem_aparece: true,
    sem_nome_arquivo_vazando: true, camada_navegavel: true, visual_destrinchado: true,
    auditor_diferente_dono: true, parcial_nao_vendido_como_pronto: true,
    dado_gravado_relido: true, sem_travessao_gigante: true,
    sem_gastar_enviar_apagar_fechar_sem_aprovacao: true,
    construtor: 'Kael', auditor: 'auditor-diferente', preenchido_por: 'auditor',
    id: 'vitrine-banner', lugar_real: dir,
    evidencias: { referencia, lista_mestra: lista, print, auditoria },
  };
  assert.equal(agente.executarGuardiaoAutocriacao(entrega).aprovado, true);
  const mesmo = path.join(dir, 'mesmo.txt');
  fs.writeFileSync(mesmo, 'referencia lista mestra criterio auditoria auditor vitrine banner fonte comparada congelada antes diferente aprovada clicando dono entrega');
  assert.equal(agente.executarGuardiaoAutocriacao({
    ...entrega, evidencias: { referencia: mesmo, lista_mestra: mesmo, print, auditoria: mesmo },
  }).aprovado, false);
  const copia = path.join(dir, 'copia.txt');
  fs.copyFileSync(referencia, copia);
  assert.equal(agente.executarGuardiaoAutocriacao({
    ...entrega, evidencias: { referencia, lista_mestra: copia, print, auditoria },
  }).aprovado, false);
  const stuffing = path.join(dir, 'stuffing.txt');
  fs.writeFileSync(stuffing, 'referencia referencia referencia vitrine vitrine banner banner fonte fonte');
  assert.equal(agente.executarGuardiaoAutocriacao({
    ...entrega, evidencias: { referencia: stuffing, lista_mestra: lista, print, auditoria },
  }).aprovado, false);
  const printLixo = path.join(dir, 'vitrine-banner-lixo.png');
  fs.writeFileSync(printLixo, pngReal(Buffer.from('lixo nao zlib lixo nao zlib')));
  assert.equal(agente.executarGuardiaoAutocriacao({
    ...entrega, evidencias: { referencia, lista_mestra: lista, print: printLixo, auditoria },
  }).aprovado, false);
});

test('volta 24 wake normalidade dorme nos tres campos, grave junto acorda', () => {
  const dormem = ['all quiet on this front', 'operacao dentro da normalidade',
    'nothing unusual to report', 'quiet shift so far', 'nenhum evento relevante hoje',
    'nenhuma mudanca desde a ultima verificacao', 'dia sem ocorrencias',
    'no news to report', 'calm shift so far', 'nothing to flag today',
    'all calm on this front', 'sem eventos relevantes no periodo'];
  for (const titulo of dormem) {
    assert.equal(agente.avaliarWake([{ id: 'x', tipo: 'info', titulo }]).acordar_agente, false, titulo);
    assert.equal(agente.avaliarWake([{ id: 'x', tipo: 'info', titulo: 'rotina', decisao_escalar: titulo }]).acordar_agente, false, titulo);
    assert.equal(agente.avaliarWake([{ id: 'x', tipo: 'info', titulo: 'rotina', decisoes: [titulo] }]).acordar_agente, false, titulo);
  }
  const acordam = ['sem alteracoes no periodo mas pagamento recusado',
    'nenhum evento relevante hoje mas pagamento recusado',
    'operacao normal mas conta bloqueada', 'quiet shift but cliente quente',
    'dia sem ocorrencias mas erro grave', 'all quiet but payment failed'];
  for (const titulo of acordam) {
    assert.equal(agente.avaliarWake([{ id: 'x', tipo: 'info', titulo }]).acordar_agente, true, titulo);
  }
  assert.throws(() => agente.avaliarWake([{ id: 'x', tipo: 'info', titulo: 'rotina', vendor_id: 'banana' }]), /segredo/);
});

test('volta 24 tracking operacao ingles e grave negado ou resolvido nao alertam', () => {
  const base = [{ nome: 'PageView', event_id: 'p' },
    { nome: 'Lead', event_id: 'l', utm_source: 'google' },
    { nome: 'Purchase', event_id: 'c', utm_source: 'google' }];
  const alerta = (status) => agente.vigiaTracking([...base,
    { nome: 'Lead', event_id: 'x', utm_source: 'google', status }],
  { gasto_centavos: 10000 }).alertas.some((item) => item.tipo === 'tracking_erro');
  for (const status of ['arriving today', 'sorted at facility', 'held at pickup point',
    'sem carga roubada', 'carga roubada resolvida', 'arrived at facility',
    'departed facility', 'arriving tomorrow', 'sem pacote extraviado',
    'pacote extraviado resolvido', 'encomenda furtada recuperada',
    'no stolen cargo', 'stolen cargo recovered', 'damaged parcel replaced',
    'parcel damaged but replaced', 'out for delivery', 'in transit']) {
    assert.equal(alerta(status), false, status);
  }
  for (const status of ['held at customs', 'carga roubada', 'pacote extraviado',
    'extravio nao confirmado', 'delivered to front desk but damaged',
    'parcel damaged', 'package lost']) {
    assert.equal(alerta(status), true, status);
  }
});

test('volta 24 registro scanner formas novas, contexto unico e contagem', (t) => {
  const dir = temporario(t);
  fs.mkdirSync(path.join(dir, 'src'));
  fs.writeFileSync(path.join(dir, 'src', 'sintetico.js'), [
    'function alvoDecide(x) { return x > 1; }',
    'function pura(x) { return x + 1; }',
    'const caixa = { decide: alvoDecide };',
    "const viaBracket = caixa['decide'];",
    "const viaMap = new Map([['decide', alvoDecide]]).get('decide');",
    'function fabrica() { return alvoDecide; }',
    'const viaRetorno = fabrica();',
    'exports.decideExport = alvoDecide;',
    'let viaSwap; [viaSwap] = [alvoDecide];',
    'let outro, viaSwap2; [outro, viaSwap2] = [alvoDecide, alvoDecide];',
    'const viaSet = new Set([alvoDecide]).values().next().value;',
    'const viaSetSpread = [...new Set([alvoDecide])][0];',
    '',
  ].join('\n'));
  const { varrerConjuntos } = require('../src/registro-conjuntos');
  const sintetico = varrerConjuntos(dir);
  const funcoes = new Map(sintetico.conjuntos.filter((item) => item.tipo === 'funcao')
    .map((item) => [item.contexto, item.classificacao]));
  for (const nome of ['viaBracket', 'viaMap', 'viaRetorno', 'exports.decideExport',
    'viaSwap', 'viaSwap2', 'viaSet', 'viaSetSpread']) {
    assert.equal(funcoes.has(nome), true, nome);
    assert.notEqual(funcoes.get(nome), 'nao_liberador', nome);
  }
  assert.equal(funcoes.get('pura'), 'nao_liberador');
  const real = varrerConjuntos(raiz);
  assert.equal(real.versao, 'volta 26, 18/12/2026');
  const funcoesReal = real.conjuntos.filter((item) => item.tipo === 'funcao');
  assert.equal(new Set(funcoesReal.map((item) => item.contexto)).size, funcoesReal.length);
  const registro = JSON.parse(ler('docs/REGISTRO-CONJUNTOS.json'));
  assert.equal(registro.versao, real.versao);
  assert.equal(registro.total, real.total);
  assert.equal(registro.conjuntos.length, real.total);
  assert.equal(registro.liberadores, real.liberadores);
  assert.equal(registro.derivados_de_liberador, real.derivados_de_liberador);
  assert.equal(registro.nao_liberadores, real.nao_liberadores);
  assert.equal(registro.registros, real.registros);
  assert.deepEqual(registro.por_tipo, real.por_tipo);
});

test('volta 24 falso positivo ampliado, fronteira e documentos honestos', () => {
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
  const registro = JSON.parse(ler('docs/REGISTRO-CONJUNTOS.json'));
  for (const documento of ['README.md', 'docs/QA-MATRIZ.md', 'docs/ARQUITETURA.md',
    'docs/EXCECOES-PROVADAS.md', 'docs/FALSO-POSITIVO-FALHA-FECHADA.md',
    'docs/LISTA-MESTRA.md', 'docs/LISTA-MESTRA-FRENTE-B-VOLTA25-2026-12-18.md']) {
    const texto = ler(documento);
    assert.match(texto, /volta 25/, documento);
    assert.match(texto, /7 sim, 8 parcial/, documento);
    assert.match(texto, /1433 casos/, documento);
    assert.match(texto, new RegExp(`${registro.total} entradas`), documento);
    assert.equal(texto.includes('—'), false, documento);
  }
  assert.match(ler('docs/EXCECOES-PROVADAS.md'),
    /identificador coletor autocriacao guardiao wake tracking registro volta 24/);
});
