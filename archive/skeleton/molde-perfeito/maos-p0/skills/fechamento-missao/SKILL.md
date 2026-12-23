# Skill fechamento-missao

Camada: nucleo-universal. Procedimento independente de projeto, cliente e nicho.

## Objetivo
Fechar qualquer missao com prova verificavel, matriz honesta e proximo passo com dono, sem vender parcial como pronto.

## Entrada
Missao, criterio de pronto, blackboard, artefatos, provas, trace, custo e bloqueios abertos.

## Saida
Relatorio de fechamento com sim, parcial e nao por item, evidencia por item, custo por sucesso verificado e dono do que falta.

## Fontes
Blackboard da missao, estado relido no servidor, arquivos entregues, trace e auditoria independente.

## Passos
Conferir lista mestra item a item, reler estado real, rodar QA objetivo, separar sim, parcial e nao, registrar custo e dono do restante.

## Travas
Parcial nunca vira pronto. Quem executou nao fecha o proprio item critico. Sem prova relida, item nao fecha como sim.

## Prova
Matriz com evidencia clicavel ou relida por item, trace da missao e leitura de volta do estado final.

## Metrica
Itens sim sobre total, erro repetido, tempo de fechamento e custo por sucesso verificado.

## Quando nao usar
Quando a missao ainda esta em exploracao sem criterio de pronto congelado, primeiro congelar criterio e lista mestra.
