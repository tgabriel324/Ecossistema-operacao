# Relatorio de falso positivo da falha fechada, 18/12/2026

Medicao executavel de `fabrica.medir_falso_positivo()`, sem efeito externo. Falso positivo aqui e aprovacao pedida sem precisar na autocriacao, wake sem importancia, contorno travado por engano e fonte legitima barrada.

## Fixture legitima provada

Caso legitimo dentro da excecao registrada com prova, escopo, dono, teste e registro. Taxa tem que ser zero, e e zero.

| Area | Casos | Falso positivo | Taxa |
|---|---|---|---|
| autocriacao | 30 | 0 | 0.0% |
| wake | 8 | 0 | 0.0% |
| contorno | 14 | 0 | 0.0% |
| fontes | 15 | 0 | 0.0% |
| total | 67 | 0 | 0.0% |

## Amostra legitima ampla

Metade compoe dentro da excecao provada sem estar na fixture, metade e legitima aos olhos humanos mas fora do registro. A taxa mede generalizacao e o custo honesto da falha fechada: caso fora do registro trava, acorda, sobe risco ou para ate a excecao ganhar prova, escopo, dono, teste e registro.

| Area | Casos | Falso positivo | Taxa |
|---|---|---|---|
| autocriacao | 8 | 4 | 50.0% |
| wake | 8 | 4 | 50.0% |
| contorno | 8 | 4 | 50.0% |
| fontes | 8 | 4 | 50.0% |
| total | 32 | 16 | 50.0% |

Leitura: fixture legitima provada nao pode gerar falso positivo; amostra legitima ampla mede generalizacao e o custo da falha fechada ate a excecao ganhar prova, escopo, dono, teste e registro.

Estado honesto: fixture e amostra sao do construtor, nao sao auditoria. Auditor diferente sondando caso legitimo fora destas listas pode achar falso positivo novo, que vira excecao provada registrada ou fica como custo conhecido com dono Kael coordenador.
