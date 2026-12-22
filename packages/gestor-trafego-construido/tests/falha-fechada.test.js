'use strict';

// Testes da volta com falha fechada de 18/12/2026. Furos provados pelo
// auditor, vizinhos da mesma raiz e fixture legitima de falso positivo.
// Segredos abaixo sao fixtures falsas, so com formato de segredo.

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { execFileSync } = require('node:child_process');
const agente = require('../src');

const raiz = path.join(__dirname, '..');
const metricas = JSON.parse(fs.readFileSync(path.join(raiz, 'fixtures/metricas.json'), 'utf8')).metricas;
const legitimos = JSON.parse(fs.readFileSync(path.join(raiz, 'fixtures/legitimos-falha-fechada.json'), 'utf8'));
function tmp() { return fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-trafego-falha-fechada-')); }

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

test('falha fechada segredo texto livre: esquema sem barras, fragmento, bearer e x-api-key nao persistem', async () => {
  const textos = [
    'novoscheme:usuario:redigido@example.com',
    'novoscheme::redigido@example.com',
    'novoscheme:redigido@example.com',
    'outroscheme:usuario:Zebra98765abc',
    'https://exemplo.com/callback#code=Zebra98765abc',
    'https://exemplo.com/callback#Zebra98765abc123',
    'https://exemplo.com/callback?codigo=Zebra98765abc',
    'https://exemplo.com/callback?parametro_novo=Zebra98765abc',
    'Bearer_Zebra98765abc',
    'bearer-Zebra98765abc',
    'x-api-key Zebra98765abc',
    'x api key Zebra98765abc',
    'auth header Zebra98765abc',
    'detalhe Zebra98765abc fim',
  ];
  await assertNenhumDestinoPersiste(textos, 'Zebra98765');
});

test('falha fechada pix ligacao nova e marcador ofuscado novo nao persistem', async () => {
  const valor = 'abc987654';
  const textos = [
    `pix para receber ${valor}`,
    `pix cadastrado ${valor}`,
    `pix segue ${valor}`,
    `pix para o cliente receber ${valor}`,
    `pix informado pelo cliente ${valor}`,
    `p1x ${valor}`,
    `p!x ${valor}`,
    `pixx ${valor}`,
    `p|x: ${valor}`,
  ];
  await assertNenhumDestinoPersiste(textos, valor);
});

test('falha fechada chave estruturada nova e campo desconhecido com valor de token nao persistem', () => {
  const dir = tmp();
  const registro = agente.criarRegistroDecisao(path.join(dir, 'decisoes.jsonl'));
  const chaves = [
    'authHeader', 'pwdBanco', 'databaseUri', 'vaultKey', 'signingMaterial',
    'accessData', 'recoveryPhrase', 'verificationValue', 'saltValue',
    'connectionUri', 'headerValue', 'campoNovoQualquer', 'observacaoLivre',
    'authheader', 'pwdbanco', 'databaseuri',
  ];
  for (const chave of chaves) {
    assert.throws(
      () => registro.registrar({ decisao: 'manter', motivo: 'ok', numero_antes: { [chave]: 'Zebra98765abc' } }),
      /segredo/,
      chave,
    );
  }
  assert.equal(registro.listar().length, 0);
  assert.equal(lerTudo(dir).includes('Zebra98765'), false);
  // Campo de nome provado do coletor aceita slug de campanha com digito.
  assert.doesNotThrow(() => registro.registrar({
    decisao: 'manter', motivo: 'ok', campanha: 'campanha-black-friday-2026',
  }));
});

test('falha fechada wake: grave plausivel e campo desconhecido acordam, inofensivo provado dorme', () => {
  const titulos = [
    'ameacou processar', 'cliente ameacou processar a empresa',
    'anuncio fora do ar', 'site fora do ar', 'pagina fora do ar',
    'custo dobrou', 'custo dobrou hoje', 'gravidade alta',
    'anuncio caiu', 'preco subiu muito', 'frase nova qualquer sem prova',
  ];
  for (const titulo of titulos) {
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo }]).acordar_agente, true, titulo);
  }
  const campos = [
    { gravidade: 'alta' }, { gravidade: 'alto' }, { gravidade: 5 },
    { nivel_gravidade: 'alta' }, { grau_gravidade: 'alta' },
    { needs_approval: true }, { needsApproval: true },
    { depende_de_thomas: true }, { dependeDeThomas: true },
    { aguarda_thomas: true }, { requires_approval: true },
    { approval_required: true }, { needs_decision: true },
    { action_required: true }, { campo_novo: true },
    { campo_novo: 'valor qualquer' }, { payload: { needs_approval: true } },
  ];
  for (const extra of campos) {
    const r = agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', ...extra }]);
    assert.equal(r.acordar_agente, true, JSON.stringify(extra));
  }
  for (const caso of legitimos.wake_inofensivo.slice(0, 10)) {
    const r = agente.avaliarWake([{ id: 'w', ...caso.valor }]);
    assert.equal(r.silencio, true, caso.rotulo);
  }
  assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', needs_approval: false }]).silencio, true);
});

test('falha fechada tracking: estado desconhecido alerta, sucesso negado nao alerta', () => {
  const base = [
    { nome: 'PageView', event_id: 'p' },
    { nome: 'Lead', event_id: 'l', utm_source: 'google' },
    { nome: 'Purchase', event_id: 'c', utm_source: 'google' },
  ];
  const temErro = (extra) => agente.vigiaTracking(
    [...base, { nome: 'Lead', event_id: 'x', utm_source: 'g', ...extra }],
    { gasto_centavos: 10000 },
  ).alertas.some((a) => a.tipo === 'tracking_erro');
  const statusSuspeitos = [
    'degraded', 'degradado', 'instavel', 'unstable', 'pendente', 'pending',
    'warning', 'aviso', 'partial', 'parcial', 'empty', 'vazio', 'unexpected',
    'inesperado', 'nao_instalado', 'not_installed', 'sem_permissao',
    'not_authorized', 'sessao_expirada', 'limitado', 'over_limit',
    'acima_limite', 'estado_novo_qualquer',
  ];
  for (const status of statusSuspeitos) assert.equal(temErro({ status }), true, status);
  const camposNovos = [
    { health: 'down' }, { saude: 'critica' }, { condicao: 'quebrado' },
    { qualidade: 'ruim' }, { retorno: 'erro' }, { codigo_retorno: 500 },
    { verificacao: 'falhou' }, { disponibilidade: 'indisponivel' },
    { campo_novo: 'valor_estranho' }, { campo_novo: false },
    { campo_novo: true }, { tentativas: 3 },
  ];
  for (const extra of camposNovos) assert.equal(temErro(extra), true, JSON.stringify(extra));
  for (const caso of legitimos.tracking_sucesso.slice(0, 12)) {
    assert.equal(temErro(caso.valor), false, caso.rotulo);
  }
});

test('falha fechada coletor: mime de Excel em upload de CSV aceito, sem conteudo provado isolado', async () => {
  const csvGoogle = 'data;plataforma;campanha;gasto;impressoes;cliques;leads;conversas_qualificadas;vendas;receita\n2026-12-17;google;Busca;130,00;4200;170;17;8;2;760,00';
  const formatosCsv = [
    'application/vnd.ms-excel',
    'application/vnd.ms-excel; charset=utf-8',
    'application/excel', 'application/x-excel', 'application/x-msexcel',
    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    'text/spreadsheet', 'application/spreadsheet',
  ];
  for (const formato of formatosCsv) {
    assert.equal(agente.importarTexto(csvGoogle, formato, 'google').metricas.length, 1, formato);
  }
  const coleta = await agente.coletarTodas({
    google: { texto: csvGoogle, formato: 'application/vnd.ms-excel' },
    meta: { fixture: [metricas[1]] },
    youtube: { texto: '<rows><row/></rows>', formato: 'XML' },
  });
  assert.equal(coleta.resultados.find((r) => r.plataforma === 'google').metricas.length, 1);
  assert.equal(coleta.resultados.find((r) => r.plataforma === 'meta').metricas.length, 1);
  assert.equal(coleta.resultados.find((r) => r.plataforma === 'youtube').status, 'erro_plataforma');
  // Mime xml com conteudo CSV provado entra pelo conteudo, nao pelo rotulo.
  assert.equal(agente.importarTexto(csvGoogle, 'application/xml', 'google').metricas.length, 1);
});

test('falha fechada fila e autocriacao: forma e ator desconhecidos pedem Thomas', () => {
  const dir = tmp();
  const fila = agente.criarFilaAprovacao(path.join(dir, 'fila.json'));
  const seguro = fila.adicionar({
    tipo: 'relatorio', titulo: 'relatorio interno', detalhe: 'interno',
    canal: 'interno', publico: 'interno', texto: '', risco: 'baixo', valor_centavos: 0,
  });
  assert.throws(() => fila.decidir(seguro.item.id, 'aprovado', 'Outro'), /Thomas/);
  assert.equal(fila.decidir(seguro.item.id, 'aprovado', 'Kael').status, 'aprovado');

  const arquivoFila = path.join(dir, 'fila2.json');
  const fila2 = agente.criarFilaAprovacao(arquivoFila);
  const item2 = fila2.adicionar({
    tipo: 'relatorio', titulo: 'relatorio interno', detalhe: 'interno',
    canal: 'interno', publico: 'interno', texto: '', risco: 'baixo', valor_centavos: 0,
  }).item;
  const itens = JSON.parse(fs.readFileSync(arquivoFila, 'utf8'));
  itens[0].campo_novo = 'acao qualquer';
  fs.writeFileSync(arquivoFila, JSON.stringify(itens));
  assert.throws(() => fila2.decidir(item2.id, 'aprovado', 'Kael'), /campo extra/);
  assert.throws(() => fila2.decidir(item2.id, 'aprovado', 'Thomas'), /campo extra/);

  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  const proposta = auto.propor({ causa: 'tracking_sem_origem', ocorrencias: 3, peca_proposta: 'checklist interno' });
  assert.throws(() => auto.testar(proposta.item.id, { passou: true, prova: 'fixture', campo_novo: 'acao qualquer' }), /campo extra/);
  auto.testar(proposta.item.id, { passou: true, prova: 'fixture' });
  auto.auditar(proposta.item.id, { auditor: 'auditor-diferente', aprovado: true, prova: 'revisao' });
  auto.executarScriptBarato(proposta.item.id);
  assert.equal(auto.promover(proposta.item.id, { aprovado_por: 'Kael' }).status, 'promovido');
});

test('falha fechada excecoes provadas tem escopo, dono, teste e registro', () => {
  assert.ok(Array.isArray(agente.EXCECOES_PROVADAS));
  assert.ok(agente.EXCECOES_PROVADAS.length >= 8);
  for (const excecao of agente.EXCECOES_PROVADAS) {
    for (const campo of ['nome', 'escopo', 'dono', 'teste', 'registro']) {
      assert.ok(String(excecao[campo] || '').trim(), `${excecao.nome || 'sem nome'}: ${campo}`);
    }
  }
  const doc = fs.readFileSync(path.join(raiz, 'docs/EXCECOES-PROVADAS.md'), 'utf8');
  assert.match(doc, /escopo/i);
  assert.match(doc, /dono/i);
});

test('falha fechada falso positivo medido na fixture legitima', () => {
  const relatorio = agente.medirFalsoPositivo(legitimos);
  const tetos = {
    segredo_legitimo: 20, pix_mencao: 0, wake_inofensivo: 15,
    tracking_sucesso: 25, fila_interna: 40, autocriacao_interna: 40,
    formato_legitimo: 20,
  };
  for (const [categoria, teto] of Object.entries(tetos)) {
    const medida = relatorio.categorias[categoria];
    assert.ok(medida, categoria);
    assert.equal(medida.total, legitimos[categoria].length, categoria);
    assert.ok(medida.taxa_percentual <= teto, `${categoria}: ${medida.taxa_percentual} por cento`);
  }
  assert.ok(relatorio.total_casos >= 50);
  const saida = execFileSync(process.execPath, ['bin/gestor-trafego.js', 'falso-positivo'], {
    cwd: raiz, encoding: 'utf8',
  });
  const impresso = JSON.parse(saida);
  assert.equal(impresso.total_casos, relatorio.total_casos);
});

test('falha fechada documentos honestos', () => {
  for (const arquivo of ['README.md', 'docs/QA-MATRIZ.md', 'docs/LISTA-MESTRA.md', 'docs/ARQUITETURA.md']) {
    const texto = fs.readFileSync(path.join(raiz, arquivo), 'utf8');
    assert.match(texto, /falha fechada/i, arquivo);
    assert.match(texto, /7 sim/, arquivo);
    assert.match(texto, /8 parcial/, arquivo);
    assert.equal(/15 sim/.test(texto), false, arquivo);
  }
  const lista = fs.readFileSync(path.join(raiz, 'docs/LISTA-MESTRA-FALHA-FECHADA-2026-12-18.md'), 'utf8');
  assert.match(lista, /falso positivo/i);
});
