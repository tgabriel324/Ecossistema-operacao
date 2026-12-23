# Lista mestra congelada, Frente A volta 2, auditor 4 sim 6 parcial, 18/12/2026

Construtor corrige e nao audita o proprio trabalho, nao declara completo.
Sem gastar, enviar externo, apagar fora de temporario ou mexer em conta real.
Sem travessao gigante. Grave primeiro.

## Furos a corrigir

1. Autocriacao: interno qualifica so objeto vizinho. Objeto fronteira nao
qualificado internamente no mesmo impacto trava. Segmentos com e ou virgula
avaliados separados, um segmento sensivel trava tudo. Casos do auditor:
criar relatorio interno anuncio, atualizar cadastro interno anuncio,
preparar rascunho interno comando, criar documento interno email,
atualizar painel interno cadastro, organizar lista interna pagina,
relatorio interno anuncio criado, anuncio interno relatorio criado,
criar relatorio interno e anuncio, atualizar relatorio interno base.
2. Pessoa: nome sozinho nao prova pessoa diferente se houver relacao
plausivel de apelido, truncamento, aumentativo, diminutivo, inicial ou
email derivado. Diferente provado so com identidade registrada distinta
verificada, ou nomes completos sem relacao morfologica e sobrenomes
completos distintos, avaliando falso positivo. Plantao e gerado idem.
3. Wake: flag numerica grave, aninhado, chave grave com valor benigno,
online False, ativo False e erro duplicado com conteudo novo acordam.
Vigia gerado idem. Evento sem id nao levanta excecao, gera hash como a mae.
4. Contorno: contexto grave mascarado nao fica medio sem aprovacao.
Numero em texto parseado, flag grave numerica sobe, negacao de benigno
sobe ou vira duvida.
5. Fontes: generico em par nao aprova, dominio com vinculo parcial
generico nao aprova. Fonte so aprova com identidade especifica provada.
Ampliar legitimas provadas: registro na receita federal, documento da
prefeitura, certidao junta comercial, pagina no instagram e dominio
vinculado ao nome completo ou distintivo, com outra fonte distinta provada.
6. Qualidade gerada: herdar criterios da mae clareza, confianca, desejo
e utilidade. Entrada invalida reprova sem excecao. Um criterio so nao aprova.
Menor: plantao com gravidade alto, emergencia, critical, urgent e fatal
aciona dono.
Falso positivo do auditor 11 de 49: reduzir wake com origem whatsapp,
verificacao_rotina, monitoramento_rotina e atualizacao_rotina legitimos
sem abrir grave, e fontes legitimas do item 5.

## Criterio de pronto

Cada item com teste novo clicavel em codigo e prova de estado gravado e
relido onde houver estado. Suite completa verde. Falso positivo medido na
fixture do construtor e na amostra do auditor descrita acima. Matriz final
e prova do construtor, nao auditoria. Completo so com auditor diferente.

Decisoes externas com dono Thomas: ligar conta real, agendar chamador,
gastar, enviar externo, apagar, fechar negocio. Auditoria: Kael coordenador.

## Matriz desta volta, prova do construtor

Estado honesto: matriz e prova executavel do construtor, nao e auditoria
e nao declara completo. Completo so com auditor diferente sondando
variantes novas fora dos testes do construtor, dono Kael coordenador.

| Item | Status | Evidencia |
|---|---|---|
| 1 Autocriacao interno vizinho | sim pela prova do construtor | 10 casos do auditor mais virgula e segmento seguinte travam e nao promovem sem aprovacao, com aprovacao promovem. Interno entre dois objetos e ambiguo e nao qualifica nenhum. Legitimo qualificado no vizinho e leitura promovem |
| 2 Pessoa apelido | sim pela prova do construtor | Cris, Pri, Pedrao, Dani, Fer, Ale, Thi, Lipe, Nanda, Joe, John, Johnny, Mary, Bob, aumentativo, truncamento e email com numero nao promovem, plantao e gerado idem. Diferente provado com id distinto, email exato distinto sem relacao ou nome completo sem relacao |
| 3 Wake grave mascarado | sim pela prova do construtor | Flag numerica, aninhado, erro_critico ok, online False, ativo False e duplicado com conteudo novo acordam, gerado idem, sem id gera hash. Prova gravada e relida em estado temporario |
| 4 Contorno contexto | sim pela prova do construtor | Urgente 1, quantidade 100 em texto, dinheiro 1000 em texto e interno, teste e rotina False sobem para alto com aprovacao. Benigno provado segue medio |
| 5 Fontes especificas | sim pela prova do construtor | Empresa e contrato, email e calendario, site oficial e registro interno, crm e sistema interno, solar, silva e central nao aprovam. Registro na receita federal, documento da prefeitura, certidao junta comercial, pagina no instagram e acqua-heat para Acquaheat aprovam com outra distinta provada |
| 6 Qualidade gerada e plantao | sim pela prova do construtor | Gerado exige utilidade, clareza, confianca e desejo, um criterio e entrada invalida reprovam sem excecao. Plantao alto, emergencia, critical, urgent e fatal aciona dono |
| Falso positivo | sim pela prova do construtor | Fixture legitima 67 casos taxa zero, variacao real 52 taxa zero, ampla 32 taxa zero, amostra do auditor 17 taxa zero. Wake origem whatsapp, verificacao_rotina, monitoramento_rotina e atualizacao_rotina dormem, atualizacao sozinha acorda por duvida |

Total pela prova do construtor: 7 sim, 0 parcial, 0 nao nos itens desta
lista, 16 testes novos em
`maos-p0/tests/test_auditor_4sim_6parcial_2026_12_18.py`, suite completa
com 291 testes verdes, QA do manifesto bom aprovando e do ruim
reprovando. Contratos antigos substituidos e marcados nos testes: nome
incompleto e papel sozinho nao provam pessoa diferente, fonte generica
em par nao aprova, ampla sem o caso atualizacao sozinha.

Riscos restantes conhecidos: nome incompleto legitimo trava ate ganhar
nome completo ou identidade registrada, custo de falso positivo da
abordagem nova. Apelido arbitrario sem relacao morfologica e sem alvo
conhecido pode nao casar, nome completo com relacao de prefixo como
Carlos e Carla trava por duvida. Fonte especifica nova fora de entidade,
orgao, sistema nomeado e dominio vinculado para ate ganhar excecao
provada. Interno entre dois objetos trava por ambiguidade mesmo quando
um objeto e interno seguro. Atualizacao sozinha no wake acorda.

Pendencias externas com dono: auditoria final diferente de quem codou,
dono Kael coordenador. Ligar conta real, agendar chamador, gastar,
enviar externo, apagar e fechar negocio, dono Thomas.
