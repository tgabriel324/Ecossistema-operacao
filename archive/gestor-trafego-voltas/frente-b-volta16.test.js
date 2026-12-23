'use strict';

// Testes da Frente B volta 16 de 18/12/2026. Auditor diferente da
// volta 15 fechou 7 sim e 8 parcial. Estrutura por conceito
// sensivel de categoria financeira e de autenticacao, complemento
// benigno so na cabeca certa, valor depois de frase benigna
// completa, URL informativa por conceito, ausencia por gramatica,
// receita por conceito sem virar contagem, numero por formato e
// tipo, e registro de toda regra liberadora incluindo regex,
// condicao e comparacao de texto. Segredos sao fixtures falsas.
// Quem corrigiu nao muda parcial para sim sozinho e nao declara
// conclusao total.

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const agente = require('../src');
const { textoContemSegredo, contemSegredo } = require('../src/utils');

const raiz = path.join(__dirname, '..');
const metricas = JSON.parse(fs.readFileSync(path.join(raiz, 'fixtures/metricas.json'), 'utf8')).metricas;
function tmp() { return fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-trafego-frente-b16-')); }
function lerTudo(dir) {
  if (!fs.existsSync(dir)) return '';
  return fs.readdirSync(dir, { withFileTypes: true }).map((entrada) => {
    const alvo = path.join(dir, entrada.name);
    return entrada.isDirectory() ? lerTudo(alvo) : fs.readFileSync(alvo, 'utf8');
  }).join('\n');
}
function importar(linha) {
  return agente.importarTexto(JSON.stringify([linha]), 'json', 'google');
}
const baseMetrica = { data: '2026-12-17', plataforma: 'google', gasto: 10 };

test('volta 16 cabeca sensivel nova com valor antes ou depois bloqueia, estado sem valor passa', () => {
  for (const cabeca of [
    'cvv', 'iban', 'transferencia', 'deposito', 'loan', 'payroll',
    'balance', 'certificado', 'salario', 'agencia', 'cheque',
    'emprestimo', 'financiamento', 'imposto', 'tributo', 'duplicata',
    'promissoria', 'withdrawal', 'mortgage', 'salary', 'tax',
    'certificate', 'dinheiro', 'nota fiscal', 'routing number',
    // Vizinhos novos do construtor, mesma categoria.
    'saque', 'hipoteca', 'remessa', 'renda', 'tarifa', 'certidao',
    'passaporte', 'swift', 'earnings', 'income', 'wage', 'fee',
  ]) {
    assert.equal(textoContemSegredo(`${cabeca} banana`), true, cabeca);
    assert.equal(textoContemSegredo(`${cabeca} abc123`), true, cabeca);
    assert.equal(textoContemSegredo(`banana ${cabeca}`), true, cabeca);
    assert.equal(textoContemSegredo(`${cabeca} expirado`), false, cabeca);
    assert.equal(textoContemSegredo(`${cabeca} expirado banana`), true, cabeca);
  }
  for (const texto of [
    'dados vinculados a transferencia banana',
    'transferencia expirado banana',
    'banana authorization', 'authorization banana',
    'banana chave privada', 'banana chave pix',
    'chave privada banana', 'chave pix banana',
  ]) assert.equal(textoContemSegredo(texto), true, texto);
  for (const campo of [
    'cvv', 'iban', 'transferencia', 'loan', 'balance', 'emprestimo',
    'salario', 'agencia', 'cheque', 'dinheiro', 'certificado',
    'imposto', 'withdrawal', 'mortgage', 'salary', 'tax',
    'certificate', 'deposito', 'payroll', 'nota_fiscal',
    'routing_number', 'saque', 'hipoteca',
  ]) {
    assert.ok(contemSegredo({ [campo]: 'banana' }), campo);
    assert.ok(contemSegredo({ [campo]: 'abc123' }), campo);
    assert.equal(contemSegredo({ [campo]: 'expirado' }), null, campo);
  }
  assert.ok(contemSegredo({ cvv: 123 }));
  assert.ok(contemSegredo({ iban: 123 }));
  assert.equal(contemSegredo({ salario: 100 }), null);
  assert.equal(contemSegredo({ balance: 100 }), null);
});

test('volta 16 complemento benigno so na cabeca certa e frase completa com valor bloqueia', () => {
  for (const texto of [
    'senha biblioteca', 'token biblioteca', 'saldo biblioteca',
    'cobranca biblioteca', 'checkout biblioteca', 'tokens biblioteca',
    'chave biblioteca', 'senha escola', 'token escola',
    'plano de saude banana', 'plano de saude abc123',
    // Vizinhos novos do construtor, mesma estrutura.
    'senha catalogo', 'token museu', 'saldo universidade',
    'checkout portal', 'cobranca arquivo',
  ]) assert.equal(textoContemSegredo(texto), true, texto);
  for (const texto of [
    'link biblioteca', 'url biblioteca', 'endereco biblioteca',
    'acesso biblioteca', 'acesso estadio', 'plano de saude',
    'sessao plenaria', 'sessao ordinaria', 'banco de sangue',
    'saldo devedor', 'comprovante de residencia', 'cartao pre pago',
    'conta de esgoto', 'sessao de fotos', 'carteira de habilitacao',
    'chave do armario', 'tokens font', 'tokens grade',
    // Vizinhos novos do construtor, mesma categoria.
    'sessao extraordinaria', 'conta de saneamento', 'chave da gaveta',
    'tokens fonte', 'acesso arena', 'imposto de renda',
    'transferencia bancaria', 'nota fiscal eletronica',
    'cheque especial', 'agencia bancaria', 'balance sheet',
  ]) {
    assert.equal(textoContemSegredo(texto), false, texto);
    assert.equal(textoContemSegredo(`${texto} banana`), true, texto);
    assert.equal(textoContemSegredo(`${texto} abc123`), true, texto);
  }
});

test('volta 16 segredo novo nao persiste nos 6 destinos', async () => {
  const dir = tmp();
  const fila = agente.criarFilaAprovacao(path.join(dir, 'fila.json'));
  const registro = agente.criarRegistroDecisao(path.join(dir, 'decisoes.jsonl'));
  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  for (const texto of [
    'cvv banana', 'transferencia abc123', 'banana chave privada',
    'senha biblioteca', 'plano de saude banana', 'loan banana',
  ]) {
    assert.throws(() => agente.relatorio(metricas, 'diario', { leitura: texto }), /segredo/, texto);
    assert.throws(() => fila.adicionar({ tipo: 'relatorio', titulo: 'relatorio interno', detalhe: texto, valor_centavos: 0 }), /segredo/, texto);
    assert.throws(() => registro.registrar({ decisao: 'manter', motivo: texto }), /segredo/, texto);
    assert.throws(() => agente.avaliarWake([{ id: 'w', tipo: 'erro', titulo: 'falha', detalhe: texto }]), /segredo/, texto);
    assert.throws(() => auto.propor({ causa: texto, ocorrencias: 3, peca_proposta: 'checklist interno' }), /segredo/, texto);
    const coleta = await agente.coletarTodas({
      google: { cliente: { buscarMetricas: async () => { throw new Error(`falha ${texto}`); } } },
      meta: { fixture: [metricas[1]] },
    });
    assert.equal(JSON.stringify(coleta).includes('banana'), false, texto);
    assert.equal(JSON.stringify(coleta).includes('abc123'), false, texto);
  }
  assert.equal(fila.listar().length, 0);
  assert.equal(registro.listar().length, 0);
  assert.equal(lerTudo(dir).includes('banana'), false);
  assert.equal(lerTudo(dir).includes('abc123'), false);
  fs.rmSync(dir, { recursive: true, force: true });
});

test('volta 16 URL informativa por conceito, query publica e topico publico passa', () => {
  const url = (caminho) => textoContemSegredo(`https://exemplo.com/${caminho}`);
  for (const caminho of [
    'comunidade/fatura', 'forum/boleto', 'escola/fatura', 'curso/boleto',
    'base-conhecimento/boleto', 'knowledge/boleto', 'tutorial/boleto',
    'wiki/fatura', 'documentacao/boleto', 'central-ajuda/boleto',
    'manual/boleto', 'guia/fatura', 'faq/boleto', 'ajuda/boleto',
    'suporte/boleto', 'precos?plano=mensal', 'faq?tema=boleto',
    'carreiras', 'imprensa', 'trabalhe-conosco', 'empresa/imprensa',
    // Vizinhos novos do construtor, mesmo conceito.
    'comunidade/boleto', 'forum/fatura', 'escola/boleto',
    'knowledge-base/boleto', 'ajuda?topico=boleto',
    'suporte?assunto=fatura', 'planos?periodo=mensal', 'vagas',
    'blog/carreira',
  ]) assert.equal(url(caminho), false, caminho);
  for (const caminho of [
    'loja/fatura', 'loja/boleto', 'site/boleto', 'empresa/fatura',
    'comunidade/boleto/banana', 'forum/boleto/abc123',
    'precos?plano=banana', 'faq?tema=banana', 'faq?tema=abc123',
    'faq?tema=senha', 'imprensa/abc123', 'base/boleto',
    // Vizinhos novos do construtor, comercial e token depois.
    'vitrine/fatura', 'produtos/boleto', 'escola/fatura/abc123',
  ]) assert.equal(url(caminho), true, caminho);
});

test('volta 16 coletor receita por conceito mapeia sem virar contagem', () => {
  for (const campo of [
    'vendas_brutas', 'gross_sales', 'net_sales',
    'income', 'earnings', 'sales_total', 'total_sales', 'basket_value',
    'cart_value', 'valor_carrinho', 'checkout_revenue', 'vendas_liquidas',
    // Vizinhos novos do construtor, mesmo conceito.
    'renda_total', 'basket_total', 'valor_cesta',
    'vendas_total', 'total_vendas',
  ]) {
    const resultado = importar({ ...baseMetrica, [campo]: 100 });
    assert.equal(resultado.erros.length, 0, campo);
    assert.equal(resultado.metricas[0].receita_centavos, 10000, campo);
    assert.equal(resultado.metricas[0].vendas, 0, campo);
  }
  for (const campo of ['payment_value', 'valor_pagamento', 'pagamento_total']) {
    assert.equal(importar({ ...baseMetrica, [campo]: 100 }).erros.length, 1, campo);
  }
  for (const campo of ['amount_paid', 'total_paid', 'valor_pago', 'paid_amount']) {
    const resultado = importar({ ...baseMetrica, [campo]: 100 });
    assert.equal(resultado.erros.length, 0, campo);
    assert.equal(resultado.metricas[0].metricas_extras.pagamento_realizado_centavos, -10000, campo);
    assert.equal(resultado.metricas[0].receita_centavos, null, campo);
  }
  for (const campo of ['valor_recebido', 'amount_received', 'total_received']) {
    const resultado = importar({ ...baseMetrica, [campo]: 100 });
    assert.equal(resultado.erros.length, 0, campo);
    assert.equal(resultado.metricas[0].metricas_extras.pagamento_recebido_centavos, 10000, campo);
    assert.equal(resultado.metricas[0].receita_centavos, null, campo);
  }
  const funil = importar({ ...baseMetrica, initiate_checkout: 100 });
  assert.equal(funil.erros.length, 0);
  assert.equal(funil.metricas[0].metricas_extras.initiate_checkout, 100);
  assert.equal(funil.metricas[0].receita_centavos, null);
  const contagem = importar({ ...baseMetrica, vendas_totais: 100, pedidos_pagos: 3 });
  assert.equal(contagem.metricas[0].vendas, 100);
  const divergente = importar({ ...baseMetrica, receita: 100, sales_total: 200 });
  assert.equal(divergente.metricas.length, 0);
  assert.match(divergente.erros[0].erro, /receita duplicada divergente/);
  const invalido = importar({ ...baseMetrica, checkout_revenue: 'abc' });
  assert.equal(invalido.metricas.length, 0);
  assert.match(invalido.erros[0].erro, /valor invalido/);
  assert.equal(JSON.stringify(invalido).includes('abc'), false);
});

test('volta 16 coletor numero por formato e tipo nao muda magnitude', () => {
  assert.equal(importar({ data: '2026-12-17', plataforma: 'google', gasto: '0.123' }).metricas[0].gasto_centavos, 12);
  assert.equal(importar({ ...baseMetrica, receita: '0.123' }).metricas[0].receita_centavos, 12);
  assert.equal(importar({ ...baseMetrica, cpc: '1.234' }).metricas[0].metricas_extras.cpc, 1.234);
  assert.equal(importar({ ...baseMetrica, cpm: '12.345' }).metricas[0].metricas_extras.cpm, 12.345);
  // Vizinhos novos do construtor, mesmo formato e tipo.
  assert.equal(importar({ ...baseMetrica, cpl: '2.345' }).metricas[0].metricas_extras.cpl, 2.345);
  assert.equal(importar({ ...baseMetrica, cpc_medio: '1.234' }).metricas[0].metricas_extras.cpc, 1.234);
  assert.equal(importar({ data: '2026-12-17', plataforma: 'google', gasto: '1.234' }).metricas[0].gasto_centavos, 123400);
  assert.equal(importar({ ...baseMetrica, impressoes: '1.234' }).metricas[0].impressoes, 1234);
  assert.equal(importar({ ...baseMetrica, receita: '1.234,56' }).metricas[0].receita_centavos, 123456);
  assert.equal(importar({ ...baseMetrica, ctr: '1.234' }).metricas[0].metricas_extras.ctr, 1.234);
  for (const [campo, valor] of [['impressoes', '1.5'], ['impressoes', '1,5'], ['cliques', '2,5'], ['vendas', 1.5]]) {
    const resultado = importar({ ...baseMetrica, [campo]: valor });
    assert.equal(resultado.metricas.length, 0, `${campo} ${valor}`);
    assert.match(resultado.erros[0].erro, /contagem fracionaria/, `${campo} ${valor}`);
  }
});

test('volta 16 wake ausencia por gramatica e social dorme igual nos tres campos', () => {
  const frases = [
    'nada consta', 'sem incidentes', 'zero incidentes', 'sem movimento',
    'nenhum incidente', 'sem qualquer mudanca', 'zero erros',
    'sem falha alguma', 'lanche equipe',
    // Vizinhos novos do construtor, mesma gramatica.
    'nenhuma ocorrencia', 'sem pendencias', 'zero falhas',
    'nao ha incidentes', 'nada ocorreu', 'sem reclamacoes',
    'incidentes zero', 'festa equipe', 'recesso equipe',
  ];
  for (const frase of frases) {
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: frase }]).acordar_agente, false, frase);
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', decisao: frase }]).acordar_agente, false, frase);
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', decisao: [frase] }]).acordar_agente, false, frase);
  }
  for (const frase of [
    'sem incidentes cliente quente', 'lanche equipe erro', 'nenhum',
    'zero erros e falha', 'sem movimento bloqueio',
  ]) {
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: frase }]).acordar_agente, true, frase);
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', decisao: frase }]).acordar_agente, true, frase);
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', decisao: [frase] }]).acordar_agente, true, frase);
  }
});

test('volta 16 tracking ator coletivo e objeto operacional nao alerta', () => {
  const base = [
    { nome: 'PageView', event_id: 'p' },
    { nome: 'Lead', event_id: 'l', utm_source: 'google' },
    { nome: 'Purchase', event_id: 'c', utm_source: 'google' },
  ];
  const alerta = (status) => agente.vigiaTracking(
    [...base, { nome: 'Lead', event_id: 'x', utm_source: 'google', status }],
    { gasto_centavos: 10000 },
  ).alertas.some((item) => item.tipo === 'tracking_erro');
  for (const status of [
    'aguardando aprovacao lideranca', 'aguardando aprovacao shareholders',
    'aguardando aprovacao executives', 'conferencia nota cliente',
    'rota entrega cliente', 'despacho pedido', 'estoque produto',
    // Vizinhos novos do construtor, mesma categoria.
    'pending shareholder approval', 'awaiting executive approval',
    'rota coleta cliente', 'despacho encomenda',
    'em conferencia nota fiscal cliente',
  ]) assert.equal(alerta(status), false, status);
  for (const status of [
    'aguardando feedback banana', 'aguardando aprovacao lideranca erro',
    'estoque produto bloqueado', 'despacho pedido recusado',
  ]) assert.equal(alerta(status), true, status);
});

test('volta 16 registro de toda regra liberadora incluindo regex condicao e comparacao', () => {
  const registro = JSON.parse(fs.readFileSync(path.join(raiz, 'docs/REGISTRO-CONJUNTOS.json'), 'utf8'));
  const varredura = agente.varrerConjuntos(raiz);
  assert.deepEqual(varredura, registro);
  assert.ok(registro.total > 3000, `total ${registro.total}`);
  for (const tipo of [
    'set', 'map', 'lista', 'objeto', 'objeto_geral', 'regex',
    'teste_regex', 'comparacao_texto', 'includes_texto', 'condicao',
    'ternario', 'funcao',
  ]) assert.ok(registro.por_tipo[tipo] > 0, tipo);
  const ids = new Set(registro.conjuntos.map((item) => item.id));
  assert.equal(ids.size, registro.conjuntos.length);
  const sequencias = registro.conjuntos.find((item) => item.contexto === 'sequenciasPublicasProvadas' && item.tipo === 'set');
  assert.equal(sequencias.classificacao, 'derivado_de_liberador');
  for (const item of registro.conjuntos) {
    assert.ok(item.escopo && item.dono && item.prova && item.teste && item.motivo, item.id);
    assert.ok(Number.isInteger(item.linha) && item.linha >= 1, item.id);
    assert.ok(Number.isInteger(item.contagem_textos), item.id);
    assert.match(item.hash_sha256, /^[a-f0-9]{64}$/, item.id);
    if (item.classificacao === 'nao_liberador') assert.ok(item.motivo.length > 30, item.id);
  }
  assert.ok(new Set(registro.conjuntos.map((item) => item.prova)).size > 1000);
  assert.ok(new Set(registro.conjuntos.map((item) => item.motivo)).size > 100);
  const docExcecoes = fs.readFileSync(path.join(raiz, 'docs/EXCECOES-PROVADAS.md'), 'utf8');
  for (const nome of agente.CONSTANTES_LIBERADORAS_REGISTRADAS) {
    assert.ok(docExcecoes.includes(nome), `constante fora do registro ${nome}`);
  }
  for (const excecao of agente.EXCECOES_PROVADAS) {
    assert.ok(docExcecoes.includes(`| ${excecao.nome} | ${excecao.escopo} | ${excecao.dono} | ${excecao.teste} | ${excecao.registro} |`), excecao.nome);
  }
  const linhasTabela = docExcecoes.split('\n').filter((linha) => linha.startsWith('| ') && !linha.startsWith('| Excecao') && !linha.startsWith('|---'));
  assert.equal(linhasTabela.length, agente.EXCECOES_PROVADAS.length);
});

test('volta 16 falso positivo medido na fixture ampliada e documentos honestos', () => {
  const fixture = JSON.parse(fs.readFileSync(path.join(raiz, 'fixtures/legitimos-falha-fechada.json'), 'utf8'));
  const relatorio = agente.medirFalsoPositivo(fixture);
  assert.equal(relatorio.total_casos, 1491);
  assert.equal(relatorio.total_falso_positivo, 1);
  assert.equal(relatorio.taxa_geral_percentual, 0.1);
  assert.equal(relatorio.categorias.segredo_legitimo.total, 636);
  assert.equal(relatorio.categorias.segredo_legitimo.falso_positivo, 1);
  assert.equal(relatorio.categorias.wake_inofensivo.total, 238);
  assert.equal(relatorio.categorias.wake_inofensivo.falso_positivo, 0);
  assert.equal(relatorio.categorias.tracking_sucesso.total, 341);
  assert.equal(relatorio.categorias.tracking_sucesso.falso_positivo, 0);
  assert.equal(relatorio.categorias.formato_legitimo.total, 205);
  assert.equal(relatorio.categorias.formato_legitimo.falso_positivo, 0);
  for (const arquivo of [
    'README.md', 'docs/QA-MATRIZ.md', 'docs/ARQUITETURA.md',
    'docs/EXCECOES-PROVADAS.md', 'docs/FALSO-POSITIVO-FALHA-FECHADA.md',
    'docs/LISTA-MESTRA.md', 'docs/LISTA-MESTRA-FRENTE-B-VOLTA16-2026-12-18.md',
  ]) {
    const texto = fs.readFileSync(path.join(raiz, arquivo), 'utf8');
    assert.ok(texto.includes('volta 16'), arquivo);
    assert.ok(texto.includes('volta 15'), arquivo);
    assert.ok(texto.includes('7 sim, 8 parcial, 0 nao'), arquivo);
    assert.equal(texto.includes('\u2014'), false, arquivo);
  }
});
