'use strict';

// Demo local marcada exemplo. Dry-run, sem token, sem fetch, sem
// aprovacao fingida. Grava e rele em data/exemplo.

const path = require('node:path');
const { criarAdaptadorMeta, criarBanco, criarMotorTeste, criarVigia } = require('../src');
const { gravarJsonAtomico } = require('../src/util');

async function main() {
  const dir = path.join(__dirname, '..', 'data', 'exemplo');
  const meta = criarAdaptadorMeta({});
  const previaCriar = meta.simularCriarPausada({
    conta_ref: 'exemplo',
    nome: 'Exemplo pausado',
    objetivo: 'OUTCOME_LEADS',
    orcamento_diario_centavos: 3000,
    publico: 'exemplo, bairro e raio a definir por Thomas',
    texto: 'exemplo, texto a aprovar por Thomas',
  });

  const banco = criarBanco({ dir });
  banco.ingerirLote([
    { id: 'exemplo-gasto-1', tipo: 'gasto', ocorrido_em: '2026-12-18T12:00:00Z', canal: 'meta', campanha_ref: 'exemplo', valor_centavos: 10000, origem: { utm_source: 'meta', utm_campaign: 'exemplo', codigo: 'EX1' } },
    { id: 'exemplo-clique-1', tipo: 'clique', ocorrido_em: '2026-12-18T12:05:00Z', canal: 'meta', campanha_ref: 'exemplo', quantidade: 40, origem: { codigo: 'EX1' } },
    { id: 'exemplo-conversa-1', tipo: 'conversa', ocorrido_em: '2026-12-18T12:10:00Z', canal: 'meta', campanha_ref: 'exemplo', quantidade: 4, origem: { codigo: 'EX1' } },
    { id: 'exemplo-lead-1', tipo: 'lead_qualificado', ocorrido_em: '2026-12-18T12:20:00Z', canal: 'meta', campanha_ref: 'exemplo', quantidade: 2, origem: { codigo: 'EX1' } },
    { id: 'exemplo-venda-1', tipo: 'venda', ocorrido_em: '2026-12-18T15:00:00Z', canal: 'meta', campanha_ref: 'exemplo', valor_centavos: 38000, origem: { codigo: 'EX1' } },
  ]);
  const relatorio = banco.relatorio();

  const motor = criarMotorTeste({ dir });
  const { teste } = motor.registrar({
    id: 'exemplo-teste-1',
    hipotese: 'exemplo, criativo de prova local gera lead qualificado barato',
    variavel_unica: 'criativo',
    canal: 'meta',
    campanha_ref: 'exemplo',
    verba_total_centavos: 30000,
    diferenca_grossa_percentual: 50,
    corte: { gasto_minimo_centavos: 10000, cpa_maximo_centavos: 10000 },
    escala: { gasto_minimo_centavos: 10000, conversoes_minimas: 1, cpa_maximo_centavos: 20000 },
  });
  const simulacao = motor.simular(teste, [
    { nome: 'mata', metricas: { gasto_centavos: 10000, leads_qualificados: 0, vendas: 0 } },
    { nome: 'mantem', metricas: { gasto_centavos: 5000, leads_qualificados: 1, vendas: 0 } },
    { nome: 'escala', metricas: { gasto_centavos: 10000, leads_qualificados: 2, vendas: 1, receita_centavos: 38000 } },
  ]);

  const vigia = criarVigia({ dir });
  const semFogo = vigia.verificar(
    { campanhas: [{ campanha_ref: 'exemplo', gasto_centavos: 10000, leads_qualificados: 2, vendas: 1 }], hora_local: '12:00' },
    new Date('2026-12-18T15:00:00Z'),
  );

  const saida = {
    marcado: 'exemplo local, dry-run, sem conta real',
    previa_criar_pausada: previaCriar,
    relatorio_gasto_vs_voltou: relatorio,
    simulacao_motor: simulacao,
    vigia_sem_fogo_silencio: semFogo.silencio,
  };
  gravarJsonAtomico(path.join(dir, 'relatorio-demo.json'), saida);
  console.log(JSON.stringify(saida, null, 2));
}

main().catch((erro) => {
  console.error(erro.message);
  process.exitCode = 1;
});
