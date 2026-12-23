# Lista mestra congelada, atualização do esqueleto de agente, squad e tudo

Data: 17/12/2026. Aprovado por Thomas nesta data. Teto: 2 voltas de correção. Auditor diferente de quem editou. Parcial nunca vira pronto.

Critério de pronto geral: arquivos vivos atualizados, qa_gate aprovando exemplo bom e os 13 manifestos, reprovando exemplo ruim com motivos, JSON válido, zero travessão gigante nos arquivos alterados, leitura de volta dos principais, matriz do auditor com evidência.

1. BLUEPRINT.md com anatomia e prova por órgão, ciclos 0 a 6, memória tipada, ferramentas seguras, topologias, quando usar e não usar, falhas, operação confiável, avaliação, custo por sucesso verificado, segurança, aprendizado governado e esqueleto final.
2. README.md e TEMPLATE-AGENTE-ESPECIALISTA.md com skill antes de persona, contrato de delegação, estado, blackboard tipado, policy engine, idempotência, orçamento, anti-loop, verificador, trace e métricas.
3. SCRIPTS-E-REACOES.md com reação por sinal, escalada, parada e handoff, sem inventar texto para cliente.
4. qa_gate_molde.py reprovando manifesto sem os campos críticos novos.
5. Exemplo bom aprovando e exemplo ruim reprovando com motivos claros.
6. Os 13 especialistas atualizados em manifesto.json, AGENTE.md, CORTEX.md, MATRIZ-QA.md, TREINO.md e README.md, com skill principal, topologia, dono de escrita, verificador, entrada, saída, prova, orçamento, trava, métrica e estado honesto do que falta.
7. README dos especialistas com mapa do squad, topologias por uso e regra de decisão antes de criar outro agente.
8. Ligação curta e consistente em cortex-agente e boilerplate de empresa.
9. QA rodado: gate bom, ruim e 13 manifestos, JSON válido, busca de travessão gigante, leitura de volta.
10. Auditoria independente com matriz sim, parcial e não, com evidência. Se não zerar no teto, parcial e não relatados com dono.
