'use strict';

// Testes adversariais dos furos vizinhos de 18/12/2026.
// Lista congelada em docs/LISTA-MESTRA-FUROS-VIZINHOS-2026-12-18.md.
// Segredos abaixo sao fixtures falsas, so com formato de segredo.

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const agente = require('../src');

const raiz = path.join(__dirname, '..');
const metricas = JSON.parse(fs.readFileSync(path.join(raiz, 'fixtures/metricas.json'), 'utf8')).metricas;
function tmp() { return fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-trafego-furos-')); }

function lerTudo(dir) {
  if (!fs.existsSync(dir)) return '';
  return fs.readdirSync(dir, { withFileTypes: true }).map((entrada) => {
    const alvo = path.join(dir, entrada.name);
    return entrada.isDirectory() ? lerTudo(alvo) : fs.readFileSync(alvo, 'utf8');
  }).join('\n');
}

const URLS_SEM_USUARIO = [
  'redis://:redigido@example.com:6379/0',
  'rediss://:redigido@example.com:6380',
  'amqp://:redigido@example.com:5672/vhost',
  'amqps://:redigido@example.com',
  'mongodb://:redigido@example.com:27017/app',
  'mongodb+srv://:redigido@example.com/app',
  'postgres://:redigido@example.com:5432/app',
  'postgresql://:redigido@example.com:5432/app',
  'mysql://:redigido@example.com:3306/app',
  'REDIS://:redigido@example.com:6379',
  'redis://:redigido@example.com:6379',
  'redis://:redigido@example.com',
];
const FRAGMENTOS_SENHA = [
  'SenhaForte123', 'S3nh%40Forte', 'senha-amqp_123', 'senha%2Fcom%40arroba',
  'senhaMongo123', 'senhaPg123', 'senhaMy123', 'SenhaMaiuscula123',
  'p%40ss%3Aword', 'senha.com_pontos',
];

test('furos vizinhos segredo URL sem usuario: nenhum destino persiste', async () => {
  const dir = tmp();
  const fila = agente.criarFilaAprovacao(path.join(dir, 'fila.json'));
  const registro = agente.criarRegistroDecisao(path.join(dir, 'decisoes.jsonl'));
  for (const url of URLS_SEM_USUARIO) {
    assert.throws(() => agente.relatorio(metricas, 'diario', { leitura: `falha em ${url} agora` }), /segredo/, url);
    assert.throws(() => agente.relatorios(metricas, { contexto: { conexao: url } }), /segredo/, url);
    assert.throws(() => fila.adicionar({ tipo: 'relatorio', titulo: 'relatorio interno', detalhe: url, valor_centavos: 0 }), /segredo/, url);
    assert.throws(() => fila.adicionar({ tipo: 'relatorio', titulo: 'relatorio interno', detalhe: { conexao: { url } }, valor_centavos: 0 }), /segredo/, url);
    assert.throws(() => registro.registrar({ decisao: 'manter', motivo: `conexao ${url}` }), /segredo/, url);
    assert.throws(() => registro.registrar({ decisao: 'manter', motivo: 'ok', numero_antes: { conexao: url } }), /segredo/, url);
    assert.throws(() => registro.registrar({ decisao: 'manter', motivo: 'ok', dono: url }), /segredo/, url);
    assert.throws(() => agente.avaliarWake([{ id: 'w1', tipo: 'erro', titulo: 'falha', detalhe: url }]), /segredo/, url);
    assert.throws(() => agente.avaliarWake([{ id: 'w2', tipo: 'erro', detalhe: { conexao: url } }]), /segredo/, url);
  }
  assert.equal(fila.listar().length, 0);
  assert.equal(registro.listar().length, 0);

  // Erro do coletor sai redigido e isolado, sem derrubar a outra plataforma.
  for (const url of URLS_SEM_USUARIO) {
    const coleta = await agente.coletarTodas({
      google: { cliente: { buscarMetricas: async () => { throw new Error(`falha ao conectar em ${url} agora`); } } },
      meta: { fixture: [metricas[1]] },
    });
    assert.equal(coleta.resultados.find((r) => r.plataforma === 'google').status, 'erro_plataforma', url);
    assert.equal(coleta.resultados.find((r) => r.plataforma === 'meta').metricas.length, 1, url);
    const saida = JSON.stringify(coleta);
    for (const fragmento of FRAGMENTOS_SENHA) assert.equal(saida.includes(fragmento), false, fragmento);
  }

  // Wake persistente nao grava o segredo no estado.
  const wake = agente.criarWakePersistente(path.join(dir, 'wake.json'));
  assert.throws(() => wake.avaliar([{ id: 'w3', tipo: 'erro', detalhe: URLS_SEM_USUARIO[0] }]), /segredo/);
  assert.equal(lerTudo(dir).includes('SenhaForte123'), false);

  // Fila: motivo da decisao tambem nao persiste segredo.
  const seguro = fila.adicionar({ tipo: 'relatorio', titulo: 'relatorio interno', risco: 'baixo', valor_centavos: 0 });
  assert.throws(() => fila.decidir(seguro.item.id, 'aprovado', 'Thomas', URLS_SEM_USUARIO[0]), /segredo/);
  assert.equal(fila.listar()[0].status, 'pendente');

  // Autocriacao: propor, testar, auditar, atualizar e promover recusam.
  const autoDir = path.join(dir, 'auto');
  const auto = agente.criarAutocriacao(autoDir);
  for (const url of URLS_SEM_USUARIO) {
    assert.throws(() => auto.propor({ causa: url, ocorrencias: 3, peca_proposta: 'checklist interno' }), /segredo/, url);
    assert.throws(() => auto.propor({ causa: 'tracking_sem_origem', ocorrencias: 3, peca_proposta: 'checklist interno', antes: { conexao: url } }), /segredo/, url);
  }
  const proposta = auto.propor({ causa: 'tracking_sem_origem', ocorrencias: 3, peca_proposta: 'checklist interno' });
  assert.throws(() => auto.testar(proposta.item.id, { passou: true, prova: URLS_SEM_USUARIO[0] }), /segredo/);
  auto.testar(proposta.item.id, { passou: true, prova: 'fixture' });
  assert.throws(() => auto.auditar(proposta.item.id, { auditor: 'auditor-diferente', aprovado: true, prova: URLS_SEM_USUARIO[4] }), /segredo/);
  auto.auditar(proposta.item.id, { auditor: 'auditor-diferente', aprovado: true });
  assert.throws(() => auto.atualizar(proposta.item.id, { depois: { conexao: URLS_SEM_USUARIO[6] } }), /segredo/);
  assert.throws(() => auto.promover(proposta.item.id, { aprovado_por: 'Kael', motivo: URLS_SEM_USUARIO[8] }), /segredo/);
  const gravado = lerTudo(dir);
  for (const fragmento of FRAGMENTOS_SENHA) assert.equal(gravado.includes(fragmento), false, fragmento);
});

test('furos vizinhos pix sozinho: texto livre e estruturado nao persistem', async () => {
  const dir = tmp();
  const registro = agente.criarRegistroDecisao(path.join(dir, 'decisoes.jsonl'));
  const fila = agente.criarFilaAprovacao(path.join(dir, 'fila.json'));
  const textos = [
    'pix: abc123456', 'PIX: abc123456', 'Pix : abc123456', 'pix:abc123456',
    'pix :abc123456', ' pix:  abc123456 ', 'pIx\t:\tabc123456',
    'pix = abc123456', 'PIX=abc123456', 'pix:', 'PIX :', 'pagamento pix: redigido@example.com',
  ];
  for (const texto of textos) {
    assert.throws(() => registro.registrar({ decisao: 'manter', motivo: texto }), /segredo/, texto);
    assert.throws(() => fila.adicionar({ tipo: 'relatorio', titulo: 'relatorio interno', detalhe: texto, valor_centavos: 0 }), /segredo/, texto);
    assert.throws(() => agente.relatorio(metricas, 'diario', { leitura: texto }), /segredo/, texto);
    assert.throws(() => agente.avaliarWake([{ id: 'wp', tipo: 'erro', detalhe: texto }]), /segredo/, texto);
  }
  const estruturados = [
    { pix: 'abc123456' }, { PIX: 'abc123456' }, { ' pix ': 'abc123456' },
    { dados: { pix: 'abc123456' } }, { pix_chave: 'abc123456' }, { chavePix: 'abc123456' },
  ];
  for (const extra of estruturados) {
    assert.throws(() => registro.registrar({ decisao: 'manter', motivo: 'ok', numero_antes: extra }), /segredo/, JSON.stringify(extra));
  }
  assert.equal(registro.listar().length, 0);
  assert.equal(fila.listar().length, 0);
  assert.equal(lerTudo(dir).includes('abc123456'), false);
  // Mencao a pix sem dois pontos nem valor nao e segredo, mas segue sensivel para aprovacao.
  const mencao = fila.adicionar({ tipo: 'acao', titulo: 'subir anuncio e pagar no pix', risco: 'baixo', valor_centavos: 0 });
  assert.throws(() => fila.decidir(mencao.item.id, 'aprovado', 'Kael'), /Thomas/);
  // Erro do coletor com pix sai redigido.
  const coleta = await agente.coletarTodas({
    google: { cliente: { buscarMetricas: async () => { throw new Error('falha pix: abc123456 no cliente'); } } },
    meta: { fixture: [metricas[1]] },
  });
  assert.equal(JSON.stringify(coleta).includes('abc123456'), false);
  assert.equal(coleta.resultados.find((r) => r.plataforma === 'meta').metricas.length, 1);
});

test('furos vizinhos tracking: status composto e numerico em texto alerta', () => {
  const base = [
    { nome: 'PageView', event_id: 'p' },
    { nome: 'Lead', event_id: 'l', utm_source: 'google' },
    { nome: 'Purchase', event_id: 'c', utm_source: 'google' },
  ];
  const statusErro = [
    'error_500', 'failed_to_send', 'erro_http', '500', '503', ' 429 ',
    'ERROR_500', 'error-500', 'http_error', 'http_500', 'status_500',
    'HTTP 500', 'failed-to-send', 'failure_to_deliver', 'erro_503',
    'falha_envio', 'falha_na_entrega', 'rejeitado_pela_api', 'invalid_event',
    'dropped_event', 'delivery_failed', 'send_failed', 'not_sent',
    'nao_enviado', 'undelivered', 'timeout', 'timed_out', 'error500',
    'erro500', '5xx', '4xx', 'rejected_by_platform', 'indisponivel',
    'erro_de_envio', 'falha_de_entrega', 'http_status_500', 'codigo_500',
    'bad_gateway', 'not_found', 'forbidden', 'unauthorized', 'rate_limited',
    'service_unavailable', 'gateway_timeout', 'internal_server_error', '404',
  ];
  for (const status of statusErro) {
    const r = agente.vigiaTracking([...base, { nome: 'Lead', event_id: 'x', utm_source: 'g', status }], { gasto_centavos: 10000 });
    assert.equal(r.ok, false, status);
    assert.ok(r.alertas.some((a) => a.tipo === 'tracking_erro'), status);
    assert.ok(r.alertas.some((a) => a.tipo === 'tracking_quebrado_com_gasto'), status);
  }
  for (const campo of ['estado', 'http_status', 'status_code', 'resultado']) {
    const r = agente.vigiaTracking([...base, { nome: 'Lead', event_id: 'y', utm_source: 'g', [campo]: '500' }]);
    assert.ok(r.alertas.some((a) => a.tipo === 'tracking_erro'), campo);
  }
  const statusOk = ['ok', 'success', 'delivered', 'enviado', 'entregue', '200', 200, '201', 'success_200', 'sem_erro', 'no_error', '2xx'];
  for (const status of statusOk) {
    const r = agente.vigiaTracking([...base, { nome: 'Lead', event_id: 'z', utm_source: 'g', status }]);
    assert.equal(r.alertas.filter((a) => a.tipo === 'tracking_erro').length, 0, String(status));
  }
});

test('furos vizinhos wake: config estreita nao silencia evento grave de cliente', () => {
  const configs = [
    { tipos_importantes: ['dinheiro'] },
    { tipos_importantes: [] },
    { tipos_importantes: ['info'] },
    { tipos_importantes: ['heartbeat'] },
    { tipos_importantes: ['dinheiro', 'prazo'] },
  ];
  const graves = [
    'cliente_respondeu', 'cliente_respondendo', 'lead_respondeu',
    'cliente_quente', 'resposta_do_cliente', 'mensagem_cliente',
    'venda_realizada', 'cobranca_vencida', 'conta_bloqueada', 'lead_quente',
  ];
  for (const config of configs) {
    for (const tipo of graves) {
      const r = agente.avaliarWake([{ id: `g-${tipo}`, tipo, titulo: tipo }], config);
      assert.equal(r.acordar_agente, true, `${tipo} com ${JSON.stringify(config)}`);
      assert.equal(r.lote.length, 1, tipo);
    }
    const disfarcado = agente.avaliarWake([{ id: 'd1', tipo: 'info', titulo: 'cliente respondeu agora' }], config);
    assert.equal(disfarcado.acordar_agente, true, JSON.stringify(config));
    const disfarcado2 = agente.avaliarWake([{ id: 'd2', tipo: 'heartbeat', detalhe: 'cliente respondendo no WhatsApp' }], config);
    assert.equal(disfarcado2.acordar_agente, true, JSON.stringify(config));
  }
  // Inofensivo puro continua dormindo com config estreita.
  assert.equal(agente.avaliarWake([{ id: 'i1', tipo: 'info', titulo: 'sem novidade' }], { tipos_importantes: ['dinheiro'] }).silencio, true);
  assert.equal(agente.avaliarWake([{ id: 'i2', tipo: 'heartbeat', titulo: 'ok' }], { tipos_importantes: ['dinheiro'] }).silencio, true);
  // Config pode somar tipo importante, nunca subtrair o grave.
  assert.equal(agente.avaliarWake([{ id: 'i3', tipo: 'info', titulo: 'sem novidade' }], { tipos_importantes: ['info'] }).acordar_agente, true);
});

test('furos vizinhos formato: caixa alta e mista aceita sem derrubar outras', async () => {
  const csvGoogle = 'data;plataforma;campanha;gasto;impressoes;cliques;leads;conversas_qualificadas;vendas;receita\n2026-12-17;google;Busca;130,00;4200;170;17;8;2;760,00';
  const csvMeta = 'data;plataforma;campanha;gasto;impressoes;cliques;leads;conversas_qualificadas;vendas;receita\n2026-12-17;meta;Captacao;190,00;21000;230;11;4;1;380,00';
  const coleta = await agente.coletarTodas({
    google: { texto: csvGoogle, formato: 'CSV' },
    meta: { texto: csvMeta, formato: 'Csv' },
    youtube: { texto: JSON.stringify([metricas[2]]), formato: 'JSON' },
    native: { texto: JSON.stringify([metricas[3]]), formato: 'Json' },
  });
  for (const plataforma of ['google', 'meta', 'youtube', 'native']) {
    const r = coleta.resultados.find((item) => item.plataforma === plataforma);
    assert.equal(r.status, 'importacao', plataforma);
    assert.equal(r.metricas.length, 1, plataforma);
    assert.equal(r.erros.length, 0, plataforma);
  }
  for (const formato of ['csv', 'CSV', 'Csv', 'cSv', ' csv ']) {
    assert.equal(agente.importarTexto(csvGoogle, formato, 'google').metricas.length, 1, formato);
  }
  for (const formato of ['json', 'JSON', 'Json', 'jSoN', ' json ']) {
    assert.equal(agente.importarTexto(JSON.stringify([metricas[0]]), formato, 'google').metricas.length, 1, formato);
  }
  // Sem conteudo provado, formato falha isolado na plataforma.
  // Mime xml com conteudo CSV provado entra pelo conteudo.
  assert.equal(agente.importarTexto(csvGoogle, 'XML', 'google').metricas.length, 1);
  const isolada = await agente.coletarTodas({
    google: { texto: '<rows><row/></rows>', formato: 'XML' },
    meta: { texto: csvMeta, formato: 'CSV' },
  });
  assert.equal(isolada.resultados.find((r) => r.plataforma === 'google').status, 'erro_plataforma');
  assert.equal(isolada.resultados.find((r) => r.plataforma === 'meta').metricas.length, 1);
});

test('furos vizinhos documentos: estado honesto sem declaracao de conclusao total', () => {
  for (const arquivo of ['README.md', 'docs/QA-MATRIZ.md', 'docs/LISTA-MESTRA.md']) {
    const texto = fs.readFileSync(path.join(raiz, arquivo), 'utf8');
    assert.match(texto, /7 sim/, arquivo);
    assert.match(texto, /8 parcial/, arquivo);
    assert.equal(/15 sim/.test(texto), false, arquivo);
    assert.equal(/(?<!1)0 parcial/.test(texto), false, arquivo);
  }
  const lista = fs.readFileSync(path.join(raiz, 'docs/LISTA-MESTRA-FUROS-VIZINHOS-2026-12-18.md'), 'utf8');
  assert.match(lista, /7 sim, 8 parcial/);
});
