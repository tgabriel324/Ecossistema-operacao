# Auditoria frente C sobre frente B, olho de dono

Data: 19/12/2026, estado encontrado entre 04:25 e 04:27 UTC.
Auditoria somente leitura, nenhuma casa da frente B foi editada.
A frente B ainda estava editando durante a auditoria: as quatro
casas ganharam `testes/test_dominio.py` e aprofundaram
`app/regras.py` nesse intervalo, e nenhuma tinha `RELATORIO.md`
ate o fechamento. Esta auditoria vale para o estado encontrado,
nao para o que a frente B entregar depois.

Metodo: leitura de README, `app/regras.py` e lista de testes, mais
sonda de `decidir(evento)` em memoria com caso bom, caso ruim e
evento desconhecido, sem gravar nada nas casas auditadas. Testes da
frente B nao foram executados por esta auditoria, porque
`test_agente.py` grava no banco e na fila da casa auditada.

## Matriz por casa

| Casa | Regra de dominio | Teste de dominio | Falha fechada | Relatorio | Escala |
|---|---|---|---|---|---|
| gestor-trafego | sim, 249 linhas | sim, 12 testes escritos | sim na sonda | nao ainda | parcial |
| gestor-cliente | sim, 332 linhas | sim, 13 testes escritos | sim na sonda | nao ainda | parcial |
| gestor-onboarding | sim, 231 linhas | sim, 11 testes escritos | parcial, ver furo da senha | nao ainda | parcial |
| funil-oferta | sim, 267 linhas | sim, 11 testes escritos | sim na sonda | nao ainda | parcial |

## O que esta bom, com evidencia

- Gestor de trafego: sem tracking provado nao testa criativo,
  decisao `preparar_tracking_antes_de_midia` com lista do que
  falta. Escalar e testar carregam `acao: gastar`, entao o nucleo
  bloqueia sem o sim do Thomas. Matar e pausar nao gastam e nao
  pedem aprovacao, direcao segura para o dinheiro.
- Gestor de cliente: rascunho nasce com `enviar: false` e
  `exige_aprovacao_para_enviar: true`. Janela de 24 horas fechada
  manda para lista de ligacao do Thomas, sem texto livre.
- Gestor de onboarding: checklist de ativos com status, evidencia
  conferida, metodo e dono. Senha na chave exata `senha` e
  recusada com pedido de acesso oficial.
- Funil e oferta: objecao com menos de 3 repeticoes nao muda copy,
  um caso nao e padrao. Benchmarking sem concorrente real com capa
  nao aprova criativo.
- As quatro casas falham fechadas em evento desconhecido, com wake
  e sem emitir nada.

## Furos e perguntas, grave primeiro

1. Onboarding, seguranca: a recusa de senha olha chaves exatas
   como `senha` e `codigo_verificacao`. Na sonda, payload com
   `senha_cliente` passou e abriu o link guiado normalmente.
   Variacao de nome de chave nao pode virar porta para senha de
   cliente entrar no sistema. Dono: frente B.
2. Escala nas quatro casas: nenhuma regra de dominio da frente B
   declara limite de lote, retry ou dead letter, e nao ha prova de
   carga. Fila duravel, dedup e idempotencia dependem do nucleo,
   que estava em edicao pelo coordenador durante a auditoria, com
   `publicar` falhando por tabela eventos de 10 colunas e insert
   de 8 valores. Sem prova de carga, nenhuma casa da frente B esta
   pronta para milhares. Dono: coordenador, com a frente B
   declarando o estado no relatorio de cada casa.
3. Relatorio ausente: sem `RELATORIO.md` com matriz sim, parcial,
   nao, a frente B ainda nao entregou a prova escrita. Parcial
   nunca vira pronto. Dono: frente B.
4. Destinos divergentes entre frentes: trafego e cliente ja tem
   `acesso.pendente` e `oferta.atualizada` em `DESTINOS`, outras
   casas nao. Evento emitido sem destino cai no nucleo sem dono.
   Dono: arquiteto, unificar o catalogo.
5. Front fogo primeiro: os fronts das quatro casas sao limpos, com
   numero grande, uma acao e exemplo marcado, mas estaticos, sem
   fila de fogo real. Nao foram conferidos em tela por esta
   auditoria. Parcial ate print aberto comparado. Dono: frente B.

## Veredito

Frente B em construcao forte, regra de dominio real nas quatro
casas, mas ainda parcial: falta relatorio com matriz, fechar o
furo da variacao de chave de senha, unificar destinos e provar
escala com carga. Nada aqui foi corrigido pela frente C, por
regra de dono unico de escrita.
