# Auditoria frente A sobre frente C, olho de dono

Data: 19/12/2026, estado encontrado entre 04:26 e 04:27 UTC.
Casas auditadas somente leitura: producao-premium, reputacao,
financeiro-cobranca e suporte-sucesso. Nenhum arquivo de casa
alheia foi editado. Teste que grava em casa alheia nao foi rodado,
a prova veio de leitura de `app/regras.py`, `RELATORIO.md` e
sondagem pura de `decidir(evento)` em memoria.
A frente C ja tinha regra aprofundada, teste de dominio e relatorio
com matriz e secao de escala quando auditei. O nucleo estava em
edicao do coordenador nas duas rodadas da raiz, tabela eventos com
10 colunas e publicar com 8 valores, derrubando 6 casas que emitem
evento, incluindo producao-premium e reputacao. Isso e do nucleo,
nao da frente C. Dono: coordenador.
Veredito geral: frente C forte em regra de dominio e honesta nos
limites, reprovada como pronta pelo olho de dono enquanto os furos
graves abaixo existirem. Parcial nao vira pronto.

## Furos graves, em ordem

1. Producao emite entrega para auditar antes de produzir.
   `cliente.onboarding_concluido` com payload vazio emite
   `entrega.para_auditar`, sondagem provou. O auditor recebe
   entrega vazia, reprova, e a fila ganha correcao de algo que
   nunca foi produzido. Abertura de producao tem que emitir nada
   ou evento proprio de producao aberta.
2. Reputacao emite prova sem prova. `site.publicado` sem nota nem
   total emite `prova.nova`, sondagem provou, contra a propria
   regra da casa de que prova so emite quando avaliacao real
   chegar. Dados recebe prova inventada e reprova sem fonte, o
   sinal morre no caminho.
3. Evento malformado quebra nas 4 casas. `decidir("texto")` levanta
   AttributeError nas quatro, sondagem provou. O relatorio de cada
   casa diz falha fechada sim, mas so para payload malformado e
   evento desconhecido. Em enxurrada, um evento torto derruba o
   consumo em vez de ir para dead letter com wake.
4. Alertas sem destino. `reputacao.alerta`, `inadimplencia.alerta`
   e `renovacao.pronta` nao existem em `DESTINOS` e caem sem
   destino no nucleo. As tres casas declaram parcial com dono
   arquiteto, honesto, mas alerta de inadimplencia e de reputacao
   sem destino e fogo que ninguem recebe.
5. Gate de producao aprova sem SEO e GEO declarados. Entrega com
   12 secoes, foto e logo, sem `seo_completo` e sem `geo_completo`,
   passa no gate, sondagem provou, porque so o falso explicito
   reprova. Site premio sem SEO declarado nao e site premio.

## Parciais nomeados, dono na frente C salvo onde dito

- Producao: gate confere declaracao, nao abre site, nao ve foto
  nem logo, secoes e fotos aceitam numero solto. A casa declara o
  limite, parcial honesto. `site.publicado` esta no catalogo mas
  nenhuma regra emite, publicar nao tem trava executavel nesta
  casa. Front estatico sem fogo primeiro.
- Reputacao: conta de nota correta e praticas proibidas bloqueadas,
  ponto forte. Borda errada: nota 0 com total 0 sai como nota na
  alvo e emite prova, sondagem provou. Avaliacao 4 e 5 emite prova
  sem fonte nem amostra, dados reprova e o aprendizado nao anda.
- Financeiro: margem e regua de cobranca sao o melhor da frente,
  fechamento sempre com acao para o nucleo. Imposto ausente vira
  zero e infla a margem, sondagem deu 90 por cento de margem sem
  imposto declarado, contra a propria promessa de nao inventar
  custo. `pagamento.confirmado` nunca e emitido, entao o check-in
  do suporte nunca dispara por aqui, a casa declara parcial.
  Suspensao carrega acao de fechar negocio, bloqueia, mas o nome
  da acao mente sobre o que se aprova.
- Suporte: score com pesos declarados, dono e prazo por faixa,
  bom. Cliente insatisfeito sem outro sinal fica score 25, sem
  wake e prazo de 168 horas, sondagem provou. Insatisfacao
  declarada esperando 7 dias sem acordar ninguem e risco de
  cancelamento virando cancelamento. Pesos sem calibracao com
  dado real, declarado, parcial.
- Escala nas 4: relatorios honestos, fila duravel parcial, dedup
  parcial, lote retry e dead letter nao com dono coordenador,
  front fogo primeiro parcial, backup e rollback parcial, prova
  de carga nao. Concordo com a matriz deles, nenhuma casa da
  frente C esta pronta para milhares e eles nao chamam pronta.

## Matriz da auditoria

| Casa | Regra de dominio | Falha fechada | Emite com destino | Front | Escala honesta | Veredito |
|---|---|---|---|---|---|---|
| producao-premium | parcial, gate sem SEO declarado passa | nao, malformado quebra | nao, emite entrega vazia ao auditor | parcial estatico | sim | reprovada ate corrigir 1, 3 e 5 |
| reputacao | sim, conta e anti fraude | nao, malformado quebra | nao, prova sem prova e alerta sem destino | parcial estatico | sim | reprovada ate corrigir 2, 3 e 4 |
| financeiro-cobranca | sim, margem e regua | nao, malformado quebra | parcial, alerta sem destino e confirmado nunca emite | parcial estatico | sim | reprovada ate corrigir 3 e 4 |
| suporte-sucesso | sim, score com dono e prazo | nao, malformado quebra | parcial, renovacao sem destino | parcial estatico | sim | reprovada ate corrigir 3 e 4 |

## O que esta bom e nao pode regredir

- Review gating, avaliacao falsa e incentivo por nota bloqueados
  na reputacao, sem promessa de primeiro lugar.
- Financeiro nunca fecha nem suspende sem sim do Thomas, e diz que
  preparar nao e enviar.
- Suporte prepara recuperacao e nao promete desconto nem
  cancelamento.
- Producao reprova preco no site, foto de print ou mockup, logo
  ausente e travessao gigante.
- Os 4 relatorios declaram parcial e nao com dono, sem vender
  pronto. Isso e o padrao certo.

## Proxima volta sugerida, dono frente C

Corrigir os 5 graves nesta ordem, com teste de dominio para cada
um: abertura sem emitir, prova so com avaliacao real, malformado
falhando fechado nas 4, destinos dos alertas combinados com o
arquiteto, gate exigindo SEO e GEO declarados. Depois a frente A
reaudita. Piloto real, conta real e publicar seguem decisao
externa, dono Thomas.
