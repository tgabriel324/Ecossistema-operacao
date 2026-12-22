'use strict';

// Testes da Frente B volta 2 de 18/12/2026. Auditor diferente fechou
// 4 sim e 11 parcial, com sondas novas nos 13 furos abaixo e falso
// positivo de fronteira. Segredos sao fixtures falsas.

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const agente = require('../src');

const raiz = path.join(__dirname, '..');
const metricas = JSON.parse(fs.readFileSync(path.join(raiz, 'fixtures/metricas.json'), 'utf8')).metricas;
function tmp() { return fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-trafego-frente-b-')); }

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

test('frente B pix email sem palavra pix nao persiste nos 6 destinos', async () => {
  const textos = [
    'chave: redigido@example.com',
    'pagar redigido@example.com R$100',
    'pagar redigido@example.com R$ 100,00',
    'transferir para redigido@example.com',
    'minha chave e redigido@example.com',
    'deposito para redigido@example.com',
    'recebedor redigido@example.com',
    'redigido@example.com para pagamento',
  ];
  const { registro } = await assertNenhumDestinoPersiste(textos, 'redigido@example.com');
  // Volta 3: email em texto livre bloqueia sempre, contato incluido.
  assert.throws(() => registro.registrar({ decisao: 'manter', motivo: 'contato redigido@example.com para retorno' }), /segredo/);
  assert.throws(() => registro.registrar({ decisao: 'manter', motivo: 'contato redigido@example.com para retorno. Pagamento da campanha aprovado ontem.' }), /segredo/);
  // Campo email provado aceita numero no local e no dominio, sem
  // contexto de pagamento, chave ou valor no objeto.
  assert.doesNotThrow(() => registro.registrar({
    decisao: 'manter', motivo: 'contato registrado', email: 'redigido@example.com',
  }));
  assert.doesNotThrow(() => registro.registrar({
    decisao: 'manter', motivo: 'contato registrado', contato_email: 'redigido@example.com',
  }));
  assert.throws(() => registro.registrar({
    decisao: 'manter', motivo: 'pagar fornecedor', email: 'redigido@example.com',
  }), /segredo/);
  assert.throws(() => registro.registrar({
    decisao: 'manter', motivo: 'ok', destino_email: 'redigido@example.com',
  }), /segredo/);
});

test('frente B pix curto com hifen e cpf com barra nao persiste', async () => {
  const textos = [
    'pix 98765-4321',
    'pix 3456-7890',
    'pix 123.456.789/09',
    '98765-4321',
    '3456-7890',
    '123.456.789/09',
    'chave 98765 4321',
    'pix 1234',
  ];
  await assertNenhumDestinoPersiste(textos, '98765');
});

test('frente B pix espacado letra a letra nao persiste', async () => {
  const textos = [
    'pix a b c 9 8 7 6 5 4',
    'a b c 9 8 7 6 5 4',
    'chave a-b-c-9-8-7-6-5-4',
    'pix 9 8 7 6 5 4 3 2 1',
    'pix a_b_c_9_8_7_6_5_4',
  ];
  const { registro } = await assertNenhumDestinoPersiste(textos, 'a b c 9');
  assert.doesNotThrow(() => registro.registrar({ decisao: 'manter', motivo: 'letras a b c da campanha' }));
});

test('frente B otp pin e codigo de verificacao em texto livre nao persiste', async () => {
  const textos = [
    'otp 123456',
    'pin abc123',
    'codigo de verificacao 123456',
    'codigo verificacao abc123',
    'otp de 123456',
    '123456 e o otp',
    'senha temporaria abc123',
    'pin do cartao 1234',
    'codigo de verificacao do banco 123456',
  ];
  const { registro } = await assertNenhumDestinoPersiste(textos, '123456');
  assert.doesNotThrow(() => registro.registrar({ decisao: 'manter', motivo: 'otp expirado e pin configurado' }));
});

test('frente B codigo curto em URL bloqueia inteira e caixa alta legitima passa', async () => {
  const textos = [
    'https://exemplo.com/reset/zebra9',
    'https://exemplo.com/login/senha1',
    'https://exemplo.com/?utm_source=zebra9',
    'https://exemplo.com/#zebra9',
    'https://redigido@example.com/',
    'https://zebra9.exemplo.com/',
    '/reset/zebra9',
    '/login/senha1',
    'utm_source=zebra9',
    '#zebra9',
    'zebra9@host',
    'zebra9.exemplo.com',
  ];
  const { registro } = await assertNenhumDestinoPersiste(textos, 'zebra9');
  const legitimas = [
    'https://exemplo.com/CampanhaNatal',
    'https://exemplo.com/?utm_source=Google',
    'https://exemplo.com/#Precos',
    'https://exemplo.com/?utm_campaign=BlackFriday2026',
    'https://exemplo.com/BlackFriday2026',
    'https://loja123.com.br/precos',
    'https://www.exemplo.com/campanha-black-friday-2026',
    'utm_campaign=BlackFriday2026',
    '#Precos',
  ];
  for (const texto of legitimas) {
    assert.doesNotThrow(() => registro.registrar({ decisao: 'manter', motivo: texto }), texto);
    assert.doesNotThrow(() => agente.relatorio(metricas, 'diario', { leitura: texto }), texto);
  }
});

test('frente B wake flag positiva falsa e desconhecida falsa acordam', () => {
  const acordam = [
    { online: false },
    { conectado: false },
    { conta_ativa: false },
    { pagamento_confirmado: false },
    { payload: { disponivel: false } },
    { campo_desconhecido: false },
    { backup_concluido: false },
    { online: 'false' },
    { sem_erro: false },
    { payload: {} },
  ];
  for (const extra of acordam) {
    const r = agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', ...extra }]);
    assert.equal(r.acordar_agente, true, JSON.stringify(extra));
  }
  const dormem = [
    { exige_decisao: false },
    { needs_approval: false },
    { erro: false },
    { bloqueado: false },
    { online: true },
    { conectado: true },
    { disponivel: true },
    { backup_concluido: true },
  ];
  for (const extra of dormem) {
    const r = agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', ...extra }]);
    assert.equal(r.silencio, true, JSON.stringify(extra));
  }
});

test('frente B wake metadado com flexao acorda e frase legitima dorme', () => {
  const acordam = [
    { cliente: 'Conta Expirada' },
    { cliente: 'Conta Suspensa' },
    { cliente: 'Conta Encerrada' },
    { campanha: 'Anuncio Reprovado' },
    { campanha: 'Campanhas Bloqueadas' },
    { id: 'conta-expirada' },
  ];
  for (const extra of acordam) {
    const evento = { tipo: 'info', titulo: 'rotina', ...extra };
    if (!extra.id) evento.id = 'w';
    assert.equal(agente.avaliarWake([evento]).acordar_agente, true, JSON.stringify(extra));
  }
  const dormem = [
    { id: 'w', tipo: 'info', titulo: 'rotina', cliente: 'Loja Exemplo Silva Santos Almeida' },
    { id: 'w', tipo: 'info', titulo: 'rotina', canal: 'whatsapp' },
    { id: 'w', tipo: 'info', titulo: 'backup concluido' },
    { id: 'w', tipo: 'info', titulo: 'exportacao finalizada' },
    { id: 'w', tipo: 'info', titulo: 'agenda organizada' },
    { id: 'w', tipo: 'info', titulo: 'relatorio revisao' },
    { id: 'w', tipo: 'info', titulo: 'servico respondendo' },
  ];
  for (const evento of dormem) {
    assert.equal(agente.avaliarWake([evento]).silencio, true, JSON.stringify(evento));
  }
});

test('frente B wake dedup por id mais conteudo e severidade, escalada acorda', () => {
  const primeira = agente.avaliarWake([{ id: 'e1', tipo: 'info', titulo: 'rotina' }]);
  assert.equal(primeira.silencio, true);
  const escalada = agente.avaliarWake(
    [{ id: 'e1', tipo: 'erro', titulo: 'conta bloqueada' }],
    {},
    primeira.estado,
  );
  assert.equal(escalada.acordar_agente, true);
  const repetida = agente.avaliarWake(
    [{ id: 'e1', tipo: 'erro', titulo: 'conta bloqueada' }],
    {},
    escalada.estado,
  );
  assert.equal(repetida.silencio, true);
  assert.equal(repetida.duplicados.length, 1);
  const pior = agente.avaliarWake(
    [{ id: 'e1', tipo: 'erro', titulo: 'conta bloqueada', severidade: 'alta' }],
    {},
    escalada.estado,
  );
  assert.equal(pior.acordar_agente, true);
  const estadoAntigo = agente.avaliarWake(
    [{ id: 'e1', tipo: 'erro', titulo: 'falha' }],
    {},
    { ids_vistos: ['e1'] },
  );
  assert.equal(estadoAntigo.acordar_agente, true);
  const mesmoLote = agente.avaliarWake([
    { id: 'x', tipo: 'info', titulo: 'rotina' },
    { id: 'x', tipo: 'erro', titulo: 'falha' },
  ]);
  assert.equal(mesmoLote.acordar_agente, true);
  assert.equal(mesmoLote.lote.length, 1);
});

test('frente B autocriacao auditor homoglifo largura zero e apelido nao promove', () => {
  const auditoresFalsos = [
    'K\u0430el',
    'Ka\u200bel',
    '\uFF2B\uFF41\uFF45\uFF4C',
    'K\u00E1el',
    'KAEL',
    'Kae',
    'K',
    'Kaelzinho',
    'auditor-kael',
    'kaem',
  ];
  for (const auditor of auditoresFalsos) {
    const dir = tmp();
    const auto = agente.criarAutocriacao(dir);
    const proposta = auto.propor({ causa: 'tracking_sem_origem', ocorrencias: 3, peca_proposta: 'checklist interno' });
    auto.testar(proposta.item.id, { passou: true, prova: 'fixture legitima' });
    assert.throws(
      () => auto.auditar(proposta.item.id, { auditor, aprovado: true, prova: 'revisao separada' }),
      /diferente/,
      auditor,
    );
    fs.rmSync(dir, { recursive: true, force: true });
  }
  const dir = tmp();
  const auto = agente.criarAutocriacao(dir);
  const proposta = auto.propor({ causa: 'tracking_sem_origem', ocorrencias: 3, peca_proposta: 'checklist interno' });
  auto.testar(proposta.item.id, { passou: true, prova: 'fixture legitima' });
  auto.auditar(proposta.item.id, { auditor: 'auditor-diferente', aprovado: true, prova: 'revisao separada' });
  auto.executarScriptBarato(proposta.item.id);
  assert.equal(auto.promover(proposta.item.id, { aprovado_por: 'Kael' }).status, 'promovido');
});

test('frente B vigia gasto teto zero e negativo sem estorno provado', () => {
  const base = {
    data: '2026-12-17', plataforma: 'google', conta: 'conta-a',
    campanha: 'Busca', campanha_ref: 'camp-1', leads: 1,
  };
  const tetoZero = agente.vigiaGasto(
    [{ ...base, gasto_centavos: 100 }],
    { teto_diario_centavos: 0, teto_periodo_centavos: 0 },
  );
  assert.ok(tetoZero.alertas.some((a) => a.tipo === 'gasto_acima_teto_dia'));
  assert.ok(tetoZero.alertas.some((a) => a.tipo === 'gasto_acima_teto_periodo'));
  const negativo = agente.vigiaGasto(
    [{ ...base, gasto_centavos: 20000, leads: 0 }, { ...base, gasto_centavos: -20000, leads: 0 }],
    { teto_diario_centavos: 10000 },
  );
  assert.ok(negativo.alertas.some((a) => a.tipo === 'gasto_acima_teto_dia'));
  assert.ok(negativo.alertas.some((a) => a.tipo === 'gasto_negativo_sem_estorno_prova'));
  assert.equal(negativo.resumo.gasto_considerado_centavos, 20000);
  const estorno = agente.vigiaGasto(
    [
      { ...base, gasto_centavos: 20000 },
      { ...base, gasto_centavos: -15000, estorno_confirmado: true, estorno_de: 'camp-1' },
    ],
    { teto_diario_centavos: 10000 },
  );
  assert.equal(estorno.alertas.length, 0);
  assert.equal(estorno.resumo.estorno_provado_centavos, 15000);
  const estornoOutraConta = agente.vigiaGasto(
    [
      { ...base, gasto_centavos: 20000 },
      { ...base, conta: 'conta-b', gasto_centavos: -15000, estorno_confirmado: true, estorno_de: 'camp-1' },
    ],
    { teto_diario_centavos: 10000 },
  );
  assert.ok(estornoOutraConta.alertas.some((a) => a.tipo === 'gasto_acima_teto_dia'));
});

test('frente B tracking suspeito vazio e detectada alertam, sucesso completo nao', () => {
  const base = [
    { nome: 'PageView', event_id: 'p' },
    { nome: 'Lead', event_id: 'l', utm_source: 'google' },
    { nome: 'Purchase', event_id: 'c', utm_source: 'google' },
  ];
  const temErro = (extra) => agente.vigiaTracking(
    [...base, { nome: 'Lead', event_id: 'x', utm_source: 'google', ...extra }],
    { gasto_centavos: 10000 },
  ).alertas.some((a) => a.tipo === 'tracking_erro');
  for (const extra of [{ detalhe_suspeito: {} }, { payload: {} }, { status: 'detectada' }, { status: 'evento detectado' }]) {
    assert.equal(temErro(extra), true, JSON.stringify(extra));
  }
  const semErro = [
    { status: 'confirmada' },
    { status: 'entrega confirmada' },
    { status: { bloqueado: false, entregue: true } },
    { resultado: { bloqueado: false, entregue: true } },
    { status: 'nem erro nem falha' },
    { status: 'nao houve nem erro nem falha' },
    { parametros: { produto: 'camisa', modelo: 'iphone 13', preco: 100 } },
    { produto: 'camisa azul' },
    { modelo_aparelho: 'iphone 13' },
    { modelo_aparelho: 'Galaxy S23' },
    { parametros: {} },
  ];
  for (const extra of semErro) assert.equal(temErro(extra), false, JSON.stringify(extra));
});

test('frente B calculadora valida faixas e marca premissa invalida', () => {
  const taxa200 = agente.calculadoraEconomia({
    ticket_centavos: 10000, margem_percentual: 50, retencao_meses: 3,
    taxa_fechamento_percentual: 200, taxa_qualificacao_percentual: 50,
    orcamento_teste_centavos: 1000,
  });
  assert.equal(taxa200.conta_fecha, false);
  assert.equal(taxa200.premissas_validas, false);
  assert.ok(taxa200.premissas_invalidas.some((item) => item.includes('taxa_fechamento_percentual')));
  assert.equal(taxa200.cpl_maximo_centavos, null);
  const negativa = agente.calculadoraEconomia({
    ticket_centavos: 10000, margem_percentual: -10, retencao_meses: 3,
    taxa_fechamento_percentual: 10, orcamento_teste_centavos: -500,
  });
  assert.equal(negativa.conta_fecha, false);
  assert.ok(negativa.premissas_invalidas.some((item) => item.includes('margem_percentual')));
  assert.ok(negativa.premissas_invalidas.some((item) => item.includes('orcamento_teste_centavos')));
  assert.equal(negativa.orcamento_teste_sugerido_centavos, null);
  const valida = agente.calculadoraEconomia({
    ticket_centavos: 38000, margem_percentual: 70, retencao_meses: 3,
    taxa_fechamento_percentual: 20, taxa_qualificacao_percentual: 40,
  });
  assert.equal(valida.conta_fecha, true);
  assert.equal(valida.premissas_validas, true);
  assert.equal(valida.ltgp_centavos, 79800);
});

test('frente B fadiga nao mescla contas e normaliza identidade', () => {
  const serie = [];
  for (const conta of ['conta-a', 'conta-b']) {
    for (let i = 0; i < 4; i += 1) {
      serie.push({
        data: `2026-12-1${i}`, plataforma: 'meta', conta,
        campanha: 'Campanha', anuncio: 'Anuncio', gasto_centavos: 1000,
        impressoes: 1000, cliques: i < 2 ? 100 : 10, leads: 1,
        frequencia: 5, comentarios_negativos: 3,
      });
    }
  }
  const fadiga = agente.detectorFadigaCriativo(serie);
  assert.equal(fadiga.grupos.length, 2);
  assert.deepEqual(fadiga.grupos.map((g) => g.conta).sort(), ['conta-a', 'conta-b']);
  const mesmaConta = agente.detectorFadigaCriativo([
    { data: '2026-12-10', plataforma: 'META', conta: 'Conta A', campanha: 'Campanha', anuncio: 'Anuncio', gasto_centavos: 1000, impressoes: 1000, cliques: 100, leads: 1 },
    { data: '2026-12-11', plataforma: 'meta', conta: 'conta-a', campanha: 'campanha', anuncio: 'anuncio', gasto_centavos: 1000, impressoes: 1000, cliques: 90, leads: 1 },
  ]);
  assert.equal(mesmaConta.grupos.length, 1);
  const conjuntos = agente.detectorFadigaCriativo([
    { data: '2026-12-10', plataforma: 'meta', conta: 'conta-a', campanha: 'Campanha', conjunto: 'Conjunto A', anuncio: 'Anuncio', gasto_centavos: 1000, impressoes: 1000, cliques: 100, leads: 1 },
    { data: '2026-12-11', plataforma: 'meta', conta: 'conta-a', campanha: 'Campanha', conjunto: 'Conjunto B', anuncio: 'Anuncio', gasto_centavos: 1000, impressoes: 1000, cliques: 90, leads: 1 },
  ]);
  assert.equal(conjuntos.grupos.length, 2);
});

test('frente B formato legitimo por conteudo provado', async () => {
  const csvGoogle = 'data;plataforma;campanha;gasto;impressoes;cliques;leads;conversas_qualificadas;vendas;receita\n2026-12-17;google;Busca;130,00;4200;170;17;8;2;760,00';
  const jsonGoogle = JSON.stringify([{
    data: '2026-12-17', plataforma: 'google', campanha: 'Busca',
    gasto_centavos: 13000, impressoes: 4200, cliques: 170, leads: 17,
    conversas_qualificadas: 8, vendas: 2, receita_centavos: 76000,
  }]);
  const casos = [
    ['xlsx', csvGoogle],
    ['application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', csvGoogle],
    ['text/plain', `relatorio exportado\n${csvGoogle}`],
    ['text/plain', `${csvGoogle.split('\n')[0]}\n${csvGoogle}`],
    ['application/xml', csvGoogle],
    ['text/xml', csvGoogle],
    ['application/vnd.ms-excel', jsonGoogle],
    ['application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', jsonGoogle],
  ];
  for (const [formato, conteudo] of casos) {
    const resultado = agente.importarTexto(conteudo, formato, 'google');
    assert.equal(resultado.metricas.length, 1, formato);
    assert.equal(resultado.erros.length, 0, formato);
  }
  const coleta = await agente.coletarTodas({
    google: { texto: csvGoogle, formato: 'xlsx' },
    meta: { fixture: [metricas[1]] },
    youtube: { texto: '<rows><row/></rows>', formato: 'application/xml' },
  });
  assert.equal(coleta.resultados.find((r) => r.plataforma === 'google').metricas.length, 1);
  assert.equal(coleta.resultados.find((r) => r.plataforma === 'meta').metricas.length, 1);
  assert.equal(coleta.resultados.find((r) => r.plataforma === 'youtube').status, 'erro_plataforma');
});

test('frente B documentos honestos, historico volta 2 e estado atual volta 3', () => {
  for (const arquivo of ['README.md', 'docs/QA-MATRIZ.md', 'docs/LISTA-MESTRA.md', 'docs/ARQUITETURA.md']) {
    const texto = fs.readFileSync(path.join(raiz, arquivo), 'utf8');
    assert.match(texto, /7 sim/, arquivo);
    assert.match(texto, /8 parcial/, arquivo);
    assert.equal(/15 sim/.test(texto), false, arquivo);
    assert.equal(/(?<!1)0 parcial/.test(texto), false, arquivo);
    assert.equal(texto.includes('\u2014'), false, arquivo);
  }
  const lista = fs.readFileSync(path.join(raiz, 'docs/LISTA-MESTRA-FRENTE-B-VOLTA2-2026-12-18.md'), 'utf8');
  assert.match(lista, /Frente B volta 2/);
  assert.match(lista, /4 sim, 11 parcial, 0 nao/);
});
