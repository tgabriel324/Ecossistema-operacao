# Lista mestra congelada, volta da excecao estreita do esqueleto mae, 18/12/2026

Autorizacao de Thomas em 18/12/2026, seguir sozinho ate zerar parcial, sem pedir volta. Estado de partida pela auditoria anterior: 5 sim, 5 parcial, 0 nao. Sim: gerador, adaptadores, piloto, qualidade e desejo, migracao. Parcial: autocriacao, wake, contorno, fontes e identidade, substituto e plantao.

Sem gastar, enviar externo, apagar fora de temporario de teste ou mexer em conta real. Sem travessao gigante. Esta frente constroi e nao audita o proprio trabalho, nao declara completo. Auditor separado vem depois, dono Kael coordenador.

## Furos provados pela auditoria anterior

- Falha fechada fora do vocabulario funciona, mas excecao larga por dentro: impactos externos compostos so com palavra liberada promoviam sem aprovacao, exemplo atualizar cadastro externo e criar anuncio. Vocabulario liberava externo, anuncio, email e comando, e conta entrava como verbo contar.
- Auditor mesma pessoa promovia com inicial de sobrenome, iniciais puras, diminutivo e apelido. Plantao aceitou Joao Silva com substituto Joao S.
- Wake: erro explicito dormiu por duplicidade e por teto. Grave mascarado de rotina dormiu.
- Contorno medio sem aprovacao por composicao dentro da excecao, contexto grave ignorado.
- Fontes: pares genericos, inventados e TLD solto aprovaram, exemplo com.br contra org.br e empresa contra loja.
- Script gerado de autocriacao liberava com flag sensivel omitida. Na mae, flag ausente trava.
- Falso positivo alto fora da excecao.

Reproducao do construtor antes de codar, sondagem propria: 25 de 25 impactos externos compostos promoveram, 16 de 16 pares de mesma pessoa promoveram, plantao Joao Silva e Joao S. aceito, erro mesmo id apos rotina dormiu, erro apos teto dormiu, 6 de 6 graves mascarados de rotina dormiram, 5 de 5 contextos graves no contorno seguiram medio sem aprovacao, 17 de 18 pares genericos ou inventados de fonte aprovaram, amostra legitima ampla com falso positivo de 50%.

## Criterio de pronto por item

- Autocriacao: excecao interna estreita por estrutura verbo e objeto, nao saco de palavras. Objeto externo ou de fronteira com verbo de mutacao trava sem aprovacao, marcador externo trava sempre, conta nao entra como verbo. Leitura interna e objeto interno provado seguem liberando.
- Pessoa: inicial, iniciais puras, diminutivo e apelido nao provam pessoa diferente. Na duvida, mesma pessoa e trava, em autocriacao, plantao e script gerado. Pessoa diferente provada exige nome completo diferente, ou mesmo nome completo com sobrenomes completos diferentes e sem forma abreviada.
- Wake: erro explicito vence duplicidade e teto, acorda e entra no lote ou fica pendente prioritario com descarte contado, nunca dorme em silencio. Grave mascarado em campo de evento de rotina acorda. Silencio so rotina provada sem sinal grave e sem campo desconhecido.
- Contorno: contexto grave sobe risco e exige aprovacao, contexto desconhecido tambem sobe. Medio sem aprovacao so rota provada, vocabulario provado e contexto benigno provado.
- Fontes: identidade real e distinta provada. Generico solto, TLD solto, dominio inventado sem vinculo com a identidade conferida e mesma cabeca de fonte redescrita nao aprovam. Entidade conhecida, sistema provado, frase de fonte provada e dominio vinculado ao nome conferido aprovam com outra fonte distinta provada.
- Script gerado: flag sensivel omitida trava, so sensivel False booleano expresso dispensa aprovacao, igual a mae.
- Falso positivo: fixture legitima provada taxa zero, fixture de variacao real medida, amostra legitima ampla remedida sem esconder o custo restante.

Teto anti-loop: 1 volta de construcao nesta frente. Parcial nunca conta como pronto. Completo so com auditor diferente sondando variantes novas.

Decisoes externas com dono Thomas: ligar conta real, agendar chamador, gastar, enviar externo, apagar, fechar negocio, aprovar promessa, preco ou escopo. Auditoria final: dono Kael coordenador.

## Matriz desta volta, preenchida ao fim da construcao

Estado honesto: matriz abaixo e prova executavel do construtor, nao e auditoria e nao declara completo. Completo so com auditor diferente sondando variantes novas fora dos testes do construtor, dono Kael coordenador.

| Item | Status | Evidencia |
|---|---|---|
| Autocriacao | sim pela prova do construtor | Excecao interna por estrutura verbo e objeto, nao saco de palavras. Marcador externo trava sempre, mutacao sobre objeto de fronteira como anuncio, email, comando, cadastro, base, historico, pagina, sistema, identidade, marca e publicidade trava sem interno expresso ou par provado, conta nao entra como verbo, leitura interna e objeto interno seguem liberando, trava com aprovacao promove |
| Substituto e plantao, pessoa | sim pela prova do construtor | Inicial de sobrenome, iniciais puras coladas ou separadas, diminutivo e apelido conhecido nao provam pessoa diferente em autocriacao, plantao e script gerado. Joao S., J S, JS, Joaozinho, Ze e Joca contra nome completo travam. Diferente provado com nome completo diferente segue promovendo |
| Wake | sim pela prova do construtor | Erro explicito vence duplicidade por id e teto de lote e eventos, desloca rotina e duvida, teto duro de lote mais pendentes continua com descarte contado e sem marcar visto. Grave mascarado em campo de rotina acorda, silencio so rotina provada com campo benigno provado, fora da janela erro desloca rotina no pendente e acorda dentro com prova gravada e relida |
| Contorno | sim pela prova do construtor | Contexto grave sobe risco e exige aprovacao, contexto desconhecido tambem sobe, escala acima de 10, multiplas rotas e estados fortes combinados sobem. Medio sem aprovacao so rota provada, vocabulario provado e contexto benigno provado |
| Fontes e identidade | sim pela prova do construtor | Generico solto, TLD solto, dominio inventado sem vinculo com o nome conferido e mesma cabeca redescrita nao aprovam. Entidade conhecida, sistema provado, frase de fonte provada e dominio vinculado ao nome aprovam com outra fonte distinta provada |
| Script gerado | sim pela prova do construtor | Flag sensivel omitida trava no gerado igual a mae, so sensivel False booleano expresso dispensa aprovacao. Vigia gerado com erro vencendo duplicidade e teto e grave mascarado acordando |
| Falso positivo | sim pela prova do construtor | Fixture legitima provada 67 casos taxa zero, fixture de variacao real 52 casos taxa zero, amostra legitima ampla caiu de 16 de 32 para 1 de 32, taxa de 3,125%, caso restante tipo atualizacao do wake acordando por duvida, relatorio em RELATORIO-FALSO-POSITIVO-EXCECAO-ESTREITA-2026-12-18.md |
| Gerador, adaptadores, piloto, qualidade, migracao | sim, nao reabriram | Regressao vizinha verde na suite completa |

Total pela prova executavel do construtor: 10 sim, 0 parcial, 0 nao, com 16 testes novos em `maos-p0/tests/test_excecao_estreita_2026_12_18.py` e suite completa com 275 testes verdes, 259 antes mais 16 novos. QA do manifesto bom aprovando e do ruim reprovando. Contratos antigos substituidos e marcados nos testes: flag sensivel omitida no gerado trava, fila lenta virou rota medio provada, visto do wake virou composto id, tipo e importancia, amostra ampla remedida.

Riscos restantes conhecidos: apelido arbitrario fora da lista conhecida e nome de fachada nao provam nem refutam identidade sem registro de identidade, dominio real de cliente sem vinculo com o nome conferido para ate ganhar excecao provada registrada, tipo atualizacao do wake acorda por duvida, contexto de contorno com vocabulario benigno novo sobe risco ate ganhar excecao provada.

Pendencias externas com dono: auditoria final diferente de quem codou, sondando variantes novas e conferindo esta matriz, dono Kael coordenador, sem isso nao se declara completo fechado. Ligar conta real, agendar chamador, gastar, enviar externo, apagar, fechar negocio e aprovar promessa, preco ou escopo, dono Thomas.
