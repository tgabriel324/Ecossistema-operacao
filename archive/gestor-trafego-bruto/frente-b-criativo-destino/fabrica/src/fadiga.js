'use strict';
// Detector de fadiga e regra de matar peca cansada por metrica.
// Limiares sao premissa editavel, nao fato de mercado. Sem volume minimo,
// o estado e inconclusivo: nao se mata peca no escuro nem se mantem por fe.

const CONFIG_PADRAO = {
  minImpressoesJanela: 3000,   // volume minimo para julgar
  quedaCtrRelativa: 0.40,      // CTR caiu 40% vs melhor janela
  altaCustoConversaRelativa: 0.50, // custo por conversa subiu 50% vs baseline
  frequenciaAlta: 2.5,
  frequenciaCritica: 4.0,
  janelaDias: 3,
};

function somar(dias) {
  return dias.reduce((acc, d) => ({
    impressoes: acc.impressoes + (d.impressoes || 0),
    cliques: acc.cliques + (d.cliques || 0),
    conversas: acc.conversas + (d.conversas || 0),
    gasto: acc.gasto + (d.gasto || 0),
    frequenciaMax: Math.max(acc.frequenciaMax, d.frequencia || 0),
  }), { impressoes: 0, cliques: 0, conversas: 0, gasto: 0, frequenciaMax: 0 });
}

function ctr(j) { return j.impressoes > 0 ? j.cliques / j.impressoes : 0; }
function custoConversa(j) { return j.conversas > 0 ? j.gasto / j.conversas : null; }

// metricas: lista diaria ordenada da mais antiga para a mais recente.
// { data, impressoes, cliques, conversas, gasto, frequencia }
function avaliarFadiga(metricas, config = {}) {
  const cfg = { ...CONFIG_PADRAO, ...config };
  const motivos = [];
  if (!Array.isArray(metricas) || metricas.length < cfg.janelaDias * 2) {
    return {
      estado: 'inconclusivo', acao: 'coletar-mais-dado',
      motivos: [`precisa de pelo menos ${cfg.janelaDias * 2} dias de metrica, recebi ${(metricas || []).length}`],
      config: cfg,
    };
  }
  const recente = somar(metricas.slice(-cfg.janelaDias));
  const anterior = somar(metricas.slice(-cfg.janelaDias * 2, -cfg.janelaDias));
  // Melhor CTR entre janelas moveis anteriores, para nao comparar com dia ruim.
  let melhorCtr = ctr(anterior);
  for (let i = 0; i + cfg.janelaDias <= metricas.length - cfg.janelaDias; i++) {
    melhorCtr = Math.max(melhorCtr, ctr(somar(metricas.slice(i, i + cfg.janelaDias))));
  }
  const ctrRecente = ctr(recente);
  const ccRecente = custoConversa(recente);
  const ccAnterior = custoConversa(anterior);

  if (recente.impressoes < cfg.minImpressoesJanela) {
    return {
      estado: 'inconclusivo', acao: 'coletar-mais-dado',
      motivos: [`impressoes da janela recente ${recente.impressoes} abaixo do minimo ${cfg.minImpressoesJanela}`],
      numeros: { ctrRecente, melhorCtr, frequenciaMax: recente.frequenciaMax },
      config: cfg,
    };
  }

  const quedaCtr = melhorCtr > 0 ? (melhorCtr - ctrRecente) / melhorCtr : 0;
  const altaCusto = (ccRecente !== null && ccAnterior !== null && ccAnterior > 0)
    ? (ccRecente - ccAnterior) / ccAnterior : null;

  let pontos = 0;
  if (quedaCtr >= cfg.quedaCtrRelativa && recente.frequenciaMax >= cfg.frequenciaAlta) {
    pontos += 2;
    motivos.push(`CTR caiu ${(quedaCtr * 100).toFixed(0)}% vs melhor janela com frequencia ${recente.frequenciaMax}`);
  } else if (quedaCtr >= cfg.quedaCtrRelativa) {
    pontos += 1;
    motivos.push(`CTR caiu ${(quedaCtr * 100).toFixed(0)}% vs melhor janela, frequencia ainda baixa`);
  }
  if (altaCusto !== null && altaCusto >= cfg.altaCustoConversaRelativa) {
    pontos += 2;
    motivos.push(`custo por conversa subiu ${(altaCusto * 100).toFixed(0)}% vs janela anterior`);
  }
  if (recente.frequenciaMax >= cfg.frequenciaCritica && quedaCtr > 0.2) {
    pontos += 1;
    motivos.push(`frequencia critica ${recente.frequenciaMax} com CTR em queda`);
  }
  if (recente.conversas === 0 && anterior.conversas > 0 && recente.gasto > 0) {
    pontos += 2;
    motivos.push('gasto na janela recente sem nenhuma conversa, antes havia conversa');
  }

  const numeros = {
    ctrRecente: Number(ctrRecente.toFixed(4)),
    melhorCtr: Number(melhorCtr.toFixed(4)),
    quedaCtrRelativa: Number(quedaCtr.toFixed(3)),
    custoConversaRecente: ccRecente, custoConversaAnterior: ccAnterior,
    frequenciaMax: recente.frequenciaMax,
    impressoesRecente: recente.impressoes,
  };

  if (pontos >= 3) {
    return { estado: 'cansada', acao: 'matar-e-trocar-conceito', motivos, numeros, config: cfg };
  }
  if (pontos >= 1) {
    return { estado: 'atencao', acao: 'preparar-substituta', motivos, numeros, config: cfg };
  }
  return { estado: 'saudavel', acao: 'manter', motivos: motivos.length ? motivos : ['sem sinal de fadiga nos limiares'], numeros, config: cfg };
}

module.exports = { avaliarFadiga, CONFIG_PADRAO };
