# Relatorio, Reputacao, frente C

Data: 19/12/2026. Teto de 3 voltas respeitado, 1 volta usada.
Sem gastar, sem enviar externo, sem apagar, sem conta real.

## O que foi aprofundado

`app/regras.py` ganhou conta de nota e governo anti fraude,
mantendo a interface `decidir(evento)` com `decisao`, `emite`,
`wake` e `DESTINOS` intactos:

- `quantas_cinco_estrelas(nota, total, alvo)`: menor numero de
  avaliacoes reais de 5 estrelas para a media chegar na alvo, pela
  formula da media. Alvo 5,0 com nota menor que 5 retorna
  impossivel e acorda o dono para redefinir alvo honesto;
- plano de nota em `site.publicado` com nota e total reais no
  payload. Prova nova so emite quando avaliacao real chega, nao no
  plano;
- pedido de avaliacao igual para todo cliente atendido, sem filtro
  de satisfacao;
- review gating, filtrar insatisfeitos, segurar nota menor que 4,
  incentivo por nota, avaliacao comprada ou falsa e trocar
  beneficio por apagar sao bloqueados com `reputacao.alerta`;
- `avaliacao.nova`: 4 e 5 estrelas viram prova, 1 a 3 acordam o
  dono com regra de resposta, sem esconder;
- nenhuma promessa de nota, posicao ou citacao em IA.

`testes/test_dominio.py` novo, com caso bom, caso ruim e falha
fechada. Conta conferida a mao: nota 4,0 em 10 avaliacoes, alvo
4,5, faltam 10 avaliacoes de 5 estrelas.

## Matriz

| Item da lista mestra | Estado | Evidencia |
|---|---|---|
| Casa propria, front, banco, fila, scripts, cerebro | sim | estrutura existente da casa, front com exemplo marcado |
| Regra de dominio executavel | sim | `app/regras.py`, conta de nota e 7 praticas proibidas |
| Consome e emite pelo nucleo | parcial | `prova.nova` tem destino dados-aprendizado, `reputacao.alerta` nao existe em `DESTINOS`, cai sem destino no nucleo. Dono: arquiteto |
| Falha fechada | sim | evento desconhecido, estrelas fora de 1 a 5 e nota invalida bloqueiam com wake |
| Wake so no importante | sim | wake em avaliacao baixa, pratica proibida e alvo impossivel |
| Autocriacao governada | sim | `scripts/autocriacao.py` existente, teste de auditor diferente passa |
| Teste executavel, dado gravado e relido | sim | 8 testes passando, `test_agente.py` grava e rele no banco |
| Front claro, numero grande, uma acao | parcial | front existe e e limpo, mas e estatico, sem nota real do Google nem print comparado |
| Google Meu Negocio real e pedido ao cliente | nao | decisao externa, dono Thomas |

## Testes rodados

Executor proprio, sem pytest na maquina, um processo por casa:
`test_agente.py` 4 de 4 e `test_dominio.py` 4 de 4, total 8 de 8.

## Limites honestos

A conta usa nota e total declarados no payload, nao le o Google.
Nenhum pedido de avaliacao foi enviado a ninguem. Front nao foi
conferido em tela nesta volta.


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
