'use strict';
// Variacao de conceito de verdade: cada conceito muda a estrutura narrativa,
// a ordem dos blocos, o angulo do hook e o papel da prova. Cor nao e conceito.

const CONCEITOS = [
  {
    id: 'antes-depois',
    nome: 'Antes e depois, prova na frente',
    angulo: 'transformacao visivel',
    estrutura: ['hook-prova', 'contexto-ocasiao', 'processo-curto', 'filtro-data-bairro', 'cta'],
    hook: (b) => `Olha esse resultado para ${b.ocasiao} aqui em ${bairroCurto(b)}`,
    papelProva: 'abre a peca, e o hook',
    formatoPreferido: '9:16',
  },
  {
    id: 'bastidor-processo',
    nome: 'Bastidor e processo, confianca',
    angulo: 'como e feito, cuidado e tecnica',
    estrutura: ['hook-bastidor', 'passo-a-passo', 'prova', 'filtro-data-bairro', 'cta'],
    hook: (b) => `Bastidor real de ${b.ocasiao}: e assim que eu faco, sem atalho`,
    papelProva: 'fecha o processo, confirma o cuidado',
    formatoPreferido: '9:16',
  },
  {
    id: 'dor-data',
    nome: 'Dor e data, qualificacao na frente',
    angulo: 'dor concreta mais janela de data',
    estrutura: ['hook-dor', 'filtro-data-bairro', 'prova', 'como-funciona', 'cta'],
    hook: (b) => `${capitalizar(b.dor)}? Se a sua data e em ${bairroCurto(b)}, le isso antes de fechar`,
    papelProva: 'responde a objecao logo depois do filtro',
    formatoPreferido: '4:5',
  },
  {
    id: 'depoimento',
    nome: 'Depoimento autorizado, voz da cliente',
    angulo: 'quem ja fez conta',
    estrutura: ['hook-depoimento', 'contexto-ocasiao', 'prova', 'filtro-data-bairro', 'cta'],
    hook: (b) => `Quem fez ${b.ocasiao} comigo contou como foi, com autorizacao dela`,
    papelProva: 'e a fala da cliente, nao a nossa',
    formatoPreferido: '1:1',
  },
];

function bairroCurto(b) {
  return b.bairroCurto || (b.filtro && b.filtro.bairro) || b.bairro;
}

function capitalizar(s) {
  const t = String(s || '').trim();
  return t ? t[0].toUpperCase() + t.slice(1) : t;
}

function gerarVariacoes(brief, quantidade = 4) {
  const escolhidos = CONCEITOS.slice(0, Math.max(1, Math.min(quantidade, CONCEITOS.length)));
  return escolhidos.map((c) => ({
    conceitoId: c.id,
    nome: c.nome,
    angulo: c.angulo,
    estrutura: [...c.estrutura],
    hook: c.hook(brief),
    papelProva: c.papelProva,
    formatoPreferido: c.formatoPreferido,
  }));
}

// Prova de que a variacao e de conceito, nao de cor: estruturas e hooks distintos.
function variacoesSaoDeConceito(variacoes) {
  const estruturas = new Set(variacoes.map((v) => v.estrutura.join('>')));
  const hooks = new Set(variacoes.map((v) => v.hook));
  const angulos = new Set(variacoes.map((v) => v.angulo));
  return estruturas.size === variacoes.length
    && hooks.size === variacoes.length
    && angulos.size === variacoes.length;
}

module.exports = { CONCEITOS, gerarVariacoes, variacoesSaoDeConceito };
