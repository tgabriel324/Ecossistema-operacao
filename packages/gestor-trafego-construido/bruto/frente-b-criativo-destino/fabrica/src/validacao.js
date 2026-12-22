'use strict';
// Validacao de entrada da fabrica de criativo.
// Regra dura: sem autorizacao de uso e sem prova real, nao gera nada.
// Nada inventado: numero so entra com fonte e data; preco so entra com fonte.

const CAMPOS_PROVA = ['descricao', 'fonte'];

function textoTemTravessaoGigante(s) {
  return typeof s === 'string' && s.includes('\u2014');
}

function validarEntrada(entrada) {
  const erros = [];
  const avisos = [];
  if (!entrada || typeof entrada !== 'object') {
    return { ok: false, erros: ['entrada ausente'], avisos };
  }
  const { asset, brief } = entrada;

  // --- Asset: foto ou video real autorizado ---
  if (!asset) erros.push('asset ausente');
  else {
    if (!['foto', 'video'].includes(asset.tipo)) erros.push('asset.tipo deve ser foto ou video');
    if (!asset.arquivo) erros.push('asset.arquivo ausente');
    if (!asset.origem) erros.push('asset.origem ausente (de onde veio o arquivo)');
    const aut = asset.autorizacao || {};
    if (aut.usoComercial !== true) erros.push('trava: autorizacao de uso comercial nao confirmada');
    if (!aut.quemAutorizou) erros.push('trava: autorizacao sem quem autorizou');
    if (!aut.data) erros.push('trava: autorizacao sem data');
    if (asset.temPessoaIdentificavel === true && aut.usoImagemPessoa !== true) {
      erros.push('trava: pessoa identificavel sem autorizacao de uso de imagem');
    }
    if (asset.exemplo === true) avisos.push('asset marcado EXEMPLO: saida nao pode ir para cliente');
  }

  // --- Brief: conceito ancorado em fato ---
  if (!brief) erros.push('brief ausente');
  else {
    for (const campo of ['cliente', 'ocasiao', 'dor', 'bairro', 'cta']) {
      if (!brief[campo] || String(brief[campo]).trim() === '') {
        erros.push(`brief.${campo} obrigatorio`);
      }
    }
    // CTA unico: lista com mais de um CTA trava.
    if (Array.isArray(brief.cta) && brief.cta.length !== 1) {
      erros.push('trava: CTA deve ser unico, recebi ' + brief.cta.length);
    }
    // Filtro data/bairro: pelo menos um filtro concreto de qualificacao.
    const filtro = brief.filtro || {};
    if (!filtro.bairro && !brief.bairro) erros.push('trava: filtro de bairro ausente');
    if (!filtro.data && !filtro.janela) {
      avisos.push('sem filtro de data no brief: peca qualifica so por bairro');
    }
    // Prova obrigatoria.
    const prova = brief.prova || {};
    for (const campo of CAMPOS_PROVA) {
      if (!prova[campo] || String(prova[campo]).trim() === '') {
        erros.push(`trava: prova.${campo} obrigatorio, nada inventado`);
      }
    }
    if (prova.tipo === 'numero' && !prova.data) {
      erros.push('trava: prova numerica exige data da medicao');
    }
    if (prova.tipo === 'depoimento' && prova.autorizado !== true) {
      erros.push('trava: depoimento sem autorizacao de quem falou');
    }
    // Preco: so com fonte, senao a peca sai sem preco.
    if (brief.preco && brief.preco.valor && !brief.preco.fonte) {
      erros.push('trava: preco sem fonte, nao inventar preco como fato');
    }
    // Travessao gigante proibido em qualquer texto do brief.
    const textos = [brief.ocasiao, brief.dor, brief.cta, prova.descricao, brief.legendaExtra];
    if (textos.some(textoTemTravessaoGigante)) {
      erros.push('trava: texto com travessao gigante, trocar por virgula ou ponto');
    }
  }

  return { ok: erros.length === 0, erros, avisos };
}

module.exports = { validarEntrada, textoTemTravessaoGigante };
