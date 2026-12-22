# Relatorio, Financeiro e cobranca, frente C

Data: 19/12/2026. Teto de 3 voltas respeitado, 1 volta usada.
Sem gastar, sem enviar externo, sem apagar, sem conta real.

## O que foi aprofundado

`app/regras.py` ganhou margem e regua executaveis, mantendo a
interface `decidir(evento)` com `decisao`, `emite`, `wake`, `acao`
opcional e `DESTINOS` intactos:

- `margem_por_cliente(payload)`: receita mensal menos horas
  humanas, ferramentas e imposto estimado. Verba de anuncio fica
  fora, cliente paga direto a plataforma. Sem custo real no
  payload, margem retorna nao calculada, custo nao e inventado;
- `cliente.fechou` sempre carrega `acao: fechar_negocio`, entao o
  nucleo bloqueia sem aprovacao registrada do Thomas. Margem
  negativa vira alerta de prejuizo, margem abaixo de 30% vira
  alerta de margem fina, antes de qualquer contrato;
- regua de cobranca por dias de atraso: dia 0 lembrete leve sem
  wake, 1 a 3 lembrete, 4 a 7 cobranca firme com wake, 8 a 15
  ligacao do dono, mais de 15 inadimplencia grave com proposta de
  suspensao carregando `acao: fechar_negocio`;
- preparar nao e enviar: envio externo exige aprovacao, clique no
  dinheiro e sempre do Thomas.

`testes/test_dominio.py` novo, com caso bom, caso ruim e falha
fechada. Conta conferida a mao: R$ 1.000 menos R$ 240 de humano,
R$ 80 de ferramenta e R$ 100 de imposto, margem de R$ 580, 58%.

## Matriz

| Item da lista mestra | Estado | Evidencia |
|---|---|---|
| Casa propria, front, banco, fila, scripts, cerebro | sim | estrutura existente da casa, front com exemplo marcado |
| Regra de dominio executavel | sim | `app/regras.py`, margem e regua em 5 faixas |
| Consome e emite pelo nucleo | parcial | `inadimplencia.alerta` nao existe em `DESTINOS`, cai sem destino no nucleo. `pagamento.confirmado` esta no catalogo mas nenhuma regra emite ainda. Dono: arquiteto |
| Falha fechada em fechar negocio | sim | toda decisao de fechamento e suspensao carrega `acao: fechar_negocio` |
| Wake so no importante | sim | lembrete leve sem wake, wake a partir de 4 dias de atraso e em margem ruim |
| Autocriacao governada | sim | `scripts/autocriacao.py` existente, teste de auditor diferente passa |
| Teste executavel, dado gravado e relido | sim | 9 testes passando, `test_agente.py` grava e rele no banco |
| Front claro, numero grande, uma acao | parcial | front existe e e limpo, mas e estatico, sem recebido nem margem reais, sem print comparado |
| Gateway, contrato, nota fiscal, CNPJ | nao | decisao externa, dono Thomas |

## Testes rodados

Executor proprio, sem pytest na maquina, um processo por casa:
`test_agente.py` 4 de 4 e `test_dominio.py` 5 de 5, total 9 de 9.

## Limites honestos

Margem depende de custo declarado no payload, custo da hora humana
real ainda e decisao externa em aberto. Nenhuma cobranca foi
enviada e nenhum contrato foi gerado de verdade. Front nao foi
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
