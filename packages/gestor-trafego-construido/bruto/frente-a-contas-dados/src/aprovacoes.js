'use strict';

const path = require('node:path');
const {
  hashDe,
  textoObrigatorio,
  centavosInteiros,
  recusarSegredoOuPii,
  gravarJsonAtomico,
  lerJson,
} = require('./util');

const ACOES_COM_APROVACAO = ['publicar', 'pausar', 'escalar', 'matar'];
const CANAIS = ['meta', 'google'];

// Acao canonica: e isto, e so isto, que a aprovacao assina por hash.
// Valor, canal, publico e texto exatos entram no hash. Mudou um
// caractere, a aprovacao nao vale para a acao nova.
function normalizarAcao(acaoBruta) {
  if (!acaoBruta || typeof acaoBruta !== 'object' || Array.isArray(acaoBruta)) {
    throw new Error('acao invalida: objeto obrigatorio');
  }
  recusarSegredoOuPii(acaoBruta);
  const acao = textoObrigatorio(acaoBruta.acao, 'acao');
  if (!ACOES_COM_APROVACAO.includes(acao)) {
    throw new Error(`acao sem rota de aprovacao: ${acao}`);
  }
  const canal = textoObrigatorio(acaoBruta.canal, 'canal');
  if (!CANAIS.includes(canal)) throw new Error(`canal invalido: ${canal}`);
  return {
    acao,
    canal,
    conta_ref: textoObrigatorio(acaoBruta.conta_ref, 'conta_ref'),
    campanha_ref: textoObrigatorio(acaoBruta.campanha_ref, 'campanha_ref'),
    orcamento_ref: typeof acaoBruta.orcamento_ref === 'string' ? acaoBruta.orcamento_ref : '',
    valor_centavos: centavosInteiros(acaoBruta.valor_centavos, 'valor_centavos'),
    publico: textoObrigatorio(acaoBruta.publico, 'publico'),
    texto: textoObrigatorio(acaoBruta.texto, 'texto'),
  };
}

function hashAcao(acaoBruta) {
  return hashDe(normalizarAcao(acaoBruta));
}

// Registro de aprovacoes em JSON com escrita atomica. O hash amarra
// a aprovacao aos campos exatos, mas nao prova identidade de quem
// gravou o arquivo. Identidade forte, assinatura ou cofre que so
// Thomas abre, e decisao externa registrada no README.
function criarRegistroAprovacoes({ dir, arquivo } = {}) {
  const caminho = arquivo || path.join(dir || path.join(__dirname, '..', 'data'), 'aprovacoes.json');

  function listar() {
    const dados = lerJson(caminho, { versao: 1, aprovacoes: [] });
    if (!dados || !Array.isArray(dados.aprovacoes)) {
      throw new Error('aprovacoes.json em forma invalida');
    }
    return dados.aprovacoes;
  }

  function salvar(aprovacoes) {
    return gravarJsonAtomico(caminho, { versao: 1, aprovacoes }).aprovacoes;
  }

  function registrar(entrada, agora = new Date()) {
    if (!entrada || typeof entrada !== 'object' || Array.isArray(entrada)) {
      throw new Error('aprovacao invalida: objeto obrigatorio');
    }
    recusarSegredoOuPii(entrada);
    if (entrada.aprovador !== 'Thomas') {
      throw new Error('aprovacao sensivel exige aprovador Thomas');
    }
    if (entrada.decisao !== undefined && entrada.decisao !== 'aprovado') {
      throw new Error('so decisao aprovado entra no registro de execucao');
    }
    const acao = normalizarAcao(entrada.acao_detalhe || entrada);
    const hash = hashDe(acao);
    if (entrada.hash !== undefined && entrada.hash !== hash) {
      throw new Error('hash da aprovacao nao bate com valor, canal, publico e texto exatos');
    }
    let expiraEm = new Date(new Date(agora).getTime() + 24*60*60*1000).toISOString();
    if (entrada.expira_em !== undefined && entrada.expira_em !== null) {
      if (Number.isNaN(Date.parse(entrada.expira_em))) throw new Error('expira_em invalido');
      expiraEm = new Date(entrada.expira_em).toISOString();
    }
    const aprovacoes = listar();
    const id = `apr_${hash.slice(0, 24)}_${new Date(agora).getTime().toString(36)}`;
    const existente = aprovacoes.find((a) => a.id === id && !a.consumida_em);
    if (existente) return { aprovacao: existente, duplicado: true };
    const registro = {
      id,
      aprovador: 'Thomas',
      decisao: 'aprovado',
      acao_detalhe: acao,
      hash,
      criado_em: new Date(agora).toISOString(),
      expira_em: expiraEm,
      consumida_em: null,
    };
    aprovacoes.push(registro);
    const relidas = salvar(aprovacoes);
    return { aprovacao: relidas.find((a) => a.id === id), duplicado: false };
  }

  function validar(aprovacao, acaoBruta, agora = new Date()) {
    if (!aprovacao) throw new Error('aprovacao registrada obrigatoria, trava dura');
    if (aprovacao.aprovador !== 'Thomas') throw new Error('aprovador nao e Thomas');
    if (aprovacao.decisao !== 'aprovado') throw new Error('decisao nao e aprovado');
    if (aprovacao.consumida_em) throw new Error('aprovacao ja consumida, replay recusado');
    if (aprovacao.expira_em && Date.parse(aprovacao.expira_em) <= new Date(agora).getTime()) {
      throw new Error('aprovacao expirada');
    }
    const acao = normalizarAcao(acaoBruta);
    const hashEsperado = hashDe(acao);
    if (aprovacao.hash !== hashEsperado || hashDe(aprovacao.acao_detalhe) !== hashEsperado) {
      throw new Error('aprovacao nao cobre esta acao exata: valor, canal, publico, texto ou alvo divergem');
    }
    return acao;
  }

  // Consome antes da chamada externa. Se a chamada falhar, a
  // aprovacao queima e Thomas aprova de novo. Falha fechada, nunca
  // replay silencioso.
  function consumir(id, acaoBruta, agora = new Date()) {
    if (typeof id !== 'string' || id.trim() === '') {
      throw new Error('aprovacao_id obrigatorio, trava dura');
    }
    const aprovacoes = listar();
    const aprovacao = aprovacoes.find((a) => a.id === id);
    if (!aprovacao) throw new Error('aprovacao nao encontrada no registro');
    const acao = validar(aprovacao, acaoBruta, agora);
    aprovacao.consumida_em = new Date(agora).toISOString();
    const relidas = salvar(aprovacoes);
    return { aprovacao: relidas.find((a) => a.id === id), acao };
  }

  return { arquivo: caminho, listar, registrar, validar, consumir };
}

module.exports = {
  ACOES_COM_APROVACAO,
  CANAIS,
  normalizarAcao,
  hashAcao,
  criarRegistroAprovacoes,
};
