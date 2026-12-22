'use strict';

// Testes da Frente B volta 15 de 18/12/2026. Auditor diferente da
// volta 14 fechou 7 sim e 8 parcial. Estrutura por taxonomia de
// conceito bilingue por radical, complemento benigno por
// categoria, formato numerico brasileiro por tipo de campo, ordem
// inglesa no tracking e varredura de todo conjunto liberador no
// codigo independente do nome. Segredos sao fixtures falsas. Quem
// corrigiu nao muda parcial para sim sozinho e nao declara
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
function tmp() { return fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-trafego-frente-b15-')); }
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

test('volta 15 taxonomia cabeca sensivel nova com valor bloqueia, estado sem valor passa', () => {
  for (const contexto of [
    'dados atinentes a cobranca', 'informacoes concernentes ao checkout',
    'details pertaining to billing', 'dados sobre faturamento',
    'data regarding signin', 'cobranca', 'checkout', 'boleto', 'extrato',
    'comprovante', 'recibo', 'credito', 'saldo', 'vault',
    // Vizinhos novos do construtor, mesma taxonomia por radical.
    'dados referentes a cobrancas', 'informacoes sobre checkout',
    'details about invoicing', 'dados de faturamentos', 'data about signup',
    'charge', 'statement', 'receipt', 'cofre', 'debito', 'invoice',
    'dados atinentes a boleto', 'informacoes concernentes ao extrato',
  ]) {
    assert.equal(textoContemSegredo(`${contexto} banana`), true, contexto);
    assert.equal(textoContemSegredo(`${contexto} abc123`), true, contexto);
    assert.equal(textoContemSegredo(`${contexto} expirado`), false, contexto);
    assert.equal(textoContemSegredo(`${contexto} expirado banana`), true, contexto);
  }
  assert.equal(textoContemSegredo('dados atinentes a cobranca expirado banana'), true);
  assert.equal(textoContemSegredo('billing cycle cancelled'), false);
  assert.equal(textoContemSegredo('billing cycle cancelled banana'), true);
  assert.equal(textoContemSegredo('banana cobranca'), true);
  for (const campo of ['cobranca', 'checkout', 'billing', 'faturamento', 'signin', 'boleto', 'extrato', 'saldo', 'vault', 'recibo', 'comprovante']) {
    assert.ok(contemSegredo({ [campo]: 'banana' }), campo);
    assert.ok(contemSegredo({ [campo]: 'abc123' }), campo);
    assert.equal(contemSegredo({ [campo]: 'expirado' }), null, campo);
    if (campo !== 'vault') assert.equal(contemSegredo({ [campo]: 100 }), null, campo);
  }
  assert.ok(contemSegredo({ cobranca_status: 'banana' }));
  assert.equal(contemSegredo({ cobranca_status: 'expirado' }), null);
  assert.equal(contemSegredo({ checkout_value: 100 }), null);
  assert.equal(contemSegredo({ saldo_centavos: 100 }), null);
});

test('volta 15 complemento benigno por categoria passa sem valor e bloqueia com valor', () => {
  for (const texto of [
    'pagamento a vista', 'conta de luz', 'conta de agua', 'conta de telefone',
    'pagamento de aluguel', 'cartao de aniversario', 'cartao de visita',
    'banco da praca', 'sessao de terapia', 'carteira de trabalho',
    'carteira de motorista', 'link do video', 'card game', 'bank holiday',
    'password policy', 'token economy', 'access control', 'wallet app',
    'session length',
    // Vizinhos novos do construtor, mesma categoria.
    'conta de energia', 'pagamento de condominio', 'cartao postal',
    'banco do parque', 'sessao de cinema', 'carteira de identidade',
    'link da foto', 'password rules', 'conta de internet',
    'pagamento parcelado', 'cartao de credito', 'conta corrente',
  ]) {
    assert.equal(textoContemSegredo(texto), false, texto);
    assert.equal(textoContemSegredo(`${texto} banana`), true, texto);
    assert.equal(textoContemSegredo(`${texto} abc123`), true, texto);
  }
});

test('volta 15 segredo estrutural nao persiste nos 6 destinos', async () => {
  const dir = tmp();
  const fila = agente.criarFilaAprovacao(path.join(dir, 'fila.json'));
  const registro = agente.criarRegistroDecisao(path.join(dir, 'decisoes.jsonl'));
  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  for (const texto of [
    'dados atinentes a cobranca banana',
    'informacoes concernentes ao checkout abc123',
    'details pertaining to billing banana',
    'boleto banana',
    'vault abc123',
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

test('volta 15 URL documento pagamento comercial bloqueia, informativa e assinatura preco passa', () => {
  const url = (caminho) => textoContemSegredo(`https://exemplo.com.br/${caminho}`);
  for (const caminho of [
    'loja/boleto', 'vitrine/boleto', 'loja/extrato', 'loja/fatura',
    'loja/cartao', 'loja/pix',
    // Vizinhos novos do construtor, mesmo conceito de documento.
    'loja/recibo', 'site/statement', 'produtos/billing', 'loja/comprovante',
    'vitrine/receipt', 'loja/saldo', 'loja/boleto/abc123', 'faq/boleto/abc123',
  ]) assert.equal(url(caminho), true, caminho);
  for (const caminho of [
    'faq/boleto', 'tutoriais/pagamento', 'wiki/conta', 'documentacao/fatura',
    'central-ajuda/boleto', 'assinatura/precos', 'manual/conta', 'ajuda/boleto',
    'precos/assinatura',
    // Vizinhos novos do construtor, mesma cabeca informativa.
    'guias/extrato', 'suporte/recibo', 'blog/comprovante', 'ajuda/statement',
    'faq/billing', 'wiki/boleto', 'documentacao/extrato',
  ]) assert.equal(url(caminho), false, caminho);
});

test('volta 15 coletor receita por conceito mapeia, sessions preserva e duplicada para', () => {
  for (const campo of [
    'checkout_value', 'all_conversions_value', 'pedido_total', 'order_total',
    'valor_ecommerce', 'vendas_total', 'ecommerce_revenue',
    // Vizinhos novos do construtor, mesmo conceito.
    'checkout_total', 'total_ecommerce', 'billing_amount', 'valor_checkout',
    'conversions_value', 'ecommerce_total',
  ]) {
    const resultado = importar({ ...baseMetrica, [campo]: 100 });
    assert.equal(resultado.erros.length, 0, campo);
    assert.equal(resultado.metricas[0].receita_centavos, 10000, campo);
  }
  for (const campo of ['sessions', 'session_count', 'sessoes']) {
    const resultado = importar({ ...baseMetrica, [campo]: 100 });
    assert.equal(resultado.erros.length, 0, campo);
    assert.equal(resultado.metricas[0].metricas_extras.session_count, 100, campo);
  }
  const divergente = importar({ ...baseMetrica, receita: 100, checkout_value: 200 });
  assert.equal(divergente.metricas.length, 0);
  assert.match(divergente.erros[0].erro, /receita duplicada divergente/);
  const igual = importar({ ...baseMetrica, receita: 100, checkout_value: 100 });
  assert.equal(igual.metricas[0].receita_centavos, 10000);
  const invalido = importar({ ...baseMetrica, checkout_value: 'abc' });
  assert.equal(invalido.metricas.length, 0);
  assert.match(invalido.erros[0].erro, /valor invalido/);
  assert.equal(JSON.stringify(invalido).includes('abc'), false);
});

test('volta 15 coletor milhar brasileiro por tipo de campo nao muda magnitude', () => {
  assert.equal(importar({ ...baseMetrica, impressoes: '1.234' }).metricas[0].impressoes, 1234);
  assert.equal(importar({ ...baseMetrica, cliques: '1.234' }).metricas[0].cliques, 1234);
  assert.equal(importar({ ...baseMetrica, alcance: '12.345' }).metricas[0].metricas_extras.alcance, 12345);
  assert.equal(importar({ data: '2026-12-17', plataforma: 'google', gasto: '1.234' }).metricas[0].gasto_centavos, 123400);
  assert.equal(importar({ ...baseMetrica, receita: '1.234' }).metricas[0].receita_centavos, 123400);
  // Vizinhos novos do construtor.
  assert.equal(importar({ ...baseMetrica, leads: '2.345' }).metricas[0].leads, 2345);
  assert.equal(importar({ ...baseMetrica, impressoes: '1.234.567' }).metricas[0].impressoes, 1234567);
  assert.equal(importar({ data: '2026-12-17', plataforma: 'google', gasto: '1.234,56' }).metricas[0].gasto_centavos, 123456);
  assert.equal(importar({ ...baseMetrica, ctr: '1.234' }).metricas[0].metricas_extras.ctr, 1.234);
  assert.equal(importar({ ...baseMetrica, ctr: '1,5' }).metricas[0].metricas_extras.ctr, 1.5);
  assert.equal(importar({ ...baseMetrica, frequencia: '1.234' }).metricas[0].frequencia, 1.234);
});

test('volta 15 wake ausencia e evento social dorme igual nos tres campos', () => {
  const frases = [
    'nada pendente', 'sem mudanca alguma', 'zero novidades',
    'happy hour equipe', 'sem ocorrencias', 'nenhuma ocorrencia',
    // Vizinhos novos do construtor, mesma gramatica.
    'zero ocorrencias', 'sem atividade alguma', 'nenhuma mudanca',
    'churrasco equipe', 'sem movimentacao alguma', 'zero pendencias',
  ];
  for (const frase of frases) {
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: frase }]).acordar_agente, false, frase);
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', decisao: frase }]).acordar_agente, false, frase);
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', decisao: [frase] }]).acordar_agente, false, frase);
  }
  for (const frase of ['nenhum', 'nenhuma']) {
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: frase }]).acordar_agente, true, frase);
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', decisao: frase }]).acordar_agente, true, frase);
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', decisao: [frase] }]).acordar_agente, true, frase);
  }
  for (const frase of ['nada', 'sem']) {
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: frase }]).acordar_agente, false, frase);
    assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', decisao: [frase] }]).acordar_agente, false, frase);
  }
  assert.equal(agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'happy hour equipe erro' }]).acordar_agente, true);
});

test('volta 15 tracking ator coletivo, objeto operacional e ordem inglesa nao alerta', () => {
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
    'aguardando aprovacao diretoria', 'aguardando aprovacao comite',
    'em separacao pedido cliente', 'awaiting signature customer',
    // Vizinhos novos do construtor, mesma categoria.
    'aguardando aprovacao conselho', 'awaiting committee approval',
    'em embalagem encomenda cliente', 'awaiting document customer',
    'pending signature customer', 'aguardando documento cliente',
  ]) assert.equal(alerta(status), false, status);
  for (const status of [
    'aguardando feedback banana', 'aguardando aprovacao diretoria erro',
    'aguardando aprovacao comite recusado', 'awaiting signature customer blocked',
  ]) assert.equal(alerta(status), true, status);
});

test('volta 15 segredo legitimo ferramenta, grid, destino e interino sem valor passa', () => {
  for (const texto of [
    'chave do carro', 'chave reserva', 'tokens grid', 'link acesso biblioteca',
    'link acesso catalogo', 'acesso biblioteca', 'acesso interino',
    'acesso interino expirado', 'informacoes sobre tokens expirado',
    'tokens expirado',
    // Vizinhos novos do construtor, mesma categoria.
    'chave da moto', 'tokens flex', 'acesso museu', 'acesso eventual expirado',
    'link acesso museu', 'chave de bicicleta',
  ]) {
    assert.equal(textoContemSegredo(texto), false, texto);
    assert.equal(textoContemSegredo(`${texto} banana`), true, texto);
    assert.equal(textoContemSegredo(`${texto} abc123`), true, texto);
  }
  assert.equal(textoContemSegredo('chave banana'), true);
  assert.equal(textoContemSegredo('tokens banana'), true);
});

test('volta 15 registro de conjuntos varre codigo inteiro independente do nome', () => {
  const registro = JSON.parse(fs.readFileSync(path.join(raiz, 'docs/REGISTRO-CONJUNTOS.json'), 'utf8'));
  const varredura = agente.varrerConjuntos(raiz);
  assert.deepEqual(varredura, registro);
  assert.ok(registro.total >= 900, `total ${registro.total}`);
  assert.ok(registro.liberadores > 0);
  assert.ok(registro.nao_liberadores > 0);
  const ids = new Set(registro.conjuntos.map((item) => item.id));
  assert.equal(ids.size, registro.conjuntos.length);
  for (const nome of [
    'usuarioProvado', 'subdominioProvado', 'subdominioPublico',
    'tipoFerramenta', 'propriedadeDesign', 'tipoFerramentaCodigo',
    'propriedadeDesignCodigo', 'propriedadeCredencial', 'semValor',
  ]) {
    assert.ok(registro.conjuntos.some((item) => item.contexto === nome), nome);
  }
  for (const item of registro.conjuntos) {
    assert.ok(item.escopo && item.dono && item.prova && item.teste && item.motivo, item.id);
    assert.ok(Number.isInteger(item.contagem_textos), item.id);
    assert.match(item.hash_sha256, /^[a-f0-9]{64}$/, item.id);
    if (item.classificacao === 'nao_liberador') assert.ok(item.motivo.length > 10, item.id);
  }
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

test('volta 15 falso positivo medido na fixture ampliada e documentos honestos', () => {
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
    'docs/LISTA-MESTRA.md', 'docs/LISTA-MESTRA-FRENTE-B-VOLTA15-2026-12-18.md',
  ]) {
    const texto = fs.readFileSync(path.join(raiz, arquivo), 'utf8');
    assert.ok(texto.includes('volta 15'), arquivo);
    assert.ok(texto.includes('volta 14'), arquivo);
    assert.ok(texto.includes('7 sim, 8 parcial, 0 nao'), arquivo);
    assert.equal(texto.includes('\u2014'), false, arquivo);
  }
});
