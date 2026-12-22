'use strict';

// Testes da volta de excecao estreita provada de 18/12/2026. Furos
// provados pelo auditor diferente: segredo e pix em caminho de URL,
// userinfo sem senha, parametro matriz, query fora da excecao, pix antes
// do marcador, pix sem palavra pix, pix agrupado e marcador homoglifo,
// wake persistente quebrando na segunda rodada, grave disfarcado em
// metadado curto e payload profundo, tracking suspeito em metadado e
// sucesso negado composto, autocriacao sem aprovador, fila com campo nao
// conferido e excecao efetiva maior que a registrada. Segredos abaixo
// sao fixtures falsas, so com formato de segredo.

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const agente = require('../src');

const raiz = path.join(__dirname, '..');
const metricas = JSON.parse(fs.readFileSync(path.join(raiz, 'fixtures/metricas.json'), 'utf8')).metricas;
const legitimos = JSON.parse(fs.readFileSync(path.join(raiz, 'fixtures/legitimos-falha-fechada.json'), 'utf8'));
function tmp() { return fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-trafego-excecao-estreita-')); }
function lerTudo(dir) {
  if (!fs.existsSync(dir)) return '';
  return fs.readdirSync(dir, { withFileTypes: true }).map((entrada) => {
    const alvo = path.join(dir, entrada.name);
    return entrada.isDirectory() ? lerTudo(alvo) : fs.readFileSync(alvo, 'utf8');
  }).join('\n');
}

async function assertNenhumDestinoPersiste(textos, fragmento) {
  const dir = tmp();
  const fila = agente.criarFilaAprovacao(path.join(dir, 'fila.json'));
  const registro = agente.criarRegistroDecisao(path.join(dir, 'decisoes.jsonl'));
  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  for (const texto of textos) {
    assert.throws(() => agente.relatorio(metricas, 'diario', { leitura: `falha em ${texto} agora` }), /segredo/, texto);
    assert.throws(() => fila.adicionar({ tipo: 'relatorio', titulo: 'relatorio interno', detalhe: texto, valor_centavos: 0 }), /segredo/, texto);
    assert.throws(() => registro.registrar({ decisao: 'manter', motivo: `registro ${texto}` }), /segredo/, texto);
    assert.throws(() => agente.avaliarWake([{ id: 'w', tipo: 'erro', titulo: 'falha', detalhe: texto }]), /segredo/, texto);
    assert.throws(() => auto.propor({ causa: texto, ocorrencias: 3, peca_proposta: 'checklist interno' }), /segredo/, texto);
    const coleta = await agente.coletarTodas({
      google: { cliente: { buscarMetricas: async () => { throw new Error(`falha ao conectar em ${texto} agora`); } } },
      meta: { fixture: [metricas[1]] },
    });
    assert.equal(coleta.resultados.find((r) => r.plataforma === 'google').status, 'erro_plataforma', texto);
    assert.equal(coleta.resultados.find((r) => r.plataforma === 'meta').metricas.length, 1, texto);
    assert.equal(JSON.stringify(coleta).includes(fragmento), false, texto);
  }
  assert.equal(fila.listar().length, 0);
  assert.equal(registro.listar().length, 0);
  assert.equal(lerTudo(dir).includes(fragmento), false);
}

test('excecao estreita URL inteira: caminho, userinfo, matriz, query e fragmento nao persistem', async () => {
  const v = 'Zebra98765abc';
  const textos = [
    `https://exemplo.com/reset/${v}`,
    `https://exemplo.com/${v}`,
    `https://exemplo.com/api/v1/${v}/dados`,
    `https://exemplo.com/campanha-black-friday-2026/${v}`,
    `https://${v}@exemplo.com/painel`,
    `https://redigido@example.com/painel`,
    `https://usuario@${v}.exemplo.com/`,
    `https://exemplo.com/pagina;jsessionid=${v}`,
    `https://exemplo.com/pagina;param=${v}`,
    `https://exemplo.com/pagina;${v}`,
    `https://exemplo.com/pagina?${v}`,
    `https://exemplo.com/pagina?utm_source=${v}`,
    `https://exemplo.com/pagina?gclid=${v}`,
    `https://exemplo.com/pagina?fbclid=${v}`,
    `https://exemplo.com/pagina?ref=${v}`,
    `https://exemplo.com/pagina?page=${v}`,
    `https://exemplo.com/pagina#/rota/${v}`,
    `https://exemplo.com/${encodeURIComponent(v)}`,
    `https://exemplo.com/%5Aebra98765abc`,
    `exemplo.com/reset/${v}`,
    `www.exemplo.com/${v}`,
    `https://exemplo.com/pagina?x=1;codigo=${v}`,
    `https://exemplo.com/pagina?origem=google&extra=${v}`,
  ];
  await assertNenhumDestinoPersiste(textos, 'Zebra98765');
  // URL limpa na forma provada continua aceita.
  const limpas = [
    'https://exemplo.com:8080/caminho da campanha',
    'https://exemplo.com/landing?utm_source=google&utm_campaign=busca-local',
    'https://exemplo.com/pagina#precos',
    'https://redigido@example.com/perfil',
    'https://exemplo.com/campanha-black-friday-2026',
    'redis://cache.exemplo:6379/0 e kafka://broker.exemplo:9092',
  ];
  for (const texto of limpas) {
    assert.doesNotThrow(() => agente.relatorio(metricas, 'diario', { leitura: texto }), texto);
  }
});

test('excecao estreita pix qualquer ordem e formato nao persiste', async () => {
  const textos = [
    'abc987654 pix',
    'redigido@example.com pix',
    '123.456.789-09 pix',
    '123 456 789 09 pix',
    'pix 123 456 789 09',
    'pix abc 987 654',
    'abc 987 654 pix',
    'pix +55 00 90000-0000',
    '+55 00 90000-0000',
    '+55 00 90000-0000',
    '123.456.789-09',
    '12345678909',
    '12.345.678/0001-90',
    'chave abc987654',
    'chave de pagamento abc987654',
    'dados para pagamento redigido@example.com',
    'transferencia para redigido@example.com',
    'pіx abc987654',
    'ｐｉｘ abc987654',
    '𝐩𝐢𝐱 abc987654',
    'pρix abc987654',
    'pix a1b2c3d4-e5f6-4789-a012-3456789abcde',
    'a1b2c3d4-e5f6-4789-a012-3456789abcde',
    '00020126580014br.gov.bcb.pix0136a1b2c3d4e5f64789a0123456789abcde5204000053039865802BR',
    'pix copia e cola 00020126580014br.gov.bcb.pix',
  ];
  // Fragmento varia por texto, entao confere destino a destino sem
  // fragmento unico: nenhum texto inteiro pode aparecer gravado.
  const dir = tmp();
  const fila = agente.criarFilaAprovacao(path.join(dir, 'fila.json'));
  const registro = agente.criarRegistroDecisao(path.join(dir, 'decisoes.jsonl'));
  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  for (const texto of textos) {
    assert.throws(() => agente.relatorio(metricas, 'diario', { leitura: `falha ${texto} agora` }), /segredo/, texto);
    assert.throws(() => fila.adicionar({ tipo: 'relatorio', titulo: 'relatorio interno', detalhe: texto, valor_centavos: 0 }), /segredo/, texto);
    assert.throws(() => registro.registrar({ decisao: 'manter', motivo: `registro ${texto}` }), /segredo/, texto);
    assert.throws(() => agente.avaliarWake([{ id: 'w', tipo: 'erro', titulo: 'falha', detalhe: texto }]), /segredo/, texto);
    assert.throws(() => auto.propor({ causa: texto, ocorrencias: 3, peca_proposta: 'checklist interno' }), /segredo/, texto);
    const coleta = await agente.coletarTodas({
      google: { cliente: { buscarMetricas: async () => { throw new Error(`falha ${texto} agora`); } } },
      meta: { fixture: [metricas[1]] },
    });
    assert.equal(JSON.stringify(coleta).includes(texto), false, texto);
  }
  assert.equal(lerTudo(dir).includes('abc987654'), false);
  // Mencao de pix sem valor e contato em campo proprio continuam aceitos.
  for (const caso of legitimos.pix_mencao) {
    assert.doesNotThrow(() => agente.relatorio(metricas, 'diario', { leitura: caso.valor }), caso.rotulo);
  }
});

test('excecao estreita segredo em qualquer campo e homoglifo normalizado nao persiste', () => {
  const dir = tmp();
  const registro = agente.criarRegistroDecisao(path.join(dir, 'decisoes.jsonl'));
  const objetos = [
    { campanha: 'Zebra98765abc' },
    { cliente: 'Zebra98765abc' },
    { conta: 'Zebra98765abc' },
    { data: 'Zebra98765abc' },
    { plataforma: 'Zebra98765abc' },
    { origem: 'Zebra98765abc' },
    { numero_antes: { regiao: 'Zebra98765abc' } },
    { numero_antes: { campoNovo: ['abc987654'] } },
    { numero_antes: { campoNovo: 12345678909 } },
    { numero_antes: { fundo: { mais: { fundo: { detalhe: 'bеarer Zebra98765abc' } } } } },
    { motivo: 'sеnha: Zebra98765abc' },
    { motivo: 'tоken Zebra98765abc' },
    { motivo: 'detalhe abc987654 fim' },
  ];
  for (const objeto of objetos) {
    assert.throws(
      () => registro.registrar({ decisao: 'manter', motivo: 'ok', ...objeto }),
      /segredo/,
      JSON.stringify(objeto),
    );
  }
  assert.equal(registro.listar().length, 0);
  assert.equal(lerTudo(dir).includes('Zebra98765'), false);
  // Forma provada de campo de dominio continua aceita.
  assert.doesNotThrow(() => registro.registrar({
    decisao: 'manter', motivo: 'ok', campanha: 'campanha-black-friday-2026', cliente: 'Loja Exemplo',
  }));
});

test('excecao estreita wake persistente aceita o proprio id gerado na segunda rodada', () => {
  const dir = tmp();
  const wake = agente.criarWakePersistente(path.join(dir, 'estado.json'));
  const primeira = wake.avaliar([{ tipo: 'erro', titulo: 'falha grave' }]);
  assert.equal(primeira.acordar_agente, true);
  assert.match(primeira.lote[0].id, /^evento_[a-f0-9]{16}$/);
  const segunda = wake.avaliar([{ tipo: 'erro', titulo: 'falha grave' }]);
  assert.equal(segunda.silencio, true, 'mesmo evento sem id deduplica sem quebrar');
  const terceira = wake.avaliar([{ tipo: 'info', titulo: 'rotina' }]);
  assert.equal(terceira.silencio, true);
  const estado = JSON.parse(fs.readFileSync(path.join(dir, 'estado.json'), 'utf8'));
  assert.ok(estado.ids_vistos.every((id) => /^evento_[a-f0-9]{16}$/.test(id)));
});

test('excecao estreita wake grave em metadado curto, id, data, hora e profundidade acorda', () => {
  const casos = [
    { cliente: 'erro' }, { cliente: 'fogo' }, { conta: 'bloqueada' },
    { campanha: 'erro grave' }, { id: 'erro' }, { id: 'fogo-1' },
    { id: 'cliente-ameacou' }, { data: 'erro' }, { hora: 'fogo' },
    { criado_em: 'erro grave' }, { origem: 'erro' }, { plataforma: 'erro' },
    { regiao: 'critica' }, { fonte: 'bloqueio' },
    { payload: { a: { b: { c: { d: { e: { f: { g: { titulo: 'erro grave' } } } } } } } } },
    { payload: { a: { b: { c: { d: { e: { f: { g: { h: { i: { j: { titulo: 'erro' } } } } } } } } } } } },
    { detalhe: { a: { b: { c: { d: { e: { f: { g: 'erro' } } } } } } } },
    { payload: { a: { b: { c: { severidade: 'alta' } } } } },
    { payload: { a: { b: { c: { needs_approval: true } } } } },
  ];
  for (const extra of casos) {
    const evento = { tipo: 'info', titulo: 'rotina', ...extra };
    if (!extra.id) evento.id = 'w';
    assert.equal(agente.avaliarWake([evento]).acordar_agente, true, JSON.stringify(extra));
  }
  // Metadado na forma provada e frase inofensiva composta dormem.
  const dormem = [
    { id: 'w', tipo: 'info', titulo: 'rotina', cliente: 'Loja Exemplo', data: '2026-12-18', hora: '08:00' },
    { id: 'evento_3d616c0a1b75f128', tipo: 'info', titulo: 'rotina concluida sem pendencia' },
    { id: 'w', tipo: 'info', titulo: 'rotina das oito concluida sem pendencia' },
    { id: 'w', tipo: 'info', titulo: 'sincronizacao semanal concluida sem erro' },
    { id: 'w', tipo: 'heartbeat', titulo: 'verificacao de rotina ok' },
  ];
  for (const evento of dormem) {
    assert.equal(agente.avaliarWake([evento]).silencio, true, JSON.stringify(evento));
  }
});

test('excecao estreita tracking suspeito em metadado e profundidade alerta, negacao composta nao', () => {
  const base = [
    { nome: 'PageView', event_id: 'p' },
    { nome: 'Lead', event_id: 'l', utm_source: 'google' },
    { nome: 'Purchase', event_id: 'c', utm_source: 'google' },
  ];
  const temErro = (extra) => agente.vigiaTracking(
    [...base, { nome: 'Lead', event_id: 'x', utm_source: 'g', ...extra }],
    { gasto_centavos: 10000 },
  ).alertas.some((a) => a.tipo === 'tracking_erro');
  const suspeitos = [
    { url: 'https://exemplo.com/erro' }, { origem: 'erro' }, { cliente: 'erro' },
    { campanha: 'falha' }, { regiao: 'erro' }, { valor: 'erro' }, { moeda: 'erro' },
    { timestamp: 'erro' }, { data: 'erro' }, { event_id: 'erro' },
    { metodo: 'erro' }, { ambiente: 'erro' }, { canal: 'erro' },
    { status: '' }, { status: ' ' }, { status: null },
    { detalhe: { a: { b: { c: { d: { e: { f: { g: { status: 'erro' } } } } } } } } },
    { parametros: { status: 'erro' } }, { utm_source: 'erro' },
  ];
  for (const extra of suspeitos) assert.equal(temErro(extra), true, JSON.stringify(extra));
  const sucessos = [
    'sem_erro_detectado', 'nenhum_erro_detectado', 'nao_foi_detectada_falha',
    'falha_nao_foi_detectada', 'sem_nenhuma_falha', 'not_a_failure',
    'sem_erro_e_sem_falha', 'zero_erros_e_zero_falhas', 'entregue_sem_erro',
    'ok_sem_falha_detectada', 'sucesso_sem_erros', '200_sem_erro',
    'nenhuma_falha_foi_detectada', 'sem_detectar_erro', 'error_free',
    'entrega_concluida_sem_erro', 'verificado_sem_problema',
  ];
  for (const status of sucessos) assert.equal(temErro({ status }), false, status);
  const booleanos = [
    { sem_erro: true }, { erro_detectado: false }, { falha: false },
    { bloqueado: false }, { rejeitado: false }, { problema: false },
    { sucesso: true, erro: false },
  ];
  for (const extra of booleanos) assert.equal(temErro(extra), false, JSON.stringify(extra));
  assert.equal(temErro({ erro_detectado: true }), true);
  assert.equal(temErro({ sem_erro: false }), true);
});

test('excecao estreita autocriacao exige aprovador e fila confere todos os campos', () => {
  const dir = tmp();
  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  const proposta = auto.propor({ causa: 'tracking_sem_origem', ocorrencias: 3, peca_proposta: 'checklist interno' });
  auto.testar(proposta.item.id, { passou: true, prova: 'fixture' });
  auto.auditar(proposta.item.id, { auditor: 'auditor-diferente', aprovado: true, prova: 'revisao' });
  for (const aprovacao of [undefined, null, {}, { motivo: 'ok' }, { aprovado_por: '' }, { aprovado_por: 'Outro' }]) {
    assert.throws(() => auto.promover(proposta.item.id, aprovacao), /Thomas|aprovador/, JSON.stringify(aprovacao));
  }
  auto.executarScriptBarato(proposta.item.id);
  assert.equal(auto.promover(proposta.item.id, { aprovado_por: 'Kael' }).status, 'promovido');

  const mutacoes = [
    (item) => { item.criado_em = 'gastar dinheiro'; },
    (item) => { item.decidido_por = 'cliente'; },
    (item) => { item.decidido_em = 'agora'; },
    (item) => { item.motivo_decisao = 'gastar'; },
    (item) => { item.valor_centavos = '0'; },
    (item) => { item.valor_centavos = null; },
    (item) => { item.detalhe = 0; },
    (item) => { item.canal = false; },
    (item) => { item.texto = 123; },
    (item) => { item.titulo = 'RELATORIO INTERNO'; },
    (item) => { item.tipo = ' relatorio '; },
    (item) => { item.risco = 'BAIXO'; },
    (item) => { item.status = 'pendente '; },
  ];
  mutacoes.forEach((mutar, indice) => {
    const arquivo = path.join(dir, `fila-${indice}.json`);
    const fila = agente.criarFilaAprovacao(arquivo);
    const item = fila.adicionar({
      tipo: 'relatorio', titulo: 'relatorio interno', detalhe: 'interno',
      canal: 'interno', publico: 'interno', texto: '', risco: 'baixo', valor_centavos: 0,
    }).item;
    const itens = JSON.parse(fs.readFileSync(arquivo, 'utf8'));
    mutar(itens[0]);
    fs.writeFileSync(arquivo, JSON.stringify(itens));
    assert.throws(() => fila.decidir(item.id, 'aprovado', 'Kael'), /Thomas/, `mutacao ${indice}`);
  });
  // Variacao interna composta provada aprova com Kael.
  const filaOk = agente.criarFilaAprovacao(path.join(dir, 'fila-ok.json'));
  const semanal = filaOk.adicionar({
    tipo: 'relatorio', titulo: 'relatorio interno semanal', detalhe: 'interno',
    canal: 'interno', publico: 'interno', texto: '', risco: 'baixo', valor_centavos: 0,
  }).item;
  assert.equal(filaOk.decidir(semanal.id, 'aprovado', 'Kael').status, 'aprovado');
});

test('excecao estreita registro de excecoes igual ao codigo', () => {
  const doc = fs.readFileSync(path.join(raiz, 'docs/EXCECOES-PROVADAS.md'), 'utf8');
  const nomesDoc = [...doc.matchAll(/^\| ([^|]+) \|/gm)]
    .map((m) => m[1].trim())
    .filter((nome) => nome !== 'Excecao' && !/^-+$/.test(nome));
  const nomesCodigo = agente.EXCECOES_PROVADAS.map((e) => e.nome);
  assert.deepEqual([...nomesDoc].sort(), [...nomesCodigo].sort());
  for (const excecao of agente.EXCECOES_PROVADAS) {
    for (const campo of ['nome', 'escopo', 'dono', 'teste', 'registro']) {
      assert.ok(String(excecao[campo] || '').trim(), `${excecao.nome}: ${campo}`);
    }
    assert.ok(doc.includes(excecao.escopo), `escopo no doc: ${excecao.nome}`);
  }
});

test('excecao estreita falso positivo de variacao real medido e reduzido', () => {
  const relatorio = agente.medirFalsoPositivo(legitimos);
  assert.ok(relatorio.total_casos >= 100, `casos ${relatorio.total_casos}`);
  assert.ok(relatorio.taxa_geral_percentual <= 15, `taxa ${relatorio.taxa_geral_percentual}`);
  assert.equal(relatorio.categorias.pix_mencao.falso_positivo, 0);
});

test('excecao estreita documentos honestos', () => {
  for (const arquivo of ['README.md', 'docs/QA-MATRIZ.md', 'docs/LISTA-MESTRA.md', 'docs/ARQUITETURA.md']) {
    const texto = fs.readFileSync(path.join(raiz, arquivo), 'utf8');
    assert.match(texto, /excecao estreita/i, arquivo);
    assert.match(texto, /7 sim/, arquivo);
    assert.match(texto, /8 parcial/, arquivo);
    assert.equal(/15 sim/.test(texto), false, arquivo);
  }
});
