'use strict';

const fs = require('node:fs');
const crypto = require('node:crypto');
const path = require('node:path');
const adapters = require('./adapters');
const analise = require('./analise');
const operacao = require('./operacao');
const { contemSegredo, redigirSegredos, EXCECOES_PROVADAS, CONSTANTES_LIBERADORAS_REGISTRADAS } = require('./utils');
const { medirFalsoPositivo } = require('./falso-positivo');
const { varrerConjuntos } = require('./registro-conjuntos');

const CAMINHO_CEREBRO = path.join(process.env.HOME || '', 'workspace/custom-skills/gestor-trafego-cerebro/SKILL.md');
const CAMINHO_RELATORIOS_EXISTENTE = path.join(process.env.HOME || '', 'workspace/gestor-cliente/operacao-viva/modules/trafego-relatorios.js');

function integracaoExistente() {
  const cerebroExiste = fs.existsSync(CAMINHO_CEREBRO);
  const cerebroTexto = cerebroExiste ? fs.readFileSync(CAMINHO_CEREBRO, 'utf8') : '';
  let modulo = null;
  let erroModulo = null;
  try {
    if (fs.existsSync(CAMINHO_RELATORIOS_EXISTENTE)) modulo = require(CAMINHO_RELATORIOS_EXISTENTE);
  } catch (erro) { erroModulo = redigirSegredos(erro.message); }
  return {
    cerebro: {
      caminho: CAMINHO_CEREBRO,
      existe: cerebroExiste,
      hash_sha256: cerebroExiste ? crypto.createHash('sha256').update(cerebroTexto).digest('hex') : null,
      titulos: cerebroTexto.split('\n').filter((l) => l.startsWith('#')).slice(0, 12),
      referencias: cerebroExiste && fs.existsSync(path.join(path.dirname(CAMINHO_CEREBRO), 'references')) ? fs.readdirSync(path.join(path.dirname(CAMINHO_CEREBRO), 'references')).filter((n) => n.endsWith('.md')).sort().map((nome) => { try { const texto = fs.readFileSync(path.join(path.dirname(CAMINHO_CEREBRO), 'references', nome), 'utf8'); return { nome, bytes: Buffer.byteLength(texto), hash_sha256: crypto.createHash('sha256').update(texto).digest('hex'), titulos: texto.split('\n').filter((l) => l.startsWith('#')).slice(0, 3) }; } catch (erro) { return { nome, bytes: 0, hash_sha256: null, titulos: [], erro: redigirSegredos(erro.message) }; } }) : [],
      cobertura_cerebro: 'SKILL e referencias lidos e hasheados, aplicacao de julgamento fica com agente',
      regras_aplicadas: cerebroTexto.split('\n').filter((l) => /Nunca gastar|Auto-crescimento nao e auto-aprovacao|Ciclo sem dono/.test(l)).map((l) => l.replace(/^- /, '')),
      uso: 'regras, playbooks, limites, ciclos e julgamento do agente',
    },
    modulo_relatorios: {
      caminho: CAMINHO_RELATORIOS_EXISTENTE,
      existe: fs.existsSync(CAMINHO_RELATORIOS_EXISTENTE),
      carregado: Boolean(modulo),
      exportacoes: modulo ? Object.keys(modulo).sort() : [],
      helpers: modulo && modulo.helpers ? Object.keys(modulo.helpers).sort() : [],
      erro: erroModulo,
      uso: 'modulo existente importado somente para leitura de contrato, sem alterar conta, banco ou rota dele',
    },
  };
}

async function executarRonda(entradaBruta = {}) {
  const entrada = entradaBruta && typeof entradaBruta === 'object' && !Array.isArray(entradaBruta) ? entradaBruta : {};
  const coleta = await adapters.coletarTodas(entrada.fontes && typeof entrada.fontes === 'object' ? entrada.fontes : {});
  const metricas = Array.isArray(entrada.metricas) ? entrada.metricas : coleta.metricas;
  const segredoMetricas = contemSegredo(entrada) || contemSegredo(metricas);
  if (segredoMetricas) throw new Error(`campo de segredo recusado: ${segredoMetricas}`);
  const gasto = analise.vigiaGasto(metricas, (entrada.config_gasto && typeof entrada.config_gasto === 'object' ? entrada.config_gasto : {}), entrada.agora);
  const tracking = analise.vigiaTracking(entrada.eventos_tracking || [], { ...((entrada.config_tracking && typeof entrada.config_tracking === 'object' ? entrada.config_tracking : {})), gasto_centavos: gasto.resumo.gasto_centavos }, entrada.agora);
  const leads = analise.classificarLeads(entrada.leads || []);
  const economia = analise.calculadoraEconomia((entrada.economia && typeof entrada.economia === 'object' ? entrada.economia : {}));
  const decisao = analise.regraMatarManterEscalar(metricas, (entrada.config_decisao && typeof entrada.config_decisao === 'object' ? entrada.config_decisao : {}));
  const fadiga = analise.detectorFadigaCriativo(metricas, (entrada.config_fadiga && typeof entrada.config_fadiga === 'object' ? entrada.config_fadiga : {}));
  const pagina = analise.detectorPaginaFraca(metricas, (entrada.config_pagina && typeof entrada.config_pagina === 'object' ? entrada.config_pagina : {}));
  const relatorios = operacao.relatorios(metricas, (entrada.contexto_relatorio && typeof entrada.contexto_relatorio === 'object' ? entrada.contexto_relatorio : {}));
  const eventosWake = [
    ...gasto.alertas.map((a) => ({ id: a.id, tipo: a.severidade === 'fogo' ? 'risco' : 'erro', severidade: a.severidade, titulo: a.titulo, detalhe: a.detalhe })),
    ...tracking.alertas.map((a) => ({ id: a.id, tipo: 'erro', severidade: a.severidade, titulo: a.titulo, detalhe: a.detalhe })),
    ...leads.classificados.filter((l) => l.classe === 'quente').map((l) => ({ id: `wake_${l.id}`, tipo: 'cliente_quente', titulo: 'Lead quente', detalhe: `score ${l.score}` })),
    ...(decisao.exige_aprovacao ? [{ id: `wake_decisao_${decisao.decisao}`, tipo: 'decisao', titulo: `Decisao sugerida: ${decisao.decisao}`, detalhe: decisao.motivo, exige_decisao: true }] : []),
  ];
  const wake = operacao.avaliarWake(eventosWake, (entrada.config_wake && typeof entrada.config_wake === 'object' ? entrada.config_wake : {}), (entrada.estado_wake && typeof entrada.estado_wake === 'object' ? entrada.estado_wake : {}));
  let conferenciaModuloExistente = null;
  const crmConfirmadoEntrada = ((entrada.config_decisao && typeof entrada.config_decisao === 'object' ? entrada.config_decisao : {})).crm_confirmado === true;
  try {
    const modulo = require(CAMINHO_RELATORIOS_EXISTENTE);
    const bruta = modulo.helpers.sugerirDecisao({
      gasto_centavos: gasto.resumo.gasto_centavos,
      cpa_alvo_centavos: ((entrada.config_decisao && typeof entrada.config_decisao === 'object' ? entrada.config_decisao : {})).cpa_alvo_centavos,
      conversas_qualificadas: gasto.resumo.conversas_qualificadas,
      vendas: gasto.resumo.vendas,
      crm_confirmado: crmConfirmadoEntrada,
    });
    // O modulo existente infere CRM de venda. Venda declarada nao e CRM
    // confirmado: sem confirmacao explicita na entrada, a inferencia e
    // descartada e escalar volta para manter, que e a faixa que os numeros
    // sustentam sem CRM.
    const crmInferidoDescartado = Boolean(bruta && bruta.crm_confirmado && !crmConfirmadoEntrada);
    conferenciaModuloExistente = { ...bruta };
    if (crmInferidoDescartado) {
      conferenciaModuloExistente.crm_confirmado = false;
      conferenciaModuloExistente.crm_inferido_descartado = true;
      if (conferenciaModuloExistente.sugestao === 'escalar') {
        conferenciaModuloExistente.sugestao = 'manter';
        conferenciaModuloExistente.decisao_sugerida = 'manter';
        conferenciaModuloExistente.ajuste_percentual = null;
        conferenciaModuloExistente.regra = `${conferenciaModuloExistente.regra || 'escalar'}_sem_crm_confirmado`;
        conferenciaModuloExistente.motivo = `${conferenciaModuloExistente.motivo || ''} CRM nao confirmado na entrada, venda declarada nao confirma CRM, sugestao reduzida para manter aguardando Thomas.`.trim();
      }
    }
  } catch (erro) {
    conferenciaModuloExistente = { sugestao: null, decisao_sugerida: null, regra: null, erro: redigirSegredos(erro.message) };
  }
  const sugestaoModulo = conferenciaModuloExistente && conferenciaModuloExistente.sugestao
    ? conferenciaModuloExistente.sugestao
    : null;
  const moduloIndisponivel = Boolean(!conferenciaModuloExistente || conferenciaModuloExistente.erro);
  const problemasRepetidos = operacao.detectarProblemaRepetido(entrada.historico_problemas || [], (entrada.config_autocriacao && typeof entrada.config_autocriacao === 'object' ? entrada.config_autocriacao : {}));
  return {
    integracao: integracaoExistente(),
    coleta,
    metricas,
    gasto,
    tracking,
    leads,
    economia,
    decisao,
    fadiga,
    pagina,
    relatorios,
    wake,
    problemas_repetidos: problemasRepetidos,
    conferencia_modulo_existente: conferenciaModuloExistente,
    pendencias_integracao: [!integracaoExistente().cerebro.existe ? { dono: 'Kael', motivo: 'cerebro ausente' } : null, !integracaoExistente().modulo_relatorios.carregado ? { dono: 'Kael', motivo: 'modulo existente ausente ou quebrado' } : null].filter(Boolean),
    crm_inferido_contra_entrada: false,
    reconciliacao_decisao: {
      decisao_por_campanha: decisao.decisao,
      sugestao_modulo_existente: sugestaoModulo,
      regra_modulo_existente: conferenciaModuloExistente ? (conferenciaModuloExistente.regra || null) : null,
      estado: moduloIndisponivel ? 'modulo_indisponivel' : (sugestaoModulo ? 'com_sugestao' : 'sem_sugestao'),
      divergente: sugestaoModulo ? sugestaoModulo !== decisao.decisao : null,
      modulo_indisponivel: moduloIndisponivel,
      crm_confirmado_entrada: crmConfirmadoEntrada,
      crm_inferido_descartado: Boolean(conferenciaModuloExistente && conferenciaModuloExistente.crm_inferido_descartado),
      regra: 'pior sinal por campanha manda, conferencia agregada nao mascara campanha ruim, sugestao nula nao e divergencia e venda nao confirma CRM',
    },
    limites: {
      gastou: false,
      publicou_campanha: false,
      enviou_mensagem_externa: false,
      apagou: false,
      fechou_negocio: false,
      alterou_conta_real: false,
    },
  };
}

module.exports = { ...adapters, ...analise, ...operacao, integracaoExistente, executarRonda, EXCECOES_PROVADAS, CONSTANTES_LIBERADORAS_REGISTRADAS, medirFalsoPositivo, varrerConjuntos };
