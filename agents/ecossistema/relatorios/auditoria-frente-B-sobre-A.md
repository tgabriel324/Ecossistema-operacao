# Auditoria frente B sobre frente A, olho de dono

Data: 19/12/2026, estado encontrado as 04:27 UTC.
Auditoria somente leitura, nenhuma casa da frente A foi editada.
A frente A ainda estava editando durante a auditoria: arquivos
das quatro casas com horario de 04:25 e 04:26 UTC, testes de
dominio ja presentes, nenhum RELATORIO.md ainda nas quatro
casas. Esta auditoria vale para o estado encontrado, nao para
o que a frente A entregar depois.

Metodo: leitura de README e app/regras.py, contagem de testes
escritos e sonda de decidir(evento) em memoria com payload
vazio, evento desconhecido e evento malformado, sem gravar
nada nas casas auditadas. Testes da frente A nao foram
executados por esta auditoria, porque test_agente.py grava no
banco e na fila da casa auditada. Contagem de teste escrito
nao e prova de teste passando.

## Matriz por casa

| Casa | Regra de dominio | Teste de dominio escrito | Falha fechada na sonda | Relatorio | Escala |
|---|---|---|---|---|---|
| arquiteto | sim, 210 linhas | sim, 7 testes | sim | nao ainda | parcial |
| auditor-guardiao | sim, 183 linhas | sim, 7 testes | sim | nao ainda | parcial |
| operacao-fila | sim, 257 linhas | sim, 8 testes | sim | nao ainda | parcial |
| dados-aprendizado | sim, 245 linhas | sim, 8 testes | sim | nao ainda | parcial |

## O que esta bom, com evidencia

- Arquiteto: payload vazio reprova a especificacao sem criar
  agente, decisao reprovar_especificacao_sem_criar_agente.
  Pelos nomes de teste, sem dono, limite ou metrica reprova,
  teto acima de 3 voltas e auditor igual ao construtor
  reprovam, erro repetido so promove script com prova e
  auditor diferente. E o governo que Thomas pediu.
- Auditor Guardiao: payload vazio reprova a entrega e emite
  entrega.reprovada, nunca aprova no escuro. Pelos nomes de
  teste, imagem quebrada, arquivo vazando, parcial como pronto
  e sem print reprovam. Olho de dono de verdade.
- Operacao e fila: entrega reprovada volta para correcao com
  dono e prazo e emite tarefa.atribuida. Pelos nomes de teste,
  fila calcula SLA, gargalo e fogo, fila saudavel nao acorda,
  gasto sem conversao no teto e fogo sem pausar sozinho.
  Wake so no fogo esta na regra, nao so no texto.
- Dados e aprendizado: lead incompleto registra sem
  correlacionar e sem acordar, prova sem fonte reprova.
  Pelos nomes de teste, amostra pequena nao promove e
  correlacao so com celula com amostra. Nao inventa sinal,
  que e o risco numero um desta casa.
- As quatro casas falham fechadas em evento desconhecido e
  malformado, com wake e sem emitir nada. DESTINOS com 26
  entradas nas quatro, mais completo que o catalogo inicial.

## Furos e perguntas, grave primeiro

1. Escala e nucleo, grave: durante esta auditoria o nucleo
   estava em edicao de escala pelo coordenador e o publicar
   quebrava com tabela eventos de 10 colunas e insert de 8
   valores. Isso derruba test_agente de qualquer casa que
   emite evento, nas frentes B e A. Fila duravel, dedup,
   idempotencia, limite de lote, retry, dead letter, backup
   e rollback dependem do nucleo e do runtime. Sem prova de
   carga com centenas de milhares de eventos exemplo marcado,
   nenhuma casa da frente A esta pronta para milhares.
   Dono: coordenador.
2. Relatorio ausente: sem RELATORIO.md com matriz sim,
   parcial, nao e evidencias, a frente A ainda nao entregou
   a prova escrita. Parcial nunca vira pronto. Dono: frente A.
3. Operacao e fila, pergunta de dono: gasto.sem_conversao
   com payload vazio respondeu bloquear_e_acordar_dono, sem
   emitir fogo.alerta. Se o evento chegar sem numero, o fogo
   acorda o dono, o que e seguro, mas nao entra na fila como
   fogo nomeado. Confirmar se e intencional ou se fogo sem
   numero tambem merece fogo.alerta com lacuna declarada.
   Dono: frente A.
4. Front fogo primeiro: os fronts das quatro casas tem titulo
   certo e exemplo marcado, mas nao foram conferidos em tela
   por esta auditoria e parecem estaticos, sem fila de fogo
   real. Parcial ate print aberto comparado com a referencia.
   Dono: frente A.
5. Destinos divergentes entre frentes: frente A tem 26
   destinos, frente B tem 23, catalogo inicial tinha 21.
   Evento emitido sem destino cai no nucleo sem dono.
   Unificar o catalogo num lugar so. Dono: arquiteto, com
   aprovacao do coordenador, porque mexe em todas as casas.

## Veredito

Frente A em construcao forte, regra de dominio real e falha
fechada nas quatro casas no estado encontrado, mas ainda
parcial: falta relatorio com matriz, prova de teste executado
conferida por auditor, front conferido em tela e prova de
carga de escala. Nada aqui foi corrigido pela frente B, por
regra de dono unico de escrita.
