'use strict';

// Volta 26 da Frente B: furos da auditoria independente da volta
// 25 fechados por estrutura, com vizinhos novos dos dois lados
// fora dos exemplos do auditor e fora da fixture. Estado honesto:
// 7 sim, 8 parcial temporario, 0 nao, aguardando reauditoria
// diferente. Parcial nunca e entrega aceita.

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const zlib = require('node:zlib');
const agente = require('../src');
const { textoContemSegredo, contemSegredo } = require('../src/utils');

const raiz = path.join(__dirname, '..');
const ler = (relativo) => fs.readFileSync(path.join(raiz, relativo), 'utf8');
function temporario(t) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-trafego-volta26-'));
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

test('volta 26 identificador estrutura bloqueia, comum passa, persistencia zero', async (t) => {
  for (const texto of ['banana recorrido', 'recorrido banana', 'banana requerido',
    'requerido banana', 'banana litisconsorte', 'litisconsorte banana',
    'banana partilha', 'partilha banana', 'banana anticrese', 'anticrese banana',
    'banana distrato', 'distrato banana', 'banana aditamento', 'aditamento banana',
    'banana penhora', 'penhora banana', 'banana usucapiao', 'usucapiao banana',
    'banana curatela', 'tutela banana', 'joao embargante', 'carlos apelante',
    'ana reclamante', 'pedro querelado', 'lucia impetrante', 'rafael recorrente',
    'beatriz agravada', 'camila autuada', 'fernanda denunciada', 'gustavo investigado',
    'confraria de penhora', 'colegiado de arbitros', 'plenaria de exequentes',
    'confraria de usufruto', 'assembleia de partilha', 'colegiado de mandado',
    'plenaria de intimacao', 'confraria de curatela', 'colegiado de tutela']) {
    assert.equal(textoContemSegredo(texto), true, texto);
  }
  for (const texto of ['frigideira banana', 'batedeira banana', 'aspirador banana',
    'ventilador banana', 'escorredor banana', 'ralador banana', 'abridor banana',
    'manual de frigideira', 'preco do escorredor', 'exequente pontual',
    'apelante adimplente', 'escorredor 123', 'extrato de tomate', 'suco de laranja',
    'bolo de cenoura', 'equipe cafe', 'vitrine quebrada', 'checkout sem campo cep',
    'agenda organizada', 'maria cansada', 'cliente adimplente', 'fiador solvente']) {
    assert.equal(textoContemSegredo(texto), false, texto);
  }
  for (const objeto of [{ banana_penhora: 'x' }, { penhora: 'banana' },
    { mandado: 123 }, { confraria_de_penhora: 'x' },
    { aninhado: { penhora: 'banana' } }, { senha: 123 }, { token_amount: 7 }]) {
    assert.equal(Boolean(contemSegredo(objeto)), true, JSON.stringify(objeto));
  }
  for (const objeto of [{ codigo_escorredor: 'banana' },
    { numero_escorredor: 'banana' }, { escorredor: 123 },
    { produto: 'banana' }, { nome: 'banana' }, { quantidade: 7 }]) {
    assert.equal(Boolean(contemSegredo(objeto)), false, JSON.stringify(objeto));
  }
  assert.equal(textoContemSegredo('https://exemplo.com/faq/mandado-banana'), true);
  assert.equal(textoContemSegredo('https://exemplo.com/faq/banana-penhora'), true);
  assert.equal(textoContemSegredo('https://exemplo.com/portal/horario-de-trem'), false);
  assert.equal(textoContemSegredo('https://exemplo.com/portal/horario-de-barco'), false);
  assert.equal(textoContemSegredo('https://exemplo.com/blog/receita-de-banana'), false);
  const dir = temporario(t);
  const metricas = JSON.parse(ler('fixtures/metricas.json')).metricas;
  const fila = agente.criarFilaAprovacao(path.join(dir, 'fila.json'));
  const registro = agente.criarRegistroDecisao(path.join(dir, 'registro.jsonl'));
  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  for (const texto of ['confraria de penhora', 'banana penhora', 'joao embargante']) {
    assert.throws(() => agente.relatorio(metricas, 'diario', { leitura: texto }), /segredo/, texto);
    assert.throws(() => fila.adicionar({ tipo: 'relatorio', titulo: 'relatorio interno', detalhe: texto, valor_centavos: 0 }), /segredo/, texto);
    assert.throws(() => registro.registrar({ decisao: 'manter', motivo: texto }), /segredo/, texto);
    assert.throws(() => agente.avaliarWake([{ id: 'w', tipo: 'erro', titulo: 'falha', detalhe: texto }]), /segredo/, texto);
    assert.throws(() => auto.propor({ causa: texto, ocorrencias: 3, peca_proposta: 'script interno' }), /segredo/, texto);
    const coleta = await agente.coletarTodas({
      google: { cliente: { buscarMetricas: async () => { throw new Error(`falha ${texto}`); } } },
      meta: { fixture: [metricas[1]] },
    });
    assert.equal(JSON.stringify(coleta).includes('penhora'), false, texto);
    assert.equal(JSON.stringify(coleta).includes('banana'), false, texto);
  }
  assert.equal(fila.listar().length, 0);
  assert.equal(registro.listar().length, 0);
  const temporarioVazio = path.join(dir, 'temporario.txt');
  fs.writeFileSync(temporarioVazio, '');
  assert.equal(fs.statSync(temporarioVazio).size, 0);
  assert.equal(fs.readFileSync(temporarioVazio, 'utf8'), '');
  const lerTudo = (alvo) => (!fs.existsSync(alvo) ? '' : fs.readdirSync(alvo, { withFileTypes: true })
    .map((entrada) => (entrada.isDirectory() ? lerTudo(path.join(alvo, entrada.name)) : fs.readFileSync(path.join(alvo, entrada.name), 'utf8'))).join('\n'));
  assert.equal(lerTudo(dir).includes('banana'), false);
  assert.equal(lerTudo(dir).includes('penhora'), false);
});

test('volta 26 tracking dano amplo alerta, resolucao e operacao dormem', () => {
  const base = [{ nome: 'PageView', event_id: 'p' },
    { nome: 'Lead', event_id: 'l', utm_source: 'google' },
    { nome: 'Purchase', event_id: 'c', utm_source: 'google' }];
  const alerta = (status) => agente.vigiaTracking([...base,
    { nome: 'Lead', event_id: 'x', utm_source: 'google', status }],
  { gasto_centavos: 10000 }).alertas.some((item) => item.tipo === 'tracking_erro');
  for (const texto of ['carga afundada', 'pacote rasgado', 'caixa amassada',
    'mercadoria adulterada', 'carga vazando', 'produto mofado', 'caixa encharcada',
    'carga saqueada', 'carga carbonizada', 'produto derretido', 'pacote perfurado',
    'mercadoria apodrecida', 'carga submersa', 'pacote esmagado', 'produto falsificado',
    'caixa vazando', 'mercadoria com bolor', 'carga inundada', 'pacote pilhado',
    'produto chamuscado', 'caixa furada', 'encomenda em transito mas carga afundada',
    'driver en route but package torn', 'held at customs']) {
    assert.equal(alerta(texto), true, texto);
  }
  for (const texto of ['theft reported', 'damage claim closed', 'furto esclarecido',
    'roubo relatado', 'damage reported', 'perda esclarecida', 'sem carga mofada',
    'carga mofada resolvida', 'encomenda a caminho', 'pacote bipado no hub',
    'shipment on schedule', 'customs cleared']) {
    assert.equal(alerta(texto), false, texto);
  }
});

test('volta 26 autocriacao causa vazia reprova, completa promove', (t) => {
  const promover = (causa) => {
    const dir = temporario(t);
    const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
    try {
      const prop = auto.propor({ causa, ocorrencias: 3, peca_proposta: 'script interno' });
      auto.testar(prop.item.id, { passou: true, prova: 'fixture legitima' });
      auto.auditar(prop.item.id, { auditor: 'auditor-diferente', aprovado: true, prova: 'revisao separada' });
      auto.executarScriptBarato(prop.item.id);
      return auto.promover(prop.item.id, { aprovado_por: 'Thomas' }).status;
    } catch (erro) { return `REPROVOU ${erro.message}`; }
  };
  for (const causa of ['vitrine_quebrada', 'banner_travado', 'catalogo_parado',
    'pagina_travada', 'formulario_quebrado', 'anuncio_parado', 'vitrine_travada',
    'loja_quebrada', 'produto_parado']) {
    assert.match(promover(causa), /^REPROVOU/, causa);
  }
  for (const causa of ['checkout_sem_campo_cep', 'formulario_sem_campo_telefone',
    'cadastro_sem_campo_email', 'banner_quebrado_na_vitrine',
    'vitrine_sem_preco_exibido', 'formulario_cadastro_incompleto',
    'formulario_quebrado_no_checkout', 'tracking_sem_evento_compra']) {
    assert.equal(promover(causa), 'promovido', causa);
  }
});

test('volta 26 guardiao decodifica imagem real, lixo reprova, evidencia semantica', (t) => {
  const dir = temporario(t);
  const jpegReal = Buffer.from('/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRofHh0aHBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/2wBDAQkJCQwLDBgNDRgyIRwhMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjL/wAARCAAIAAgDASIAAhEBAxEB/8QAHwAAAQUBAQEBAQEAAAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQRBRIhMUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3ODk6Q0RFRkdISUpTVFVWV1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx8vP09fb3+Pn6/8QAHwEAAwEBAQEBAQEBAQAAAAAAAAECAwQFBgcICQoL/8QAtREAAgECBAQDBAcFBAQAAQJ3AAECAxEEBSExBhJBUQdhcRMiMoEIFEKRobHBCSMzUvAVYnLRChYkNOEl8RcYGRomJygpKjU2Nzg5OkNERUZHSElKU1RVVldYWVpjZGVmZ2hpanN0dXZ3eHl6goOEhYaHiImKkpOUlZaXmJmaoqOkpaanqKmqsrO0tba3uLm6wsPExcbHyMnK0tPU1dbX2Nna4uPk5ebn6Onq8vP09fb3+Pn6/9oADAMBAAIRAxEAPwDi6KKK+ZP3E//Z', 'base64');
  const webpVp8 = Buffer.from('UklGRjwAAABXRUJQVlA4IDAAAADQAQCdASoIAAgAAUAmJaACdLoB+AADsAD+8ut//NgVzXPv9//S4P0uD9Lg/9KQAAA=', 'base64');
  const webpVp8l = Buffer.from('UklGRhwAAABXRUJQVlA4TA8AAAAvB8ABAAcQ/Y/+ByKi/wEA', 'base64');
  const webpVp8x = Buffer.from('UklGRmAAAABXRUJQVlA4WAoAAAAQAAAABwAABwAAQUxQSAoAAAABB1DAiAhERP8DVlA4IDAAAADQAQCdASoIAAgAAUAmJaACdLoB+AADsAD+8ut//NgVzXPv9//S4P0uD9Lg/9KQAAA=', 'base64');
  const sos = jpegReal.lastIndexOf(Buffer.from([0xff, 0xda]));
  const inicioScan = sos + 2 + jpegReal.readUInt16BE(sos + 2);
  const jpegZero = Buffer.concat([jpegReal.subarray(0, inicioScan),
    Buffer.alloc(jpegReal.length - inicioScan - 2), Buffer.from([0xff, 0xd9])]);
  let semente = 7;
  const aleatorio = () => { semente = (semente * 1103515245 + 12345) % 2147483648; return semente % 256; };
  const jpegAleatorio = Buffer.concat([jpegReal.subarray(0, inicioScan),
    Buffer.from(Array.from({ length: jpegReal.length - inicioScan - 2 }, aleatorio)),
    Buffer.from([0xff, 0xd9])]);
  const cargaVp8Lixo = Buffer.concat([Buffer.from([0x10, 0, 0, 0x9d, 0x01, 0x2a, 8, 0, 8, 0]),
    Buffer.from(Array.from({ length: 60 }, aleatorio))]);
  const tamanhoRiff = Buffer.alloc(4);
  tamanhoRiff.writeUInt32LE(4 + 8 + cargaVp8Lixo.length + (cargaVp8Lixo.length % 2));
  const tamanhoCarga = Buffer.alloc(4);
  tamanhoCarga.writeUInt32LE(cargaVp8Lixo.length);
  const webpLixo = Buffer.concat([Buffer.from('RIFF'), tamanhoRiff, Buffer.from('WEBPVP8 '),
    tamanhoCarga, cargaVp8Lixo, cargaVp8Lixo.length % 2 ? Buffer.from([0]) : Buffer.alloc(0)]);
  const chunk = (tipo, dados) => {
    const len = Buffer.alloc(4); len.writeUInt32BE(dados.length);
    const corpo = Buffer.concat([Buffer.from(tipo), dados]);
    const tabela = [];
    for (let n = 0; n < 256; n += 1) { let x = n; for (let k = 0; k < 8; k += 1) x = x & 1 ? 0xedb88320 ^ (x >>> 1) : x >>> 1; tabela[n] = x >>> 0; }
    let crc = 0xffffffff;
    for (const byte of corpo) crc = tabela[(crc ^ byte) & 0xff] ^ (crc >>> 8);
    const crcBuf = Buffer.alloc(4); crcBuf.writeUInt32BE((crc ^ 0xffffffff) >>> 0);
    return Buffer.concat([len, corpo, crcBuf]);
  };
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(1, 0); ihdr.writeUInt32BE(1, 4); ihdr[8] = 8; ihdr[9] = 2;
  const pngReal = Buffer.concat([Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]),
    chunk('IHDR', ihdr), chunk('IDAT', zlib.deflateSync(Buffer.from([0, 255, 0, 0]))),
    chunk('IEND', Buffer.alloc(0))]);
  const pngLixo = Buffer.concat([Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]),
    chunk('IHDR', ihdr), chunk('IDAT', zlib.deflateSync(Buffer.from([9, 1, 2, 3]))),
    chunk('IEND', Buffer.alloc(0))]);
  const ref = path.join(dir, 'ref.txt');
  const lis = path.join(dir, 'lis.txt');
  const aud = path.join(dir, 'aud.txt');
  const entrega = (print) => ({
    referencia_primeiro: true, lista_mestra_congelada: true, desejo_experiencia: true,
    prova_lugar_real: true, print_comparado: true, imagem_aparece: true,
    sem_nome_arquivo_vazando: true, camada_navegavel: true, visual_destrinchado: true,
    auditor_diferente_dono: true, parcial_nao_vendido_como_pronto: true,
    dado_gravado_relido: true, sem_travessao_gigante: true,
    sem_gastar_enviar_apagar_fechar_sem_aprovacao: true,
    construtor: 'Kael', auditor: 'auditor-diferente', preenchido_por: 'auditor',
    id: 'vitrine-banner', lugar_real: dir,
    evidencias: { referencia: ref, lista_mestra: lis, print, auditoria: aud },
  });
  fs.writeFileSync(ref, 'imagem original da vitrine banner conferida lado a lado com a entrega final');
  fs.writeFileSync(lis, 'criterios da vitrine banner congelados antes da construcao com checklist completo');
  fs.writeFileSync(aud, 'auditor independente clicou como dono na vitrine banner e aprovou a entrega');
  const casos = [['real.jpg', jpegReal, true], ['zero.jpg', jpegZero, false],
    ['aleatorio.jpg', jpegAleatorio, false], ['vp8.webp', webpVp8, true],
    ['vp8l.webp', webpVp8l, true], ['vp8x.webp', webpVp8x, true],
    ['lixo.webp', webpLixo, false], ['real.png', pngReal, true],
    ['lixo.png', pngLixo, false]];
  for (const [nome, conteudo, esperado] of casos) {
    const print = path.join(dir, `vitrine-banner-${nome}`);
    fs.writeFileSync(print, conteudo);
    assert.equal(agente.executarGuardiaoAutocriacao(entrega(print)).aprovado, esperado, nome);
  }
  const printPng = path.join(dir, 'vitrine-banner-real.png');
  fs.writeFileSync(ref, 'referencia fonte modelo original comparada comparado vitrine banner entrega');
  fs.writeFileSync(lis, 'lista mestra criterio checklist congelada antes vitrine banner');
  fs.writeFileSync(aud, 'auditoria auditor diferente aprovada clicando dono vitrine banner');
  assert.equal(agente.executarGuardiaoAutocriacao(entrega(printPng)).aprovado, false, 'stuffing');
  assert.equal(agente.executarGuardiaoAutocriacao().aprovado, false, 'padrao sem evidencia');
  fs.writeFileSync(ref, 'referencia vitrine banner fonte comparada com a entrega vitrine');
  fs.writeFileSync(lis, 'lista mestra criterio vitrine banner congelada antes de codar');
  fs.writeFileSync(aud, 'auditoria auditor diferente aprovada vitrine banner clicando como dono');
  const copia = path.join(dir, 'vitrine-banner-copia.png');
  fs.copyFileSync(printPng, copia);
  assert.equal(agente.executarGuardiaoAutocriacao(entrega(copia)).aprovado, true, 'copia com nome da entrega');
  const link = path.join(dir, 'vitrine-banner-link.png');
  fs.symlinkSync(printPng, link);
  assert.equal(agente.executarGuardiaoAutocriacao(entrega(link)).aprovado, false, 'symlink');
});

test('volta 26 wake normalidade dorme, grave junto acorda sem segredo', () => {
  const lote = (texto) => agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: texto }]);
  for (const texto of ['operations nominal', 'quiet day overall', 'services regular',
    'calm shift today', 'shift morning', 'systems stable', 'nada a sinalizar',
    'nothing to flag']) {
    assert.equal(lote(texto).acordar_agente, false, texto);
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', decisao_escalar: texto }]).acordar_agente, false, texto);
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', decisoes: [texto] }]).acordar_agente, false, texto);
  }
  for (const texto of ['operations nominal but account suspended',
    'nothing to flag but fornecedor faliu', 'quiet day overall but card declined',
    'turno manha mas conta bloqueada', 'services regular but supplier bankrupt']) {
    assert.equal(lote(texto).acordar_agente, true, texto);
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', decisao_escalar: texto }]).acordar_agente, true, texto);
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', decisoes: [texto] }]).acordar_agente, true, texto);
  }
  for (const extra of [{ turno: 'manha' }, { equipe: 'azul' }, { setor: 'comercial' }]) {
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', ...extra }]).acordar_agente, false, JSON.stringify(extra));
  }
  assert.throws(() => agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', vendor_id: 'banana' }]), /segredo/);
  assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', severidade: 'banana' }]).acordar_agente, true);
});

test('volta 26 coletor imposto, valor sem cabeca, limite e contribuicao', () => {
  const canonicos = {
    taxes_collected: ['imposto_centavos', -700], imposto_recolhido: ['imposto_centavos', -700],
    tributo_recolhido: ['imposto_centavos', -700], tax_withheld: ['imposto_centavos', -700],
    imposto_retido: ['imposto_centavos', -700], taxes_due: ['imposto_centavos', -700],
    limite_mensal_cartao: ['limite_mensal_cartao_centavos', 700],
    limite_diario_cartao: ['limite_diario_cartao_centavos', 700],
    monthly_card_limit: ['limite_mensal_cartao_centavos', 700],
    contribuicao_tributaria: ['contribuicao_tributaria_centavos', -700],
    contribuicao_paga: ['contribuicao_tributaria_centavos', -700],
    contribuicao_recebida: ['contribuicao_recebida_centavos', 700],
    payment_sent_amount: ['pagamento_realizado_centavos', -700],
    pagamento_debitado_valor: ['pagamento_realizado_centavos', -700],
    payment_credited_amount: ['pagamento_recebido_centavos', 700],
    tax_amount: ['imposto_centavos', -700],
  };
  for (const [campo, [canonico, valor]] of Object.entries(canonicos)) {
    const metrica = importarOk({ ...baseColetor, [campo]: 7 }).metricas[0];
    assert.equal(metrica.receita_centavos, null, campo);
    assert.equal(metrica.metricas_extras[canonico], valor, campo);
    assert.equal(metrica.metricas_extras[campo] === undefined || campo === canonico, true, campo);
  }
  for (const campo of ['valor_liquido', 'valor_bruto', 'net_amount', 'gross_amount',
    'contribuicao_amount', 'contribution_amount', 'payment_amount']) {
    const resultado = importar({ ...baseColetor, [campo]: 7 });
    assert.equal(resultado.erros.length > 0, true, campo);
    assert.equal(/segredo/.test(resultado.erros[0].erro), false, campo);
  }
});

test('volta 26 registro formas indiretas, pura nao liberador, contagem', (t) => {
  const dir = temporario(t);
  fs.mkdirSync(path.join(dir, 'src'));
  fs.writeFileSync(path.join(dir, 'src', 'sintetico.js'), [
    'function alvoDecide(x) { return x > 1; }',
    'function pura(x) { return x + 1; }',
    'const viaProxy = new Proxy({ decide: alvoDecide }, { get: (alvo, prop) => alvo[prop] }).decide;',
    'const caixaProxy = new Proxy({ decide: alvoDecide }, { get: (alvo, prop) => alvo[prop] });',
    'const viaProxyVar = caixaProxy.decide;',
    "const viaEval = eval('alvoDecide');",
    "const viaImport = (await import('./outro.js')).decide;",
    'class Caixa { get decide() { return this._decisor || alvoDecide; } }',
    'const viaGetter = new Caixa().decide;',
    'const viaSpreadObjeto = { ...{ decide: alvoDecide } }.decide;',
    'const viaAt = [alvoDecide].at(0);',
    'const listaDecide = [alvoDecide];',
    'const viaAtVar = listaDecide.at(0);',
    'const viaFindBoolean = [alvoDecide].find(Boolean);',
    "const mapaDecide = new Map([['decide', alvoDecide]]);",
    'const viaMapValuesSpread = [...mapaDecide.values()][0];',
    "const viaMapValuesDireto = [...new Map([['decide', alvoDecide]]).values()][0];",
    'const viaFilterBoolean = [alvoDecide].filter(Boolean)[0];',
    'const viaReflect = Reflect.get({ decide: alvoDecide }, "decide");',
    'const viaObjectValues = Object.values({ decide: alvoDecide })[0];',
    '',
  ].join('\n'));
  const { varrerConjuntos } = require('../src/registro-conjuntos');
  const sint = varrerConjuntos(dir);
  const funcoes = new Map(sint.conjuntos.filter((item) => item.tipo === 'funcao')
    .map((item) => [item.contexto, item.classificacao]));
  for (const nome of ['viaProxy', 'viaProxyVar', 'viaEval', 'viaImport', 'viaGetter',
    'viaSpreadObjeto', 'viaAt', 'viaAtVar', 'viaFindBoolean', 'viaMapValuesSpread',
    'viaMapValuesDireto', 'viaFilterBoolean', 'viaReflect', 'viaObjectValues']) {
    assert.notEqual(funcoes.get(nome), undefined, nome);
    assert.notEqual(funcoes.get(nome), 'nao_liberador', nome);
  }
  assert.equal(funcoes.get('pura'), 'nao_liberador');
  const real = varrerConjuntos(raiz);
  const registro = JSON.parse(ler('docs/REGISTRO-CONJUNTOS.json'));
  assert.equal(registro.versao, real.versao);
  assert.equal(registro.total, real.total);
  assert.equal(registro.conjuntos.length, real.total);
  assert.equal(registro.liberadores, real.liberadores);
  assert.equal(registro.derivados_de_liberador, real.derivados_de_liberador);
  assert.equal(registro.nao_liberadores, real.nao_liberadores);
  assert.equal(registro.registros, real.registros);
  assert.deepEqual(registro.por_tipo, real.por_tipo);
  for (const tipo of Object.keys(real.por_tipo)) {
    const contextos = real.conjuntos.filter((item) => item.tipo === tipo).map((item) => item.contexto);
    assert.equal(new Set(contextos).size, contextos.length, tipo);
  }
});

test('volta 26 documentos, fixture e falso positivo por familia', () => {
  const fixture = JSON.parse(ler('fixtures/legitimos-falha-fechada.json'));
  const totalCasos = Object.values(fixture).reduce((soma, lista) => soma + lista.length, 0);
  const medicao = agente.medirFalsoPositivo(fixture);
  assert.equal(medicao.total_casos, totalCasos);
  assert.equal(medicao.total_falso_positivo, 1);
  const registro = JSON.parse(ler('docs/REGISTRO-CONJUNTOS.json'));
  for (const documento of ['README.md', 'docs/QA-MATRIZ.md', 'docs/ARQUITETURA.md',
    'docs/EXCECOES-PROVADAS.md', 'docs/FALSO-POSITIVO-FALHA-FECHADA.md',
    'docs/LISTA-MESTRA.md', 'docs/LISTA-MESTRA-FRENTE-B-VOLTA26-2026-12-18.md']) {
    const texto = ler(documento);
    assert.match(texto, /volta 26/, documento);
    assert.match(texto, /7 sim, 8 parcial/, documento);
    assert.match(texto, new RegExp(`${totalCasos} casos`), documento);
    assert.match(texto, new RegExp(`${registro.total} entradas`), documento);
    assert.equal(texto.includes('—'), false, documento);
  }
  assert.match(ler('docs/LISTA-MESTRA-FRENTE-B-VOLTA26-2026-12-18.md'),
    /identificador tracking autocriacao guardiao wake coletor registro volta 26/);
});
