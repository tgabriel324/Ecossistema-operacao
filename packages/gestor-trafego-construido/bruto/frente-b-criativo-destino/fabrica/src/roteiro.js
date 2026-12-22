'use strict';
// Roteiro estruturado por conceito, legenda e plano de edicao.
// Todo texto sai dos campos do brief. Campo vazio nao vira texto inventado:
// a validacao trava antes, aqui so montamos com o que existe.

const TEMPOS = {
  'hook-prova': [0, 3],
  'hook-bastidor': [0, 3],
  'hook-dor': [0, 3],
  'hook-depoimento': [0, 3],
  'contexto-ocasiao': [3, 7],
  'passo-a-passo': [3, 10],
  'processo-curto': [7, 12],
  'como-funciona': [10, 15],
  'prova': [10, 16],
  'filtro-data-bairro': [16, 20],
  'cta': [20, 25],
};

function textoDoBloco(bloco, brief, variacao) {
  const filtro = brief.filtro || {};
  const janela = filtro.janela || filtro.data || '';
  switch (bloco) {
    case 'hook-prova':
    case 'hook-bastidor':
    case 'hook-dor':
    case 'hook-depoimento':
      return variacao.hook;
    case 'contexto-ocasiao':
      return `Para ${brief.ocasiao}, atendimento em ${brief.bairro}.`;
    case 'passo-a-passo':
      return 'Mostrar o processo real em cortes curtos, sem encenacao.';
    case 'processo-curto':
      return 'Corte rapido do processo real, maos e material de verdade.';
    case 'como-funciona':
      return 'Explicar em uma frase como funciona e o que a cliente recebe.';
    case 'prova':
      return `Prova real: ${brief.prova.descricao} (fonte: ${brief.prova.fonte}).`;
    case 'filtro-data-bairro':
      return janela
        ? `Filtro: ${brief.bairro}, ${janela}. Fora disso, nao chama.`
        : `Filtro: atendimento em ${brief.bairro}. Fora disso, nao chama.`;
    case 'cta':
      return Array.isArray(brief.cta) ? brief.cta[0] : brief.cta;
    default:
      return '';
  }
}

function montarRoteiro(brief, variacao) {
  const blocos = variacao.estrutura.map((bloco) => {
    const [inicio, fim] = TEMPOS[bloco] || [0, 0];
    return {
      bloco,
      inicioSeg: inicio,
      fimSeg: fim,
      textoNaTela: textoDoBloco(bloco, brief, variacao),
      visual: visualDoBloco(bloco),
    };
  });
  return {
    conceitoId: variacao.conceitoId,
    cliente: brief.cliente,
    ocasiao: brief.ocasiao,
    dor: brief.dor,
    prova: { descricao: brief.prova.descricao, fonte: brief.prova.fonte, tipo: brief.prova.tipo || 'visual' },
    filtro: { bairro: brief.bairro, janela: (brief.filtro || {}).janela || (brief.filtro || {}).data || null },
    ctaUnico: Array.isArray(brief.cta) ? brief.cta[0] : brief.cta,
    preco: brief.preco && brief.preco.valor
      ? { valor: brief.preco.valor, fonte: brief.preco.fonte }
      : null,
    blocos,
  };
}

function visualDoBloco(bloco) {
  const mapa = {
    'hook-prova': 'foto ou video real do resultado, tela cheia, sem filtro pesado',
    'hook-bastidor': 'video real do bastidor comecando no meio da acao',
    'hook-dor': 'rosto ou cena real ligada a dor, texto grande por cima',
    'hook-depoimento': 'print ou video autorizado da cliente, nome so com autorizacao',
    'contexto-ocasiao': 'foto real do contexto da ocasiao',
    'passo-a-passo': 'cortes do processo real, um passo por corte',
    'processo-curto': 'corte rapido do processo real',
    'como-funciona': 'texto grande, uma ideia por tela',
    'prova': 'prova real em tela, fonte visivel quando for numero',
    'filtro-data-bairro': 'texto grande com bairro e janela de data',
    'cta': 'botao ou texto unico de acao, nada competindo',
  };
  return mapa[bloco] || 'material real autorizado';
}

function montarLegenda(brief, variacao) {
  const filtro = brief.filtro || {};
  const janela = filtro.janela || filtro.data || '';
  const linhas = [
    variacao.hook + '.',
    '',
    `Para ${brief.ocasiao} em ${brief.bairro}${janela ? ', ' + janela : ''}.`,
    `Prova real: ${brief.prova.descricao}.`,
  ];
  if (brief.preco && brief.preco.valor && brief.preco.fonte) {
    linhas.push(`Valor: ${brief.preco.valor} (${brief.preco.fonte}).`);
  }
  linhas.push('', Array.isArray(brief.cta) ? brief.cta[0] : brief.cta);
  return linhas.join('\n');
}

function planoDeEdicao(roteiro, formatos) {
  return {
    conceitoId: roteiro.conceitoId,
    duracaoAlvoSeg: Math.max(...roteiro.blocos.map((b) => b.fimSeg)),
    cortes: roteiro.blocos.map((b) => ({
      bloco: b.bloco, de: b.inicioSeg, ate: b.fimSeg, visual: b.visual, textoNaTela: b.textoNaTela,
    })),
    legendaQueimada: 'sim, fonte grande, area segura longe das bordas e da interface do app',
    audio: 'audio real do bastidor ou silencio com legenda, nunca voz inventada como se fosse cliente',
    formatos: formatos.map((f) => ({
      formato: f.nome, largura: f.largura, altura: f.altura,
      regra: 'scale para cobrir e crop central, nunca esticar, rosto e prova fora da area de corte',
    })),
    proibido: [
      'foto de banco como se fosse trabalho real',
      'numero sem fonte e data na tela',
      'preco sem fonte',
      'segundo CTA competindo',
      'travessao gigante em qualquer texto',
    ],
  };
}

const FORMATOS = [
  { nome: '9x16', rotulo: '9:16', largura: 1080, altura: 1920 },
  { nome: '4x5', rotulo: '4:5', largura: 1080, altura: 1350 },
  { nome: '1x1', rotulo: '1:1', largura: 1080, altura: 1080 },
];

module.exports = { montarRoteiro, montarLegenda, planoDeEdicao, FORMATOS };
