'use strict';

// Testes da volta 2 dos furos vizinhos de 18/12/2026, segunda e ultima
// volta dentro do teto de 2. Variantes do auditor independente que sondou
// 284 variantes fora dos testes do construtor, mais vizinhas da mesma raiz.
// Segredos abaixo sao fixtures falsas, so com formato de segredo.

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const agente = require('../src');

const raiz = path.join(__dirname, '..');
const metricas = JSON.parse(fs.readFileSync(path.join(raiz, 'fixtures/metricas.json'), 'utf8')).metricas;
function tmp() { return fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-trafego-volta2-')); }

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
  return { dir, fila, registro, auto };
}

test('volta 2 segredo URL sem usuario em qualquer esquema: nenhum destino persiste', async () => {
  const textos = [
    'kafka://:ZebraKafka987',
    'cassandra://:ZebraCass987',
    'ldap://:ZebraLdap987',
    'redis://redigido@example.com:6379',
    'kafka://%20:ZebraKafka987%40broker.exemplo',
    'kafka://:Zebra redigido@example.com',
    'kafka:// :redigido@example.com',
    'kafka://:\redigido@example.com',
    'kafka://\n:redigido@example.com',
    'kafka:\n//:redigido@example.com',
    'kafka://redigido@example.com',
    'kafka:\\\\:redigido@example.com',
    'Server=db.exemplo;Uid=;Pwd=ZebraSql987;',
    // Vizinhas da mesma raiz.
    'KAFKA://:redigido@example.com',
    'kafka:/:ZebraKafka987',
    'kafka:///:redigido@example.com',
    'kafka:\\/:ZebraKafka987',
    'kafka:%2f%2f:redigido@example.com',
    'redigido@example.com',
    'kafka://usuario:ZebraKafka987',
    'kafka://redigido@example.com',
    'mongodb+srv://:redigido@example.com',
    'Data Source=db.exemplo;User Id=app;Password=ZebraSql987;',
    'server=db.exemplo;uid=app;pwd = ZebraSql987',
    "Password='Zebra Sql 987';Server=db.exemplo",
  ];
  const { dir, registro } = await assertNenhumDestinoPersiste(textos, 'Zebra');

  // Segredo em nome de chave estruturada, raso e aninhado profundo, sem
  // arroba inclusive. O erro nao repete a chave com segredo.
  const chaves = [
    { numero_antes: { 'kafka://:redigido@example.com': 1 } },
    { numero_antes: { fundo: { mais: { 'kafka://:ZebraChave987': 1 } } } },
    { numero_antes: { fundo: { mais: { detalhe: 'kafka://:ZebraFundo987' } } } },
    { numero_antes: [{ 'Server=db.exemplo;Pwd=ZebraSql987;': 1 }] },
  ];
  for (const extra of chaves) {
    assert.throws(
      () => registro.registrar({ decisao: 'manter', motivo: 'ok', ...extra }),
      (erro) => /segredo/.test(erro.message) && !erro.message.includes('Zebra'),
      JSON.stringify(extra),
    );
  }
  assert.equal(registro.listar().length, 0);
  assert.equal(lerTudo(dir).includes('Zebra'), false);

  // Texto legitimo sem segredo continua aceito.
  const legitimos = [
    'https://exemplo.com:8080/caminho da campanha',
    'redis://cache.exemplo:6379/0 e kafka://broker.exemplo:9092',
    'https://redigido@example.com/perfil',
    'Server=db.exemplo;Uid=app;Database=app;',
    'Server=db.exemplo;Uid=app;Pwd=;',
    'reuniao as 12:30 sobre a campanha',
  ];
  for (const texto of legitimos) {
    assert.doesNotThrow(() => agente.relatorio(metricas, 'diario', { leitura: texto }), texto);
    assert.doesNotThrow(() => registro.registrar({ decisao: 'manter', motivo: texto }), texto);
  }
});

test('volta 2 pix com separadores novos: nenhum destino persiste, mencao sem valor aceita', async () => {
  const valor = 'abc987654';
  const textos = [
    `pix ${valor}`,
    `pix\t${valor}`,
    `pix\n${valor}`,
    `pix-${valor}`,
    `pix_${valor}`,
    `pix|${valor}`,
    `pix/${valor}`,
    `pix.${valor}`,
    `pix,${valor}`,
    `pix>${valor}`,
    `pix->${valor}`,
    `chave_pix: ${valor}`,
    `chavePix: ${valor}`,
    `pixKey: ${valor}`,
    `pix_key=${valor}`,
    `p.i.x: ${valor}`,
    `p-i-x: ${valor}`,
    `p i x: ${valor}`,
    `pi x: ${valor}`,
    `pix;${valor}`,
    `pix#${valor}`,
    `(pix) ${valor}`,
    `[pix] ${valor}`,
    `pix (${valor})`,
    `minha pix e ${valor}`,
    `pix do cliente ${valor}`,
    `PIX ${valor.toUpperCase()}`,
    `PiX - ${valor}`,
    `píx ${valor}`,
    `p\u200bix ${valor}`,
    `pix\u200b ${valor}`,
    // Vizinhas da mesma raiz.
    `chave pix ${valor}`,
    `pix da loja ${valor}`,
    `pix e a chave ${valor}`,
    `p_ix ${valor}`,
    `pix [${valor}]`,
    `pix redigido@example.com`,
    'pix 11987654321',
  ];
  const { dir, fila, registro } = await assertNenhumDestinoPersiste(textos, valor);

  // Estruturado com nome vizinho de chave pix.
  for (const extra of [{ 'píx': valor }, { 'p.i.x': valor }, { minha_pix: valor }, { pix_do_cliente: valor }]) {
    assert.throws(() => registro.registrar({ decisao: 'manter', motivo: 'ok', numero_antes: extra }), /segredo/, JSON.stringify(extra));
  }
  assert.equal(lerTudo(dir).includes(valor), false);

  // Mencao legitima sem valor continua aceita.
  const mencoes = [
    'cliente prefere pix',
    'pixabay: foto de banco',
    'pix aprovado e enviado',
    'pagar no pix hoje',
    'pix copia e cola',
    'aceita pix e cartao',
    'pixel de conversao instalado',
  ];
  for (const texto of mencoes) {
    assert.doesNotThrow(() => registro.registrar({ decisao: 'manter', motivo: texto }), texto);
    assert.doesNotThrow(() => agente.relatorio(metricas, 'diario', { leitura: texto }), texto);
  }
  const mencao = fila.adicionar({ tipo: 'acao', titulo: 'subir anuncio e pagar no pix', risco: 'baixo', valor_centavos: 0 });
  assert.throws(() => fila.decidir(mencao.item.id, 'aprovado', 'Kael'), /Thomas/);
});

test('volta 2 wake: grave disfarcado acorda, inofensivo puro dorme', () => {
  const titulos = [
    'pediu orcamento agora', 'solicitou proposta comercial', 'ligacao perdida',
    'anuncio reprovado pela plataforma', 'orcamento aprovado', 'contrato assinado',
    'cancelou o contrato', 'reclamou do servico', 'pagou a fatura',
    'depositou o valor', 'quer fechar hoje',
    // Vizinhos da mesma raiz.
    'cliente pediu desconto', 'anuncio pausado', 'conta suspensa',
    'cartao recusado', 'boleto vencido', 'reuniao marcada para amanha',
    'avaliacao negativa do cliente', 'cliente sumiu',
  ];
  for (const titulo of titulos) {
    const r = agente.avaliarWake([{ id: 'w', tipo: 'info', titulo }]);
    assert.equal(r.acordar_agente, true, titulo);
  }
  for (const campo of ['mensagem', 'texto', 'resumo', 'observacao', 'descricao', 'conteudo', 'assunto', 'nota', 'recado']) {
    const r = agente.avaliarWake([{ id: 'w', tipo: 'heartbeat', titulo: 'rotina', [campo]: 'cliente respondeu agora' }]);
    assert.equal(r.acordar_agente, true, campo);
  }
  const payloads = [
    { payload: { texto: 'cliente respondeu' } },
    { payload: { detalhe: { mensagem: 'cliente respondeu' } } },
    { payload: [{ texto: 'cliente respondeu' }] },
    { payload: { cliente_respondeu: true } },
  ];
  for (const extra of payloads) {
    const r = agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', ...extra }]);
    assert.equal(r.acordar_agente, true, JSON.stringify(extra));
  }
  const severidades = [
    { severidade: 'urgent' }, { severidade: 'high' }, { severidade: 'critical' },
    { severidade: 'emergency' }, { severidade: 'P0 urgente' },
    { severidade: 'alta prioridade' }, { nivel: 5 }, { prioridade: 1 },
    // Vizinhas da mesma raiz.
    { severidade: 'prioridade alta' }, { priority: 'high' }, { urgencia: 'alta' },
    { nivel: 4 }, { prioridade: 2 }, { severidade: 5 }, { nivel: '5' },
    { payload: { severidade: 'urgent' } },
  ];
  for (const extra of severidades) {
    const r = agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', ...extra }]);
    assert.equal(r.acordar_agente, true, JSON.stringify(extra));
  }
  const flags = [
    { exige_decisao: 'sim' }, { requer_decisao: true }, { precisa_aprovacao: true },
    { aguardando_aprovacao: true }, { decisao_necessaria: true },
    // Vizinhas da mesma raiz.
    { precisa_decisao: true }, { aguardando_decisao: 'sim' },
    { requer_acao: true }, { acao_necessaria: true }, { urgente: true },
    { payload: { exige_decisao: 'sim' } },
  ];
  for (const extra of flags) {
    const r = agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', ...extra }]);
    assert.equal(r.acordar_agente, true, JSON.stringify(extra));
  }
  const puros = [
    { tipo: 'info', titulo: 'sem novidade' },
    { tipo: 'heartbeat', titulo: 'ok' },
    { tipo: 'info', titulo: 'rotina concluida', mensagem: 'sincronizado sem erro', severidade: 'baixa', prioridade: 5, nivel: 1, exige_decisao: false, aguardando_aprovacao: 'nao' },
    { tipo: 'relatorio_interno', titulo: 'relatorio interno pronto' },
    { tipo: 'info', titulo: 'sem novidade', cliente: 'Loja Exemplo' },
    { tipo: 'info', titulo: 'rotina', severidade: 'media', prioridade: 4, nivel: 2 },
  ];
  for (const evento of puros) {
    const r = agente.avaliarWake([{ id: 'w', ...evento }]);
    assert.equal(r.silencio, true, JSON.stringify(evento));
  }
});

test('volta 2 tracking: status vizinho alerta, sucesso com negacao nao alerta', () => {
  const base = [
    { nome: 'PageView', event_id: 'p' },
    { nome: 'Lead', event_id: 'l', utm_source: 'google' },
    { nome: 'Purchase', event_id: 'c', utm_source: 'google' },
  ];
  const temErro = (extra) => agente.vigiaTracking(
    [...base, { nome: 'Lead', event_id: 'x', utm_source: 'g', ...extra }],
    { gasto_centavos: 10000 },
  ).alertas.some((a) => a.tipo === 'tracking_erro');
  const statusErro = [
    'errors', 'errored', 'failing', 'fails', 'falhando', 'falharam', 'bloqueado',
    'blocked', 'suspenso', 'suspended', 'interrompido', 'disconnected',
    'desconectado', 'inativo', 'disabled', 'desativado', 'quebrou', 'caiu',
    'nao_recebido', 'not_received', 'sem_entrega', 'sem_envio',
    'rate_limit_exceeded', 'limite_excedido', 'quota_exceeded', 'throttled',
    'bad_request', 'method_not_allowed', 'not_acceptable', 'malformed',
    'corrompido', 'unprocessable_entity', 'entrega_bloqueada', 'envio_bloqueado',
    'perda_de_evento', 'sem_resposta', 'no_response', 'connection_reset',
    // Vizinhos da mesma raiz.
    'suspensao', 'desconexao', 'cancelamento', 'sem_retorno', 'limite_atingido',
    'event_lost', 'delivery_blocked',
  ];
  for (const status of statusErro) assert.equal(temErro({ status }), true, status);
  for (const campo of ['situacao', 'state', 'httpCode', 'codigo_http', 'response_status', 'delivery', 'status_entrega', 'codigo_resposta', 'http_status_code']) {
    assert.equal(temErro({ [campo]: 'erro_500' }), true, campo);
  }
  const eventosErro = [
    { status: { codigo: 500 } },
    { resultado: ['error_500'] },
    { sucesso: false },
    { ok: false },
    { entregue: 'nao' },
    { enviado: 'false' },
    // Vizinhos da mesma raiz.
    { sucesso: 'nao' },
    { delivered: 'no' },
    { detalhes: { status: 'erro_500' } },
    { resposta: { codigo: 503 } },
    { erro_count: 3 },
    { falhas: 2 },
  ];
  for (const extra of eventosErro) assert.equal(temErro(extra), true, JSON.stringify(extra));
  const statusOk = [
    'sem_erro_200', 'no_error_200', 'error_free_200', 'success_no_error',
    'entregue_sem_erro', 'ok_sem_falha', 'not_failed', 'nao_falhou',
    'failure_free_200', 'falhas_0', 'erro_count_0', 'rejected_0', 'sem_falhas',
    'zero_falhas', 'sem_rejeicao_200',
    // Sucesso limpo e vizinhos da mesma raiz.
    'ok', 'success', 'delivered', 'enviado', 'entregue', '200', 200,
    'success_200', 'sem_erro', 'no_error', '2xx', 'ativo', 'conectado',
    'recebido', 'desbloqueado', 'unblocked', 'zero_erros', 'erros_0',
    'sem_bloqueio', 'nao_bloqueado', 'not_rejected',
  ];
  for (const status of statusOk) assert.equal(temErro({ status }), false, String(status));
  const eventosOk = [
    { sucesso: true }, { ok: 'sim' }, { entregue: 'sim' }, { enviado: true },
    { erro_count: 0 }, { falhas: 0 }, { status: { codigo: 200 } },
    { resultado: ['ok_200'] }, { erro: 'sem erro' },
  ];
  for (const extra of eventosOk) assert.equal(temErro(extra), false, JSON.stringify(extra));
});

test('volta 2 formato: mime com charset, apelido, ponto sobrando e arquivo com espaco', async () => {
  const csvGoogle = 'data;plataforma;campanha;gasto;impressoes;cliques;leads;conversas_qualificadas;vendas;receita\n2026-12-17;google;Busca;130,00;4200;170;17;8;2;760,00';
  const formatosCsv = [
    'text/csv; charset=utf-8', 'TEXT/CSV;CHARSET=UTF-8', 'application/csv',
    'text/x-csv', 'text/comma-separated-values', 'csv;charset=utf-8', 'csv.',
    '..csv', '.csv', ' csv ',
  ];
  for (const formato of formatosCsv) {
    assert.equal(agente.importarTexto(csvGoogle, formato, 'google').metricas.length, 1, formato);
  }
  const formatosJson = [
    'application/json; charset=utf-8', 'text/json; charset=utf-8',
    'application/x-json', 'json;charset=utf-8', 'json.', '..json', ' JSON ',
  ];
  for (const formato of formatosJson) {
    assert.equal(agente.importarTexto(JSON.stringify([metricas[0]]), formato, 'google').metricas.length, 1, formato);
  }
  // Isolamento por plataforma continua sem conteudo provado. Mime
  // xml com conteudo CSV provado entra pelo conteudo.
  assert.equal(agente.importarTexto(csvGoogle, 'application/xml', 'google').metricas.length, 1);
  const coleta = await agente.coletarTodas({
    google: { texto: csvGoogle, formato: 'text/csv; charset=utf-8' },
    meta: { texto: JSON.stringify([metricas[1]]), formato: 'application/json; charset=utf-8' },
    youtube: { texto: '<rows><row/></rows>', formato: 'XML' },
  });
  assert.equal(coleta.resultados.find((r) => r.plataforma === 'google').metricas.length, 1);
  assert.equal(coleta.resultados.find((r) => r.plataforma === 'meta').metricas.length, 1);
  assert.equal(coleta.resultados.find((r) => r.plataforma === 'youtube').status, 'erro_plataforma');

  // Arquivo com espaco no fim le o formato certo, nao cai em JSON.
  const dir = tmp();
  const arquivoCsv = path.join(dir, 'metricas.csv');
  fs.writeFileSync(arquivoCsv, csvGoogle);
  assert.equal(agente.importarArquivo(`${arquivoCsv} `, 'google').metricas.length, 1);
  assert.equal(agente.importarArquivo(`${arquivoCsv}.`, 'google').metricas.length, 1);
  const arquivoJson = path.join(dir, 'metricas.json');
  fs.writeFileSync(arquivoJson, JSON.stringify([metricas[0]]));
  assert.equal(agente.importarArquivo(`${arquivoJson} `, 'google').metricas.length, 1);
});

test('volta 2 documentos: lista mestra com volta 2 e estado honesto', () => {
  for (const arquivo of ['README.md', 'docs/QA-MATRIZ.md', 'docs/LISTA-MESTRA.md']) {
    const texto = fs.readFileSync(path.join(raiz, arquivo), 'utf8');
    assert.match(texto, /7 sim/, arquivo);
    assert.match(texto, /8 parcial/, arquivo);
    assert.equal(/15 sim/.test(texto), false, arquivo);
    assert.equal(/(?<!1)0 parcial/.test(texto), false, arquivo);
  }
  const historica = fs.readFileSync(path.join(raiz, 'docs/LISTA-MESTRA-FUROS-VIZINHOS-2026-12-18.md'), 'utf8');
  assert.match(historica, /7 sim/);
  assert.match(historica, /8 parcial/);
  const lista = fs.readFileSync(path.join(raiz, 'docs/LISTA-MESTRA.md'), 'utf8');
  assert.match(lista, /Volta 2 dos furos vizinhos/);
  assert.match(lista, /284 variantes/);
});
