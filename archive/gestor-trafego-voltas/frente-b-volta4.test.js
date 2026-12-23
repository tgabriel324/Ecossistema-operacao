'use strict';

// Testes da Frente B volta 4 de 18/12/2026. Auditor diferente fechou
// 6 sim e 9 parcial. Segredos sao fixtures falsas. Quem corrigiu nao
// muda parcial para sim sozinho e nao declara conclusao total.

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const agente = require('../src');
const { textoContemSegredo, contemSegredo } = require('../src/utils');

const raiz = path.join(__dirname, '..');
const metricas = JSON.parse(fs.readFileSync(path.join(raiz, 'fixtures/metricas.json'), 'utf8')).metricas;
function tmp() { return fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-trafego-frente-b4-')); }
function lerTudo(dir) {
  if (!fs.existsSync(dir)) return '';
  return fs.readdirSync(dir, { withFileTypes: true }).map((entrada) => {
    const alvo = path.join(dir, entrada.name);
    return entrada.isDirectory() ? lerTudo(alvo) : fs.readFileSync(alvo, 'utf8');
  }).join('\n');
}

test('volta 4 segredo normaliza digitos unicode, quoted-printable, quebra e leetspeak', () => {
  const bloqueiam = [
    'senha १२३४५६', 'senha ১২৩৪৫৬', 'senha ๑๒๓๔๕๖',
    'senha ⓵⓶⓷⓸⓹⓺', 'senha １２３４５６', 'senha 𝟙𝟚𝟛𝟜𝟝𝟞',
    's=65nha abc123', 'sen=\nha abc123', 'sen\nha abc123',
    'tok\nen abc123', 's3nha abc123', '53nh4 abc123',
    't0ken abc123', 'tok3n abc123', 'c0digo abc123',
    's e n h a abc123',
  ];
  for (const texto of bloqueiam) assert.equal(textoContemSegredo(texto), true, texto);
  for (const texto of ['campanha9 ativa', 'campanha-black-friday-2026 ativa', 'relatorio\ninterno']) {
    assert.equal(textoContemSegredo(texto), false, texto);
  }
});

test('volta 4 sequencia de digitos com qualquer separador bloqueia fora de campo numerico provado', () => {
  for (const texto of ['123🔥456🔥78', '12@345@678', '12*345*678', '1234😀5678', '123,456,789,09']) {
    assert.equal(textoContemSegredo(texto), true, texto);
    assert.ok(contemSegredo({ campo: texto }), texto);
    assert.equal(contemSegredo({ valor_centavos: texto }), null, texto);
  }
  assert.ok(contemSegredo({ valor_centavos: '123.456.789-09' }));
});

test('volta 4 email em campo provado com contexto irmao, pai ou ancestral bloqueia', () => {
  const email = 'redigido@example.com';
  const bloqueiam = [
    { email, pessoa: 'Maria' }, { email, conta: 'x' },
    { email, valor: '100' }, { email, motivo: 'deposita' },
    { pagamento: { email } }, { pessoa: { email } },
    { conta: { email } }, { motivo: 'deposita', contato: { email } },
  ];
  for (const objeto of bloqueiam) assert.ok(contemSegredo(objeto), JSON.stringify(objeto));
  assert.equal(contemSegredo({ decisao: 'manter', motivo: 'contato registrado', email }), null);
});

test('volta 4 codigo por sinonimo com valor bloqueia e estado ou dominio provado passa', () => {
  const contextos = [
    'code', 'codigo', 'token', 'senha', 'password', 'passcode',
    'autenticador', 'fator', 'verificacao', 'confirmacao',
    'acesso temporario',
  ];
  for (const contexto of contextos) {
    assert.equal(textoContemSegredo(`${contexto} abc123`), true, contexto);
    assert.equal(textoContemSegredo(`${contexto} banana`), true, contexto);
  }
  for (const texto of [
    'codigo da campanha 2026', 'codigo do produto 123',
    'codigo de rastreio 123456', 'verificacao de email concluida',
    'confirmacao de pagamento enviada', 'fator de risco',
    'verificacao de rotina ok', 'codigo expirado',
  ]) assert.equal(textoContemSegredo(texto), false, texto);
  assert.equal(contemSegredo({ codigo_campanha: '2026' }), null);
  assert.equal(contemSegredo({ codigo_produto: '123' }), null);
  assert.equal(contemSegredo({ codigo_rastreio: '123456' }), null);
  assert.ok(contemSegredo({ codigo_campanha: 'banana' }));
});

test('volta 4 URL sensivel por sinonimo bloqueia qualquer token e rota publica provada passa', () => {
  const rotas = [
    'magic-link', 'sign-in', 'recover', 'confirmation', 'verification',
    'validate', 'activation', 'invitation', 'forgot', 'oauth', 'sso',
    'redeem', 'claim', 'onboard', 'setup',
  ];
  for (const rota of rotas) {
    assert.equal(textoContemSegredo(`https://exemplo.com/${rota}/palavra`), true, rota);
  }
  assert.equal(textoContemSegredo('reset.palavra'), true);
  assert.equal(textoContemSegredo('https://exemplo.com/zebra'), true);
  assert.equal(textoContemSegredo('https://redigido@example.com/painel'), true);
  for (const url of [
    'https://exemplo.com/precos', 'https://exemplo.com/login/ajuda',
    'https://exemplo.com/reset/senha', 'https://exemplo.com/confirmar/email',
    'https://exemplo.com/convite/equipe', 'https://exemplo.com/acesso/portal',
    'https://exemplo.com/auth/google', 'https://exemplo.com/campanha9',
    'https://exemplo.com/loja123', 'https://exemplo.com/BlackFriday2026',
  ]) assert.equal(textoContemSegredo(url), false, url);
});

test('volta 4 segredo novo nao persiste nos 6 destinos', async () => {
  const dir = tmp();
  const fila = agente.criarFilaAprovacao(path.join(dir, 'fila.json'));
  const registro = agente.criarRegistroDecisao(path.join(dir, 'decisoes.jsonl'));
  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  const texto = 's3nha abc123';
  assert.throws(() => agente.relatorio(metricas, 'diario', { leitura: texto }), /segredo/);
  assert.throws(() => fila.adicionar({ tipo: 'relatorio', titulo: 'relatorio interno', detalhe: texto, valor_centavos: 0 }), /segredo/);
  assert.throws(() => registro.registrar({ decisao: 'manter', motivo: texto }), /segredo/);
  assert.throws(() => agente.avaliarWake([{ id: 'w', tipo: 'erro', titulo: 'falha', detalhe: texto }]), /segredo/);
  assert.throws(() => auto.propor({ causa: texto, ocorrencias: 3, peca_proposta: 'checklist interno' }), /segredo/);
  const coleta = await agente.coletarTodas({
    google: { cliente: { buscarMetricas: async () => { throw new Error(`falha ${texto}`); } } },
    meta: { fixture: [metricas[1]] },
  });
  assert.equal(JSON.stringify(coleta).includes('abc123'), false);
  assert.equal(fila.listar().length, 0);
  assert.equal(registro.listar().length, 0);
  assert.equal(lerTudo(dir).includes('abc123'), false);
  fs.rmSync(dir, { recursive: true, force: true });
});

test('volta 4 wake flag nula ou vazia e metadado negativo acordam, legitimo dorme', () => {
  const wake = (extra) => agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', ...extra }]).acordar_agente;
  for (const extra of [
    { nova_flag: null }, { qualquer: '' }, { xyz: null },
    { payload: { nova: null } }, { cliente: 'Conta Fraca' },
    { cliente: 'Conta Lenta' }, { cliente: 'Conta Morta' },
    { cliente: 'Conta Ruim' }, { xyz: true },
  ]) assert.equal(wake(extra), true, JSON.stringify(extra));
  for (const extra of [
    { titulo: 'equipe cafe' }, { titulo: 'equipe reuniao' },
    { titulo: 'aniversario da equipe' }, { titulo: 'almoco da equipe' },
    { titulo: 'feriado da equipe' }, { pago: true },
    { autorizado: true }, { operante: true }, { rodando: true },
    { acessivel: true }, { carregado: true },
    { cliente: 'Loja Exemplo' }, { cliente: 'Conta Organizada' },
  ]) assert.equal(wake(extra), false, JSON.stringify(extra));
});

test('volta 4 tracking grave confirmado e container nulo alertam, sucesso novo nao', () => {
  const base = [
    { nome: 'PageView', event_id: 'p' },
    { nome: 'Lead', event_id: 'l', utm_source: 'google' },
    { nome: 'Purchase', event_id: 'c', utm_source: 'google' },
  ];
  const alerta = (extra) => agente.vigiaTracking(
    [...base, { nome: 'Lead', event_id: 'x', utm_source: 'google', ...extra }],
    { gasto_centavos: 10000 },
  ).alertas.some((item) => item.tipo === 'tracking_erro');
  for (const extra of [
    { erro: { confirmado: true } }, { erro: { verificado: true } },
    { falha: { aprovado: true } }, { bloqueado: { sucesso: true } },
    { incidente: null }, { avaria: null }, { pane: null },
    { container_desconhecido: null }, { payload: { xyz: null } },
  ]) assert.equal(alerta(extra), true, JSON.stringify(extra));
  for (const extra of [
    { status: 'pago' }, { status: 'autorizado' }, { status: 'operante' },
    { status: 'rodando' }, { status: 'acessivel' }, { status: 'carregado' },
    { bloqueado: 'liberado' }, { falha: 'sanada' }, { erro: 'superado' },
    { erro: { resolvido: true } }, { status: { resolvido: true } },
  ]) assert.equal(alerta(extra), false, JSON.stringify(extra));
});

test('volta 4 fila e autocriacao schema estrito recursivo e auditor apelido nao prova', () => {
  const dir = tmp();
  const fila = agente.criarFilaAprovacao(path.join(dir, 'fila.json'));
  assert.throws(() => fila.adicionar({ tipo: 'relatorio', titulo: 'relatorio interno', detalhe: { extra: 'x' } }), /tipo invalido|campo extra/);
  assert.throws(() => fila.adicionar({ id: { extra: 'x' }, tipo: 'relatorio', titulo: 'relatorio interno' }), /tipo invalido/);
  assert.throws(() => fila.decidir({ extra: 'x' }, 'aprovado', 'Kael'), /tipo invalido/);
  for (const titulo of ['relatorio interno financeiro', 'relatorio interno da equipe', 'checklist tracking interno']) {
    const filaOk = agente.criarFilaAprovacao(path.join(dir, `${titulo.replaceAll(' ', '-')}.json`));
    const item = filaOk.adicionar({
      tipo: titulo.startsWith('checklist') ? 'checklist' : 'relatorio',
      titulo, detalhe: 'interno', canal: 'interno', publico: 'interno',
      texto: '', risco: 'baixo', valor_centavos: 0,
    }).item;
    assert.equal(filaOk.decidir(item.id, 'aprovado', 'Kael').status, 'aprovado', titulo);
  }
  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  assert.throws(() => auto.propor({
    causa: 'tracking sem origem', ocorrencias: 3,
    peca_proposta: 'checklist interno', antes: { extra: { x: 1 } },
  }), /campo extra/);
  const proposta = auto.propor({
    causa: 'tracking sem origem', ocorrencias: 3, peca_proposta: 'checklist interno',
  }).item;
  assert.throws(() => auto.testar(proposta.id, { passou: true, prova: { extra: 'x' } }), /booleano|tipo invalido/);
  assert.throws(() => auto.testar({ extra: 'x' }, { passou: true }), /tipo invalido/);
  auto.testar(proposta.id, { passou: true, prova: 'fixture' });
  for (const auditor of ['Kakazinho', 'Kakazao', 'Kzinhoo', 'Kzin', 'Kak', 'Maria Kakazinho']) {
    assert.throws(
      () => auto.auditar(proposta.id, { auditor, aprovado: true, prova: 'revisao' }),
      /diferente/,
      auditor,
    );
  }
  assert.equal(
    auto.auditar(proposta.id, { auditor: 'Maria Silva', aprovado: true, prova: 'revisao' }).status,
    'aguardando_promocao',
  );
  fs.rmSync(dir, { recursive: true, force: true });
});

test('volta 4 fadiga conjunto ausente agrupa unica ref do pai e ref zero nao mescla', () => {
  const linha = (extra) => ({
    data: '2026-12-10', plataforma: 'meta', conta: 'Conta', conta_ref: 'A1',
    campanha: 'Campanha', campanha_ref: 'C1', anuncio: 'Anuncio',
    anuncio_ref: 'ad1', gasto_centavos: 1000, impressoes: 1000,
    cliques: 100, leads: 1, ...extra,
  });
  assert.equal(agente.detectorFadigaCriativo([
    linha({ conjunto: 'Conjunto', conjunto_ref: 'S1' }),
    linha({ data: '2026-12-11' }),
  ]).grupos.length, 1);
  assert.equal(agente.detectorFadigaCriativo([
    linha({ conjunto: 'Conjunto', conjunto_ref: 'S1' }),
    linha({ conjunto: 'Outro', conjunto_ref: 'S2' }),
    linha({ data: '2026-12-11' }),
  ]).grupos.length, 3);
  assert.equal(agente.detectorFadigaCriativo([
    linha({ conjunto: 'Conjunto', conjunto_ref: 0 }),
    linha({ data: '2026-12-11', conjunto: 'Conjunto' }),
  ]).grupos.length, 2);
  assert.equal(agente.detectorFadigaCriativo([
    linha({ conjunto: 'Conjunto', conjunto_ref: 0 }),
    linha({ data: '2026-12-11', conjunto: 'Conjunto', conjunto_ref: 1 }),
  ]).grupos.length, 2);
});

test('volta 4 coletor cabecalhos novos e ndjson jsonl pela allowlist', () => {
  for (const [formato, conteudo] of [
    ['text/csv', 'Day|Cost\n2026-12-17|130,00'],
    ['text/csv', 'Dia|Valor usado (BRL)\n2026-12-17|130,00'],
    ['text/csv', 'data|gasto_total\n2026-12-17|130,00'],
    ['application/x-ndjson', '{"data":"2026-12-17","gasto_centavos":13000}'],
    ['jsonl', '{"data":"2026-12-17","gasto_centavos":13000}'],
  ]) {
    const resultado = agente.importarTexto(conteudo, formato, 'google');
    assert.equal(resultado.metricas.length, 1, formato);
    assert.equal(resultado.metricas[0].gasto_centavos, 13000, formato);
  }
  assert.throws(
    () => agente.importarTexto('{"data":"2026-12-17","gasto_centavos":13000}', 'image/png', 'google'),
    /allowlist/,
  );
  assert.throws(
    () => agente.importarTexto('{"data":"2026-12-17"}\nlinha invalida', 'application/x-ndjson', 'google'),
    /NDJSON invalido/,
  );
});

test('volta 4 falso positivo medido na fixture expandida', () => {
  const fixture = JSON.parse(fs.readFileSync(path.join(raiz, 'fixtures/legitimos-falha-fechada.json'), 'utf8'));
  const relatorio = agente.medirFalsoPositivo(fixture);
  assert.equal(relatorio.total_casos, 1491);
  assert.equal(relatorio.total_falso_positivo, 1);
  assert.equal(relatorio.taxa_geral_percentual, 0.1);
  assert.equal(relatorio.categorias.wake_inofensivo.falso_positivo, 0);
  assert.equal(relatorio.categorias.tracking_sucesso.falso_positivo, 0);
  assert.equal(relatorio.categorias.fila_interna.falso_positivo, 0);
  assert.equal(relatorio.categorias.formato_legitimo.falso_positivo, 0);
});

test('volta 4 documentos honestos em 7 sim e 8 parcial', () => {
  for (const arquivo of [
    'README.md', 'docs/QA-MATRIZ.md', 'docs/LISTA-MESTRA.md',
    'docs/ARQUITETURA.md', 'docs/EXCECOES-PROVADAS.md',
    'docs/FALSO-POSITIVO-FALHA-FECHADA.md',
  ]) {
    const texto = fs.readFileSync(path.join(raiz, arquivo), 'utf8');
    assert.match(texto, /7 sim/, arquivo);
    assert.match(texto, /8 parcial/, arquivo);
    assert.equal(/15 sim/.test(texto), false, arquivo);
    assert.equal(texto.includes('\u2014'), false, arquivo);
  }
  const lista = fs.readFileSync(
    path.join(raiz, 'docs/LISTA-MESTRA-FRENTE-B-VOLTA4-2026-12-18.md'),
    'utf8',
  );
  assert.match(lista, /Frente B volta 4/);
  assert.match(lista, /6 sim, 9 parcial, 0 nao/);
  assert.equal(lista.includes('\u2014'), false);
});
