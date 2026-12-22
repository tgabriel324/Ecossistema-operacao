'use strict';

// Testes da Frente B volta 14 de 18/12/2026. Auditor diferente da
// volta 13 fechou 7 sim e 8 parcial. Regra estrutural por posicao
// do valor, cabeca sensivel, escopo da rota, preservacao de coluna
// extra e mesma normalizacao entre campos, nao lista de conector,
// sinonimo de descartavel, ator e objeto. Segredos sao fixtures
// falsas. Quem corrigiu nao muda parcial para sim sozinho e nao
// declara conclusao total.

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const agente = require('../src');
const { textoContemSegredo, contemSegredo } = require('../src/utils');

const raiz = path.join(__dirname, '..');
const metricas = JSON.parse(fs.readFileSync(path.join(raiz, 'fixtures/metricas.json'), 'utf8')).metricas;
function tmp() { return fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-trafego-frente-b14-')); }
function lerTudo(dir) {
  if (!fs.existsSync(dir)) return '';
  return fs.readdirSync(dir, { withFileTypes: true }).map((entrada) => {
    const alvo = path.join(dir, entrada.name);
    return entrada.isDirectory() ? lerTudo(alvo) : fs.readFileSync(alvo, 'utf8');
  }).join('\n');
}

test('volta 14 conector nao e porta, cabeca sensivel com valor bloqueia e estado sem valor passa', () => {
  for (const contexto of [
    'dados com intencao de pagamento', 'dados tratando de pagamento',
    'dados referindo a pagamento', 'dados aludindo a pagamento',
    'dados remetendo a pagamento', 'dados versando sobre pagamento',
    'dados abordando pagamento', 'dados mencionando pagamento',
    'dados citando pagamento', 'dados direcionando pagamento',
    'dados destinando pagamento', 'dados ligando pagamento',
    'dados vinculando pagamento', 'dados associando pagamento',
    'dados relacionando pagamento', 'dados conectando pagamento',
    'dados focando pagamento', 'dados encaminhando pagamento',
    'dados orientando pagamento', 'dados por motivo de pagamento',
    'dados em razao de pagamento', 'dados com vistas a pagamento',
    'dados tendo em vista pagamento', 'dados com meta de pagamento',
    'dados correlatos a pagamento', 'dados conexos a pagamento',
    'dados afins a pagamento', 'dados remissivos a pagamento',
    'dados indicativos de pagamento', 'dados sugestivos de pagamento',
    'dados alusorios a pagamento', 'dados referenciais a pagamento',
    'endereco remetendo a login', 'frase aludindo a carteira',
    'data relating to payment', 'data referring to payment',
    'data in connection with payment', 'data in respect of payment',
    'data for purposes of payment', 'link meant for access',
    'link designed for access',
    // Vizinhos novos do construtor, mesma estrutura.
    'dados ponderando sobre pagamento', 'dados tangentes a pagamento',
    'informacoes tocando em login', 'frase remetendo a carteira',
    'data pertaining to payment', 'link intended for access',
    'dados concernindo a pagamento', 'detalhes alusivos a login',
  ]) {
    assert.equal(textoContemSegredo(`${contexto} banana`), true, contexto);
    assert.equal(textoContemSegredo(`${contexto} abc123`), true, contexto);
    assert.equal(textoContemSegredo(`${contexto} expirado`), false, contexto);
    assert.equal(textoContemSegredo(`${contexto} expirado banana`), true, contexto);
  }
  for (const estado of ['expirado', 'revogado', 'usado', 'antigo', 'removido', 'inativo']) {
    assert.equal(textoContemSegredo(`link referindo a acesso ${estado}`), false, estado);
    assert.equal(textoContemSegredo(`link com intencao de acesso ${estado}`), false, estado);
    assert.equal(textoContemSegredo(`link referindo a acesso ${estado} banana`), true, estado);
  }
  for (const texto of [
    'pagamento mensal', 'pagamento confirmado', 'login social',
    'carteira digital', 'carteira assinada', 'dados de pagamento expirado',
    'link do relatorio semanal', 'link da campanha natal',
  ]) assert.equal(textoContemSegredo(texto), false, texto);
});

test('volta 14 segredo estrutural nao persiste nos 6 destinos', async () => {
  const dir = tmp();
  const fila = agente.criarFilaAprovacao(path.join(dir, 'fila.json'));
  const registro = agente.criarRegistroDecisao(path.join(dir, 'decisoes.jsonl'));
  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  for (const texto of [
    'dados tratando de pagamento banana',
    'link breve abc123',
    'endereco remetendo a login banana',
    'link publico banana',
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

test('volta 14 descartavel nao depende de sinonimo, qualificador qualquer com valor bloqueia', () => {
  for (const contexto of [
    'link breve', 'link de curto prazo', 'link curto', 'link prazo curto',
    'link vida curta', 'link de vida breve', 'link instantaneo',
    'link relampago', 'link uso limitado', 'link com expiracao',
    'link expirante', 'link que expira', 'link autodestrutivo',
    'link de uma vez', 'link validade breve', 'link duracao breve',
    'link duracao limitada', 'link tempo limitado', 'link prazo limitado',
    'link expiracao curta', 'links breves', 'breve link',
    'curto prazo link', 'short term link', 'brief link', 'one off link',
    'burner link', 'link validade reduzida', 'link duracao reduzida',
    'link publico', 'url publica', 'endereco publico',
    // Vizinhos novos do construtor.
    'link curtissimo', 'link rapidinho', 'link expresso', 'link imediato',
    'url fugidia', 'acesso transitorio', 'endereco momentaneo',
  ]) {
    assert.equal(textoContemSegredo(`${contexto} banana`), true, contexto);
    assert.equal(textoContemSegredo(`${contexto} abc123`), true, contexto);
    assert.equal(textoContemSegredo(contexto), false, contexto);
    assert.equal(textoContemSegredo(`${contexto} expirado`), false, contexto);
    assert.equal(textoContemSegredo(`${contexto} expirado banana`), true, contexto);
  }
  for (const campo of [
    'linkBreve', 'breveLink', 'linkCurtoPrazo', 'linkVidaCurta',
    'linkInstantaneo', 'urlRelampago', 'linkUsoLimitado', 'linkExpirante',
    'shortTermLink', 'briefLink', 'linkBrief', 'oneOffLink', 'link_breve',
    'url_instantanea', 'linksBreves', 'linkValidadeBreve',
    'linkDuracaoLimitada', 'acessoBreve', 'linkExpresso', 'urlImediata',
    'acessoRapido', 'linkPublico', 'urlPublica', 'enderecoPublico',
  ]) {
    assert.ok(contemSegredo({ [campo]: 'banana' }), campo);
    assert.ok(contemSegredo({ [campo]: 'abc123' }), campo);
    assert.equal(contemSegredo({ [campo]: 'expirado' }), null, campo);
    assert.equal(contemSegredo({ [campo]: 'revogado' }), null, campo);
    assert.equal(contemSegredo({ [campo]: 'https://exemplo.com/precos' }), null, campo);
  }
});

test('volta 14 URL por escopo da rota, informativa passa e area comercial bloqueia', () => {
  for (const rota of [
    'site/documents', 'site/document', 'site/files', 'site/file',
    'loja/fatura', 'loja-fatura', 'loja/cartao', 'loja/pix',
    'site/documents/banana', 'loja/fatura/banana', 'loja/pix/banana',
    'faq/admin', 'blog/dashboard', 'noticias/painel', 'loja/conta',
    'site/perfil', 'home/portal', 'produto/pagamento', 'faq/pagamento/banana',
    'faq/login/banana', 'noticiasCadastro', 'blogDocumento', 'artigoCliente',
    // Vizinhos novos do construtor.
    'loja/documento', 'site/invoice', 'loja/card', 'empresa/fatura',
    'produto/documentos', 'site/arquivos',
  ]) assert.equal(textoContemSegredo(`https://exemplo.com/${rota}`), true, rota);
  for (const rota of [
    'faq/conta', 'faq/pagamento', 'faq/pedido', 'faq/cadastro',
    'faq/assinatura', 'ajuda/pagamento', 'ajuda/pedido', 'ajuda/assinatura',
    'suporte/cadastro', 'suporte/pagamento', 'termos/assinatura',
    'termos/pagamento', 'termos/cadastro', 'termos/cliente',
    'termos/usuario', 'privacidade/usuario', 'privacidade/cliente',
    'privacidade/conta', 'politica/pagamento', 'guia/pagamento',
    'guia/cadastro', 'guia/conta', 'blog/pagamento', 'blog/conta',
    'blog/cliente', 'noticias/pagamento', 'noticias/cliente',
    'artigo/pedido', 'precos/planos', 'loja/plano/mensal',
    'produtos/planos', 'servicos/assinatura', 'precos-e-planos',
    'planos-e-precos', 'cursos/cadastro', 'eventos/cadastro',
    'campanha/cadastro', 'landing/cadastro', 'webinar/cadastro',
    'workshop/cadastro', 'treinamento/cadastro', 'mentoria/cadastro',
    'noticias/tecnologia', 'blog/tecnologia', 'cursos/programacao',
    'servicos/design', 'assinatura/mensal', 'assinatura/anual',
    'plano/mensal', 'subscription/monthly', 'login/ajuda', 'ajuda/login',
    'faq/login', 'payments/pix', 'conta-corrente', 'cliente-novo',
    // Vizinhos novos do construtor.
    'ajuda/fatura', 'guia/pix', 'blog/documento', 'precos/assinatura',
    'cursos/assinatura', 'eventos/plano', 'webinar/plano', 'blog/economia',
    'noticias/esporte', 'cursos/ingles', 'servicos/pintura',
    'faq/reembolso', 'ajuda/entrega', 'termos/privacidade',
  ]) assert.equal(textoContemSegredo(`https://exemplo.com/${rota}`), false, rota);
});

test('volta 14 coletor receita por conceito, coluna extra preservada e metrica invalida erra', () => {
  const importar = (linha) => agente.importarTexto(
    JSON.stringify([linha]), 'application/json', 'google',
  );
  for (const campo of [
    'valor_vendas', 'valor_total_vendas', 'valor_pedidos', 'valor_compras',
    'purchase_value', 'conversion_value', 'conversions_value', 'sales_value',
    'order_value', 'transaction_value', 'valor_transacoes',
    'receita_operacional', 'receita_financeira',
    // Vizinhos novos do construtor.
    'valor_venda', 'valor_compra', 'valor_pedido', 'valor_transacao',
    'purchaseValue', 'salesValue', 'orderValue', 'receita_comercial',
    'receita_mensal',
  ]) {
    const resultado = importar({ data: '2026-12-17', gasto: 10, [campo]: 100 });
    assert.equal(resultado.metricas[0].receita_centavos, 10000, campo);
    assert.equal(resultado.erros.length, 0, campo);
  }
  const duplicada = importar({ data: '2026-12-17', gasto: 10, receita: 100, purchase_value: 200 });
  assert.equal(duplicada.metricas.length, 0);
  assert.match(duplicada.erros[0].erro, /receita duplicada divergente/);
  const porCliente = importar({ data: '2026-12-17', gasto: 10, receita_por_cliente: 50 });
  assert.equal(porCliente.metricas[0].receita_centavos, null);
  assert.equal(porCliente.metricas[0].metricas_extras.receita_por_cliente, 50);
  for (const campo of [
    'engajamentos', 'interacoes', 'reacoes', 'dislikes', 'subscribers_gained',
    'unique_visitors', 'bounce_rate', 'watch_time', 'mrr',
    'arr', 'orcamento', 'budget', 'saldo_conta', 'lucro_liquido',
    'conclusoes_video', 'starts', 'thruplay',
    // Vizinhos novos do construtor.
    'engajamento_total', 'interacoes_totais', 'retencao_clientes', 'churn_mensal',
  ]) {
    for (const valor of [{}, 'abc', null, -1]) {
      const resultado = importar({ data: '2026-12-17', gasto: 10, [campo]: valor });
      assert.equal(resultado.metricas.length, 0, `${campo} ${JSON.stringify(valor)}`);
      assert.match(resultado.erros[0].erro, /valor (invalido|negativo)/, `${campo} ${JSON.stringify(valor)}`);
    }
    const valido = importar({ data: '2026-12-17', gasto: 10, [campo]: 5 });
    assert.equal(valido.metricas.length, 1, campo);
    assert.equal(valido.metricas[0].metricas_extras[campo === 'bounce_rate' ? 'taxa_rejeicao' : campo === 'lucro_liquido' ? 'lucro_centavos' : campo], campo === 'lucro_liquido' ? 500 : 5, campo);
  }
  for (const campo of [
    'custo_frete', 'custo_envio', 'custo_produto', 'custo_marketing',
    'gasto_marketing', 'investimento_marketing', 'despesa_operacional',
    'custo_aquisicao_cliente', 'gasto_com_frete', 'despesa_marketing',
    'investimento_em_marketing', 'custo_logistica', 'gasto_operacional',
    'despesa_fixa', 'custo_fixo',
    // Vizinhos novos do construtor.
    'custo_embalagem', 'despesa_transporte', 'investimento_treinamento',
  ]) {
    const resultado = importar({ data: '2026-12-17', gasto: 10, [campo]: 5 });
    assert.equal(resultado.metricas.length, 1, campo);
    assert.equal(resultado.metricas[0].metricas_extras[campo], 5, campo);
    assert.equal(resultado.metricas[0].gasto_centavos, 1000, campo);
  }
  assert.equal(importar({ data: '2026-12-17', gasto: 10, roas: '250%' }).metricas[0].metricas_extras.roas, 250);
  assert.equal(importar({ data: '2026-12-17', gasto: 10, roi: '300%' }).metricas[0].metricas_extras.roi, 300);
  assert.equal(agente.importarTexto('Data;Gasto;Purchase value\n2026-12-17;10;100', 'text/csv', 'google').metricas[0].receita_centavos, 10000);
  assert.equal(agente.importarTexto('Data;Gasto;Valor de vendas\n2026-12-17;10;100', 'text/csv', 'google').metricas[0].receita_centavos, 10000);
  assert.equal(agente.importarTexto('Data;Gasto;Custo de marketing\n2026-12-17;10;5', 'text/csv', 'google').metricas[0].metricas_extras.custo_de_marketing, 5);
  assert.equal(agente.importarTexto('Data;Gasto;Receita operacional\n2026-12-17;10;100', 'text/csv', 'google').metricas[0].receita_centavos, 10000);
  const banana = importar({ data: '2026-12-17', gasto: 10, receita_banana: 100 });
  assert.equal(banana.metricas.length, 0);
  assert.match(banana.erros[0].erro, /campo numerico nao reconhecido em receita_banana/);
});

test('volta 14 wake normalizacao unica entre titulo, decisao escalar e array', () => {
  const wake = (extra) => agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', ...extra }]).acordar_agente;
  for (const valor of [
    'nada', 'sem', 'nenhuma novidade', 'sem novidade', 'nenhuma alteracao',
    'sem mudancas', 'nada novo', 'nada a declarar', 'sem nada a declarar',
    'festa de fim de ano empresa', 'recesso de fim de ano',
    'festa junina empresa', 'nenhumas alteracoes recentes',
    // Vizinhos novos do construtor.
    'festa de natal empresa', 'recesso de natal', 'confraternizacao equipe',
    'nenhuma mudanca', 'sem alteracao', 'nada a relatar',
  ]) {
    assert.equal(wake({ titulo: valor }), false, `titulo ${valor}`);
    assert.equal(wake({ decisao: valor }), false, `decisao ${valor}`);
    assert.equal(wake({ decisao: [valor] }), false, `array ${valor}`);
  }
  for (const valor of ['nenhum', 'nenhuma', 'nenhuns', 'nenhumas', 'banana', 'erro']) {
    assert.equal(wake({ titulo: valor }), true, `titulo ${valor}`);
    assert.equal(wake({ decisao: valor }), true, `decisao ${valor}`);
    assert.equal(wake({ decisao: [valor] }), true, `array ${valor}`);
  }
  assert.equal(wake({ aguardando_aprovacao: 'nao' }), false);
  assert.equal(wake({ decisao: ['manter'] }), false);
  assert.equal(wake({ qualquer: ['manter'] }), true);
});

test('volta 14 tracking forma de espera com ator e objeto novos, grave alerta', () => {
  const base = [
    { nome: 'PageView', event_id: 'p' },
    { nome: 'Lead', event_id: 'l', utm_source: 'google' },
    { nome: 'Purchase', event_id: 'c', utm_source: 'google' },
  ];
  const alerta = (status) => agente.vigiaTracking(
    [...base, { nome: 'Lead', event_id: 'x', utm_source: 'google', status }],
    { gasto_centavos: 10000 },
  ).alertas.some((item) => item.tipo === 'tracking_erro');
  for (const ator of [
    'ceo', 'cfo', 'consultor', 'contador', 'advogado', 'auditor', 'hr', 'it',
    'infraestrutura', 'aws', 'sistema', 'api', 'pixel', 'analytics',
    'antifraude', 'risk', 'almoxarifado',
    // Vizinhos novos do construtor.
    'diretor', 'gerente', 'tesouraria', 'logistica', 'estoque', 'qualidade',
    'desenvolvedor', 'atendente', 'fornecedor',
  ]) assert.equal(alerta(`aguardando feedback ${ator}`), false, ator);
  for (const objeto of [
    'leitura', 'clique', 'coleta', 'sincronizacao', 'disparo', 'fila',
    'janela', 'observacao', 'monitoramento', 'auditoria', 'inspecao',
    'shipment', 'pickup', 'scan', 'investigation', 'queue', 'sync',
    'deployment', 'postagem', 'separacao', 'agendamento',
    // Vizinhos novos do construtor.
    'triagem', 'processamento', 'publicacao', 'entrega',
  ]) {
    assert.equal(alerta(`aguardando ${objeto} cliente`), false, objeto);
    assert.equal(alerta(`em ${objeto} cliente`), false, objeto);
  }
  for (const status of [
    'aguardando feedback banana', 'aguardando feedback cliente erro',
    'erro aguardando feedback cliente', 'aguardando feedback cliente vencido',
    'aguardando aprovacao cliente recusado', 'em analise cliente negado',
    'aguardando leitura cliente falha', 'pending scan customer blocked',
    'aguardando feedback diretor bloqueio',
  ]) assert.equal(alerta(status), true, status);
});

test('volta 14 segredo legitimo chave ferramenta, tokens design e link acesso destino', () => {
  for (const texto of [
    'chave hex', 'chave grifo', 'chave canhao', 'chave biela', 'chave cruz',
    'chave de vela', 'chave phillips', 'chave pozidriv', 'chave triwing',
    'chave pentalobe', 'chave spanner', 'chave pneumatica', 'chave eletrica',
    'chave manual', 'chave sextavada',
    'tokens padding', 'tokens radius', 'tokens shadow', 'tokens typography',
    'tokens color', 'tokens spacing', 'tokens breakpoint', 'tokens icone',
    'tokens cabecalho', 'tokens rodape', 'tokens menu', 'tokens formulario',
    'tokens tabela', 'tokens grafico', 'tokens alerta', 'tokens sucesso',
    'link acesso suporte', 'link acesso portal publico',
    'link acesso sistema registrado',
    // Vizinhos novos do construtor.
    'chave estrela', 'chave torx', 'chave de impacto', 'chave grifo grande',
    'tokens margem', 'tokens raio', 'tokens sombra', 'tokens altura',
    'link acesso sistema', 'acesso portal', 'acesso sistema',
  ]) {
    assert.equal(textoContemSegredo(texto), false, texto);
    assert.equal(textoContemSegredo(`${texto} banana`), true, texto);
    assert.equal(textoContemSegredo(`${texto} abc123`), true, texto);
  }
  assert.equal(textoContemSegredo('chave banana'), true);
  assert.equal(textoContemSegredo('tokens banana'), true);
});

test('volta 14 registro de excecoes conferido contra constantes do codigo', () => {
  const padraoLocal = /^(benignoExtra|benignoCodigo|benignoCredencial|cabecasSensiveis|objetoAndamento|objetoExtraAndamento|atorExtraAndamento|clienteAndamento|esperaAndamento|conectorAndamento|graveAndamento|colunasConhecidas|decisoesProvadas|frasesBenignas|designTokens|palavraComum|comum|ligacao|dominio|permitido|permitidoReceita|qualificadoresCanonicos|sequenciasPublicasProvadas|parametrosProvados|ancoraPublica|enchimentoEstado|restoPermitido|antesPermitido|qualificadorProvado|corOuTamanhoBenigno|tipoProvado|tipoProvadoCodigo|ehBenigno|ehBenignoCodigo|ehBenignoCredencial|ehObjetoAndamento|ehAtorAndamento|fraseDecisaoProvada|excecaoChaveLinkLimpo|excecaoChaveObjetoLink|excecaoLinkLimpo|excecaoObjetoLink|conteudosPermitidos|vocabulario|grupos|conectores|conectorEstrutural|andamentoEstrutural|colunaReceitaEstrutural|colunaReceitaPorUnidade)$/;
  const noCodigo = new Set();
  for (const arquivo of fs.readdirSync(path.join(raiz, 'src')).filter((nome) => nome.endsWith('.js'))) {
    const fonte = fs.readFileSync(path.join(raiz, 'src', arquivo), 'utf8');
    for (const achado of fonte.matchAll(/const\s+([A-Za-z_$][A-Za-z0-9_$]*)\s*=/g)) {
      const nome = achado[1];
      if (/^(CAMINHO_|CSV_LEGITIMO|JSON_LEGITIMO|CONFUNDIVEIS|BASES_DIGITOS_UNICODE|CONSTANTES_LIBERADORAS_REGISTRADAS)/.test(nome)) continue;
      if (/^[A-Z][A-Z0-9_]+$/.test(nome) || padraoLocal.test(nome)) noCodigo.add(nome);
    }
  }
  assert.deepEqual([...agente.CONSTANTES_LIBERADORAS_REGISTRADAS].sort(), [...noCodigo].sort());
  const docExcecoes = fs.readFileSync(path.join(raiz, 'docs/EXCECOES-PROVADAS.md'), 'utf8');
  for (const nome of agente.CONSTANTES_LIBERADORAS_REGISTRADAS) {
    assert.ok(docExcecoes.includes(nome), `constante fora do registro ${nome}`);
  }
  for (const excecao of agente.EXCECOES_PROVADAS) {
    assert.ok(excecao.nome && excecao.escopo && excecao.dono && excecao.teste && excecao.registro, JSON.stringify(excecao));
    assert.ok(docExcecoes.includes(`| ${excecao.nome} | ${excecao.escopo} | ${excecao.dono} | ${excecao.teste} | ${excecao.registro} |`), excecao.nome);
  }
  const linhasTabela = docExcecoes.split('\n').filter((linha) => linha.startsWith('| ') && !linha.startsWith('| Excecao') && !linha.startsWith('|---'));
  assert.equal(linhasTabela.length, agente.EXCECOES_PROVADAS.length);
});

test('volta 14 falso positivo medido na fixture ampliada e documentos honestos', () => {
  const fixture = JSON.parse(fs.readFileSync(path.join(raiz, 'fixtures/legitimos-falha-fechada.json'), 'utf8'));
  const relatorio = agente.medirFalsoPositivo(fixture);
  assert.equal(relatorio.total_casos, 1491);
  assert.equal(relatorio.total_falso_positivo, 1);
  assert.equal(relatorio.taxa_geral_percentual, 0.1);
  assert.equal(relatorio.categorias.segredo_legitimo.total, 636);
  assert.equal(relatorio.categorias.segredo_legitimo.falso_positivo, 1);
  assert.equal(relatorio.categorias.wake_inofensivo.falso_positivo, 0);
  assert.equal(relatorio.categorias.tracking_sucesso.falso_positivo, 0);
  assert.equal(relatorio.categorias.formato_legitimo.falso_positivo, 0);
  for (const arquivo of [
    'README.md', 'docs/QA-MATRIZ.md', 'docs/ARQUITETURA.md',
    'docs/EXCECOES-PROVADAS.md', 'docs/FALSO-POSITIVO-FALHA-FECHADA.md',
    'docs/LISTA-MESTRA.md', 'docs/LISTA-MESTRA-FRENTE-B-VOLTA14-2026-12-18.md',
  ]) {
    const texto = fs.readFileSync(path.join(raiz, arquivo), 'utf8');
    assert.ok(texto.includes('volta 14'), arquivo);
    assert.ok(texto.includes('7 sim, 8 parcial, 0 nao'), arquivo);
    assert.equal(texto.includes('\u2014'), false, arquivo);
  }
});
