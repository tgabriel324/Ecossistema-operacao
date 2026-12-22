# Relatorio frente B, Gestor de trafego

Data: 19/12/2026. Teto maximo de 3 voltas, grave primeiro,
parcial nunca vira pronto. Nada gasto, nada enviado externo,
nada apagado, nenhuma conta real mexida. Sem travessao gigante.

## Matriz sim, parcial, nao

| Item da lista mestra | Estado | Evidencia |
|---|---|---|
| Casa propria, front, banco, fila, script | sim | estrutura existente preservada, front/index.html, estado/banco.db, fila/fila.jsonl, scripts/vigia.py e autocriacao.py |
| Regra de dominio executavel | sim | app/regras.py, tracking antes de midia, teto e custo maximo obrigatorios, matar manter escalar por custo por contato qualificado, fadiga, native recusado para local pequeno |
| Gastar exige aprovacao do Thomas | sim | testar, manter, escalar e campanha pausada carregam acao gastar, runtime bloqueia sem sim registrado. Matar e pausar nao gastam |
| Evento pelo nucleo gravado e relido | sim | testes/test_agente.py 4 testes OK, decisao gravada e relida no banco da casa |
| Falha fechada | sim | desconhecido, malformado e numero negativo bloqueiam com wake e sem emitir |
| Wake so no importante | sim | manter teste nao acorda, matar, pausar e escalar acordam |
| Autocriacao governada auditor diferente | sim | test_agente prova promocao recusada com auditor igual ao construtor |
| Front claro, numero grande, uma acao, exemplo marcado | parcial | front estatico de exemplo, sem gasto real, sem fila de fogo, sem print comparado nesta frente |
| Conta real, BM, Google, Meta, verba real | nao, decisao externa | dono Thomas, nada gasto, nenhuma conta mexida |

## Evidencias de teste

12 testes de dominio OK, 4 testes de agente OK. Escala so com CRM confirmando, custo 120/4 igual a 30 dentro do maximo 50, matar no teto sem qualificado e acima de 1,5x o maximo com amostra.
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
