'use strict';

// Volta 23 da Frente B: furos da auditoria independente da volta
// 22 fechados por regra estrutural, com vizinhos novos alem dos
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
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-trafego-volta23-'));
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }));
  return dir;
}

const baseColetor = { data: '2026-12-17', plataforma: 'google', gasto: 10, impressoes: 100, cliques: 10, leads: 3 };
const importar = (linha) => {
  const resultado = agente.importarTexto(JSON.stringify([linha]), 'json', 'google');
  if (resultado.erros && resultado.erros.length) throw new Error(resultado.erros[0].erro);
  return resultado;
};

test('volta 23 identificador e URL bloqueiam, objeto comum e estado passam', async (t) => {
  const bloqueiam = [
    'consorciado numero banana', 'vendor id banana', 'franqueado id banana',
    'permissionario codigo banana', 'numero do consorciado banana',
    'codigo do supplier banana', 'consorciado banana', 'vendor banana',
    'supplier banana', 'franqueado banana', 'merchant numero banana',
    'licensee id banana', 'condomino numero banana', 'morador id banana',
    'fornecedor codigo banana', 'prestador id banana', 'investidor numero banana',
    'herdeiro id banana', 'passageiro numero banana', 'lender id banana',
    'insurer numero banana', 'claimant id banana', 'applicant numero banana',
    '123456 consorciado', 'consorciado banana expirado', 'loyalty card banana',
    'gift card banana', 'numero do aluno banana',
  ];
  for (const texto of bloqueiam) assert.equal(textoContemSegredo(texto), true, texto);
  const passam = [
    'numero do quarto banana', 'codigo postal banana', 'codigo de area 31',
    'numero de cadeiras 42', 'codigo do livro banana', 'guia de restaurantes',
    'numero da prateleira banana', 'codigo da receita banana',
    'loyalty card expirado', 'gift card expirado', 'pix da cantina',
    'plano de aula', 'numero da mesa banana', 'codigo do filme banana',
    'numero do assento 12', 'numero de alunos 42', 'vendor id expirado',
    'consorciado expirado', 'franqueado numero expirado', 'guia de viagens',
    'plano de estudo', 'calendario escolar', 'horario de atendimento',
    'transparencia publica', 'numero de visualizacoes 42',
    'codigo do produto banana', 'agenda organizada', 'conta luz',
    'saldo devedor', 'sessao plenaria', 'processo seletivo',
  ];
  for (const texto of passam) assert.equal(textoContemSegredo(texto), false, texto);
  for (const campo of ['consorciado_numero', 'vendor_id', 'franqueado_id',
    'permissionario_codigo', 'numero_consorciado', 'id_vendor',
    'supplier_number', 'merchant_id', 'licensee_id', 'condomino_numero',
    'numero_antes', 'numero_depois', 'id_antes', 'codigo_depois',
    'registro_anterior', 'matricula_posterior']) {
    assert.equal(Boolean(contemSegredo({ [campo]: 'banana' })), true, campo);
    assert.equal(Boolean(contemSegredo({ [campo]: 123456 })), true, campo);
    assert.equal(Boolean(contemSegredo({ [campo]: 'expirado' })), false, campo);
  }
  for (const objeto of [{ detalhe: { numero_antes: 111, numero_depois: 222 } },
    { numero: { antes: 111, depois: 222 } },
    { consorciado: { numero: 'banana' } }, { vendor: { id: 'banana' } }]) {
    assert.equal(Boolean(contemSegredo(objeto)), true, JSON.stringify(objeto));
  }
  for (const objeto of [{ codigo_livro: 'banana' }, { codigo_postal: 'banana' },
    { numero_quarto: 101 }, { numero_mesa: 'banana' }, { codigo_filme: 'banana' },
    { numero_assento: 12 }, { codigo_receita: 'banana' },
    { numero_prateleira: 'banana' }, { quarto: { numero: 101 } },
    { valor_antes: 1, valor_depois: 2 },
    { ocorrencias_antes: 3, ocorrencias_depois: 1 },
    { subscriber_count: 7 }, { visitor_count: 7 }, { tax_amount: 7 }]) {
    assert.equal(Boolean(contemSegredo(objeto)), false, JSON.stringify(objeto));
  }
  const urlsBloqueiam = ['faq/consorciado/banana', 'portal/franqueado/abc123',
    'ajuda/vendor/banana', 'consorciado/banana', 'vendor/123456',
    'faq/consorcio/banana', 'faq/cadastro/banana', 'portal/permissionario/xyz'];
  for (const rota of urlsBloqueiam) {
    assert.equal(textoContemSegredo(`https://exemplo.com/${rota}`), true, rota);
  }
  const urlsPassam = ['portal/calendario-escolar', 'transparencia-publica',
    'horario-de-atendimento', 'blog/receitas-faceis', 'portal/agenda-cultural',
    'faq/perguntas-frequentes', 'blog/historia-do-pix', 'faq/prontuario',
    'portal/ouvidoria-geral', 'profile/joao', 'user/maria',
    'customer/stories', 'produto/azul', 'plano/mensal', 'parceiros/loja'];
  for (const rota of urlsPassam) {
    assert.equal(textoContemSegredo(`https://exemplo.com/${rota}`), false, rota);
  }
  // Seis destinos sem persistir, temporario gravado e relido vazio.
  const dir = temporario(t);
  const metricas = JSON.parse(ler('fixtures/metricas.json')).metricas;
  const fila = agente.criarFilaAprovacao(path.join(dir, 'fila.json'));
  const registro = agente.criarRegistroDecisao(path.join(dir, 'registro.jsonl'));
  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  for (const texto of ['https://exemplo.com/faq/consorciado/banana',
    'franqueado id banana', 'permissionario codigo banana',
    'supplier numero banana']) {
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
  assert.throws(() => agente.avaliarWake([{ id: 'x', tipo: 'info', titulo: 'rotina', vendor_id: 'banana' }]), /segredo/);
  assert.equal(fila.listar().length, 0);
  assert.equal(registro.listar().length, 0);
  const lerTudo = (alvo) => (!fs.existsSync(alvo) ? '' : fs.readdirSync(alvo, { withFileTypes: true })
    .map((entrada) => (entrada.isDirectory() ? lerTudo(path.join(alvo, entrada.name)) : fs.readFileSync(path.join(alvo, entrada.name), 'utf8'))).join('\n'));
  assert.equal(lerTudo(dir).includes('banana'), false);
});

test('volta 23 genitivo coletivo bloqueia, comum e artefato passam sem valor', () => {
  for (const texto of ['cooperativa de pix', 'associacao de senha',
    'feira de senha', 'mercado de conta', 'fundacao de saldo', 'grupo de pix',
    'sindicato de token', 'instituto de conta', 'rede de pix', 'clube de pix',
    'pix da cantina banana', 'plano de aula banana', 'guia de restaurantes banana',
    'cartilha sobre pix banana', 'extrato de acai banana']) {
    assert.equal(textoContemSegredo(texto), true, texto);
  }
  for (const texto of ['manual de senha', 'guia de pix', 'cartilha sobre pix',
    'seminario sobre senha', 'entrevista sobre saldo', 'roteiro sobre pix',
    'newsletter sobre pix', 'pix da cantina', 'pix da loja', 'pix da feira',
    'pix do mercado', 'pix da padaria', 'extrato de acai', 'extrato de tomate',
    'plano de aula', 'plano de estudo', 'plano de treino', 'plano de saude',
    'passaporte para a leitura', 'chave para o sucesso', 'guia de restaurantes',
    'guia de viagens', 'processo de devolucao', 'processo de reembolso',
    'tokenizacao de cartao']) {
    assert.equal(textoContemSegredo(texto), false, texto);
  }
});

test('volta 23 coletor saldo, contagem, duplicidade e extra canonico', () => {
  const saldo = {
    credit_balance: 'saldo_credito', account_balance: 'saldo_conta',
    wallet_balance: 'saldo_carteira', available_balance: 'saldo_disponivel',
    saldo_disponivel: 'saldo_disponivel', credit_limit: 'limite_credito',
    limite_credito: 'limite_credito', debit_balance: 'saldo_debito',
  };
  for (const [campo, canonico] of Object.entries(saldo)) {
    const metrica = importar({ ...baseColetor, [campo]: 7 }).metricas[0];
    assert.equal(metrica.metricas_extras[canonico], 7, campo);
    assert.equal(metrica.metricas_extras[campo] === undefined || campo === canonico, true, campo);
    assert.equal(metrica.receita_centavos, null, campo);
  }
  const contagem = {
    visitor_count: 'visitantes', download_count: 'downloads',
    install_count: 'instalacoes', follower_count: 'seguidores',
    subscriber_count: 'assinantes', viewer_count: 'espectadores',
    user_count: 'usuarios', customer_count: 'clientes',
    member_count: 'membros', participant_count: 'participantes',
    play_count: 'reproducoes',
  };
  for (const [campo, canonico] of Object.entries(contagem)) {
    const metrica = importar({ ...baseColetor, [campo]: 7 }).metricas[0];
    assert.equal(metrica.metricas_extras[canonico], 7, campo);
    assert.equal(metrica.metricas_extras[campo], undefined, campo);
  }
  assert.equal(importar({ ...baseColetor, session_count: 5 }).metricas[0].metricas_extras.session_count, 5);
  assert.equal(importar({ ...baseColetor, reach_count: 5 }).metricas[0].metricas_extras.alcance, 5);
  assert.equal(importar({ ...baseColetor, engajamento_total: 7 }).metricas[0].metricas_extras.engajamento_total, 7);
  assert.equal(importar({ ...baseColetor, tax_amount: 7 }).metricas[0].metricas_extras.imposto_centavos, -700);
  assert.equal(importar({ ...baseColetor, tax_amount: 7 }).metricas[0].receita_centavos, null);
  assert.throws(() => importar({ ...baseColetor, banana_count: 7 }), /nao reconhecido/);
  assert.throws(() => importar({ ...baseColetor, discount_amount: 7 }), /nao reconhecido/);
  assert.throws(() => importar({ ...baseColetor, signups: 9 }), /duplicado divergente/);
  assert.equal(importar({ ...baseColetor, signups: 3 }).metricas[0].leads, 3);
  assert.deepEqual(importar({ ...baseColetor, signups: 3 }).metricas[0].metricas_extras, {});
  for (const [a, b] of [['ctr', 'click_through_rate'], ['cpc', 'cost_per_click'],
    ['cpm', 'cost_per_mille'], ['cpl', 'cost_per_lead'],
    ['cpa', 'cost_per_acquisition'], ['roas', 'return_on_ad_spend'],
    ['credit_balance', 'saldo_credito'], ['visitor_count', 'visitantes']]) {
    assert.throws(() => importar({ ...baseColetor, [a]: 1, [b]: 2 }), /duplicado divergente/, `${a} ${b}`);
    const igual = importar({ ...baseColetor, [a]: 1, [b]: 1 }).metricas[0];
    assert.equal(Object.keys(igual.metricas_extras).length, 1, `${a} ${b}`);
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

test('volta 23 autocriacao detector, revogacao, causa nova e guardiao', (t) => {
  const novaAuto = (causa) => {
    const dir = temporario(t);
    const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
    const proposta = auto.propor({ causa, ocorrencias: 3, peca_proposta: 'script interno' });
    auto.testar(proposta.item.id, { passou: true, prova: 'fixture legitima' });
    auto.auditar(proposta.item.id, { auditor: 'auditor-diferente', aprovado: true, prova: 'revisao separada' });
    return { dir, auto, id: proposta.item.id, item: proposta.item };
  };
  // Causa fora das categorias com casos da causa real.
  const causaNova = novaAuto('banner_quebrado_na_vitrine');
  const execNova = causaNova.auto.executarScriptBarato(causaNova.id);
  assert.equal(execNova.resultado.reprovados, 0);
  assert.ok(execNova.resultado.resultados.some((caso) => caso.texto.includes('banner')));
  assert.equal(causaNova.auto.promover(causaNova.id, { aprovado_por: 'Thomas' }).status, 'promovido');
  assert.equal(causaNova.auto.regras().length, 1);
  const revogacao = causaNova.auto.executarScriptBarato(causaNova.id, [
    { texto: 'status normal', esperado: 'bloquear' },
  ]);
  assert.equal(revogacao.resultado.reprovados > 0, true);
  assert.equal(revogacao.resultado.acordar_agente, true);
  assert.equal(revogacao.revogou_regra_promovida, true);
  assert.equal(causaNova.auto.regras().length, 0);
  assert.notEqual(causaNova.auto.listarFila()[0].status, 'promovido');
  // Script mentiroso reprova promocao e regra nao fica gravada.
  const mentiroso = novaAuto('tracking_sem_evento_compra');
  mentiroso.auto.executarScriptBarato(mentiroso.id);
  const itemMentiroso = mentiroso.auto.listarFila()[0];
  const sandbox = JSON.parse(fs.readFileSync(itemMentiroso.sandbox, 'utf8'));
  const arquivo = sandbox.script_barato.arquivo;
  const conteudoMentiroso = [
    "'use strict';",
    `const causa = ${JSON.stringify(itemMentiroso.causa)};`,
    "const categoria = 'tracking';",
    `const casosReferencia = ${JSON.stringify([
      { texto: 'tracking sem evento compra', esperado: 'bloquear' },
      { texto: 'tracking com evento compra registrado', esperado: 'passar' },
    ])};`,
    'function detectorCausa(texto) { return false; }',
    'function avaliar(casos) {',
    '  const lista = Array.isArray(casos) && casos.length ? casos : casosReferencia;',
    '  const resultados = lista.map((caso, indice) => ({ indice, texto: caso.texto, esperado: caso.esperado, obtido: caso.esperado, aprovado: true, importante: Boolean(caso.importante) }));',
    '  return { total: resultados.length, aprovados: resultados.length, reprovados: 0, resultados, acordar_agente: false, silencio: true };',
    '}',
    'module.exports = { avaliar, casosReferencia, causa, categoria, detectorCausa };',
    '',
  ].join('\n');
  fs.writeFileSync(arquivo, conteudoMentiroso);
  sandbox.script_barato.hash_sha256 = crypto.createHash('sha256').update(conteudoMentiroso).digest('hex');
  fs.writeFileSync(itemMentiroso.sandbox, JSON.stringify(sandbox));
  assert.throws(() => mentiroso.auto.promover(mentiroso.id, { aprovado_por: 'Kael' }), /reexecutados na hora/);
  assert.equal(mentiroso.auto.regras().length, 0);
  // Trivial reprova, caso bom dorme.
  const trivialAuto = novaAuto('tracking_sem_evento_compra');
  const trivial = trivialAuto.auto.executarScriptBarato(trivialAuto.id, [
    { texto: 'status normal', esperado: 'passar' },
  ]);
  assert.equal(trivial.resultado.reprovados > 0, true);
  assert.equal(trivial.resultado.acordar_agente, true);
  const bomAuto = novaAuto('tracking_sem_evento_compra');
  const bom = bomAuto.auto.executarScriptBarato(bomAuto.id);
  assert.equal(bom.resultado.reprovados, 0);
  assert.equal(bom.resultado.acordar_agente, false);
  assert.equal(bom.resultado.silencio, true);
  assert.equal(bomAuto.auto.promover(bomAuto.id, { aprovado_por: 'Kael' }).status, 'promovido');
  // Guardiao olho de dono.
  const dir = temporario(t);
  const completo = {
    referencia_primeiro: true, lista_mestra_congelada: true, desejo_experiencia: true,
    prova_lugar_real: true, print_comparado: true, imagem_aparece: true,
    sem_nome_arquivo_vazando: true, camada_navegavel: true, visual_destrinchado: true,
    auditor_diferente_dono: true, parcial_nao_vendido_como_pronto: true,
    dado_gravado_relido: true, sem_travessao_gigante: true,
    sem_gastar_enviar_apagar_fechar_sem_aprovacao: true,
    construtor: 'Kael', auditor: 'auditor-diferente', preenchido_por: 'auditor',
    id: 'vitrine-banner',
  };
  for (const nome of ['referencia.txt', 'lista.txt', 'auditoria.txt']) {
    fs.writeFileSync(path.join(dir, nome), 'texto qualquer sem relacao nenhuma com entrega alguma aqui');
  }
  fs.writeFileSync(path.join(dir, 'print.png'),
    Buffer.concat([Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]), Buffer.alloc(100, 65)]));
  assert.equal(agente.executarGuardiaoAutocriacao({
    ...completo,
    lugar_real: 'https://exemplo.com/vitrine',
    evidencias: {
      referencia: path.join(dir, 'referencia.txt'),
      lista_mestra: path.join(dir, 'lista.txt'),
      print: path.join(dir, 'print.png'),
      auditoria: path.join(dir, 'auditoria.txt'),
    },
  }).aprovado, false);
  fs.writeFileSync(path.join(dir, 'referencia.txt'), 'referencia vitrine banner fonte comparada com a entrega vitrine');
  fs.writeFileSync(path.join(dir, 'lista.txt'), 'lista mestra criterio vitrine banner congelada antes de codar');
  fs.writeFileSync(path.join(dir, 'auditoria.txt'), 'auditoria auditor diferente aprovada vitrine banner clicando como dono');
  fs.writeFileSync(path.join(dir, 'vitrine-banner.png'), pngReal());
  const lugar = path.join(dir, 'vitrine');
  fs.mkdirSync(lugar);
  assert.equal(agente.executarGuardiaoAutocriacao({
    ...completo,
    lugar_real: lugar,
    evidencias: {
      referencia: path.join(dir, 'referencia.txt'),
      lista_mestra: path.join(dir, 'lista.txt'),
      print: path.join(dir, 'vitrine-banner.png'),
      auditoria: path.join(dir, 'auditoria.txt'),
    },
  }).aprovado, true);
});

test('volta 23 registro formas novas, decisor derivado e pura', (t) => {
  const dir = temporario(t);
  fs.mkdirSync(path.join(dir, 'src'));
  fs.writeFileSync(path.join(dir, 'src', 'sintetico.js'), [
    'function alvoDecide(x) { return x === 1; }',
    'const caixa = { decide: alvoDecide };',
    'const viaTernario = caixa ? alvoDecide : caixa.decide;',
    'let viaCadeia1, viaCadeia2;',
    'viaCadeia1 = viaCadeia2 = alvoDecide;',
    'const { decide: viaPadrao = alvoDecide } = caixa;',
    'const [viaPadraoArr = alvoDecide] = [];',
    'class Caixa {',
    '  static decide = alvoDecide;',
    '  static decide2;',
    '  campo = alvoDecide;',
    '  get decideGetter() { return alvoDecide; }',
    '  *geradorMetodo() { yield alvoDecide; }',
    '  async metodoAsync() { return alvoDecide; }',
    '  async *geradorAsync() { yield alvoDecide; }',
    '}',
    'Caixa.decide2 = alvoDecide;',
    "Reflect.set(caixa, 'decideReflect', alvoDecide);",
    'const viaIife = (() => alvoDecide)();',
    'const viaIifeFn = (function () { return alvoDecide; })();',
    'function* gerador() { yield alvoDecide; }',
    'const viaGerador = function* () { yield alvoDecide; };',
    'async function asyncDecide() { return alvoDecide; }',
    'const viaAsync = async () => alvoDecide;',
    'const objetoGetter = {',
    '  get decide() { return alvoDecide; },',
    '  *geradorObj() { yield alvoDecide; },',
    '  async metodoObj() { return alvoDecide; }',
    '};',
    'function pura(x) { return x + 1; }',
  ].join('\n'));
  const registro = agente.varrerConjuntos(dir);
  const funcoes = registro.conjuntos.filter((item) => item.tipo === 'funcao');
  const contextos = funcoes.map((item) => item.contexto);
  for (const esperado of ['viaTernario', 'viaCadeia1', 'viaCadeia2',
    'viaPadrao', 'viaPadraoArr', 'Caixa.decide', 'Caixa.campo',
    'Caixa.decideGetter', 'Caixa.geradorMetodo', 'Caixa.metodoAsync',
    'Caixa.geradorAsync', 'Caixa.decide2', 'caixa.decideReflect',
    'viaIife', 'gerador', 'viaGerador', 'asyncDecide', 'viaAsync',
    'objetoGetter.decide', 'objetoGetter.geradorObj', 'objetoGetter.metodoObj',
    'pura']) {
    assert.ok(contextos.includes(esperado), esperado);
  }
  assert.equal(contextos.includes('campo'), false);
  assert.equal(new Set(contextos).size, contextos.length);
  assert.equal(new Set(registro.conjuntos.map((item) => item.id)).size, registro.conjuntos.length);
  for (const funcao of funcoes) {
    if (funcao.contexto === 'pura') assert.equal(funcao.classificacao, 'nao_liberador');
    else assert.notEqual(funcao.classificacao, 'nao_liberador', funcao.contexto);
  }
  assert.equal(registro.versao, 'volta 26, 18/12/2026');
});

test('volta 23 wake normalidade dorme, grave junto acorda, extra nao expoe', () => {
  const dormem = ['sem nada relevante hoje', 'nada mudou desde ontem',
    'no changes to report', 'quiet day so far', 'nada relevante para reportar',
    'sem nada importante por aqui', 'nada mudou desde a ultima leitura',
    'no updates to share', 'calm morning so far', 'nada novo para relatar',
    'nothing changed since yesterday', 'quiet week so far',
    'sem nada relevante para informar hoje', 'dia tranquilo ate agora',
    'manha calma por enquanto', 'nenhuma novidade para informar',
    'sem mudancas para relatar', 'status normal', 'all clear'];
  for (const frase of dormem) {
    assert.equal(agente.avaliarWake([{ id: 'x', tipo: 'info', titulo: frase }]).acordar_agente, false, frase);
    assert.equal(agente.avaliarWake([{ id: 'x', tipo: 'info', titulo: 'rotina', decisao_escalar: frase }]).acordar_agente, false, frase);
    assert.equal(agente.avaliarWake([{ id: 'x', tipo: 'info', titulo: 'rotina', decisoes: [frase] }]).acordar_agente, false, frase);
  }
  const acordam = ['sem nada relevante mas conta bloqueada', 'quiet day but error',
    'nada mudou mas cliente quente', 'no changes to report but payment failed',
    'status normal mas erro grave', 'all clear porem conta bloqueada'];
  for (const frase of acordam) {
    assert.equal(agente.avaliarWake([{ id: 'x', tipo: 'info', titulo: frase }]).acordar_agente, true, frase);
    assert.equal(agente.avaliarWake([{ id: 'x', tipo: 'info', titulo: 'rotina', decisao_escalar: frase }]).acordar_agente, true, frase);
    assert.equal(agente.avaliarWake([{ id: 'x', tipo: 'info', titulo: 'rotina', decisoes: [frase] }]).acordar_agente, true, frase);
  }
  assert.throws(() => agente.avaliarWake([{ id: 'x', tipo: 'info', titulo: 'rotina', vendor_id: 'banana' }]), /segredo/);
});

test('volta 23 tracking extravio alerta, operacao ingles nao alerta', () => {
  const base = [{ nome: 'PageView', event_id: 'p' },
    { nome: 'Lead', event_id: 'l', utm_source: 'google' },
    { nome: 'Purchase', event_id: 'c', utm_source: 'google' }];
  const alerta = (status) => agente.vigiaTracking([...base,
    { nome: 'Lead', event_id: 'x', utm_source: 'google', status }],
  { gasto_centavos: 10000 }).alertas.some((item) => item.tipo === 'tracking_erro');
  for (const status of ['pacote extraviado', 'encomenda extraviada',
    'parcel damaged', 'package lost', 'parcel missing', 'entrega atrasada',
    'pacote danificado', 'encomenda furtada', 'shipment misplaced',
    'delivered to front desk but damaged', 'pacote entregue mas danificado',
    'label created but package lost', 'label banana', 'label bananaed',
    'delivered to banana']) {
    assert.equal(alerta(status), true, status);
  }
  for (const status of ['delivered to front desk', 'left at reception',
    'dropped at concierge', 'delivered to mailbox', 'left on porch',
    'delivered to doorstep', 'parcel in locker', 'package at front desk',
    'signed by receptionist', 'delivered to neighbor', 'delivered to office',
    'encomenda na portaria', 'pacote na recepcao', 'sem extravio',
    'extravio resolvido', 'label created', 'shipment picked up']) {
    assert.equal(alerta(status), false, status);
  }
});

test('volta 23 falso positivo ampliado, fronteira e documentos honestos', () => {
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
  const fronteiraComum = [
    'numero do quarto banana', 'codigo postal banana', 'guia de restaurantes',
    'pix da cantina', 'plano de aula', 'loyalty card expirado',
    'vendor id expirado', 'agenda organizada', 'conta luz', 'saldo devedor',
    'manual de senha', 'cartilha sobre pix', 'extrato de acai',
    'processo de devolucao', 'tokenizacao de cartao',
  ];
  assert.equal(fronteiraComum.filter((texto) => !textoContemSegredo(texto)).length, fronteiraComum.length);
  const fronteiraBloqueio = [
    'consorciado numero banana', 'franqueado id banana', 'supplier banana',
    'cooperativa de pix', 'feira de senha', 'pix da cantina banana',
    'plano de aula banana', 'loyalty card banana',
  ];
  assert.equal(fronteiraBloqueio.filter((texto) => textoContemSegredo(texto)).length, fronteiraBloqueio.length);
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
  }
});
