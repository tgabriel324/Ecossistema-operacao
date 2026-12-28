'use strict';

const {
  textoObrigatorio,
  centavosInteiros,
  dataDiaValida,
  refSegura,
  recusarSegredoOuPii,
  redigir,
} = require('./util');
const { normalizarAcao, hashAcao } = require('./aprovacoes');

// Adaptadores oficiais shaped, sem conta real presumida.
// Travas duras, nesta ordem:
// 1. Token literal em config e recusado. Token vem de tokenProvider
//    injetado, que le o cofre, ou de variavel de ambiente nomeada.
// 2. dryRun e o padrao. Real exige dryRun false e permitirReal true.
// 3. Criar campanha forca status pausado, sempre.
// 4. Publicar, pausar, escalar e matar consomem aprovacao registrada
//    de Thomas com valor, canal, publico e texto exatos por hash,
//    inclusive em dry-run. Simular e a rota de previa sem aprovacao.
// 5. Sem token em modo real, erro antes de qualquer fetch.
// 6. Token nunca vai para log, retorno ou mensagem de erro.

function criarBase(canal, opcoes = {}) {
  if (!opcoes || typeof opcoes !== 'object' || Array.isArray(opcoes)) {
    throw new Error('opcoes do adaptador invalidas');
  }
  for (const proibido of ['token', 'accessToken', 'access_token', 'developerToken', 'developer_token', 'senha', 'password']) {
    if (opcoes[proibido] !== undefined) {
      throw new Error(`credencial literal recusada em ${proibido}: use tokenProvider do cofre ou env nomeada`);
    }
  }
  const dryRun = opcoes.dryRun !== false;
  const permitirReal = opcoes.permitirReal === true;
  const fetchImpl = opcoes.fetchImpl || (typeof fetch === 'function' ? fetch : null);
  const logger = typeof opcoes.logger === 'function' ? opcoes.logger : null;
  const aprovacoes = opcoes.aprovacoes || null;

  async function obterToken(provider, envNome, rotulo) {
    let token = null;
    if (typeof provider === 'function') token = await provider();
    else if (envNome && process.env[envNome]) token = process.env[envNome];
    if (typeof token !== 'string' || token.trim() === '') {
      throw new Error(`trava dura: ${rotulo} ausente, ligue pelo cofre ou pela env ${envNome || 'nomeada'} sem expor o valor`);
    }
    return token;
  }

  function exigirReal() {
    if (dryRun || !permitirReal) {
      throw new Error('trava dura: modo real exige dryRun false e permitirReal true');
    }
    if (typeof fetchImpl !== 'function') throw new Error('fetch injetavel obrigatorio em modo real');
  }

  function logar(evento, segredos = []) {
    if (!logger) return;
    logger(redigir(JSON.stringify(evento), segredos));
  }

  async function chamar(requisicao, montarHeaders, segredosExtras = []) {
    exigirReal();
    const headers = await montarHeaders();
    const segredos = [
      ...segredosExtras,
      ...Object.values(headers),
      ...Object.values(headers).flatMap((valor) => String(valor).split(/\s+/)),
    ];
    let resposta;
    try {
      resposta = await fetchImpl(requisicao.url, {
        method: requisicao.metodo,
        headers,
        body: requisicao.corpo === undefined ? undefined : JSON.stringify(requisicao.corpo),
      });
    } catch (erro) {
      const mensagem = redigir(erro && erro.message ? erro.message : 'falha de rede', segredos);
      logar({ canal, evento: 'erro_rede', metodo: requisicao.metodo, erro: mensagem }, segredos);
      throw new Error(`falha de rede no canal ${canal}: ${mensagem}`);
    }
    let corpo = null;
    if (resposta && typeof resposta.json === 'function') {
      try { corpo = await resposta.json(); } catch (erro) { corpo = null; }
    } else if (resposta && typeof resposta === 'object') {
      corpo = resposta.corpo !== undefined ? resposta.corpo : resposta;
    }
    const status = resposta && typeof resposta.status === 'number' ? resposta.status : 200;
    const ok = resposta && typeof resposta.ok === 'boolean' ? resposta.ok : status >= 200 && status < 300;
    logar({ canal, evento: 'resposta', metodo: requisicao.metodo, status, ok }, segredos);
    if (!ok) {
      const detalhe = redigir(JSON.stringify(corpo || {}).slice(0, 500), segredos);
      throw new Error(`API ${canal} respondeu ${status}: ${detalhe}`);
    }
    return corpo;
  }

  function previa(requisicao, extra = {}) {
    return {
      canal,
      dry_run: true,
      executado: false,
      requisicao: { metodo: requisicao.metodo, url: requisicao.url, corpo: requisicao.corpo ?? null },
      ...extra,
    };
  }

  // Consome a aprovacao registrada e so entao executa, ou devolve a
  // previa dry-run ja com a aprovacao conferida e consumida.
  async function executarComAprovacao(acaoBruta, aprovacaoId, requisicao, montarHeaders) {
    const acao = normalizarAcao(acaoBruta);
    if (acao.canal !== canal) throw new Error(`aprovacao de canal ${acao.canal} nao executa no canal ${canal}`);
    if (!aprovacoes || typeof aprovacoes.consumir !== 'function') {
      throw new Error('trava dura: registro de aprovacoes nao ligado');
    }
    const { aprovacao } = aprovacoes.consumir(aprovacaoId, acao);
    if (dryRun) {
      return previa(requisicao, {
        acao: acao.acao,
        aprovacao_id: aprovacao.id,
        hash_acao: aprovacao.hash,
        aprovacao_consumida: true,
      });
    }
    const corpo = await chamar(requisicao, montarHeaders);
    return {
      canal,
      dry_run: false,
      executado: true,
      acao: acao.acao,
      aprovacao_id: aprovacao.id,
      hash_acao: aprovacao.hash,
      resposta: corpo,
    };
  }

  return { canal, dryRun, permitirReal, obterToken, exigirReal, chamar, previa, executarComAprovacao, logar };
}

function decimalParaCentavos(valor) {
  const texto = String(valor ?? '0').trim();
  const achado = texto.match(/^(-?)(\d+)(?:\.(\d{1,2}))?$/);
  if (!achado) throw new Error(`valor monetario em forma inesperada: ${texto.slice(0, 30)}`);
  const centavos = Number(achado[2]) * 100 + Number((achado[3] || '').padEnd(2, '0') || 0);
  return achado[1] === '-' ? -centavos : centavos;
}

function criarAdaptadorMeta(opcoes = {}) {
  const base = criarBase('meta', opcoes);
  const versao = opcoes.versaoApi || 'v21.0';
  const raiz = opcoes.baseUrl || `https://graph.facebook.com/${versao}`;
  const envNome = opcoes.envToken || 'META_ACCESS_TOKEN';

  async function headers() {
    const token = await base.obterToken(opcoes.tokenProvider, envNome, 'token Meta');
    return { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };
  }

  function contaPath(contaRef) {
    const ref = refSegura(contaRef, 'conta_ref');
    return ref.startsWith('act_') ? ref : `act_${ref}`;
  }

  function requisicaoMetricas({ conta_ref: contaRef, inicio, fim }) {
    dataDiaValida(inicio, 'inicio');
    dataDiaValida(fim, 'fim');
    const campos = 'campaign_id,campaign_name,spend,impressions,clicks,actions,date_start,date_stop';
    const periodo = encodeURIComponent(JSON.stringify({ since: inicio, until: fim }));
    return {
      metodo: 'GET',
      url: `${raiz}/${contaPath(contaRef)}/insights?fields=${campos}&level=campaign&time_range=${periodo}`,
    };
  }

  function normalizarMetricas(corpo) {
    const linhas = corpo && Array.isArray(corpo.data) ? corpo.data : [];
    return linhas.map((linha) => {
      const acoes = Array.isArray(linha.actions) ? linha.actions : [];
      const somarAcao = (tipos) => acoes
        .filter((a) => tipos.includes(a.action_type))
        .reduce((total, a) => total + Number(a.value || 0), 0);
      return {
        canal: 'meta',
        data: linha.date_start || null,
        campanha_ref: String(linha.campaign_id || ''),
        campanha: linha.campaign_name || '',
        gasto_centavos: decimalParaCentavos(linha.spend ?? '0'),
        impressoes: Number(linha.impressions || 0),
        cliques: Number(linha.clicks || 0),
        conversas: somarAcao(['onsite_conversion.messaging_conversation_started_7d', 'onsite_conversion.messaging_first_reply']),
        leads: somarAcao(['lead', 'offsite_conversion.fb_pixel_lead']),
        vendas: somarAcao(['purchase', 'offsite_conversion.fb_pixel_purchase']),
      };
    });
  }

  function requisicaoCriar(entrada) {
    recusarSegredoOuPii(entrada);
    const nome = textoObrigatorio(entrada.nome, 'nome');
    const objetivo = textoObrigatorio(entrada.objetivo || 'OUTCOME_LEADS', 'objetivo');
    const orcamento = centavosInteiros(entrada.orcamento_diario_centavos, 'orcamento_diario_centavos', { minimo: 1 });
    textoObrigatorio(entrada.publico, 'publico');
    textoObrigatorio(entrada.texto, 'texto');
    return {
      metodo: 'POST',
      url: `${raiz}/${contaPath(entrada.conta_ref)}/campaigns`,
      corpo: {
        name: nome,
        objective: objetivo,
        status: 'PAUSED',
        special_ad_categories: entrada.categorias_especiais || [],
        daily_budget: orcamento,
      },
    };
  }

  function requisicaoAcao(acao) {
    const campanha = refSegura(acao.campanha_ref, 'campanha_ref');
    const corpo = acao.acao === 'escalar'
      ? { daily_budget: centavosInteiros(acao.valor_centavos, 'valor_centavos', { minimo: 1 }) }
      : { status: { publicar: 'ACTIVE', pausar: 'PAUSED', matar: 'ARCHIVED' }[acao.acao] };
    return { metodo: 'POST', url: `${raiz}/${campanha}`, corpo };
  }

  return {
    canal: 'meta',
    dry_run: base.dryRun,
    simularMetricas(entrada) { return base.previa(requisicaoMetricas(entrada)); },
    async lerMetricas(entrada) {
      const requisicao = requisicaoMetricas(entrada);
      if (base.dryRun) return { ...base.previa(requisicao), metricas: [] };
      const corpo = await base.chamar(requisicao, headers);
      return { canal: 'meta', dry_run: false, executado: true, metricas: normalizarMetricas(corpo) };
    },
    simularCriarPausada(entrada) {
      return base.previa(requisicaoCriar(entrada), { status_forcado: 'PAUSED' });
    },
    async criarCampanhaPausada(entrada) {
      const requisicao = requisicaoCriar(entrada);
      if (base.dryRun) return { ...base.previa(requisicao), status_forcado: 'PAUSED' };
      const corpo = await base.chamar(requisicao, headers);
      return { canal: 'meta', dry_run: false, executado: true, status_forcado: 'PAUSED', resposta: corpo };
    },
    simularAcao(acaoBruta) {
      const acao = normalizarAcao(acaoBruta);
      return base.previa(requisicaoAcao(acao), { acao: acao.acao, hash_acao: hashAcao(acao) });
    },
    async executarAcao(acaoBruta, aprovacaoId) {
      const acao = normalizarAcao(acaoBruta);
      return base.executarComAprovacao(acao, aprovacaoId, requisicaoAcao(acao), headers);
    },
  };
}

function criarAdaptadorGoogle(opcoes = {}) {
  const base = criarBase('google', opcoes);
  const versao = opcoes.versaoApi || 'v18';
  const raiz = opcoes.baseUrl || `https://googleads.googleapis.com/${versao}`;
  const envToken = opcoes.envToken || 'GOOGLE_ADS_ACCESS_TOKEN';
  const envDeveloper = opcoes.envDeveloperToken || 'GOOGLE_ADS_DEVELOPER_TOKEN';

  async function headers() {
    const token = await base.obterToken(opcoes.tokenProvider, envToken, 'token Google Ads');
    const developer = await base.obterToken(
      opcoes.developerTokenProvider, envDeveloper, 'developer token Google Ads',
    );
    const saida = {
      Authorization: `Bearer ${token}`,
      'developer-token': developer,
      'Content-Type': 'application/json',
    };
    if (opcoes.loginCustomerId) saida['login-customer-id'] = refSegura(opcoes.loginCustomerId, 'login_customer_id');
    return saida;
  }

  function clienteId(contaRef) {
    return refSegura(String(contaRef ?? '').replace(/-/g, ''), 'conta_ref');
  }

  function requisicaoMetricas({ conta_ref: contaRef, inicio, fim }) {
    dataDiaValida(inicio, 'inicio');
    dataDiaValida(fim, 'fim');
    const query = [
      'SELECT campaign.id, campaign.name, campaign.status, metrics.cost_micros,',
      'metrics.impressions, metrics.clicks, metrics.conversions, segments.date',
      `FROM campaign WHERE segments.date BETWEEN '${inicio}' AND '${fim}'`,
    ].join(' ');
    return {
      metodo: 'POST',
      url: `${raiz}/customers/${clienteId(contaRef)}/googleAds:searchStream`,
      corpo: { query },
    };
  }

  function normalizarMetricas(corpo) {
    const lotes = Array.isArray(corpo) ? corpo : [corpo];
    const linhas = [];
    for (const lote of lotes) {
      for (const resultado of (lote && lote.results) || []) {
        const metricas = resultado.metrics || {};
        linhas.push({
          canal: 'google',
          data: (resultado.segments && resultado.segments.date) || null,
          campanha_ref: String((resultado.campaign && resultado.campaign.id) || ''),
          campanha: (resultado.campaign && resultado.campaign.name) || '',
          status: (resultado.campaign && resultado.campaign.status) || '',
          gasto_centavos: Math.round(Number(metricas.costMicros || 0) / 10000),
          impressoes: Number(metricas.impressions || 0),
          cliques: Number(metricas.clicks || 0),
          conversoes: Number(metricas.conversions || 0),
        });
      }
    }
    return linhas;
  }

  function requisicaoCriar(entrada) {
    recusarSegredoOuPii(entrada);
    const cliente = clienteId(entrada.conta_ref);
    const nome = textoObrigatorio(entrada.nome, 'nome');
    const orcamento = centavosInteiros(entrada.orcamento_diario_centavos, 'orcamento_diario_centavos', { minimo: 1 });
    textoObrigatorio(entrada.publico, 'publico');
    textoObrigatorio(entrada.texto, 'texto');
    const orcamentoTemp = `customers/${cliente}/campaignBudgets/-1`;
    return {
      metodo: 'POST',
      url: `${raiz}/customers/${cliente}/googleAds:mutate`,
      corpo: {
        mutateOperations: [
          {
            campaignBudgetOperation: {
              create: {
                resourceName: orcamentoTemp,
                name: `${nome} orcamento`,
                amountMicros: String(orcamento * 10000),
                deliveryMethod: 'STANDARD',
              },
            },
          },
          {
            campaignOperation: {
              create: {
                name: nome,
                advertisingChannelType: entrada.canal_anuncio || 'SEARCH',
                status: 'PAUSED',
                campaignBudget: orcamentoTemp,
                manualCpc: {},
              },
            },
          },
        ],
      },
    };
  }

  function requisicaoAcao(acao) {
    const cliente = clienteId(acao.conta_ref);
    if (acao.acao === 'escalar') {
      const orcamentoRef = textoObrigatorio(acao.orcamento_ref, 'orcamento_ref para escalar no Google');
      if (!/^customers\/[0-9]+\/campaignBudgets\/[0-9]+$/.test(orcamentoRef)) {
        throw new Error('orcamento_ref fora da forma customers/id/campaignBudgets/id');
      }
      return {
        metodo: 'POST',
        url: `${raiz}/customers/${cliente}/campaignBudgets:mutate`,
        corpo: {
          operations: [{
            update: {
              resourceName: orcamentoRef,
              amountMicros: String(centavosInteiros(acao.valor_centavos, 'valor_centavos', { minimo: 1 }) * 10000),
            },
            updateMask: 'amount_micros',
          }],
        },
      };
    }
    const statusPorAcao = { publicar: 'ENABLED', pausar: 'PAUSED', matar: 'REMOVED' };
    const campanha = refSegura(acao.campanha_ref, 'campanha_ref');
    return {
      metodo: 'POST',
      url: `${raiz}/customers/${cliente}/campaigns:mutate`,
      corpo: {
        operations: [{
          update: {
            resourceName: `customers/${cliente}/campaigns/${campanha}`,
            status: statusPorAcao[acao.acao],
          },
          updateMask: 'status',
        }],
      },
    };
  }

  return {
    canal: 'google',
    dry_run: base.dryRun,
    simularMetricas(entrada) { return base.previa(requisicaoMetricas(entrada)); },
    async lerMetricas(entrada) {
      const requisicao = requisicaoMetricas(entrada);
      if (base.dryRun) return { ...base.previa(requisicao), metricas: [] };
      const corpo = await base.chamar(requisicao, headers);
      return { canal: 'google', dry_run: false, executado: true, metricas: normalizarMetricas(corpo) };
    },
    simularCriarPausada(entrada) {
      return base.previa(requisicaoCriar(entrada), { status_forcado: 'PAUSED' });
    },
    async criarCampanhaPausada(entrada) {
      const requisicao = requisicaoCriar(entrada);
      if (base.dryRun) return { ...base.previa(requisicao), status_forcado: 'PAUSED' };
      const corpo = await base.chamar(requisicao, headers);
      return { canal: 'google', dry_run: false, executado: true, status_forcado: 'PAUSED', resposta: corpo };
    },
    simularAcao(acaoBruta) {
      const acao = normalizarAcao(acaoBruta);
      return base.previa(requisicaoAcao(acao), { acao: acao.acao, hash_acao: hashAcao(acao) });
    },
    async executarAcao(acaoBruta, aprovacaoId) {
      const acao = normalizarAcao(acaoBruta);
      return base.executarComAprovacao(acao, aprovacaoId, requisicaoAcao(acao), headers);
    },
  };
}

module.exports = { criarAdaptadorMeta, criarAdaptadorGoogle, decimalParaCentavos };
