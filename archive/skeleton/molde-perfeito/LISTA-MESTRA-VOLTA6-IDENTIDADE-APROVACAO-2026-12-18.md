# Lista mestra congelada, Frente A volta 6, identidade e aprovacao, 18/12/2026

Construtor corrige e nao audita o proprio trabalho, nao declara completo.
Sem gastar, enviar externo, apagar fora de temporario ou mexer em conta real.
Sem travessao gigante. Grave primeiro.
Auditor anterior fechou 5 sim e 5 parcial.

## Furos a corrigir

1. Identidade: nome e email comparados por apelido, inversao, derivado,
plus, caixa e acento entre aprovador e criador, aprovador e auditor,
auditor e criador, dono e substituto. Id distinto nao apaga contradicao
de nome ou email. Auditor igual a criador reprova promocao e aprovacao.
2. Registro: email ou nome duplicado entre ids diferentes reprova o
registro inteiro, incluindo apelido, inversao, caixa e acento. Arquivo
JSON com chave duplicada reprova em fonte, ids e qualquer nivel
relevante, com parser detectando duplicado, nao o ultimo valor vencendo.
3. Aprovacao: registro ou motivo com negacao, reprovado, ata de
reprovacao, aprovacao negada e nao aprovado reprovam. Data so com
calendario valido, timezone valido e nunca no futuro.
4. Wake e contorno: zero clientes, nao ha clientes e sem dinheiro sao
grave, acordam e sobem risco, consistente com zero vendas, sem receita
e zero sucesso.

## Falso positivo nomeado

Wake com operando normalmente, healthy, all good, idioma portugues,
incidentes 0 e pendencias 0 dorme. Contorno healthy e portugues fica
medio. Fontes stripe.com, www.stripe.com, dashboard.stripe.com,
asaas.com, google analytics 4 e meta business suite aprovam como
entidade conhecida por dominio ou frase exata. Plantao com gravidade
irrelevante, sem importancia, quase nada, desprezivel, rotineira e
trivial cai no substituto. Impacto arquivar documentos internos libera.
Registro com pessoas em tupla, ids em conjunto e arquivo JSON com BOM
aceita se o resto for valido.

## Criterio de pronto

Cada item com teste novo em codigo, prova gravada e relida onde houver
estado, suite completa verde, falso positivo medido nas fixtures e na
amostra do auditor ampliada. Matriz final e prova do construtor, nao
auditoria. Completo so com auditor diferente sondando variantes novas.

Decisoes externas com dono Thomas: ligar conta real, agendar chamador,
gastar, enviar externo, apagar e fechar negocio.
Auditoria: Kael coordenador.

## Matriz desta volta, prova do construtor

Estado honesto: matriz e prova executavel do construtor, nao e
auditoria e nao declara completo. Completo so com auditor diferente
sondando variantes novas fora dos testes do construtor, dono Kael
coordenador.

| Item | Status | Evidencia |
|---|---|---|
| 1 Identidade contraditoria | sim pela prova do construtor | Aprovador por apelido, inversao, caixa e acento, email igual, derivado e plus contra criador e auditor nao promove com id distinto, auditor igual a criador reprova promocao e aprovacao, dono e substituto contraditorios reprovam plantao, distinto real e homonima de sobrenome diferente promovem com fila gravada e relida, gerado idem |
| 2 Registro duplicado e JSON | sim pela prova do construtor | Email duplicado por caixa e plus, nome duplicado por inversao e apelido e email derivado do nome entre ids reprovam registro e plantao, homonima de sobrenome diferente aprova, chave JSON duplicada em fonte, ids, nome, id e nivel aninhado reprova por parser com object_pairs_hook, pessoas em tupla, ids em conjunto e arquivo com BOM aceitam com prova gravada e relida, BOM com chave duplicada reprova |
| 3 Aprovacao negacao e data | sim pela prova do construtor | Registro e motivo com reprovado, ata de reprovacao, aprovacao negada, nao aprovado, sem aprovacao, recusado e indeferido reprovam, 30 de fevereiro, 29 fora de bissexto, offset +99:99, +24:00, +14:01 e -13:00 e data e hora futuras reprovam em registrado_em e quando, bissexto e offset valido aprovam, gerado idem |
| 4 Wake e contorno ausencia grave | sim pela prova do construtor | Zero clientes, nao ha clientes, sem dinheiro, zero vendas, sem receita, zero sucesso e nenhum cliente acordam e sobem risco alto com aprovacao, sem cliente quente segue dormindo e medio |
| 5 Wake benigno | sim pela prova do construtor | Operando normalmente, healthy, all good, idioma portugues, incidentes 0, pendencias 0 e os dois juntos dormem com silencio provado, incidentes 2, pendencias 1, not healthy e nao operando continuam acordando, gerado idem |
| 6 Contorno benigno | sim pela prova do construtor | Healthy, portugues, all good e incidentes e pendencias zero ficam medio sem aprovacao |
| 7 Fontes dominio e frase | sim pela prova do construtor | Stripe.com, www.stripe.com, dashboard.stripe.com, asaas.com, google analytics 4 e meta business suite aprovam, stripe.com falso, subdominio de dominio alheio, evil-stripe.com, frase com qualificador e mesma fonte contida nao aprovam |
| 8 Plantao baixa e impacto | sim pela prova do construtor | Irrelevante, sem importancia, quase nada, desprezivel, rotineira e trivial caem no substituto com prova relida, grave vizinho aciona dono, arquivar documentos internos libera, externo, apagar e anuncio junto travam |
| 9 Falso positivo medido | sim pela prova do construtor | Fixture legitima 67, variacao real 52, amostra ampla 32 e amostra do auditor ampliada 86, todas taxa zero em medir_falso_positivo |

Prova: 19 testes novos em
maos-p0/tests/test_volta6_identidade_aprovacao_2026_12_18.py, suite
completa com 364 testes verdes, QA do manifesto bom aprovando e do
ruim reprovando, prova gravada e relida em autocriacao e plantao.
