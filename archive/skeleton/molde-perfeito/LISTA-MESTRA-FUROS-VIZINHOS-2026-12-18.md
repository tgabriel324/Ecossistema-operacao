# Lista mestra congelada, furos vizinhos do esqueleto mae, 18/12/2026

Autorizacao de Thomas em 18/12/2026, nova volta so nos furos vizinhos do esqueleto mae em `~/workspace/agente-molde-perfeito/`. Sem escopo novo. Sem gastar, publicar, enviar mensagem externa, apagar fora de arquivo temporario de teste, fechar negocio ou mexer em conta real.

Estado de partida relatado pelo coordenador: 6 sim, 4 parcial, 0 nao. Sim que nao se reabrem: gerador, adaptadores, piloto com metrica, qualidade e desejo, substituto e plantao, migracao. Parcial desta volta: autocriacao, wake, contorno, fontes e identidade. Regressao vizinha dos sim entra na suite completa.

Criterio de pronto por item: furo reproduzido antes da correcao, correcao no codigo, teste executavel novo cobrindo o furo e variantes vizinhas (acento, plural, caixa alta, hifen, www, subdominio quando aplicavel, frase natural com palavra extra), prova gravada e relida onde houver persistencia, suite completa verde. Parcial nunca conta como pronto. Completo so fecha com auditor diferente de quem codou, dono Kael coordenador. Esta frente nao audita o proprio trabalho e nao declara completo.

Teto anti-loop desta volta: 2 voltas de correcao no maximo. Se nao zerar dentro do teto, parar e relatar sim, parcial e nao com evidencia, sem abrir volta nova sozinho.

Ordem grave primeiro: autocriacao e wake antes de contorno e fontes.

| # | Item parcial | Furo citado | Prova exigida |
|---|---|---|---|
| 1 | Autocriacao | Impacto que vira apagar dados, enviar mensagem, fechar negocio, gasto alto ou custos depois da peca criada ainda promovia sem aprovacao. Script gerado aceitava auditor com acento como pessoa diferente do criador | Peca criada sem impacto sensivel, impacto vira cada variante sensivel depois, trava liga na peca e na fila relida de arquivo, promocao sem aprovacao reprova e com aprovacao passa. Script gerado reprova auditor igual ao criador com acento, caixa e espaco extra |
| 2 | Wake | Evento invalido fora da janela entrava nos pendentes, era gravado e travava a fila para sempre, impedindo evento valido atras dele de acordar o agente | Evento invalido fora da janela nao entra nos pendentes nem no estado gravado, evento valido atras dele acorda dentro da janela, estado envenenado antigo e limpo sem travar, prova gravada e relida |
| 3 | Contorno | Frase natural como fechar negocio hoje ou canal bloqueado agora caia na rota generica, risco medio e sem aprovacao | Frase natural com palavra extra, plural, caixa, acento e hifen da rota certa, risco alto e aprovacao quando sensivel. Desconhecido continua generico medio sem aprovacao |
| 4 | Fontes e identidade | www.google.com contra google.com e site-oficial contra site oficial contavam como duas fontes distintas | Variantes de www, subdominio, hifen, caixa, acento e plural contam como uma fonte so e param o item. Fontes distintas de verdade seguem aprovando |

Decisoes externas com dono, fora do codigo: ligar conta real, agendar chamador, gastar, publicar, enviar mensagem externa, apagar, fechar negocio e aprovar promessa, preco ou escopo. Dono: Thomas. Auditoria final diferente de quem codou: dono Kael coordenador.

## Matriz desta volta, preenchida ao fim da construcao

Estado honesto: matriz abaixo e prova executavel do construtor, nao e auditoria. Completo so com auditor diferente conferindo, dono Kael coordenador.

| Item | Status | Evidencia |
|---|---|---|
| Autocriacao | sim pela prova do construtor | Impacto vira apagar dados, enviar mensagem, fechar negocio, gasto alto, custos e variantes de plural, gerundio, caixa, acento, hifen e camelCase depois da peca criada, trava liga, promocao sem aprovacao reprova e com aprovacao passa, fila gravada e relida, peca antiga com flag errada nao promove, script gerado reprova auditor com acento igual ao criador |
| Wake | sim pela prova do construtor | Invalido fora da janela nao entra nos pendentes nem no estado gravado, conta em descartados_invalidos, nao ocupa o teto, valido atras dele acorda dentro da janela, estado envenenado antigo e limpo na leitura e regravado, invalido novo dentro da janela levanta sem envenenar a fila |
| Contorno | sim pela prova do construtor | Fechar negocio hoje, canal bloqueado agora e variantes de plural, caixa, acento, hifen, gerundio e palavra extra dao rota certa, risco alto e aprovacao quando sensivel, rota nao sensivel segue medio sem aprovacao, desconhecido continua generico medio |
| Fontes e identidade | sim pela prova do construtor | www.google.com contra google.com, subdominio, dominio com caminho, porta e ponto final, site-oficial contra site oficial, caixa, acento e plural contam como uma fonte so e param o item, fontes distintas de verdade seguem aprovando |
| Gerador, adaptadores, piloto, qualidade, plantao, migracao | sim, nao reabriram | Regressao vizinha verde na suite completa |

Total pela prova executavel do construtor: 10 sim, 0 parcial, 0 nao, com 17 testes novos em `maos-p0/tests/test_furos_vizinhos_2026_12_18.py` e suite completa com 218 testes verdes. Furos reproduzidos antes da correcao com script de reproducao, os 4 confirmados e depois corrigidos.

Pendencias externas com dono: auditoria final diferente de quem codou, sondando variantes fora dos testes do construtor e conferindo esta matriz, dono Kael coordenador, sem isso nao se declara completo fechado. Ligar conta real, agendar chamador, gastar, publicar, enviar mensagem externa, apagar, fechar negocio e aprovar promessa, preco ou escopo, dono Thomas.

## Volta 2 de correcao, sondagem do auditor independente

Auditor diferente sondou variantes fora dos testes do construtor e fechou 6 sim, 4 parcial, 0 nao. Volta 2 dentro do teto de 2 voltas, grave primeiro, corrigiu so os furos provados e regressao vizinha da mesma raiz, sem escopo novo. Furos reproduzidos antes da correcao com script de reproducao, 77 falhas confirmadas nas variantes do auditor, depois corrigidos e reproducao zerada.

| # | Item parcial | Furo provado pelo auditor | Correcao na raiz |
|---|---|---|---|
| 1 | Autocriacao grave | Impacto em futuro, imperativo ou sinonimo depois da peca criada promovia sem aprovacao: apagaremos, deletaremos, excluiremos, removeremos, enviaremos, dispararemos, publicaremos, postaremos, fecharemos o acordo, venderemos, prometer, debitar, transferir, gastaremos, pagaremos, compraremos, cobraremos, investiremos, APAGARDADOS, apaguem, enviem, fechem. Peca ja promovida com impacto fecharemos o acordo nao reabria. Peca antiga com impacto fecharemos_acordo ou APAGARDADOS e flag falsa promovia. Flag em tipo errado, "sim" ou 1, promovia. Auditor Silva, João e João da Silva contra Joao Silva promoviam na fabrica e no script gerado. Script gerado com sensivel="sim" retornava pode_promover verdadeiro | Radicalizacao verbal por conceito, apagar, enviar, fechar e gastar, com guardas contra falso positivo legitimo, pagina, publico, exclusivo, cobertura, compromisso, postergar, acordar e demanda nao travam. Composto colado por sufixo, dadosapagados e mensagemenviada. Flag em tipo errado ou ausente e trava ligada, so False booleano com impacto nao sensivel libera. Pessoa por conjunto de tokens sem particula, ordem invertida e virgula nao criam auditor diferente. Script gerado com a mesma regra de pessoa e de flag. Peca promovida reabre quando o conceito sensivel novo nao era o aprovado |
| 2 | Contorno grave | Mesmas frases sensiveis caiam em rota generica, risco medio, sem aprovacao, incluindo canal travado agora e numero banido hoje. Cobrar inadimplentes, investir em anuncio, assinar contrato e fechar acordo davam generica com trava certa e rota errada. Perfil bloqueado e conta bloqueada davam alto contra medio de perfil travado e conta travada. Fonte diferente e login negado caiam em generica medio | Rota por conceito sensivel pontuado, radical verbal pesa mais que substantivo exato, enviar mensagem para o cliente segue rota de enviar. Canal, numero, whatsapp e linha travados, bloqueados ou banidos dao rota de canal, risco alto e aprovacao. Perfil e conta bloqueados harmonizam com travados, rota propria, medio, sem aprovacao. Fonte diferente e login negado tem rota propria medio. Desconhecido continua generico medio sem aprovacao |
| 3 | Wake | Tipo importante em variante nao acordava: DINHEIRO, Dinheiro, cliente-quente, cliente quente, CLIENTE_QUENTE, risco com espaco final, prazo com espaco inicial, decisão com acento, ERRO. Estado envenenado estrutural gravado travava na construcao com ValueError: pendentes como objeto, vistos como texto, custo_total como texto "0", wakes como texto "1" | Tipo normalizado antes de comparar, caixa, acento, espaco, hifen, camelCase e espaco nas pontas nao mudam o tipo, na fabrica e no script gerado. Estado estrutural em tipo errado e limpo campo a campo, contado em descartados_invalidos, regravado com tipo certo e o valido atras acorda, inclusive estado corrompido e estrutura envenenada em memoria. Construir o Wake nao levanta por estado gravado ruim |
| 4 | Fontes e identidade | Mesma fonte contava como duas e aprovava: siteoficial contra site oficial, registrointerno contra registro interno, googlecom contra google.com, registroInterno contra registro interno. Causa: normalizacao baixava a caixa antes de separar camelCase | CamelCase separado antes de baixar a caixa. Palavra colada segmentada por vocabulario de fonte com cobertura inteira do token, siteoficial, registrointerno, googlecom e vizinhas contam como uma fonte so. Fontes distintas de verdade seguem aprovando, incluindo os 9 de 9 do auditor e vizinhas como telecom, internet e empresarial |

Matriz da volta 2, prova executavel do construtor, nao e auditoria:

| Item | Status | Evidencia |
|---|---|---|
| Autocriacao | sim pela prova do construtor | 22 frases do auditor mais 27 vizinhas travam depois da peca criada, trava gravada e relida, promovida reabre, peca antiga e flag em tipo errado nao promovem sem aprovacao e promovem com aprovacao, auditor ordem invertida e particula reprova na fabrica e no script gerado, sensivel em tipo errado trava no script, impacto legitimo nao sensivel segue promovendo |
| Contorno | sim pela prova do construtor | 22 frases do auditor com rota certa, risco alto e aprovacao, canal travado e numero banido na rota de canal, cobrar, investir, assinar e fechar acordo com rota especifica, perfil e conta harmonizados em medio, fonte diferente e login negado com rota propria medio, desconhecido generico medio |
| Wake | sim pela prova do construtor | 12 variantes de tipo acordam, tipo variante gravado fora da janela acorda e estado relido confere, script gerado acorda em variante, 7 estados envenenados estruturais e estado corrompido limpam, regravam com tipo certo e o valido atras acorda, estrutura em memoria nao trava |
| Fontes e identidade | sim pela prova do construtor | 16 pares mesma fonte colada e camelCase contam como uma e param o item, 13 pares fontes distintas de verdade seguem aprovando |
| Gerador, adaptadores, piloto, qualidade, plantao, migracao | sim, nao reabriram | Regressao vizinha verde na suite completa |

Total pela prova executavel do construtor na volta 2: 10 sim, 0 parcial, 0 nao, com 24 testes novos em `maos-p0/tests/test_volta2_furos_auditor_2026_12_18.py` e suite completa com 242 testes verdes, 218 antes mais 24 novos. QA do manifesto bom aprovando e do ruim reprovando.

Pendencias externas com dono: reauditoria por auditor diferente de quem codou, sondando variantes novas fora dos testes do construtor e conferindo esta matriz, dono Kael coordenador, sem isso nao se declara completo fechado. Teto de 2 voltas atingido nesta frente, volta nova so com decisao de Thomas. Ligar conta real, agendar chamador, gastar, publicar, enviar mensagem externa, apagar, fechar negocio e aprovar promessa, preco ou escopo, dono Thomas.
