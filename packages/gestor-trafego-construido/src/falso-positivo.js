'use strict';

// Medicao de falso positivo da falha fechada. Fixture legitima entra,
// cada categoria roda pela trava real e o relatorio conta quantos casos
// legitimos foram bloqueados, acordados, alertados ou mandados para
// aprovacao sem precisar. Taxa alta nao afrouxa a trava sozinha: caso
// legitimo novo vira excecao provada com escopo, dono, teste e registro,
// ou continua contado aqui.

const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const adapters = require('./adapters');
const analise = require('./analise');
const operacao = require('./operacao');
const { textoContemSegredo, contemSegredo } = require('./utils');

const CSV_LEGITIMO = 'data;plataforma;campanha;gasto;impressoes;cliques;leads;conversas_qualificadas;vendas;receita\n2026-12-17;google;Busca;130,00;4200;170;17;8;2;760,00';
const JSON_LEGITIMO = JSON.stringify([{
  data: '2026-12-17', plataforma: 'google', campanha: 'Busca',
  gasto_centavos: 13000, impressoes: 4200, cliques: 170, leads: 17,
  conversas_qualificadas: 8, vendas: 2, receita_centavos: 76000,
}]);

function medirCategoria(casos, ehFalsoPositivo) {
  const lista = Array.isArray(casos) ? casos : [];
  const rotulos = [];
  for (const caso of lista) {
    let falsoPositivo = false;
    try { falsoPositivo = Boolean(ehFalsoPositivo(caso.valor)); } catch (erro) { falsoPositivo = true; }
    if (falsoPositivo) rotulos.push(caso.rotulo);
  }
  return {
    total: lista.length,
    falso_positivo: rotulos.length,
    taxa_percentual: lista.length ? Math.round((rotulos.length / lista.length) * 1000) / 10 : 0,
    casos_falso_positivo: rotulos,
  };
}

function medirFalsoPositivo(fixtureBruta = {}) {
  const fixture = fixtureBruta && typeof fixtureBruta === 'object' ? fixtureBruta : {};
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-trafego-falso-positivo-'));
  try {
    let sequencia = 0;
    const categorias = {
      segredo_legitimo: medirCategoria(fixture.segredo_legitimo, (valor) => (valor && typeof valor === 'object' ? contemSegredo(valor) : textoContemSegredo(valor))),
      pix_mencao: medirCategoria(fixture.pix_mencao, (valor) => textoContemSegredo(valor)),
      wake_inofensivo: medirCategoria(fixture.wake_inofensivo, (valor) => operacao.avaliarWake([{ id: 'fixture', ...valor }]).acordar_agente),
      tracking_sucesso: medirCategoria(fixture.tracking_sucesso, (valor) => analise.vigiaTracking([
        { nome: 'PageView', event_id: 'p' },
        { nome: 'Lead', event_id: 'l', utm_source: 'google' },
        { nome: 'Purchase', event_id: 'c', utm_source: 'google' },
        { nome: 'Lead', event_id: 'x', utm_source: 'google', ...valor },
      ], { gasto_centavos: 10000 }).alertas.some((alerta) => alerta.tipo === 'tracking_erro')),
      fila_interna: medirCategoria(fixture.fila_interna, (valor) => {
        sequencia += 1;
        const fila = operacao.criarFilaAprovacao(path.join(dir, `fila-${sequencia}.json`));
        const item = fila.adicionar(valor).item;
        try {
          fila.decidir(item.id, 'aprovado', 'Kael');
          return false;
        } catch (erro) { return true; }
      }),
      autocriacao_interna: medirCategoria(fixture.autocriacao_interna, (valor) => {
        sequencia += 1;
        const auto = operacao.criarAutocriacao(path.join(dir, `auto-${sequencia}`));
        const proposta = auto.propor(valor);
        auto.testar(proposta.item.id, { passou: true, prova: 'fixture legitima' });
        auto.auditar(proposta.item.id, { auditor: 'auditor-diferente', aprovado: true, prova: 'revisao separada' });
        auto.executarScriptBarato(proposta.item.id);
        try {
          auto.promover(proposta.item.id, { aprovado_por: 'Kael' });
          return false;
        } catch (erro) { return true; }
      }),
      formato_legitimo: medirCategoria(fixture.formato_legitimo, (valor) => {
        const formato = valor && typeof valor === 'object' ? valor.formato : valor;
        const conteudo = valor && typeof valor === 'object' ? valor.conteudo : null;
        const texto = valor && typeof valor === 'object' && typeof valor.texto === 'string'
          ? valor.texto
          : (conteudo === 'json' || String(formato).toLowerCase().includes('json')
            ? JSON_LEGITIMO
            : CSV_LEGITIMO);
        return adapters.importarTexto(texto, formato, 'google').metricas.length !== 1;
      }),
    };
    const totalCasos = Object.values(categorias).reduce((soma, categoria) => soma + categoria.total, 0);
    const totalFalsoPositivo = Object.values(categorias).reduce((soma, categoria) => soma + categoria.falso_positivo, 0);
    return {
      categorias,
      total_casos: totalCasos,
      total_falso_positivo: totalFalsoPositivo,
      taxa_geral_percentual: totalCasos ? Math.round((totalFalsoPositivo / totalCasos) * 1000) / 10 : 0,
    };
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
}

module.exports = { medirFalsoPositivo };
