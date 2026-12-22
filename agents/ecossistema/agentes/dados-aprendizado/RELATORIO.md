# Relatorio, Dados e aprendizado, frente A

Data: 19/12/2026. Teto de 3 voltas, 1 volta usada. Sem gastar, sem
enviar externo, sem apagar, sem conta real. Sem travessao gigante.

## O que foi aprofundado

`app/regras.py` deixou de promover prova e correlacionar risco para
qualquer payload. Agora lead quente sem nicho, oferta ou origem
registra incompleto sem correlacionar, e qualidade ausente sai como
nao informada, nunca inventada. Prova so promove com fonte e
amostra minima de 30, com taxa acompanhada do n e do intervalo de
Wilson de 95 por cento. Amostra pequena guarda como sinal fraco e
diz quantos faltam. Risco correlaciona celulas nicho, oferta e
objecao a partir de celulas agregadas ou registros, taxa so existe
em celula com amostra minima, celula pequena entra marcada
insuficiente sem taxa, e `mercado.sinal` so sai com celula pelo
menos 10 pontos acima da taxa base. Numero impossivel, como
fechamento maior que a amostra, falha fechada. Acao sensivel
propaga o campo `acao` para o nucleo. `DESTINOS` mantido e
completado onde o destino saia vazio, `aprendizado.promovido` para
funil-oferta.

`testes/test_dominio.py` novo: caso bom, amostra pequena, sem
fonte, sem separacao, falha fechada e escala.

## Matriz

| Item | Estado | Evidencia ou dono |
|---|---|---|
| Casa propria, front, banco, fila, scripts, cerebro | sim | estrutura existente, front com exemplo marcado |
| Regra de dominio executavel | sim | `app/regras.py`, amostra minima, Wilson, correlacao por celula |
| Consome e emite pelo nucleo | parcial | decisao emite com destino e esta casa passou na rodada da raiz, mas o nucleo estava em edicao do coordenador e casas que emitem cairam, tabela eventos com 10 colunas e publicar com 8 valores. Dono: coordenador |
| Falha fechada | sim | numero impossivel, malformado, desconhecido e acao sensivel bloqueiam |
| Wake so no importante | sim | aprendizado e sinal sem wake, prova sem fonte acorda |
| Autocriacao governada | sim | script da casa exige auditor diferente, teste existente |
| Teste executavel, dado gravado e relido | parcial | dominio 8 de 8, incluindo 60 mil registros agregados, e `test_agente.py` OK na raiz. `test_dominio.py` fora do `rodar_todos.py`. Dono: coordenador |
| Front claro, numero grande, uma acao, fogo primeiro | parcial | front limpo e estatico, sem correlacao real na tela, sem print comparado nesta volta. Dono: frente A, proxima volta com imagem primeiro |
| Amostra minima de 30 por celula | parcial | trava honesta contra numero inventado, mas pode demorar a fechar em nicho pequeno. Calibrar com dado real. Dono: Thomas com a frente A |
| Dado real de cliente e piloto | nao | decisao externa, dono Thomas |

## Escala, enxurrada de clientes

Sem prova de carga, nao se chama pronto para milhares.

| Trava | Estado | Evidencia ou dono |
|---|---|---|
| Fila duravel, dedup, idempotencia | parcial | agregacao pura e deterministica sobre o lote recebido. Dedup de evento repetido e do nucleo, sem ele lead repetido infla amostra. Dono: coordenador |
| Script barato, wake so no fogo | sim | sinal e aprendizado sem wake, so prova sem fonte acorda, testes |
| Limite de lote, retry, dead letter | nao | lote gigante de registros entra inteiro na memoria nesta regra. Limite de lote e do nucleo e do runtime. Dono: coordenador |
| Front fogo primeiro | parcial | front estatico sem celula critica real. Dono: frente A |
| Backup, rollback, prova gravada e relida | parcial | runtime grava e rele a decisao, prova promovida carrega fonte e n. Backup e rollback sem prova. Dono: coordenador |
| Auditor diferente | sim | autocriacao da casa exige auditor diferente, auditoria desta casa por outra frente |
| Prova de carga | nao | 60 mil registros em memoria e sanidade, nao prova para centenas de milhares de eventos na fila. Dono: coordenador |

## Limites honestos

Correlacao nao e causa, e a regra diz isso ao exigir amostra e
intervalo. Sem dedup do nucleo, amostra pode contar o mesmo cliente
duas vezes. Nenhum numero real de cliente entrou nesta volta, tudo
exemplo marcado nos testes.
