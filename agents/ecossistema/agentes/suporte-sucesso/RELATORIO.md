# Relatorio, Suporte e sucesso, frente C

Data: 19/12/2026. Teto de 3 voltas respeitado, 1 volta usada.
Sem gastar, sem enviar externo, sem apagar, sem conta real.

## O que foi aprofundado

`app/regras.py` ganhou score de risco de cancelamento executavel,
mantendo a interface `decidir(evento)` com `decisao`, `emite`,
`wake` e `DESTINOS` intactos:

- `score_risco(payload, insatisfeito)`: 0 a 100, com peso declarado
  por sinal. Pediu cancelamento 40, insatisfacao declarada 25,
  nota ate 4 vale 25, pagamento ou entrega muito atrasados 20,
  reclamacao 10 com teto de 3, silencio longo 15, uso baixo 10;
- faixas com dono e prazo: critico a partir de 85, dono Thomas,
  24 horas. Alto a partir de 60, dono Thomas, 48 horas. Medio a
  partir de 30, dono suporte-sucesso, 168 horas. Baixo, check-in;
- risco alto e critico acordam o dono e emitem
  `risco.cancelamento`. Medio emite sem acordar;
- insatisfacao declarada abre recuperacao mesmo com score baixo;
- pagamento confirmado, risco baixo e renovacao em ate 15 dias
  emite `renovacao.pronta`;
- desconto e cancelamento sao decisao do Thomas, o agente prepara
  e nao promete.

`testes/test_dominio.py` novo, com caso bom, caso ruim e falha
fechada.

## Matriz

| Item da lista mestra | Estado | Evidencia |
|---|---|---|
| Casa propria, front, banco, fila, scripts, cerebro | sim | estrutura existente da casa, front com exemplo marcado |
| Regra de dominio executavel | sim | `app/regras.py`, score com 13 pesos declarados e 4 faixas |
| Consome e emite pelo nucleo | parcial | `risco.cancelamento` tem destino dados-aprendizado, `renovacao.pronta` nao existe em `DESTINOS`, cai sem destino no nucleo. Dono: arquiteto |
| Falha fechada | sim | evento desconhecido e sinal invalido bloqueiam com wake, sem score inventado |
| Wake so no importante | sim | wake so em risco alto, critico e falha fechada |
| Autocriacao governada | sim | `scripts/autocriacao.py` existente, teste de auditor diferente passa |
| Teste executavel, dado gravado e relido | sim | 8 testes passando, `test_agente.py` grava e rele no banco |
| Front claro, numero grande, uma acao | parcial | front existe e e limpo, mas e estatico, sem cliente em risco real nem print comparado |
| Atendimento a cliente real e piloto | nao | decisao externa, dono Thomas |

## Testes rodados

Executor proprio, sem pytest na maquina, um processo por casa:
`test_agente.py` 4 de 4 e `test_dominio.py` 4 de 4, total 8 de 8.

## Limites honestos

Os pesos do score sao regra inicial declarada, ainda sem calibracao
com cancelamento real. Sinal entra pelo payload, nenhuma leitura
de conversa real foi feita. Front nao foi conferido em tela nesta
volta.


## Escala, enxurrada de clientes

Reforco de Thomas em 19/12/2026: front e agentes prontos para
centenas e milhares de clientes sem dar pau. Sem prova de carga
desta casa, nao se chama pronto para milhares.

| Trava de escala | Estado | Evidencia ou dono |
|---|---|---|
| Fila duravel | parcial | `fila/fila.jsonl` e banco proprio gravam e releem, sem prova sob enxurrada |
| Dedup e idempotencia | parcial | teste novo `test_escala_dedup_idempotencia_no_nucleo` cobre publicar o mesmo id duas vezes no nucleo. Na rodada de 04:26 UTC o nucleo estava em edicao do coordenador e o teste falhou fora desta casa, tabela eventos com 10 colunas e publicar com 8 valores. Dono: coordenador |
| Script barato, wake so no fogo | sim | `scripts/vigia.py` silencioso sem novidade e teste `test_escala_lote_exemplo_e_wake_so_no_fogo`, caso calmo sem wake e caso fogo com wake |
| Limite de lote, retry, dead letter | nao | trava do nucleo e do runtime em implementacao pelo coordenador, sem prova nesta casa ainda. Dono: coordenador |
| Front fogo primeiro | parcial | front limpo com uma acao, mas estatico e sem fila de fogo real na tela |
| Backup, rollback, prova gravada e relida | parcial | decisao gravada e relida no banco proprio pelo `test_agente.py`. Backup e rollback sem prova nesta casa. Dono: coordenador |
| Auditor diferente | sim | autocriacao exige auditor diferente do construtor, teste passando. Auditoria desta casa por outra frente pendente |
| Prova de carga | nao | lote de 500 decisoes de exemplo no teste de dominio e sanidade, nao e prova para centenas de milhares. Teste de carga do coordenador com evento exemplo marcado e a prova que falta |
