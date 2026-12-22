# Relatorio, Arquiteto de agentes, frente A

Data: 19/12/2026. Teto de 3 voltas, 1 volta usada. Sem gastar, sem
enviar externo, sem apagar, sem conta real. Sem travessao gigante.

## O que foi aprofundado

`app/regras.py` deixou de ser tabela fixa que gerava casa para
qualquer payload, inclusive vazio. Agora valida a especificacao do
agente novo e pontua: id slug e sem duplicar, nome, missao com
minimo de 20 caracteres, dono unico, metrica, limite com teto de
voltas ate 3 e gasto maximo numerico, gasto positivo so com
aprovacao do Thomas, eventos consome e emite bem formados, auditor
diferente do construtor, falha fechada declarada. Falta grave
reprova sem criar e sem emitir, com proximo passo nomeado. Falta
leve vira pendencia com dono. `erro.repetido` so vira script barato
com 3 ou mais ocorrencias, padrao que reprova o caso ruim e aprova
o caso bom, auditor diferente e registro revogavel. Acao sensivel
propaga o campo `acao` para o nucleo exigir sim do Thomas.
`DESTINOS` mantido e completado onde o destino saia vazio:
`entrega.aprovada`, `script.promovido`, `tarefa.atribuida`,
`fogo.alerta` e `aprendizado.promovido`.

`testes/test_dominio.py` novo: caso bom, caso ruim, payload vazio,
falha fechada e escala.

## Matriz

| Item | Estado | Evidencia ou dono |
|---|---|---|
| Casa propria, front, banco, fila, scripts, cerebro | sim | estrutura existente, front com exemplo marcado |
| Regra de dominio executavel | sim | `app/regras.py`, validacao com pontos, graves e leves |
| Consome e emite pelo nucleo | parcial | decisao emite com destino, mas a rodada da raiz falhou no nucleo em edicao do coordenador, tabela eventos com 10 colunas e publicar com 8 valores. Dono: coordenador |
| Falha fechada | sim | desconhecido, malformado e acao sensivel bloqueiam com wake, teste de dominio |
| Wake so no importante | sim | wake em reprovacao e criacao, silencio em registro e script promovido |
| Autocriacao governada | sim | repeticao provada, caso ruim e bom, auditor diferente, revogavel |
| Teste executavel, dado gravado e relido | parcial | dominio 7 de 7 e `test_agente.py` OK na raiz para esta casa. `test_dominio.py` nao entra no `testes/rodar_todos.py`, que so busca `test_agente.py`. Dono: coordenador |
| Front claro, numero grande, uma acao, fogo primeiro | parcial | front limpo e estatico com exemplo marcado, sem dado real, sem fogo primeiro, sem print comparado nesta volta. Dono: frente A, proxima volta com imagem primeiro |
| Criar agente real no ecossistema | nao | decisao externa, dono Thomas |

## Escala, enxurrada de clientes

Sem prova de carga, nao se chama pronto para milhares.

| Trava | Estado | Evidencia ou dono |
|---|---|---|
| Fila duravel, dedup, idempotencia | parcial | regra pura e deterministica, mesma entrada mil vezes com mesma saida em teste. Fila duravel e dedup sao do nucleo e do runtime. Dono: coordenador |
| Script barato, wake so no fogo | sim | vigia silencioso sem novidade e wake so em grave, testes de dominio e da casa |
| Limite de lote, retry, dead letter | nao | trava do nucleo e do runtime em implementacao. Dono: coordenador |
| Front fogo primeiro | parcial | front estatico, sem fila de fogo real. Dono: frente A |
| Backup, rollback, prova gravada e relida | parcial | decisao gravada e relida no banco proprio pelo `test_agente.py`. Backup e rollback sem prova nesta casa. Dono: coordenador |
| Auditor diferente | sim | especificacao e script exigem auditor diferente, teste reprova auditor igual |
| Prova de carga | nao | mil decisoes iguais e sanidade, nao prova para centenas de milhares. Dono: coordenador, teste de carga com exemplo marcado |

## Limites honestos

A validacao confere a especificacao declarada, nao cria a casa, nao
abre front e nao prova agente vivo. Quem gera continua sendo o
gerador do coordenador e quem aprova e o auditor de outra frente.
