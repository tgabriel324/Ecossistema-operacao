'use strict';

const path = require('node:path');
const {
  hashDe,
  recusarSegredoOuPii,
  gravarJsonlAtomico,
  lerJsonl,
  gravarJsonAtomico,
} = require('./util');

// Vigia barato, script sem IA. So fogo acorda. Sem fogo, silencio.
// Fora da janela de horario o alerta grava e fica retido, acordar
// espera a janela, salvo configuracao expressa em contrario.

const CONFIG_PADRAO = {
  gasto_sem_sinal_centavos: 15000,
  queda_percentual: 50,
  impressoes_minimas_queda: 1000,
  lead_quente_minutos: 5,
  verba_percentual_alerta: 90,
  gasto_ultima_hora_centavos: 10000,
  janela: { inicio: '08:00', fim: '21:00' },
  acordar_fogo_fora_janela: false,
};

function normalizarConfig(bruta = {}) {
  const config = { ...CONFIG_PADRAO, ...(bruta || {}) };
  config.janela = { ...CONFIG_PADRAO.janela, ...((bruta && bruta.janela) || {}) };
  for (const campo of ['gasto_sem_sinal_centavos', 'gasto_ultima_hora_centavos']) {
    if (!Number.isInteger(config[campo]) || config[campo] < 0) {
      throw new Error(`config.${campo} deve ser inteiro de centavos maior ou igual a zero`);
    }
  }
  for (const campo of ['queda_percentual', 'verba_percentual_alerta']) {
    if (typeof config[campo] !== 'number' || config[campo] <= 0 || config[campo] > 100) {
      throw new Error(`config.${campo} deve ser percentual entre 0 e 100`);
    }
  }
  if (typeof config.lead_quente_minutos !== 'number' || config.lead_quente_minutos < 0) {
    throw new Error('config.lead_quente_minutos invalido');
  }
  for (const campo of ['inicio', 'fim']) {
    if (!/^\d{2}:\d{2}$/.test(config.janela[campo])) {
      throw new Error(`config.janela.${campo} deve ser HH:MM`);
    }
  }
  return config;
}

function minutosDoDia(hora) {
  const [h, m] = hora.split(':').map(Number);
  return h * 60 + m;
}

function dentroDaJanela(config, agora, horaLocal) {
  let minutos;
  if (typeof horaLocal === 'string' && /^\d{2}:\d{2}$/.test(horaLocal)) {
    minutos = minutosDoDia(horaLocal);
  } else {
    const data = new Date(agora);
    minutos = data.getHours() * 60 + data.getMinutes();
  }
  const inicio = minutosDoDia(config.janela.inicio);
  const fim = minutosDoDia(config.janela.fim);
  if (inicio <= fim) return minutos >= inicio && minutos < fim;
  return minutos >= inicio || minutos < fim;
}

function alerta(tipo, severidade, referencia, detalhe, contexto, agora) {
  const dia = new Date(agora).toISOString().slice(0, 10);
  return {
    id: `alerta_${hashDe([tipo, referencia, dia]).slice(0, 24)}`,
    tipo,
    severidade,
    referencia,
    detalhe,
    contexto,
    criado_em: new Date(agora).toISOString(),
    status: 'aberto',
  };
}

function avaliarVigia(entrada = {}, configBruta = {}, agora = new Date()) {
  recusarSegredoOuPii(entrada);
  const config = normalizarConfig(configBruta);
  const campanhas = Array.isArray(entrada.campanhas) ? entrada.campanhas : [];
  const anuncios = Array.isArray(entrada.anuncios) ? entrada.anuncios : [];
  const leads = Array.isArray(entrada.leads) ? entrada.leads : [];
  const alertas = [];

  for (const campanha of campanhas) {
    const ref = String(campanha.campanha_ref || campanha.nome || 'sem_ref');
    const gasto = Number(campanha.gasto_centavos || 0);
    const sinal = Number(campanha.conversas || 0)
      + Number(campanha.leads_qualificados || 0)
      + Number(campanha.vendas || 0);
    const status = String(campanha.status || '').toLowerCase();
    if (['reprovado', 'reprovada', 'disapproved', 'rejected', 'with_issues'].includes(status)) {
      alertas.push(alerta('reprovado', 'fogo', ref,
        `Campanha ${ref} com status ${status}.`, { canal: campanha.canal || '', status }, agora));
    }
    if (gasto >= config.gasto_sem_sinal_centavos && sinal === 0) {
      alertas.push(alerta('gasto_sem_sinal', 'fogo', ref,
        `Campanha ${ref} gastou ${gasto} centavos sem conversa, lead qualificado ou venda.`,
        { canal: campanha.canal || '', gasto_centavos: gasto }, agora));
    }
    const orcamento = Number(campanha.orcamento_diario_centavos || 0);
    const sinalForte = Number(campanha.leads_qualificados || 0) + Number(campanha.vendas || 0);
    const comeuVerba = orcamento > 0
      && gasto >= (orcamento * config.verba_percentual_alerta) / 100
      && sinalForte === 0;
    const ritmoAlto = Number(campanha.gasto_ultima_hora_centavos || 0) >= config.gasto_ultima_hora_centavos
      && sinal === 0;
    if (comeuVerba || ritmoAlto) {
      alertas.push(alerta('campanha_comendo_verba', 'fogo', ref,
        `Campanha ${ref} comendo verba: gasto ${gasto} centavos, orcamento diario ${orcamento} centavos, sem sinal forte.`,
        { canal: campanha.canal || '', gasto_centavos: gasto, orcamento_diario_centavos: orcamento }, agora));
    }
    const ctrAtual = campanha.ctr_atual_percentual;
    const ctrAnterior = campanha.ctr_anterior_percentual;
    if (typeof ctrAtual === 'number' && typeof ctrAnterior === 'number' && ctrAnterior > 0
      && Number(campanha.impressoes || 0) >= config.impressoes_minimas_queda
      && ctrAtual <= ctrAnterior * (1 - config.queda_percentual / 100)) {
      alertas.push(alerta('queda', 'atencao', ref,
        `Campanha ${ref} com CTR caindo de ${ctrAnterior} para ${ctrAtual} por cento.`,
        { canal: campanha.canal || '', ctr_atual_percentual: ctrAtual, ctr_anterior_percentual: ctrAnterior }, agora));
    }
  }

  for (const anuncio of anuncios) {
    const ref = String(anuncio.anuncio_ref || anuncio.nome || 'sem_ref');
    const status = String(anuncio.status || '').toLowerCase();
    if (['reprovado', 'reprovada', 'disapproved', 'rejected', 'with_issues'].includes(status)) {
      alertas.push(alerta('reprovado', 'fogo', ref,
        `Anuncio ${ref} com status ${status}.`, { canal: anuncio.canal || '', status }, agora));
    }
  }

  const agoraMs = new Date(agora).getTime();
  for (const lead of leads) {
    if (lead.quente !== true || lead.resposta_em) continue;
    const desde = lead.ultima_mensagem_em || lead.criado_em;
    if (!desde || Number.isNaN(Date.parse(desde))) continue;
    const minutos = (agoraMs - Date.parse(desde)) / 60000;
    if (minutos > config.lead_quente_minutos) {
      const ref = String(lead.lead_ref || 'sem_ref');
      alertas.push(alerta('lead_quente_sem_resposta', 'fogo', ref,
        `Lead quente ${ref} sem resposta ha ${Math.floor(minutos)} minutos.`,
        { lead_ref: ref, minutos_sem_resposta: Math.floor(minutos), canal: lead.canal || '' }, agora));
    }
  }

  const dentro = dentroDaJanela(config, agora, entrada.hora_local);
  const paraAcordar = alertas.filter((a) => dentro
    || (config.acordar_fogo_fora_janela && a.severidade === 'fogo'));
  return {
    dentro_janela: dentro,
    janela: config.janela,
    alertas,
    alertas_para_acordar: paraAcordar,
    retidos_fora_janela: alertas.filter((a) => !paraAcordar.includes(a)),
    silencio: paraAcordar.length === 0,
  };
}

// Vigia persistente: alerta gravado e relido em alertas.jsonl com
// escrita atomica. Mesmo fogo no mesmo dia nao acorda duas vezes.
function criarVigia({ dir, config } = {}) {
  const diretorio = dir || path.join(__dirname, '..', 'data');
  const arquivoAlertas = path.join(diretorio, 'alertas.jsonl');
  const arquivoEstado = path.join(diretorio, 'vigia-estado.json');
  const configNormalizada = normalizarConfig(config);

  function listarAlertas() {
    return lerJsonl(arquivoAlertas);
  }

  function verificar(entrada = {}, agora = new Date()) {
    const avaliacao = avaliarVigia(entrada, configNormalizada, agora);
    const existentes = listarAlertas();
    const idsExistentes = new Set(existentes.map((a) => a.id));
    const novos = avaliacao.alertas.filter((a) => !idsExistentes.has(a.id));
    const relidos = novos.length
      ? gravarJsonlAtomico(arquivoAlertas, [...existentes, ...novos])
      : existentes;
    gravarJsonAtomico(arquivoEstado, {
      versao: 1,
      ultima_verificacao: new Date(agora).toISOString(),
      dentro_janela: avaliacao.dentro_janela,
      total_alertas: relidos.length,
      silencio: novos.length === 0 || avaliacao.silencio,
    });
    const novosParaAcordar = avaliacao.alertas_para_acordar
      .filter((a) => novos.some((n) => n.id === a.id));
    return {
      ...avaliacao,
      novos,
      novos_para_acordar: novosParaAcordar,
      silencio: novosParaAcordar.length === 0,
      alertas_relidos: relidos,
      total_alertas: relidos.length,
    };
  }

  return { arquivoAlertas, arquivoEstado, config: configNormalizada, verificar, listarAlertas };
}

module.exports = { CONFIG_PADRAO, normalizarConfig, avaliarVigia, criarVigia };
