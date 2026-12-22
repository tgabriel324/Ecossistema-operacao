'use strict';

const { numero, divisaoSegura, arredondar, idEstavel, agoraIso, normalizarTexto, redigirSegredos, slugProvado, nomeProvado, idProvado, dataProvada, urlLimpaProvada } = require('./utils');

function metricasValidas(metricas) {
  return (Array.isArray(metricas) ? metricas : []).filter((m) => m && typeof m === 'object' && !Array.isArray(m));
}

function somar(metricas, campo) {
  return metricasValidas(metricas).reduce((total, m) => total + numero(m[campo], 0), 0);
}

function resumir(metricasEntrada) {
  const metricas = metricasValidas(metricasEntrada);
  const gasto = somar(metricas, 'gasto_centavos');
  const impressoes = somar(metricas, 'impressoes');
  const cliques = somar(metricas, 'cliques');
  const leads = somar(metricas, 'leads');
  const qualificados = somar(metricas, 'conversas_qualificadas');
  const vendas = somar(metricas, 'vendas');
  const receitas = metricas.filter((m) => m.receita_centavos !== null && m.receita_centavos !== undefined);
  const receita = receitas.length ? somar(receitas, 'receita_centavos') : null;
  return {
    gasto_centavos: gasto,
    impressoes,
    cliques,
    leads,
    conversas: somar(metricas, 'conversas'),
    conversas_qualificadas: qualificados,
    vendas,
    receita_centavos: receita,
    ctr_percentual: arredondar(divisaoSegura(cliques * 100, impressoes)),
    cpc_centavos: arredondar(divisaoSegura(gasto, cliques), 0),
    cpl_centavos: arredondar(divisaoSegura(gasto, leads), 0),
    custo_por_qualificado_centavos: arredondar(divisaoSegura(gasto, qualificados), 0),
    cpa_centavos: arredondar(divisaoSegura(gasto, vendas), 0),
    roas: receita === null ? null : arredondar(divisaoSegura(receita, gasto)),
  };
}

function alerta(tipo, severidade, titulo, detalhe, contexto = {}, agora) {
  return {
    id: idEstavel('alerta', [tipo, titulo, detalhe, JSON.stringify(contexto)]),
    tipo,
    severidade,
    titulo,
    detalhe,
    contexto,
    criado_em: agoraIso(agora),
    status: 'aberto',
  };
}

function vigiaGasto(metricasEntrada, config = {}, agora) {
  const metricas = metricasValidas(metricasEntrada);
  config = config && typeof config === 'object' ? config : {};
  const alertas = [];
  const resumo = resumir(metricas);
  const numeroConfig = (valor) => (valor === undefined || valor === null ? null : numero(valor, NaN));
  const tetoDia = numeroConfig(config.teto_diario_centavos);
  const tetoPeriodo = numeroConfig(config.teto_periodo_centavos);
  const saldo = numeroConfig(config.saldo_centavos);
  const gastoSemConversao = numeroConfig(config.gasto_sem_conversao_centavos) ?? 15000;
  const gastoLinha = (m) => numero(m.gasto_centavos, 0);
  const chaveLinha = (m) => [
    normalizarTexto(m.plataforma),
    normalizarTexto(m.conta_ref || m.conta),
    normalizarTexto(m.campanha_ref || m.campanha),
  ].join('|');
  const referenciasLinha = (m) => [m.id, m.event_id, m.linha_id, m.referencia, m.ref, m.campanha_ref, m.anuncio_ref, m.conjunto_ref, chaveLinha(m)]
    .filter((valor) => valor !== undefined && valor !== null && String(valor) !== '')
    .map((valor) => String(valor));
  // Gasto negativo nao compensa alerta por si. So estorno provado e
  // vinculado a linha positiva da mesma plataforma, conta e campanha
  // compensa. Teto total por linha original, volta 3: referencias
  // diferentes para a mesma linha, como campanha_ref, anuncio_ref e
  // id, dividem o mesmo saldo da linha e nao compensam alem do
  // original. Referencia alvo repetida tambem sai do mesmo saldo.
  const positivas = metricas.filter((m) => gastoLinha(m) > 0);
  const saldoPorLinhaOriginal = new Map(positivas.map((linha, indice) => [indice, gastoLinha(linha)]));
  let estornoProvadoCentavos = 0;
  let gastoNegativoSemProvaCentavos = 0;
  const estornoProvadoPorDataOriginal = new Map();
  for (const m of metricas.filter((linha) => gastoLinha(linha) < 0)) {
    const magnitude = Math.abs(gastoLinha(m));
    const referencia = m.estorno_de ?? m.referencia_estorno ?? m.vinculado_a ?? m.estorno_ref ?? m.ref_estorno ?? m.original_id ?? m.linha_original;
    const confirmado = m.estorno_confirmado === true || m.estorno === true;
    let provado = 0;
    if (confirmado && referencia !== undefined && referencia !== null && String(referencia) !== '') {
      let restante = magnitude;
      positivas.forEach((linha, indice) => {
        if (restante <= 0) return;
        if (!referenciasLinha(linha).includes(String(referencia))) return;
        if (chaveLinha(linha) !== chaveLinha(m)) return;
        const disponivel = saldoPorLinhaOriginal.get(indice) || 0;
        const alocado = Math.min(restante, disponivel);
        if (alocado <= 0) return;
        saldoPorLinhaOriginal.set(indice, disponivel - alocado);
        restante -= alocado;
        provado += alocado;
        const dataOriginal = String(linha.data || '');
        estornoProvadoPorDataOriginal.set(dataOriginal, (estornoProvadoPorDataOriginal.get(dataOriginal) || 0) + alocado);
      });
    }
    if (provado > 0) estornoProvadoCentavos += provado;
    if (magnitude > provado) {
      gastoNegativoSemProvaCentavos += magnitude - provado;
      alertas.push(alerta('gasto_negativo_sem_estorno_prova', 'fogo', 'Gasto negativo sem estorno provado vinculado', `Campanha ${m.campanha || 'sem nome'} com gasto negativo de ${magnitude - provado} centavos sem estorno provado vinculado, nao compensa teto nem alerta.`, { plataforma: m.plataforma, campanha: m.campanha, data: m.data, gasto_negativo_centavos: magnitude - provado }, agora));
    }
  }
  const gastoBrutoCentavos = positivas.reduce((total, m) => total + gastoLinha(m), 0);
  const gastoConsideradoCentavos = gastoBrutoCentavos - estornoProvadoCentavos;
  const resumoVigia = {
    ...resumo,
    gasto_bruto_centavos: gastoBrutoCentavos,
    estorno_provado_centavos: estornoProvadoCentavos,
    gasto_considerado_centavos: gastoConsideradoCentavos,
    gasto_negativo_sem_prova_centavos: gastoNegativoSemProvaCentavos,
  };
  // Teto zero e teto. Teto negativo ou nao numerico e config invalida
  // e alerta, nunca e ignorado como ausencia de teto.
  for (const [nome, teto] of [['teto_diario_centavos', tetoDia], ['teto_periodo_centavos', tetoPeriodo]]) {
    if (teto !== null && !Number.isFinite(teto)) {
      alertas.push(alerta('config_gasto_invalida', 'fogo', 'Configuracao de teto invalida', `${nome} nao e numero finito.`, { campo: nome }, agora));
    }
  }
  if (tetoDia !== null && Number.isFinite(tetoDia)) {
    const porData = new Map();
    for (const m of positivas) porData.set(m.data, (porData.get(m.data) || 0) + gastoLinha(m));
    for (const [data, gastoDataBruto] of porData.entries()) {
      const gastoData = gastoDataBruto - (estornoProvadoPorDataOriginal.get(String(data || '')) || 0);
      if (gastoData > tetoDia) alertas.push(alerta('gasto_acima_teto_dia', 'fogo', 'Gasto acima do teto diario', `Data ${data}, gasto considerado ${gastoData} centavos, teto ${tetoDia} centavos.`, { data, gasto_centavos: gastoData, gasto_bruto_centavos: gastoDataBruto, teto_centavos: tetoDia }, agora));
    }
    if (tetoDia < 0 && porData.size === 0) {
      alertas.push(alerta('gasto_acima_teto_dia', 'fogo', 'Gasto acima do teto diario', `Gasto considerado 0 centavos, teto ${tetoDia} centavos.`, { gasto_centavos: 0, teto_centavos: tetoDia }, agora));
    }
  }
  if (tetoPeriodo !== null && Number.isFinite(tetoPeriodo) && gastoConsideradoCentavos > tetoPeriodo) {
    alertas.push(alerta('gasto_acima_teto_periodo', 'fogo', 'Gasto acima do teto do periodo', `Gasto considerado ${gastoConsideradoCentavos} centavos, teto ${tetoPeriodo} centavos.`, { gasto_centavos: gastoConsideradoCentavos, gasto_bruto_centavos: gastoBrutoCentavos, teto_centavos: tetoPeriodo }, agora));
  }
  if (saldo !== null && Number.isFinite(saldo) && saldo <= (numeroConfig(config.saldo_minimo_centavos) ?? 5000)) {
    alertas.push(alerta('saldo_baixo', 'atencao', 'Saldo baixo na conta', `Saldo informado ${saldo} centavos.`, { saldo_centavos: saldo }, agora));
  }
  for (const m of metricas) {
    const gasto = gastoLinha(m);
    const conversoes = numero(m.leads) + numero(m.conversas_qualificadas) + numero(m.vendas);
    if (gasto > 0 && gasto >= gastoSemConversao && conversoes === 0) {
      alertas.push(alerta('gasto_sem_conversao', 'atencao', 'Campanha gastando sem conversao', `${m.campanha} gastou ${gasto} centavos sem lead, qualificado ou venda.`, { plataforma: m.plataforma, campanha: m.campanha, data: m.data, gasto_centavos: gasto }, agora));
    }
    const cpaMaximo = numeroConfig(config.cpa_maximo_centavos);
    if (cpaMaximo !== null && Number.isFinite(cpaMaximo) && m.vendas > 0 && gasto / m.vendas > cpaMaximo) {
      alertas.push(alerta('cpa_acima_maximo', 'atencao', 'CPA acima do maximo', `${m.campanha} com CPA ${Math.round(gasto / m.vendas)} centavos.`, { plataforma: m.plataforma, campanha: m.campanha, data: m.data }, agora));
    }
  }
  if (config.conta_restrita) {
    alertas.push(alerta('conta_restrita', 'fogo', 'Conta restrita informada', 'Conta marcada como restrita na fonte de entrada.', {}, agora));
  }
  return { resumo: resumoVigia, alertas };
}

// Nome de evento canonico: caixa, espaco, hifen e sublinhado nao mudam o evento.
// pageview, Page View e PageView sao o mesmo evento obrigatorio.
function nomeEventoCanonico(valor) {
  const chave = normalizarTexto(valor).replace(/[^a-z0-9]+/g, '');
  const mapa = {
    pageview: 'PageView',
    viewcontent: 'ViewContent',
    addtocart: 'AddToCart',
    initiatecheckout: 'InitiateCheckout',
    addpaymentinfo: 'AddPaymentInfo',
    lead: 'Lead',
    purchase: 'Purchase',
    compra: 'Purchase',
    completeregistration: 'CompleteRegistration',
    cadastro: 'CompleteRegistration',
    contact: 'Contact',
    contato: 'Contact',
    schedule: 'Schedule',
    agendamento: 'Schedule',
    search: 'Search',
    busca: 'Search',
  };
  return mapa[chave] || String(valor || '').trim();
}

const CAMPOS_ORIGEM = [
  'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content',
  'gclid', 'gbraid', 'wbraid', 'fbclid', 'ctwa_clid', 'ttclid', 'msclkid',
  'twclid', 'li_fat_id', 'epik', 'sccid', 'yclid', 'rbclid', 'dclid',
  'origem', 'source', 'referrer', 'referer', 'click_id', 'clickid',
];

function eventoTemOrigem(evento) {
  const fontes = [evento, evento.parametros, evento.params, evento.query, evento.utm, evento.atribuicao]
    .filter((f) => f && typeof f === 'object');
  for (const fonte of fontes) {
    for (const campoNome of CAMPOS_ORIGEM) {
      const valor = fonte[campoNome];
      if (valor !== undefined && valor !== null && String(valor).trim() !== '') return true;
    }
  }
  const url = String(evento.url || evento.pagina || evento.landing_page || '');
  if (url.includes('?')) {
    const query = url.slice(url.indexOf('?') + 1).toLowerCase();
    if (CAMPOS_ORIGEM.some((c) => new RegExp(`(^|&)${c}=[^&]+`).test(query))) return true;
  }
  return false;
}

// Falha fechada no tracking: so sucesso provado nao alerta. Estado
// desconhecido ou suspeito, palavra nova e campo novo com valor alertam,
// sem depender de lista de palavra de erro. Sucesso negado de erro, como
// nao_houve_falha, falha_nao_detectada e sem_erro_200, e sucesso provado
// e nao gera alerta falso. Estado legitimo fora da lista provada alerta
// por engano e entra na taxa de falso positivo medida.
const VOCABULARIO_SUCESSO_TRACKING = new Set((
  'ok success sucesso delivered enviado enviada entregue entrega envio delivery recebido recebida ativo ativa active conectado conectada connected desbloqueado desbloqueada unblocked normal saudavel healthy estavel stable completo complete completa registrado registrada recorded confirmado confirmada confirmed aprovado aprovada approved funcionando working operacional operational disponivel available online presente present instalado instalada installed configurado configurada configured validado validada validated verificado verificada verified aceito aceita accepted processado processada processed concluido completed concluida done finished finalizado finalizada pronto pronta ready com e and em in 2xx processando processing queued enfileirado enfileirada transito transit aguardando confirmacao pago paga autorizado autorizada operante rodando acessivel carregado carregada quitado quitada liquidado liquidada liberado liberada sanado sanada superado superada resolvido resolvida corrigido corrigida normalizado normalizada compensado compensada consertado consertada reparado reparada solucionado solucionada ajustado ajustada restaurado restaurada restabelecido restabelecida repaired solved normalized restored andamento progresso progress analise revisao review waiting retorno resposta pagamento agendado agendada programado programada criado criada gerado gerada iniciado iniciada started received sent successful succeeded passed enabled habilitado habilitada scheduled resolved fixed corrected released'
).split(' '));

function radicalTracking(tokenBruto) {
  let token = normalizarTexto(tokenBruto).replace(/[^a-z0-9]/g, '');
  if (token.endsWith('oes')) token = `${token.slice(0, -3)}ao`;
  else if (token.length > 3 && token.endsWith('s')) token = token.slice(0, -1);
  if (token.length > 3 && /[aoe]$/.test(token) && !/(ao|eo)$/.test(token)) token = token.slice(0, -1);
  return token;
}
const RADICAIS_SUCESSO_TRACKING = new Set([...VOCABULARIO_SUCESSO_TRACKING].map(radicalTracking));

function tokensStatusTracking(valor) {
  // CamelCase nao apaga inicial, volta 11: waitingAdvertiserApproval
  // tokeniza igual a waiting advertiser approval.
  return normalizarTexto(String(valor || '')
    .replace(/([a-z0-9])([A-Z])/g, '$1 $2')
    .replace(/([A-Z]+)([A-Z][a-z])/g, '$1 $2'))
    .replace(/([a-z])([0-9])/g, '$1 $2')
    .replace(/([0-9])([a-z])/g, '$1 $2')
    .split(/[^a-z0-9]+/)
    .filter(Boolean);
}

// Negacao composta de erro, 18/12/2026: sem erro detectado, nenhuma
// falha foi detectada, nao foi detectada falha, sem nenhuma falha, not a
// failure e sem erro e sem falha sao sucesso provado. Erro ou falha sem
// negacao continua fora do vocabulario e alerta.
function removerNegacaoErroTracking(tokensBrutos) {
  const substantivoErro = new Set([
    'erro', 'erros', 'error', 'errors', 'falha', 'falhas', 'failure', 'failures',
    'rejeicao', 'rejection', 'rejeitado', 'rejeitada', 'rejected', 'bloqueio',
    'bloqueado', 'bloqueada', 'blocked', 'problema', 'problemas', 'problem',
    'failed', 'falhou', 'timeout', 'expiracao', 'suspensao', 'restricao',
    'indisponibilidade', 'issue', 'issues', 'extravio', 'extravios', 'perda', 'perdas', 'dano', 'danos', 'avaria', 'avarias', 'furto', 'furtos', 'roubo', 'roubos', 'atraso', 'atrasos', 'apreensao', 'confiscacao', 'destruicao', 'loss', 'damage', 'delay', 'theft', 'misplacement',
  ]);
  // Resolucao provada depois do substantivo de erro, volta 6: erro
  // resolvido, falha corrigida, bloqueio liberado, problema
  // resolvido, error resolved e issue fixed nao alertam. Negacao de
  // resolucao ja alertou antes, em contemNegacaoResolucaoTracking.
  const resolucoes = new Set([
    'resolvido', 'resolvida', 'resolvidos', 'resolvidas', 'corrigido',
    'corrigida', 'liberado', 'liberada', 'sanado', 'sanada',
    'desbloqueado', 'desbloqueada', 'superado', 'superada',
    'consertado', 'consertada', 'reparado', 'reparada', 'solucionado',
    'solucionada', 'normalizado', 'normalizada', 'ajustado', 'ajustada',
    'restaurado', 'restaurada', 'restabelecido', 'restabelecida',
    'resolved', 'fixed', 'corrected', 'released', 'cleared',
    'repaired', 'solved', 'normalized', 'restored',
    // Resolucao de grave com objeto, volta 24: recuperado,
    // substituido, reenviado, reembolsado, localizado e
    // encontrado resolvem carga roubada e pacote extraviado.
    'recuperado', 'recuperada', 'recuperados', 'recuperadas', 'recovered',
    'replaced', 'substituido', 'substituida', 'substituidos', 'substituidas',
    'reenviado', 'reenviada', 'resent', 'reembolsado', 'reembolsada', 'refunded',
    'localizado', 'localizada', 'located', 'encontrado', 'encontrada', 'found',
    'reported', 'relatado', 'relatada', 'closed', 'esclarecido', 'esclarecida',
    'esclarecidos', 'esclarecidas', 'clarified', 'explained', 'arquivado',
    'arquivada', 'encerrado', 'encerrada',
  ]);
  const negacoes = new Set(['sem', 'no', 'nao', 'nenhum', 'nenhuma', 'zero', 'without', 'not', 'never', 'nunca', 'livre', 'free', 'nem']);
  const auxiliares = new Set([
    'um', 'uma', 'a', 'o', 'de', 'foi', 'foram', 'era', 'houve', 'ocorreu',
    'ocorreram', 'detectar', 'detectada', 'detectado', 'detectadas',
    'detectados', 'registrada', 'registrado', 'confirmada', 'confirmado',
    'nenhum', 'nenhuma', 'nem',
  ]);
  const participios = new Set([
    'detectada', 'detectado', 'detectadas', 'detectados', 'registrada',
    'registrado', 'confirmada', 'confirmado', 'ocorreu', 'ocorreram',
    'foi', 'foram',
  ]);
  const tokens = [];
  // Andamento estrutural com cliente, volta 10: espera, objeto e
  // cliente em qualquer ordem, com conector, e andamento provado.
  // Aguardando feedback cliente, em aprovacao pelo cliente, client
  // approval pending, waiting for customer approval, under client
  // review e awaiting feedback client nao alertam. Cliente trocado
  // por palavra desconhecida quebra a sequencia e continua alerta.
  // Ator e objeto estruturais, volta 11: anunciante, empresa e
  // conta sao ator como cliente, validacao, conferencia e
  // confirmacao sao objeto como aprovacao e feedback. Aguardando
  // feedback anunciante, em aprovacao empresa, aguardando
  // validacao cliente, em conferencia cliente, waiting advertiser
  // approval e waiting customer confirmation nao alertam. Ator ou
  // objeto trocado por palavra desconhecida continua alerta.
  // Ator e objeto estruturais, volta 12: gestor, agencia,
  // responsavel, suporte, plataforma e meta sao ator como cliente,
  // e andamento e progress sao objeto como aprovacao. Aguardando
  // feedback gestor, em aprovacao agencia, waiting agency
  // approval, aguardando validacao responsavel, aguardando
  // retorno suporte, pending agency review, awaiting platform
  // approval, em analise plataforma, aguardando aprovacao meta,
  // em andamento cliente e in progress client nao alertam.
  // Ator e objeto estruturais, volta 13: dono, owner, legal,
  // compliance, tiktok, atendimento, comercial, financeiro,
  // juridico, vendor, merchant, lojista, vendedor, comprador,
  // operador, analista, engenharia, engineering, security,
  // seguranca, marketing, midia, trafego e qa sao ator de papel,
  // departamento ou plataforma como cliente. Liberacao, aceite,
  // homologacao, parecer, posicionamento, teste, testing,
  // configuracao, instalacao, assinatura e cadastro sao objeto
  // como aprovacao. Ator desconhecido, como banana, quebra a
  // sequencia e continua alerta, e erro ou bloqueio depois da
  // sequencia continua fora do vocabulario e alerta.
  const esperaAndamento = new Set(['aguardando', 'esperando', 'aguarda', 'espera', 'waiting', 'awaiting', 'pending', 'pendente', 'pendentes', 'under', 'em', 'in', 'andamento', 'progress']);
  const objetoAndamento = new Set(['aprovacao', 'revisao', 'analise', 'feedback', 'retorno', 'resposta', 'validacao', 'conferencia', 'confirmacao', 'verificacao', 'approval', 'review', 'analysis', 'response', 'validation', 'confirmation', 'verification', 'check', 'checking', 'andamento', 'progresso', 'progress', 'liberacao', 'aceite', 'homologacao', 'parecer', 'posicionamento', 'teste', 'testes', 'testing', 'configuracao', 'instalacao', 'assinatura', 'cadastro', 'autorizacao', 'permissao', 'ativacao', 'implantacao', 'integracao', 'migracao', 'treinamento', 'onboarding', 'setup', 'publicacao', 'release', 'deploy', 'entrega', 'envio', 'pagamento', 'retorno', 'ajuste', 'correcao', 'atualizacao', 'renovacao', 'contratacao', 'documentacao', 'documentos', 'documento']);
  const clienteAndamento = new Set(['cliente', 'clientes', 'client', 'customer', 'anunciante', 'anunciantes', 'advertiser', 'advertisers', 'empresa', 'empresas', 'company', 'conta', 'contas', 'account', 'accounts', 'parceiro', 'parceiros', 'partner', 'partners', 'equipe', 'team', 'usuario', 'usuarios', 'user', 'users', 'gestor', 'gestores', 'manager', 'managers', 'agencia', 'agencias', 'agency', 'agencies', 'responsavel', 'responsaveis', 'suporte', 'support', 'plataforma', 'plataformas', 'platform', 'platforms', 'meta', 'google', 'facebook', 'instagram', 'youtube', 'dono', 'dona', 'owner', 'legal', 'compliance', 'tiktok', 'atendimento', 'comercial', 'financeiro', 'financeira', 'juridico', 'juridica', 'vendor', 'vendors', 'merchant', 'merchants', 'lojista', 'lojistas', 'vendedor', 'vendedora', 'vendedores', 'comprador', 'compradora', 'compradores', 'operador', 'operadora', 'operadores', 'analista', 'analistas', 'engenharia', 'engineering', 'security', 'seguranca', 'marketing', 'midia', 'trafego', 'qa', 'qualidade', 'diretor', 'diretora', 'gerente', 'coordenador', 'coordenadora', 'supervisor', 'supervisora', 'lider', 'chefe', 'socio', 'socia', 'fundador', 'fundadora', 'presidente', 'vendas', 'fornecedor', 'fornecedores', 'supplier', 'afiliado', 'afiliados', 'criador', 'criadora', 'influenciador', 'influenciadora', 'banco', 'gateway', 'adquirente', 'processador', 'transportadora', 'correios', 'estoque', 'logistica', 'produto', 'design', 'desenvolvimento', 'dev', 'tecnologia', 'ti', 'dados', 'data', 'growth', 'crm', 'linkedin', 'pinterest', 'snapchat', 'kwai', 'tecnico', 'tecnica', 'operacao', 'sucesso', 'retencao', 'aquisicao', 'conteudo', 'social', 'criativo', 'planejamento', 'estrategia', 'administrativo', 'contabilidade', 'fiscal', 'recursos', 'humanos', 'rh', 'finance', 'financial', 'sales', 'operations', 'product', 'content', 'creative', 'planning', 'strategy', 'accounting', 'tax', 'people', 'success', 'retention', 'acquisition', 'media', 'traffic', 'quality', 'director', 'analyst', 'operator', 'seller', 'buyer', 'retailer']);
  const conectorAndamento = new Set(['de', 'do', 'da', 'dos', 'das', 'pelo', 'pela', 'por', 'com', 'for', 'from', 'on', 'the', 'a', 'o', 'of', 'by', 'with', 'to', 'at', 'in', 'into', 'onto', 'ao', 'aos', 'na', 'no', 'nas', 'nos', 'em', 'hoje', 'agora', 'today', 'now', 'para', 'pra', 'em', 'no', 'na', 'ao', 'aos', 'at', 'in', 'rumo', 'destino', 'entre', 'between', 'up', 'out', 'off', 'to', 'amanha', 'ontem', 'tomorrow', 'yesterday', 'cedo', 'tarde', 'noite', 'manha', 'morning', 'afternoon', 'evening', 'night', 'livre', 'livres', 'free', 'disponivel', 'disponiveis', 'available', 'ocupada', 'ocupado', 'ocupadas', 'ocupados']);
  // Forma de espera, volta 14: espera, aprovacao, analise,
  // revisao, teste e andamento com ator de papel, departamento,
  // sistema ou plataforma, ou com objeto comum e cliente, nao
  // alerta por estrutura. Ator e objeto sao classe morfologica e
  // de conceito, nao lista fechada de nome novo: consultor,
  // contador, advogado e auditor sao papel pelo sufixo, ceo, hr,
  // it, api e aws sao sigla de papel ou plataforma, leitura,
  // coleta, sincronizacao, disparo, fila, janela, observacao,
  // monitoramento, auditoria, inspecao, shipment, pickup, scan,
  // investigation, queue, sync, deployment, postagem, separacao
  // e agendamento sao objeto comum pelo conceito ou sufixo.
  // Banana nao e ator, objeto nem cliente provado e continua
  // alertando. Grave, como erro, bloqueio, falha, vencido,
  // recusado e negado, quebra a sequencia e alerta mesmo com
  // ator conhecido.
  const objetoExtraAndamento = new Set((
    'leitura clique coleta disparo fila janela scan queue sync pickup shipment front desk reception concierge mailbox porch doorstep locker office building lobby gate guard neighbor neighbours neighbour receptionist portaria recepcao correio vizinho vizinha escritorio predio saguao guarita zelador porteiro sindico morador moradores condominio balcao caixa postal armario escaninho left dropped signed placed handed deposited stored arrived label labels etiqueta etiquetas remessa remessas despacho despachos encomenda encomendas pacote pacotes retirada retiradas delivery deliveries parcel parcels package packages devolucao devolucoes processo processamento envio entrega publicacao postagem separacao agendamento sincronizacao observacao monitoramento auditoria inspecao triagem atendimento suporte retorno resposta teste cadastro assinatura instalacao configuracao homologacao aceite parecer posicionamento liberacao aprovacao revisao analise validacao conferencia confirmacao verificacao feedback approval review analysis response validation confirmation verification check checking testing deployment investigation monitoring auditing inspection scheduling posting shipping scanning syncing deploying processing andamento progresso progress pedido pedidos order orders encomenda encomendas signature signatures documento documentos document documents contrato contratos contract contracts proposta propostas proposal proposals orcamento orcamentos quote quotes pagamento pagamentos payment payments fatura faturas invoice invoices boleto boletos entrega entregas delivery deliveries coleta coletas pickup pickups separacao separacoes embalagem embalagens packing shipping shipment shipments nota notas fiscal fiscais rota rotas route routes trajeto trajetos percurso percursos despacho despachos estoque estoques inventario inventarios retirada retiradas devolucao devolucoes troca trocas garantia garantias visita visitas transporte transportes frete fretes carregamento descarregamento expedicao recebimento recebimentos faturamento cobranca cobrancas produto produtos product products item itens pacote pacotes certificado certificados certificate certificates mercadoria mercadorias merchandise insumo insumos supply supplies material materiais carga cargas freight caixa caixas pallet pallets palete paletes volume volumes dispatch dispatches box boxes carton cartons crate crates etiqueta etiquetas label labels armazem armazens deposito depositos doca docas prateleira prateleiras gondola gondolas distribuicao transito programada programado agendada agendado marcada marcado prevista previsto planejada planejado confirmada confirmado impressa impresso separada separado embalada embalado despachada despachado postada postado enviada enviado recebida recebido coletada coletado entregue shipped dispatched printed packed labeled labelled sorted loaded scheduled embalando separando conferindo etiquetando despachando coletando entregando carregando descarregando imprimindo packing labeling labelling picking sorting loading printing shipping dispatching collecting delivering saiu saindo embarcou embarcado caminho veiculo veiculos truck trucks caminhao caminhoes out central geral novo nova centro hub hubs depot depots terminal terminais patio patios galpao galpoes vehicle vehicles van vans carreta carretas moto motos bicicleta bicicletas forklift forklifts empilhadeira empilhadeiras transpalete transpaletes paleteira paleteiras romaneio romaneios manifesto manifestos manifest manifests cte conhecimento reversa reverso reverse reagendada reagendado remarcada remarcado reprogramada reprogramado rescheduled conferido conferida conferidos conferidas checked paletizada paletizado palletized unitizada unitizado filmada filmado emitido emitida emitidos emitidas issued unloaded auditado auditada inventariado inventariada dock docks crossdocking staging carregado carregada carregados carregadas descarregado descarregada embarcado embarcada'
  ).split(' '));
  const atorExtraAndamento = new Set((
    'ceo cfo cto cmo coo hr it ti api aws receptionist receptionists neighbor neighbors neighbour neighbours guard guards porteiro porteiros zelador zeladores sindico sindicos vizinho vizinha vizinhos vizinhas morador moradores concierge concierges gcp azure google meta tiktok facebook instagram youtube sistema sistemas pixel analytics antifraude risk almoxarifado courier couriers bookkeeper bookkeepers warehouse warehouses motoboy motoboys driver drivers rider riders dispatcher dispatchers clerk clerks shipper shippers carrier carriers entregador entregadores entregadora entregadoras postman postmen mailman mailmen carteiro carteiros infraestrutura consultor consultora contador contadora advogado advogada auditor auditora diretor diretora gerente supervisor supervisora coordenador coordenadora especialista tecnico tecnica engenheiro engenheira designer desenvolvedor desenvolvedora programador programadora atendente secretaria secretario tesouraria logistica estoque qualidade produto dados criativo conteudo social administrativo administrativa contabilidade fiscal tributario cobranca vendas compras suporte atendimento engenharia seguranca compliance legal financeiro juridico comercial marketing midia trafego operacao operacoes departamento departamentos setor setores area areas unidade unidades filial matriz loja lojas empresa empresas cliente clientes anunciante parceiro equipe time usuario usuarios responsavel dono dona owner gestor gestora agencia vendor merchant lojista vendedor comprador operador analista qa security engineering platform plataforma plataformas servidor servidores banco bancos gateway checkout crm erp webhook tag tags evento eventos tracking diretoria diretorias comite comites conselho conselhos board boards committee committees assembleia assembleias presidencia gerencia gerencias superintendencia council councils management diretores diretoras conselheiros conselheiras socios socias acionistas stakeholders governanca governance pedido pedidos encomenda encomendas pacote pacotes item itens lideranca liderancas leadership shareholder shareholders executive executives investidores investidor investor investors fundadores fundadoras proprietarios proprietarias presidentes chair chairs chairman chairmen accountant accountants consultoria consultorias consultant consultants carrier carriers transportadora transportadoras contador contadores contadora contadoras destinatario destinatarios destinataria destinatarias remetente remetentes expedidor expedidores recebedor recebedores filial filiais branch branches centro centros recipient recipients sender senders receiver receivers consignee consignees shipper shippers'
  ).split(' '));
  const graveAndamento = new Set((
    'erro erros falha falhas bloqueio bloqueado bloqueada vencido vencida recusado recusada negado negada rejeitado rejeitada cancelado cancelada expirado expirada suspenso suspensa restrito restrita indisponivel offline timeout critico critica urgente problema problemas fraude suspeito suspeita limitado limitada banido banida interrompido interrompida travado travada retido retida quebrado quebrada reprovado reprovada pausado pausada desativado desativada desconectado desconectada inativo inativa encerrado encerrada atrasado atrasada extraviado extraviada extraviados extraviadas extravio perdido perdida perdidos perdidas desaparecido desaparecida sumido sumida danificado danificada avariado avariada furtado furtada roubado roubada apreendido apreendida confiscado confiscada destruido destruida molhado molhada devolvido devolvida lost missing damaged delayed stolen misplaced undeliverable returned cancelled canceled suspended rejected error errors failure failures blocked expired refused denied rejected cancelled canceled overdue failed issue issues broken invalid invalido invalida revogado revogada removido removida excluido excluida arquivado arquivada negativado negativada protestado protestada inadimplente fraudulento fraudulenta comprometido comprometida invadido invadida delayed late held stuck missing damaged lost refused denied rejected detectado detectada detectados detectadas detected'
  ).split(' '));
  // Grave por categoria, volta 23: perda, dano, atraso,
  // retencao e devolucao quebram andamento e alertam, mesmo com
  // participio ado ou ed que parecia operacao. Extraviado,
  // danificado, furtado, lost, damaged e misplaced nunca sao
  // objeto de andamento. Negacao e resolucao provadas acima
  // continuam sucesso, sem extravio e extravio resolvido.
  // Grave por categoria ampla, volta 26: dano fisico, deformacao,
  // adulteracao, vazamento, mofo e apodrecimento, agua, saque,
  // fogo e calor, perfuracao e submersao quebram andamento e
  // alertam, carga afundada, pacote rasgado, caixa amassada,
  // mercadoria adulterada, carga vazando, produto mofado, caixa
  // encharcada, carga saqueada, carga carbonizada, produto
  // derretido, pacote perfurado e mercadoria apodrecida.
  const ehGrave26 = (token) => /^(?:afund|submers|naufrag|sunk|submerged|inund|alag|rasg|amass|deform|esmag|achat|trinc|rach|perfur|furad|punctured|torn|ripped|crushed|dented|adulter|falsific|tampered|vazand|vazament|derram|escorr|leaking|leaked|spilled|mof|apodrec|bolor|fung|moldy|rotten|spoiled|deterior|encharc|soaked|drenched|waterlogged|saque|pilhad|looted|robbed|carboniz|queim|incend|derret|chamusc|melted|burnt|burned|charred|scorched|explod|explos|contamin|violad|destru|destroy|apreend|confisc|quebrad|broken|molhad|wet|tombad|capotad|colid|crash|atropelad|extravi|perdid|desaparec|sumid|danific|damag|avari|furt|roub|theft|stolen|missing|lost|atrasad|retid|devolvid)/.test(token);
  const ehGrave23 = (token) => graveAndamento.has(token) || ehGrave26(token)
    || /^(?:extravi|perdid|desaparec|sumid|danific|avari|furtad|roubad|atrasad|retid|apreendid|confiscad|destruid|quebrad|molhad|devolvid|recusad|cancelad|expirad|suspens|bloquead|rejeitad|negad|vencid|banid|travad|interrompid)/.test(token)
    || ['lost', 'missing', 'damaged', 'delayed', 'stolen', 'misplaced', 'undeliverable', 'returned', 'refused', 'cancelled', 'canceled', 'expired', 'suspended', 'blocked', 'rejected', 'denied', 'failed', 'failure', 'error', 'errors'].includes(token);
  const ehObjetoAndamento = (token) => !ehGrave23(token)
    && (objetoAndamento.has(token) || objetoExtraAndamento.has(token)
      || (token.length >= 5 && /(?:cao|sao|mento|mentos|agem|agens|ura|uras|tion|tions|sion|ment|ments|ing|ance|ence|ando|endo|indo|ado|ada|ados|adas|ido|ida|idos|idas)$/.test(token))
      || ['created', 'picked', 'shipped', 'delivered', 'received', 'loaded', 'unloaded', 'sorted', 'packed', 'labeled', 'labelled', 'scanned', 'scheduled', 'dispatched', 'collected', 'printed', 'issued', 'checked', 'confirmed', 'registered', 'processed', 'completed', 'approved', 'validated', 'verified', 'accepted', 'enabled', 'started', 'generated', 'passed'].includes(token));
  const ehAtorAndamento = (token) => !ehGrave23(token)
    && (clienteAndamento.has(token) || atorExtraAndamento.has(token)
      || (token.length >= 5 && /(?:dor|dora|dores|tor|tora|tores|ista|istas|eiro|eira|eiros|eiras|ente|entes|ario|aria|arios|arias|ica|icas|ico|icos|dade|dades|anca|ancas|holder|holders|keeper|keepers|boy|boys)$/.test(token)));
  // Operacao logistica por conceito, volta 22: saiu para
  // entrega ao destinatario, em transito entre filiais, coleta
  // agendada para amanha, pacote bipado no hub, label created,
  // shipment picked up e aguardando doca livre nao alertam.
  // Ator logistico por morfologia ario, lugar filial e hub,
  // participio operacional ado e ed, conector entre e up,
  // temporal amanha e qualificador livre sao a mesma gramatica.
  // Nonsense e grave quebram a sequencia e alertam.
  const andamentoEstrutural = (inicio) => {
    let fim = inicio;
    while (fim < tokensBrutos.length
      && !ehGrave23(tokensBrutos[fim])
      && (esperaAndamento.has(tokensBrutos[fim])
        || ehObjetoAndamento(tokensBrutos[fim])
        || ehAtorAndamento(tokensBrutos[fim])
        || conectorAndamento.has(tokensBrutos[fim]))) fim += 1;
    const sequencia = tokensBrutos.slice(inicio, fim);
    if (sequencia.length < 2) return 0;
    const temEspera = sequencia.some((token) => esperaAndamento.has(token));
    const temObjeto = sequencia.some((token) => ehObjetoAndamento(token));
    const temAtor = sequencia.some((token) => ehAtorAndamento(token));
    // Operacao logistica por conceito, volta 19: espera com ator
    // logistico, aguardando entregador, waiting postman e pending
    // courier, e andamento sem objeto explicito. Grave e nonsense
    // quebram a sequencia e continuam alertando.
    const atorLogistico = ['entregador', 'entregadores', 'entregadora', 'postman', 'postmen', 'mailman', 'carteiro', 'carteiros', 'courier', 'couriers', 'motoboy', 'motoboys', 'carrier', 'carriers', 'transportadora', 'transportadoras', 'correios', 'dispatcher', 'dispatchers', 'shipper', 'shippers', 'warehouse', 'warehouses', 'almoxarifado', 'logistica', 'conferente', 'conferentes', 'expeditor', 'expeditores', 'separador', 'separadora', 'separadores', 'embalador', 'embaladora', 'embaladores', 'estoquista', 'estoquistas', 'almoxarife', 'almoxarifes', 'armazem', 'armazens', 'etiqueta', 'etiquetas', 'label', 'labels'];
    if (temEspera && sequencia.some((token) => atorLogistico.includes(token))
      && sequencia.every((token) => esperaAndamento.has(token)
        || ehObjetoAndamento(token) || ehAtorAndamento(token)
        || conectorAndamento.has(token))) {
      return sequencia.length;
    }
    if (temEspera && temObjeto && (temAtor
      || sequencia.every((token) => esperaAndamento.has(token)
        || ehObjetoAndamento(token) || conectorAndamento.has(token)))) {
      return sequencia.length;
    }
    // Objeto comum com cliente, sem forma de espera explicita,
    // como leitura cliente e shipment cliente, e andamento.
    if (!temEspera && temObjeto && temAtor
      && sequencia.every((token) => ehObjetoAndamento(token)
        || ehAtorAndamento(token) || conectorAndamento.has(token))) {
      return sequencia.length;
    }
    // Objeto operacional com objeto, volta 17: conferencia
    // certificado cliente, despacho mercadoria e estoque insumo
    // nao alertam. Papel bilingue accountant, consultoria,
    // consultant e carrier nao alerta em espera, analise e
    // coleta pela sequencia acima. Banana e grave quebram a
    // sequencia e continuam alertando.
    const objetoOperacional = ['delivered', 'left', 'dropped', 'placed', 'handed', 'deposited', 'stored', 'arrived', 'received', 'entregue', 'enviado', 'enviada', 'recebido', 'recebida', 'deixado', 'deixada', 'depositado', 'depositada', 'despacho', 'despachos', 'remessa', 'remessas', 'encomenda', 'encomendas', 'pacote', 'pacotes', 'estoque', 'estoques', 'rota', 'rotas', 'entrega', 'entregas', 'coleta', 'coletas', 'separacao', 'separacoes', 'embalagem', 'embalagens', 'conferencia', 'certificado', 'certificados', 'certificate', 'certificates', 'mercadoria', 'mercadorias', 'merchandise', 'insumo', 'insumos', 'carga', 'cargas', 'frete', 'fretes', 'transporte', 'transportes', 'expedicao', 'recebimento', 'recebimentos', 'inventario', 'inventarios', 'pickup', 'shipment', 'shipping', 'caixa', 'caixas', 'pallet', 'pallets', 'palete', 'paletes', 'volume', 'volumes', 'dispatch', 'dispatches', 'box', 'boxes', 'carton', 'cartons', 'etiqueta', 'etiquetas', 'label', 'labels', 'armazem', 'armazens', 'deposito', 'depositos', 'doca', 'docas', 'shipped', 'dispatched', 'saiu', 'embarcado', 'out', 'delivery', 'deliveries', 'pedido', 'pedidos', 'order', 'orders', 'centro', 'distribuicao', 'hub', 'depot', 'terminal', 'patio', 'galpao', 'vehicle', 'vehicles', 'veiculo', 'veiculos', 'caminhao', 'caminhoes', 'truck', 'trucks', 'van', 'vans', 'carregando', 'descarregando', 'forklift', 'empilhadeira', 'romaneio', 'manifesto', 'manifest', 'reversa', 'reverso', 'reagendada', 'remarcada', 'reprogramada', 'rescheduled', 'conferido', 'conferida', 'checked', 'paletizada', 'palletized', 'unitizada', 'filmada', 'emitido', 'emitida', 'issued', 'loaded', 'unloaded', 'parcel', 'parcels', 'package', 'packages'];
    if (!temEspera && temObjeto && sequencia.length >= 2
      && sequencia.some((token) => objetoOperacional.includes(token))
      && sequencia.every((token) => ehObjetoAndamento(token)
        || ehAtorAndamento(token) || conectorAndamento.has(token))) {
      return sequencia.length;
    }
    return 0;
  };
  // Operacao, negacao e resolucao de grave, volta 24:
  // arriving today, sorted at facility e held at pickup point
  // sao operacao comum, held at customs continua retencao.
  // Sem carga roubada, no stolen cargo, carga roubada
  // resolvida, stolen cargo recovered e damaged parcel
  // replaced nao alertam. Grave sem negacao nem resolucao
  // continua alertando.
  const verboOperacao24 = new Set(['arriving', 'arrived', 'departed', 'departing', 'leaving', 'sorted', 'sorting', 'processed', 'processing', 'loaded', 'unloaded', 'scanned', 'checked', 'received', 'shipped', 'delivered', 'collected', 'dispatched', 'packed', 'labeled', 'labelled', 'held', 'picked', 'dropped', 'stored', 'deposited', 'handed', 'placed', 'created', 'scheduled', 'printed', 'issued', 'bipado', 'bipada', 'separado', 'separada', 'embalado', 'embalada', 'coletado', 'coletada', 'despachado', 'despachada', 'entregue', 'recebido', 'recebida']);
  const lugarOperacao24 = new Set(['facility', 'facilities', 'depot', 'depots', 'hub', 'hubs', 'warehouse', 'warehouses', 'center', 'centre', 'centers', 'centres', 'station', 'stations', 'terminal', 'terminals', 'pickup', 'point', 'points', 'distribution', 'sorting', 'armazem', 'armazens', 'deposito', 'depositos', 'centro', 'centros', 'filial', 'filiais', 'doca', 'docas', 'galpao', 'galpoes', 'patio', 'patios', 'retirada', 'retiradas', 'balcao', 'portaria', 'recepcao', 'correio', 'locker', 'lockers', 'office', 'building', 'lobby', 'gate', 'front', 'desk']);
  const temporalOperacao24 = new Set(['today', 'tomorrow', 'yesterday', 'morning', 'afternoon', 'evening', 'night', 'hoje', 'amanha', 'ontem', 'manha', 'tarde', 'noite', 'now', 'agora']);
  const objetoGrave24 = new Set(['carga', 'cargas', 'cargo', 'pacote', 'pacotes', 'parcel', 'parcels', 'package', 'packages', 'encomenda', 'encomendas', 'caixa', 'caixas', 'box', 'boxes', 'mercadoria', 'mercadorias', 'produto', 'produtos', 'item', 'itens', 'remessa', 'remessas', 'shipment', 'shipments', 'pedido', 'pedidos', 'order', 'orders', 'documento', 'documentos', 'document', 'documents', 'volume', 'volumes', 'pallet', 'pallets', 'freight', 'malote', 'malotes', 'envelope', 'envelopes']);
  const ehGraveParticipio24 = (token) => Boolean(token) && ehGrave23(token);
  const operacao24 = (inicio) => {
    const sequencia = tokensBrutos.slice(inicio, inicio + 5);
    if (verboOperacao24.has(sequencia[0])) {
      if (temporalOperacao24.has(sequencia[1])) return 2;
      let j = 1;
      if (['at', 'in', 'on', 'to', 'for', 'em', 'no', 'na', 'ao', 'a', 'para'].includes(sequencia[j])) j += 1;
      let lugares = 0;
      while (lugarOperacao24.has(sequencia[j])) { j += 1; lugares += 1; }
      if (lugares > 0) {
        if (temporalOperacao24.has(sequencia[j])) j += 1;
        return j;
      }
      if (sequencia[0] === 'held') return 0;
    }
    if (lugarOperacao24.has(sequencia[0]) && verboOperacao24.has(sequencia[1])) return 2;
    return 0;
  };
  const negacaoGraveObjeto24 = (inicio) => {
    if (!negacoes.has(tokensBrutos[inicio])) return 0;
    const a = tokensBrutos[inicio + 1];
    const b = tokensBrutos[inicio + 2];
    if (objetoGrave24.has(a) && ehGraveParticipio24(b)) return 3;
    if (ehGraveParticipio24(a) && objetoGrave24.has(b)) return 3;
    if (ehGraveParticipio24(a) && !b) return 2;
    return 0;
  };
  const resolucaoGraveObjeto24 = (inicio) => {
    const a = tokensBrutos[inicio];
    const b = tokensBrutos[inicio + 1];
    let j = inicio + 2;
    const parGrave24 = (objetoGrave24.has(a) && ehGraveParticipio24(b))
      || (ehGraveParticipio24(a) && objetoGrave24.has(b));
    if (!parGrave24) return 0;
    while (['but', 'mas', 'porem', 'ja', 'already', 'foi', 'foram', 'esta', 'was', 'is', 'has', 'have', 'been', 'agora', 'now'].includes(tokensBrutos[j])) j += 1;
    return resolucoes.has(tokensBrutos[j]) ? j - inicio + 1 : 0;
  };
  for (let i = 0; i < tokensBrutos.length; i += 1) {
    const tamanhoOperacao24 = operacao24(i);
    if (tamanhoOperacao24) { i += tamanhoOperacao24 - 1; continue; }
    const tamanhoNegacao24 = negacaoGraveObjeto24(i);
    if (tamanhoNegacao24) { i += tamanhoNegacao24 - 1; continue; }
    const tamanhoResolucao24 = resolucaoGraveObjeto24(i);
    if (tamanhoResolucao24) { i += tamanhoResolucao24 - 1; continue; }
    const tamanhoAndamento = andamentoEstrutural(i);
    if (tamanhoAndamento) { i += tamanhoAndamento - 1; continue; }
    // Andamento provado, volta 6 e 7: pending review, pending client
    // review, awaiting review, under review, waiting for client e
    // aguardando retorno cliente nao alertam. Pending, awaiting,
    // under e waiting sozinhos continuam alerta desconhecido.
    const andamento = [
      ['pending', 'client', 'review'], ['pending', 'customer', 'review'],
      ['pending', 'client', 'approval'], ['pending', 'review'],
      ['pending', 'revisao'], ['pending', 'approval'], ['pending', 'aprovacao'],
      ['awaiting', 'client', 'review'], ['awaiting', 'client', 'approval'],
      ['awaiting', 'review'], ['awaiting', 'approval'], ['awaiting', 'response'],
      ['awaiting', 'retorno'], ['awaiting', 'resposta'],
      ['under', 'review'], ['under', 'revisao'], ['under', 'analysis'],
      ['under', 'analise'],
      ['waiting', 'for', 'client', 'review'], ['waiting', 'for', 'client', 'approval'],
      ['waiting', 'for', 'client', 'response'], ['waiting', 'for', 'client'],
      ['waiting', 'for', 'customer'], ['waiting', 'for', 'cliente'],
      ['waiting', 'for', 'review'], ['waiting', 'for', 'approval'],
      ['waiting', 'for', 'response'],
      ['aguardando', 'retorno', 'do', 'cliente'], ['aguardando', 'retorno', 'da', 'cliente'],
      ['aguardando', 'retorno', 'cliente'], ['aguardando', 'resposta', 'do', 'cliente'],
      ['aguardando', 'resposta', 'cliente'], ['aguardando', 'cliente'],
      ['aguardando', 'revisao', 'cliente'], ['aguardando', 'aprovacao', 'cliente'],
      ['aguardando', 'aprovacao', 'do', 'cliente'], ['aguardando', 'aprovacao', 'da', 'cliente'],
      ['aguardando', 'aprovacao'],
      ['in', 'client', 'review'], ['in', 'customer', 'review'],
      ['client', 'review', 'pending'], ['customer', 'review', 'pending'],
      // Andamento com cliente da volta 9: aguardando aprovacao de
      // cliente, em revisao ou analise pelo cliente, client review
      // in progress, awaiting e pending customer approval, waiting
      // on client e waiting for approval from client nao alertam.
      // Cliente trocado por palavra desconhecida continua alerta.
      ['aguardando', 'aprovacao', 'de', 'cliente'],
      ['aguardando', 'revisao', 'de', 'cliente'],
      ['aguardando', 'revisao', 'do', 'cliente'],
      ['aguardando', 'revisao', 'da', 'cliente'],
      ['aguardando', 'analise', 'cliente'],
      ['aguardando', 'analise', 'de', 'cliente'],
      ['aguardando', 'analise', 'do', 'cliente'],
      ['em', 'revisao', 'pelo', 'cliente'], ['em', 'revisao', 'pela', 'cliente'],
      ['em', 'revisao', 'por', 'cliente'], ['em', 'revisao', 'do', 'cliente'],
      ['em', 'revisao', 'da', 'cliente'], ['em', 'revisao', 'de', 'cliente'],
      ['em', 'revisao', 'com', 'cliente'], ['em', 'revisao', 'cliente'],
      ['em', 'analise', 'pelo', 'cliente'], ['em', 'analise', 'pela', 'cliente'],
      ['em', 'analise', 'por', 'cliente'], ['em', 'analise', 'do', 'cliente'],
      ['em', 'analise', 'da', 'cliente'], ['em', 'analise', 'de', 'cliente'],
      ['em', 'analise', 'com', 'cliente'], ['em', 'analise', 'cliente'],
      ['client', 'review', 'in', 'progress'],
      ['customer', 'review', 'in', 'progress'],
      ['client', 'approval', 'in', 'progress'],
      ['customer', 'approval', 'in', 'progress'],
      ['awaiting', 'customer', 'approval'], ['awaiting', 'customer', 'review'],
      ['awaiting', 'approval', 'from', 'client'],
      ['awaiting', 'approval', 'from', 'customer'],
      ['pending', 'customer', 'approval'],
      ['pending', 'approval', 'from', 'client'],
      ['pending', 'approval', 'from', 'customer'],
      ['waiting', 'on', 'client'], ['waiting', 'on', 'customer'],
      ['waiting', 'on', 'cliente'],
      ['waiting', 'for', 'approval', 'from', 'client'],
      ['waiting', 'for', 'approval', 'from', 'customer'],
      ['waiting', 'for', 'review', 'from', 'client'],
      ['waiting', 'for', 'review', 'from', 'customer'],
    ].sort((a, b) => b.length - a.length)
      .find((frase) => frase.every((token, indice) => tokensBrutos[i + indice] === token));
    if (andamento) { i += andamento.length - 1; continue; }
    // Resolucao com ja ou has been sem substantivo, volta 7: ja
    // corrigida, already fixed e has been resolved nao alertam.
    const resolucaoSozinha = [
      ['has', 'been'], ['have', 'been'], ['ja', 'foi'], ['ja', 'esta'],
      ['already', 'was'], ['already', 'is'], ['ja'], ['already'],
      ['foi'], ['foram'], ['esta'], ['was'], ['is'],
    ].find((prefixo) => prefixo.every((token, indice) => tokensBrutos[i + indice] === token)
      && resolucoes.has(tokensBrutos[i + prefixo.length]));
    if (resolucaoSozinha) { i += resolucaoSozinha.length; continue; }
    // Tracking foi corrigido e tracking resolvido, volta 8: sujeito
    // de tracking com resolucao provada nao alerta, negacao de
    // resolucao ja alertou antes.
    if (['tracking', 'evento', 'pixel', 'tag'].includes(tokensBrutos[i])) {
      let jTracking = i + 1;
      while (['ja', 'already', 'foi', 'foram', 'esta', 'was', 'is', 'has', 'have', 'been'].includes(tokensBrutos[jTracking])) jTracking += 1;
      if (resolucoes.has(tokensBrutos[jTracking])) { i = jTracking; continue; }
    }
    const atual = tokensBrutos[i];
    if (/^(semerro|semerros|noerror|noerrors|errorfree|failurefree|semfalha|semfalhas|nofailure|semrejeicao|norejection|notfailed|naofalhou|naohouvefalha|naohouveerro|semproblema|sembloqueio|noblock)$/.test(atual)) continue;
    if (negacoes.has(atual)) {
      let j = i + 1;
      let pulados = 0;
      while (j < tokensBrutos.length && auxiliares.has(tokensBrutos[j]) && pulados < 3) { j += 1; pulados += 1; }
      if (substantivoErro.has(tokensBrutos[j])) {
        let k = j + 1;
        let puladosDepois = 0;
        while (k < tokensBrutos.length && participios.has(tokensBrutos[k]) && puladosDepois < 2) { k += 1; puladosDepois += 1; }
        i = k - 1;
        continue;
      }
    }
    if (substantivoErro.has(atual)) {
      const proximo = tokensBrutos[i + 1];
      if (negacoes.has(proximo)) {
        let k = i + 2;
        let pulados = 0;
        while (k < tokensBrutos.length && (participios.has(tokensBrutos[k]) || auxiliares.has(tokensBrutos[k])) && pulados < 3) { k += 1; pulados += 1; }
        i = k - 1;
        continue;
      }
      if (proximo === 'free' || proximo === 'livre') { i += 1; continue; }
      if (resolucoes.has(proximo)) { i += 1; continue; }
      if (['claim', 'claims', 'registro', 'registros', 'ocorrencia', 'ocorrencias', 'caso', 'casos', 'processo', 'processos', 'report', 'reports'].includes(proximo)
        && resolucoes.has(tokensBrutos[i + 2])) { i += 2; continue; }
      // Falha ja corrigida, bloqueio ja liberado, error has been
      // resolved e issue has been fixed, volta 7: auxiliar ja,
      // already, foi, esta, was, is, has been e have been entre o
      // substantivo e a resolucao nao muda a resolucao provada.
      let jResolucao = i + 1;
      let puladosResolucao = 0;
      while (jResolucao < tokensBrutos.length && puladosResolucao < 3
        && ['ja', 'already', 'foi', 'esta', 'was', 'is', 'has', 'have', 'had', 'been', 'agora', 'now'].includes(tokensBrutos[jResolucao])) {
        jResolucao += 1;
        puladosResolucao += 1;
      }
      if (puladosResolucao > 0 && resolucoes.has(tokensBrutos[jResolucao])) { i = jResolucao; continue; }
      if (['count', 'contador', 'total'].includes(proximo) && ['0', 'zero'].includes(tokensBrutos[i + 2])) { i += 2; continue; }
      if (['0', 'zero'].includes(proximo)) { i += 1; continue; }
    }
    // Temporal logo depois de resolucao provada, volta 9: foi
    // reparada hoje e erro resolvido hoje nao alertam.
    if (['hoje', 'agora', 'ontem', 'today', 'now', 'yesterday'].includes(atual)
      && resolucoes.has(tokensBrutos[i - 1])) continue;
    tokens.push(atual);
  }
  return tokens;
}

// Negacao de resolucao, volta 5: erro nao resolvido, erro nao
// liberado, bloqueado nao liberado, falha nao sanada e erro nao
// corrigido alertam. Negacao de erro, como falha nao detectada e sem
// erro, continua sucesso provado.
function contemNegacaoResolucaoTracking(tokens) {
  const participios = new Set((
    'resolvido resolvida liberado liberada sanado sanada corrigido corrigida consertado consertada reparado reparada solucionado solucionada ajustado ajustada restaurado restaurada restabelecido restabelecida desbloqueado desbloqueada aprovado aprovada confirmado confirmada validado validada verificado verificada aceito aceita entregue enviado enviada recebido recebida processado processada concluido concluida finalizado finalizada autorizado autorizada pago paga registrado registrada instalado instalada configurado configurada presente disponivel ativo ativa conectado conectada funcionando operacional normalizado normalizada compensado compensada quitado quitada liquidado liquidada resolved released fixed corrected approved confirmed delivered sent received processed completed enabled scheduled started created generated passed successful succeeded habilitado habilitada agendado agendada programado programada iniciado iniciada criado criada gerado gerada andamento progresso analise revisao'
  ).split(' '));
  const negacoes = new Set(['nao', 'not', 'never', 'nunca']);
  const auxiliares = new Set(['foi', 'esta', 'e', 'estava', 'em', 'in', 'ainda', 'has', 'have', 'had', 'been', 'ja', 'already']);
  for (let i = 0; i < tokens.length; i += 1) {
    if (negacoes.has(tokens[i])) {
      let j = i + 1;
      while (j < tokens.length && auxiliares.has(tokens[j])) j += 1;
      if (participios.has(tokens[j])) return true;
    }
    if (participios.has(tokens[i]) && negacoes.has(tokens[i + 1])) return true;
  }
  return false;
}

// Operacao e grave, volta 25: on its way, arriving friday,
// customs cleared, in sorting center, vehicle departed depot,
// left at front door, no damaged goods, roubo evitado,
// shipment on schedule e driver en route nao alertam por
// gramatica de operacao consumindo todos os tokens. Grave
// novo, carga incendiada, pacote violado e carga
// contaminada, alerta por categoria ampla de dano, violacao,
// contaminacao, incendio, roubo, perda e extravio, mesmo
// junto a operacao, sem negacao nem resolucao.
function operacaoTracking25(tokens) {
  if (!tokens.length || tokens.length > 10) return null;
  const grave25 = (token) => /^(?:incend|queim|violad|viola|contamin|danific|damag|avari|roub|furt|extravi|perdid|perda|missing|lost|stolen|theft|destru|destroy|apreend|confisc|quebrad|broken|molhad|wet|vazament|vazand|leak|derramad|spill|tombad|capotad|atropelad|colid|crash|explod|explos|afund|submers|naufrag|sunk|submerged|inund|alag|rasg|amass|deform|esmag|achat|trinc|rach|perfur|furad|punctured|torn|ripped|crushed|dented|adulter|falsific|tampered|escorr|leaking|leaked|spilled|mof|apodrec|bolor|fung|moldy|rotten|spoiled|deterior|encharc|soaked|drenched|waterlogged|saque|pilhad|looted|robbed|carboniz|derret|chamusc|melted|burnt|burned|charred|scorched)/.test(token);
  const negacao25 = new Set(['sem', 'no', 'nao', 'nenhum', 'nenhuma', 'zero', 'without', 'not', 'never', 'nunca', 'livre', 'free', 'nem']);
  const resolucao25 = new Set(['evitado', 'evitada', 'evitados', 'evitadas', 'prevented', 'avoided', 'resolvido', 'resolvida', 'resolved', 'recuperado', 'recuperada', 'recovered', 'localizado', 'localizada', 'located', 'encontrado', 'encontrada', 'found', 'substituido', 'substituida', 'replaced', 'reenviado', 'reenviada', 'resent', 'reembolsado', 'reembolsada', 'refunded', 'corrigido', 'corrigida', 'fixed', 'liberado', 'liberada', 'released', 'cleared', 'reported', 'relatado', 'relatada', 'registrado', 'registrada', 'closed', 'encerrado', 'encerrada', 'esclarecido', 'esclarecida', 'esclarecidos', 'esclarecidas', 'clarified', 'explained', 'arquivado', 'arquivada', 'concluido', 'concluida', 'finalizado', 'finalizada', 'claim']);
  const indicesGrave25 = tokens.map((token, i) => (grave25(token) ? i : -1)).filter((i) => i >= 0);
  if (indicesGrave25.length) {
    const todosResolvidos25 = indicesGrave25.every((i) => {
      const antes = tokens.slice(Math.max(0, i - 3), i);
      const depois = tokens.slice(i + 1, i + 4);
      return antes.some((token) => negacao25.has(token))
        || depois.some((token) => resolucao25.has(token))
        || antes.some((token) => resolucao25.has(token));
    });
    if (!todosResolvidos25) return false;
  }
  const sujeito25 = new Set(['shipment', 'shipments', 'package', 'packages', 'parcel', 'parcels', 'carga', 'cargas', 'pacote', 'pacotes', 'encomenda', 'encomendas', 'pedido', 'pedidos', 'order', 'orders', 'driver', 'motorista', 'entregador', 'courier', 'vehicle', 'veiculo', 'truck', 'caminhao', 'van', 'customs', 'alfandega', 'aduana', 'goods', 'mercadoria', 'mercadorias', 'produto', 'produtos', 'item', 'itens', 'delivery', 'entrega', 'entregas', 'coleta', 'coletas', 'remessa', 'remessas', 'container', 'conteiner', 'pallet', 'palete', 'caixa', 'caixas', 'box', 'boxes']);
  const verbo25 = new Set(['arriving', 'arrived', 'arrives', 'departed', 'departing', 'left', 'leaving', 'cleared', 'clearing', 'sorted', 'sorting', 'delivered', 'delivering', 'shipped', 'shipping', 'dispatched', 'loaded', 'unloaded', 'received', 'collected', 'picked', 'dropped', 'transferred', 'processed', 'scanned', 'checked', 'released', 'approved', 'confirmed', 'scheduled', 'expected', 'estimated', 'chegando', 'chegou', 'chega', 'saiu', 'saindo', 'partiu', 'partindo', 'liberado', 'liberada', 'liberou', 'separado', 'separada', 'separando', 'triado', 'triada', 'triagem', 'entregue', 'entregando', 'enviado', 'enviada', 'despachado', 'despachada', 'carregado', 'carregada', 'descarregado', 'recebido', 'recebida', 'coletado', 'coletada', 'transferido', 'processado', 'escaneado', 'conferido', 'aprovado', 'confirmado', 'agendado', 'previsto', 'prevista', 'andamento', 'transito', 'transit', 'route', 'rota', 'way', 'caminho', 'schedule', 'cronograma', 'prazo', 'horario', 'time', 'track', 'tracking', 'rastreio', 'rastreando', 'movendo', 'moving', 'viajando', 'travelling', 'traveling', 'retornando', 'returning', 'voltando', 'aguardando', 'waiting', 'parado', 'parada', 'stopped', 'estacionado', 'parked']);
  const lugar25 = new Set(['depot', 'center', 'centre', 'facility', 'warehouse', 'hub', 'station', 'terminal', 'airport', 'port', 'door', 'front', 'gate', 'portaria', 'deposito', 'centro', 'distribuicao', 'armazem', 'galpao', 'filial', 'base', 'unidade', 'aeroporto', 'porto', 'porta', 'frente', 'entrada', 'recepcao', 'balcao', 'loja', 'store', 'address', 'endereco', 'destino', 'destination', 'origem', 'origin', 'cidade', 'city', 'bairro', 'rua', 'street']);
  const tempo25 = new Set(['friday', 'monday', 'tuesday', 'wednesday', 'thursday', 'saturday', 'sunday', 'today', 'tomorrow', 'yesterday', 'morning', 'afternoon', 'evening', 'night', 'segunda', 'terca', 'quarta', 'quinta', 'sexta', 'sabado', 'domingo', 'hoje', 'amanha', 'ontem', 'manha', 'tarde', 'noite', 'cedo', 'feira']);
  const conector25 = new Set(['on', 'its', 'it', 'in', 'at', 'to', 'for', 'the', 'a', 'an', 'of', 'em', 'no', 'na', 'nos', 'nas', 'de', 'do', 'da', 'dos', 'das', 'para', 'pra', 'ao', 'a', 'o', 'com', 'e', 'and', 'en', 'por', 'pelo', 'pela', 'sem', 'no', 'nao', 'nenhum', 'nenhuma', 'zero', 'without', 'not']);
  const estado25 = new Set(['schedule', 'scheduled', 'time', 'track', 'normal', 'ok', 'ready', 'pronto', 'pronta', 'certo', 'certa', 'previsto', 'prevista', 'esperado', 'esperada', 'expected', 'intact', 'intacto', 'intacta', 'integro', 'integra', 'seguro', 'segura', 'safe', 'secure', 'evitado', 'evitada', 'prevented', 'avoided']);
  const consumido25 = (token) => sujeito25.has(token) || verbo25.has(token)
    || lugar25.has(token) || tempo25.has(token) || conector25.has(token)
    || estado25.has(token) || grave25(token) || negacao25.has(token)
    || resolucao25.has(token) || /^\d+$/.test(token);
  if (!tokens.every(consumido25)) return null;
  const temOperacao25 = tokens.some((token) => verbo25.has(token) || estado25.has(token));
  const temSujeito25 = tokens.some((token) => sujeito25.has(token) || lugar25.has(token));
  const temNegacaoResolucao25 = indicesGrave25.length > 0;
  if (temNegacaoResolucao25) return true;
  if (temOperacao25 && (temSujeito25 || tokens.length <= 4)) return true;
  return null;
}
function statusTrackingSucessoProvado(valor) {
  if (typeof valor === 'number') return Number.isFinite(valor) && valor >= 200 && valor <= 299;
  if (typeof valor === 'boolean') return valor === true;
  if (Array.isArray(valor)) return valor.length > 0 && valor.every((item) => statusTrackingSucessoProvado(item));
  if (valor && typeof valor === 'object') {
    const entradas = Object.entries(valor);
    if (!entradas.length) return false;
    return entradas.every(([chave, filho]) => {
      const compacta = chaveTrackingCompacta(chave);
      if (CAMPOS_POSITIVOS_TRACKING.has(compacta)) {
        return valorBooleanoSucessoTracking(filho)
          || (typeof filho === 'string' && statusTrackingSucessoProvado(filho));
      }
      if (CAMPOS_NEGATIVOS_TRACKING.has(compacta)) return valorBooleanoNegativoSucessoTracking(filho);
      if (['mensagem', 'message', 'detalhe', 'texto', 'descricao', 'description'].includes(compacta)) {
        return typeof filho === 'string' && statusTrackingSucessoProvado(filho);
      }
      if (CAMPOS_METADADO_TRACKING.has(compacta)) return metadadoTrackingProvado(compacta, filho);
      if (/(errocount|errorcount|falhas|erros|errors|rejected|rejeitados|tentativas|retries)/.test(compacta)) {
        return (typeof filho === 'number' && filho === 0)
          || (typeof filho === 'string' && /^0+$/.test(filho.trim()));
      }
      if (['codigo', 'code', 'status', 'httpstatus', 'statuscode', 'codigohttp', 'httpcode', 'codigoresposta', 'responsecode', 'codigoretorno'].includes(compacta)) {
        return statusTrackingSucessoProvado(typeof filho === 'string' && /^\d+$/.test(filho.trim()) ? Number(filho) : filho);
      }
      return statusTrackingSucessoProvado(filho);
    });
  }
  if (typeof valor !== 'string') return false;
  const tokensBrutos = tokensStatusTracking(valor);
  if (!tokensBrutos.length) return false;
  if (contemNegacaoResolucaoTracking(tokensBrutos)) return false;
  const operacao25 = operacaoTracking25(tokensBrutos);
  if (operacao25 !== null) return operacao25;
  const tokens = removerNegacaoErroTracking(tokensBrutos);
  if (!tokens.length) return true;
  const conectores = new Set(['com', 'e', 'and', 'em', 'in', 'de', 'da', 'do', 'para', 'for', 'the', 'a', 'o', 'ao']);
  if (tokens.every((token) => conectores.has(token))) return true;
  const modificadores = new Set(['detectad', 'detected', 'hoj', 'agor', 'ontem', 'today', 'now', 'yesterday']);
  let temSucessoForte = false;
  const todosProvados = tokens.every((token, indice) => {
    const radical = radicalTracking(token);
    if (RADICAIS_SUCESSO_TRACKING.has(radical)) {
      if (!conectores.has(token)) temSucessoForte = true;
      return true;
    }
    if (modificadores.has(radical)) return true;
    if (/^\d+$/.test(token) && Number(token) >= 200 && Number(token) <= 299) {
      temSucessoForte = true;
      return true;
    }
    if ((token === '2' && tokens[indice + 1] === 'xx')
      || (token === 'xx' && tokens[indice - 1] === '2')) {
      temSucessoForte = true;
      return true;
    }
    return false;
  });
  return todosProvados && temSucessoForte;
}

function statusTrackingErro(valor) {
  return !statusTrackingSucessoProvado(valor);
}

function chaveTrackingCompacta(chave) {
  return normalizarTexto(chave).replace(/[^a-z0-9]+/g, '');
}

// Polaridade booleana provada: campo positivo verdadeiro e sucesso e
// campo negativo falso e sucesso. Campo negativo verdadeiro, campo
// positivo falso e forma desconhecida alertam.
const CAMPOS_POSITIVOS_TRACKING = new Set([
  'sucesso', 'success', 'ok', 'entregue', 'enviado', 'delivered', 'sent',
  'recebido', 'received', 'ativo', 'active', 'conectado', 'connected',
  'semerro', 'semfalha', 'noerror', 'errorfree', 'funcionando',
  'operacional', 'disponivel', 'online', 'verificado', 'verificada',
  'confirmado', 'confirmada', 'registrado', 'registrada', 'instalado',
  'instalada', 'configurado', 'configurada', 'presente', 'desbloqueado',
  'desbloqueada', 'unblocked', 'aprovado', 'aprovada', 'enviada',
  'recebida', 'validado', 'validada', 'aceito', 'aceita', 'processado',
  'processada', 'concluido', 'concluida', 'finalizado', 'finalizada',
  'conectada', 'ativa', 'pago', 'paga', 'autorizado', 'autorizada',
  'operante', 'rodando', 'acessivel', 'carregado', 'carregada',
  'quitado', 'quitada', 'liquidado', 'liquidada', 'liberado', 'liberada',
  'resolvido', 'resolvida', 'corrigido', 'corrigida', 'sanado', 'sanada',
  'consertado', 'consertada', 'reparado', 'reparada', 'solucionado',
  'solucionada', 'ajustado', 'ajustada', 'restaurado', 'restaurada',
  'superado', 'superada', 'normalizado', 'normalizada', 'compensado',
  'compensada', 'criado', 'criada', 'gerado', 'gerada', 'iniciado',
  'iniciada', 'habilitado', 'habilitada', 'agendado', 'agendada',
  'programado', 'programada', 'andamento', 'progresso', 'analise',
  'revisao', 'started', 'received', 'sent', 'successful', 'succeeded',
  'passed', 'enabled', 'scheduled',
]);
const CAMPOS_NEGATIVOS_TRACKING = new Set([
  'erro', 'error', 'falha', 'failure', 'bloqueado', 'bloqueada', 'blocked',
  'rejeitado', 'rejeitada', 'rejected', 'problema', 'problem',
  'errodetectado', 'errodetectada', 'falhadetectada', 'falhadetectado',
  'indisponivel', 'offline', 'expirado', 'expirada', 'revogado',
  'revogada', 'suspenso', 'suspensa', 'restrito', 'restrita', 'pendente',
  'atrasado', 'atrasada', 'encerrado', 'encerrada', 'reprovado',
  'reprovada', 'pausado', 'pausada', 'desativado', 'desativada',
  'desconectado', 'desconectada', 'inativo', 'inativa', 'cancelado',
  'cancelada', 'recusado', 'recusada', 'negativo', 'negativa',
  'suspeito', 'suspeita', 'suspeitos', 'suspeitas', 'limitado', 'limitada',
  'banido', 'banida', 'desabilitado', 'desabilitada', 'interrompido',
  'interrompida', 'congelado', 'congelada', 'travado', 'travada', 'retido',
  'retida', 'inadimplente', 'fraude', 'fraudulento', 'fraudulenta',
  'comprometido', 'comprometida', 'quebrado', 'quebrada', 'critico',
  'critica', 'urgente', 'alerta', 'risco', 'timeout', 'arquivado',
  'arquivada', 'removido', 'removida', 'excluido', 'excluida', 'invalidado',
  'invalidada', 'negativado', 'negativada', 'protestado', 'protestada',
]);
const CAMPOS_BOOLEANOS_TRACKING = new Set([
  ...CAMPOS_POSITIVOS_TRACKING,
]);

const CAMPOS_METADADO_TRACKING = new Set((
  'nome evento eventname name eventid id utmsource utmmedium utmcampaign utmterm utmcontent gclid gbraid wbraid fbclid ctwaclid ttclid msclkid twclid lifatid epik sccid yclid rbclid dclid origem source referrer referer clickid url pagina landingpage valor value moeda currency preco quantidade timestamp data hora cliente campanha plataforma conta regiao cidade uf pais dispositivo navegador idioma duracao duracaoms tempo latencia tamanho peso consentimento metodo versao ambiente environment canal meio parametros params query utm atribuicao produto product produtonome productname contentname contentcategory contenttype categoria category marca brand modelo model aparelho modeloaparelho devicemodel item itemname sku referencia'
).split(' '));

const TOKENS_GRAVES_TRACKING = new Set((
  'erro erros falha falhas error failure bloqueado bloqueada rejeitado rejeitada problema critico critica urgente fogo indisponivel offline expirado expirada revogado revogada suspenso suspensa restrito restrita quebrado quebrada timeout pendente encerrado encerrada reprovado reprovada pausado pausada desativado desativada desconectado desconectada inativo inativa cancelado cancelada recusado recusada negativo negativa suspeito suspeita limitado limitada banido banida desabilitado desabilitada interrompido interrompida congelado congelada travado travada retido retida inadimplente fraude fraudulento fraudulenta comprometido comprometida arquivado arquivada removido removida excluido excluida invalidado invalidada negativado negativada protestado protestada alerta risco incidente avaria pane desvio anomalia defeito bug quebra interrupcao instabilidade irregularidade pendencia atraso rejeicao cancelamento suspensao restricao limitacao banimento indisponibilidade fraca fraco lenta lento morta morto ruim'
).split(' '));

const RADICAIS_GRAVES_TRACKING = new Set([...TOKENS_GRAVES_TRACKING].map(radicalTracking));
function contemTokenGraveTracking(valor) {
  return normalizarTexto(valor).split(/[^a-z0-9]+/).filter(Boolean)
    .some((token) => RADICAIS_GRAVES_TRACKING.has(radicalTracking(token)));
}

function formaModeloAparelhoProvada(valor) {
  if (typeof valor !== 'string' || contemTokenGraveTracking(valor)) return false;
  const tokens = valor.trim().split(/\s+/).filter(Boolean);
  if (!tokens.length || tokens.length > 4 || valor.length > 40) return false;
  return tokens.every((token) => /^[\p{L}]+$/u.test(token)
    || /^\d{1,4}$/.test(token)
    || /^[a-z]{1,4}\d{1,4}$/i.test(token)
    || /^[a-z]+(?:19|20)\d{2}$/i.test(token));
}

function metadadoTrackingProvado(compacta, filho) {
  // Metadado nulo ou vazio alerta, volta 5: cliente, campanha, conta,
  // plataforma, valor, moeda, produto, sku, referencia, url, evento e
  // event_id incluidos.
  if (filho === null || filho === undefined
    || (typeof filho === 'string' && filho.trim() === '')) return false;
  if (['parametros', 'params', 'query', 'utm', 'atribuicao'].includes(compacta)) {
    return Boolean(filho) && typeof filho === 'object';
  }
  if (['produto', 'product', 'produtonome', 'productname', 'contentname', 'contentcategory', 'contenttype', 'categoria', 'category', 'marca', 'brand', 'item', 'itemname'].includes(compacta)) {
    return typeof filho === 'string' && !contemTokenGraveTracking(filho)
      && (nomeProvado(filho) || slugProvado(filho) || formaModeloAparelhoProvada(filho));
  }
  if (['modelo', 'model', 'aparelho', 'modeloaparelho', 'devicemodel', 'dispositivo'].includes(compacta)) {
    return formaModeloAparelhoProvada(filho);
  }
  if (['sku', 'referencia'].includes(compacta)) {
    return typeof filho === 'string' && !contemTokenGraveTracking(filho)
      && (slugProvado(filho) || /^\d{1,12}$/.test(filho));
  }
  if (['nome', 'evento', 'eventname', 'name'].includes(compacta)) {
    return typeof filho === 'string' && !contemTokenGraveTracking(filho)
      && (nomeProvado(filho) || slugProvado(filho));
  }
  if (['id', 'eventid'].includes(compacta)) {
    return (typeof filho === 'number' && Number.isFinite(filho))
      || (typeof filho === 'string' && idProvado(filho) && !contemTokenGraveTracking(filho));
  }
  if (['gclid', 'gbraid', 'wbraid', 'fbclid', 'ctwaclid', 'ttclid', 'msclkid', 'twclid', 'lifatid', 'epik', 'sccid', 'yclid', 'rbclid', 'dclid', 'clickid'].includes(compacta)) {
    return typeof filho === 'string' && filho.length > 0 && !/\s/.test(filho)
      && !contemTokenGraveTracking(filho);
  }
  if (['utmsource', 'utmmedium', 'utmcampaign', 'utmterm', 'utmcontent', 'origem', 'source'].includes(compacta)) {
    return typeof filho === 'string' && !contemTokenGraveTracking(filho)
      && (slugProvado(filho) || nomeProvado(filho));
  }
  if (['referrer', 'referer', 'url', 'pagina', 'landingpage'].includes(compacta)) {
    return typeof filho === 'string' && !contemTokenGraveTracking(filho)
      && (urlLimpaProvada(filho) || slugProvado(filho));
  }
  if (['valor', 'value', 'preco', 'quantidade', 'duracao', 'duracaoms', 'tempo', 'latencia', 'tamanho', 'peso'].includes(compacta)) {
    return (typeof filho === 'number' && Number.isFinite(filho))
      || (typeof filho === 'string' && /^\d+(?:[.,]\d+)?$/.test(filho.trim()));
  }
  if (['moeda', 'currency'].includes(compacta)) {
    return typeof filho === 'string' && (/^[A-Z]{3}$/.test(filho) || ['real', 'reais', 'dolar', 'euro'].includes(normalizarTexto(filho)));
  }
  if (['timestamp', 'data', 'hora'].includes(compacta)) {
    return (typeof filho === 'number' && Number.isFinite(filho))
      || (typeof filho === 'string' && dataProvada(filho));
  }
  if (compacta === 'consentimento') {
    return typeof filho === 'boolean'
      || (typeof filho === 'string' && ['sim', 'nao', 'true', 'false', 'concedido', 'negado'].includes(normalizarTexto(filho)));
  }
  if (compacta === 'versao') {
    return typeof filho === 'string' && (/^v?\d+(?:\.\d+){0,2}$/i.test(filho) || slugProvado(filho));
  }
  if (typeof filho !== 'string') return false;
  if (contemTokenGraveTracking(filho)) return false;
  if (filho.trim().split(/\s+/).filter(Boolean).length > 4) return false;
  return nomeProvado(filho) || slugProvado(filho);
}

function valorBooleanoSucessoTracking(valor) {
  if (valor === true || valor === 1) return true;
  if (typeof valor === 'string' && ['true', 'sim', 'yes', 'verdadeiro', '1', 'ok', 'sucesso', 'success'].includes(normalizarTexto(valor))) return true;
  return false;
}

// Chave grave, volta 3: erro, falha, bloqueado, suspeita e sinonimo
// com qualquer valor alertam, confirmado incluido, salvo false ou
// negacao provada. Nulo e vazio em chave grave alertam, nao sao
// ausencia provada. Ok e sucesso como valor de chave grave nao sao
// negacao e alertam.
function valorBooleanoNegativoSucessoTracking(valor) {
  if (valor === false || valor === 0) return true;
  if (typeof valor === 'string') {
    const texto = normalizarTexto(valor);
    if (!texto) return false;
    if (['false', 'nao', 'no', 'falso', '0', 'nenhum', 'nenhuma', 'ausente', 'inexistente'].includes(texto)) return true;
    const tokens = tokensStatusTracking(valor);
    if (contemNegacaoResolucaoTracking(tokens)) return false;
    const restantes = removerNegacaoErroTracking(tokens);
    if (!restantes.length && tokens.length) return true;
    const negacaoOuResolvido = new Set((
      'ausente inexistente desbloqueado desbloqueada unblocked resolvido resolvida corrigido corrigida normal normalizado normalizada negado negada descartado descartada afastado afastada livre free sem nenhum nenhuma nao zero liberado liberada sanado sanada superado superada'
    ).split(' '));
    return tokens.length > 0 && tokens.every((token) => negacaoOuResolvido.has(token));
  }
  if (Array.isArray(valor)) return valor.length > 0 && valor.every((item) => valorBooleanoNegativoSucessoTracking(item));
  if (valor && typeof valor === 'object') {
    const entradas = Object.entries(valor);
    // Chave grave com objeto, volta 4: confirmado, verificado,
    // aprovado ou sucesso verdadeiros dentro do objeto confirmam o
    // grave e alertam. So resolvido, liberado, sanado, superado,
    // negado ou confirmacao falsa provam ausencia do grave.
    const chavesResolvido = new Set([
      'resolvido', 'resolvida', 'corrigido', 'corrigida', 'sanado', 'sanada',
      'superado', 'superada', 'liberado', 'liberada', 'desbloqueado',
      'desbloqueada', 'normalizado', 'normalizada', 'negado', 'negada',
      'descartado', 'descartada', 'ausente', 'inexistente',
    ]);
    const chavesConfirmacaoGrave = new Set([
      'confirmado', 'confirmada', 'verificado', 'verificada', 'aprovado',
      'aprovada', 'sucesso', 'success', 'ok', 'presente', 'ativo', 'ativa',
    ]);
    return entradas.length > 0 && entradas.every(([chave, filho]) => {
      const compacta = chaveTrackingCompacta(chave);
      if (chavesResolvido.has(compacta)) {
        // Resolvido nao e resolvido false alertam, volta 5: negacao
        // como valor de resolvido nao prova ausencia do grave.
        return valorBooleanoSucessoTracking(filho)
          || (typeof filho === 'string' && [
            'resolvido', 'resolvida', 'liberado', 'liberada', 'corrigido',
            'corrigida', 'sanado', 'sanada', 'desbloqueado', 'desbloqueada',
            'superado', 'superada', 'normalizado', 'normalizada',
          ].includes(normalizarTexto(filho)));
      }
      if (chavesConfirmacaoGrave.has(compacta)) {
        return filho === false || filho === 0
          || (typeof filho === 'string' && ['false', 'nao', 'no', 'falso', '0', 'nenhum', 'nenhuma', 'ausente'].includes(normalizarTexto(filho)));
      }
      if (['status', 'estado', 'situacao', 'resultado', 'result'].includes(compacta)) {
        return typeof filho === 'string' && valorBooleanoNegativoSucessoTracking(filho);
      }
      if (CAMPOS_NEGATIVOS_TRACKING.has(compacta) || campoGraveTracking(compacta)) {
        return valorBooleanoNegativoSucessoTracking(filho);
      }
      return false;
    });
  }
  return false;
}

function campoGraveTracking(compacta) {
  if (CAMPOS_POSITIVOS_TRACKING.has(compacta)) return false;
  if (['semerro', 'semerros', 'noerror', 'noerrors', 'errorfree', 'semfalha', 'semfalhas', 'nofailure', 'failurefree', 'sembloqueio', 'noblock'].includes(compacta)) return false;
  if (CAMPOS_NEGATIVOS_TRACKING.has(compacta)) return true;
  return /(erro|error|falha|failure|bloque|rejeit|problema|suspeit|indisponivel|offline|expirad|revogad|suspens|restrit|pendente|atrasad|encerrad|reprovad|pausad|desativad|desconectad|inativ|cancelad|recusad|negativ|timeout|limitad|banid|desabilitad|interrompid|congelad|travad|retid|inadimplente|fraud|comprometid|quebrad|critic|urgente|alerta|risco|arquivad|removid|excluid|invalid|protestad|incidente|avaria|pane|desvio|anomalia|defeito|bug|quebra|interrup|instabilidade|irregularidade|pendencia|atraso|rejeicao|cancelamento|suspensao|restricao|limitacao|banimento|indisponibilidade)/.test(compacta);
}

function campoStatusTracking(compacta) {
  if (CAMPOS_POSITIVOS_TRACKING.has(compacta) || CAMPOS_NEGATIVOS_TRACKING.has(compacta)) return true;
  if (campoGraveTracking(compacta)) return true;
  return /(status|situacao|state|estado|resultado|result|delivery|entrega|envio|resposta|response|codigo|code|health|saude|condicao|qualidade|integridade|disponibilidade|funcionamento|operacao|monitoramento|verificacao|checagem|diagnostico|avaliacao|retorno|feedback|tentativas|retries)/.test(compacta);
}

function valorStatusTrackingErro(compacta, valor) {
  if (CAMPOS_POSITIVOS_TRACKING.has(compacta)
    || /(resolvido|resolvida|corrigido|corrigida|normalizado|normalizada|desbloqueado|desbloqueada)/.test(compacta)) {
    if (typeof valor === 'string' && statusTrackingSucessoProvado(valor)) return false;
    return !valorBooleanoSucessoTracking(valor);
  }
  if (campoGraveTracking(compacta) || /(erromensagem|errormessage|mensagemerro)/.test(compacta)) {
    return !valorBooleanoNegativoSucessoTracking(valor);
  }
  if (/(errocount|errorcount|falhas|erros|errors|rejected|rejeitados|tentativas|retries)/.test(compacta)) {
    if (typeof valor === 'number') return valor !== 0;
    if (typeof valor === 'string' && /^\d+$/.test(valor.trim())) return Number(valor) !== 0;
    return !statusTrackingSucessoProvado(valor);
  }
  return !statusTrackingSucessoProvado(
    typeof valor === 'string' && /^\d+$/.test(valor.trim()) && /(codigo|code|http|retorno|response|resposta)/.test(compacta)
      ? Number(valor)
      : valor,
  );
}

function eventoTrackingComErro(evento) {
  let comErro = false;
  let detalhe = '';
  let nos = 0;
  const visitar = (valor, profundidade) => {
    if (!valor || typeof valor !== 'object') return;
    nos += 1;
    if (profundidade > 50 || nos > 5000) { comErro = true; return; }
    for (const [chave, filho] of Object.entries(valor)) {
      const compacta = chaveTrackingCompacta(chave);
      // Payload nulo ou vazio alerta, volta 3. Parametros vazio
      // continua forma provada, parametros nulo nao.
      if (['payload', 'dados', 'data', 'body', 'conteudo', 'parametros', 'params', 'query', 'utm', 'atribuicao', 'metadados', 'metadata'].includes(compacta)
        && (filho === null || filho === undefined || filho === '')) {
        comErro = true;
        if (!detalhe) detalhe = `${chave}: nulo`;
        continue;
      }
      if (CAMPOS_METADADO_TRACKING.has(compacta)) {
        if (Array.isArray(filho)
          && (['parametros', 'params', 'query', 'utm', 'atribuicao'].includes(compacta)
            || filho.length === 0
            || filho.every((item) => item === null || item === undefined || item === ''))) {
          // Parametros, utm, query e atribuicao em array vazio alertam,
          // volta 5. Objeto vazio de parametros continua provado.
          comErro = true;
          if (!detalhe) detalhe = `${chave}: vazio`;
        } else if (filho && typeof filho === 'object' && Object.keys(filho).length === 0
          && !['parametros', 'params', 'query', 'utm', 'atribuicao'].includes(compacta)) {
          comErro = true;
          if (!detalhe) detalhe = `${chave}: vazio`;
        } else if (filho && typeof filho === 'object') visitar(filho, profundidade + 1);
        else if (!metadadoTrackingProvado(compacta, filho)) {
          comErro = true;
          if (!detalhe) detalhe = `${chave}: ${String(filho)}`;
        }
        continue;
      }
      if (campoStatusTracking(compacta)) {
        const erroStatus = valorStatusTrackingErro(compacta, filho);
        if (erroStatus) comErro = true;
        if (!detalhe && (typeof filho === 'string' || typeof filho === 'number')) detalhe = String(filho);
        if (!detalhe && filho && typeof filho === 'object') detalhe = JSON.stringify(filho);
        // Objeto de status ou chave grave ja julgado inteiro: resolvido
        // provado nao vira campo desconhecido na revisita.
        if (erroStatus && filho && typeof filho === 'object' && !Array.isArray(filho)) visitar(filho, profundidade + 1);
        continue;
      }
      if (filho === null || filho === undefined || filho === ''
        || (typeof filho === 'string' && filho.trim() === '')) {
        // Container desconhecido nulo ou vazio alerta, volta 4.
        // Metadado provado ja saiu acima.
        comErro = true;
        if (!detalhe) detalhe = `${chave}: nulo`;
        continue;
      }
      if (filho && typeof filho === 'object' && Object.keys(filho).length === 0) {
        comErro = true;
        if (!detalhe) detalhe = `${chave}: vazio`;
        continue;
      }
      if (Array.isArray(filho)) {
        if (!statusTrackingSucessoProvado(filho)) comErro = true;
        continue;
      }
      if (filho && typeof filho === 'object') { visitar(filho, profundidade + 1); continue; }
      comErro = true;
      if (!detalhe) detalhe = `${chave}: ${String(filho)}`;
    }
  };
  visitar(evento, 0);
  const erroDeclarado = evento.erro || evento.error || evento.erro_mensagem || evento.error_message;
  return { comErro, detalhe: erroDeclarado ? String(erroDeclarado) : detalhe };
}

function vigiaTracking(eventosEntrada = [], config = {}, agora) {
  config = config && typeof config === 'object' ? config : {};
  const alertas = [];
  const obrigatorios = Array.isArray(config.eventos_obrigatorios) && config.eventos_obrigatorios.length ? config.eventos_obrigatorios : ['PageView', 'Lead', 'Purchase'];
  if (!Array.isArray(eventosEntrada)) {
    alertas.push(alerta('tracking_evento_invalido', 'fogo', 'Lista de eventos invalida', 'Eventos de tracking nao vieram como lista.', { indice: -1 }, agora));
    return { ok: false, alertas, eventos_recebidos: 0 };
  }
  const eventos = eventosEntrada;
  const nomeEvento = (e) => nomeEventoCanonico(e && (e.nome || e.evento || e.event_name || e.name));
  const nomes = new Set(eventos.filter((e) => e && typeof e === 'object').map(nomeEvento));
  for (const nome of obrigatorios) {
    if (!nomes.has(nomeEventoCanonico(nome))) {
      alertas.push(alerta('tracking_evento_ausente', 'fogo', 'Evento obrigatorio ausente', `Evento ${nome} nao encontrado.`, { evento: nome }, agora));
    }
  }
  const vistos = new Set();
  eventos.forEach((evento, indice) => {
    if (!evento || typeof evento !== 'object' || Array.isArray(evento)) {
      alertas.push(alerta('tracking_evento_invalido', 'fogo', 'Evento de tracking invalido', `Evento no indice ${indice} nao e objeto.`, { indice }, agora));
      return;
    }
    const nome = nomeEvento(evento);
    if (!nome) {
      alertas.push(alerta('tracking_evento_invalido', 'fogo', 'Evento de tracking sem nome', `Evento no indice ${indice} sem nome.`, { indice }, agora));
    }
    // Duplicado e o par nome e id, como na deduplicacao das plataformas.
    // Mesmo id em eventos diferentes nao e duplicado.
    const idBruto = evento.event_id ?? evento.id ?? evento.eventId;
    if (idBruto !== undefined && idBruto !== null && String(idBruto) !== '') {
      const chave = `${nome}|${String(idBruto)}`;
      if (vistos.has(chave)) {
        alertas.push(alerta('tracking_duplicado', 'atencao', 'Evento duplicado', `${nome} com identificador de evento repetido.`, { evento: nome, event_id: String(idBruto), indice }, agora));
      }
      vistos.add(chave);
    }
    if ((nome === 'Lead' || nome === 'Purchase') && !eventoTemOrigem(evento)) {
      alertas.push(alerta('tracking_sem_origem', 'atencao', 'Conversao sem origem', `${nome} sem UTM, click id ou origem conhecida.`, { evento: nome, event_id: idBruto === undefined ? null : String(idBruto), indice }, agora));
    }
    const leituraStatus = eventoTrackingComErro(evento);
    if (leituraStatus.comErro) {
      alertas.push(alerta('tracking_erro', 'fogo', 'Erro de tracking', redigirSegredos(`evento com status ${leituraStatus.detalhe || 'de erro'}`), { evento: nome, indice }, agora));
    }
  });
  const gasto = config.gasto_centavos || 0;
  if (gasto > 0 && alertas.some((a) => a.severidade === 'fogo')) {
    alertas.push(alerta('tracking_quebrado_com_gasto', 'fogo', 'Tracking quebrado com gasto rodando', `Gasto informado ${gasto} centavos com falha grave de tracking.`, { gasto_centavos: gasto }, agora));
  }
  return { ok: alertas.length === 0, alertas, eventos_recebidos: eventos.length };
}

function classificarLead(leadEntrada = {}) {
  const lead = leadEntrada && typeof leadEntrada === 'object' ? leadEntrada : {};
  const texto = String(lead.texto || lead.mensagem || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  let score = 0;
  const sinais = [];
  const somarSinal = (condicao, pontos, nome) => { if (condicao) { score += pontos; sinais.push(nome); } };
  somarSinal(Boolean(lead.telefone || lead.whatsapp || lead.email), 20, 'contato');
  somarSinal(Boolean(lead.empresa || lead.cnpj), 15, 'empresa');
  somarSinal(/preco|valor|quanto|orcamento|proposta/.test(texto), 25, 'preco_ou_proposta');
  somarSinal(/urgente|hoje|agora|amanha|prazo/.test(texto), 20, 'urgencia');
  somarSinal(/comprar|fechar|contratar|agendar|reuniao|call/.test(texto), 25, 'intencao_compra');
  somarSinal(lead.origem && lead.utm_source, 10, 'origem_rastreada');
  somarSinal(lead.respondeu === true, 15, 'respondeu');
  somarSinal(/so pesquisando|sem interesse|nao quero|pare|remover/.test(texto), -60, 'sem_interesse');
  let classe = 'curioso';
  if (score >= 70) classe = 'quente';
  else if (score >= 45) classe = 'qualificado';
  else if (score >= 20) classe = 'lead';
  if (sinais.includes('sem_interesse')) classe = 'descartar';
  return { id: lead.id || idEstavel('lead', [lead.telefone, lead.email, texto]), classe, score, sinais, proximo_passo: classe === 'quente' ? 'chamar Thomas e preparar fechamento' : classe === 'qualificado' ? 'follow-up com prova e pergunta de qualificacao' : classe === 'lead' ? 'nutrir e qualificar' : 'nao priorizar' };
}

function classificarLeads(leads = []) {
  const classificados = (Array.isArray(leads) ? leads : []).filter((l) => l && typeof l === 'object').map(classificarLead);
  return {
    classificados,
    resumo: classificados.reduce((acc, l) => { acc[l.classe] = (acc[l.classe] || 0) + 1; return acc; }, {}),
  };
}

function calculadoraEconomia(entradaBruta = {}) {
  const entrada = entradaBruta && typeof entradaBruta === 'object' ? entradaBruta : {};
  const ticket = numero(entrada.ticket_centavos, 0);
  const margemPercentual = numero(entrada.margem_percentual, 0);
  const margem = margemPercentual / 100;
  const retencaoMeses = numero(entrada.retencao_meses, 1);
  const taxaFechamentoPercentual = numero(entrada.taxa_fechamento_percentual, 0);
  const taxaQualificacaoPercentual = numero(entrada.taxa_qualificacao_percentual, 0);
  const percentualLtgpParaCac = numero(entrada.percentual_ltgp_para_cac, 33);
  const taxaFechamento = taxaFechamentoPercentual / 100;
  const taxaQualificacao = taxaQualificacaoPercentual / 100;
  // Faixas provadas: premissa fora da faixa recusa o calculo derivado
  // e marca o campo, em vez de conta_fecha com taxa de 200 por cento,
  // margem negativa ou orcamento negativo.
  const premissasInvalidas = [];
  const validar = (campo, valor, minimo, maximo, minimoExclusivo = false) => {
    const fora = !Number.isFinite(valor)
      || (minimoExclusivo ? valor <= minimo : valor < minimo)
      || valor > maximo;
    if (fora) premissasInvalidas.push(`${campo}: fora da faixa provada de ${minimoExclusivo ? 'mais de ' : ''}${minimo} a ${maximo}`);
  };
  validar('ticket_centavos', ticket, 0, Number.MAX_SAFE_INTEGER, true);
  validar('margem_percentual', margemPercentual, 0, 100, true);
  validar('retencao_meses', retencaoMeses, 0, 120, true);
  validar('taxa_fechamento_percentual', taxaFechamentoPercentual, 0, 100);
  validar('taxa_qualificacao_percentual', taxaQualificacaoPercentual, 0, 100);
  validar('percentual_ltgp_para_cac', percentualLtgpParaCac, 0, 100);
  const orcamentoInformado = entrada.orcamento_teste_centavos !== undefined
    && entrada.orcamento_teste_centavos !== null;
  const orcamentoTesteInformado = orcamentoInformado ? numero(entrada.orcamento_teste_centavos, NaN) : null;
  if (orcamentoInformado) validar('orcamento_teste_centavos', orcamentoTesteInformado, 0, Number.MAX_SAFE_INTEGER, true);
  const premissasValidas = premissasInvalidas.length === 0;
  const ltgp = premissasValidas ? ticket * margem * retencaoMeses : null;
  const cacMaximo = premissasValidas ? ltgp * percentualLtgpParaCac / 100 : null;
  const cplMaximo = premissasValidas && taxaFechamento > 0 ? cacMaximo * taxaFechamento : null;
  const custoQualificadoMaximo = premissasValidas && taxaQualificacao > 0 && cplMaximo !== null ? cplMaximo / taxaQualificacao : null;
  const roasEmpate = premissasValidas && margem > 0 ? 1 / margem : null;
  const orcamentoTeste = premissasValidas
    ? (orcamentoInformado ? orcamentoTesteInformado : cacMaximo * 3)
    : null;
  return {
    ticket_centavos: ticket,
    margem_percentual: margemPercentual,
    ltgp_centavos: ltgp === null ? null : Math.round(ltgp),
    cac_maximo_centavos: cacMaximo === null ? null : Math.round(cacMaximo),
    cpl_maximo_centavos: cplMaximo === null ? null : Math.round(cplMaximo),
    custo_qualificado_maximo_centavos: custoQualificadoMaximo === null ? null : Math.round(custoQualificadoMaximo),
    roas_empate: arredondar(roasEmpate),
    orcamento_teste_sugerido_centavos: orcamentoTeste === null ? null : Math.round(orcamentoTeste),
    conta_fecha: premissasValidas && ticket > 0 && margem > 0 && cacMaximo > 0 && orcamentoTeste > 0,
    premissas_validas: premissasValidas,
    premissas_invalidas: premissasInvalidas,
    premissas: {
      ticket_centavos: ticket,
      margem_percentual: margemPercentual,
      retencao_meses: retencaoMeses,
      taxa_fechamento_percentual: taxaFechamentoPercentual,
      taxa_qualificacao_percentual: taxaQualificacaoPercentual,
      percentual_ltgp_para_cac: percentualLtgpParaCac,
      orcamento_teste_centavos: orcamentoTesteInformado,
    },
  };
}

function regraMatarManterEscalarCampanha(metricasEntrada, config = {}) {
  const metricas = metricasValidas(metricasEntrada);
  config = config && typeof config === 'object' ? config : {};
  const resumo = resumir(metricas);
  const gastoMinimo = config.gasto_minimo_centavos ?? 15000;
  const cpaAlvo = config.cpa_alvo_centavos;
  const cplAlvo = config.cpl_alvo_centavos;
  const crmConfirmado = config.crm_confirmado === true;
  let decisao = 'manter';
  let motivo = 'dados insuficientes ou dentro da faixa de observacao';
  if (resumo.gasto_centavos >= gastoMinimo && resumo.leads === 0 && resumo.conversas_qualificadas === 0 && resumo.vendas === 0) {
    decisao = 'matar';
    motivo = 'gasto minimo atingido sem lead, qualificado ou venda';
  } else if (cpaAlvo && resumo.cpa_centavos && resumo.cpa_centavos > cpaAlvo * 1.5 && resumo.gasto_centavos >= gastoMinimo) {
    decisao = 'matar';
    motivo = 'CPA acima de 150 por cento do alvo apos gasto minimo';
  } else if (cplAlvo && resumo.cpl_centavos && resumo.cpl_centavos > cplAlvo * 1.5 && resumo.gasto_centavos >= gastoMinimo) {
    decisao = 'matar';
    motivo = 'CPL acima de 150 por cento do alvo apos gasto minimo';
  } else if (crmConfirmado && resumo.vendas > 0 && (!cpaAlvo || resumo.cpa_centavos <= cpaAlvo)) {
    decisao = 'escalar';
    motivo = 'venda confirmada no CRM e CPA dentro do alvo';
  } else if (resumo.conversas_qualificadas > 0 || resumo.leads > 0) {
    decisao = 'manter';
    motivo = 'ha sinal de lead ou qualificado, aguardar janela de conversao';
  }
  return { decisao, motivo, resumo, exige_aprovacao: decisao !== 'manter', acao_automatica: false };
}

function detectorFadigaCriativoSerie(serieEntrada = [], config = {}) {
  const serie = metricasValidas(serieEntrada);
  config = config && typeof config === 'object' ? config : {};
  if (serie.length < 2) return { fadiga: false, motivo: 'serie insuficiente', sinais: [] };
  const ordenada = [...serie].sort((a, b) => String(a.data).localeCompare(String(b.data)));
  const metade = Math.max(1, Math.floor(ordenada.length / 2));
  const inicio = resumir(ordenada.slice(0, metade));
  const fim = resumir(ordenada.slice(-metade));
  const sinais = [];
  if (inicio.ctr_percentual && fim.ctr_percentual && fim.ctr_percentual < inicio.ctr_percentual * 0.7) sinais.push('ctr_caindo');
  if (inicio.cpc_centavos && fim.cpc_centavos && fim.cpc_centavos > inicio.cpc_centavos * 1.3) sinais.push('cpc_subindo');
  const freqInicio = ordenada.slice(0, metade).reduce((s, m) => s + numero(m.frequencia), 0) / metade;
  const freqFim = ordenada.slice(-metade).reduce((s, m) => s + numero(m.frequencia), 0) / metade;
  if (freqFim > (config.frequencia_maxima ?? 3) && freqFim > freqInicio) sinais.push('frequencia_alta');
  const negativos = ordenada.reduce((s, m) => s + numero(m.comentarios_negativos), 0);
  if (negativos >= (config.comentarios_negativos_minimo ?? 5)) sinais.push('comentarios_negativos');
  if (inicio.cpl_centavos && fim.cpl_centavos && fim.cpl_centavos > inicio.cpl_centavos * 1.4) sinais.push('cpl_subindo');
  return { fadiga: sinais.length >= 2, sinais, inicio, fim, recomendacao: sinais.length >= 2 ? 'criar conceito novo e pausar variacao cansada com aprovacao' : 'monitorar' };
}

function detectorPaginaFraca(metricasEntrada, config = {}) {
  const metricas = metricasValidas(metricasEntrada);
  config = config && typeof config === 'object' ? config : {};
  const resumo = resumir(metricas);
  const taxaCliqueLead = divisaoSegura(resumo.leads * 100, resumo.cliques);
  const taxaCliqueQualificado = divisaoSegura(resumo.conversas_qualificadas * 100, resumo.cliques);
  const sinais = [];
  if (resumo.cliques >= (config.cliques_minimo ?? 100) && taxaCliqueLead !== null && taxaCliqueLead < (config.taxa_clique_lead_minima_percentual ?? 5)) sinais.push('clique_nao_vira_lead');
  if (resumo.leads >= (config.leads_minimo ?? 20) && resumo.conversas_qualificadas === 0) sinais.push('lead_nao_qualifica');
  if (resumo.ctr_percentual && resumo.ctr_percentual >= 1 && taxaCliqueLead !== null && taxaCliqueLead < 3) sinais.push('anuncio_atrai_pagina_nao_converte');
  const paginaDados = config.pagina || {};
  if (paginaDados.velocidade_segundos > (config.velocidade_maxima_segundos ?? 3)) sinais.push('pagina_lenta');
  if (paginaDados.cta_visivel === false) sinais.push('cta_invisivel');
  if (paginaDados.tempo_resposta_minutos > (config.tempo_resposta_maximo_minutos ?? 5)) sinais.push('resposta_lenta');
  if (paginaDados.formulario_campos > (config.formulario_campos_maximo ?? 5)) sinais.push('formulario_longo');
  const porCampanhaFraca = metricas.some((m) => m.cliques >= (config.cliques_minimo ?? 100) && divisaoSegura(m.leads * 100, m.cliques) < (config.taxa_clique_lead_minima_percentual ?? 5));
  if (porCampanhaFraca && !sinais.includes('campanha_com_pagina_fraca')) sinais.push('campanha_com_pagina_fraca');
  return {
    pagina_fraca: sinais.length > 0,
    sinais,
    resumo,
    taxa_clique_lead_percentual: arredondar(taxaCliqueLead),
    taxa_clique_qualificado_percentual: arredondar(taxaCliqueQualificado),
    por_campanha: (() => {
      // Mesmo nome em conta ou ref diferente e campanha diferente.
      const grupos = new Map();
      for (const m of metricas) {
        const chave = [normalizarTexto(m.plataforma), String(m.conta || '').trim(), String(m.campanha_ref || '').trim() || normalizarTexto(m.campanha)].join('|');
        if (!grupos.has(chave)) grupos.set(chave, []);
        grupos.get(chave).push(m);
      }
      return [...grupos.entries()].map(([chave, itens]) => {
        const r = resumir(itens);
        const taxa = divisaoSegura(r.leads * 100, r.cliques);
        return {
          chave,
          plataforma: itens[0].plataforma || '',
          conta: itens[0].conta || '',
          campanha: itens[0].campanha || '',
          campanha_ref: itens[0].campanha_ref || '',
          resumo: r,
          taxa_clique_lead_percentual: arredondar(taxa),
          fraca: r.cliques >= (config.cliques_minimo ?? 100) && taxa !== null && taxa < (config.taxa_clique_lead_minima_percentual ?? 5),
        };
      });
    })(),
    diagnostico: sinais.length ? 'revisar oferta, prova, velocidade, CTA, formulario, WhatsApp e tempo de resposta antes de escalar' : 'sem sinal forte de pagina fraca',
  };
}

function regraMatarManterEscalar(metricasEntrada, config = {}) {
  const metricas = metricasValidas(metricasEntrada);
  config = config && typeof config === 'object' ? config : {};
  const grupos = new Map();
  for (const m of metricas) {
    const chave = [normalizarTexto(m.plataforma), String(m.conta || '').trim(), String(m.campanha_ref || '').trim() || normalizarTexto(m.campanha)].join('|');
    if (!grupos.has(chave)) grupos.set(chave, []);
    grupos.get(chave).push(m);
  }
  const porCampanha = [...grupos.entries()].map(([chave, itens]) => ({
    chave,
    plataforma: itens[0].plataforma,
    conta: itens[0].conta || '',
    campanha_ref: itens[0].campanha_ref || '',
    campanha: itens[0].campanha,
    ...regraMatarManterEscalarCampanha(itens, config),
  }));
  const prioridade = { matar: 3, escalar: 2, manter: 1 };
  const principal = [...porCampanha].sort((a, b) => prioridade[b.decisao] - prioridade[a.decisao])[0]
    || regraMatarManterEscalarCampanha([], config);
  return {
    decisao: principal.decisao,
    motivo: porCampanha.length > 1 ? `decisao por campanha, pior sinal manda: ${principal.campanha || ''}, ${principal.motivo}` : principal.motivo,
    resumo: resumir(metricas),
    por_campanha: porCampanha,
    exige_aprovacao: porCampanha.some((d) => d.exige_aprovacao),
    acao_automatica: false,
  };
}

function detectorFadigaCriativo(serieEntrada = [], config = {}) {
  const serie = metricasValidas(serieEntrada);
  config = config && typeof config === 'object' ? config : {};
  const grupos = new Map();
  // Ref exata preserva separador, volta 3: A_1 e A-1 sao contas
  // diferentes. Nome normaliza caixa, acento e separador. Linha sem
  // ref e com mesmo nome na mesma conta agrupa com a unica ref daquele
  // nome no pai, sem mesclar refs distintas que dividem o nome: com
  // duas refs do mesmo nome, a linha sem ref fica em grupo de nome.
  const presente = (valor) => valor !== undefined && valor !== null
    && !(typeof valor === 'string' && valor.trim() === '');
  const normalizarNome = (valor) => (typeof valor === 'string' || typeof valor === 'number'
    ? normalizarTexto(valor).replace(/[\s_-]+/g, '-')
    : '');
  const primeiroPresente = (...valores) => valores.find(presente);
  // Ref valida e texto nao vazio ou numero finito, volta 5: 00, 0,
  // false e objeto sao identidade distinta e nao mesclam ausencia.
  // Tipo invalido, booleano, objeto e array, separa em grupo proprio
  // pela forma exata e nunca vira ausencia nem ref do pai.
  const refValida = (valor) => (typeof valor === 'string' && valor.trim() !== '')
    || (typeof valor === 'number' && Number.isFinite(valor));
  const refExata = (valor) => (refValida(valor) ? String(valor).trim() : '');
  const refDistintaSemMescla = (ref) => /^0+$/.test(ref)
    || ['false', 'null', 'undefined', 'nan'].includes(ref.toLowerCase());
  const identidadeInvalida = (valor) => {
    let forma;
    try { forma = JSON.stringify(valor); } catch (erro) { forma = String(valor); }
    return `invalida:${typeof valor}:${forma}`;
  };
  const dimensoes = [
    {
      refBruta: (m) => primeiroPresente(m.conta_ref, m.account_id),
      nomeBruto: (m) => primeiroPresente(m.conta, m.account),
    },
    {
      refBruta: (m) => primeiroPresente(m.campanha_ref, m.campaign_id),
      nomeBruto: (m) => primeiroPresente(m.campanha, m.campaign),
    },
    {
      refBruta: (m) => primeiroPresente(m.conjunto_ref, m.adset_id),
      nomeBruto: (m) => primeiroPresente(m.conjunto, m.adset, m.grupo),
    },
    {
      refBruta: (m) => primeiroPresente(m.anuncio_ref, m.ad_id, m.criativo_ref),
      nomeBruto: (m) => primeiroPresente(m.anuncio, m.ad_name, m.criativo),
    },
  ];
  const pais = serie.map((m) => normalizarNome(m.plataforma));
  const identidadesPorDimensao = [];
  for (const dimensao of dimensoes) {
    const refsPorPaiENome = new Map();
    const refsPorPai = new Map();
    serie.forEach((m, indice) => {
      const ref = refExata(dimensao.refBruta(m));
      const nome = normalizarNome(dimensao.nomeBruto(m));
      if (!ref) return;
      if (!refsPorPai.has(pais[indice])) refsPorPai.set(pais[indice], new Set());
      refsPorPai.get(pais[indice]).add(ref);
      if (!nome) return;
      const chaveNome = `${pais[indice]}|${nome}`;
      if (!refsPorPaiENome.has(chaveNome)) refsPorPaiENome.set(chaveNome, new Set());
      refsPorPaiENome.get(chaveNome).add(ref);
    });
    const identidades = serie.map((m, indice) => {
      const refBruta = dimensao.refBruta(m);
      const nomeBruto = dimensao.nomeBruto(m);
      if (presente(refBruta)) {
        if (!refValida(refBruta)) return identidadeInvalida(refBruta);
        return `ref:${refExata(refBruta)}`;
      }
      if (presente(nomeBruto)
        && typeof nomeBruto !== 'string' && typeof nomeBruto !== 'number') {
        return identidadeInvalida(nomeBruto);
      }
      const nome = normalizarNome(nomeBruto);
      if (!nome) {
        // Conjunto ausente, sem nome e sem ref, agrupa com a unica
        // ref do pai, volta 4. Ref zero ou distinta nao mescla, volta 5.
        const refsPai = refsPorPai.get(pais[indice]);
        if (refsPai && refsPai.size === 1 && !refDistintaSemMescla([...refsPai][0])) {
          return `ref:${[...refsPai][0]}`;
        }
        return 'vazio';
      }
      const refs = refsPorPaiENome.get(`${pais[indice]}|${nome}`);
      if (refs && refs.size === 1 && !refDistintaSemMescla([...refs][0])) {
        return `ref:${[...refs][0]}`;
      }
      return `nome:${nome}`;
    });
    identidadesPorDimensao.push(identidades);
    serie.forEach((m, indice) => { pais[indice] = `${pais[indice]}|${identidades[indice]}`; });
  }
  serie.forEach((m, indice) => {
    const chave = [
      normalizarNome(m.plataforma),
      ...identidadesPorDimensao.map((identidades) => identidades[indice]),
    ].join('|');
    if (!grupos.has(chave)) grupos.set(chave, []);
    grupos.get(chave).push(m);
  });
  const resultados = [...grupos.entries()].map(([chave, itens]) => {
    const primeiroCom = (campos) => {
      for (const item of itens) {
        for (const campoNome of campos) {
          if (presente(item[campoNome])) return item[campoNome];
        }
      }
      return '';
    };
    const identidade = {
      chave,
      plataforma: primeiroCom(['plataforma']),
      conta: primeiroCom(['conta', 'account']),
      conta_ref: primeiroCom(['conta_ref', 'account_id']),
      campanha: primeiroCom(['campanha', 'campaign']),
      campanha_ref: primeiroCom(['campanha_ref', 'campaign_id']),
      conjunto: primeiroCom(['conjunto', 'adset', 'grupo']),
      conjunto_ref: primeiroCom(['conjunto_ref', 'adset_id']),
      anuncio: primeiroCom(['anuncio', 'ad_name', 'criativo']),
      anuncio_ref: primeiroCom(['anuncio_ref', 'ad_id', 'criativo_ref']),
    };
    const datas = new Set(itens.map((m) => m.data));
    if (datas.size < 2) return { ...identidade, fadiga: false, motivo: 'dias distintos insuficientes', sinais: [] };
    return { ...identidade, ...detectorFadigaCriativoSerie(itens, config) };
  });
  const comFadiga = resultados.filter((r) => r.fadiga);
  return {
    fadiga: comFadiga.length > 0,
    sinais: [...new Set(comFadiga.flatMap((r) => r.sinais || []))],
    grupos: resultados,
    recomendacao: comFadiga.length ? 'criar conceito novo e pausar variacao cansada com aprovacao' : 'monitorar',
  };
}

module.exports = {
  resumir, vigiaGasto, vigiaTracking, classificarLead, classificarLeads,
  calculadoraEconomia, regraMatarManterEscalar, detectorFadigaCriativo, detectorPaginaFraca,
};
