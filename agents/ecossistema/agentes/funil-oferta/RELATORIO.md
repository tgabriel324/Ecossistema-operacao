# Relatorio frente B, Funil e oferta

Data: 19/12/2026. Teto maximo de 3 voltas, grave primeiro,
parcial nunca vira pronto. Nada gasto, nada enviado externo,
nada apagado, nenhuma conta real mexida. Sem travessao gigante.

## Matriz sim, parcial, nao

| Item da lista mestra | Estado | Evidencia |
|---|---|---|
| Casa propria, front, banco, fila, script | sim | estrutura existente preservada |
| Regra de dominio executavel | sim | app/regras.py, objecao repetida vira copy e script por classe, benchmarking em camadas com capa real |
| Objecao repetida vira copy | sim | 3 ou mais repeticoes emitem oferta.atualizada com angulo, script, onde entra e teste A/B. Menos que 3 registra e observa |
| Sem promessa garantida nem prova inventada | sim | claim garantido reprova, sem prova declara lacuna e manda coletar prova real |
| Preco nao baixa por copy | sim | objecao de preco vira copy de valor e escopo, mudanca de preco exige Thomas |
| Benchmarking capa real e camadas | sim | anuncio, pagina, oferta e prova obrigatorias, capa falsa, arquivo vazando e camada faltando nao aprovam criativo |
| Evento pelo nucleo gravado e relido | sim | testes/test_agente.py 4 testes OK |
| Falha fechada | sim | desconhecido, malformado, objecao sem texto e benchmarking sem concorrente bloqueiam ou nao aprovam |
| Front claro, numero grande, uma acao, exemplo marcado | parcial | front estatico de exemplo, sem benchmarking real navegavel nesta casa, sem print comparado |
| Publicar copy, oferta ou criativo real | nao, decisao externa | dono Thomas, nada publicado, criativo aprovado ainda exige aprovacao para gastar no gestor de trafego |

## Evidencias de teste

11 testes de dominio OK, 4 testes de agente OK. Benchmarking completo com capa real e angulo proprio emite criativo.aprovado, sem angulo nao copia concorrente.
Comando por casa, processo separado: importar
testes/test_dominio.py e testes/test_agente.py e rodar cada
funcao test_. Dominio verde nas 4 casas da frente B, 47 testes.

## Escala, enxurrada de clientes

- Decisao pura: sim. `decidir(evento)` e deterministica,
  idempotente, sem efeito colateral e sem mutar o evento, provado
  em lote de 2.000 eventos com 1 item quebrado no meio, que falha
  fechado sem travar o lote e vira candidato a dead letter.
  Wake so no fogo, caso calmo nao acorda ninguem.
- Fila duravel, dedup, idempotencia de evento, limite de lote,
  retry com espera, dead letter, script barato vigia, backup e
  rollback com prova gravada e relida: parcial. Sao travas do
  nucleo e do runtime, em implementacao pelo coordenador nesta
  mesma janela. Esta casa nao edita nucleo nem gerador.
- Front fogo primeiro: parcial. Front atual e limpo, numero
  grande, uma acao e exemplo marcado, mas estatico, sem fila de
  fogo real ligada. Print aberto comparado ainda nao feito
  nesta frente.
- Prova de carga com centenas de milhares de eventos exemplo
  marcado: nao ainda nesta casa, dono coordenador. Sem essa
  prova, esta casa nao esta pronta para milhares, e ninguem
  deve chamar de pronta para enxurrada.
- Auditor diferente: sim, auditoria da frente C sobre a frente B
  em relatorios/auditoria-frente-C-sobre-B.md, olho de dono,
  somente leitura. Furo apontado nela foi corrigido quando era
  desta frente, ver evidencias.

## Limites honestos

Regra de dominio provada em teste local nao prova operacao viva
com cliente, conta ou dinheiro real. Isso e decisao externa com
dono Thomas, piloto supervisionado, e so depois a matriz pode
fechar o resto.
