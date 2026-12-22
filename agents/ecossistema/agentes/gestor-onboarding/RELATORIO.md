# Relatorio frente B, Gestor de onboarding

Data: 19/12/2026. Teto maximo de 3 voltas, grave primeiro,
parcial nunca vira pronto. Nada gasto, nada enviado externo,
nada apagado, nenhuma conta real mexida. Sem travessao gigante.

## Matriz sim, parcial, nao

| Item da lista mestra | Estado | Evidencia |
|---|---|---|
| Casa propria, front, banco, fila, script | sim | estrutura existente preservada |
| Regra de dominio executavel | sim | app/regras.py, checklist de 7 ativos, progresso, proximo passo um por vez, prazo de 48h |
| Acesso oficial sem senha | sim | senha, variacao senha_cliente e codigo de verificacao recusados em qualquer nivel, valor nunca ecoado. Furo apontado pela auditoria da frente C e corrigido nesta volta com teste |
| Cliente dono da BM e dos ativos | sim | titularidade Nyroh, Thomas ou agencia reprova e pede correcao para parceiro revogavel |
| Admin total so excecao formal | sim | exige contrato, autorizacao registrada e plano de devolucao |
| Recebido exige evidencia | sim | sem evidencia conferida nao conclui, parcial nunca vira concluido |
| Evento pelo nucleo gravado e relido | parcial | testes/test_dominio.py 11 OK, mas test_agente.py quebra fora desta casa no publicar do nucleo, tabela eventos com 10 colunas e insert de 8 valores, nucleo em edicao de escala pelo coordenador. Dono coordenador |
| Falha fechada | sim | desconhecido e malformado bloqueiam com wake |
| Front claro, numero grande, uma acao, exemplo marcado | parcial | front estatico de exemplo, link guiado real e a peca existente em ~/workspace/gestor-onboarding/, nao publicado aqui |
| Publicar link, ID oficial Nyroh, cliente real | nao, decisao externa | dono Thomas, nada enviado a cliente |

## Evidencias de teste

11 testes de dominio OK. Completo com evidencia conclui e emite cliente.onboarding_concluido, recusado escala, atraso acima de 48h escala.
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
