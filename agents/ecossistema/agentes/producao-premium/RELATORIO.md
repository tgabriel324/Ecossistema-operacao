# Relatorio, Producao premium, frente C

Data: 19/12/2026. Teto de 3 voltas respeitado, 1 volta usada.
Sem gastar, sem enviar externo, sem apagar, sem conta real.

## O que foi aprofundado

`app/regras.py` ganhou gate executavel do site premio em
`avaliar_entrega(entrega)` e no `decidir(evento)`, mantendo a
interface `decidir(evento)` com `decisao`, `emite`, `wake` e
`DESTINOS` intactos:

- minimo de 12 secoes, contando lista ou numero;
- foto real do cliente. Print, mockup, banco generico e template
  reprovam. Unica excecao: `zero_foto_provado` verdadeiro;
- logo real do cliente obrigatorio;
- preco no site do cliente reprova;
- peca generica ou template reprova, travessao gigante no texto
  reprova, SEO ou GEO declarados incompletos reprovam;
- onboarding sem entrega abre a producao com `plano_gate` declarado;
- entrega aprovada emite `entrega.para_auditar`, reprovada volta
  para producao com lista de faltas, sem emitir, acordando o dono.

`testes/test_dominio.py` novo, com caso bom, caso ruim e falha
fechada.

## Matriz

| Item da lista mestra | Estado | Evidencia |
|---|---|---|
| Casa propria, front, banco, fila, scripts, cerebro | sim | estrutura existente da casa, front com exemplo marcado |
| Regra de dominio executavel | sim | `app/regras.py`, gate com 7 checagens |
| Consome e emite pelo nucleo | sim | `cliente.onboarding_concluido` entra, `entrega.para_auditar` sai com destino auditor-guardiao |
| Falha fechada | sim | evento desconhecido e entrega invalida bloqueiam com wake |
| Wake so no importante | sim | wake so em reprovacao do gate e falha fechada |
| Autocriacao governada | sim | `scripts/autocriacao.py` existente, teste de auditor diferente passa |
| Teste executavel, dado gravado e relido | sim | 9 testes passando, `test_agente.py` grava e rele no banco |
| Front claro, numero grande, uma acao | parcial | front existe e e limpo, mas e estatico, sem dado real do nucleo nem print comparado |
| Evento de entrega pronta no catalogo | parcial | gate roda via payload `entrega` no evento de onboarding, nao ha evento `entrega.pronta` em `agentes.json`. Dono: arquiteto, com sim do Thomas |
| Publicar site e piloto com cliente real | nao | decisao externa, dono Thomas |

## Testes rodados

Executor proprio, sem pytest na maquina, um processo por casa:
`test_agente.py` 4 de 4 e `test_dominio.py` 5 de 5, total 9 de 9.

## Limites honestos

O gate confere o que o payload declara, nao abre o site, nao ve
foto nem logo de verdade e nao compara print. Quem prova a entrega
no lugar real continua sendo o Auditor Guardiao. Front nao foi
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
