'use strict';

// Volta 25 da Frente B: furos da auditoria independente da volta
// 24 fechados por regra estrutural, com vizinhos novos alem dos
// exemplos do auditor e fora da fixture. Estado honesto: 7 sim,
// 8 parcial temporario, 0 nao, aguardando reauditoria diferente.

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
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-trafego-volta25-'));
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

test('volta 25 identificador juridico bloqueia, objeto comum e estado passam', async (t) => {
  for (const texto of ['banana endossante', 'endossante banana', 'banana sacado',
    'sacado banana', 'banana cedente', 'cedente banana', 'banana outorgante',
    'outorgado banana', 'banana inventariante', 'enfiteuta banana',
    'banana procuracao', 'procuracao banana', 'banana testamento',
    'averbacao banana', 'banana penhor', 'caucao banana', 'banana fianca',
    'banana fideicomissario', 'fideicomissario banana', 'banana homologacao',
    'homologacao banana', 'cooperativa de fianca', 'feira de procuracao',
    'mercado de testamento', 'grupo de caucao', 'sindicato de penhor',
    'associacao de averbacao', 'federacao de hipoteca', 'conselho de usufruto']) {
    assert.equal(textoContemSegredo(texto), true, texto);
  }
  for (const texto of ['cafeteira banana', 'banana cafeteira', 'liquidificador banana',
    'pulseira banana', 'brinco banana', 'cortina banana', 'tapete banana',
    'travesseiro banana', 'cafeteira 123', 'codigo cafeteira',
    'manual de cafeteira', 'guia de geladeira', 'manual da cafeteira',
    'preco da geladeira', 'arrendatario pontual', 'legatario menor',
    'depositario fiel', 'mutuario adimplente', 'fiador solvente',
    'torradeira banana', 'manual de torradeira', 'usufrutuario pontual',
    'comodatario fiel', 'preco da torradeira', 'formulario cadastro incompleto',
    'vitrine sem preco exibido', 'banner quebrado na vitrine',
    'revisao separada', 'cliente prefere pix', 'processo de vendas',
    'extrato de tomate', 'saldo devedor']) {
    assert.equal(textoContemSegredo(texto), false, texto);
  }
  for (const objeto of [{ banana_procuracao: 'x' }, { procuracao: 'banana' },
    { endossante: 111 }, { banana_endossante: 'x' }]) {
    assert.equal(Boolean(contemSegredo(objeto)), true, JSON.stringify(objeto));
  }
  for (const objeto of [{ codigo_cafeteira: 'banana' }, { codigo_torradeira: 'banana' },
    { numero_geladeira: 'banana' }]) {
    assert.equal(Boolean(contemSegredo(objeto)), false, JSON.stringify(objeto));
  }
  assert.equal(textoContemSegredo('https://exemplo.com/portal/horario-de-onibus'), false);
  assert.equal(textoContemSegredo('https://exemplo.com/portal/horario-de-metro'), false);
  assert.equal(textoContemSegredo('https://exemplo.com/faq/banana-procuracao'), true);
  // Seis destinos sem persistir, temporario gravado e relido vazio.
  const dir = temporario(t);
  const metricas = JSON.parse(ler('fixtures/metricas.json')).metricas;
  const fila = agente.criarFilaAprovacao(path.join(dir, 'fila.json'));
  const registro = agente.criarRegistroDecisao(path.join(dir, 'registro.jsonl'));
  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  for (const texto of ['banana procuracao', 'banana endossante', 'procuracao banana']) {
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

test('volta 25 coletor imposto, pagamento, montante, saldo, limite e alias', () => {
  const canonicos = {
    tax_amount: ['imposto_centavos', -700], imposto_amount: ['imposto_centavos', -700],
    valor_imposto: ['imposto_centavos', -700], tax_value: ['imposto_centavos', -700],
    icms_amount: ['imposto_centavos', -700], valor_tributo: ['imposto_centavos', -700],
    payment_received_amount: ['pagamento_recebido_centavos', 700],
    valor_pagamento_recebido: ['pagamento_recebido_centavos', 700],
    payment_paid_amount: ['pagamento_realizado_centavos', -700],
    valor_pagamento_pago: ['pagamento_realizado_centavos', -700],
    payment_incoming_amount: ['pagamento_recebido_centavos', 700],
    subscription_amount: ['assinatura_centavos', -700],
    valor_fatura: ['fatura_centavos', -700], pix_amount: ['pix_centavos', 700],
    valor_pix: ['pix_centavos', 700], valor_reembolso_parcial: ['reembolso_centavos', -700],
    pending_balance: ['saldo_pendente', 7], saldo_pendente_valor: ['saldo_pendente', 7],
    overdraft_limit: ['limite_cheque_especial', 7],
    limite_cheque_especial: ['limite_cheque_especial', 7],
    limite_cartao: ['limite_cartao', 7], card_limit: ['limite_cartao', 7],
    saldo_disponivel_valor: ['saldo_disponivel', 7],
    cpa_amount: ['cpa', 7], frequency_rate: ['frequencia', 7],
    reach_percent: ['alcance_percentual', 7], cpl_amount: ['cpl', 7],
    alcance_rate: ['alcance', 7],
  };
  for (const [campo, [canonico, valor]] of Object.entries(canonicos)) {
    const metrica = importarOk({ ...baseColetor, [campo]: 7 }).metricas[0];
    assert.equal(metrica.receita_centavos, null, campo);
    assert.equal(metrica.metricas_extras[canonico], valor, campo);
    assert.equal(metrica.metricas_extras[campo] === undefined || campo === canonico, true, campo);
  }
  for (const campo of ['payment_amount', 'valor_pagamento', 'montante_desconhecido',
    'banana_value', 'valor_banana', 'quantia_desconhecida', 'saldo_banana', 'limite_xyz']) {
    const resultado = importar({ ...baseColetor, [campo]: 7 });
    assert.match(resultado.erros[0].erro, /nao reconhecido/, campo);
    assert.equal(resultado.erros[0].erro.includes(campo), true, campo);
    assert.equal(/segredo/.test(resultado.erros[0].erro), false, campo);
  }
  assert.match(importar({ ...baseColetor, tax_amount: 7, imposto_amount: 8 }).erros[0].erro, /duplicado divergente/);
  assert.equal(importarOk({ ...baseColetor, tax_amount: 7, imposto_amount: 7 }).metricas[0].metricas_extras.imposto_centavos, -700);
  assert.equal(importarOk({ ...baseColetor, receita: 10, tax_amount: 7 }).metricas[0].receita_centavos, 1000);
});

test('volta 25 wake normalidade dorme nos tres campos, grave junto acorda', () => {
  const dormem = ['routine check complete', 'no issues to report',
    'nothing out of the ordinary', 'steady as she goes', 'shift ended quietly',
    'checagem de rotina concluida', 'sem problemas para relatar',
    'nada fora do comum', 'tudo segue tranquilo', 'turno terminou tranquilo',
    'weekly review complete', 'no incidents to share', 'turno fechou calmo'];
  for (const titulo of dormem) {
    assert.equal(agente.avaliarWake([{ id: 'x', tipo: 'info', titulo }]).acordar_agente, false, titulo);
    assert.equal(agente.avaliarWake([{ id: 'x', tipo: 'info', titulo: 'rotina', decisao_escalar: titulo }]).acordar_agente, false, titulo);
    assert.equal(agente.avaliarWake([{ id: 'x', tipo: 'info', titulo: 'rotina', decisoes: [titulo] }]).acordar_agente, false, titulo);
  }
  const acordam = ['tudo tranquilo mas cartao recusado',
    'business as usual but account suspended',
    'no issues to report but payment declined',
    'rotina tranquila mas cliente quente aguardando',
    'weekly review complete but card declined',
    'shift ended quietly mas conta bloqueada'];
  for (const titulo of acordam) {
    assert.equal(agente.avaliarWake([{ id: 'x', tipo: 'info', titulo }]).acordar_agente, true, titulo);
    assert.equal(agente.avaliarWake([{ id: 'x', tipo: 'info', titulo: 'rotina', decisao_escalar: titulo }]).acordar_agente, true, titulo);
    assert.equal(agente.avaliarWake([{ id: 'x', tipo: 'info', titulo: 'rotina', decisoes: [titulo] }]).acordar_agente, true, titulo);
  }
  assert.equal(agente.avaliarWake([{ id: 'x', tipo: 'info', titulo: 'rotina', codigo_cafeteira: 'banana' }]).acordar_agente, false);
  assert.throws(() => agente.avaliarWake([{ id: 'x', tipo: 'info', titulo: 'rotina', vendor_id: 'banana' }]), /segredo/);
});

test('volta 25 tracking operacao e negacao nao alertam, grave novo alerta', () => {
  const base = [{ nome: 'PageView', event_id: 'p' },
    { nome: 'Lead', event_id: 'l', utm_source: 'google' },
    { nome: 'Purchase', event_id: 'c', utm_source: 'google' }];
  const alerta = (status) => agente.vigiaTracking([...base,
    { nome: 'Lead', event_id: 'x', utm_source: 'google', status }],
  { gasto_centavos: 10000 }).alertas.some((item) => item.tipo === 'tracking_erro');
  for (const status of ['on its way', 'arriving friday', 'customs cleared',
    'in sorting center', 'vehicle departed depot', 'left at front door',
    'no damaged goods', 'roubo evitado', 'shipment on schedule', 'driver en route',
    'parcel arriving monday', 'truck departed warehouse', 'sem carga danificada',
    'encomenda a caminho', 'motorista em rota', 'carga recuperada']) {
    assert.equal(alerta(status), false, status);
  }
  for (const status of ['carga incendiada', 'pacote violado', 'carga contaminada',
    'carga molhada', 'pacote quebrado', 'remessa extraviada',
    'encomenda em transito mas carga incendiada',
    'driver en route but package damaged', 'held at customs']) {
    assert.equal(alerta(status), true, status);
  }
});

function pngReal() {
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
    chunk('IDAT', zlib.deflateSync(Buffer.from([0, 255, 0, 0]))),
    chunk('IEND', Buffer.alloc(0)),
  ]);
}

test('volta 25 autocriacao template, causa vazia, causa legitima e guardiao', (t) => {
  const novaAuto = (causa) => {
    const dir = temporario(t);
    const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
    const proposta = auto.propor({ causa, ocorrencias: 3, peca_proposta: 'script interno' });
    auto.testar(proposta.item.id, { passou: true, prova: 'fixture legitima' });
    auto.auditar(proposta.item.id, { auditor: 'auditor-diferente', aprovado: true, prova: 'revisao separada' });
    return { dir, auto, id: proposta.item.id, item: proposta.item };
  };
  const trocaDetector = (ctx, detector) => {
    ctx.auto.executarScriptBarato(ctx.id);
    const item = ctx.auto.listarFila()[0];
    const sandbox = JSON.parse(fs.readFileSync(item.sandbox, 'utf8'));
    const casos = [
      { texto: 'tracking sem evento compra', esperado: 'bloquear' },
      { texto: 'evento compra sem origem detectado', esperado: 'bloquear' },
      { texto: 'tracking com evento compra registrado', esperado: 'passar' },
      { texto: 'evento compra registrado conferido', esperado: 'passar' },
    ];
    const conteudo = [
      "'use strict';",
      `const causa = ${JSON.stringify(item.causa)};`,
      "const categoria = 'tracking';",
      `const casosReferencia = ${JSON.stringify(casos)};`,
      `function detectorCausa(texto) { ${detector} }`,
      'function avaliar(casos) { const lista = Array.isArray(casos) && casos.length ? casos : casosReferencia; const resultados = lista.map((caso, indice) => { const bloqueado = detectorCausa(caso.texto); const obtido = bloqueado ? \'bloquear\' : \'passar\'; return { indice, texto: caso.texto, esperado: caso.esperado, obtido, aprovado: obtido === caso.esperado, importante: Boolean(caso.importante) }; }); const reprovados = resultados.filter((item) => !item.aprovado).length; return { total: resultados.length, aprovados: resultados.length - reprovados, reprovados, resultados, acordar_agente: reprovados > 0, silencio: reprovados === 0 }; }',
      'module.exports = { avaliar, casosReferencia, causa, categoria, detectorCausa };',
    ].join('\n');
    fs.writeFileSync(sandbox.script_barato.arquivo, conteudo);
    sandbox.script_barato.hash_sha256 = crypto.createHash('sha256').update(conteudo).digest('hex');
    fs.writeFileSync(item.sandbox, JSON.stringify(sandbox));
  };
  for (const detector of [
    "return texto.includes('sem origem') || texto.includes('sem evento');",
    "return ['tracking sem evento compra', 'evento compra sem origem detectado'].includes(texto);",
    'return true;',
    "return texto === 'status normal';",
  ]) {
    const ctx = novaAuto('tracking_sem_evento_compra');
    trocaDetector(ctx, detector);
    assert.throws(() => ctx.auto.promover(ctx.id, { aprovado_por: 'Thomas' }), /reexecutados na hora/, detector);
    assert.equal(ctx.auto.regras().length, 0, detector);
  }
  for (const causa of ['treco_quebrado', 'parada_repetida', 'objeto_travado', 'negocio_travado']) {
    const vazia = novaAuto(causa);
    vazia.auto.executarScriptBarato(vazia.id);
    assert.throws(() => vazia.auto.promover(vazia.id, { aprovado_por: 'Thomas' }), /reexecutados na hora/, causa);
    assert.equal(vazia.auto.regras().length, 0, causa);
  }
  for (const causa of ['vitrine_sem_preco_exibido', 'formulario_cadastro_incompleto',
    'vitrine_sem_foto_exibida', 'banner_quebrado_na_vitrine']) {
    const boa = novaAuto(causa);
    boa.auto.executarScriptBarato(boa.id);
    assert.equal(boa.auto.promover(boa.id, { aprovado_por: 'Thomas' }).status, 'promovido', causa);
    assert.equal(boa.auto.regras().length, 1, causa);
  }
  const revogavel = novaAuto('banner_quebrado_na_vitrine');
  revogavel.auto.executarScriptBarato(revogavel.id);
  revogavel.auto.promover(revogavel.id, { aprovado_por: 'Thomas' });
  const revogacao = revogavel.auto.executarScriptBarato(revogavel.id, [{ texto: 'status normal', esperado: 'bloquear' }]);
  assert.equal(revogacao.revogou_regra_promovida, true);
  assert.equal(revogacao.resultado.acordar_agente, true);
  assert.equal(revogavel.auto.regras().length, 0);
  // Guardiao: stuffing, WebP lixo, JPEG e WebP reais, copia e padrao.
  const dir = temporario(t);
  const referencia = path.join(dir, 'referencia.txt');
  const lista = path.join(dir, 'lista.txt');
  const auditoria = path.join(dir, 'auditoria.txt');
  const print = path.join(dir, 'vitrine-banner.png');
  const entrega = (ref, lis, aud, pri) => ({
    referencia_primeiro: true, lista_mestra_congelada: true, desejo_experiencia: true,
    prova_lugar_real: true, print_comparado: true, imagem_aparece: true,
    sem_nome_arquivo_vazando: true, camada_navegavel: true, visual_destrinchado: true,
    auditor_diferente_dono: true, parcial_nao_vendido_como_pronto: true,
    dado_gravado_relido: true, sem_travessao_gigante: true,
    sem_gastar_enviar_apagar_fechar_sem_aprovacao: true,
    construtor: 'Kael', auditor: 'auditor-diferente', preenchido_por: 'auditor',
    id: 'vitrine-banner', lugar_real: dir,
    evidencias: { referencia: ref, lista_mestra: lis, print: pri, auditoria: aud },
  });
  fs.writeFileSync(referencia, 'referencia vitrine banner fonte comparada com a entrega vitrine');
  fs.writeFileSync(lista, 'lista mestra criterio vitrine banner congelada antes de codar');
  fs.writeFileSync(auditoria, 'auditoria auditor diferente aprovada vitrine banner clicando como dono');
  fs.writeFileSync(print, pngReal());
  assert.equal(agente.executarGuardiaoAutocriacao(entrega(referencia, lista, auditoria, print)).aprovado, true);
  fs.writeFileSync(referencia, 'referencia fonte modelo original comparada comparado vitrine banner entrega');
  fs.writeFileSync(lista, 'lista mestra criterio checklist congelada antes vitrine banner');
  fs.writeFileSync(auditoria, 'auditoria auditor diferente aprovada clicando dono vitrine banner');
  assert.equal(agente.executarGuardiaoAutocriacao(entrega(referencia, lista, auditoria, print)).aprovado, false);
  fs.writeFileSync(referencia, 'referencia vitrine banner fonte comparada com a entrega vitrine');
  fs.writeFileSync(lista, 'lista mestra criterio vitrine banner congelada antes de codar');
  fs.writeFileSync(auditoria, 'auditoria auditor diferente aprovada vitrine banner clicando como dono');
  const jpeg = path.join(dir, 'vitrine-banner.jpg');
  fs.writeFileSync(jpeg, Buffer.from('/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRofHh0aHBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/2wBDAQkJCQwLDBgNDRgyIRwhMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjL/wAARCAAIAAgDASIAAhEBAxEB/8QAHwAAAQUBAQEBAQEAAAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQRBRIhMUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3ODk6Q0RFRkdISUpTVFVWV1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx8vP09fb3+Pn6/8QAHwEAAwEBAQEBAQEBAQAAAAAAAAECAwQFBgcICQoL/8QAtREAAgECBAQDBAcFBAQAAQJ3AAECAxEEBSExBhJBUQdhcRMiMoEIFEKRobHBCSMzUvAVYnLRChYkNOEl8RcYGRomJygpKjU2Nzg5OkNERUZHSElKU1RVVldYWVpjZGVmZ2hpanN0dXZ3eHl6goOEhYaHiImKkpOUlZaXmJmaoqOkpaanqKmqsrO0tba3uLm6wsPExcbHyMnK0tPU1dbX2Nna4uPk5ebn6Onq8vP09fb3+Pn6/9oADAMBAAIRAxEAPwDi6KKK+ZP3E//Z', 'base64'));
  assert.equal(fs.statSync(jpeg).size, 633);
  assert.equal(agente.executarGuardiaoAutocriacao(entrega(referencia, lista, auditoria, jpeg)).aprovado, true);
  const webp = path.join(dir, 'vitrine-banner.webp');
  fs.writeFileSync(webp, Buffer.from('UklGRhwAAABXRUJQVlA4TA8AAAAvB8ABAAcQ/Y/+ByKi/wEA', 'base64'));
  assert.equal(agente.executarGuardiaoAutocriacao(entrega(referencia, lista, auditoria, webp)).aprovado, true);
  const webpLixo5 = path.join(dir, 'vitrine-banner-lixo5.webp');
  fs.writeFileSync(webpLixo5, Buffer.concat([Buffer.from('RIFF'), Buffer.from([13, 0, 0, 0]), Buffer.from('WEBPVP8L'), Buffer.from([5, 0, 0, 0]), Buffer.from([1, 2, 3, 4, 5])]));
  assert.equal(agente.executarGuardiaoAutocriacao(entrega(referencia, lista, auditoria, webpLixo5)).aprovado, false);
  const webpLixo1 = path.join(dir, 'vitrine-banner-lixo1.webp');
  fs.writeFileSync(webpLixo1, Buffer.concat([Buffer.from('RIFF'), Buffer.from([9, 0, 0, 0]), Buffer.from('WEBPVP8L'), Buffer.from([1, 0, 0, 0]), Buffer.from([0x2f])]));
  assert.equal(agente.executarGuardiaoAutocriacao(entrega(referencia, lista, auditoria, webpLixo1)).aprovado, false);
  const copia = path.join(dir, 'copia.txt');
  fs.copyFileSync(referencia, copia);
  assert.equal(agente.executarGuardiaoAutocriacao(entrega(referencia, copia, auditoria, print)).aprovado, false);
  assert.equal(agente.executarGuardiaoAutocriacao().aprovado, false);
});

test('volta 25 registro scanner formas novas, contexto unico por tipo e contagem', (t) => {
  const dir = temporario(t);
  fs.mkdirSync(path.join(dir, 'src'));
  fs.writeFileSync(path.join(dir, 'src', 'sintetico.js'), [
    'function alvoDecide(x) { return x > 1; }',
    'function pura(x) { return x + 1; }',
    'const chaveObj = {};',
    'const viaWeakMap = new WeakMap([[chaveObj, alvoDecide]]).get(chaveObj);',
    'const mapaFraco = new WeakMap();',
    'mapaFraco.set(chaveObj, alvoDecide);',
    'const viaWeakMapVar = mapaFraco.get(chaveObj);',
    'const mapaNormal = new Map();',
    "mapaNormal.set('decide', alvoDecide);",
    "const viaMapVar = mapaNormal.get('decide');",
    'function* geradorDecide() { yield alvoDecide; }',
    'const viaYield = geradorDecide().next().value;',
    'const iterador = geradorDecide();',
    'const viaYieldVar = iterador.next().value;',
    "Object.defineProperty(exports, 'decideDefine', { value: alvoDecide });",
    "Object.defineProperty(module.exports, 'decideDefineGet', { get: () => alvoDecide });",
    'const viaSpreadArray = [...[alvoDecide]][0];',
    'const listaDecide = [alvoDecide];',
    'const viaSpreadVar = [...listaDecide][0];',
    'const viaArrayIndice = [alvoDecide][0];',
    'function comPadrao(decisor = alvoDecide) { return decisor; }',
    'const viaPadraoSeta = (decisor = alvoDecide) => decisor;',
    '',
  ].join('\n'));
  const { varrerConjuntos } = require('../src/registro-conjuntos');
  const sintetico = varrerConjuntos(dir);
  const funcoes = new Map(sintetico.conjuntos.filter((item) => item.tipo === 'funcao')
    .map((item) => [item.contexto, item.classificacao]));
  for (const nome of ['viaWeakMap', 'viaWeakMapVar', 'viaMapVar', 'viaYield',
    'viaYieldVar', 'exports.decideDefine', 'module.exports.decideDefineGet',
    'viaSpreadArray', 'viaSpreadVar', 'viaArrayIndice', 'comPadrao',
    'comPadrao.decisor', 'viaPadraoSeta', 'viaPadraoSeta.decisor']) {
    assert.equal(funcoes.has(nome), true, nome);
    assert.notEqual(funcoes.get(nome), 'nao_liberador', nome);
  }
  assert.equal(funcoes.get('pura'), 'nao_liberador');
  const real = varrerConjuntos(raiz);
  assert.equal(real.versao, 'volta 26, 18/12/2026');
  const porTipo = {};
  for (const item of real.conjuntos) {
    porTipo[item.tipo] = porTipo[item.tipo] || [];
    porTipo[item.tipo].push(item.contexto);
  }
  for (const [tipo, contextos] of Object.entries(porTipo)) {
    assert.equal(new Set(contextos).size, contextos.length, tipo);
  }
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

test('volta 25 falso positivo ampliado, fronteira e documentos honestos', () => {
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
    /identificador coletor autocriacao guardiao wake tracking registro volta 25/);
});
