# Arquitetura de agentes com supervisor

Data: 24/12/2026. Decisão de Thomas após falha real: auditor terminou o trabalho e o agente principal ficou parado esperando, sem retomar. Esta regra vale para todo agente, toda casa e toda operação Nyroh, incluindo Raphael e Luiz operando agentes pós entrada.

## Princípio

Um supervisor único manda. Especialistas executam. Auditor confere e devolve ao supervisor, nunca ao vazio. Ninguém entrega sem confirmação de quem recebe. Agente parado sem dono é defeito, não estado normal.

## As 12 leis

1. Supervisor único nomeado por missão, que divide, delega, recebe de volta, decide e relata.
2. Estado único gravado por missão: objetivo, lista mestra, critério de pronto, etapa, dono atual, última atividade, próximo passo, prazo, prova e decisões. Conversa solta não é estado.
3. Toda tarefa nasce com entrada, saída, dono, prazo e prova exigida. Sem os cinco campos, não delega.
4. Passagem só completa com confirmação de quem recebe e registro da troca de dono. Sem confirmação, o dono continua sendo quem passou.
5. Auditor devolve ao supervisor com matriz sim, parcial e não e evidência por item. Supervisor retoma na hora: corrige, delega correção ou relata com decisão e contorno.
6. Vigia de silêncio de 5 minutos. Agente quieto acima disso vira alerta: investigar transcript e arquivos, acordar com instrução concreta ou substituir.
7. Travou, outro retoma do checkpoint, sem recomeçar do zero. Item travado nunca trava a operação inteira.
8. Limite de voltas, tempo e custo por missão. Estourou o teto, parar e relatar sim, parcial e não com evidência, dono da decisão e contorno pronto.
9. Checkpoint em cada etapa: feito, arquivos, prova, matriz, próximo passo e como retomar.
10. Teste de queda obrigatório: simular queda de auditor, de executor e de ferramenta, provando detecção e retomada sem cobrança humana.
11. Painel vivo com fato gravado: quem faz, quem espera quem, o que travou, última atividade e próximo passo com dono.
12. Pronto só com prova no lugar real, tela clicável, dado gravado e relido, print comparado e auditor diferente zerando parcial e não.

## Delegação obrigatória

Missão e porquê, entrada com contexto e fontes, saída exata e onde gravar, dono executor, auditor e quem recebe de volta, prazo e tetos, critério de pronto conferível, prova exigida, proibições e instrução de travar: avisar o supervisor com bloqueio exato e contorno tentado, nunca ficar quieto.

## Devolução obrigatória

Feito com arquivos, matriz sim, parcial e não, prova de cada sim, furos com dono e contorno, próximo passo com dono e o que não foi feito dito sem disfarce.

## Para Raphael e Luiz

Operando agentes na entrega ao cliente, vocês são o supervisor da frente de vocês. Agente quieto, auditor que terminou ou ferramenta que falhou nunca esperam Thomas perceber. Detectou, retomou, corrigiu ou relatou com contorno. Cliente nunca recebe parcial como pronto e nunca fica sem próximo passo com dono e prazo.
