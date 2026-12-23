# Lista mestra congelada, volta extra dos 8 parciais, 18/12/2026

Autorizacao de Thomas em 18/12/2026, so os 8 parciais do esqueleto mae e regressao vizinha. Sem escopo novo. Sem gastar, publicar, enviar mensagem externa, apagar, fechar negocio ou mexer em conta real.

Estado de partida da auditoria final anterior: 2 sim, 8 parcial, 0 nao. Sim que nao se reabrem: piloto com metrica de negocio, qualidade e desejo. Regressao vizinha deles entra na suite completa.

Criterio de pronto por item: furo reproduzido antes, correcao no codigo, teste executavel novo cobrindo o furo e a regressao vizinha, prova gravada e relida quando o item grava estado, suite completa verde, matriz final sim, parcial e nao. Parcial nunca conta como pronto. Completo so com zero parcial e zero nao, restando decisao externa com dono.

Teto anti-loop desta volta: 1 rodada de correcao e 1 sondagem separada de auditoria sobre os 8 itens. Se nao zerar dentro do teto, parar e relatar sim, parcial e nao com evidencia, sem abrir volta nova sozinho. Auditor diferente de quem codou fecha o completo, dono Kael coordenador, porque esta frente roda em profundidade sem subagente proprio.

Ordem grave primeiro: seguranca e aprovacao, dinheiro e cliente, operacao, qualidade, detalhe.

| # | Item parcial | Furo citado | Prova exigida |
|---|---|---|---|
| 1 | Autocriacao | Impacto sensivel mudando depois da peca criada nao ligava a trava de aprovacao | Peca criada sem impacto sensivel, impacto vira dinheiro depois, promocao sem aprovacao reprova e com aprovacao passa, estado relido |
| 2 | Contorno | Variante com hifen caia na rota generica sem aprovacao | canal-bloqueado, gastar-dinheiro, enviar-mensagem, fechar-negocio com acento e preco alto dao rota certa, risco alto e aprovacao |
| 3 | Wake | Limite de eventos sem teto duro | Lote e pendentes nunca passam do limite de eventos, excedente contado como descartado por limite, tipos invalidos reprovam |
| 4 | Migracao | Manifesto parcial incompleto continuava incompleto depois de migrar | Manifesto parcial migrado em copia passa no qa_gate_molde, cerebro preservado, rollback relido, erro nao cria copia orfa |
| 5 | Gerador | Tipo errado em nome ou funcao passava | Nome, funcao, tipo e dono com tipo errado reprovam com erro claro, agente bom continua gerando e aprovando no QA |
| 6 | Adaptadores | Schema conferia presenca sem tipo | Fixture e escrita simulada com tipo errado, vazio, negativo ou nao finito reprovam, fixture boa le e escreve sem fingir conta real |
| 7 | Fontes e identidade | Fonte repetida com caixa diferente contava como fonte distinta | Google e google, com espaco e acento, contam como uma fonte e param o item, fontes distintas de verdade seguem |
| 8 | Substituto e plantao | Bastao minimo invalido passava | Bastao nulo, numero, lista, objeto, booleano ou vazio reprova, plantao bom aciona e prova gravada e relida |

Decisoes externas com dono, fora do codigo: ligar conta real, agendar chamador, gastar, publicar, enviar mensagem externa, apagar, fechar negocio e aprovar promessa, preco ou escopo. Dono: Thomas. Auditoria final diferente de quem codou: dono Kael coordenador.

## Matriz final da volta extra, 18/12/2026

Prova executavel: 26 testes novos em `maos-p0/tests/test_volta_extra_parciais_2026_12_18.py`, suite completa `python3 -m unittest discover -s tests` com 201 testes verdes, sondagem adversarial separada com 27 conferencias sim e nenhuma falha de codigo, QA do manifesto bom aprovando e do ruim reprovando.

| Item | Status | Evidencia |
|---|---|---|
| Gerador | sim | Nome, funcao, tipo e dono com tipo errado reprovam com ValueError, agente bom gera, aprova no QA e scripts gerados tem teto e trava |
| Wake | sim | Limite de eventos e teto duro, lote mais pendentes nunca passam do teto, descartado contado e nao marca visto, fora da janela guarda com teto e estado relido |
| Autocriacao | sim | Impacto que vira sensivel depois liga a trava na peca existente e na peca relida de arquivo, nao rebaixa, promovida sem aprovacao reabre sensivel |
| Adaptadores | sim | Schema tipado confere texto, numero e id na leitura e na escrita simulada, vazio, negativo, NaN e booleano reprovam, conta real continua nao ligada |
| Piloto com metrica de negocio | sim | Nao reabriu, regressao vizinha verde na suite completa |
| Qualidade e desejo | sim | Nao reabriu, regressao vizinha verde na suite completa |
| Contorno | sim | Hifen, espaco, caixa, acento e ponto dao a mesma rota, sensivel por token exige aprovacao, desconhecido continua generico medio |
| Fontes e identidade | sim | Fonte repetida com caixa, espaco, acento ou URL conta como uma so e para o item, fontes distintas de verdade seguem |
| Substituto e plantao | sim | Bastao nulo, numero, lista, objeto, booleano ou vazio reprova na criacao, acionamento com prova gravada e relida |
| Migracao | sim | Manifesto parcial e vazio completam fundo e aprovam no qa_gate_molde, cerebro preservado, rollback restaura, erro nao cria copia orfa |

Total pela prova executavel desta frente: 10 sim, 0 parcial, 0 nao.

Pendencias externas com dono: auditoria final diferente de quem codou conferindo esta matriz, dono Kael coordenador, sem isso nao se declara completo fechado. Ligar conta real, agendar chamador, gastar, publicar, enviar mensagem externa, apagar, fechar negocio e aprovar promessa, preco ou escopo, dono Thomas.
