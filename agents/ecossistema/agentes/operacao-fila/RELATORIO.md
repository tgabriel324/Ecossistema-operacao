# Relatorio, Operacao e fila, frente A

Data: 19/12/2026. Teto de 3 voltas, 1 volta usada. Sem gastar, sem
enviar externo, sem apagar, sem conta real. Sem travessao gigante.

## O que foi aprofundado

`app/regras.py` deixou de responder texto fixo e passou a calcular
a fila: SLA por prioridade, prazo a partir de criado mais SLA ou
prazo direto, vencidos, sem dono, fogo, gargalo por dono com
participacao na fila, percentual de SLA cumprido e proximo prazo.
Fogo e item vencido com cliente esperando, vencido sem dono ou
prioridade fogo vencida, e so fogo acorda. Gargalo e dono com
metade ou mais da fila aberta e 5 ou mais itens, com redistribuicao
por substituto. Agente novo sem dono vai ao plantao com SLA de 4
horas e wake. Entrega reprovada volta ao construtor, SLA de 4 horas
com furo grave e 24 sem. Gasto sem conversao julga pelo teto:
abaixo do teto vigia em silencio, no teto ou sem teto e fogo e pede
aprovacao para pausar, ninguem pausa conta real aqui. Sem o campo
`agora` o SLA nao e inventado, a fila malformada falha fechada.
Acao sensivel propaga o campo `acao` para o nucleo.
`DESTINOS` mantido e completado onde o destino saia vazio.

`testes/test_dominio.py` novo: caso bom, fogo, gargalo, gasto,
falha fechada e escala.

## Matriz

| Item | Estado | Evidencia ou dono |
|---|---|---|
| Casa propria, front, banco, fila, scripts, cerebro | sim | estrutura existente, front com exemplo marcado |
| Regra de dominio executavel | sim | `app/regras.py`, `analisar_fila` com SLA, dono, gargalo e fogo |
| Consome e emite pelo nucleo | parcial | decisao emite com destino, mas a rodada da raiz falhou no nucleo em edicao do coordenador, tabela eventos com 10 colunas e publicar com 8 valores. Dono: coordenador |
| Falha fechada | sim | gasto sem numero, fila malformada, desconhecido e acao sensivel bloqueiam |
| Wake so no importante | sim | fila saudavel e gasto abaixo do teto sem wake, fogo acorda, testes |
| Autocriacao governada | sim | script da casa exige auditor diferente, teste existente |
| Teste executavel, dado gravado e relido | parcial | dominio 8 de 8, incluindo 50 mil itens analisados em menos de 5 segundos com o fogo achado. `test_agente.py` caiu na falha do nucleo. `test_dominio.py` fora do `rodar_todos.py`. Dono: coordenador |
| Front claro, numero grande, uma acao, fogo primeiro | parcial | front limpo e estatico, o fogo calculado nao aparece na tela ainda, sem print comparado nesta volta. Dono: frente A, proxima volta com imagem primeiro |
| Destino dinamico de tarefa atribuida | parcial | `tarefa.atribuida` vai para operacao-fila porque o runtime nao propaga dono nem payload no evento emitido. Dono: coordenador |
| Plantao com gente real e piloto | nao | decisao externa, dono Thomas |

## Escala, enxurrada de clientes

Sem prova de carga, nao se chama pronto para milhares.

| Trava | Estado | Evidencia ou dono |
|---|---|---|
| Fila duravel, dedup, idempotencia | parcial | analise pura e linear sobre a lista recebida, 50 mil itens exemplo em teste. Fila duravel, dedup e idempotencia de consumo sao do nucleo e do runtime. Dono: coordenador |
| Script barato, wake so no fogo | sim | vigia silencioso e wake so em fogo, sem dono ou teto de gasto, testes de dominio |
| Limite de lote, retry, dead letter | nao | trava do nucleo e do runtime em implementacao. Sem ela, enxurrada pode estourar lote. Dono: coordenador |
| Front fogo primeiro | parcial | regra ordena fogo, front nao mostra. Dono: frente A |
| Backup, rollback, prova gravada e relida | parcial | runtime grava e rele a decisao no banco proprio. Backup e rollback sem prova. Dono: coordenador |
| Auditor diferente | sim | autocriacao da casa e auditoria desta casa por outra frente, relatorio da frente C e de outra frente sobre esta |
| Prova de carga | nao | 50 mil itens em memoria e sanidade de analise, nao prova de fila duravel sob enxurrada. Dono: coordenador, teste de carga com exemplo marcado |

## Limites honestos

A regra analisa a foto da fila que recebe, nao le a fila duravel,
nao atribui de verdade no banco e nao acorda pessoa real. SLA usa
o `agora` do payload, relogio e plantao reais entram pelo runtime.
