'use strict';

const fs = require('node:fs');
const { numero, inteiro, centavos, parseCsv, contemSegredo, redigirSegredos } = require('./utils');

const PLATAFORMAS = ['google', 'meta', 'youtube', 'native'];

function normalizarNomeColuna(nome) {
  return String(nome || '')
    .replace(/^\uFEFF/, '')
    .trim().replace(/^"|"$/g, '')
    // CamelCase nao apaga inicial, volta 13: receitaTotal,
    // ticketMedio, cliquesLink, usuariosUnicos, totalReceita e
    // ReceitaTotal no cabecalho sao a mesma coluna de receita_total,
    // ticket_medio e total_receita, nao coluna desconhecida ignorada.
    .replace(/([a-z0-9])([A-Z])/g, '$1_$2')
    .replace(/([A-Z]+)([A-Z][a-z])/g, '$1_$2')
    // Codigo de moeda em caixa alta no fim, qualquer moeda, volta 7.
    // Palavra em caixa baixa entre parenteses, como total, fica.
    .replace(/\s*\([A-Z]{2,4}\)\s*$/, '')
    .replace(/\s+(?:em|in)\s+[A-Z]{2,4}$/, '')
    .toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .replace(/[^a-z0-9]+/g, '_')
    .replace(/^_+|_+$/g, '')
    // Moeda no cabecalho nao muda a coluna, volta 6 e 7: Valor gasto
    // (R$), Custo (R$), Cost (USD), Investimento total com qualquer
    // moeda ou sem moeda e Total cost (BRL) viram a coluna de gasto
    // registrada, sem gasto zerado em silencio.
    .replace(/_(in|em)_(r|rs|us|brl|usd|eur|gbp|jpy|cad|aud|chf|cny|ars|mxn|clp|cop|pen|uyu|pyg|bob|reais|real|dolar|dolares|euro|euros|libra|libras|iene|ienes|peso|pesos)$/, '')
    .replace(/_(r|rs|us|brl|usd|eur|gbp|jpy|cad|aud|chf|cny|ars|mxn|clp|cop|pen|uyu|pyg|bob|reais|real|dolar|dolares|euro|euros|libra|libras|iene|ienes|peso|pesos)$/, '');
}

function campo(row, nomes, padrao = '') {
  for (const nome of nomes) {
    if (row[nome] !== undefined && row[nome] !== null && row[nome] !== '') return row[nome];
  }
  return padrao;
}

// Coluna de gasto registrada, volta 7 e 8: Investimento total com
// qualquer moeda ou sem moeda, Total investimento, Valor total
// gasto, Ad spend, Spend total, Total ad spend, Amount spent total,
// Gasto total anuncios, Valor gasto total, AdSpend, Gasto anuncios,
// Valor investido total, Media spend, Ad cost total e Total ad cost
// sao gasto. Combinacao total com gasto, custo, investimento,
// despesa, spend, cost e amount spent na mesma familia registrada
// tambem e gasto, sem zero silencioso.
const COLUNAS_GASTO = [
  'gasto', 'cost', 'spend', 'valor_gasto', 'gasto_total', 'total_gasto',
  'total_cost', 'cost_total', 'amount_spent', 'amount_spent_total',
  'total_amount_spent', 'valor_usado', 'custo', 'custo_total',
  'total_custo', 'investimento', 'investimento_total',
  'total_investimento', 'valor_investido', 'valor_total_investido',
  'total_investido', 'investido_total', 'despesa', 'despesas',
  'despesa_total', 'total_despesa', 'total_spent', 'spent_total',
  'ad_spend', 'spend_total', 'total_spend', 'total_ad_spend',
  'ad_spend_total', 'valor_total_gasto', 'total_valor_gasto',
  'gasto_total_investimento', 'investimento_total_gasto',
  'gasto_total_anuncios', 'gasto_anuncios', 'gasto_total_de_anuncios',
  'gasto_de_anuncios', 'valor_gasto_total', 'adspend',
  'valor_investido_total', 'total_valor_investido', 'media_spend',
  'total_media_spend', 'media_spend_total', 'ad_cost_total',
  'total_ad_cost', 'ad_cost',
  // Familia de gasto da volta 9: Custo, Gasto e Investimento
  // anuncios, Media, Advertising e Campaign spend e cost, Amount
  // spent ads, Custo, Gasto e Investimento midia, Gasto campanha,
  // Gasto geral e Valor total investido anuncios, com vizinhos da
  // mesma familia registrada e nunca zero silencioso.
  'custo_anuncios', 'investimento_anuncios', 'media_cost',
  'advertising_spend', 'advertising_cost', 'campaign_spend',
  'campaign_cost', 'amount_spent_ads', 'custo_midia', 'gasto_midia',
  'investimento_midia', 'gasto_campanha', 'gasto_geral',
  'valor_total_investido_anuncios', 'custo_campanha',
  'investimento_campanha', 'custo_geral', 'investimento_geral',
  'ads_spend', 'ads_cost', 'amount_spent_on_ads',
  'valor_investido_anuncios', 'total_investido_anuncios',
  'gasto_total_midia', 'custo_total_anuncios',
  'investimento_total_anuncios', 'gasto_em_anuncios',
  'gasto_com_anuncios', 'custo_de_anuncios', 'custo_em_anuncios',
  'investimento_em_anuncios', 'gasto_de_midia', 'custo_de_midia',
  'custo_em_midia', 'investimento_em_midia', 'total_de_gasto',
  'gasto_total_geral', 'advertising_spend_total',
  'advertising_cost_total', 'campaign_spend_total',
  'campaign_cost_total', 'media_cost_total', 'total_media_cost',
  'total_advertising_spend', 'total_advertising_cost',
  'total_campaign_spend', 'total_campaign_cost', 'custo_total_midia',
  'investimento_total_midia', 'gasto_total_campanha',
  'valor_total_gasto_anuncios', 'total_gasto_anuncios',
  'total_gasto_midia', 'total_gasto_campanha', 'total_gasto_geral',
];

// Cabecalho de gasto estrutural, volta 10: token de gasto, custo,
// investimento, investido, despesa, spend, cost ou spent com o
// resto so em valor, total, geral, anuncio, midia, campanha,
// conector e afins e gasto. Custo dos anuncios, Valor investido em
// anuncios, Despesas e Despesa anuncios, Valor gasto anuncios e
// Cost ads importam. Custo por clique nao e gasto total, clique
// fora do vocabulario estrutural mantem fora.
function colunaGastoMicros(nome) {
  const tokens = String(nome || '').split('_').filter(Boolean);
  // Unidade micros por conceito, volta 19: amount spent micros,
  // budget consumed micros e orcamento executado micros sao gasto
  // em micros com a mesma divisao, nao coluna desconhecida.
  return tokens.includes('micros')
    && tokens.some((token) => ['cost', 'spend', 'spent', 'gasto', 'gastos', 'custo', 'custos', 'amount', 'budget', 'orcamento', 'verba', 'investimento', 'invested', 'applied', 'consumed', 'executado', 'executada', 'valor', 'despesa', 'despesas', 'charged', 'cobrado', 'expenditure', 'outlay', 'disbursement', 'desembolso', 'desembolsado', 'spending'].includes(token))
    && tokens.every((token) => ['micros', 'cost', 'spend', 'spent', 'gasto', 'gastos', 'gasta', 'custo', 'custos', 'amount', 'budget', 'orcamento', 'verba', 'investimento', 'invested', 'applied', 'consumed', 'executado', 'executada', 'utilizado', 'utilizada', 'realizado', 'realizada', 'used', 'total', 'totais', 'de', 'do', 'da', 'em', 'ads', 'ad', 'anuncio', 'anuncios', 'media', 'midia', 'campaign', 'campanha', 'valor', 'despesa', 'despesas', 'charged', 'cobrado', 'cobrada', 'expenditure', 'expenditures', 'outlay', 'outlays', 'disbursement', 'disbursements', 'desembolso', 'desembolsos', 'desembolsado', 'desembolsada', 'spending', 'expense', 'expenses', 'aplicado', 'aplicada', 'consumido', 'consumida', 'disbursed', 'committed', 'deployed', 'executed'].includes(token));
}
function colunaGastoEstrutural(nome) {
  const tokens = String(nome || '').split('_').filter(Boolean);
  if (colunaGastoMicros(nome)) return true;
  // Gasto por base e qualificador, volta 18: verba, orcamento,
  // budget, amount, valor, investimento, gasto e custo com
  // qualificador gasto, investido, utilizado, realizado, spent e
  // used sao gasto total de plataforma, como cost_micros do
  // Google Ads, verba_gasta, budget_spent, amount_used e
  // investimento_realizado, nunca coluna desconhecida nem extra.
  const baseGasto = new Set(['verba', 'orcamento', 'budget', 'amount', 'valor', 'investimento', 'investimentos', 'investment', 'investments', 'funds', 'fund', 'verbas', 'gasto', 'gastos', 'custo', 'custos', 'despesa', 'despesas', 'spend', 'cost', 'expenditure', 'expenditures', 'outlay', 'outlays', 'disbursement', 'disbursements', 'desembolso', 'desembolsos', 'spending', 'expense', 'expenses']);
  const qualificadorGasto = new Set(['gasto', 'gasta', 'gastos', 'gastas', 'investido', 'investida', 'investidos', 'investidas', 'utilizado', 'utilizada', 'utilizados', 'utilizadas', 'realizado', 'realizada', 'realizados', 'realizadas', 'spent', 'used', 'aplicado', 'aplicada', 'consumido', 'consumida', 'executado', 'executada', 'executados', 'executadas', 'consumed', 'invested', 'applied', 'disbursed', 'committed', 'deployed', 'executed', 'utilised', 'utilized', 'charged', 'cobrado', 'cobrada', 'cobrados', 'cobradas', 'desembolsado', 'desembolsada', 'desembolsados', 'desembolsadas', 'expenditure', 'expenditures', 'outlay', 'outlays', 'disbursement', 'disbursements', 'desembolso', 'desembolsos', 'spending']);
  if (tokens.some((token) => baseGasto.has(token))
    && tokens.some((token) => qualificadorGasto.has(token))
    && tokens.every((token) => baseGasto.has(token) || qualificadorGasto.has(token)
      || ['total', 'totais', 'geral', 'de', 'do', 'da', 'dos', 'das', 'em', 'no', 'na', 'com', 'of', 'on', 'in', 'anuncio', 'anuncios', 'midia', 'media', 'campanha', 'campaign', 'ad', 'ads', 'publicidade', 'publicitario', 'publicitaria'].includes(token))) return true;
  // Custo por conceito, volta 17: media buying cost,
  // investimento publicitario, custo de aquisicao total, valor
  // aplicado e aplicacao total sao gasto total. Aquisicao sem
  // total e custo unitario de aquisicao, nao gasto total.
  const gasto = new Set(['gasto', 'gastos', 'custo', 'custos', 'investimento', 'investimentos', 'investment', 'investments', 'investido', 'investida', 'despesa', 'despesas', 'spend', 'cost', 'spent', 'funds', 'fund', 'aplicado', 'aplicada', 'aplicados', 'aplicadas', 'aplicacao', 'aplicacoes', 'expenditure', 'expenditures', 'outlay', 'outlays', 'disbursement', 'disbursements', 'desembolso', 'desembolsos', 'desembolsado', 'desembolsada', 'desembolsados', 'desembolsadas', 'charged', 'cobrado', 'cobrada', 'cobrados', 'cobradas', 'spending', 'expense', 'expenses']);
  if (!tokens.some((token) => gasto.has(token))) return false;
  if (tokens.some((token) => ['aquisicao', 'acquisition'].includes(token))
    && !tokens.some((token) => ['total', 'totais'].includes(token))) return false;
  // Cabecalho da volta 11: Despesas totais anuncios, Gasto,
  // Investimento e Custo publicidade e Valor investido midia paga
  // sao gasto total. Por e per saem do permitido, custo por anuncio
  // e unitario e nao vira gasto total.
  const permitido = new Set(['valor', 'total', 'totais', 'geral', 'anuncio', 'anuncios', 'midia', 'campanha', 'campaign', 'media', 'advertising', 'ad', 'ads', 'amount', 'de', 'do', 'da', 'dos', 'das', 'em', 'no', 'na', 'nos', 'nas', 'com', 'of', 'on', 'in', 'para', 'publicidade', 'paga', 'pago', 'paid', 'buying', 'publicitario', 'publicitaria', 'publicitarios', 'publicitarias', 'aquisicao', 'acquisition', 'veiculacao', 'placement', 'placements', 'promo', 'promotion', 'promotional', 'promocao', 'promocoes', 'funds', 'fund', 'investment', 'investments', 'spent', 'used', 'utilizado', 'utilizada', 'realizado', 'realizada', 'consumed', 'invested', 'applied', 'disbursed', 'charged', 'cobrado', 'cobrada']);
  return tokens.every((token) => gasto.has(token) || permitido.has(token));
}

// Custo ou valor investido por anuncio unitario, volta 11: coluna
// unitaria nao e gasto total, com erro claro quando e a unica
// coluna de gasto, e valor numerico conferido quando acompanha
// gasto total de verdade.
function colunaGastoUnitaria(nome) {
  const tokens = String(nome || '').split('_').filter(Boolean);
  const gasto = new Set(['gasto', 'gastos', 'custo', 'custos', 'investimento', 'investimentos', 'investido', 'investida', 'despesa', 'despesas', 'spend', 'cost', 'spent', 'valor']);
  if (!tokens.some((token) => gasto.has(token))) return false;
  if (tokens.some((token) => ['aquisicao', 'acquisition'].includes(token))
    && !tokens.some((token) => ['total', 'totais'].includes(token))) return true;
  return tokens.some((token) => ['unitario', 'unitaria', 'unitarios', 'unitarias', 'unit', 'por', 'per'].includes(token));
}

// Campo numerico estrutural, volta 11 e 13: cabeca de metrica com
// qualificador medio, unico, total, liquido, bruto, ativo, pago,
// organico, rate, taxa e afins e campo numerico, nao campo livre
// ignorado. Receita_liquida, receita_bruta, faturamento_liquido,
// revenue_net, valor_conversao_liquido, usuarios_ativos,
// pedidos_pagos, vendas_liquidas, conversoes_pagas,
// alcance_organico, impressoes_organicas e leads_ativos com
// objeto, array, abc, null ou negativo e erro claro, nunca zero
// nem null silencioso. Campo com cabeca de metrica e token fora
// do permitido tambem nao some: valor invalido e erro, e dinheiro
// sem mapeamento certo e erro explicito em normalizarMetrica.
const CABECAS_METRICA_NUMERICA = new Set((
  'proceeds proceed payout payouts settlement settlements commission commissions refund refunds profit profits bonus bonuses cashback cashbacks rebate rebates dividend dividends royalty royalties allowance allowances stipend stipends reimbursement reimbursements repayment repayments compensation compensations subsidy subsidies donation donations contribution contributions repasse repasses liquidacao liquidacoes comissao comissoes reembolso reembolsos estorno estornos lucro lucros dividendo dividendos subsidio subsidios doacao doacoes contribuicao contribuicoes signups signup sign signups registrations registration cadastros cadastro ctr cpc cpm cpl cpa roas alcance reach conversoes conversao conversions conversion impressoes impressao impressions impression cliques clique clicks click leads lead vendas venda sales sale compras compra purchases purchase conversas conversa messages message frequencia frequency visualizacoes visualizacao views view comentarios comentario comments comment pessoas people receita revenue faturamento ticket sessoes sessao sessions session pedidos pedido orders order usuarios usuario users user gasto gastos custo custos despesa despesas investimento investimentos valor assinantes assinante inscritos inscrito seguidores seguidor downloads download instalacoes instalacao cadastros cadastro registros registro agendamentos agendamento reservas reserva matriculas matricula participantes participante visitantes visitante acessos acesso reproducoes reproducao compartilhamentos compartilhamento salvamentos salvamento curtidas curtida likes like shares share engajamentos engajamento engagement engagements interacoes interacao interactions interaction reacoes reacao reactions reaction dislikes dislike subscribers subscriber gained unique visitors visitor bounce watch time micros mrr arr orcamento orcamentos budget budgets saldo saldos balance lucro lucros profit conclusoes conclusao completions completion starts start thruplay thruplays retencao retention churn margem margin preco precos price prices quantidade count duracao duration tempo taxa rate percentual percent percentage roi retorno returns return quantia arrecadacao arrecadacoes income earnings renda ganho ganhos aplicacao aplicacoes expenditure expenditures outlay outlays disbursement disbursements desembolso desembolsos spending cents centavos charged cobrado cobrada'
).split(' '));
function temCabecaMetricaNumerica(nome) {
  return String(nome || '').split('_').filter(Boolean)
    .some((token) => CABECAS_METRICA_NUMERICA.has(token));
}
// Cara de metrica por conceito, volta 14: engajamento, interacao,
// reacao, dislike, subscriber, visitor, bounce, watch time, cost
// micros, mrr, arr, orcamento, budget, saldo, lucro, conclusao,
// starts e thruplay sao campo numerico por radical do conceito,
// em portugues e ingles, nao por nome exato. Campo de texto com
// status, tipo, categoria ou nome no nome nao e metrica.
function temCaraMetrica(nome) {
  const tokens = String(nome || '').split('_').filter(Boolean);
  if (tokens.some((token) => ['status', 'situacao', 'estado', 'tipo', 'categoria', 'nome', 'descricao', 'observacao', 'observacoes'].includes(token))) return false;
  if (temCabecaMetricaNumerica(nome)) return true;
  const radicais = [
    'engaj', 'intera', 'reac', 'dislike', 'subscri', 'visit', 'bounce',
    'watch', 'micros', 'mrr', 'arr', 'orcament', 'budget', 'saldo',
    'lucro', 'conclus', 'complet', 'start', 'thruplay', 'retenc',
    'retention', 'churn', 'margem', 'margin', 'ticket', 'preco',
    'price', 'quantidad', 'contagem', 'duracao', 'duration', 'tempo',
    'taxa', 'rate', 'percentual', 'percent', 'convers', 'impress',
    'cliqu', 'click', 'lead', 'venda', 'sale', 'compra', 'purchase',
    'pedido', 'order', 'receita', 'revenue', 'faturamento', 'gasto',
    'spend', 'custo', 'cost', 'despesa', 'investimento', 'alcance',
    'reach', 'frequencia', 'frequency', 'visualiz', 'view',
    'comentario', 'comment', 'conversa', 'message', 'sessao',
    'session', 'usuario', 'user', 'assinante', 'inscrito',
    'seguidor', 'follower', 'download', 'instalacao', 'cadastro',
    'agendamento', 'reserva', 'matricula', 'participante', 'acesso',
    'reproducao', 'compartilhamento', 'salvamento', 'curtida',
    'like', 'share', 'engagement', 'interaction', 'reaction',
    'balance', 'profit', 'count', 'roi', 'roas', 'retorno', 'checkout', 'quantia', 'faturad', 'liquid', 'creditad', 'arrecad', 'vendid', 'operating', 'onsite', 'offsite', 'estimated', 'partner', 'publisher', 'youtube', 'buying', 'publicitari', 'aquisicao', 'acquisition', 'aplicad', 'aplicacao', 'realizad', 'number', 'numero',
    'proceed', 'payout', 'settlement', 'commission', 'refund', 'profit', 'bonus', 'cashback', 'rebate', 'dividend', 'royalty', 'allowance', 'stipend', 'reimbursement', 'repayment', 'compensation', 'subsidy', 'donation', 'contribution', 'repasse', 'liquidacao', 'credit', 'debit', 'limit', 'limite', 'wallet', 'carteira', 'available', 'disponivel', 'tax', 'imposto', 'tributo', 'montante', 'quantia', 'amount', 'value', 'valor', 'balance', 'saldo', 'pending', 'overdraft', 'subscription', 'assinatura', 'fatura', 'invoice', 'pix', 'reembolso', 'pagamento', 'payment', 'install', 'customer', 'member', 'participant', 'attendee', 'play', 'signup', 'registration', 'ctr', 'cpc', 'cpm', 'cpl', 'cpa', 'return', 'through', 'mille', 'thousand', 'comissao', 'reembolso', 'estorno', 'dividendo', 'subsidio', 'doacao', 'contribuicao', 'amount', 'signup', 'signups', 'registration', 'cadastro', 'ecommerce', 'billing', 'cobranc', 'boleto', 'extrato', 'income', 'earning', 'basket', 'cart', 'carrinho', 'cesta', 'pagamento', 'payment', 'recebido', 'paid', 'renda', 'ganho', 'initiate', 'verba', 'quantity', 'cross', 'device', 'through', 'utilizad', 'realizad', 'used', 'charged', 'cobrad', 'expenditure', 'outlay', 'disbursement', 'desembols', 'spending', 'cents', 'centavos', 'reach', 'alcance', 'checkout', 'transaction', 'transacao', 'items', 'itens', 'sold', 'vendid',
  ];
  return tokens.some((token) => radicais.some((radical) => token.startsWith(radical)));
}
function campoNumericoEstrutural(nome) {
  const tokens = String(nome || '').split('_').filter(Boolean);
  if (!tokens.some((token) => CABECAS_METRICA_NUMERICA.has(token))) return false;
  const permitido = new Set((
    'de do da dos das por per total totais medio media unico unica unicos unicas unique rate taxa percentual percent percentage geral acumulado acumulada qualificado qualificada qualificados qualificadas iniciado iniciada iniciados iniciadas negativo negativa negativos negativas centavos valor link links no na em gerada gerado geradas gerados liquido liquida liquidos liquidas bruto bruta brutos brutas net gross ativo ativa ativos ativas pago paga pagos pagas organico organica organicos organicas novo nova novos novas recorrente recorrentes mensal mensais diario diaria semanal anual confirmado confirmada confirmados confirmadas aprovado aprovada aprovados aprovadas cancelado cancelada pendente pendentes concluido concluida entregue entregues recebido recebida enviado enviada aberto aberta clicado clicada visualizado visualizada atual anterior inicial final maximo maxima minimo minima soma quantidade numero contagem volume montante saldo lucro margem anuncios anuncio midia campanha publicidade paga pago unitario unitaria quantia faturado faturada liquidado liquidada creditado creditada arrecadado arrecadada vendido vendida vendidos vendidas operating onsite offsite estimated partner publisher youtube ad ads media buying publicitario publicitaria aquisicao acquisition aplicado aplicada aplicacao aplicacoes realizadas realizados realizado realizada number of das dos'
  ).split(' '));
  return tokens.every((token) => CABECAS_METRICA_NUMERICA.has(token) || permitido.has(token));
}
function canonicoNumericoEstrutural(nome) {
  const tokens = String(nome || '').split('_').filter(Boolean);
  // Subconjunto nao e duplicada do total, volta 13: impressoes e
  // impressoes_organicas, cliques e cliques_organicos, vendas e
  // vendas_liquidas sao conceitos distintos conferidos, nao
  // duplicada divergente. So cabeca exata ou com total, geral e
  // link disputam o mesmo canonico.
  const qualificadoresCanonicos = new Set(['total', 'totais', 'geral', 'de', 'do', 'da', 'dos', 'das', 'link', 'links', 'no', 'na', 'em', 'qualificado', 'qualificada', 'qualificados', 'qualificadas', 'negativo', 'negativa', 'negativos', 'negativas']);
  if (!tokens.every((token) => CABECAS_METRICA_NUMERICA.has(token) || qualificadoresCanonicos.has(token))) return null;
  const tem = (...palavras) => palavras.some((palavra) => tokens.includes(palavra));
  if (tem('comentarios', 'comentario', 'comments', 'comment')) return 'comentarios_negativos';
  if (tem('conversas', 'conversa', 'messages', 'message')
    && tem('qualificado', 'qualificada', 'qualificados', 'qualificadas')) return 'conversas_qualificadas';
  if (tem('impressoes', 'impressao', 'impressions', 'impression')) return 'impressoes';
  if (tem('cliques', 'clique', 'clicks', 'click')) return 'cliques';
  if (tem('leads', 'lead')) return 'leads';
  if (tem('vendas', 'venda', 'sales', 'sale', 'compras', 'compra', 'purchases', 'purchase', 'pedidos', 'pedido', 'orders', 'order')) return 'vendas';
  if (tem('conversas', 'conversa', 'messages', 'message')) return 'conversas';
  if (tem('frequencia', 'frequency')) return 'frequencia';
  return null;
}

// Valor de metrica invalido e erro claro, volta 8 e 9: abc, N/A,
// null, NaN, booleano e objeto em campo numerico, inclusive objeto
// com centavos, nunca viram zero. Percentual nao vira gasto nem
// outra metrica de contagem ou dinheiro, e erro claro. Metrica
// negativa e erro claro. Zero explicito, numero e texto numerico
// com moeda, milhar e decimal provados continuam entrando, e
// formato americano 1,234.56 importa o valor inteiro correto.

// Conceito canonico, volta 23: saldo, limite, contagem nova e
// alias de taxa ou custo unitario mapeiam para extra canonico
// unico, duplicidade divergente para e igual mantem um so.
// Dinheiro nunca vira extra com nome cru silencioso e metrica
// mapeada nunca copia para extra com alias cru. Cabeca
// desconhecida com count ou amount continua erro claro abaixo.
function conceitoCanonico23(nome) {
  const base = String(nome || '');
  const tokens = base.split('_').filter(Boolean);
  const tem = (...palavras) => palavras.some((palavra) => tokens.includes(palavra));
  const saldo = [
    [['credit', 'balance'], 'saldo_credito'], [['balance', 'credit'], 'saldo_credito'],
    [['saldo', 'credito'], 'saldo_credito'], [['credito', 'saldo'], 'saldo_credito'],
    [['account', 'balance'], 'saldo_conta'], [['balance', 'account'], 'saldo_conta'],
    [['saldo', 'conta'], 'saldo_conta'], [['conta', 'saldo'], 'saldo_conta'],
    [['wallet', 'balance'], 'saldo_carteira'], [['balance', 'wallet'], 'saldo_carteira'],
    [['saldo', 'carteira'], 'saldo_carteira'], [['carteira', 'saldo'], 'saldo_carteira'],
    [['available', 'balance'], 'saldo_disponivel'], [['balance', 'available'], 'saldo_disponivel'],
    [['saldo', 'disponivel'], 'saldo_disponivel'], [['disponivel', 'saldo'], 'saldo_disponivel'],
    [['debit', 'balance'], 'saldo_debito'], [['balance', 'debit'], 'saldo_debito'],
    [['saldo', 'debito'], 'saldo_debito'], [['debito', 'saldo'], 'saldo_debito'],
    [['cash', 'balance'], 'saldo_caixa'], [['balance', 'cash'], 'saldo_caixa'],
    [['saldo', 'caixa'], 'saldo_caixa'], [['bank', 'balance'], 'saldo_banco'],
    [['balance', 'bank'], 'saldo_banco'], [['saldo', 'banco'], 'saldo_banco'],
    [['funds', 'balance'], 'saldo_fundos'], [['balance', 'funds'], 'saldo_fundos'],
    [['credit', 'limit'], 'limite_credito'], [['limit', 'credit'], 'limite_credito'],
    [['limite', 'credito'], 'limite_credito'], [['credito', 'limite'], 'limite_credito'],
    [['account', 'limit'], 'limite_conta'], [['limite', 'conta'], 'limite_conta'],
  ];
  for (const [par, canonico] of saldo) {
    if (tokens.length === 2 && par.every((palavra) => tokens.includes(palavra))) {
      return { conceito: canonico, extra: canonico, tipo: 'dinheiro' };
    }
  }
  if (tokens.length === 1 && ['saldo', 'balance'].includes(tokens[0])) {
    return { conceito: 'saldo_conta', extra: 'saldo_conta', tipo: 'dinheiro' };
  }
  const taxa = {
    ctr: ['ctr', 'click_through_rate', 'taxa_clique', 'taxa_de_clique', 'ctr_percentual', 'clickthrough_rate'],
    cpc: ['cpc', 'cost_per_click', 'custo_por_clique', 'cpc_medio', 'average_cpc', 'cpc_average'],
    cpm: ['cpm', 'cost_per_mille', 'custo_por_mil', 'cost_per_thousand', 'cpm_medio', 'average_cpm'],
    cpl: ['cpl', 'cost_per_lead', 'custo_por_lead', 'cpl_medio', 'average_cpl'],
    cpa: ['cpa', 'cost_per_acquisition', 'cost_per_action', 'custo_por_aquisicao', 'custo_por_acao', 'cpa_medio', 'average_cpa'],
    roas: ['roas', 'return_on_ad_spend', 'retorno_sobre_gasto', 'retorno_gasto_anuncios'],
    roi: ['roi', 'return_on_investment', 'retorno_sobre_investimento', 'retorno_investimento'],
    ticket_medio: ['ticket_medio', 'average_ticket', 'ticket_average', 'valor_medio_pedido', 'average_order_value', 'aov'],
  };
  for (const [canonico, aliases] of Object.entries(taxa)) {
    if (aliases.includes(base)) return { conceito: canonico, extra: canonico, tipo: 'taxa' };
  }
  const contagem = {
    visitantes: ['visitor', 'visitors', 'visitante', 'visitantes'],
    downloads: ['download', 'downloads'],
    instalacoes: ['install', 'installs', 'instalacao', 'instalacoes', 'installation', 'installations'],
    seguidores: ['follower', 'followers', 'seguidor', 'seguidores'],
    assinantes: ['subscriber', 'subscribers', 'assinante', 'assinantes', 'inscrito', 'inscritos'],
    espectadores: ['viewer', 'viewers', 'espectador', 'espectadores'],
    usuarios: ['user', 'users', 'usuario', 'usuarios'],
    clientes: ['customer', 'customers', 'client', 'clients', 'cliente', 'clientes'],
    membros: ['member', 'members', 'membro', 'membros'],
    participantes: ['participant', 'participants', 'participante', 'participantes', 'attendee', 'attendees'],
    reproducoes: ['play', 'plays', 'reproducao', 'reproducoes', 'stream', 'streams', 'listen', 'listens'],
    session_count: ['session', 'sessions', 'sessao', 'sessoes'],
    alcance: ['reach', 'alcance'],
  };
  const marcaContagem = tem('count', 'counts', 'total', 'totais', 'quantidade', 'quantidades', 'contagem', 'numero', 'number', 'qtd', 'qty');
  for (const [canonico, cabecas] of Object.entries(contagem)) {
    if (!tem(...cabecas)) continue;
    const resto = tokens.filter((token) => !cabecas.includes(token)
      && !['count', 'counts', 'total', 'totais', 'quantidade', 'quantidades', 'contagem', 'numero', 'number', 'qtd', 'qty', 'de', 'do', 'da', 'dos', 'das', 'of', 'unique', 'unico', 'unica', 'unicos', 'active', 'ativo', 'ativa', 'ativos', 'new', 'novo', 'nova', 'novos', 'gained', 'lost', 'ganhos', 'perdidos'].includes(token));
    if (resto.length) continue;
    if (canonico === 'session_count' && !marcaContagem) continue;
    if (marcaContagem || tokens.length === 1) {
      return { conceito: canonico, extra: canonico, tipo: 'contagem' };
    }
  }
  return null;
}

// Conceito canonico, volta 24: dinheiro que nao e receita,
// saldo e limite vizinhos, contagem social e alias de taxa ou
// custo unitario mapeiam canonico proprio com sinal certo ou
// erro claro, nunca receita, nunca cru em extra e nunca erro
// de segredo para saldo plausivel. Duplicidade pelo conceito
// certo para, igual mantem um so, metrica mapeada nunca copia
// alias cru para extra.
function conceitoCanonico24(nome) {
  const base = String(nome || '');
  const tokens = base.split('_').filter(Boolean);
  const tem = (...palavras) => palavras.some((palavra) => tokens.includes(palavra));
  const ehTaxa24 = tem('rate', 'rates', 'percent', 'percentage', 'percentual', 'percentuais')
    || (tem('taxa', 'taxas') && tem('conversao', 'conversoes', 'conversion', 'conversions', 'clique', 'cliques', 'click', 'clicks', 'engajamento', 'engagement', 'abertura', 'open', 'rejeicao', 'bounce', 'retencao', 'retention', 'churn', 'resposta', 'response', 'aprovacao', 'approval', 'reembolso', 'refund', 'entrega', 'delivery', 'leitura', 'view'));
  if (!ehTaxa24) {
    const dinheiroNaoReceita24 = [
      [['payout', 'payouts', 'repasse', 'repasses'], 'repasse_centavos', -1],
      [['refund', 'refunds', 'reembolso', 'reembolsos', 'estorno', 'estornos'], 'reembolso_centavos', -1],
      [['chargeback', 'chargebacks'], 'chargeback_centavos', -1],
      [['fee', 'fees', 'taxa', 'taxas', 'tarifa', 'tarifas'], 'taxa_centavos', -1],
      [['commission', 'commissions', 'comissao', 'comissoes'], 'comissao_centavos', -1],
      [['bonus', 'bonuses'], 'bonus_centavos', 1],
      [['cashback', 'cashbacks'], 'cashback_centavos', 1],
      [['withdrawal', 'withdrawals', 'saque', 'saques'], 'saque_centavos', -1],
      [['deposit', 'deposits', 'deposito', 'depositos'], 'deposito_centavos', 1],
      [['rebate', 'rebates'], 'rebate_centavos', 1],
      [['reimbursement', 'reimbursements'], 'reembolso_recebido_centavos', 1],
      [['settlement', 'settlements', 'liquidacao', 'liquidacoes'], 'liquidacao_centavos', 1],
      [['profit', 'profits', 'lucro', 'lucros'], 'lucro_centavos', 1],
      [['dividend', 'dividends', 'dividendo', 'dividendos'], 'dividendo_centavos', 1],
      [['royalty', 'royalties'], 'royalty_centavos', 1],
      [['salary', 'salaries', 'salario', 'salarios', 'wage', 'wages'], 'salario_centavos', 1],
      [['rent', 'rents', 'aluguel', 'alugueis'], 'aluguel_centavos', -1],
      [['interest', 'juros'], 'juros_centavos', -1],
      [['transfer', 'transfers', 'transferencia', 'transferencias'], 'transferencia_centavos', 1],
      [['allowance', 'allowances'], 'allowance_centavos', 1],
      [['stipend', 'stipends'], 'stipend_centavos', 1],
      [['subsidy', 'subsidies', 'subsidio', 'subsidios'], 'subsidio_centavos', 1],
      [['donation', 'donations', 'doacao', 'doacoes'], 'doacao_centavos', 1],
      [['contribution', 'contributions', 'contribuicao', 'contribuicoes'], 'contribuicao_centavos', 1],
      [['compensation', 'compensations', 'compensacao', 'compensacoes'], 'compensacao_centavos', 1],
      [['repayment', 'repayments'], 'repayment_centavos', -1],
    ];
    const qualificadorDinheiro24 = new Set(['amount', 'amounts', 'value', 'values', 'valor', 'valores', 'total', 'totais', 'montante', 'quantia', 'centavos', 'cents', 'cent', 'centavo', 'micros', 'micro', 'milli', 'de', 'do', 'da', 'dos', 'das', 'of', 'in', 'liquido', 'liquida', 'bruto', 'bruta', 'mensal', 'mensais', 'anual', 'anuais', 'diario', 'diaria', 'semanal', 'semanais', 'recorrente', 'recorrentes', 'pago', 'paga', 'pagos', 'pagas', 'recebido', 'recebida', 'pendente', 'pendentes', 'aprovado', 'aprovada', 'confirmado', 'confirmada', 'geral', 'acumulado', 'acumulada']);
    for (const [cabecas, canonico, sinal] of dinheiroNaoReceita24) {
      if (!tem(...cabecas)) continue;
      const resto = tokens.filter((token) => !cabecas.includes(token));
      if (resto.every((token) => qualificadorDinheiro24.has(token)
        || dinheiroNaoReceita24.some(([outrasCabecas]) => outrasCabecas.includes(token)))) {
        return { conceito: canonico, extra: canonico, tipo: 'dinheiro_sinal', sinal };
      }
    }
  }
  // Saldo e limite por qualificador, volta 24: remaining,
  // current, outstanding, prepaid, bonus, available, spending,
  // restante, atual, bloqueado e disponivel sao o mesmo
  // conceito de saldo ou limite com qualificador traduzido.
  const qualificadorSaldo24 = {
    remaining: 'restante', restante: 'restante', current: 'atual', atual: 'atual',
    outstanding: 'pendente', pendente: 'pendente', prepaid: 'prepago', prepago: 'prepago',
    bonus: 'bonus', available: 'disponivel', disponivel: 'disponivel',
    blocked: 'bloqueado', bloqueado: 'bloqueado', frozen: 'congelado', congelado: 'congelado',
    credit: 'credito', credito: 'credito', debit: 'debito', debito: 'debito',
    cash: 'caixa', caixa: 'caixa', bank: 'banco', banco: 'banco',
    wallet: 'carteira', carteira: 'carteira', account: 'conta', conta: 'conta',
    funds: 'fundos', fundos: 'fundos', spending: 'gasto', gasto: 'gasto',
    purchase: 'compra', compra: 'compra', withdrawal: 'saque', saque: 'saque',
    total: 'total', geral: 'geral',
  };
  if (tem('balance', 'saldo', 'limit', 'limite')
    || (tem('available', 'disponivel') && tem('credit', 'credito'))
    || (tem('credit', 'credito') && tem('remaining', 'restante'))) {
    const ehLimite24 = tem('limit', 'limite')
      || (tem('available', 'disponivel') && tem('credit', 'credito') && !tem('balance', 'saldo'));
    const qualificadores24 = tokens
      .filter((token) => !['balance', 'saldo', 'limit', 'limite', 'de', 'do', 'da', 'dos', 'das', 'of'].includes(token))
      .map((token) => qualificadorSaldo24[token])
      .filter(Boolean);
    const restoSaldo24 = tokens.filter((token) => !['balance', 'saldo', 'limit', 'limite', 'de', 'do', 'da', 'dos', 'das', 'of'].includes(token)
      && !qualificadorSaldo24[token]);
    if (!restoSaldo24.length) {
      let qualificadoresCanonicos24 = [...new Set(qualificadores24)];
      if (qualificadoresCanonicos24.includes('disponivel') || qualificadoresCanonicos24.includes('restante')) {
        qualificadoresCanonicos24 = qualificadoresCanonicos24.filter((qualificador) => qualificador !== 'credito');
      }
      const canonico = `${ehLimite24 ? 'limite' : 'saldo'}${qualificadoresCanonicos24.length ? `_${qualificadoresCanonicos24.join('_')}` : '_conta'}`;
      return { conceito: canonico, extra: canonico, tipo: 'dinheiro' };
    }
  }
  const contagem24 = {
    curtidas: ['like', 'likes', 'curtida', 'curtidas'],
    compartilhamentos: ['share', 'shares', 'compartilhamento', 'compartilhamentos'],
    comentarios: ['comment', 'comments', 'comentario', 'comentarios'],
    salvamentos: ['save', 'saves', 'salvamento', 'salvamentos'],
    reacoes: ['reaction', 'reactions', 'reacao', 'reacoes'],
    session_count: ['session', 'sessions', 'sessao', 'sessoes'],
  };
  const marcaContagem24 = tem('count', 'counts', 'total', 'totais', 'quantidade', 'quantidades', 'contagem', 'numero', 'number', 'qtd', 'qty');
  for (const [canonico, cabecas] of Object.entries(contagem24)) {
    if (!tem(...cabecas)) continue;
    const resto = tokens.filter((token) => !cabecas.includes(token)
      && !['count', 'counts', 'total', 'totais', 'quantidade', 'quantidades', 'contagem', 'numero', 'number', 'qtd', 'qty', 'de', 'do', 'da', 'dos', 'das', 'of', 'unique', 'unico', 'unica', 'unicos', 'active', 'ativo', 'ativa', 'ativos', 'new', 'novo', 'nova', 'novos', 'gained', 'lost', 'ganhos', 'perdidos'].includes(token));
    if (resto.length) continue;
    if (marcaContagem24 || tokens.length === 1) {
      return { conceito: canonico, extra: canonico, tipo: 'contagem' };
    }
  }
  // Alias de taxa e custo unitario, volta 24: percent,
  // percentage e percentual nao mudam o conceito, cost per e
  // custo por com objeto de dominio mapeiam custo unitario,
  // rate e taxa com objeto de dominio mapeiam taxa canonica.
  if (tem('ctr') && tokens.every((token) => ['ctr', 'percent', 'percentage', 'percentual', 'percentuais', 'rate', 'taxa', 'de', 'clique', 'cliques', 'click', 'clicks', 'through'].includes(token))) {
    return { conceito: 'ctr', extra: 'ctr', tipo: 'taxa' };
  }
  if (tokens.length === 2 && ['cpc', 'cpm', 'cpl', 'cpa', 'roas', 'roi'].includes(tokens[0])
    && ['percent', 'percentage', 'percentual', 'percentuais'].includes(tokens[1])) {
    const canonico = `${tokens[0]}_percentual`;
    return { conceito: canonico, extra: canonico, tipo: 'taxa' };
  }
  const objetoDominio24 = {
    impression: 'impressao', impressions: 'impressao', impressao: 'impressao', impressoes: 'impressao',
    view: 'visualizacao', views: 'visualizacao', visualizacao: 'visualizacao', visualizacoes: 'visualizacao',
    session: 'sessao', sessions: 'sessao', sessao: 'sessao', sessoes: 'sessao',
    engagement: 'engajamento', engajamento: 'engajamento',
    visit: 'visita', visits: 'visita', visita: 'visita', visitas: 'visita',
    download: 'download', downloads: 'download', install: 'instalacao', installs: 'instalacao',
    instalacao: 'instalacao', instalacoes: 'instalacao', signup: 'cadastro', signups: 'cadastro',
    cadastro: 'cadastro', cadastros: 'cadastro', purchase: 'compra', purchases: 'compra',
    compra: 'compra', compras: 'compra', order: 'pedido', orders: 'pedido', pedido: 'pedido', pedidos: 'pedido',
    message: 'mensagem', messages: 'mensagem', mensagem: 'mensagem', mensagens: 'mensagem',
    call: 'ligacao', calls: 'ligacao', ligacao: 'ligacao', ligacoes: 'ligacao',
    click: 'clique', clicks: 'clique', clique: 'clique', cliques: 'clique',
    lead: 'lead', leads: 'lead', conversion: 'conversao', conversions: 'conversao',
    conversao: 'conversao', conversoes: 'conversao', acquisition: 'aquisicao', aquisicao: 'aquisicao',
    action: 'acao', acao: 'acao', mille: 'mil', thousand: 'mil', mil: 'mil',
    follower: 'seguidor', followers: 'seguidor', seguidor: 'seguidor', seguidores: 'seguidor',
    subscriber: 'assinante', subscribers: 'assinante', assinante: 'assinante', assinantes: 'assinante',
    customer: 'cliente', customers: 'cliente', cliente: 'cliente', clientes: 'cliente',
    user: 'usuario', users: 'usuario', usuario: 'usuario', usuarios: 'usuario',
    visitor: 'visitante', visitors: 'visitante', visitante: 'visitante', visitantes: 'visitante',
    open: 'abertura', abertura: 'abertura', bounce: 'rejeicao', rejeicao: 'rejeicao',
    retention: 'retencao', retencao: 'retencao', churn: 'churn', response: 'resposta', resposta: 'resposta',
    approval: 'aprovacao', aprovacao: 'aprovacao', refund: 'reembolso', reembolso: 'reembolso',
    delivery: 'entrega', entrega: 'entrega', reading: 'leitura', leitura: 'leitura',
  };
  const indicePer24 = tokens.findIndex((token) => ['per', 'por'].includes(token));
  if (indicePer24 > 0 && tem('cost', 'custo', 'valor', 'price', 'preco')
    && tokens.slice(indicePer24 + 1).length === 1
    && objetoDominio24[tokens[indicePer24 + 1]]) {
    const objeto24 = objetoDominio24[tokens[indicePer24 + 1]];
    const canonicoPorObjeto24 = { clique: 'cpc', lead: 'cpl', aquisicao: 'cpa', acao: 'cpa', mil: 'cpm' };
    const canonico = canonicoPorObjeto24[objeto24] || `custo_por_${objeto24}`;
    return { conceito: canonico, extra: canonico, tipo: 'taxa' };
  }
  if (ehTaxa24) {
    const objetosTaxa24 = tokens.filter((token) => objetoDominio24[token]);
    const restoTaxa24 = tokens.filter((token) => !objetoDominio24[token]
      && !['rate', 'rates', 'percent', 'percentage', 'percentual', 'percentuais', 'taxa', 'taxas', 'de', 'do', 'da', 'dos', 'das', 'of'].includes(token));
    if (objetosTaxa24.length === 1 && !restoTaxa24.length) {
      const objeto24 = objetoDominio24[objetosTaxa24[0]];
      if (objeto24 === 'clique') return { conceito: 'ctr', extra: 'ctr', tipo: 'taxa' };
      const canonico = `taxa_${objeto24}`;
      return { conceito: canonico, extra: canonico, tipo: 'taxa' };
    }
  }
  return conceitoCanonico23(nome);
}
// Conceito canonico, volta 25: imposto e tax em qualquer
// grafia nunca receita, pagamento sem direcao nunca receita
// silenciosa, dinheiro desconhecido, saldo e limite nunca
// crus em extra, alias de metrica com amount, rate e percent
// canoniza ou erro claro nomeando campo. Direcao de
// pagamento provada por recebido, received, entrada, pago,
// paid e saida mapeia canonico proprio com sinal.
function conceitoCanonico25(nome) {
  const base = String(nome || '');
  const tokens = base.split('_').filter(Boolean);
  const tem = (...palavras) => palavras.some((palavra) => tokens.includes(palavra));
  const marcadorDinheiro25 = tem('amount', 'amounts', 'value', 'values', 'valor', 'valores', 'montante', 'quantia', 'total', 'totais', 'centavos', 'cents', 'cent', 'centavo');
  const qualificador25 = new Set(['amount', 'amounts', 'value', 'values', 'valor', 'valores', 'montante', 'quantia', 'total', 'totais', 'centavos', 'cents', 'cent', 'centavo', 'micros', 'micro', 'milli', 'de', 'do', 'da', 'dos', 'das', 'of', 'in', 'parcial', 'parciais', 'integral', 'integrais', 'mensal', 'mensais', 'anual', 'anuais', 'diario', 'diaria', 'semanal', 'semanais', 'recorrente', 'recorrentes', 'liquido', 'liquida', 'bruto', 'bruta', 'geral', 'acumulado', 'acumulada', 'pendente', 'pendentes', 'aprovado', 'aprovada', 'confirmado', 'confirmada']);
  const restoSoQualificador25 = (cabecas) => tokens
    .filter((token) => !cabecas.includes(token))
    .every((token) => qualificador25.has(token));
  // Imposto, tributo e tax, volta 25.
  const cabecasImposto25 = ['tax', 'taxes', 'imposto', 'impostos', 'tributo', 'tributos', 'vat', 'iva', 'icms', 'iss', 'pis', 'cofins', 'irpf', 'darf'];
  if (tem(...cabecasImposto25)) {
    if (tem('rate', 'rates', 'percent', 'percentage', 'percentual', 'percentuais')
      && !marcadorDinheiro25) {
      return { conceito: 'taxa_imposto', extra: 'taxa_imposto', tipo: 'taxa' };
    }
    if (restoSoQualificador25(cabecasImposto25)
      || tokens.every((token) => cabecasImposto25.includes(token) || qualificador25.has(token)
        || ['rate', 'percent', 'percentage', 'percentual', 'taxa', 'taxas', 'fee', 'fees'].includes(token))) {
      return { conceito: 'imposto_centavos', extra: 'imposto_centavos', tipo: 'dinheiro_sinal', sinal: -1 };
    }
    return { conceito: 'imposto_sem_mapeamento', erro25: `campo numerico nao reconhecido em ${base}: imposto sem mapeamento nao importa em silencio` };
  }
  // Pagamento com direcao, volta 25.
  const cabecasPagamento25 = ['payment', 'payments', 'pagamento', 'pagamentos'];
  if (tem(...cabecasPagamento25) && marcadorDinheiro25) {
    const recebido25 = tem('recebido', 'recebida', 'recebidos', 'recebidas', 'received', 'incoming', 'entrada', 'entradas', 'cliente', 'clientes', 'customer', 'customers');
    const pago25 = tem('pago', 'paga', 'pagos', 'pagas', 'paid', 'outgoing', 'saida', 'saidas', 'fornecedor', 'fornecedores', 'supplier', 'suppliers');
    const restoPagamento25 = tokens.filter((token) => !cabecasPagamento25.includes(token)
      && !qualificador25.has(token)
      && !['recebido', 'recebida', 'recebidos', 'recebidas', 'received', 'incoming', 'entrada', 'entradas', 'cliente', 'clientes', 'customer', 'customers', 'pago', 'paga', 'pagos', 'pagas', 'paid', 'outgoing', 'saida', 'saidas', 'fornecedor', 'fornecedores', 'supplier', 'suppliers'].includes(token));
    if (!restoPagamento25.length && recebido25 && !pago25) {
      return { conceito: 'pagamento_recebido_centavos', extra: 'pagamento_recebido_centavos', tipo: 'dinheiro_sinal', sinal: 1 };
    }
    if (!restoPagamento25.length && pago25 && !recebido25) {
      return { conceito: 'pagamento_realizado_centavos', extra: 'pagamento_realizado_centavos', tipo: 'dinheiro_sinal', sinal: -1 };
    }
    return { conceito: 'pagamento_sem_direcao', erro25: `campo numerico nao reconhecido em ${base}: pagamento sem direcao nao importa como receita` };
  }
  if (tem('valor', 'valores', 'amount', 'amounts', 'total', 'totais')
    && tem('paid', 'pago', 'paga', 'pagos', 'pagas', 'received', 'recebido', 'recebida', 'recebidos', 'recebidas')
    && !tem('venda', 'vendas', 'sale', 'sales', 'compra', 'compras', 'purchase', 'purchases', 'pedido', 'pedidos', 'order', 'orders', 'checkout', 'carrinho', 'basket', 'cart', 'cesta')
    && tokens.every((token) => qualificador25.has(token)
      || ['paid', 'pago', 'paga', 'pagos', 'pagas', 'received', 'recebido', 'recebida', 'recebidos', 'recebidas', 'total', 'totais', 'amount', 'amounts', 'value', 'values', 'valor', 'valores', 'montante', 'quantia'].includes(token))) {
    const recebidoDirecao25 = tem('received', 'recebido', 'recebida', 'recebidos', 'recebidas');
    return recebidoDirecao25
      ? { conceito: 'pagamento_recebido_centavos', extra: 'pagamento_recebido_centavos', tipo: 'dinheiro_sinal', sinal: 1 }
      : { conceito: 'pagamento_realizado_centavos', extra: 'pagamento_realizado_centavos', tipo: 'dinheiro_sinal', sinal: -1 };
  }
  // Fatura, assinatura, pix e reembolso parcial, volta 25.
  const dinheiroProprio25 = [
    [['fatura', 'faturas', 'invoice', 'invoices'], 'fatura_centavos', -1],
    [['subscription', 'subscriptions', 'assinatura', 'assinaturas'], 'assinatura_centavos', -1],
    [['pix'], 'pix_centavos', 1],
    [['boleto', 'boletos'], 'boleto_centavos', -1],
    [['cartao', 'cartoes', 'card', 'cards'], 'cartao_centavos', -1],
  ];
  for (const [cabecas, canonico, sinal] of dinheiroProprio25) {
    if (tem(...cabecas) && marcadorDinheiro25 && restoSoQualificador25(cabecas)) {
      return { conceito: canonico, extra: canonico, tipo: 'dinheiro_sinal', sinal };
    }
  }
  // Saldo e limite com qualificador traduzido, volta 25:
  // pending, overdraft, cheque especial, cartao e card sao
  // qualificador de saldo ou limite, valor e amount no nome
  // nao mudam conceito, qualificador desconhecido erro claro.
  if (tem('balance', 'saldo', 'saldos', 'limit', 'limite', 'limites')
    || (tem('available', 'disponivel') && tem('credit', 'credito'))
    || (tem('credit', 'credito') && tem('remaining', 'restante'))) {
    const traducao25 = {
      remaining: 'restante', restante: 'restante', current: 'atual', atual: 'atual',
      outstanding: 'pendente', pending: 'pendente', pendente: 'pendente',
      prepaid: 'prepago', prepago: 'prepago', bonus: 'bonus',
      available: 'disponivel', disponivel: 'disponivel',
      blocked: 'bloqueado', bloqueado: 'bloqueado', frozen: 'congelado', congelado: 'congelado',
      credit: 'credito', credito: 'credito', debit: 'debito', debito: 'debito',
      cash: 'caixa', caixa: 'caixa', bank: 'banco', banco: 'banco',
      wallet: 'carteira', carteira: 'carteira', account: 'conta', conta: 'conta',
      funds: 'fundos', fundos: 'fundos', spending: 'gasto', gasto: 'gasto',
      purchase: 'compra', compra: 'compra', withdrawal: 'saque', saque: 'saque',
      total: 'total', geral: 'geral', card: 'cartao', cartao: 'cartao',
      overdraft: 'cheque_especial', cheque: 'cheque', especial: 'especial',
      daily: 'diario', diario: 'diario', monthly: 'mensal', mensal: 'mensal',
    };
    const ehLimite25 = tem('limit', 'limite', 'limites')
      || (tem('available', 'disponivel') && tem('credit', 'credito') && !tem('balance', 'saldo', 'saldos'));
    const restoSaldo25 = tokens.filter((token) => !['balance', 'saldo', 'saldos', 'limit', 'limite', 'limites', 'de', 'do', 'da', 'dos', 'das', 'of', 'amount', 'amounts', 'value', 'values', 'valor', 'valores', 'montante', 'quantia', 'centavos', 'cents'].includes(token)
      && !traducao25[token]);
    if (restoSaldo25.length) {
      return { conceito: 'saldo_limite_sem_mapeamento', erro25: `campo numerico nao reconhecido em ${base}: saldo ou limite sem mapeamento nao importa em silencio` };
    }
    let qualificadores25 = [...new Set(tokens
      .filter((token) => traducao25[token])
      .map((token) => traducao25[token]))];
    if (qualificadores25.includes('cheque_especial')) {
      qualificadores25 = qualificadores25.filter((q) => q !== 'cheque' && q !== 'especial');
    }
    if (qualificadores25.includes('cheque') && qualificadores25.includes('especial')) {
      qualificadores25 = qualificadores25.filter((q) => q !== 'cheque' && q !== 'especial');
      qualificadores25.push('cheque_especial');
    }
    if (qualificadores25.includes('disponivel') || qualificadores25.includes('restante')) {
      qualificadores25 = qualificadores25.filter((q) => q !== 'credito');
    }
    const canonico = `${ehLimite25 ? 'limite' : 'saldo'}${qualificadores25.length ? `_${qualificadores25.join('_')}` : '_conta'}`;
    return { conceito: canonico, extra: canonico, tipo: 'dinheiro' };
  }
  // Alias de metrica com amount, rate e percent, volta 25.
  const cabecaAlias25 = {
    cpa: 'cpa', cpc: 'cpc', cpm: 'cpm', cpl: 'cpl', ctr: 'ctr',
    roas: 'roas', roi: 'roi', frequencia: 'frequencia', frequency: 'frequencia',
    alcance: 'alcance', reach: 'alcance', ticket: 'ticket_medio',
  };
  const cabecasAlias25 = tokens.filter((token) => cabecaAlias25[token]);
  if (cabecasAlias25.length === 1
    && tokens.every((token) => cabecaAlias25[token]
      || ['amount', 'amounts', 'value', 'values', 'valor', 'valores', 'rate', 'rates', 'percent', 'percentage', 'percentual', 'percentuais', 'total', 'medio', 'media', 'average', 'de', 'do', 'da', 'of'].includes(token))) {
    let canonico = cabecaAlias25[cabecasAlias25[0]];
    if (tem('percent', 'percentage', 'percentual', 'percentuais')
      && ['alcance', 'frequencia'].includes(canonico)) canonico = `${canonico}_percentual`;
    return { conceito: canonico, extra: canonico, tipo: 'taxa' };
  }
  const nomeSemParcial25 = tokens.filter((token) => !['parcial', 'parciais'].includes(token)).join('_');
  const conceito24 = conceitoCanonico24(nomeSemParcial25);
  if (conceito24) {
    // Reembolso parcial e vizinho com qualificador, volta 25:
    // conceito da volta 24 com resto parcial canoniza igual.
    return conceito24;
  }
  // Dinheiro desconhecido, volta 25: montante, quantia,
  // amount, value e valor com cabeca fora do dominio conhecido
  // erro claro, nunca cru em extra. Cabeca de dominio de
  // venda, compra, pedido, conversao, checkout, gasto, custo,
  // receita e ticket continua nas regras de receita e gasto.
  if (marcadorDinheiro25) {
    const dominio25 = new Set(['venda', 'vendas', 'sale', 'sales', 'compra', 'compras', 'purchase', 'purchases', 'pedido', 'pedidos', 'order', 'orders', 'conversao', 'conversoes', 'conversion', 'conversions', 'checkout', 'ecommerce', 'carrinho', 'cesta', 'basket', 'cart', 'transacao', 'transacoes', 'transaction', 'transactions', 'recebido', 'recebida', 'recebidos', 'recebidas', 'received', 'pago', 'paga', 'paid', 'faturado', 'faturada', 'liquidado', 'liquidada', 'creditado', 'creditada', 'arrecadado', 'arrecadada', 'vendido', 'vendida', 'gasto', 'gastos', 'custo', 'custos', 'despesa', 'despesas', 'investimento', 'investimentos', 'spend', 'spent', 'cost', 'receita', 'revenue', 'faturamento', 'ticket', 'preco', 'price', 'frete', 'shipping', 'marketing', 'operacional', 'fixo', 'fixa', 'variavel', 'medio', 'media', 'average', 'cliente', 'clientes', 'customer', 'usuario', 'usuarios', 'user', 'assinante', 'assinantes', 'conta', 'contas', 'account', 'por', 'per', 'anuncio', 'anuncios', 'campanha', 'campanhas', 'midia', 'media', 'publicidade', 'ads', 'ad', 'charged', 'cobrado', 'cobrada', 'expenditure', 'outlay', 'disbursement', 'desembolso', 'spending', 'budget', 'orcamento', 'verba', 'funds', 'utilizado', 'utilizada', 'used', 'usado', 'usada', 'usados', 'usadas', 'aplicado', 'aplicada', 'aplicacao', 'aplicacoes', 'applied', 'desembolsado', 'desembolsada', 'disbursed', 'investido', 'investida', 'invested', 'publicitario', 'publicitaria', 'orcamento', 'executado', 'executada', 'aquisicao', 'acquisition', 'buying', 'realizado', 'realizada', 'consumido', 'consumida', 'executado', 'executada', 'billing', 'cobranca', 'income', 'earnings', 'earning', 'renda', 'ganho', 'ganhos', 'arrecadacao', 'proceeds', 'proceed', 'signups', 'signup', 'all', 'onsite', 'offsite', 'estimated', 'partner', 'publisher', 'youtube', 'google', 'meta', 'native', 'platform', 'plataforma', 'channel', 'canal', 'cross', 'device', 'view', 'through', 'online', 'offline', 'digital', 'comercial', 'financeira', 'financeiro', 'operacional', 'recorrente', 'liquido', 'liquida', 'bruto', 'bruta', 'net', 'gross', 'geral', 'de', 'do', 'da', 'dos', 'das', 'em', 'in', 'of', 'nos', 'nas', 'no', 'na', 'com', 'para', 'engajamento', 'engajamentos', 'engagement', 'interacao', 'interacoes', 'interaction', 'reacao', 'reacoes', 'reaction', 'curtida', 'curtidas', 'comentario', 'comentarios', 'compartilhamento', 'compartilhamentos', 'salvamento', 'salvamentos', 'visualizacao', 'visualizacoes', 'impressao', 'impressoes', 'clique', 'cliques', 'alcance', 'reach', 'frequencia', 'frequency', 'sessao', 'sessoes', 'session', 'sessions']);
    const restoDinheiro25 = tokens.filter((token) => !qualificador25.has(token)
      && !dominio25.has(token));
    if (restoDinheiro25.length) {
      return { conceito: 'dinheiro_sem_mapeamento', erro25: `campo numerico nao reconhecido em ${base}: metrica de dinheiro sem mapeamento nao importa em silencio` };
    }
  }
  return null;
}

// Conceito canonico, volta 26: imposto com qualificador de
// recolhimento, retencao, vencimento e cobranca canoniza com
// sinal negativo, contribuicao sem direcao tributaria ou de
// recebimento erro claro nunca receita, valor liquido ou bruto
// sem cabeca erro claro nunca cru, limite e saldo com periodo
// canonizam em centavos com sinal positivo e unidade provada,
// pagamento com direcao por sinonimo de entrada e saida canoniza
// com sinal certo ou erro claro.
function conceitoCanonico26(nome) {
  const base = String(nome || '');
  const tokens = base.split('_').filter(Boolean);
  const tem = (...palavras) => palavras.some((palavra) => tokens.includes(palavra));
  const marcador26 = tem('amount', 'amounts', 'value', 'values', 'valor', 'valores', 'montante', 'quantia', 'total', 'totais', 'centavos', 'cents', 'cent', 'centavo');
  const qualificador26 = new Set(['amount', 'amounts', 'value', 'values', 'valor', 'valores', 'montante', 'quantia', 'total', 'totais', 'centavos', 'cents', 'cent', 'centavo', 'micros', 'micro', 'milli', 'de', 'do', 'da', 'dos', 'das', 'of', 'in', 'em', 'parcial', 'parciais', 'integral', 'integrais', 'mensal', 'mensais', 'anual', 'anuais', 'diario', 'diaria', 'semanal', 'semanais', 'monthly', 'daily', 'annual', 'weekly', 'recorrente', 'recorrentes', 'liquido', 'liquida', 'bruto', 'bruta', 'net', 'gross', 'geral', 'acumulado', 'acumulada', 'pendente', 'pendentes', 'pending', 'aprovado', 'aprovada', 'approved', 'confirmado', 'confirmada', 'confirmed', 'collected', 'recolhido', 'recolhida', 'recolhidos', 'recolhidas', 'withheld', 'retido', 'retida', 'retidos', 'retidas', 'deducted', 'descontado', 'descontada', 'charged', 'cobrado', 'cobrada', 'applied', 'aplicado', 'aplicada', 'due', 'owed', 'payable', 'receivable', 'vencido', 'vencida', 'a', 'pagar', 'receber', 'settled', 'liquidado', 'liquidada', 'cleared', 'processed', 'processado', 'processada', 'tributaria', 'tributario', 'social', 'previdenciaria', 'previdenciario', 'inss', 'pis', 'cofins', 'icms', 'iss', 'irpf', 'darf', 'vat', 'iva', 'pago', 'paga', 'pagos', 'pagas', 'paid', 'recebido', 'recebida', 'recebidos', 'recebidas', 'received', 'doado', 'doada', 'donated', 'rate', 'rates', 'percent', 'percentage', 'percentual', 'percentuais', 'taxa', 'taxas', 'fee', 'fees']);
  const restoSoQualificador26 = (cabecas) => tokens
    .filter((token) => !cabecas.includes(token))
    .every((token) => qualificador26.has(token));
  const cabecasImposto26 = ['tax', 'taxes', 'imposto', 'impostos', 'tributo', 'tributos', 'vat', 'iva', 'icms', 'iss', 'pis', 'cofins', 'irpf', 'darf'];
  if (tem(...cabecasImposto26)) {
    if (tem('rate', 'rates', 'percent', 'percentage', 'percentual', 'percentuais') && !marcador26) {
      return { conceito: 'taxa_imposto', extra: 'taxa_imposto', tipo: 'taxa' };
    }
    if (restoSoQualificador26(cabecasImposto26)) {
      return { conceito: 'imposto_centavos', extra: 'imposto_centavos', tipo: 'dinheiro_sinal', sinal: -1 };
    }
    return { conceito: 'imposto_sem_mapeamento', erro25: `campo numerico nao reconhecido em ${base}: imposto sem mapeamento nao importa em silencio` };
  }
  const cabecasContribuicao26 = ['contribuicao', 'contribuicoes', 'contribution', 'contributions'];
  if (tem(...cabecasContribuicao26)) {
    const tributaria26 = tem('tributaria', 'tributario', 'social', 'previdenciaria', 'previdenciario', 'inss', 'pis', 'cofins', 'icms', 'iss', 'irpf', 'darf', 'recolhido', 'recolhida', 'recolhidos', 'recolhidas', 'withheld', 'retido', 'retida', 'pago', 'paga', 'pagos', 'pagas', 'paid', 'deducted', 'descontado', 'descontada');
    const recebida26 = tem('recebido', 'recebida', 'recebidos', 'recebidas', 'received', 'doado', 'doada', 'donated', 'entrada', 'entradas', 'incoming');
    if (restoSoQualificador26(cabecasContribuicao26) && tributaria26 && !recebida26) {
      return { conceito: 'contribuicao_tributaria_centavos', extra: 'contribuicao_tributaria_centavos', tipo: 'dinheiro_sinal', sinal: -1 };
    }
    if (restoSoQualificador26(cabecasContribuicao26) && recebida26 && !tributaria26) {
      return { conceito: 'contribuicao_recebida_centavos', extra: 'contribuicao_recebida_centavos', tipo: 'dinheiro_sinal', sinal: 1 };
    }
    return { conceito: 'contribuicao_sem_direcao', erro25: `campo numerico nao reconhecido em ${base}: contribuicao sem direcao nao importa como receita` };
  }
  const cabecasPagamento26 = ['payment', 'payments', 'pagamento', 'pagamentos'];
  if (tem(...cabecasPagamento26) && marcador26) {
    const entrada26 = tem('recebido', 'recebida', 'recebidos', 'recebidas', 'received', 'incoming', 'entrada', 'entradas', 'cliente', 'clientes', 'customer', 'customers', 'creditado', 'creditada', 'credited', 'depositado', 'depositada', 'deposited', 'arrecadado', 'arrecadada', 'collected', 'captado', 'captada');
    const saida26 = tem('pago', 'paga', 'pagos', 'pagas', 'paid', 'outgoing', 'saida', 'saidas', 'fornecedor', 'fornecedores', 'supplier', 'suppliers', 'debitado', 'debitada', 'debited', 'enviado', 'enviada', 'sent', 'sacado', 'sacada', 'withdrawn', 'desembolsado', 'desembolsada', 'disbursed', 'repassado', 'repassada');
    const restoPagamento26 = tokens.filter((token) => !cabecasPagamento26.includes(token)
      && !qualificador26.has(token)
      && !['recebido', 'recebida', 'recebidos', 'recebidas', 'received', 'incoming', 'entrada', 'entradas', 'cliente', 'clientes', 'customer', 'customers', 'creditado', 'creditada', 'credited', 'depositado', 'depositada', 'deposited', 'arrecadado', 'arrecadada', 'collected', 'captado', 'captada', 'pago', 'paga', 'pagos', 'pagas', 'paid', 'outgoing', 'saida', 'saidas', 'fornecedor', 'fornecedores', 'supplier', 'suppliers', 'debitado', 'debitada', 'debited', 'enviado', 'enviada', 'sent', 'sacado', 'sacada', 'withdrawn', 'desembolsado', 'desembolsada', 'disbursed', 'repassado', 'repassada'].includes(token));
    if (!restoPagamento26.length && entrada26 && !saida26) {
      return { conceito: 'pagamento_recebido_centavos', extra: 'pagamento_recebido_centavos', tipo: 'dinheiro_sinal', sinal: 1 };
    }
    if (!restoPagamento26.length && saida26 && !entrada26) {
      return { conceito: 'pagamento_realizado_centavos', extra: 'pagamento_realizado_centavos', tipo: 'dinheiro_sinal', sinal: -1 };
    }
    return { conceito: 'pagamento_sem_direcao', erro25: `campo numerico nao reconhecido em ${base}: pagamento sem direcao nao importa como receita` };
  }
  if (tem('valor', 'valores', 'amount', 'amounts', 'value', 'values', 'montante', 'quantia')
    && tokens.every((token) => ['valor', 'valores', 'amount', 'amounts', 'value', 'values', 'montante', 'quantia', 'liquido', 'liquida', 'bruto', 'bruta', 'net', 'gross', 'total', 'totais', 'geral', 'acumulado', 'acumulada', 'mensal', 'mensais', 'diario', 'diaria', 'anual', 'anuais', 'semanal', 'semanais', 'monthly', 'daily', 'annual', 'weekly', 'parcial', 'parciais', 'integral', 'integrais', 'pendente', 'pendentes', 'pending', 'aprovado', 'aprovada', 'approved', 'confirmado', 'confirmada', 'confirmed'].includes(token))) {
    return { conceito: 'dinheiro_sem_cabeca', erro25: `campo numerico nao reconhecido em ${base}: valor sem cabeca de dinheiro nao importa em silencio` };
  }
  if ((tem('limite', 'limites', 'limit', 'limits', 'saldo', 'saldos', 'balance', 'balances'))
    && tem('mensal', 'mensais', 'diario', 'diaria', 'anual', 'anuais', 'semanal', 'semanais', 'monthly', 'daily', 'annual', 'weekly')) {
    const traducao26 = {
      mensal: 'mensal', mensais: 'mensal', monthly: 'mensal',
      diario: 'diario', diaria: 'diario', daily: 'diario',
      anual: 'anual', anuais: 'anual', annual: 'anual',
      semanal: 'semanal', semanais: 'semanal', weekly: 'semanal',
      cartao: 'cartao', card: 'cartao', credito: 'credito', credit: 'credito',
      debito: 'debito', debit: 'debito', conta: 'conta', account: 'conta',
      carteira: 'carteira', wallet: 'carteira', banco: 'banco', bank: 'banco',
      caixa: 'caixa', cash: 'caixa', disponivel: 'disponivel', available: 'disponivel',
      restante: 'restante', remaining: 'restante', atual: 'atual', current: 'atual',
      pendente: 'pendente', pending: 'pendente', outstanding: 'pendente',
      bloqueado: 'bloqueado', blocked: 'bloqueado', congelado: 'congelado', frozen: 'congelado',
      prepago: 'prepago', prepaid: 'prepago', bonus: 'bonus', total: 'total', geral: 'geral',
      gasto: 'gasto', spending: 'gasto', compra: 'compra', purchase: 'compra',
      saque: 'saque', withdrawal: 'saque', fundos: 'fundos', funds: 'fundos',
    };
    const resto26 = tokens.filter((token) => !['limite', 'limites', 'limit', 'limits', 'saldo', 'saldos', 'balance', 'balances', 'de', 'do', 'da', 'dos', 'das', 'of', 'amount', 'amounts', 'value', 'values', 'valor', 'valores', 'montante', 'quantia', 'centavos', 'cents', 'centavo', 'cent'].includes(token)
      && !traducao26[token]);
    if (resto26.length) {
      return { conceito: 'saldo_limite_sem_mapeamento', erro25: `campo numerico nao reconhecido em ${base}: saldo ou limite sem mapeamento nao importa em silencio` };
    }
    const ehLimite26 = tem('limite', 'limites', 'limit', 'limits');
    const qualificadores26 = [...new Set(tokens.filter((token) => traducao26[token]).map((token) => traducao26[token]))];
    const canonico26 = `${ehLimite26 ? 'limite' : 'saldo'}${qualificadores26.length ? `_${qualificadores26.join('_')}` : '_conta'}_centavos`;
    return { conceito: canonico26, extra: canonico26, tipo: 'dinheiro_sinal', sinal: 1 };
  }
  return conceitoCanonico25(nome);
}
function centavosConceito24(valor, conceito, nome) {
  exigirValorNumerico(valor, nome);
  const tokens = String(nome || '').split('_').filter(Boolean);
  let centavosValor;
  if (tokens.includes('centavos') || tokens.includes('cents') || tokens.includes('centavo') || tokens.includes('cent')) {
    if (!Number.isInteger(numero(valor, NaN))) {
      throw new Error(`valor invalido em ${nome}: centavos fracionario nao importa`);
    }
    centavosValor = inteiro(valor);
  } else if (tokens.includes('micros') || tokens.includes('micro')) {
    centavosValor = centavos(numero(valor, NaN) / 1000000);
  } else if (tokens.includes('milli')) {
    centavosValor = Math.round(numero(valor, NaN) / 10);
  } else {
    centavosValor = centavos(valor);
  }
  return Math.abs(centavosValor) * (conceito.sinal || 1);
}

function valorNumericoValido(valor, opcoes = {}) {
  if (typeof valor === 'number') return Number.isFinite(valor);
  if (typeof valor !== 'string') return false;
  if (!opcoes.permitirPercentual && valor.includes('%')) return false;
  const texto = valor.trim()
    .replace(/^-\s*(?:R\$|US\$|\$|€|£)\s*/i, '-')
    .replace(/^(?:R\$|US\$|\$|€|£)\s*/i, '')
    .replace(/\s*(?:R\$|US\$|\$|€|£|%)\s*$/i, '')
    .replace(/\s/g, '');
  if (!texto) return false;
  return /^-?\d{1,3}(?:\.\d{3})+(?:,\d+)?$/.test(texto)
    || /^-?\d{1,3}(?:,\d{3})+(?:\.\d+)?$/.test(texto)
    || /^-?(?:\d+(?:[.,]\d*)?|[.,]\d+)$/.test(texto);
}
function exigirValorNumerico(valor, campoNome, opcoes = {}) {
  if (!valorNumericoValido(valor, opcoes)) {
    throw new Error(`valor invalido em ${campoNome}: esperado numero, nao importa como zero`);
  }
  if (numero(valor, NaN) < 0) {
    throw new Error(`valor negativo em ${campoNome}: metrica negativa nao importa`);
  }
}
// Data inexistente e erro claro, volta 9: 2026-02-30, mes 13 e dia
// 32 nao importam como data. Data e hora reais, com ano bissexto
// conferido, continuam entrando.
function dataRealProvada(valorBruto) {
  // Data array, objeto, numero ou booleano e erro claro, volta 10,
  // nunca texto juntado da lista. Ano 0000 nao e data real.
  if (typeof valorBruto !== 'string') return null;
  const texto = valorBruto.trim();
  // Formato brasileiro dia primeiro, volta 10 e 11: 17/12/2026,
  // 17-12-2026 e 17.12.2026 importam como 2026-12-17, igual ao ISO.
  const brasileiro = texto.match(/^(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})(?:[t ](\d{2}):(\d{2})(?::(\d{2})(?:\.\d+)?)?)?$/);
  const achado = brasileiro
    ? [brasileiro[0], brasileiro[3], brasileiro[2], brasileiro[1], brasileiro[4], brasileiro[5], brasileiro[6]]
    : texto.match(/^(\d{4})[-/](\d{1,2})[-/](\d{1,2})(?:[t ](\d{2}):(\d{2})(?::(\d{2})(?:\.\d+)?)?(?:z|[+-]\d{2}:?\d{2})?)?$/i);
  if (!achado) return null;
  const ano = Number(achado[1]);
  const mes = Number(achado[2]);
  const dia = Number(achado[3]);
  if (ano < 1 || mes < 1 || mes > 12 || dia < 1) return null;
  const bissexto = ano % 4 === 0 && (ano % 100 !== 0 || ano % 400 === 0);
  const diasNoMes = [31, bissexto ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][mes - 1];
  if (dia > diasNoMes) return null;
  if (achado[4] !== undefined
    && (Number(achado[4]) > 23 || Number(achado[5]) > 59
      || (achado[6] !== undefined && Number(achado[6]) > 59))) return null;
  return `${String(ano).padStart(4, '0')}-${String(mes).padStart(2, '0')}-${String(dia).padStart(2, '0')}`;
}

// Unidade por sufixo, volta 21: milli, milliunits, micro,
// micros, cent, cents, centavo, centavos, in_cents, in_micros,
// in_milli e in_centavos convertem pela unidade declarada no
// nome, gasto e receita, sem extra e sem erro de desconhecida.
// Milli e milesimo da moeda, micro e micros e milionesimo,
// cent e centavo ja sao centavos inteiros.
function unidadeColuna21(nome) {
  const tokens = String(nome || '').split('_').filter(Boolean);
  const unidades = {
    milli: 'milli', millis: 'milli', milliunit: 'milli', milliunits: 'milli',
    milesimo: 'milli', milesimos: 'milli',
    micro: 'micro', micros: 'micro', microunit: 'micro', microunits: 'micro',
    cent: 'centavos', cents: 'centavos', centavo: 'centavos', centavos: 'centavos',
  };
  let indice = tokens.length - 1;
  if (indice >= 1 && unidades[tokens[indice]] && tokens[indice - 1] === 'in') indice -= 1;
  if (indice < 1 || !unidades[tokens[indice === tokens.length - 1 ? indice : tokens.length - 1]]) {
    const posicao = tokens.findIndex((token) => unidades[token]);
    if (posicao < 1) return null;
    return { unidade: unidades[tokens[posicao]], base: tokens.filter((token, i) => i !== posicao && token !== 'in').join('_') };
  }
  const unidade = unidades[tokens[tokens.length - 1]];
  return { unidade, base: tokens.slice(0, indice).join('_') };
}
function centavosUnidade21(valor, unidade, nome) {
  exigirValorNumerico(valor, nome);
  const numeroValor = numero(valor, NaN);
  if (unidade === 'centavos') {
    if (!Number.isInteger(numeroValor)) throw new Error(`valor invalido em ${nome}: centavos fracionario nao importa`);
    return inteiro(valor);
  }
  if (unidade === 'milli') return Math.round(numeroValor / 10);
  return centavos(numeroValor / 1000000);
}
function normalizarMetrica(row, plataformaPadrao, fontePadrao = 'importacao') {
  if (!row || typeof row !== 'object' || Array.isArray(row)) throw new Error('linha de metrica invalida: esperado objeto');
  // Campo numerico invalido erra claro antes da trava de segredo,
  // volta 15: saldo_conta, checkout_value e cobranca com abc sao
  // metrica invalida com erro de valor, sem vazar o valor no erro.
  // Campo de segredo sem cara de metrica continua recusado abaixo.
  for (const [chave, valor] of Object.entries(row)) {
    const normalizada = normalizarNomeColuna(chave);
    if (valor === undefined || valor === '') continue;
    if (valor === null && normalizada === 'receita_centavos') continue;
    const campoTextoConhecido = normalizada.split('_').some((token) => ['data', 'date', 'dia', 'day', 'reporting', 'starts', 'ends', 'inicio', 'fim', 'plataforma', 'platform', 'canal', 'conjunto', 'adset', 'criativo', 'keyword', 'source'].includes(token));
    if (!campoTextoConhecido && temCaraMetrica(normalizada) && !valorNumericoValido(valor, { permitirPercentual: true })) {
      throw new Error(`valor invalido em ${normalizada}: esperado numero, nao importa como zero`);
    }
  }
  const segredo = contemSegredo(row);
  if (segredo) throw new Error(`campo de segredo recusado: ${segredo}`);
  // Cabecalho registrado normaliza acento, caixa, parenteses e
  // separador, volta 4: Day, Dia e Valor usado (BRL) viram alias.
  const linha = {};
  for (const [chave, valor] of Object.entries(row)) {
    const normalizada = normalizarNomeColuna(chave);
    if (linha[normalizada] === undefined) { linha[normalizada] = valor; continue; }
    // Mesma coluna em grafia diferente, volta 13: receita e
    // Receita divergentes nao somem na normalizacao, viram
    // duplicada conferida abaixo igual a cabecalho repetido.
    if (JSON.stringify(linha[normalizada]) === JSON.stringify(valor)) continue;
    let sufixo = 2;
    while (linha[`${normalizada}__${sufixo}`] !== undefined) sufixo += 1;
    linha[`${normalizada}__${sufixo}`] = valor;
  }
  row = linha;
  const plataforma = String(campo(row, ['plataforma', 'platform', 'canal'], plataformaPadrao || '')).toLowerCase();
  if (!PLATAFORMAS.includes(plataforma)) throw new Error(`plataforma invalida: ${plataforma || 'vazia'}`);
  const plataformaLinha = String(campo(row, ['plataforma', 'platform', 'canal'], '')).toLowerCase();
  if (plataformaPadrao && plataformaLinha && plataformaLinha !== plataformaPadrao) throw new Error(`linha de ${plataformaLinha} recusada no adaptador ${plataformaPadrao}`);
  const dataBruta = campo(row, ['data', 'date', 'dia', 'day', 'reporting_starts', 'reporting_start', 'report_start', 'start_date', 'data_inicio', 'inicio', 'period_start', 'reporting_ends'], '');
  const data = dataRealProvada(dataBruta);
  if (!data) throw new Error('data invalida: esperado data real em AAAA-MM-DD, DD/MM/AAAA, DD-MM-AAAA ou DD.MM.AAAA, nao importa');
  // Gasto ausente ou coluna nao reconhecida e erro claro, volta 7,
  // nunca metrica com zero silencioso. Zero explicito na coluna
  // registrada continua zero provado.
  // Gasto duplicado divergente e erro claro, volta 11: gasto e
  // custo, gasto e gasto_centavos ou cabecalho Gasto repetido com
  // valores diferentes nao importa escolhendo um em silencio.
  // Duplicado com o mesmo valor passa. Custo ou valor investido
  // por anuncio unitario sozinho nao e gasto total.
  const baseColuna = (nome) => nome.replace(/_\d+$/, '');
  const candidatosGasto = [];
  const colunaGastoCentavos = (base) => {
    const tokens = base.split('_').filter(Boolean);
    // Unidade cents e centavos por sufixo, volta 20: amount spent
    // cents, spend cents, cost cents, media spend cents e valor
    // gasto centavos mapeiam gasto sem multiplicar de novo.
    return (tokens.includes('centavos') || tokens.includes('cents'))
      && tokens.some((token) => ['gasto', 'gastos', 'custo', 'custos', 'despesa', 'despesas', 'investimento', 'investimentos', 'spend', 'spent', 'cost', 'amount', 'media', 'valor', 'charged', 'cobrado', 'expenditure', 'outlay', 'disbursement', 'desembolso', 'desembolsado', 'spending', 'budget', 'orcamento', 'verba'].includes(token))
      && tokens.every((token) => ['centavos', 'cents', 'gasto', 'gastos', 'gasta', 'custo', 'custos', 'despesa', 'despesas', 'investimento', 'investimentos', 'spend', 'spent', 'cost', 'amount', 'media', 'midia', 'valor', 'total', 'totais', 'geral', 'de', 'do', 'da', 'em', 'ads', 'ad', 'anuncio', 'anuncios', 'campaign', 'campanha', 'charged', 'cobrado', 'cobrada', 'expenditure', 'expenditures', 'outlay', 'outlays', 'disbursement', 'disbursements', 'desembolso', 'desembolsos', 'desembolsado', 'desembolsada', 'spending', 'budget', 'orcamento', 'verba', 'investido', 'investida', 'utilizado', 'utilizada', 'realizado', 'realizada', 'used', 'aplicado', 'aplicada', 'consumido', 'consumida', 'executado', 'executada', 'consumed', 'invested', 'applied', 'disbursed'].includes(token));
  };
  for (const nome of Object.keys(row)) {
    const base = baseColuna(nome);
    // Gasto_centavos nulo ou vazio presente e valor invalido, nao
    // ausencia, igual a abc e N/A nas voltas anteriores. Centavos
    // em qualquer posicao, volta 13: gasto_centavos_total e
    // gasto_total_centavos nao multiplicam de novo.
    if (colunaGastoCentavos(base) && row[nome] !== undefined) {
      exigirValorNumerico(row[nome], nome);
    }
    if (row[nome] === undefined || row[nome] === '' || row[nome] === null) continue;
    const unidadeGasto21 = unidadeColuna21(base);
    if (unidadeGasto21
      && (COLUNAS_GASTO.includes(unidadeGasto21.base)
        || colunaGastoEstrutural(unidadeGasto21.base)
        || ['amount', 'valor', 'funds', 'budget', 'orcamento', 'verba'].includes(unidadeGasto21.base)
        || unidadeGasto21.base.split('_').some((token) => ['gasto', 'gastos', 'custo', 'custos', 'despesa', 'despesas', 'investimento', 'investment', 'spend', 'spent', 'cost', 'expense', 'expenses', 'charged', 'expenditure', 'outlay', 'disbursement', 'desembolso', 'spending', 'funds'].includes(token))
          && !unidadeGasto21.base.split('_').some((token) => ['receita', 'revenue', 'sales', 'sale', 'venda', 'vendas', 'earnings', 'income', 'proceeds'].includes(token)))) {
      candidatosGasto.push({ nome, centavos: centavosUnidade21(row[nome], unidadeGasto21.unidade, nome) });
    } else if (colunaGastoCentavos(base)) {
      exigirValorNumerico(row[nome], 'gasto_centavos');
      if (!Number.isInteger(numero(row[nome], NaN))) {
        throw new Error('valor invalido em gasto_centavos: centavos fracionario nao importa');
      }
      candidatosGasto.push({ nome, centavos: inteiro(row[nome]) });
    } else if (colunaGastoMicros(base)) {
      exigirValorNumerico(row[nome], nome);
      candidatosGasto.push({ nome, centavos: centavos(numero(row[nome], NaN) / 1000000) });
    } else if (COLUNAS_GASTO.includes(base) || colunaGastoEstrutural(base)) {
      exigirValorNumerico(row[nome], nome);
      candidatosGasto.push({ nome, centavos: centavos(row[nome]) });
    } else if (colunaGastoUnitaria(base)) {
      exigirValorNumerico(row[nome], nome);
    }
  }
  if (!candidatosGasto.length) {
    if (Object.keys(row).some((nome) => colunaGastoUnitaria(baseColuna(nome))
      && row[nome] !== undefined && row[nome] !== '')) {
      throw new Error('coluna de gasto unitario nao e gasto total: custo ou valor investido por anuncio nao importa como gasto total');
    }
    throw new Error('coluna de gasto nao reconhecida ou ausente na linha de metrica');
  }
  if (new Set(candidatosGasto.map((candidato) => candidato.centavos)).size > 1) {
    throw new Error('gasto duplicado divergente: colunas de gasto com valores diferentes nao importam');
  }
  const gastoCentavos = candidatosGasto[0].centavos;
  // Receita estrutural e duplicada divergente, volta 12 e 13:
  // receita, revenue, faturamento e valor de conversao, com total,
  // geral, liquido, bruto ou centavos em qualquer grafia, camelCase
  // incluido, sao receita conferida. Receita_total, receitaTotal,
  // receita_liquida e faturamento_bruto com objeto, array, abc,
  // null ou negativo e erro claro, e valor valido mapeia em vez de
  // sumir como null. Duplicada divergente do mesmo conceito, como
  // receita e receitaTotal diferentes, nao importa escolhendo uma
  // em silencio. Liquida, bruta e recorrente sao conceito distinto
  // da receita comum: com receita comum presente ela mapeia e o
  // conceito distinto e conferido, sozinho o conceito distinto
  // mapeia com prioridade liquida, recorrente e bruta. Centavos em
  // qualquer posicao nao multiplica de novo.
  // Receita por conceito, volta 14: valor de compra, venda,
  // pedido, transacao e conversao e receita em portugues e
  // ingles, como valor_vendas, purchase_value, conversion_value,
  // sales_value, order_value e transaction_value. Receita
  // operacional e financeira sao conceito distinto com prioridade
  // registrada. Receita por cliente nao e receita total e fica
  // como metrica extra preservada, sem mapear como total.
  const colunaReceitaPorUnidade = (nome) => {
    const tokens = String(nome || '').split('_').filter(Boolean);
    return (tokens.includes('por') || tokens.includes('per'))
      && tokens.some((token) => ['cliente', 'clientes', 'usuario', 'usuarios', 'pedido', 'pedidos', 'conta', 'contas', 'assinante', 'assinantes', 'customer', 'customers', 'user', 'users', 'order', 'orders'].includes(token))
      && tokens.some((token) => ['receita', 'revenue', 'faturamento', 'valor', 'value'].includes(token));
  };
  const colunaReceitaEstrutural = (nome) => {
    const tokens = String(nome || '').split('_').filter(Boolean);
    if (colunaReceitaPorUnidade(nome)) return false;
    // Dinheiro que nao e receita, volta 24: reembolso, taxa,
    // comissao, bonus, cashback, payout, saque e deposito com
    // amount, valor ou total sao conceito proprio com sinal,
    // nunca receita nem duplicada contra receita.
    const conceitoNaoReceita24 = conceitoCanonico26(nome);
    if (conceitoNaoReceita24 && (conceitoNaoReceita24.tipo === 'dinheiro_sinal' || conceitoNaoReceita24.erro25)) return false;
    // Receita por conceito, volta 15: checkout, conversao total,
    // pedido total, ecommerce e vendas total sao receita em
    // portugues e ingles, como checkout_value,
    // all_conversions_value, pedido_total, order_total,
    // valor_ecommerce, vendas_total e ecommerce_revenue. Vendas
    // totais e pedidos totais no plural continuam contagem.
    // Receita por conceito, volta 16: venda bruta e liquida,
    // pagamento, valor pago, valor recebido, renda, ganhos, total
    // de vendas em ingles, cesta e carrinho sao receita, nunca
    // contagem de vendas. Vendas totais e pedidos totais no plural
    // em portugues continuam contagem, pedidos pagos continua
    // contagem, initiate_checkout e funil preservado fora daqui.
    // Receita por conceito com conector e plataforma, volta 17:
    // valor faturado, quantia recebida, valor liquidado,
    // creditado e arrecadado, arrecadacao, total vendido, renda
    // operacional, valor de conversao onsite e offsite, receita
    // estimada, de parceiro, publisher, anuncio e YouTube sao
    // receita ou duplicada divergente, nunca extra silencioso
    // nem erro de desconhecida. Centavos de receita total, como
    // sales_total_centavos, mapeia sem multiplicar.
    const dinheiro22 = ['payout', 'payouts', 'settlement', 'settlements', 'commission', 'commissions', 'refund', 'refunds', 'profit', 'profits', 'bonus', 'bonuses', 'cashback', 'cashbacks', 'rebate', 'rebates', 'dividend', 'dividends', 'royalty', 'royalties', 'allowance', 'allowances', 'stipend', 'stipends', 'reimbursement', 'reimbursements', 'repayment', 'repayments', 'compensation', 'compensations', 'subsidy', 'subsidies', 'donation', 'donations', 'contribution', 'contributions', 'repasse', 'repasses', 'liquidacao', 'liquidacoes', 'comissao', 'comissoes', 'reembolso', 'reembolsos', 'estorno', 'estornos', 'lucro', 'lucros', 'dividendo', 'dividendos', 'subsidio', 'subsidios', 'doacao', 'doacoes', 'contribuicao', 'contribuicoes', 'deposito', 'depositos', 'deposit', 'deposits', 'saque', 'saques', 'withdrawal', 'withdrawals', 'transferencia', 'transferencias', 'transfer', 'transfers', 'recebimento', 'recebimentos', 'collection', 'collections', 'salario', 'salarios', 'salary', 'salaries', 'wage', 'wages', 'aluguel', 'alugueis', 'rent', 'rents', 'juros', 'interest', 'taxa', 'taxas', 'fee', 'fees', 'tarifa', 'tarifas', 'imposto', 'impostos', 'tax', 'taxes'];
    const cabeca = tokens.some((token) => ['receita', 'revenue', 'faturamento', 'ecommerce', 'billing', 'cobranca', 'income', 'earnings', 'earning', 'renda', 'rendas', 'ganho', 'ganhos', 'arrecadacao', 'arrecadacoes', 'proceeds', 'proceed'].includes(token))
      || (tokens.some((token) => dinheiro22.includes(token))
        && tokens.some((token) => ['amount', 'amounts', 'total', 'totais', 'value', 'values', 'valor', 'valores', 'montante', 'quantia', 'centavos', 'cents', 'micros', 'micro', 'milli', 'cent', 'centavo'].includes(token)))
      || (tokens.length === 2 && tokens[1] === 'total'
        && ['purchase', 'transaction', 'checkout', 'order', 'sale', 'payment', 'refund', 'commission', 'payout', 'profit', 'bonus', 'cashback', 'settlement', 'compra', 'transacao', 'pedido', 'venda', 'pagamento', 'reembolso', 'comissao', 'lucro', 'repasse', 'liquidacao', 'deposito', 'saque', 'transferencia', 'recebimento'].includes(tokens[0]))
      || (tokens.length === 2 && tokens[0] === 'total'
        && ['purchase', 'transaction', 'checkout', 'order', 'sale', 'payment', 'refund', 'commission', 'payout', 'profit', 'bonus', 'cashback', 'settlement'].includes(tokens[1]))
      || (tokens.some((token) => ['sales', 'sale', 'vendas', 'venda', 'orders', 'order', 'pedidos', 'pedido', 'compras', 'compra', 'purchases', 'purchase', 'checkout', 'conversions', 'conversion', 'conversoes', 'conversao'].includes(token))
        && tokens.some((token) => ['micros', 'micro', 'milli', 'milliunits', 'cents', 'cent', 'centavos', 'centavo'].includes(token)))
      || ((tokens.includes('valor') || tokens.includes('value') || tokens.includes('amount') || tokens.includes('montante') || tokens.includes('quantia'))
        && tokens.some((token) => ['conversao', 'conversoes', 'conversion', 'conversions', 'venda', 'vendas', 'sale', 'sales', 'pedido', 'pedidos', 'order', 'orders', 'compra', 'compras', 'purchase', 'purchases', 'transacao', 'transacoes', 'transaction', 'transactions', 'checkout', 'ecommerce', 'pagamento', 'pagamentos', 'payment', 'payments', 'carrinho', 'cesta', 'basket', 'cart', 'recebido', 'recebida', 'recebidos', 'recebidas', 'pago', 'paga', 'paid', 'received', 'faturado', 'faturada', 'faturados', 'faturadas', 'liquidado', 'liquidada', 'liquidados', 'liquidadas', 'creditado', 'creditada', 'creditados', 'creditadas', 'arrecadado', 'arrecadada', 'arrecadados', 'arrecadadas', 'vendido', 'vendida', 'vendidos', 'vendidas', 'depositado', 'depositada'].includes(token)))
      || (tokens.includes('total')
        && tokens.some((token) => ['pedido', 'order', 'venda', 'checkout', 'ecommerce', 'conversao', 'conversion', 'pagamento', 'payment', 'paid', 'recebido', 'income', 'earnings', 'basket', 'cart', 'carrinho', 'cesta', 'vendido', 'vendida', 'vendidos', 'vendidas', 'arrecadado', 'arrecadada', 'faturado', 'faturada', 'liquidado', 'creditado'].includes(token)))
      || (tokens.includes('total') && tokens.some((token) => ['sales', 'sale', 'vendas'].includes(token))
        && !tokens.some((token) => ['de', 'da', 'do', 'das', 'dos', 'count', 'numero', 'quantidade', 'number'].includes(token)))
      || (tokens.some((token) => ['venda', 'vendas', 'sale', 'sales'].includes(token))
        && tokens.some((token) => ['bruto', 'bruta', 'brutos', 'brutas', 'liquido', 'liquida', 'liquidos', 'liquidas', 'gross', 'net'].includes(token)))
      || (tokens.some((token) => ['basket', 'cart', 'carrinho', 'cesta'].includes(token))
        && tokens.some((token) => ['valor', 'value', 'amount', 'total'].includes(token)))
      || (tokens.some((token) => ['paid', 'received', 'recebido', 'recebida', 'pago', 'paga'].includes(token))
        && tokens.some((token) => ['amount', 'valor', 'value', 'total', 'montante'].includes(token)))
      || (tokens.includes('checkout') && tokens.includes('revenue'));
    if (!cabeca) return false;
    const permitidoReceita = new Set(['receita', 'revenue', 'faturamento', 'valor', 'value', 'conversao', 'conversoes', 'conversion', 'conversions', 'venda', 'vendas', 'sale', 'sales', 'pedido', 'pedidos', 'order', 'orders', 'compra', 'compras', 'purchase', 'purchases', 'transacao', 'transacoes', 'transaction', 'transactions', 'total', 'totais', 'geral', 'centavos', 'cents', 'micros', 'de', 'da', 'do', 'das', 'dos', 'em', 'gerada', 'gerado', 'geradas', 'gerados', 'liquido', 'liquida', 'liquidos', 'liquidas', 'bruto', 'bruta', 'brutos', 'brutas', 'net', 'gross', 'recorrente', 'recorrentes', 'operacional', 'operacionais', 'operating', 'financeira', 'financeiras', 'financeiro', 'financeiros', 'comercial', 'comerciais', 'mensal', 'mensais', 'anual', 'anuais', 'diaria', 'diario', 'semanal', 'semanais', 'all', 'checkout', 'ecommerce', 'commerce', 'online', 'offline', 'onsite', 'offsite', 'digital', 'amount', 'montante', 'quantia', 'billing', 'cobranca', 'pagamento', 'pagamentos', 'payment', 'payments', 'paid', 'received', 'recebido', 'recebida', 'recebidos', 'recebidas', 'pago', 'paga', 'pagos', 'pagas', 'income', 'earnings', 'earning', 'renda', 'rendas', 'ganho', 'ganhos', 'basket', 'cart', 'carrinho', 'cesta', 'faturado', 'faturada', 'faturados', 'faturadas', 'liquidado', 'liquidada', 'liquidados', 'liquidadas', 'creditado', 'creditada', 'creditados', 'creditadas', 'arrecadado', 'arrecadada', 'arrecadados', 'arrecadadas', 'arrecadacao', 'arrecadacoes', 'vendido', 'vendida', 'vendidos', 'vendidas', 'depositado', 'depositada', 'estimated', 'estimado', 'estimada', 'estimados', 'estimadas', 'partner', 'parceiro', 'parceiros', 'publisher', 'publishers', 'ad', 'ads', 'anuncio', 'anuncios', 'youtube', 'google', 'meta', 'native', 'platform', 'plataforma', 'channel', 'canal', 'cross', 'device', 'view', 'through', 'all', 'conversions', 'conversion', 'proceeds', 'proceed', 'payout', 'payouts', 'settlement', 'settlements', 'commission', 'commissions', 'refund', 'refunds', 'profit', 'profits', 'bonus', 'bonuses', 'cashback', 'cashbacks', 'rebate', 'rebates', 'dividend', 'dividends', 'royalty', 'royalties', 'allowance', 'allowances', 'stipend', 'stipends', 'reimbursement', 'reimbursements', 'repayment', 'repayments', 'compensation', 'compensations', 'subsidy', 'subsidies', 'donation', 'donations', 'contribution', 'contributions', 'repasse', 'repasses', 'liquidacao', 'liquidacoes', 'comissao', 'comissoes', 'reembolso', 'reembolsos', 'estorno', 'estornos', 'lucro', 'lucros', 'dividendo', 'dividendos', 'subsidio', 'subsidios', 'doacao', 'doacoes', 'contribuicao', 'contribuicoes', 'deposito', 'depositos', 'deposit', 'deposits', 'saque', 'saques', 'withdrawal', 'withdrawals', 'transferencia', 'transferencias', 'transfer', 'transfers', 'recebimento', 'recebimentos', 'collection', 'collections', 'salario', 'salarios', 'salary', 'salaries', 'wage', 'wages', 'aluguel', 'alugueis', 'rent', 'rents', 'juros', 'interest', 'taxa', 'taxas', 'fee', 'fees', 'tarifa', 'tarifas', 'imposto', 'impostos', 'tax', 'taxes', 'milli', 'millis', 'milliunit', 'milliunits', 'micro', 'microunit', 'microunits', 'cent', 'centavo', 'in', 'signups', 'signup']);
    return tokens.every((token) => permitidoReceita.has(token));
  };
  const candidatosReceita = [];
  for (const nome of Object.keys(row)) {
    const base = baseColuna(nome);
    if (!colunaReceitaEstrutural(base)) continue;
    if (row[nome] === undefined || row[nome] === '') continue;
    // Receita_centavos nula e ausencia provada da propria saida do
    // coletor. Receita_total nula continua valor invalido abaixo.
    if (row[nome] === null && base === 'receita_centavos') continue;
    exigirValorNumerico(row[nome], nome);
    const tokensReceita = base.split('_').filter(Boolean);
    const conceitoReceita = tokensReceita.some((token) => ['liquido', 'liquida', 'liquidos', 'liquidas', 'net'].includes(token))
      ? 'liquida'
      : (tokensReceita.some((token) => ['bruto', 'bruta', 'brutos', 'brutas', 'gross'].includes(token))
        ? 'bruta'
        : (tokensReceita.some((token) => ['recorrente', 'recorrentes'].includes(token)) ? 'recorrente'
          : (tokensReceita.some((token) => ['operacional', 'operacionais'].includes(token)) ? 'operacional'
            : (tokensReceita.some((token) => ['financeira', 'financeiras', 'financeiro', 'financeiros'].includes(token)) ? 'financeira' : 'comum'))));
    const unidadeReceita21 = unidadeColuna21(base);
    if (unidadeReceita21) {
      candidatosReceita.push({ nome, conceito: conceitoReceita, centavos: centavosUnidade21(row[nome], unidadeReceita21.unidade, nome) });
    } else if (tokensReceita.includes('micros')) {
      candidatosReceita.push({ nome, conceito: conceitoReceita, centavos: centavos(numero(row[nome], NaN) / 1000000) });
    } else if (tokensReceita.includes('centavos') || tokensReceita.includes('cents')) {
      if (!Number.isInteger(numero(row[nome], NaN))) {
        throw new Error(`valor invalido em ${nome}: centavos fracionario nao importa`);
      }
      candidatosReceita.push({ nome, conceito: conceitoReceita, centavos: inteiro(row[nome]) });
    } else {
      candidatosReceita.push({ nome, conceito: conceitoReceita, centavos: centavos(row[nome]) });
    }
  }
  for (const conceito of ['comum', 'liquida', 'recorrente', 'operacional', 'financeira', 'bruta']) {
    const doConceito = candidatosReceita.filter((candidato) => candidato.conceito === conceito);
    if (new Set(doConceito.map((candidato) => candidato.centavos)).size > 1) {
      throw new Error('receita duplicada divergente: colunas de receita com valores diferentes nao importam');
    }
  }
  // Duplicidade receita comum contra bruta, volta 21: receita
  // e gross_revenue divergentes param com erro, nunca gross em
  // extra sem erro. Liquida, recorrente, operacional e
  // financeira continuam conceito distinto conferido.
  const comumReceita21 = candidatosReceita.find((candidato) => candidato.conceito === 'comum');
  const brutaReceita21 = candidatosReceita.find((candidato) => candidato.conceito === 'bruta');
  if (comumReceita21 && brutaReceita21 && comumReceita21.centavos !== brutaReceita21.centavos) {
    throw new Error('receita duplicada divergente: colunas de receita com valores diferentes nao importam');
  }
  const receitaEscolhida = ['comum', 'liquida', 'recorrente', 'operacional', 'financeira', 'bruta']
    .map((conceito) => candidatosReceita.find((candidato) => candidato.conceito === conceito))
    .find(Boolean);
  const receitaCentavos = receitaEscolhida ? receitaEscolhida.centavos : null;
  // Contagem por conceito com conector, volta 17: total, numero
  // e quantidade de vendas, pedidos e compras, vendas e pedidos
  // realizados, sales count, number of sales e orders count
  // mapeiam vendas ou pedidos sem virar receita e sem sumir
  // como extra. Total de vendas com conector e contagem, total
  // vendas sem conector continua receita da volta 16. Duplicada
  // divergente do mesmo conceito para, pedidos pagos e
  // subconjunto conferido sem disputar o total de vendas.
  const colunaContagemEstrutural = (nome) => {
    const tokens = String(nome || '').split('_').filter(Boolean);
    if (colunaReceitaEstrutural(nome)) return null;
    // Contagem por conceito e unidade, volta 19: quantity sold,
    // units sold, conversions quantity, leads quantity e qtd
    // vendas mapeiam vendas, conversoes ou leads sem virar
    // receita e sem sumir em extra. Sold, units e qtd sao marca
    // de contagem igual a quantity, count e quantidade.
    const conceito = tokens.some((token) => ['pedidos', 'pedido', 'orders', 'order'].includes(token))
      ? 'pedidos'
      : (tokens.some((token) => ['conversoes', 'conversao', 'conversions', 'conversion'].includes(token))
        && tokens.some((token) => ['quantity', 'quantities', 'quantidade', 'quantidades', 'qtd', 'qty', 'count', 'numero', 'number', 'units', 'unidades', 'total', 'totais', 'geral', 'soma', 'volume'].includes(token))
        ? 'conversoes'
        : (tokens.some((token) => ['leads', 'lead'].includes(token))
          && tokens.some((token) => ['quantity', 'quantities', 'quantidade', 'quantidades', 'qtd', 'qty', 'count', 'numero', 'number', 'units', 'unidades', 'total', 'totais', 'geral', 'soma', 'volume'].includes(token))
          ? 'leads'
          : (tokens.some((token) => ['cliques', 'clique', 'clicks', 'click'].includes(token))
            && tokens.some((token) => ['count', 'total', 'totais', 'quantidade', 'numero', 'number', 'qtd', 'qty', 'volume', 'soma'].includes(token))
            ? 'cliques'
            : (tokens.some((token) => ['signups', 'signup', 'registrations', 'registration', 'cadastros', 'cadastro', 'inscricoes', 'inscricao'].includes(token))
              && (tokens.length === 1 || tokens.some((token) => ['count', 'total', 'totais', 'quantidade', 'numero', 'number', 'qtd', 'qty', 'volume', 'soma'].includes(token)))
              ? 'leads'
              : (tokens.some((token) => ['impressoes', 'impressao', 'impressions', 'impression', 'visualizacoes', 'visualizacao', 'views', 'view'].includes(token))
                && tokens.some((token) => ['count', 'total', 'totais', 'quantidade', 'numero', 'number', 'qtd', 'qty', 'volume', 'soma'].includes(token))
                ? 'impressoes'
                : (tokens.some((token) => ['conversas', 'conversa', 'messages', 'message'].includes(token))
                  && tokens.some((token) => ['count', 'total', 'totais', 'quantidade', 'numero', 'number', 'qtd', 'qty', 'volume', 'soma'].includes(token))
                  ? 'conversas'
                  : (tokens.some((token) => ['alcance', 'reach'].includes(token))
                    && tokens.some((token) => ['count', 'total', 'totais', 'quantidade', 'numero', 'number', 'qtd', 'qty', 'volume', 'soma', 'unique', 'unico', 'unica'].includes(token))
                    ? 'alcance'
                    : (tokens.some((token) => ['checkout', 'checkouts'].includes(token))
                      && tokens.some((token) => ['count', 'counts', 'total', 'totais', 'quantidade', 'numero', 'number', 'qtd', 'qty', 'checkouts', 'checkout'].includes(token))
                      ? 'conversoes'
                      : (tokens.some((token) => ['transactions', 'transaction', 'transacoes', 'transacao', 'items', 'itens', 'item'].includes(token))
                        && tokens.some((token) => ['count', 'counts', 'total', 'totais', 'quantidade', 'numero', 'number', 'qtd', 'qty', 'sold', 'vendidos', 'vendidas', 'purchased'].includes(token))
                        ? 'vendas'
                        : ((tokens.includes('sign') && tokens.includes('up'))
                          || tokens.some((token) => ['signups', 'signup', 'registrations', 'registration'].includes(token)))
                          && tokens.some((token) => ['count', 'counts', 'total', 'totais', 'quantidade', 'numero', 'number', 'qtd', 'qty', 'volume', 'soma'].includes(token))
                          ? 'leads'
                          : (tokens.some((token) => ['vendas', 'venda', 'sales', 'sale', 'compras', 'compra', 'purchases', 'purchase', 'purchased', 'sold', 'vendidas', 'vendidos'].includes(token)) ? 'vendas' : null))))))))));
    if (!conceito) return null;
    const permitidoContagem = new Set(['vendas', 'venda', 'sales', 'sale', 'compras', 'compra', 'purchases', 'purchase', 'pedidos', 'pedido', 'orders', 'order', 'conversoes', 'conversao', 'conversions', 'conversion', 'leads', 'lead', 'cliques', 'clique', 'clicks', 'click', 'signups', 'signup', 'registrations', 'registration', 'cadastros', 'cadastro', 'inscricoes', 'inscricao', 'assinantes', 'assinante', 'subscribers', 'subscriber', 'impressoes', 'impressao', 'impressions', 'impression', 'visualizacoes', 'visualizacao', 'views', 'view', 'conversas', 'conversa', 'messages', 'message', 'sold', 'purchased', 'vendidas', 'vendidos', 'vendida', 'vendido', 'units', 'unit', 'unidades', 'unidade', 'qtd', 'alcance', 'reach', 'checkout', 'checkouts', 'transactions', 'transaction', 'transacoes', 'transacao', 'items', 'itens', 'item', 'sign', 'up', 'counts', 'unique', 'unico', 'unica', 'total', 'totais', 'de', 'da', 'do', 'das', 'dos', 'numero', 'quantidade', 'quantidades', 'quantity', 'quantities', 'qty', 'count', 'number', 'of', 'realizadas', 'realizados', 'realizado', 'realizada', 'efetuadas', 'efetuados', 'concluidas', 'concluidos', 'aprovadas', 'aprovados', 'confirmadas', 'confirmados', 'geral', 'soma', 'volume']);
    if (!tokens.every((token) => permitidoContagem.has(token))) return null;
    if (tokens.length === 1) return conceito;
    if (tokens.some((token) => ['total', 'totais', 'numero', 'quantidade', 'quantidades', 'quantity', 'quantities', 'qty', 'qtd', 'count', 'counts', 'number', 'units', 'unit', 'unidades', 'sold', 'realizadas', 'realizados', 'realizado', 'realizada', 'efetuadas', 'efetuados', 'concluidas', 'concluidos', 'geral', 'soma', 'volume', 'checkouts', 'transactions', 'transacoes'].includes(token))) return conceito;
    return null;
  };
  const candidatosContagem = [];
  for (const nome of Object.keys(row)) {
    const base = baseColuna(nome);
    const conceitoContagem = colunaContagemEstrutural(base);
    if (!conceitoContagem) continue;
    if (row[nome] === undefined || row[nome] === '') continue;
    exigirValorNumerico(row[nome], nome);
    if (!Number.isInteger(numero(row[nome], NaN, 'contagem'))) {
      throw new Error(`valor invalido em ${nome}: contagem fracionaria nao importa, esperado inteiro`);
    }
    candidatosContagem.push({ nome, conceito: conceitoContagem, valor: inteiro(row[nome]) });
  }
  for (const conceito of ['vendas', 'pedidos', 'conversoes', 'leads', 'cliques', 'impressoes', 'conversas', 'alcance']) {
    const doConceito = candidatosContagem.filter((candidato) => candidato.conceito === conceito);
    if (new Set(doConceito.map((candidato) => candidato.valor)).size > 1) {
      throw new Error(`valor duplicado divergente em ${conceito}: colunas de contagem com valores diferentes nao importam`);
    }
  }
  // Duplicada divergente em qualquer metrica, volta 20: leads e
  // leads count, vendas e quantity sold, conversoes e total
  // conversions, impressoes e impressions total divergentes param
  // com erro, nunca sobrescrevem em silencio. Subconjunto com
  // qualificador distinto, organico, ativo, qualificado e link,
  // continua conceito distinto conferido fora daqui.
  const aliasesCanonicos20 = {
    leads: ['leads', 'lead', 'leads_totais', 'total_leads', 'leads_total', 'conversoes_lead', 'signups_total', 'total_signups', 'signup_count', 'signups_count', 'sign_up_count', 'sign_ups_count', 'total_sign_ups', 'registrations_total', 'registration_count', 'registrations_count', 'cadastros_total', 'total_cadastros', 'signups', 'signup', 'registrations', 'registration', 'cadastros', 'cadastro', 'inscricoes', 'inscricao'],
    alcance: ['alcance', 'reach', 'alcance_total', 'total_alcance', 'reach_total', 'total_reach', 'reach_count', 'alcance_count', 'pessoas_alcancadas'],
    vendas: ['vendas', 'venda', 'sales', 'sale', 'compras', 'compra', 'purchases', 'purchase', 'vendas_totais', 'sales_total_count', 'total_orders', 'orders_total', 'orders_count', 'order_count', 'pedidos_totais', 'total_pedidos', 'pedidos_total', 'total_purchases', 'purchases_total', 'purchases_count', 'purchase_count', 'transactions_count', 'transaction_count', 'total_transactions', 'transactions_total', 'items_sold', 'item_sold', 'units_sold', 'quantity_sold', 'transacoes_totais', 'total_transacoes'],
    conversoes: ['conversoes', 'conversao', 'conversions', 'conversion', 'conversoes_totais', 'total_conversoes', 'total_conversions', 'conversions_total', 'conversoes_total', 'conversions_count', 'conversion_count', 'checkout_count', 'checkouts_count', 'total_checkouts', 'checkouts_total'],
    impressoes: ['impressoes', 'impressions', 'impressoes_totais', 'total_impressoes', 'impressions_total', 'total_impressions', 'impressions_count', 'impressoes_count', 'views_total', 'total_views', 'views_count'],
    cliques: ['cliques', 'clicks', 'cliques_totais', 'total_cliques', 'clicks_total', 'total_clicks', 'click_count', 'clicks_count', 'cliques_count', 'total_click_count'],
    conversas: ['conversas', 'conversas_iniciadas', 'messages', 'conversas_totais', 'total_conversas', 'messages_total', 'total_messages', 'messages_count', 'conversas_count'],
  };
  for (const [conceitoCanonico20, aliases20] of Object.entries(aliasesCanonicos20)) {
    const valoresCanonicos20 = [];
    for (const alias20 of aliases20) {
      if (row[alias20] === undefined || row[alias20] === '' || row[alias20] === null) continue;
      exigirValorNumerico(row[alias20], alias20);
      valoresCanonicos20.push(inteiro(row[alias20]));
    }
    for (const candidato20 of candidatosContagem) {
      if (candidato20.conceito === conceitoCanonico20
        || (conceitoCanonico20 === 'vendas' && candidato20.conceito === 'pedidos')) {
        valoresCanonicos20.push(candidato20.valor);
      }
    }
    if (new Set(valoresCanonicos20).size > 1) {
      throw new Error(`valor duplicado divergente em ${conceitoCanonico20}: colunas com valores diferentes nao importam`);
    }
  }
  const contagemEscolhida = ['vendas', 'pedidos']
    .map((conceito) => candidatosContagem.find((candidato) => candidato.conceito === conceito))
    .find(Boolean);
  const vendasContagem = contagemEscolhida ? contagemEscolhida.valor : null;
  const conversoesContagem = (candidatosContagem.find((candidato) => candidato.conceito === 'conversoes') || {}).valor ?? null;
  const leadsContagem = (candidatosContagem.find((candidato) => candidato.conceito === 'leads') || {}).valor ?? null;
  const cliquesContagem = (candidatosContagem.find((candidato) => candidato.conceito === 'cliques') || {}).valor ?? null;
  const impressoesContagem = (candidatosContagem.find((candidato) => candidato.conceito === 'impressoes') || {}).valor ?? null;
  const conversasContagem = (candidatosContagem.find((candidato) => candidato.conceito === 'conversas') || {}).valor ?? null;
  const alcanceContagem = (candidatosContagem.find((candidato) => candidato.conceito === 'alcance') || {}).valor ?? null;
  // Campo numerico opcional presente com valor invalido tambem e
  // erro claro, volta 8, nunca zero silencioso. Ausente ou vazio
  // continua ausente provado.
  // Conversoes, ctr, cpc e alcance objeto, array ou negativo e
  // erro claro, volta 10, igual a impressoes e cliques. Ctr em
  // percentual e forma provada da metrica, o resto nao.
  for (const nomes of [
    ['impressoes', 'impressions'], ['cliques', 'clicks'], ['leads', 'conversoes_lead'],
    ['conversas', 'conversas_iniciadas', 'messages'],
    ['conversas_qualificadas', 'qualificados', 'qualified'],
    ['vendas', 'sales', 'compras', 'purchases'],
    ['frequencia', 'frequency'], ['comentarios_negativos', 'negative_comments'],
    ['conversoes', 'conversao', 'conversions', 'conversion', 'conversoes_totais', 'total_conversoes'],
    ['ctr', 'taxa_clique', 'taxa_de_clique', 'click_through_rate', 'ctr_percentual'],
    ['cpc', 'custo_por_clique', 'cost_per_click', 'cpc_medio', 'cpc_centavos'],
    ['alcance', 'reach', 'alcance_total', 'total_alcance', 'pessoas_alcancadas'],
    ['cpm', 'cpl', 'cpa', 'roas', 'visualizacoes', 'views'],
  ]) {
    for (const presente of nomes) {
      if (row[presente] === undefined || row[presente] === '') continue;
      exigirValorNumerico(row[presente], presente, {
        permitirPercentual: ['frequencia', 'frequency', 'ctr', 'taxa_clique', 'taxa_de_clique', 'click_through_rate', 'ctr_percentual', 'roas', 'roi'].includes(presente),
      });
    }
  }
  // Campo numerico estrutural, volta 11: qualquer coluna da familia
  // de metrica presente e conferida, e alias canonico duplicado
  // divergente, como impressoes e impressoes_totais diferentes,
  // tambem e erro claro em vez de escolher um em silencio.
  const canonicosVistos = new Map();
  for (const nome of Object.keys(row)) {
    if (row[nome] === undefined || row[nome] === '') continue;
    const base = baseColuna(nome);
    // Coluna de receita e contagem ja foi conferida e deduplicada acima.
    if (colunaReceitaEstrutural(base) || colunaContagemEstrutural(base)) continue;
    if (['data', 'date', 'dia', 'day', 'reporting_starts', 'reporting_start', 'report_start', 'start_date', 'data_inicio', 'inicio', 'period_start', 'reporting_ends', 'reporting_end', 'end_date', 'data_fim', 'fim', 'period_end'].includes(base)) continue;
    const estrutural = campoNumericoEstrutural(base);
    if (!estrutural && !temCaraMetrica(base)) continue;
    const tokens = base.split('_');
    exigirValorNumerico(row[nome], nome, {
      permitirPercentual: tokens.some((token) => ['ctr', 'rate', 'taxa', 'percentual', 'percent', 'percentage', 'frequencia', 'frequency', 'roas', 'roi', 'retorno'].includes(token)),
    });
    const conceito23 = conceitoCanonico26(base);
    if (conceito23 && conceito23.erro25) throw new Error(conceito23.erro25);
    if (conceito23) {
      const valor23 = conceito23.tipo === 'dinheiro_sinal'
        ? centavosConceito24(row[nome], conceito23, base)
        : numero(row[nome], 0, conceito23.tipo === 'taxa' ? 'taxa' : conceito23.tipo === 'dinheiro' ? 'dinheiro' : 'contagem');
      if (canonicosVistos.has(conceito23.conceito)
        && canonicosVistos.get(conceito23.conceito) !== valor23) {
        throw new Error(`valor duplicado divergente em ${conceito23.conceito}: colunas com valores diferentes nao importam`);
      }
      canonicosVistos.set(conceito23.conceito, valor23);
      continue;
    }
    // Receita com qualificador desconhecido, volta 14:
    // receita_banana nao some nem vira extra, e erro explicito.
    // Coluna extra comum de custo, gasto, despesa e investimento,
    // como custo_frete, gasto_marketing e despesa_fixa, e
    // preservada como metrica extra abaixo, nao derruba a linha.
    const funilCheckout = tokens.includes('checkout')
      && tokens.some((token) => ['initiate', 'initiated', 'begin', 'start', 'started', 'iniciado', 'iniciada', 'inicio', 'comeco', 'comecado'].includes(token));
    if (!estrutural && !colunaReceitaPorUnidade(base) && !funilCheckout
      && !tokens.some((token) => ['count', 'quantidade', 'contagem'].includes(token))
      && tokens.some((token) => ['receita', 'revenue', 'faturamento', 'checkout', 'ecommerce', 'billing', 'cobranca', 'proceeds', 'proceed', 'earnings', 'earning', 'income', 'renda', 'ganhos', 'arrecadacao'].includes(token))) {
      throw new Error(`campo numerico nao reconhecido em ${nome}: metrica de dinheiro sem mapeamento nao importa em silencio`);
    }
    // Dinheiro ou contagem desconhecido, volta 22: amount,
    // value, valor, count, quantidade e total com cabeca fora
    // do conceito conhecido para com erro claro, nunca extra
    // silencioso. Taxa, medio, por unidade e funil conhecido
    // continuam extra preservado ou mapeado acima.
    if (!estrutural && !colunaReceitaPorUnidade(base) && !funilCheckout && !colunaGastoEstrutural(base)
      && !tokens.some((token) => ['por', 'per', 'medio', 'media', 'taxa', 'rate', 'ctr', 'cpc', 'cpm', 'cpl', 'cpa', 'roas', 'roi', 'ticket', 'preco', 'price', 'margem', 'margin', 'frequencia', 'frequency', 'retencao', 'retention', 'churn', 'engajamento', 'engajamentos', 'interacao', 'interacoes', 'sessao', 'sessoes', 'session', 'sessions', 'usuario', 'usuarios', 'user', 'users', 'seguidor', 'seguidores', 'follower', 'followers', 'download', 'downloads', 'instalacao', 'instalacoes', 'install', 'installs', 'visita', 'visitas', 'visitante', 'visitantes', 'visitor', 'visitors', 'evento', 'eventos', 'event', 'events', 'comentario', 'comentarios', 'comment', 'comments', 'curtida', 'curtidas', 'like', 'likes', 'share', 'shares', 'reacao', 'reacoes', 'reaction', 'reactions', 'spent', 'invested', 'used', 'usado', 'usada', 'investido', 'investida', 'ads', 'anuncios', 'anuncio', 'midia', 'paga', 'pago', 'gasto', 'gastos', 'custo', 'custos', 'despesa', 'despesas', 'investimento', 'investimentos', 'spend', 'cost', 'charged', 'expenditure', 'spending', 'budget', 'orcamento', 'verba', 'micros', 'micro', 'milli', 'cents', 'centavos'].includes(token))
      && tokens.some((token) => ['amount', 'amounts', 'value', 'values', 'valor', 'valores', 'montante', 'quantia', 'count', 'counts', 'quantidade', 'quantidades', 'qtd', 'qty', 'contagem', 'contagens'].includes(token))) {
      throw new Error(`campo numerico nao reconhecido em ${nome}: metrica de dinheiro ou contagem sem mapeamento nao importa em silencio`);
    }
    const canonico = canonicoNumericoEstrutural(base);
    if (!canonico) continue;
    const valorCanonico = canonico === 'frequencia' ? numero(row[nome], 0, 'taxa') : inteiro(row[nome]);
    if (canonicosVistos.has(canonico) && canonicosVistos.get(canonico) !== valorCanonico) {
      throw new Error(`valor duplicado divergente em ${canonico}: colunas com valores diferentes nao importam`);
    }
    canonicosVistos.set(canonico, valorCanonico);
  }
  // Coluna extra preservada, volta 14: coluna numerica valida
  // comum fora do mapeamento canonico, como custo_frete,
  // custo_marketing, despesa_operacional, receita_por_cliente,
  // receita_operacional nao escolhida, engajamentos e roas, e
  // preservada em metricas_extras relida, nao derruba a linha e
  // nao some. Campo com cara de metrica e valor invalido ja
  // errou acima. Texto extra comum continua fora da metrica.
  const colunasConhecidas = new Set([
    'data', 'date', 'dia', 'day', 'reporting_starts', 'reporting_start', 'report_start', 'start_date', 'data_inicio', 'inicio', 'period_start', 'reporting_ends',
    'plataforma', 'platform', 'canal', 'conta', 'account', 'conta_ref', 'account_id', 'cliente', 'client',
    'campanha', 'campaign', 'campaign_name', 'campanha_ref', 'campaign_id', 'conjunto', 'adset', 'ad_group', 'grupo',
    'conjunto_ref', 'adset_id', 'ad_group_id', 'anuncio', 'ad', 'ad_name', 'criativo', 'anuncio_ref', 'ad_id', 'criativo_ref',
    'palavra_chave', 'keyword', 'fonte', 'source',
    'impressoes', 'impressions', 'impressoes_totais', 'total_impressoes', 'impressions_total', 'total_impressions', 'impressoes_organicas', 'impressoes_organicos',
    'cliques', 'clicks', 'cliques_totais', 'total_cliques', 'clicks_total', 'total_clicks', 'cliques_link', 'link_clicks', 'cliques_no_link', 'cliques_de_link', 'cliques_organicos', 'cliques_organicas',
    'leads', 'conversoes_lead', 'leads_totais', 'total_leads', 'leads_ativos', 'leads_qualificados',
    'conversas', 'conversas_iniciadas', 'messages', 'conversas_qualificadas', 'qualificados', 'qualified',
    'vendas', 'sales', 'compras', 'purchases', 'vendas_totais',
    'pedidos_totais', 'total_pedidos', 'pedidos', 'orders_total', 'total_orders', 'pedidos_pagos', 'vendas_aprovadas', 'pedidos_confirmados',
    'frequencia', 'frequency', 'comentarios_negativos', 'negative_comments', 'receita_centavos', 'conversoes', 'conversao', 'conversions', 'conversion', 'conversoes_totais', 'total_conversoes', 'total_conversions', 'conversions_total', 'conversoes_total', 'alcance', 'reach', 'alcance_total', 'total_alcance', 'reach_total', 'total_reach', 'reach_count', 'alcance_count', 'pessoas_alcancadas',
  ]);
  const metricasExtras = {};
  for (const nome of Object.keys(row)) {
    if (row[nome] === undefined || row[nome] === '') continue;
    const base = baseColuna(nome);
    if (colunasConhecidas.has(base)) continue;
    if (COLUNAS_GASTO.includes(base) || colunaGastoEstrutural(base)) continue;
    if ((base.split('_').includes('centavos') || base.split('_').includes('cents') || base.split('_').includes('micros'))
      && base.split('_').some((token) => ['gasto', 'gastos', 'custo', 'custos', 'despesa', 'despesas', 'investimento', 'investimentos', 'spend', 'spent', 'cost', 'amount', 'media', 'valor', 'charged', 'cobrado', 'expenditure', 'outlay', 'disbursement', 'desembolso', 'desembolsado', 'spending', 'budget', 'orcamento', 'verba'].includes(token))
      && !base.split('_').some((token) => ['receita', 'revenue', 'sales', 'sale', 'venda', 'vendas'].includes(token))) continue;
    if (receitaEscolhida && receitaEscolhida.nome === nome) continue;
    if (candidatosReceita.some((candidato) => candidato.nome === nome
      && ['comum', 'bruta'].includes(candidato.conceito))) continue;
    const unidadeExtra21 = unidadeColuna21(base);
    if (unidadeExtra21 && candidatosGasto.some((candidato) => candidato.nome === nome)) continue;
    if (unidadeExtra21 && candidatosReceita.some((candidato) => candidato.nome === nome)) continue;
    if (colunaContagemEstrutural(base)) continue;
    if (candidatosContagem.some((candidato) => candidato.nome === nome)) continue;
    const tokensExtra = base.split('_').filter(Boolean);
    const conceitoExtra23 = conceitoCanonico26(base);
    if (conceitoExtra23 && conceitoExtra23.erro25
      && valorNumericoValido(row[nome], { permitirPercentual: true })) {
      throw new Error(conceitoExtra23.erro25);
    }
    if (conceitoExtra23 && valorNumericoValido(row[nome], { permitirPercentual: true })
      && numero(row[nome], NaN) >= 0) {
      metricasExtras[conceitoExtra23.extra] = conceitoExtra23.tipo === 'dinheiro_sinal'
        ? centavosConceito24(row[nome], conceitoExtra23, base)
        : numero(row[nome], 0, conceitoExtra23.tipo === 'taxa' ? 'taxa' : conceitoExtra23.tipo === 'dinheiro' ? 'dinheiro' : 'contagem');
      continue;
    }
    if (valorNumericoValido(row[nome], { permitirPercentual: true })
      && tokensExtra.includes('total')
      && !tokensExtra.some((token) => ['gasto', 'gastos', 'custo', 'custos', 'despesa', 'despesas', 'investimento', 'investimentos', 'receita', 'revenue', 'faturamento', 'vendas', 'venda', 'sales', 'sale', 'compras', 'compra', 'purchases', 'purchase', 'pedidos', 'pedido', 'orders', 'order', 'conversoes', 'conversao', 'conversions', 'conversion', 'leads', 'lead', 'cliques', 'clique', 'clicks', 'click', 'impressoes', 'impressao', 'impressions', 'impression', 'conversas', 'conversa', 'messages', 'message', 'alcance', 'reach', 'engajamento', 'engajamentos', 'interacao', 'interacoes', 'sessao', 'sessoes', 'session', 'sessions', 'usuario', 'usuarios', 'user', 'users', 'aplicacao', 'aplicacoes', 'arrecadacao', 'ecommerce', 'checkout', 'pagamento', 'pagamentos', 'payment', 'payments', 'basket', 'cart', 'carrinho', 'cesta', 'expenditure', 'spending', 'investment', 'investments', 'paid', 'received', 'recebido', 'recebida', 'vendido', 'vendida', 'arrecadado', 'arrecadada', 'faturado', 'faturada', 'liquidado', 'creditado', 'renda', 'income', 'earnings', 'proceeds', 'payout', 'settlement', 'commission', 'refund', 'profit', 'bonus', 'cashback', 'transactions', 'transaction', 'transacoes', 'transacao', 'checkouts', 'signups', 'signup', 'registrations', 'registration', 'cadastros', 'cadastro'].includes(token))) {
      throw new Error(`campo numerico nao reconhecido em ${nome}: metrica de dinheiro ou contagem sem mapeamento nao importa em silencio`);
    }
    const permitirPercentualExtra = tokensExtra.some((token) => ['ctr', 'rate', 'taxa', 'percentual', 'percent', 'percentage', 'frequencia', 'frequency', 'roas', 'roi', 'retorno'].includes(token));
    if (valorNumericoValido(row[nome], { permitirPercentual: permitirPercentualExtra })
      && numero(row[nome], NaN) >= 0) {
      // Milhar brasileiro por tipo, volta 15: metrica extra de
      // contagem e dinheiro com ponto de milhar vira milhar, taxa
      // com ponto decimal continua decimal.
      const tipoExtra = tokensExtra.some((token) => ['ctr', 'rate', 'taxa', 'percentual', 'percent', 'percentage', 'frequencia', 'frequency', 'roas', 'roi', 'retorno', 'margem', 'margin', 'cpc', 'cpm', 'cpl', 'cpa', 'ticket', 'preco', 'price'].includes(token))
        || ((tokensExtra.includes('por') || tokensExtra.includes('per')) && tokensExtra.some((token) => ['clique', 'click', 'conversao', 'conversion', 'lead', 'aquisicao', 'acquisition', 'mil', 'thousand', 'impressao', 'impression'].includes(token))) ? 'taxa' : 'geral';
      metricasExtras[base] = numero(row[nome], 0, tipoExtra);
      continue;
    }
    if (temCaraMetrica(base)) {
      exigirValorNumerico(row[nome], nome, { permitirPercentual: permitirPercentualExtra });
    }
  }
  if (alcanceContagem !== null) metricasExtras.alcance = alcanceContagem;
  else if (row.alcance !== undefined && row.alcance !== '') metricasExtras.alcance = numero(row.alcance, 0);
  else if (row.reach !== undefined && row.reach !== '') metricasExtras.alcance = numero(row.reach, 0);
  // Contagem fracionaria, volta 16: impressoes em texto 1.5 e 1,5
  // e erro explicito de contagem, nunca arredondamento silencioso
  // para 2. Milhar brasileiro 1.234 continua contagem inteira,
  // frequencia e ctr fracionarios continuam taxa.
  for (const nomesContagem of [
    ['impressoes', 'impressions', 'impressoes_totais', 'total_impressoes', 'impressions_total', 'total_impressions', 'impressoes_organicas', 'impressoes_organicos'],
    ['cliques', 'clicks', 'cliques_totais', 'total_cliques', 'clicks_total', 'total_clicks', 'cliques_link', 'link_clicks', 'cliques_no_link', 'cliques_de_link', 'cliques_organicos', 'cliques_organicas'],
    ['leads', 'conversoes_lead', 'leads_totais', 'total_leads', 'leads_ativos', 'leads_qualificados'],
    ['conversas', 'conversas_iniciadas', 'messages'],
    ['conversas_qualificadas', 'qualificados', 'qualified'],
    ['vendas', 'sales', 'compras', 'purchases', 'vendas_totais', 'pedidos_totais', 'total_pedidos', 'pedidos', 'orders_total', 'total_orders', 'pedidos_pagos', 'vendas_aprovadas', 'pedidos_confirmados'],
    ['comentarios_negativos', 'negative_comments'],
  ]) {
    for (const nomeContagem of nomesContagem) {
      if (row[nomeContagem] === undefined || row[nomeContagem] === '') continue;
      exigirValorNumerico(row[nomeContagem], nomeContagem);
      if (!Number.isInteger(numero(row[nomeContagem], NaN, 'contagem'))) {
        throw new Error(`valor invalido em ${nomeContagem}: contagem fracionaria nao importa, esperado inteiro`);
      }
    }
  }
  return {
    data,
    plataforma,
    conta: String(campo(row, ['conta', 'account', 'conta_ref', 'account_id'], '')),
    conta_ref: String(campo(row, ['conta_ref', 'account_id'], '')),
    cliente: String(campo(row, ['cliente', 'client'], '')),
    campanha: String(campo(row, ['campanha', 'campaign', 'campaign_name'], 'sem nome')),
    campanha_ref: String(campo(row, ['campanha_ref', 'campaign_id'], '')),
    conjunto: String(campo(row, ['conjunto', 'adset', 'ad_group', 'grupo'], '')),
    conjunto_ref: String(campo(row, ['conjunto_ref', 'adset_id', 'ad_group_id'], '')),
    anuncio: String(campo(row, ['anuncio', 'ad', 'ad_name', 'criativo'], '')),
    anuncio_ref: String(campo(row, ['anuncio_ref', 'ad_id', 'criativo_ref'], '')),
    palavra_chave: String(campo(row, ['palavra_chave', 'keyword'], '')),
    gasto_centavos: gastoCentavos || 0,
    impressoes: impressoesContagem !== null ? impressoesContagem : inteiro(campo(row, ['impressoes', 'impressions', 'impressoes_totais', 'total_impressoes', 'impressions_total', 'total_impressions', 'impressoes_organicas', 'impressoes_organicos'], 0)),
    cliques: cliquesContagem !== null ? cliquesContagem : inteiro(campo(row, ['cliques', 'clicks', 'cliques_totais', 'total_cliques', 'clicks_total', 'total_clicks', 'cliques_link', 'link_clicks', 'cliques_no_link', 'cliques_de_link', 'cliques_organicos', 'cliques_organicas'], 0)),
    leads: leadsContagem !== null ? leadsContagem : inteiro(campo(row, ['leads', 'conversoes_lead', 'leads_totais', 'total_leads', 'leads_ativos', 'leads_qualificados'], 0)),
    conversoes: conversoesContagem !== null ? conversoesContagem : inteiro(campo(row, ['conversoes', 'conversao', 'conversions', 'conversion'], 0)),
    conversas: conversasContagem !== null ? conversasContagem : inteiro(campo(row, ['conversas', 'conversas_iniciadas', 'messages'], 0)),
    conversas_qualificadas: inteiro(campo(row, ['conversas_qualificadas', 'qualificados', 'qualified'], 0)),
    vendas: vendasContagem !== null ? vendasContagem : inteiro(campo(row, ['pedidos_pagos', 'vendas_aprovadas', 'pedidos_confirmados'], 0)),
    receita_centavos: receitaCentavos,
    frequencia: numero(campo(row, ['frequencia', 'frequency'], 0), 0, 'taxa'),
    comentarios_negativos: inteiro(campo(row, ['comentarios_negativos', 'negative_comments'], 0)),
    fonte: String(campo(row, ['fonte', 'source'], fontePadrao)),
    metricas_extras: metricasExtras,
  };
}

function normalizarLote(rows, plataforma, fonte) {
  const metricas = [];
  const erros = [];
  (rows || []).forEach((row, indice) => {
    try { metricas.push(normalizarMetrica(row, plataforma, fonte)); }
    catch (erro) { erros.push({ indice, erro: redigirSegredos(erro.message) }); }
  });
  const vistos = new Set();
  const unicas = [];
  let duplicados = 0;
  for (const m of metricas) {
    const chave = JSON.stringify(m);
    if (vistos.has(chave)) duplicados += 1;
    else { vistos.add(chave); unicas.push(m); }
  }
  return { metricas: unicas, erros, duplicados };
}

function extrairLinhas(dados) {
  if (Array.isArray(dados)) return dados;
  if (dados && typeof dados === 'object') {
    for (const campoNome of ['metricas', 'rows', 'data']) {
      if (Array.isArray(dados[campoNome])) return dados[campoNome];
    }
  }
  throw new Error('formato de metricas invalido: esperado lista ou objeto com metricas, rows ou data');
}

// Mime so da allowlist registrada, volta 3: conteudo nao amplia a
// excecao. Image/png com CSV, application/pdf com JSON e text/html
// com CSV nao importam. Csv e json so no conteudo proprio. Excel e
// text/plain aceitam CSV ou JSON provado. Xml e octet-stream so CSV
// provado. Caixa, charset, apelido registrado e ponto sobrando nao
// mudam o mime da allowlist.
const FORMATOS_IMPORTACAO_REGISTRADOS = new Map([
  ['csv', 'csv'], ['tsv', 'csv'], ['text/csv', 'csv'],
  ['application/csv', 'csv'], ['text/x-csv', 'csv'],
  ['application/x-csv', 'csv'], ['text/comma-separated-values', 'csv'],
  ['application/comma-separated-values', 'csv'],
  ['text/tab-separated-values', 'csv'],
  ['application/tab-separated-values', 'csv'],
  ['json', 'json'], ['application/json', 'json'], ['text/json', 'json'],
  ['application/x-json', 'json'], ['text/x-json', 'json'],
  ['xlsx', 'excel'], ['xls', 'excel'], ['ods', 'excel'],
  ['application/vnd.ms-excel', 'excel'], ['application/excel', 'excel'],
  ['application/x-excel', 'excel'], ['application/x-msexcel', 'excel'],
  ['application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 'excel'],
  ['application/vnd.oasis.opendocument.spreadsheet', 'excel'],
  ['text/spreadsheet', 'excel'], ['application/spreadsheet', 'excel'],
  ['text/plain', 'texto'], ['txt', 'texto'],
  ['application/xml', 'xml'], ['text/xml', 'xml'], ['xml', 'xml'],
  ['application/octet-stream', 'octet'],
  ['application/x-ndjson', 'ndjson'], ['application/ndjson', 'ndjson'],
  ['application/jsonl', 'ndjson'], ['application/x-jsonl', 'ndjson'],
  ['text/jsonl', 'ndjson'], ['text/ndjson', 'ndjson'],
  ['jsonl', 'ndjson'], ['ndjson', 'ndjson'],
]);
const CONTEUDOS_POR_FORMATO = {
  csv: new Set(['csv']),
  json: new Set(['json']),
  excel: new Set(['csv', 'json']),
  texto: new Set(['csv', 'json']),
  xml: new Set(['csv']),
  octet: new Set(['csv']),
  ndjson: new Set(['ndjson']),
};
function normalizarFormatoImportacao(formato) {
  let bruto = String(formato || 'json').trim().toLowerCase().split(';')[0].trim()
    .replace(/\s*\/\s*/g, '/')
    .replace(/^\.+|\.+$/g, '').trim();
  const arquivo = bruto.match(/^[a-z0-9_-]+\.(csv|tsv|json|jsonl|ndjson|xlsx|xls|ods|xml|txt)$/);
  if (arquivo) bruto = arquivo[1];
  return FORMATOS_IMPORTACAO_REGISTRADOS.get(bruto) || null;
}

const COLUNAS_CSV_CONHECIDAS = new Set([
  ...COLUNAS_GASTO,
  ...(
  'data date dia day reporting_starts reporting_start report_start start_date data_inicio inicio period_start reporting_ends plataforma platform canal conta account conta_ref account_id cliente client campanha campaign campaign_name campanha_ref campaign_id conjunto adset ad_group grupo conjunto_ref adset_id anuncio ad ad_name criativo anuncio_ref ad_id palavra_chave keyword gasto cost spend valor_gasto gasto_total total_gasto total_cost cost_total amount_spent amount_spent_total total_amount_spent valor_usado custo custo_total total_custo investimento investimento_total total_investimento valor_investido valor_total_investido total_investido investido_total despesa despesas despesa_total total_despesa total_spent spent_total ad_spend spend_total total_spend total_ad_spend ad_spend_total valor_total_gasto total_valor_gasto gasto_total_anuncios gasto_anuncios gasto_total_de_anuncios gasto_de_anuncios valor_gasto_total adspend valor_investido_total total_valor_investido media_spend total_media_spend media_spend_total ad_cost_total total_ad_cost ad_cost gasto_centavos impressoes impressions cliques clicks leads conversoes_lead conversas conversas_iniciadas messages conversas_qualificadas qualificados qualified vendas sales compras purchases receita revenue valor_conversao receita_centavos frequencia frequency comentarios_negativos negative_comments fonte source conversoes conversao conversions conversion ctr cpc alcance reach taxa_clique custo_por_clique cost_per_click cpm cpl cpa roas visualizacoes views'
  ).split(' '),
]);

function normalizarNomeColunaCsv(nome) {
  return normalizarNomeColuna(nome);
}

function pontuarCabecalhoCsv(linha) {
  if (!/[;,\t|:]/.test(linha)) return { pontos: 0, colunas: [], minimoProvado: false };
  // Separador dois pontos na allowlist, volta 5: data:gasto e
  // Date:Amount spent (BRL) provam cabecalho igual aos outros.
  const candidatos = ['\t', ';', '|', ',', ':'].map((separador) => {
    const colunas = linha.split(separador).map(normalizarNomeColunaCsv);
    return {
      separador,
      colunas,
      pontos: colunas.filter((coluna) => COLUNAS_CSV_CONHECIDAS.has(coluna) || colunaGastoEstrutural(coluna) || colunaGastoUnitaria(coluna) || campoNumericoEstrutural(coluna)).length,
    };
  }).sort((a, b) => b.pontos - a.pontos);
  const melhor = candidatos[0];
  // Cabecalho minimo provado: data e gasto, com qualquer separador
  // registrado, inclusive pipe. So o par minimo ja prova o CSV.
  const temData = melhor.colunas.some((coluna) => ['data', 'date', 'dia', 'day', 'reporting_starts', 'reporting_start', 'report_start', 'start_date', 'data_inicio', 'inicio', 'period_start'].includes(coluna));
  const temGasto = melhor.colunas.some((coluna) => COLUNAS_GASTO.includes(coluna) || colunaGastoEstrutural(coluna) || colunaGastoUnitaria(coluna) || coluna === 'gasto_centavos');
  return { ...melhor, minimoProvado: temData && temGasto };
}
function cabecalhoCsvProvado(pontuacao) {
  return pontuacao.pontos >= 3 || pontuacao.minimoProvado;
}

// CSV com preambulo curto, dois cabecalhos ou cabecalho repetido no
// meio: acha a linha de cabecalho com mais colunas conhecidas nas
// primeiras linhas, normaliza os nomes e remove cabecalho repetido.
function prepararCsv(texto) {
  const linhas = String(texto || '').replace(/^\uFEFF/, '').replace(/\r\n/g, '\n').replace(/\r/g, '\n').split('\n');
  let melhor = null;
  for (let indice = 0; indice < Math.min(linhas.length, 10); indice += 1) {
    if (!linhas[indice].trim()) continue;
    const pontuacao = pontuarCabecalhoCsv(linhas[indice]);
    if (cabecalhoCsvProvado(pontuacao) && (!melhor || pontuacao.pontos >= melhor.pontos)) {
      melhor = { indice, ...pontuacao };
    }
  }
  if (!melhor) return null;
  const cabecalhoNormalizado = melhor.colunas.join(melhor.separador);
  const dados = linhas.slice(melhor.indice + 1).filter((linha) => {
    if (!linha.trim()) return false;
    const pontuacao = pontuarCabecalhoCsv(linha);
    return !cabecalhoCsvProvado(pontuacao);
  });
  return [cabecalhoNormalizado, ...dados].join('\n');
}

function conteudoCsvProvado(texto) {
  return prepararCsv(texto) !== null;
}

function conteudoJsonProvado(texto) {
  const limpo = String(texto || '').replace(/^\uFEFF/, '').trim();
  if (!limpo.startsWith('[') && !limpo.startsWith('{')) return false;
  try {
    extrairLinhas(JSON.parse(limpo));
    return true;
  } catch (erro) {
    return false;
  }
}

function parseNdjson(texto) {
  // BOM no inicio do ndjson aceito, volta 5, sem ampliar a allowlist.
  const linhas = String(texto || '').replace(/^\uFEFF/, '').split(/\r?\n/)
    .map((linha) => linha.replace(/^\uFEFF/, ''))
    .filter((linha) => linha.trim());
  if (!linhas.length) throw new Error('NDJSON invalido na importacao');
  return linhas.map((linha) => {
    let valor;
    try {
      valor = JSON.parse(linha);
    } catch (erro) {
      throw new Error('NDJSON invalido na importacao');
    }
    if (!valor || typeof valor !== 'object' || Array.isArray(valor)) {
      throw new Error('NDJSON invalido na importacao');
    }
    return valor;
  });
}
function conteudoNdjsonProvado(texto) {
  try {
    parseNdjson(texto);
    return true;
  } catch (erro) {
    return false;
  }
}

function importarTexto(texto, formato, plataforma) {
  const formatoNormalizado = normalizarFormatoImportacao(formato);
  if (!formatoNormalizado) {
    throw new Error('formato de importacao invalido: mime fora da allowlist registrada');
  }
  const conteudosPermitidos = CONTEUDOS_POR_FORMATO[formatoNormalizado];
  if (conteudosPermitidos.has('ndjson')) {
    if (!conteudoNdjsonProvado(texto)) {
      throw new Error('NDJSON invalido na importacao: sem conteudo provado para o mime registrado');
    }
    return normalizarLote(parseNdjson(texto), plataforma, 'importacao_ndjson');
  }
  const csvPreparado = prepararCsv(texto);
  if (conteudosPermitidos.has('json') && conteudoJsonProvado(texto)) {
    return normalizarLote(extrairLinhas(JSON.parse(String(texto).replace(/^\uFEFF/, ''))), plataforma, 'importacao_json');
  }
  if (conteudosPermitidos.has('csv') && csvPreparado !== null) {
    return normalizarLote(parseCsv(csvPreparado), plataforma, 'importacao_csv');
  }
  // Conteudo NDJSON em mime csv e erro claro, volta 6, nunca lista
  // vazia em silencio nem erro redigido sem nome do formato.
  if (conteudoNdjsonProvado(texto)) {
    throw new Error('formato de importacao invalido: conteudo NDJSON nao permitido para mime registrado, use mime ndjson registrado');
  }
  if (formatoNormalizado === 'csv' && conteudoJsonProvado(texto)) {
    throw new Error('formato de importacao invalido: conteudo JSON nao permitido para mime csv registrado');
  }
  if (formatoNormalizado === 'csv') return normalizarLote(parseCsv(texto), plataforma, 'importacao_csv');
  if (formatoNormalizado !== 'json') {
    throw new Error('formato de importacao invalido: sem conteudo provado para o mime registrado');
  }
  let dados;
  try {
    dados = JSON.parse(String(texto ?? '').replace(/^\uFEFF/, ''));
  } catch (erro) {
    // Mensagem do parser pode trazer trecho da entrada. Nao repassar.
    throw new Error('JSON invalido na importacao');
  }
  return normalizarLote(extrairLinhas(dados), plataforma, 'importacao_json');
}

function importarArquivo(arquivo, plataforma) {
  // Espaco ou ponto sobrando no fim do nome nao muda o arquivo nem o
  // formato: metricas.csv com espaco no fim le o csv, nao cai em JSON.
  const caminho = String(arquivo || '').trim().replace(/\.+$/, '');
  let texto;
  try {
    texto = fs.readFileSync(caminho, 'utf8');
  } catch (erro) {
    throw new Error(`arquivo de importacao ilegivel (${erro.code || 'erro de leitura'})`);
  }
  const minusculo = caminho.toLowerCase();
  const extensao = (minusculo.match(/\.([a-z0-9]+)$/) || [])[1] || '';
  const formatoPorExtensao = {
    csv: 'csv', tsv: 'csv', json: 'json', jsonl: 'jsonl',
    ndjson: 'ndjson', xlsx: 'xlsx', xls: 'xlsx',
    ods: 'xlsx', xml: 'application/xml', txt: 'text/plain',
  };
  if (extensao && !formatoPorExtensao[extensao]) {
    throw new Error('formato de importacao invalido: extensao fora da allowlist registrada');
  }
  const formato = formatoPorExtensao[extensao] || 'text/plain';
  return importarTexto(texto, formato, plataforma);
}

function resultadoErro(plataforma, erro) {
  const mensagem = redigirSegredos(erro && erro.message ? erro.message : String(erro || 'erro desconhecido'));
  return {
    status: 'erro_plataforma',
    plataforma,
    metricas: [],
    erros: [{ erro: mensagem }],
    duplicados: 0,
    pendencia: {
      dono: 'Kael',
      motivo: `erro isolado no coletor ${plataforma}: ${mensagem}`,
      proximo_passo: 'conferir arquivo, texto ou conta somente leitura e repetir coleta so desta plataforma',
    },
  };
}

function criarAdaptador(plataforma) {
  if (!PLATAFORMAS.includes(plataforma)) throw new Error(`plataforma invalida: ${plataforma}`);
  return {
    plataforma,
    async coletar(opcoes = {}) {
      try {
        if (opcoes.fixture) {
          return { status: 'fixture', plataforma, ...normalizarLote(extrairLinhas(opcoes.fixture), plataforma, 'fixture') };
        }
        if (opcoes.arquivo) return { status: 'importacao', plataforma, ...importarArquivo(opcoes.arquivo, plataforma) };
        if (opcoes.texto !== undefined && opcoes.texto !== null) return { status: 'importacao', plataforma, ...importarTexto(opcoes.texto, opcoes.formato || 'json', plataforma) };
        if (opcoes.cliente && typeof opcoes.cliente.buscarMetricas === 'function') {
          const rows = await opcoes.cliente.buscarMetricas({
            conta: opcoes.conta,
            inicio: opcoes.inicio,
            fim: opcoes.fim,
            somenteLeitura: true,
          });
          return { status: 'conta_conectada_somente_leitura', plataforma, ...normalizarLote(extrairLinhas(rows), plataforma, 'api_somente_leitura') };
        }
      } catch (erro) {
        return resultadoErro(plataforma, erro);
      }
      return {
        status: 'pendencia_externa',
        plataforma,
        metricas: [],
        erros: [],
        duplicados: 0,
        pendencia: {
          dono: 'Thomas',
          motivo: 'conta, token ou cliente de API somente leitura nao configurado',
          proximo_passo: 'conectar conta com permissao de leitura ou importar CSV e JSON',
        },
      };
    },
  };
}

async function coletarTodas(fontesBrutas = {}) {
  const fontes = fontesBrutas && typeof fontesBrutas === 'object' ? fontesBrutas : {};
  const resultados = [];
  for (const plataforma of PLATAFORMAS) {
    try {
      resultados.push(await criarAdaptador(plataforma).coletar(fontes[plataforma] || {}));
    } catch (erro) {
      resultados.push(resultadoErro(plataforma, erro));
    }
  }
  return {
    resultados,
    metricas: resultados.flatMap((r) => r.metricas),
    pendencias: resultados.filter((r) => r.pendencia).map((r) => ({ plataforma: r.plataforma, ...r.pendencia })),
  };
}

module.exports = { PLATAFORMAS, normalizarMetrica, normalizarLote, importarTexto, importarArquivo, criarAdaptador, coletarTodas };
