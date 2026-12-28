'use strict';
// Cola entre frentes: banco (item 2) -> front do dono (item 8)
// e export do destino (item 4) -> banco (item 2). Sem rede, sem gasto.
const fs = require('node:fs');
const path = require('node:path');
const { criarBanco } = require('../frente-a-contas-dados/src/banco');

const reais = (centavos) => Math.round(centavos) / 100;

function resumoDe(rel) {
  const reservasVendas = rel.reservas + rel.vendas;
  return {
    gastou: reais(rel.gasto_centavos),
    voltou: reais(rel.voltou_centavos),
    lucro: reais(rel.saldo_centavos),
    cac: rel.cpa_centavos === null ? null : reais(rel.cpa_centavos),
    cacNota: rel.cpa_centavos === null ? 'sem venda fechada ainda' : 'por venda fechada',
    conversasQualificadas: rel.leads_qualificados,
    conversasNota: `${rel.conversas} conversas no total`,
    reservasVendas,
    reservasNota: `${rel.reservas} reservas, ${rel.vendas} vendas, ${rel.cancelamentos} cancelamentos`,
  };
}

// Gera o dados.json que o front do dono le, a partir do banco relido.
// exemplo=true mantem o selo EXEMPLO na tela. So vira false com dado real.
function gerarDadosFront({ dirBanco, exemplo = true, provaReal = null, decisao = null, vigia = null, criativoQueVende = null, campanhaMorta = null } = {}) {
  if (exemplo === false && !(provaReal && provaReal.fonte && provaReal.conferido_em)) throw new Error('exemplo false exige provaReal com fonte e conferido_em, dado exemplo nao vira real por booleano');
  const banco = criarBanco({ dir: dirBanco });
  const eventos = banco.listar();
  const clientes = [...new Set(eventos.map((e) => e.cliente).filter(Boolean))];
  const resumo = { todos: resumoDe(banco.relatorio()) };
  for (const cliente of clientes) {
    const doCliente = eventos.filter((e) => e.cliente === cliente);
    // relatorio nao filtra por cliente; soma manual relida dos eventos
    const soma = (tipo) => doCliente.filter((e) => e.tipo === tipo).reduce((a, e) => a + e.valor_centavos, 0);
    const conta = (tipo) => doCliente.filter((e) => e.tipo === tipo).reduce((a, e) => a + e.quantidade, 0);
    const gasto = soma('gasto');
    const voltou = soma('venda') - soma('cancelamento');
    const vendas = conta('venda');
    resumo[cliente] = resumoDe({
      gasto_centavos: gasto, voltou_centavos: voltou, saldo_centavos: voltou - gasto,
      cpa_centavos: vendas > 0 ? Math.round(gasto / vendas) : null,
      leads_qualificados: conta('lead_qualificado'), conversas: conta('conversa'),
      reservas: conta('reserva'), vendas, cancelamentos: conta('cancelamento'),
    });
  }
  return {
    exemplo,
    geradoEm: new Date().toISOString(),
    saudacao: 'Boa noite, Thomas.',
    linhaDoDia: exemplo ? 'Dado de exemplo vindo do banco local. So o que importa.' : 'So o que importa.',
    clientes: [
      { id: 'todos', rotulo: 'Todos' },
      ...clientes.map((id) => ({ id, rotulo: id, pausada: id === 'alpha' })),
    ],
    resumo,
    decisao,
    criativoQueVende: criativoQueVende || { titulo: 'Sem criativo provado ainda', nota: 'Entra aqui quando fechar venda com origem marcada.', fotoRealUrl: null, fotoNota: 'EXEMPLO, a foto real autorizada entra aqui' },
    campanhaMorta: campanhaMorta || { titulo: 'Nenhuma campanha morta no periodo', nota: 'O motor de teste registra aqui quando matar com regra pre-registrada.' },
    vigia: vigia || { ligado: true, fogo: false, textoSemFogo: 'Vigia ligado, sem fogo. Silencio e bom sinal.', textoComFogo: 'Fogo no vigia. Veja a decisao acima.' },
  };
}

// Export JSON do destino (visita/clique WhatsApp) vira evento do banco.
// Clique no WhatsApp entra como conversa com origem marcada, nunca como venda.
function ingerirExportDestino({ dirBanco, eventosDestino, cliente = 'lara' }) {
  const banco = criarBanco({ dir: dirBanco });
  const convertidos = [];
  for (const ev of eventosDestino || []) {
    if (ev.tipo !== 'clique_whatsapp' && ev.tipo !== 'clique') continue;
    convertidos.push({
      id: `destino-${ev.id || ev.codigo || ''}-${ev.em || ev.ocorrido_em || ''}`,
      tipo: 'conversa',
      ocorrido_em: ev.em || ev.ocorrido_em || new Date().toISOString(),
      cliente,
      canal: (ev.utm && ev.utm.utm_source) || 'destino',
      origem: { codigo: ev.codigo || '', utm_source: (ev.utm && ev.utm.utm_source) || '', utm_medium: (ev.utm && ev.utm.utm_medium) || '', utm_campaign: (ev.utm && ev.utm.utm_campaign) || '' },
      metadados: { ocasiao: ev.ocasiao || '', bairro: ev.bairro || '', data_evento: ev.data || '' },
    });
  }
  if (!convertidos.length) return { ingeridos: 0, duplicados: 0 };
  return banco.ingerirLote(convertidos);
}

if (require.main === module) {
  const dirBanco = path.join(__dirname, '..', 'frente-a-contas-dados', 'data', 'exemplo');
  const dados = gerarDadosFront({ dirBanco, exemplo: true });
  const destino = path.join(__dirname, 'dados-front-exemplo.json');
  fs.writeFileSync(destino, JSON.stringify(dados, null, 2));
  console.log('gerado', destino, JSON.stringify(dados.resumo.todos));
}

module.exports = { gerarDadosFront, ingerirExportDestino, resumoDe };

// Decisao aprovada no front vira aprovacao consumivel do item 1,
// so com campos completos. Sem conta, campanha ou acao, nao inventa.
function converterDecisaoFrontParaAprovacao(registroFront, dirAprovacoes) {
  if (!registroFront || registroFront.decisao !== 'aprovado') return { convertida: false, motivo: 'decisao nao aprovada' };
  const canal = String(registroFront.canal || '').toLowerCase().includes('google') ? 'google' : String(registroFront.canal || '').toLowerCase().includes('meta') ? 'meta' : '';
  const faltando = [];
  if (!canal) faltando.push('canal meta ou google');
  if (!registroFront.acao) faltando.push('acao');
  if (!registroFront.conta_ref) faltando.push('conta_ref');
  if (!registroFront.campanha_ref) faltando.push('campanha_ref');
  if (!registroFront.publico) faltando.push('publico');
  if (!registroFront.textoExato && !registroFront.texto) faltando.push('texto exato');
  if (typeof registroFront.valor !== 'number') faltando.push('valor');
  if (faltando.length) return { convertida: false, motivo: `campos faltando: ${faltando.join(', ')}` };
  const { criarRegistroAprovacoes } = require('../frente-a-contas-dados/src/aprovacoes');
  const registro = criarRegistroAprovacoes({ dir: dirAprovacoes });
  const resultado = registro.registrar({
    aprovador: 'Thomas', decisao: 'aprovado',
    acao_detalhe: {
      acao: registroFront.acao, canal,
      conta_ref: registroFront.conta_ref, campanha_ref: registroFront.campanha_ref,
      orcamento_ref: registroFront.orcamento_ref || '',
      valor_centavos: Math.round(registroFront.valor * 100),
      publico: registroFront.publico, texto: registroFront.textoExato || registroFront.texto,
    },
  });
  return { convertida: true, aprovacao_id: resultado.aprovacao.id, expira_em: resultado.aprovacao.expira_em };
}
module.exports.converterDecisaoFrontParaAprovacao = converterDecisaoFrontParaAprovacao;
