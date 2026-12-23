'use strict';

// Testes da Frente B volta 5 de 18/12/2026. Auditor diferente fechou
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
function tmp() { return fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-trafego-frente-b5-')); }
function lerTudo(dir) {
  if (!fs.existsSync(dir)) return '';
  return fs.readdirSync(dir, { withFileTypes: true }).map((entrada) => {
    const alvo = path.join(dir, entrada.name);
    return entrada.isDirectory() ? lerTudo(alvo) : fs.readFileSync(alvo, 'utf8');
  }).join('\n');
}

test('volta 5 segredo espacado, digito invisivel, igual, quebra, rot13 e invertido', () => {
  const bloqueiam = [
    's_e_n_h_a abc123', 's=e=n=h=a abc123',
    '123\u200d456\u200d78', '123\u200c456\u200c78',
    '123\u00ad456\u00ad78', '123\u0301456\u030178',
    '123=456=78', 'palavra passe abc123', 'palavra-passe banana',
    'codigo\nabc123', 'codigo:\nabc123', 'codigo\nbanana',
    'register/palavra', 'login/ajuda#palavra',
    'fraun abc123', 'gbxra banana', 'pbqvtb banana', 'cnffjbeq banana',
    'ahnes banana', 'nekot banana', 'ogidoc banana', 'drowssap banana',
  ];
  for (const texto of bloqueiam) assert.equal(textoContemSegredo(texto), true, texto);
  // Campo inventado com centavos ou percentual nao libera agrupado.
  assert.ok(contemSegredo({ xyz_centavos: '123=456=78' }));
  assert.ok(contemSegredo({ xyz_percentual: '123 456 78' }));
  assert.ok(contemSegredo({ xyz_centavos: '123.456.789-09' }));
  // So campo numerico do dominio provado exato libera agrupado.
  assert.equal(contemSegredo({ valor_centavos: '123=456=78' }), null);
  assert.equal(contemSegredo({ margem_percentual: '123 456 78' }), null);
  assert.ok(contemSegredo({ valor_centavos: '123.456.789-09' }));
});

test('volta 5 email so em objeto de contato provado sem irmao fora da allowlist', () => {
  const email = 'redigido@example.com';
  const irmaos = [
    'fatura', 'estorno', 'saque', 'parcela', 'mensalidade', 'comissao',
    'salario', 'despesa', 'lucro', 'investimento', 'emprestimo',
    'credito', 'debito', 'juros', 'multa', 'vencimento', 'contrato',
    'proposta', 'nota_fiscal', 'pagador', 'remetente', 'sacado',
    'cedente', 'devedor', 'contratante', 'representante', 'afiliado',
    'vendedor', 'comprador', 'dono', 'socio', 'parceiro', 'lead',
    'documento', 'endereco',
  ];
  for (const irmao of irmaos) {
    assert.ok(contemSegredo({ email, [irmao]: 'x' }), irmao);
  }
  for (const motivo of ['cliente', 'Maria', 'contato loja', 'para receber', 'estornar', 'sacar']) {
    assert.ok(contemSegredo({ email, motivo }), motivo);
  }
  assert.equal(contemSegredo({ email }), null);
  assert.equal(contemSegredo({ email, telefone: '11999998888' }), null);
  assert.equal(contemSegredo({ contato: { email, telefone: '11999998888' } }), null);
  assert.equal(contemSegredo({ decisao: 'manter', motivo: 'contato registrado', email }), null);
  assert.ok(contemSegredo({ contato: { email }, fatura: 'x' }));
});

test('volta 5 codigo por sinonimo novo com valor bloqueia em texto e campo', () => {
  const contextos = [
    'chave de seguranca', 'palavra passe', 'frase secreta', 'verificador',
    'validador', 'cupom', 'voucher', 'access key', 'security key',
    'chave temporaria', 'chave unica', 'numero secreto', 'pass phrase',
    'secret word',
  ];
  for (const contexto of contextos) {
    assert.equal(textoContemSegredo(`${contexto} abc123`), true, contexto);
    assert.equal(textoContemSegredo(`${contexto} banana`), true, contexto);
    assert.ok(contemSegredo({ [contexto.replaceAll(' ', '_')]: 'banana' }), contexto);
    assert.equal(contemSegredo({ [contexto.replaceAll(' ', '_')]: 'expirado' }), null, contexto);
  }
  for (const texto of [
    'fator risco alto', 'fator de risco alto', 'codigo produto azul',
    'codigo do produto azul', 'cupom expirado', 'palavra passe expirada',
  ]) assert.equal(textoContemSegredo(texto), false, texto);
});

test('volta 5 URL rota restrita com token bloqueia e produto azul passa', () => {
  const rotas = [
    'register', 'confirm-email', 'payment', 'checkout', 'contrato',
    'proposta', 'orcamento', 'documento', 'arquivo', 'private',
    'privado', 'admin', 'painel', 'dashboard', 'conta', 'perfil',
    'usuario', 'cliente',
  ];
  for (const rota of rotas) {
    assert.equal(textoContemSegredo(`https://exemplo.com/${rota}/palavra`), true, rota);
    assert.equal(textoContemSegredo(`${rota}/palavra`), true, rota);
  }
  for (const url of [
    'https://exemplo.com/magic-link/ajuda',
    'https://exemplo.com/login/ajuda#palavra',
    'https://palavra.exemplo.com/reset',
    'https://redigido@example.com/reset',
    'palavra/reset',
  ]) assert.equal(textoContemSegredo(url), true, url);
  for (const url of [
    'https://exemplo.com/produto/azul',
    'https://exemplo.com/login/ajuda',
    'https://exemplo.com/reset/senha',
    'https://exemplo.com/confirmar/email',
    'https://redigido@example.com/perfil',
    'https://exemplo.com/conta/ajuda',
    'conta-corrente',
    'cliente-novo',
  ]) assert.equal(textoContemSegredo(url), false, url);
});

test('volta 5 segredo novo nao persiste nos 6 destinos', async () => {
  const dir = tmp();
  const fila = agente.criarFilaAprovacao(path.join(dir, 'fila.json'));
  const registro = agente.criarRegistroDecisao(path.join(dir, 'decisoes.jsonl'));
  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  const texto = 'palavra passe abc123';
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

test('volta 5 wake metadado nulo vazio e adjetivo negativo acordam, legitimo dorme', () => {
  const wake = (extra) => agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', ...extra }]).acordar_agente;
  const campos = [
    'cliente', 'conta', 'campanha', 'plataforma', 'origem', 'canal',
    'regiao', 'titulo', 'detalhe', 'mensagem', 'status', 'estado',
    'resultado',
  ];
  for (const campo of campos) {
    for (const valor of [null, '', {}, [null]]) {
      assert.equal(wake({ [campo]: valor }), true, `${campo} ${JSON.stringify(valor)}`);
    }
  }
  for (const conta of [
    'Conta Oculta', 'Conta Triste', 'Conta Pobre', 'Conta Fria',
    'Conta Debil', 'Conta Fragil', 'Conta Exposta',
  ]) assert.equal(wake({ conta }), true, conta);
  for (const titulo of [
    'feriado nacional', 'equipe folga', 'equipe ferias',
    'equipe treinamento', 'equipe integracao',
  ]) assert.equal(wake({ titulo }), false, titulo);
  assert.equal(wake({ criado: true }), false);
  assert.equal(wake({ conta: 'Cliente Almeida' }), false);
  assert.equal(wake({ conta: 'Conta Corrente' }), false);
  assert.equal(wake({ cliente: 'Cliente Novo' }), false);
  assert.equal(wake({ cliente: 'Cliente Antigo' }), false);
});

test('volta 5 tracking negacao de resolucao e metadado nulo alertam, andamento nao', () => {
  const base = [
    { nome: 'PageView', event_id: 'p' },
    { nome: 'Lead', event_id: 'l', utm_source: 'google' },
    { nome: 'Purchase', event_id: 'c', utm_source: 'google' },
  ];
  const alerta = (extra) => agente.vigiaTracking(
    [...base, { nome: 'Lead', event_id: 'x', utm_source: 'google', ...extra }],
    { gasto_centavos: 10000 },
  ).alertas.some((item) => item.tipo === 'tracking_erro');
  for (const status of [
    'erro nao resolvido', 'erro nao liberado', 'bloqueado nao liberado',
    'falha nao sanada', 'erro nao corrigido',
  ]) assert.equal(alerta({ status }), true, status);
  assert.equal(alerta({ resolvido: 'nao' }), true);
  assert.equal(alerta({ resolvido: false }), true);
  assert.equal(alerta({ erro: 'nao resolvido' }), true);
  const metadados = [
    'cliente', 'campanha', 'conta', 'plataforma', 'valor', 'moeda',
    'produto', 'sku', 'referencia', 'url', 'evento', 'event_id',
  ];
  for (const campo of metadados) {
    for (const valor of [null, '']) {
      assert.equal(alerta({ [campo]: valor }), true, `${campo} ${JSON.stringify(valor)}`);
    }
  }
  for (const campo of ['parametros', 'utm', 'query', 'atribuicao']) {
    assert.equal(alerta({ [campo]: [] }), true, campo);
  }
  for (const status of [
    'em andamento', 'progresso', 'in progress', 'aguardando pagamento',
    'em analise', 'revisao', 'agendado', 'programado', 'criado',
    'gerado', 'iniciado', 'started', 'received', 'sent', 'successful',
    'succeeded', 'passed', 'enabled', 'habilitado', 'scheduled',
  ]) assert.equal(alerta({ status }), false, status);
});

test('volta 5 autocriacao antes depois objeto estrito e auditor nome legitimo', () => {
  const dir = tmp();
  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  for (const valor of ['texto', 123, true, []]) {
    assert.throws(() => auto.propor({
      causa: 'tracking_sem_origem', ocorrencias: 3,
      peca_proposta: 'checklist interno', antes: valor,
    }), /tipo invalido/, `antes ${JSON.stringify(valor)}`);
    assert.throws(() => auto.propor({
      causa: 'tracking_sem_origem', ocorrencias: 3,
      peca_proposta: 'checklist interno', depois: valor,
    }), /tipo invalido/, `depois ${JSON.stringify(valor)}`);
  }
  const proposta = auto.propor({
    causa: 'tracking_sem_origem', ocorrencias: 3,
    peca_proposta: 'checklist interno', antes: { ocorrencias: 3 },
  }).item;
  auto.testar(proposta.id, { passou: true, prova: 'fixture legitima' });
  for (const auditor of ['Kaito Silva', 'Kaela Silva']) {
    const dirAuditor = tmp();
    const autoAuditor = agente.criarAutocriacao(path.join(dirAuditor, 'auto'));
    const item = autoAuditor.propor({
      causa: 'tracking_sem_origem', ocorrencias: 3, peca_proposta: 'checklist interno',
    }).item;
    autoAuditor.testar(item.id, { passou: true, prova: 'fixture legitima' });
    assert.equal(
      autoAuditor.auditar(item.id, { auditor, aprovado: true, prova: 'revisao separada' }).status,
      'aguardando_promocao',
      auditor,
    );
    fs.rmSync(dirAuditor, { recursive: true, force: true });
  }
  assert.throws(
    () => auto.auditar(proposta.id, { auditor: 'Kael Silva', aprovado: true, prova: 'revisao' }),
    /diferente/,
  );
  fs.rmSync(dir, { recursive: true, force: true });
});

test('volta 5 fadiga ref distinta e tipo invalido nao mesclam ausencia', () => {
  const linha = (extra) => ({
    data: '2026-12-10', plataforma: 'meta', conta: 'Conta', conta_ref: 'A1',
    campanha: 'Campanha', campanha_ref: 'C1', conjunto: 'Conjunto',
    conjunto_ref: 'S1', anuncio: 'Anuncio', gasto_centavos: 1000,
    impressoes: 1000, cliques: 100, leads: 1, ...extra,
  });
  for (const ref of ['00', false, {}, [], true]) {
    const resultado = agente.detectorFadigaCriativo([
      linha({ anuncio_ref: ref }),
      linha({ data: '2026-12-11' }),
      linha({}),
      linha({ data: '2026-12-11', anuncio_ref: ref }),
    ]);
    assert.equal(resultado.grupos.length, 2, JSON.stringify(ref));
  }
  assert.equal(agente.detectorFadigaCriativo([
    linha({ anuncio_ref: 'ad1' }),
    linha({ data: '2026-12-11' }),
  ]).grupos.length, 1);
});

test('volta 5 coletor ndjson bom, cabecalhos novos e separador dois pontos', () => {
  const casos = [
    ['application/x-ndjson', '\uFEFF{"data":"2026-12-17","plataforma":"google","campanha":"Busca","gasto":10}\n{"data":"2026-12-18","plataforma":"google","campanha":"Busca","gasto":20}', 2, 1000],
    ['text/csv', 'Date;Amount spent (BRL)\n2026-12-17;10', 1, 1000],
    ['text/csv', 'Dia;Valor usado (R$)\n2026-12-17;10', 1, 1000],
    ['text/csv', 'Date;Cost in BRL\n2026-12-17;10', 1, 1000],
    ['text/csv', 'Data;Despesa\n2026-12-17;10', 1, 1000],
    ['text/csv', 'data:plataforma:campanha:gasto\n2026-12-17:google:Busca:10', 1, 1000],
    ['text/csv', 'Date:Amount spent (BRL)\n2026-12-17:10', 1, 1000],
  ];
  for (const [formato, conteudo, total, gasto] of casos) {
    const resultado = agente.importarTexto(conteudo, formato, 'google');
    assert.equal(resultado.metricas.length, total, conteudo);
    assert.equal(resultado.metricas[0].gasto_centavos, gasto, conteudo);
    assert.equal(resultado.erros.length, 0, conteudo);
  }
});

test('volta 5 fila resumo interno diario aprova com Kael', () => {
  const dir = tmp();
  const fila = agente.criarFilaAprovacao(path.join(dir, 'fila.json'));
  const item = fila.adicionar({
    tipo: 'relatorio', titulo: 'resumo interno diario', detalhe: 'interno',
    canal: 'interno', publico: 'interno', texto: '', risco: 'baixo',
    valor_centavos: 0,
  }).item;
  assert.equal(fila.decidir(item.id, 'aprovado', 'Kael').status, 'aprovado');
  fs.rmSync(dir, { recursive: true, force: true });
});

test('volta 5 falso positivo medido na fixture expandida', () => {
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

test('volta 5 documentos honestos em 7 sim e 8 parcial com sim nomeados', () => {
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
    path.join(raiz, 'docs/LISTA-MESTRA-FRENTE-B-VOLTA5-2026-12-18.md'),
    'utf8',
  );
  assert.match(lista, /Frente B volta 5/);
  assert.match(lista, /6 sim, 9 parcial, 0 nao/);
  assert.equal(lista.includes('\u2014'), false);
  const matriz = fs.readFileSync(path.join(raiz, 'docs/QA-MATRIZ.md'), 'utf8');
  for (const sim of [
    'Vigia de gasto: sim', 'Classificador de lead: sim',
    'Calculadora de economia: sim', 'Matar, manter e escalar: sim',
    'Detector de pagina fraca: sim',
    'Integracao com cerebro e modulo existente: sim',
  ]) assert.ok(matriz.includes(sim), sim);
});
