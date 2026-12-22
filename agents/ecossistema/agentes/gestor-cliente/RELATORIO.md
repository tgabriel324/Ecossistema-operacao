# Relatorio frente B, Gestor de cliente

Data: 19/12/2026. Teto maximo de 3 voltas, grave primeiro,
parcial nunca vira pronto. Nada gasto, nada enviado externo,
nada apagado, nenhuma conta real mexida. Sem travessao gigante.

## Matriz sim, parcial, nao

| Item da lista mestra | Estado | Evidencia |
|---|---|---|
| Casa propria, front, banco, fila, script | sim | estrutura existente preservada |
| Regra de dominio executavel | sim | app/regras.py classifica preco, caro, desconto, vou pensar, objecao, aceite, como funciona, sem interesse e pergunta se e humano |
| Rascunho sem enviar | sim | toda decisao com enviar igual a false e exige aprovacao para enviar, nenhum teste autoriza envio sozinho |
| Honesto, nunca afirma ser humano | sim | sinal humano responde gestor digital supervisionado e oferece Thomas |
| Janela 24h e horario | sim | janela fechada vira lista de ligacao do Thomas, depois das 20h30 agenda dia util |
| Objecao repetida para funil | sim | 3 repeticoes emitem objecao.repetida |
| Evento pelo nucleo gravado e relido | parcial | testes/test_dominio.py 13 OK, mas test_agente.py quebra fora desta casa no publicar do nucleo, tabela eventos com 10 colunas e insert de 8 valores, nucleo em edicao de escala pelo coordenador. Dono coordenador |
| Falha fechada | sim | desconhecido, malformado e sem texto bloqueiam sem inventar fala de cliente |
| Front claro, numero grande, uma acao, exemplo marcado | parcial | front estatico de exemplo, sem conversa real, sem fila de fogo |
| Enviar a cliente real, fechar negocio | nao, decisao externa | dono Thomas, nada enviado, aceite nao emite cliente.fechou sozinho |

## Evidencias de teste

13 testes de dominio OK. Quente de preco e caro vira audio do Thomas com call de 10 minutos, vou pensar follow-up leve sem wake, desconto so com Thomas, sem consentimento nao aborda, sem interesse encerra.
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
