'use strict';

const path = require('node:path');
const {
  hashDe,
  textoObrigatorio,
  centavosInteiros,
  contagem,
  recusarSegredoOuPii,
  gravarJsonAtomico,
  lerJson,
} = require('./util');

// Motor de teste com regra pre-registrada. Hipotese, verba, corte e
// escala nascem antes do gasto e ficam amarrados por hash. Mudar a
// regra depois do numero chegar e recusado, teste novo se registra.
// Diferenca grossa e a banda morta em volta do alvo: so mata bem
// acima do corte e so escala bem abaixo do alvo, meio mantem.
// Decisao nunca executa sozinha. Matar e escalar exigem aprovacao.

function numeroPositivo(valor, campo, { obrigatorio = false } = {}) {
  if (valor === undefined || valor === null) {
    if (obrigatorio) throw new Error(`${campo} obrigatorio`);
    return null;
  }
  if (typeof valor !== 'number' || !Number.isFinite(valor) || valor <= 0) {
    throw new Error(`${campo} deve ser numero maior que zero`);
  }
  return valor;
}

function normalizarTeste(bruto) {
  if (!bruto || typeof bruto !== 'object' || Array.isArray(bruto)) {
    throw new Error('teste invalido: objeto obrigatorio');
  }
  recusarSegredoOuPii(bruto);
  const corte = bruto.corte || {};
  const escala = bruto.escala || {};
  const teste = {
    id: textoObrigatorio(bruto.id, 'id do teste'),
    hipotese: textoObrigatorio(bruto.hipotese, 'hipotese'),
    variavel_unica: textoObrigatorio(bruto.variavel_unica, 'variavel_unica'),
    canal: textoObrigatorio(bruto.canal, 'canal'),
    campanha_ref: textoObrigatorio(bruto.campanha_ref, 'campanha_ref'),
    verba_total_centavos: centavosInteiros(bruto.verba_total_centavos, 'verba_total_centavos', { minimo: 1 }),
    diferenca_grossa_percentual: bruto.diferenca_grossa_percentual === undefined
      ? 50
      : numeroPositivo(bruto.diferenca_grossa_percentual, 'diferenca_grossa_percentual'),
    janela_horas_minimas: bruto.janela_horas_minimas === undefined
      ? 0
      : contagem(bruto.janela_horas_minimas, 'janela_horas_minimas'),
    corte: {
      gasto_minimo_centavos: centavosInteiros(corte.gasto_minimo_centavos, 'corte.gasto_minimo_centavos', { minimo: 1 }),
      cpa_maximo_centavos: corte.cpa_maximo_centavos === undefined || corte.cpa_maximo_centavos === null
        ? null
        : centavosInteiros(corte.cpa_maximo_centavos, 'corte.cpa_maximo_centavos', { minimo: 1 }),
      cpl_maximo_centavos: corte.cpl_maximo_centavos === undefined || corte.cpl_maximo_centavos === null
        ? null
        : centavosInteiros(corte.cpl_maximo_centavos, 'corte.cpl_maximo_centavos', { minimo: 1 }),
    },
    escala: {
      gasto_minimo_centavos: centavosInteiros(escala.gasto_minimo_centavos, 'escala.gasto_minimo_centavos', { minimo: 1 }),
      conversoes_minimas: contagem(escala.conversoes_minimas, 'escala.conversoes_minimas'),
      cpa_maximo_centavos: escala.cpa_maximo_centavos === undefined || escala.cpa_maximo_centavos === null
        ? null
        : centavosInteiros(escala.cpa_maximo_centavos, 'escala.cpa_maximo_centavos', { minimo: 1 }),
      roas_minimo: numeroPositivo(escala.roas_minimo, 'escala.roas_minimo'),
      percentual_aumento: escala.percentual_aumento === undefined
        ? 20
        : numeroPositivo(escala.percentual_aumento, 'escala.percentual_aumento'),
    },
  };
  if (teste.diferenca_grossa_percentual >= 100) {
    throw new Error('diferenca_grossa_percentual deve ser menor que 100');
  }
  if (!teste.corte.cpa_maximo_centavos && !teste.corte.cpl_maximo_centavos) {
    throw new Error('corte precisa de cpa_maximo_centavos ou cpl_maximo_centavos pre-registrado');
  }
  if (!teste.escala.cpa_maximo_centavos && !teste.escala.roas_minimo) {
    throw new Error('escala precisa de cpa_maximo_centavos ou roas_minimo pre-registrado');
  }
  if (teste.escala.conversoes_minimas < 1) {
    throw new Error('escala.conversoes_minimas deve ser pelo menos 1, escala sem conversao nao existe');
  }
  if (teste.corte.gasto_minimo_centavos > teste.verba_total_centavos) {
    throw new Error('corte.gasto_minimo_centavos maior que a verba total, teste nunca cortaria');
  }
  teste.hash = hashDe({ ...teste });
  return teste;
}

function normalizarMetricas(bruto = {}) {
  recusarSegredoOuPii(bruto);
  return {
    gasto_centavos: bruto.gasto_centavos === undefined ? 0 : centavosInteiros(bruto.gasto_centavos, 'gasto_centavos'),
    impressoes: contagem(bruto.impressoes, 'impressoes'),
    cliques: contagem(bruto.cliques, 'cliques'),
    conversas: contagem(bruto.conversas, 'conversas'),
    leads_qualificados: contagem(bruto.leads_qualificados, 'leads_qualificados'),
    vendas: contagem(bruto.vendas, 'vendas'),
    receita_centavos: bruto.receita_centavos === undefined ? 0 : centavosInteiros(bruto.receita_centavos, 'receita_centavos'),
    horas_rodadas: bruto.horas_rodadas === undefined ? 0 : contagem(bruto.horas_rodadas, 'horas_rodadas'),
  };
}

function avaliarTeste(testeBruto, metricasBrutas) {
  const teste = normalizarTeste(testeBruto);
  if (testeBruto.hash !== undefined && testeBruto.hash !== teste.hash) {
    throw new Error('regra do teste adulterada: hash nao bate com o pre-registro');
  }
  const m = normalizarMetricas(metricasBrutas);
  const banda = teste.diferenca_grossa_percentual / 100;
  const cpa = m.vendas > 0 ? m.gasto_centavos / m.vendas : null;
  const cpl = m.leads_qualificados > 0 ? m.gasto_centavos / m.leads_qualificados : null;
  const roas = m.gasto_centavos > 0 ? m.receita_centavos / m.gasto_centavos : null;
  const numeros = {
    gasto_centavos: m.gasto_centavos,
    verba_total_centavos: teste.verba_total_centavos,
    cpa_centavos: cpa === null ? null : Math.round(cpa),
    cpl_centavos: cpl === null ? null : Math.round(cpl),
    roas: roas === null ? null : Math.round(roas * 10000) / 10000,
    leads_qualificados: m.leads_qualificados,
    vendas: m.vendas,
    limiar_matar_cpa_centavos: teste.corte.cpa_maximo_centavos
      ? Math.round(teste.corte.cpa_maximo_centavos * (1 + banda)) : null,
    limiar_escalar_cpa_centavos: teste.escala.cpa_maximo_centavos
      ? Math.round(teste.escala.cpa_maximo_centavos * (1 - banda)) : null,
  };
  const resultado = (decisao, motivo) => ({
    teste_id: teste.id,
    teste_hash: teste.hash,
    decisao,
    motivo,
    numeros,
    exige_aprovacao: decisao !== 'manter',
    acao_automatica: false,
    percentual_aumento_sugerido: decisao === 'escalar' ? teste.escala.percentual_aumento : null,
  });

  const podeEscalar = m.gasto_centavos >= teste.escala.gasto_minimo_centavos
    && m.vendas >= teste.escala.conversoes_minimas
    && m.horas_rodadas >= teste.janela_horas_minimas
    && (!teste.escala.cpa_maximo_centavos
      || (cpa !== null && cpa <= teste.escala.cpa_maximo_centavos * (1 - banda)))
    && (!teste.escala.roas_minimo
      || (roas !== null && roas >= teste.escala.roas_minimo * (1 + banda)));
  if (podeEscalar) {
    return resultado('escalar', 'conversao provada com diferenca grossa a favor, dentro da regra pre-registrada');
  }

  if (m.gasto_centavos >= teste.verba_total_centavos) {
    return resultado('matar', 'verba total do teste esgotada sem atingir a regra de escala');
  }

  if (m.gasto_centavos < teste.corte.gasto_minimo_centavos) {
    return resultado('manter', 'gasto abaixo do minimo de corte pre-registrado, dado insuficiente');
  }
  if (m.horas_rodadas < teste.janela_horas_minimas) {
    return resultado('manter', 'janela minima do teste ainda nao fechou');
  }
  if (m.leads_qualificados === 0 && m.vendas === 0) {
    return resultado('matar', 'gasto minimo de corte atingido sem lead qualificado nem venda');
  }
  if (teste.corte.cpa_maximo_centavos && cpa !== null
    && cpa >= teste.corte.cpa_maximo_centavos * (1 + banda)) {
    return resultado('matar', 'CPA acima do corte com diferenca grossa contra');
  }
  if (teste.corte.cpl_maximo_centavos && cpl !== null
    && cpl >= teste.corte.cpl_maximo_centavos * (1 + banda)) {
    return resultado('matar', 'custo por lead qualificado acima do corte com diferenca grossa contra');
  }
  return resultado('manter', 'dentro da banda grossa, sem sinal forte para matar nem escalar');
}

function simular(testeBruto, cenarios) {
  if (!Array.isArray(cenarios)) throw new Error('cenarios deve ser lista');
  return cenarios.map((cenario) => ({
    nome: cenario.nome || 'cenario',
    ...avaliarTeste(testeBruto, cenario.metricas || cenario),
  }));
}

// Registro previo em testes.json atomico. Mesmo id com regra
// diferente e conflito, nunca sobrescreve a regra combinada.
function criarMotorTeste({ dir } = {}) {
  const diretorio = dir || path.join(__dirname, '..', 'data');
  const arquivo = path.join(diretorio, 'testes.json');

  function listar() {
    const dados = lerJson(arquivo, { versao: 1, testes: [] });
    if (!dados || !Array.isArray(dados.testes)) throw new Error('testes.json em forma invalida');
    return dados.testes;
  }

  function registrar(bruto) {
    const teste = normalizarTeste(bruto);
    const testes = listar();
    const existente = testes.find((t) => t.id === teste.id);
    if (existente) {
      if (existente.hash !== teste.hash) {
        throw new Error(`teste ${teste.id} ja pre-registrado com regra diferente, registre id novo`);
      }
      return { teste: existente, duplicado: true };
    }
    testes.push(teste);
    const relidos = gravarJsonAtomico(arquivo, { versao: 1, testes }).testes;
    return { teste: relidos.find((t) => t.id === teste.id), duplicado: false };
  }

  function avaliar(id, metricas) {
    const teste = listar().find((t) => t.id === id);
    if (!teste) throw new Error(`teste nao pre-registrado: ${id}`);
    return avaliarTeste(teste, metricas);
  }

  return { arquivo, listar, registrar, avaliar, simular };
}

module.exports = { normalizarTeste, avaliarTeste, simular, criarMotorTeste };
