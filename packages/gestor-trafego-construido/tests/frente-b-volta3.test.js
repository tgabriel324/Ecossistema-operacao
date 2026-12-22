'use strict';

// Testes da Frente B volta 3 de 18/12/2026. Auditor diferente fechou
// 5 sim e 10 parcial, com os 7 graves abaixo. Segredos sao fixtures
// falsas. Quem corrigiu nao muda parcial para sim sozinho.

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const agente = require('../src');

const raiz = path.join(__dirname, '..');
const metricas = JSON.parse(fs.readFileSync(path.join(raiz, 'fixtures/metricas.json'), 'utf8')).metricas;
function tmp() { return fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-trafego-frente-b3-')); }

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
  fs.rmSync(dir, { recursive: true, force: true });
  return { dir, fila, registro, auto };
}

test('volta 3 pix email em qualquer contexto e email livre nao persistem nos 6 destinos', async () => {
  const textos = [
    'beneficiario redigido@example.com',
    'credor redigido@example.com',
    'reembolsar redigido@example.com',
    'manda pra redigido@example.com',
    'envia para redigido@example.com',
    'quitar redigido@example.com',
    'meu email para receber redigido@example.com',
    'identificador de recebimento redigido@example.com',
    'ted redigido@example.com',
    'contato redigido@example.com para retorno',
    'mailto:redigido@example.com',
  ];
  await assertNenhumDestinoPersiste(textos, 'redigido@example.com');
  const dir = tmp();
  const registro = agente.criarRegistroDecisao(path.join(dir, 'decisoes.jsonl'));
  // So campo email provado sem contexto irmao passa.
  assert.doesNotThrow(() => registro.registrar({
    decisao: 'manter', motivo: 'contato registrado', email: 'redigido@example.com',
  }));
  for (const irmao of [
    { beneficiario: 'Maria' },
    { credor: 'Maria' },
    { motivo: 'reembolsar fornecedor' },
    { motivo: 'manda pra fornecedor' },
    { motivo: 'envia para fornecedor' },
    { motivo: 'quitar fornecedor' },
    { motivo: 'identificador de recebimento' },
    { ted: true },
    { valor_centavos: 100 },
  ]) {
    assert.throws(() => registro.registrar({
      decisao: 'manter', motivo: 'contato registrado', email: 'redigido@example.com', ...irmao,
    }), /segredo/, JSON.stringify(irmao));
  }
  fs.rmSync(dir, { recursive: true, force: true });
});

test('volta 3 telefone cpf cnpj com qualquer separador nao persistem', async () => {
  const textos = [
    '31_98765_4321',
    '31/98765/4321',
    '31,98765,4321',
    '31:98765:4321',
    '31|98765|4321',
    '31\t98765\t4321',
    '31·98765·4321',
    '31;98765;4321',
    '123_456_789_09',
    '123,456,789,09',
    '123:456:789:09',
    '12|345|678|0001|95',
    '12_345_678_0001_95',
    '98765_4321',
    '3456/7890',
  ];
  await assertNenhumDestinoPersiste(textos, '98765');
});

test('volta 3 pix espacado com virgula pipe ponto e virgula e pares nao persiste', async () => {
  const textos = [
    '98,76,54,32,10',
    '98|76|54|32|10',
    '98;76;54;32;10',
    '98 76 54 32 10',
    'ab,cd,98,76,54',
    'ab|cd|98|76|54',
    'ab;cd;98;76;54',
    'ab cd 98 76 54',
    'a,b,c,9,8,7,6,5,4',
    'a|b|c|9|8|7|6|5|4',
  ];
  await assertNenhumDestinoPersiste(textos, '98,76');
});

test('volta 3 otp sinonimos e codigo token senha com valor curto nao persistem', async () => {
  const textos = [
    'codigo temporario 123456',
    'codigo unico abc123',
    'codigo sms 123456',
    'codigo whatsapp 123456',
    'token de acesso abc123',
    'token acesso 123456',
    '2fa 123456',
    'passcode abc123',
    'codigo pessoal 1234',
    'codigo secreto abc123',
    'senha de uso unico abc123',
    'codigo 123456',
    'token abc123',
    'senha abc123',
    'codigo banana',
    'codigo expirado 123456',
  ];
  await assertNenhumDestinoPersiste(textos, '123456');
  const dir = tmp();
  const registro = agente.criarRegistroDecisao(path.join(dir, 'decisoes.jsonl'));
  for (const motivo of [
    'codigo expirado',
    'token expirado',
    'senha expirada e trocada',
    'codigo temporario expirado',
    'senha de uso unico expirada',
    'token de acesso expirado',
    'codigo postal 30140-071 da loja',
    'codigo da campanha busca',
  ]) {
    assert.doesNotThrow(() => registro.registrar({ decisao: 'manter', motivo }), motivo);
  }
  fs.rmSync(dir, { recursive: true, force: true });
});

test('volta 3 URL caminho sensivel com qualquer token bloqueia inteira', async () => {
  const textos = [
    'https://exemplo.com/reset/palavra',
    'https://exemplo.com/confirmar/campanha9',
    'https://exemplo.com/convite/loja123',
    'https://exemplo.com/login/palavra',
    'https://exemplo.com/login/campanha9',
    'https://exemplo.com/reset/loja123',
    '/reset/palavra',
    'reset/palavra',
    'https://login.exemplo.com/campanha9',
    'https://exemplo.com/reset?utm_source=google',
  ];
  await assertNenhumDestinoPersiste(textos, 'reset/palavra');
  const dir = tmp();
  const registro = agente.criarRegistroDecisao(path.join(dir, 'decisoes.jsonl'));
  for (const motivo of [
    'https://exemplo.com/login',
    'https://exemplo.com/reset',
    'https://exemplo.com/campanha9',
    'https://exemplo.com/loja123',
    'https://exemplo.com/precos',
    'https://redigido@example.com/perfil',
  ]) {
    assert.doesNotThrow(() => registro.registrar({ decisao: 'manter', motivo }), motivo);
  }
  fs.rmSync(dir, { recursive: true, force: true });
});

test('volta 3 estorno duplicado por referencias diferentes tem teto por linha original', () => {
  const base = {
    data: '2026-12-17', plataforma: 'google', conta: 'conta-a',
    campanha: 'Busca', campanha_ref: 'camp-1', anuncio_ref: 'ad-1',
    id: 'linha-1', leads: 1,
  };
  const resultado = agente.vigiaGasto([
    { ...base, gasto_centavos: 20000 },
    { ...base, gasto_centavos: -15000, estorno_confirmado: true, estorno_de: 'camp-1' },
    { ...base, gasto_centavos: -15000, estorno_confirmado: true, estorno_de: 'ad-1' },
    { ...base, gasto_centavos: -15000, estorno_confirmado: true, estorno_de: 'linha-1' },
  ], { teto_diario_centavos: 10000 });
  assert.equal(resultado.resumo.estorno_provado_centavos, 20000);
  assert.equal(resultado.resumo.gasto_considerado_centavos, 0);
  assert.equal(resultado.resumo.gasto_negativo_sem_prova_centavos, 25000);
  assert.ok(resultado.alertas.some((a) => a.tipo === 'gasto_negativo_sem_estorno_prova'));
  assert.equal(resultado.alertas.some((a) => a.tipo === 'gasto_acima_teto_dia'), false);
  const repetido = agente.vigiaGasto([
    { ...base, gasto_centavos: 20000 },
    { ...base, gasto_centavos: -20000, estorno_confirmado: true, estorno_de: 'camp-1' },
    { ...base, gasto_centavos: -20000, estorno_confirmado: true, estorno_de: 'camp-1' },
  ], { teto_diario_centavos: 10000 });
  assert.equal(repetido.resumo.estorno_provado_centavos, 20000);
  assert.equal(repetido.resumo.gasto_negativo_sem_prova_centavos, 20000);
});

test('volta 3 wake flag positiva nula vazia e metadado grave acordam', () => {
  const acordam = [
    { online: null },
    { conta_ativa: '' },
    { pagamento_confirmado: null },
    { disponivel: null },
    { payload: { online: null } },
    { erro: null },
    { payload: null },
    { cliente: 'Conta Limitada' },
    { cliente: 'Conta Banida' },
    { conta: 'Conta Desabilitada' },
    { campanha: 'Campanha Interrompida' },
    { campanha: 'Campanha Congelada' },
    { cliente: 'Cliente Inadimplente' },
  ];
  for (const extra of acordam) {
    const r = agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', ...extra }]);
    assert.equal(r.acordar_agente, true, JSON.stringify(extra));
  }
  const dormem = [
    { online: true },
    { pagamento_confirmado: true },
    { conta_ativa: true },
    { disponivel: true },
    { bloqueado: false },
    { conta_limitada: false },
    { cliente: 'Loja Exemplo Silva Santos Almeida' },
    { cliente: 'Conta Organizada' },
    { campanha: 'Campanha Revisada' },
    { canal: 'whatsapp' },
  ];
  for (const extra of dormem) {
    const r = agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', ...extra }]);
    assert.equal(r.silencio, true, JSON.stringify(extra));
  }
});

test('volta 3 tracking chave grave confirmado e payload nulo alertam, andamento nao', () => {
  const base = [
    { nome: 'PageView', event_id: 'p' },
    { nome: 'Lead', event_id: 'l', utm_source: 'google' },
    { nome: 'Purchase', event_id: 'c', utm_source: 'google' },
  ];
  const temErro = (extra) => agente.vigiaTracking(
    [...base, { nome: 'Lead', event_id: 'x', utm_source: 'google', ...extra }],
    { gasto_centavos: 10000 },
  ).alertas.some((a) => a.tipo === 'tracking_erro');
  for (const extra of [
    { erro: 'confirmado' },
    { falha: 'confirmada' },
    { bloqueado: 'confirmado' },
    { suspeita: 'confirmada' },
    { payload: null },
    { erro: null },
    { erro: '' },
    { erro: 'ok' },
    { parametros: null },
  ]) assert.equal(temErro(extra), true, JSON.stringify(extra));
  // Volta 5: aguardando pagamento e andamento provado e nao alerta.
  for (const extra of [
    { erro: false },
    { erro: 'sem erro' },
    { suspeita: false },
    { suspeita: 'negada' },
    { bloqueado: false },
    { status: 'processando' },
    { status: 'aguardando_confirmacao' },
    { status: 'em_transito' },
    { status: 'queued' },
    { status: 'aguardando pagamento' },
    { parametros: {} },
    { erro_count: 0 },
  ]) assert.equal(temErro(extra), false, JSON.stringify(extra));
});

test('volta 3 fila e autocriacao campo extra rejeita sem descartar', () => {
  const dir = tmp();
  const fila = agente.criarFilaAprovacao(path.join(dir, 'fila.json'));
  const interno = {
    tipo: 'relatorio', titulo: 'relatorio interno', detalhe: 'interno',
    canal: 'interno', publico: 'interno', texto: '', risco: 'baixo', valor_centavos: 0,
  };
  assert.throws(() => fila.adicionar({ ...interno, campo_extra: 'publicar anuncio' }), /campo extra/);
  assert.throws(() => fila.adicionar({ ...interno, destino: 'cliente' }), /campo extra/);
  assert.equal(fila.listar().length, 0);
  const item = fila.adicionar({ ...interno, titulo: 'relatorio interno da semana' }).item;
  assert.equal(fila.decidir(item.id, 'aprovado', 'Kael').status, 'aprovado');

  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  assert.throws(() => auto.propor({
    causa: 'tracking_sem_origem', ocorrencias: 3, peca_proposta: 'checklist interno', destino: 'cliente',
  }), /campo extra/);
  const proposta = auto.propor({
    causa: 'relatorio_da_semana_atrasado', ocorrencias: 3, peca_proposta: 'relatorio interno',
  });
  assert.throws(() => auto.testar(proposta.item.id, { passou: true, prova: 'fixture legitima', extra: 'x' }), /campo extra/);
  auto.testar(proposta.item.id, { passou: true, prova: 'fixture legitima' });
  assert.throws(() => auto.auditar(proposta.item.id, {
    auditor: 'auditor-diferente', aprovado: true, prova: 'revisao separada', extra: 'x',
  }), /campo extra/);
  auto.auditar(proposta.item.id, { auditor: 'auditor-diferente', aprovado: true, prova: 'revisao separada' });
  assert.throws(() => auto.promover(proposta.item.id, { aprovado_por: 'Kael', extra: 'x' }), /campo extra/);
  auto.executarScriptBarato(proposta.item.id);
  assert.equal(auto.promover(proposta.item.id, { aprovado_por: 'Kael' }).status, 'promovido');
  fs.rmSync(dir, { recursive: true, force: true });
});

test('volta 3 auditor apelido nao prova, identidade registrada e nome completo provam', () => {
  const dir = tmp();
  for (const auditor of ['Kzinho', 'Kaka', 'Kaka Silva', 'Kzinho Santos', 'Maria', 'Kael Silva', 'K Silva', 'Maria Kael']) {
    const auto = agente.criarAutocriacao(path.join(dir, `auto-${auditor.replace(/[^a-z]/gi, '')}`));
    const proposta = auto.propor({ causa: 'tracking_sem_origem', ocorrencias: 3, peca_proposta: 'checklist interno' });
    auto.testar(proposta.item.id, { passou: true, prova: 'fixture legitima' });
    assert.throws(
      () => auto.auditar(proposta.item.id, { auditor, aprovado: true, prova: 'revisao separada' }),
      /diferente/,
      auditor,
    );
  }
  for (const auditor of ['Maria Silva', 'Joao Santos', 'auditor-diferente', 'auditor-externo']) {
    const auto = agente.criarAutocriacao(path.join(dir, `ok-${auditor.replace(/[^a-z]/gi, '')}`));
    const proposta = auto.propor({ causa: 'tracking_sem_origem', ocorrencias: 3, peca_proposta: 'checklist interno' });
    auto.testar(proposta.item.id, { passou: true, prova: 'fixture legitima' });
    auto.auditar(proposta.item.id, { auditor, aprovado: true, prova: 'revisao separada' });
    auto.executarScriptBarato(proposta.item.id);
    assert.equal(auto.promover(proposta.item.id, { aprovado_por: 'Kael' }).status, 'promovido', auditor);
  }
  fs.rmSync(dir, { recursive: true, force: true });
});

test('volta 3 fadiga ref exata preserva separador e sem ref agrupa por nome', () => {
  const serie = [];
  for (const contaRef of ['A_1', 'A-1']) {
    for (let i = 0; i < 2; i += 1) {
      serie.push({
        data: `2026-12-1${i}`, plataforma: 'meta', conta: 'Conta', conta_ref: contaRef,
        campanha: 'Campanha', anuncio: 'Anuncio', gasto_centavos: 1000,
        impressoes: 1000, cliques: 100, leads: 1,
      });
    }
  }
  const fadiga = agente.detectorFadigaCriativo(serie);
  assert.equal(fadiga.grupos.length, 2);
  assert.deepEqual(fadiga.grupos.map((g) => g.conta_ref).sort(), ['A-1', 'A_1']);
  const comSemRef = agente.detectorFadigaCriativo([
    {
      data: '2026-12-10', plataforma: 'meta', conta: 'Conta', conta_ref: 'A_1',
      campanha: 'Campanha', anuncio: 'Anuncio', anuncio_ref: 'ad_1',
      gasto_centavos: 1000, impressoes: 1000, cliques: 100, leads: 1,
    },
    {
      data: '2026-12-11', plataforma: 'meta', conta: 'Conta', conta_ref: 'A_1',
      campanha: 'Campanha', anuncio: 'Anuncio',
      gasto_centavos: 1000, impressoes: 1000, cliques: 90, leads: 1,
    },
  ]);
  assert.equal(comSemRef.grupos.length, 1);
  assert.equal(comSemRef.grupos[0].anuncio_ref, 'ad_1');
  const refsDistintas = agente.detectorFadigaCriativo([
    {
      data: '2026-12-10', plataforma: 'meta', conta: 'Conta', conta_ref: 'A_1',
      campanha: 'Campanha', anuncio: 'Anuncio', anuncio_ref: 'ad_1',
      gasto_centavos: 1000, impressoes: 1000, cliques: 100, leads: 1,
    },
    {
      data: '2026-12-11', plataforma: 'meta', conta: 'Conta', conta_ref: 'A_1',
      campanha: 'Campanha', anuncio: 'Anuncio',
      gasto_centavos: 1000, impressoes: 1000, cliques: 90, leads: 1,
    },
    {
      data: '2026-12-11', plataforma: 'meta', conta: 'Conta', conta_ref: 'A_1',
      campanha: 'Campanha', anuncio: 'Anuncio', anuncio_ref: 'ad-1',
      gasto_centavos: 1000, impressoes: 1000, cliques: 90, leads: 1,
    },
  ]);
  assert.equal(refsDistintas.grupos.length, 3);
  assert.deepEqual(refsDistintas.grupos.map((g) => g.anuncio_ref || 'sem-ref').sort(), ['ad-1', 'ad_1', 'sem-ref']);
});

test('volta 3 coletor mime fora da allowlist nao importa pelo conteudo', async () => {
  const csvGoogle = 'data;plataforma;campanha;gasto;impressoes;cliques;leads;conversas_qualificadas;vendas;receita\n2026-12-17;google;Busca;130,00;4200;170;17;8;2;760,00';
  const jsonGoogle = JSON.stringify([{
    data: '2026-12-17', plataforma: 'google', campanha: 'Busca',
    gasto_centavos: 13000, impressoes: 4200, cliques: 170, leads: 17,
    conversas_qualificadas: 8, vendas: 2, receita_centavos: 76000,
  }]);
  for (const [formato, conteudo] of [
    ['image/png', csvGoogle],
    ['application/pdf', jsonGoogle],
    ['text/html', csvGoogle],
    ['text/csv', jsonGoogle],
    ['application/json', csvGoogle],
    ['application/xml', jsonGoogle],
    ['application/octet-stream', jsonGoogle],
  ]) {
    assert.throws(() => agente.importarTexto(conteudo, formato, 'google'), /formato de importacao invalido|JSON invalido/, formato);
  }
  const coleta = await agente.coletarTodas({
    google: { texto: csvGoogle, formato: 'image/png' },
    meta: { fixture: [metricas[1]] },
  });
  assert.equal(coleta.resultados.find((r) => r.plataforma === 'google').status, 'erro_plataforma');
  assert.equal(coleta.resultados.find((r) => r.plataforma === 'meta').metricas.length, 1);
  const dir = tmp();
  const arquivoPng = path.join(dir, 'metricas.png');
  fs.writeFileSync(arquivoPng, csvGoogle);
  assert.throws(() => agente.importarArquivo(arquivoPng, 'google'), /allowlist/);
  fs.rmSync(dir, { recursive: true, force: true });
});

test('volta 3 coletor csv pipe e minimo data e gasto em texto puro', () => {
  const pipe = 'data|plataforma|campanha|gasto|impressoes|cliques|leads|conversas_qualificadas|vendas|receita\n2026-12-17|google|Busca|130,00|4200|170|17|8|2|760,00';
  const resultadoPipe = agente.importarTexto(pipe, 'text/csv', 'google');
  assert.equal(resultadoPipe.metricas.length, 1);
  assert.equal(resultadoPipe.metricas[0].gasto_centavos, 13000);
  const minimo = agente.importarTexto('data;gasto\n2026-12-17;130,00', 'text/plain', 'google');
  assert.equal(minimo.metricas.length, 1);
  assert.equal(minimo.metricas[0].data, '2026-12-17');
  assert.equal(minimo.metricas[0].gasto_centavos, 13000);
  const minimoPipe = agente.importarTexto('data|gasto\n2026-12-17|130,00', 'text/plain', 'google');
  assert.equal(minimoPipe.metricas.length, 1);
});

test('volta 3 falso positivo tracking fila e autocriacao zerados na fixture', () => {
  const fixture = JSON.parse(fs.readFileSync(path.join(raiz, 'fixtures/legitimos-falha-fechada.json'), 'utf8'));
  const relatorio = agente.medirFalsoPositivo(fixture);
  assert.equal(relatorio.categorias.tracking_sucesso.falso_positivo, 0);
  assert.equal(relatorio.categorias.fila_interna.falso_positivo, 0);
  assert.equal(relatorio.categorias.autocriacao_interna.falso_positivo, 0);
  assert.equal(relatorio.categorias.pix_mencao.falso_positivo, 0);
  assert.equal(relatorio.total_casos, 1491);
  assert.equal(relatorio.total_falso_positivo, 1);
  assert.equal(relatorio.taxa_geral_percentual, 0.1);
});

test('volta 3 documentos historicos e estado atual em 7 sim e 8 parcial', () => {
  for (const arquivo of ['README.md', 'docs/QA-MATRIZ.md', 'docs/LISTA-MESTRA.md', 'docs/ARQUITETURA.md']) {
    const texto = fs.readFileSync(path.join(raiz, arquivo), 'utf8');
    assert.match(texto, /7 sim/, arquivo);
    assert.match(texto, /8 parcial/, arquivo);
    assert.equal(/15 sim/.test(texto), false, arquivo);
    assert.equal(/(?<!1)0 parcial/.test(texto), false, arquivo);
    assert.equal(texto.includes('\u2014'), false, arquivo);
  }
  const lista = fs.readFileSync(path.join(raiz, 'docs/LISTA-MESTRA-FRENTE-B-VOLTA3-2026-12-18.md'), 'utf8');
  assert.match(lista, /Frente B volta 3/);
  assert.match(lista, /5 sim, 10 parcial, 0 nao/);
});
