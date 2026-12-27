'use strict';

const path = require('node:path');
const {
  canonico,
  hashDe,
  textoObrigatorio,
  centavosInteiros,
  contagem,
  dataIsoValida,
  recusarSegredoOuPii,
  gravarJsonlAtomico,
  lerJsonl,
  gravarJsonAtomico,
  lerJson,
  hashArquivo,
} = require('./util');

const TIPOS_EVENTO = [
  'gasto', 'clique', 'conversa', 'lead_qualificado',
  'reserva', 'venda', 'cancelamento',
];
const TIPOS_COM_VALOR = new Set(['gasto', 'reserva', 'venda', 'cancelamento']);
const CAMPOS_EVENTO = new Set([
  'id', 'tipo', 'ocorrido_em', 'cliente', 'canal', 'conta_ref',
  'campanha_ref', 'anuncio_ref', 'lead_ref', 'valor_centavos',
  'quantidade', 'moeda', 'origem', 'origem_url', 'metadados',
]);

function normalizarOrigem(evento) {
  const origem = {
    utm_source: '', utm_medium: '', utm_campaign: '',
    utm_term: '', utm_content: '', codigo: '',
  };
  if (typeof evento.origem_url === 'string' && evento.origem_url.includes('?')) {
    const query = new URLSearchParams(evento.origem_url.slice(evento.origem_url.indexOf('?') + 1));
    for (const campo of Object.keys(origem)) {
      if (query.get(campo)) origem[campo] = query.get(campo);
    }
    if (!origem.codigo && query.get('ref')) origem.codigo = query.get('ref');
  }
  if (evento.origem !== undefined) {
    if (!evento.origem || typeof evento.origem !== 'object' || Array.isArray(evento.origem)) {
      throw new Error('origem deve ser objeto');
    }
    for (const [campo, valor] of Object.entries(evento.origem)) {
      if (!(campo in origem)) throw new Error(`campo de origem recusado: ${campo}`);
      if (typeof valor !== 'string') throw new Error(`origem.${campo} deve ser texto`);
      origem[campo] = valor;
    }
  }
  return origem;
}

function normalizarEvento(bruto) {
  if (!bruto || typeof bruto !== 'object' || Array.isArray(bruto)) {
    throw new Error('evento invalido: objeto obrigatorio');
  }
  recusarSegredoOuPii(bruto);
  for (const campo of Object.keys(bruto)) {
    if (!CAMPOS_EVENTO.has(campo)) throw new Error(`campo extra recusado no evento: ${campo}`);
  }
  const tipo = textoObrigatorio(bruto.tipo, 'tipo');
  if (!TIPOS_EVENTO.includes(tipo)) throw new Error(`tipo de evento invalido: ${tipo}`);
  let valor = 0;
  if (TIPOS_COM_VALOR.has(tipo)) {
    valor = centavosInteiros(bruto.valor_centavos, `valor_centavos de ${tipo}`);
  } else if (bruto.valor_centavos !== undefined && bruto.valor_centavos !== 0) {
    throw new Error(`evento ${tipo} nao carrega valor_centavos, dinheiro entra em gasto, venda, reserva ou cancelamento`);
  }
  let metadados = {};
  if (bruto.metadados !== undefined) {
    if (!bruto.metadados || typeof bruto.metadados !== 'object' || Array.isArray(bruto.metadados)) {
      throw new Error('metadados deve ser objeto');
    }
    for (const [campo, filho] of Object.entries(bruto.metadados)) {
      if (!['string', 'number', 'boolean'].includes(typeof filho)) {
        throw new Error(`metadados.${campo} deve ser texto, numero ou booleano`);
      }
    }
    metadados = bruto.metadados;
  }
  const evento = {
    id: textoObrigatorio(bruto.id, 'id de idempotencia'),
    tipo,
    ocorrido_em: dataIsoValida(bruto.ocorrido_em, 'ocorrido_em'),
    cliente: typeof bruto.cliente === 'string' ? bruto.cliente : '',
    canal: typeof bruto.canal === 'string' ? bruto.canal : '',
    conta_ref: typeof bruto.conta_ref === 'string' ? bruto.conta_ref : '',
    campanha_ref: typeof bruto.campanha_ref === 'string' ? bruto.campanha_ref : '',
    anuncio_ref: typeof bruto.anuncio_ref === 'string' ? bruto.anuncio_ref : '',
    lead_ref: typeof bruto.lead_ref === 'string' ? bruto.lead_ref : '',
    valor_centavos: valor,
    quantidade: bruto.quantidade === undefined ? 1 : contagem(bruto.quantidade, 'quantidade'),
    moeda: bruto.moeda === undefined ? 'BRL' : textoObrigatorio(bruto.moeda, 'moeda'),
    origem: normalizarOrigem(bruto),
    metadados,
  };
  if (evento.quantidade < 1) throw new Error('quantidade deve ser pelo menos 1');
  evento.hash = hashDe({ ...evento });
  return evento;
}

// Banco proprio do agente: eventos.jsonl com reescrita atomica e
// estado.json com total e hash do arquivo para conferir relendo.
// CRM continua fonte de verdade de dinheiro fora daqui. Este banco
// guarda o que foi ingerido, com origem marcada, e o relatorio
// bate com a soma dos eventos relidos.
function criarBanco({ dir } = {}) {
  const diretorio = dir || path.join(__dirname, '..', 'data');
  const arquivoEventos = path.join(diretorio, 'eventos.jsonl');
  const arquivoEstado = path.join(diretorio, 'estado.json');

  function listar(filtro = {}) {
    return lerJsonl(arquivoEventos).filter((evento) => {
      if (filtro.tipo && evento.tipo !== filtro.tipo) return false;
      if (filtro.canal && evento.canal !== filtro.canal) return false;
      if (filtro.campanha_ref && evento.campanha_ref !== filtro.campanha_ref) return false;
      if (filtro.inicio && evento.ocorrido_em < filtro.inicio) return false;
      if (filtro.fim && evento.ocorrido_em > filtro.fim) return false;
      return true;
    });
  }

  function gravar(eventos) {
    const relidos = gravarJsonlAtomico(arquivoEventos, eventos);
    gravarJsonAtomico(arquivoEstado, {
      versao: 1,
      total_eventos: relidos.length,
      hash_eventos: hashArquivo(arquivoEventos),
      atualizado_em: new Date().toISOString(),
    });
    return relidos;
  }

  function ingerirLote(brutos) {
    if (!Array.isArray(brutos)) throw new Error('lote de eventos deve ser lista');
    const normalizados = brutos.map(normalizarEvento);
    const existentes = lerJsonl(arquivoEventos);
    const porId = new Map(existentes.map((e) => [e.id, e]));
    const novos = [];
    const duplicados = [];
    for (const evento of normalizados) {
      const anterior = porId.get(evento.id);
      if (anterior) {
        if (canonico(anterior) !== canonico(evento)) {
          throw new Error(`conflito de idempotencia: id ${evento.id} ja existe com conteudo diferente`);
        }
        duplicados.push(evento.id);
        continue;
      }
      porId.set(evento.id, evento);
      novos.push(evento);
    }
    const relidos = novos.length ? gravar([...existentes, ...novos]) : existentes;
    return {
      gravados: novos.length,
      duplicados: duplicados.length,
      ids_duplicados: duplicados,
      total: relidos.length,
      eventos: novos.map((novo) => relidos.find((e) => e.id === novo.id)),
    };
  }

  function ingerir(bruto) {
    const resultado = ingerirLote([bruto]);
    const relido = listar().find((e) => e.id === bruto.id);
    return { ...resultado, evento: relido, duplicado: resultado.gravados === 0 };
  }

  function conferir() {
    const eventos = lerJsonl(arquivoEventos);
    const estado = lerJson(arquivoEstado, null);
    const hashAtual = hashArquivo(arquivoEventos);
    const ids = new Set(eventos.map((e) => e.id));
    return {
      eventos: eventos.length,
      ids_unicos: ids.size,
      sem_duplicidade: ids.size === eventos.length,
      estado_presente: Boolean(estado),
      total_bate: Boolean(estado) && estado.total_eventos === eventos.length,
      hash_bate: Boolean(estado) && estado.hash_eventos === hashAtual,
      hash_eventos: hashAtual,
    };
  }

  function relatorio(filtro = {}) {
    const eventos = listar(filtro);
    const soma = (tipo, campo) => eventos
      .filter((e) => e.tipo === tipo)
      .reduce((total, e) => total + e[campo], 0);
    const gasto = soma('gasto', 'valor_centavos');
    const vendasValor = soma('venda', 'valor_centavos');
    const cancelamentosValor = soma('cancelamento', 'valor_centavos');
    const voltou = vendasValor - cancelamentosValor;
    const leadsQualificados = soma('lead_qualificado', 'quantidade');
    const vendas = soma('venda', 'quantidade');
    const agrupar = (chaveDe) => {
      const grupos = {};
      for (const evento of eventos) {
        const chave = chaveDe(evento) || 'sem_marca';
        if (!grupos[chave]) {
          grupos[chave] = { gasto_centavos: 0, voltou_centavos: 0, leads_qualificados: 0, vendas: 0 };
        }
        if (evento.tipo === 'gasto') grupos[chave].gasto_centavos += evento.valor_centavos;
        if (evento.tipo === 'venda') {
          grupos[chave].voltou_centavos += evento.valor_centavos;
          grupos[chave].vendas += evento.quantidade;
        }
        if (evento.tipo === 'cancelamento') grupos[chave].voltou_centavos -= evento.valor_centavos;
        if (evento.tipo === 'lead_qualificado') grupos[chave].leads_qualificados += evento.quantidade;
      }
      return grupos;
    };
    return {
      filtro,
      eventos_lidos: eventos.length,
      gasto_centavos: gasto,
      cliques: soma('clique', 'quantidade'),
      conversas: soma('conversa', 'quantidade'),
      leads_qualificados: leadsQualificados,
      reservas: soma('reserva', 'quantidade'),
      reservas_valor_centavos: soma('reserva', 'valor_centavos'),
      vendas,
      vendas_valor_centavos: vendasValor,
      cancelamentos: soma('cancelamento', 'quantidade'),
      cancelamentos_valor_centavos: cancelamentosValor,
      voltou_centavos: voltou,
      saldo_centavos: voltou - gasto,
      roas: gasto > 0 ? Math.round((voltou / gasto) * 10000) / 10000 : null,
      custo_por_lead_qualificado_centavos: leadsQualificados > 0 ? Math.round(gasto / leadsQualificados) : null,
      cpa_centavos: vendas > 0 ? Math.round(gasto / vendas) : null,
      cancelamento_maior_que_venda: cancelamentosValor > vendasValor,
      por_canal: agrupar((e) => e.canal),
      por_campanha: agrupar((e) => e.campanha_ref),
      por_origem: agrupar((e) => e.origem.codigo || e.origem.utm_campaign),
      prova: conferir(),
    };
  }

  return {
    dir: diretorio,
    arquivoEventos,
    arquivoEstado,
    ingerir,
    ingerirLote,
    listar,
    relatorio,
    conferir,
  };
}

module.exports = { TIPOS_EVENTO, normalizarEvento, criarBanco };
