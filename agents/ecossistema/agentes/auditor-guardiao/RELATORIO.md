# Relatorio, Auditor Guardiao, frente A

Data: 19/12/2026. Teto de 3 voltas, 1 volta usada. Sem gastar, sem
enviar externo, sem apagar, sem conta real. Sem travessao gigante.

## O que foi aprofundado

`app/regras.py` deixou de aprovar qualquer entrega, inclusive
payload vazio. Agora pontua com olho de dono e reprova sem excecao:
imagem quebrada ou nao conferida, imagem nao real, nome de arquivo
vazando na tela, placeholder visivel, parcial ou nao vendido como
pronto, matriz com parcial ou nao, print ausente ou nao comparado
com a referencia, item da matriz sem evidencia, decisao externa sem
dono, auditor igual ao construtor, dado nao gravado e relido, sem
prova no lugar real, preco no site do cliente, exemplo sem
marcacao e travessao gigante em texto visivel. Aprovada so com zero
grave, zero parcial e zero nao, emitindo `entrega.aprovada` sem
acordar ninguem. Reprovada emite `entrega.reprovada`, acorda, e
nomeia o dono da correcao. Decisao externa com dono pode restar.
Acao sensivel propaga o campo `acao` para o nucleo.
`DESTINOS` mantido e completado onde o destino saia vazio.

`testes/test_dominio.py` novo: caso bom, caso ruim, payload vazio,
falha fechada e escala.

## Matriz

| Item | Estado | Evidencia ou dono |
|---|---|---|
| Casa propria, front, banco, fila, scripts, cerebro | sim | estrutura existente, front com exemplo marcado |
| Regra de dominio executavel | sim | `app/regras.py`, pontos, matriz contada, graves nomeados |
| Consome e emite pelo nucleo | parcial | decisao emite com destino, mas a rodada da raiz falhou no nucleo em edicao do coordenador, tabela eventos com 10 colunas e publicar com 8 valores, e esta casa emite na reprovacao. Dono: coordenador |
| Falha fechada | sim | desconhecido, malformado, vazio e acao sensivel nunca aprovam |
| Wake so no importante | sim | aprovacao silenciosa, reprovacao acorda, teste de lote |
| Autocriacao governada | sim | script da casa exige auditor diferente, teste existente |
| Teste executavel, dado gravado e relido | parcial | dominio 7 de 7. `test_agente.py` desta casa caiu na falha do nucleo acima, nao na regra. `test_dominio.py` fora do `rodar_todos.py`. Dono: coordenador |
| Front claro, numero grande, uma acao, fogo primeiro | parcial | front limpo e estatico, sem fila de reprovacao real, sem print comparado nesta volta. Dono: frente A, proxima volta com imagem primeiro |
| Destino dinamico de entrega aprovada | parcial | `entrega.aprovada` vai para operacao-fila porque o runtime nao propaga payload nem destino por dono. Dono: coordenador |
| Auditar entrega de cliente real | nao | decisao externa, dono Thomas |

## Escala, enxurrada de clientes

Sem prova de carga, nao se chama pronto para milhares.

| Trava | Estado | Evidencia ou dono |
|---|---|---|
| Fila duravel, dedup, idempotencia | parcial | mil auditorias iguais com mesma saida em teste, regra sem estado. Fila e dedup do nucleo e do runtime. Dono: coordenador |
| Script barato, wake so no fogo | sim | lote aprovado sem nenhum wake, reprovacao acorda, teste de dominio |
| Limite de lote, retry, dead letter | nao | trava do nucleo e do runtime em implementacao. Dono: coordenador |
| Front fogo primeiro | parcial | front estatico sem fogo real. Dono: frente A |
| Backup, rollback, prova gravada e relida | parcial | auditor exige dado gravado e relido da entrega e o runtime grava e rele a decisao. Backup e rollback sem prova. Dono: coordenador |
| Auditor diferente | sim | entrega com auditor igual ao construtor reprova, teste de dominio |
| Prova de carga | nao | lote de mil e sanidade, nao prova para centenas de milhares. Dono: coordenador |

## Limites honestos

O auditor confere o que a entrega declara, print, imagens, matriz e
textos. Nao abre a tela sozinho nem ve a imagem de verdade. Print
comparado de verdade continua exigindo a prova no lugar real de
quem entrega e a conferencia visual fora desta regra.
