# Economia, precificacao, capacidade e calibracao por piloto

Data de registro: 17/12/2026. Escopo: itens 2 e 8 da lista mestra de complementacao, na parte de economia. Este arquivo nao autoriza gasto, envio, mudanca de oferta nem promessa ao cliente. Preco, desconto, verba e fechamento continuam com aprovacao especifica de Thomas.

## 1. Regra de honestidade

1. Premissa nao e fato, nao e benchmark e nao e promessa. Toda conta abaixo carrega o rotulo da premissa que a gerou.
2. Operacao manual usa razao LTGP:CAC de 4 para 1 a 6 para 1 como manchete de planejamento. Razao 3 para 1 e teto otimista rotulado, util so para saber onde a conta quebra, nunca como numero principal de operacao manual.
3. Capacidade por gestor, custo por hora, margem, fechamento, churn e tempo de suporte sao premissas ate o piloto medir tempo real, venda real e retencao real. Ver secao 10.
4. Sem benchmark inventado. Quando nao ha fonte verificada, a saida correta e: nao achado, medir no piloto.
5. Lead bruto, lead qualificado e oportunidade nao se misturam. CPL maximo so vale para o denominador declarado na premissa.

## 2. Definicoes e formulas

Use sempre a mesma definicao dentro da mesma conta. Se mudar a definicao, refaca a conta inteira.

| Termo | Formula | Observacao |
|---|---|---|
| LTGP, lucro bruto de vida | ticket x margem bruta x compras esperadas | Margem bruta precisa declarar se inclui entrega, suporte, ferramenta, imposto e taxa. Se nao inclui, o LTGP esta superestimado. |
| LTGP recorrente | mensalidade x margem bruta mensal / churn mensal | Churn e premissa ate haver coorte real. Sem coorte, use horizonte fechado, por exemplo 6 meses pagos, e declare o horizonte. |
| CAC completo | midia + ferramenta + mensagem + comissao + tempo de venda rateado, tudo dividido por clientes novos | CAC so de midia subestima o custo real e infla a razao. |
| CAC maximo | LTGP / razao alvo | Manual: razao 4 a 6. Otimista rotulado: razao 3. |
| CPL maximo | CAC maximo x taxa de fechamento | Taxa de fechamento sobre o mesmo tipo de lead do CPL. Lead bruto com taxa de qualificado e erro de conta. |
| CPA maximo | igual ao CAC maximo quando a acao e a compra | Se a plataforma otimiza para evento anterior a compra, converta pela taxa daquele evento ate a compra. |
| ROAS de equilibrio | 1 / margem bruta | Abaixo disso, a venda perde dinheiro antes de overhead nao incluido na margem. |
| Payback em meses | CAC completo / lucro bruto mensal por cliente | Sem caixa, mirar payback curto ou entrada que pague a aquisicao. Payback longo com caixa curto e risco, nao estrategia. |
| Orcamento minimo de teste | leads para esperar 3 vendas x CPL alvo, onde leads = 3 / taxa de fechamento | Esperar 3 vendas nao prova taxa. So evita concluir com amostra que nem em tese gera venda. |
| Corte de teste | gasto de 2 a 3 vezes o CAC alvo sem venda e sem sinal qualificado forte | Sinal forte precisa estar definido antes: conversa qualificada, orcamento pedido, agenda marcada, proposta pedida. Clique nao e sinal forte. |
| Custo mensal por cliente | soma rateada de gestor, analista, criativo, auditoria, ferramenta, IA, suporte, overhead, imposto, taxa e retrabalho, dividida por clientes ativos pagantes | Verba de midia em repasse nao e receita de gestao e nao entra como receita. |
| Margem de suporte | (receita mensal de gestao - custo mensal por cliente) / receita mensal de gestao | Margem negativa nao se resolve empilhando cliente. Resolve com escopo, preco, setup ou processo provado. |
| Horas maximas por cliente no mes | (receita mensal x (1 - imposto e taxa) - ferramenta e IA rateadas - margem alvo em dinheiro) / custo hora carregado medio | E o teto de tempo de todas as funcoes somadas, nao so do gestor. |
| Preco minimo de setup | custo direto de implantacao / (1 - margem alvo - imposto e taxa) | Custo direto = horas de implantacao x custo hora carregado, mais custo direto de ferramenta e producao. |
| Preco minimo de recorrencia | custo mensal completo por cliente / (1 - margem alvo) | Se o preco vendido fica abaixo, a diferenca precisa sair de escopo menor ou de outra receita contratada, com a conta mostrada. |
| Capacidade por gestor | horas produtivas mensais / horas medias mensais por conta | Operar abaixo do resultado matematico para crise, implantacao, ausencia e QA. |
| Utilizacao de capacidade | pontos de carga ocupados / pontos de capacidade calibrada | Acima de 80% por duas semanas e gatilho de contratacao ou reserva. Ver arquivo de equipe. |

Custo hora carregado: salario ou pro-labore rateado, encargos, beneficio, ferramenta individual, gestao direta e tempo nao produtivo rateado, dividido por horas produtivas reais. Usar custo hora de folha sem carregamento subestima o custo por cliente.

## 3. Tabela de premissas editavel

Copiar esta tabela para cada oferta antes de calcular. Preencher a coluna de origem com uma de tres marcas: fato medido, premissa declarada, nao achado. Conta com premissa nao vira manchete sem o rotulo.

| Campo | Valor | Origem: fato, premissa ou nao achado | Data e fonte | Quem confirma |
|---|---|---|---|---|
| Oferta e escopo incluido | preencher | preencher | preencher | Thomas |
| Ticket ou mensalidade | preencher | preencher | preencher | Thomas |
| Setup cobrado | preencher | preencher | preencher | Thomas |
| Margem bruta e o que ela inclui | preencher | preencher | preencher | financeiro |
| Compras esperadas ou horizonte de retencao | preencher | preencher | preencher | piloto |
| Churn mensal, se usado | preencher | preencher | preencher | piloto |
| Taxa de fechamento e denominador do lead | preencher | preencher | preencher | piloto |
| Razao LTGP:CAC alvo | manual 4 a 6, otimista 3 rotulado | premissa de planejamento | 17/12/2026 | Thomas |
| Custo hora carregado por funcao | preencher | preencher | preencher | financeiro |
| Horas mensais por cliente por funcao | preencher | preencher | preencher | piloto com registro de tempo |
| Imposto e taxa sobre receita | preencher | preencher | preencher | contador ou financeiro |
| Ferramenta e IA rateadas por cliente | preencher | preencher | preencher | financeiro |
| Verba de midia, separada da gestao | preencher | preencher | preencher | cliente e Thomas |
| Capacidade em pontos por gestor | preencher | premissa ate piloto | preencher | piloto |

Regra de uso: se ticket, margem ou fechamento estiverem como premissa, CPL maximo, CAC maximo e payback saem com a palavra premissa na mesma frase. Exemplo de frase correta: nas premissas declaradas de ticket, margem e fechamento, o CPL maximo manual fica entre X e Y. Frase proibida: o CPL maximo e Y.

## 4. Matematica conferida dos casos existentes

Conferencia refeita em 17/12/2026 a partir das premissas ja registradas em oferta-funil-cro.md. Os rotulos abaixo corrigem a leitura: 3 para 1 e otimista, manual e 4 a 6 para 1.

### 4.1 Lara, beleza

Premissas declaradas, nao confirmadas como fato: ticket R$ 300, margem bruta 85%, fechamento 30% sobre o lead da conta, uma compra no LTGP base.

- LTGP = 300 x 0,85 = R$ 255,00. Conferido.
- Manual 6 para 1: CAC maximo = 255 / 6 = R$ 42,50. CPL maximo = 42,50 x 0,30 = R$ 12,75.
- Manual 4 para 1: CAC maximo = 255 / 4 = R$ 63,75. CPL maximo = 63,75 x 0,30 = R$ 19,13, com arredondamento de 19,125.
- Faixa manual de manchete: CPL maximo de R$ 12,75 a R$ 19,13, nas premissas acima.
- Otimista rotulado 3 para 1: CAC maximo = 255 / 3 = R$ 85,00. CPL maximo = 85,00 x 0,30 = R$ 25,50. Nao usar como manchete em operacao manual.
- ROAS de equilibrio = 1 / 0,85 = 1,18, nas premissas acima.
- Orcamento minimo coerente para esperar 3 vendas: leads = 3 / 0,30 = 10 leads. Ao CPL manual de R$ 12,75 a R$ 19,13, gasto de R$ 127,50 a R$ 191,30. Ao CPL otimista de R$ 25,50, gasto de R$ 255,00. Teste abaixo disso e sinal direcional de conversa, nao veredito de CAC.
- Recompra muda tudo e continua premissa: 3 compras no horizonte dariam LTGP de R$ 765,00 e triplicariam os tetos. So entra na manchete depois de recompra medida na coorte dela.

Risco da premissa: margem de 85% em servico com tempo de atendimento costuma excluir tempo, produto, taxa e retrabalho. Se a margem real for menor, todos os tetos caem na mesma proporcao. Confirmar ticket real, tempo por atendimento e custo de produto antes de escalar verba.

### 4.2 Alpha Solar, pelicula solar

Premissas declaradas, nao confirmadas como fato: ticket R$ 2.500, margem bruta 40%, fechamento 15% sobre o lead da conta, uma compra no LTGP base.

- LTGP = 2.500 x 0,40 = R$ 1.000,00. Conferido.
- Manual 6 para 1: CAC maximo = 1.000 / 6 = R$ 166,67. CPL maximo = 166,67 x 0,15 = R$ 25,00.
- Manual 4 para 1: CAC maximo = 1.000 / 4 = R$ 250,00. CPL maximo = 250,00 x 0,15 = R$ 37,50.
- Faixa manual de manchete: CPL maximo de R$ 25,00 a R$ 37,50, nas premissas acima.
- Otimista rotulado 3 para 1: CAC maximo = 1.000 / 3 = R$ 333,33. CPL maximo = 333,33 x 0,15 = R$ 50,00. Nao usar como manchete em operacao manual.
- ROAS de equilibrio = 1 / 0,40 = 2,50, nas premissas acima.
- Orcamento minimo coerente para esperar 3 vendas: leads = 3 / 0,15 = 20 leads. Ao CPL manual de R$ 25,00 a R$ 37,50, gasto de R$ 500,00 a R$ 750,00. Ao CPL otimista de R$ 50,00, gasto de R$ 1.000,00.
- Corte: 2 a 3 vezes o CAC alvo manual sem venda e sem sinal qualificado forte significa parar e diagnosticar oferta, pagina, velocidade de resposta e qualificacao antes de pedir mais verba. Com CAC alvo manual de R$ 166,67 a R$ 250,00, o corte cai entre R$ 333,33 e R$ 750,00 conforme a ponta da faixa escolhida antes do teste. Escolher a ponta antes, nao depois do gasto.

Risco da premissa: ticket medio de instalacao varia por metragem, filme e deslocamento. Margem de 40% precisa declarar se inclui instalador, material, deslocamento, garantia e retrabalho. Fechamento de 15% precisa declarar se o denominador e lead bruto, orcamento enviado ou visita feita.

### 4.3 Nyroh, R$ 380

Ja rotulado em oferta-funil-cro.md e conferido de novo aqui.

Venda unica, premissas declaradas: ticket R$ 380, margem 70%, fechamento 10%.

- LTGP = 380 x 0,70 = R$ 266,00.
- Manual 4 a 6 para 1: CAC maximo de R$ 44,33 a R$ 66,50. CPL maximo de R$ 4,43 a R$ 6,65.
- Otimista rotulado 3 para 1: CAC maximo R$ 88,67 e CPL maximo R$ 8,87.
- Leitura: venda unica de R$ 380 nao sustenta aquisicao fria paga com folga nas premissas acima. Lead frio nao fecha nessa conta. Canal organico, indicacao, disparo ja existente e recorrencia mudam a conta, cada um com custo proprio declarado.

Entrada mais recorrencia, premissas declaradas: entrada com LTGP de R$ 266,00 mais 6 meses de R$ 380 com margem de 60%.

- LTGP = 266 + 380 x 0,60 x 6 = 266 + 1.368 = R$ 1.634,00. Conferido.
- Manual 4 a 6 para 1: CAC maximo de R$ 272,33 a R$ 408,50. CPL maximo fechando 10% de R$ 27,23 a R$ 40,85.
- Otimista rotulado 3 para 1: CAC maximo R$ 544,67 e CPL maximo R$ 54,47.
- Leitura: quem decide e a retencao real dos 6 meses. Se o cliente cancela no mes 2, o LTGP real cai para 266 + 456 = R$ 722,00 e o CPL manual cai para R$ 12,03 a R$ 18,05. Prometer a faixa cheia antes de medir retencao e erro.

## 5. Quando R$ 380 fecha e quando nao fecha

R$ 380 e preco conhecido da Nyroh para os servicos registrados, com verba de midia fora quando o servico e gestao de anuncios. Preco conhecido nao e preco universal nem prova de margem. A pergunta certa e: quantas horas de todas as funcoes cabem em R$ 380 depois de imposto, taxa, ferramenta e margem alvo.

Exemplos com premissas declaradas, nao benchmark de custo:

- Premissa imposto e taxa de 12% sobre a receita: sobram 380 x 0,88 = R$ 334,40 antes de ferramenta, IA e tempo humano.
- Premissa ferramenta e IA rateadas de R$ 70 por cliente no mes: sobram R$ 264,40 para tempo humano e margem.
- Com custo hora carregado medio premissa de R$ 40: cabem 6,61 horas no mes somando todas as funcoes, com margem zero.
- Com custo hora carregado medio premissa de R$ 60: cabem 4,41 horas no mes, com margem zero.
- Com custo hora carregado medio premissa de R$ 80: cabem 3,30 horas no mes, com margem zero.
- Para sobrar margem, as horas reais precisam ficar abaixo desses tetos. Margem alvo de 20% sobre a receita retira mais R$ 76,00 do bolo e reduz o teto de horas na mesma conta.

Fecha quando, tudo ao mesmo tempo:

1. Escopo mensal real cabe no teto de horas acima, medido com registro de tempo, incluindo suporte, retrabalho, reuniao, relatorio e QA.
2. Implantacao e cobrada em setup separado ou amortizada com retencao medida, nao escondida no primeiro mes.
3. Aquisicao vem de canal cujo CAC completo cabe na faixa manual da secao 4.3, ou a recorrencia medida sustenta o CAC maior.
4. Cliente organizado, um canal, oferta estavel e aprovacao rapida. Cliente que exige criativo frequente, varios canais ou crise recorrente muda de faixa de carga e de preco.
5. Inadimplencia e cancelamento precoces estao na conta como perda esperada da coorte, nao como surpresa.

Nao fecha quando:

1. O desenho de equipe e o do exemplo de escala-operacao.md, mensalidade de R$ 750 com custo de R$ 635 e margem de 15,3% nas premissas daquele exemplo. Naquele desenho, R$ 380 nao fecha. A saida e reduzir escopo, cobrar setup, automatizar o mecanico provado ou redesenhar o servico. Empilhar cliente nao conserta margem negativa por cliente.
2. Venda unica sem recorrencia pagando trafego frio acima do CPL manual de R$ 4,43 a R$ 6,65 nas premissas da secao 4.3.
3. Suporte ilimitado, criativo ilimitado ou reuniao ilimitada dentro dos R$ 380. Ilimitado sem teto de horas e margem desconhecida.
4. Tempo de Thomas nao entra na conta. Tempo do dono e custo, mesmo sem folha. Se so fecha com Thomas de graca, nao fecha.
5. Retencao presumida de 6 meses sem coorte. Ver queda de LTGP na secao 4.3.

Decisao pratica: antes de vender R$ 380 com escopo novo, preencher a tabela da secao 3, calcular horas maximas e comparar com horas estimadas por funcao. Se estimado passa do teto, as opcoes sao escopo menor, setup, preco maior ou nao vender. Desconto sem mudar escopo so piora a conta e precisa de aprovacao de Thomas.

## 6. Quando 380 euros fecha e quando nao fecha, Portugal

380 euros e premissa de preco para Portugal, nao conversao de R$ 380 e nao benchmark portugues. Custo de equipe, imposto, taxa, ferramenta e tempo em Portugal precisam de premissa propria confirmada. Nao importar custo brasileiro para a conta europeia.

A estrutura da conta e a mesma, a moeda e os custos mudam:

- Venda unica premissa ticket 380 euros, margem 70%, fechamento 10%: LTGP de 266 euros, CAC manual maximo de 44,33 a 66,50 euros, CPL manual maximo de 4,43 a 6,65 euros, otimista rotulado 3 para 1 com CPL de 8,87 euros. A aritmetica repete a da Nyroh porque as premissas foram repetidas. Isso nao prova que margem, fechamento ou CPL de mercado em Portugal sejam esses.
- Recorrencia premissa entrada mais 6 meses de 380 euros com margem de 60%: LTGP de 1.634 euros, CPL manual de 27,23 a 40,85 euros fechando 10%. Vale a mesma trava: retencao medida decide.
- Horas que cabem, exemplos com premissas declaradas e nao benchmark: imposto e taxa premissa de 12% deixam 334,40 euros. Ferramenta e IA premissa de 50 euros deixam 284,40 euros para tempo e margem. Custo hora carregado premissa de 15 euros permite 18,96 horas com margem zero. Premissa de 25 euros permite 11,38 horas. Premissa de 35 euros permite 8,13 horas. Trocar pelas premissas reais confirmadas antes de qualquer proposta.

Fecha quando: escopo cabe no teto de horas com custo portugues real, setup cobre implantacao, aquisicao cabe no CPL manual com fechamento medido em Portugal, contrato, imposto e forma de pagamento portugueses estao confirmados com fonte propria, e suporte em portugues de Portugal tem dono e horario definidos.

Nao fecha quando: a conta usa custo brasileiro, fechamento brasileiro ou retencao brasileira como se fossem portugueses; quando 380 euros precisam pagar implantacao pesada, suporte amplo e aquisicao fria ao mesmo tempo; ou quando o preco foi escolhido por simetria com R$ 380 sem passar pela tabela da secao 3 preenchida em euros.

Saida honesta ate medir: 380 euros e preco hipotese a testar em piloto portugues com escopo fechado, teto de horas declarado e criterio de parar. Nao e preco provado.

## 7. Precificacao, setup e recorrencia

1. Setup paga implantacao: diagnostico, acesso, tracking, pagina ou ajuste, criativo inicial, onboarding e treinamento do cliente. Setup nao e taxa inventada. E horas de implantacao com preco pela formula da secao 2.
2. Exemplo com premissas declaradas: implantacao de 4 horas a custo hora carregado premissa de R$ 60 custa R$ 240. Com margem alvo premissa de 40% e imposto e taxa premissa de 12%, preco minimo de setup = 240 / (1 - 0,40 - 0,12) = 240 / 0,48 = R$ 500. Implantacao de 8 horas nas mesmas premissas custa R$ 480 e pede setup minimo de R$ 1.000. Se o setup cobrado for menor, a diferenca sai da recorrencia e o payback alonga. Mostrar isso na conta.
3. Recorrencia paga operacao: gestao, suporte dentro do teto, relatorio, QA e melhoria continua dentro do escopo. Fora do escopo e expansao com preco proprio e aceite antes de executar.
4. Isentar setup so com troca declarada: contrato mais longo, pagamento antecipado ou escopo de implantacao menor. Isencao sem troca e desconto escondido.
5. Parcelar setup nao muda o custo de implantacao. Muda o caixa. Payback precisa ser recalculado com o recebimento real, nao com o valor nominal.
6. Reajuste segue contrato e aviso combinado. Preco congelado com custo subindo corroi margem em silencio. Revisar margem por oferta a cada trimestre com custo real.
7. Desconto so em troca de algo que melhore a conta: pagamento a vista, contrato maior, escopo menor, indicacao contratada ou comeco imediato que reduza custo de venda. Desconto por pressao, sem troca, precisa de aprovacao de Thomas e entra na conta como margem menor.

## 8. Payback e caixa

- Payback em meses = CAC completo / lucro bruto mensal por cliente. Exemplo com premissas declaradas: mensalidade R$ 380, margem mensal 60%, lucro bruto mensal de R$ 228. CAC completo premissa de R$ 300 paga em 1,32 mes. CAC premissa de R$ 500 paga em 2,19 meses. Setup recebido reduz o CAC liquido de caixa, setup isentado aumenta.
- Payback maior que a retencao mediana medida significa que metade da coorte sai antes de pagar a aquisicao. Nesse caso, ou o CAC cai, ou a entrada sobe, ou a retencao melhora com prova, ou a oferta para de escalar.
- Sem caixa, aquisicao paga so anda com entrada que cubra CAC e implantacao, ou com payback dentro do caixa disponivel declarado por Thomas. Crescer devendo a propria operacao e decisao de Thomas com a conta na mesa, nunca padrao silencioso.
- Churn precoce e inadimplencia entram no payback da coorte: lucro bruto mensal medio por cliente que entrou, nao por cliente que ficou. Conta so com sobrevivente e vies.

## 9. Custo de suporte e tempo

Suporte e onde a margem de ticket baixo morre. Medir antes de prometer.

1. Registrar tempo por cliente e por tipo: implantacao, gestao de campanha, criativo, conversa com cliente, conversa com lead do cliente quando aplicavel, relatorio, reuniao, retrabalho, crise e QA.
2. Custo de suporte mensal = minutos de suporte no mes / 60 x custo hora carregado de quem atendeu, somando todas as funcoes.
3. Teto de suporte por oferta sai da formula de horas maximas da secao 2. Escopo declara canal, horario, tempo de resposta interno como meta operacional e o que e expansao. Meta interna nao vira garantia ao cliente sem prova operacional.
4. Cliente que estoura o teto dois meses seguidos gera decisao registrada: treinar cliente, corrigir processo, reduzir escopo, subir preco na renovacao ou encerrar bem. Absorver em silencio vira prejuizo cronico.
5. Automacao so entra no custo depois de provar que reduz minuto real sem derrubar qualidade. Automacao prometida nao reduz custo na planilha.
6. Retrabalho por erro interno entra no custo da oferta e no QA. Esconder retrabalho como ajuste maquia margem e capacidade.

## 10. Calibracao em piloto de 30, 60 e 90 dias

Capacidade, margem, fechamento e retencao sao premissas ate este piloto rodar. Piloto nao e escala. Piloto e medicao com teto de clientes, teto de gasto aprovado e criterio de parar definido antes.

### Antes do dia 1

- Congelar premissas na tabela da secao 3, com origem de cada numero.
- Definir denominador de lead, definicao de qualificado, sinal forte e criterio de corte.
- Ligar registro de tempo por cliente e tipo, desde o primeiro cliente.
- Definir teto de clientes do piloto por gestor, abaixo da capacidade premissa, para sobrar folga de medicao.
- Definir quem aprova gasto, preco e excecao: Thomas.

### Dia 30, primeira leitura

- Medido: gasto, leads por denominador, qualificados, propostas, vendas, CPL e CAC completos, horas por cliente por tipo, erros de QA, tempo de primeira resposta.
- Comparar medido com premissa linha a linha. Diferenca vira premissa nova datada, nao edicao silenciosa da antiga.
- Recalcular CPL maximo manual com margem e fechamento medidos, mesmo com amostra pequena, marcando amostra pequena na frase.
- Decisao: manter, corrigir oferta ou processo, testar outra variavel ou parar. Uma variavel por vez quando der.

### Dia 60, segunda leitura

- Medido: recompra ou segundo mes pago, cancelamento precoce, inadimplencia, suporte por cliente, retrabalho, carga em pontos por gestor e fila P1.
- Recalcular LTGP com retencao observada ate aqui, sem projetar o que nao aconteceu. Horizonte observado e horizonte declarado separados.
- Testar se R$ 380 ou 380 euros couberam no teto de horas real. Se nao couberam, decidir escopo, setup ou preco antes de vender mais.
- Decisao de capacidade: pontos por conta recalibrados com hora real. Se a qualidade caiu, capacidade real e menor que a premissa.

### Dia 90, veredito do piloto

- Medido: coorte com 90 dias, retencao, margem por oferta com custo completo, payback da coorte incluindo quem saiu, QA amostral e reclamacao.
- Veredito por oferta: escala com preco e escopo atuais, escala com ajuste declarado, continua piloto com nova hipotese ou para.
- Atualizar tabela de premissas com fato medido onde houver, mantendo premissa onde a amostra nao prova. Amostra pequena nao vira benchmark.
- Contratacao so depois do veredito, ou antes se o gatilho de carga da secao 11 disparar com qualidade em risco. Contratar para cobrir margem negativa nao e solucao.

Registro minimo do piloto: data, oferta, premissa congelada, medido, denominador, tamanho da amostra, decisao, dono e proxima conferencia. Sem registro, piloto vira opiniao.

## 11. Capacidade de celula e ponto de contratacao, resumo economico

Detalhe de equipe, treinamento, certificacao, QA amostral, bastao e fila de especialista fica no arquivo equipe-escala-capacidade.md do gestor de cliente. Aqui fica a trava economica.

1. Celula replicavel: gestores com carteira, analista compartilhado, criativo compartilhado, auditor independente, CRM e playbook de nicho. Crescer por celula, nao por gestor heroico.
2. Faixas iniciais premissa ate piloto, vindas de escala-operacao.md: conta simples 20 a 35 por gestor, media 10 a 20, complexa 4 a 10. Pontos de carga: simples 1, media 2, complexa 4, implantacao soma 1 temporario, crise soma 2, registro ruim soma 1. Capacidade inicial premissa de 25 a 40 pontos.
3. Exemplo matematico: 110 horas produtivas e 4 horas por conta dao 27,5 contas. Operar abaixo disso. Se a hora real por conta subir para 6, a mesma conta da 18,3 contas. Capacidade cai com hora real, nao com vontade.
4. Ponto de contratacao: gestor acima de 80% da capacidade calibrada por duas semanas, P1 estourando repetido, relatorio atrasando, qualidade caindo dois ciclos, hora extra virando rotina, implantacao esperando alem do vendido ou conta critica sem substituto. Abrir contratacao ou reserva treinada antes do colapso, com custo da nova celula entrando na margem antes da venda que ela vai atender.
5. Venda acima da implantacao e do suporte e proibida sem ajustar prazo, preco ou fila com aprovacao. Vender o que a celula nao entrega transforma margem em retrabalho e cancelamento.
6. Nova contratacao precisa de conta: custo mensal completo da funcao, clientes ou pontos que ela absorve, margem por cliente depois dela e mes em que a celula volta ao equilibrio. Sem essa conta, contratacao e aposta.

## 12. Entrada, decisao, saida, prova, risco e escalada

- Quando usar: antes de precificar oferta, aprovar verba de teste, prometer escopo, contratar ou escalar canal.
- Entrada: tabela da secao 3 preenchida com origem de cada numero, escopo fechado e teto de gasto aprovado.
- Decisao: CPL e CAC maximos manuais, teto otimista rotulado, horas maximas por cliente, setup minimo, payback e veredito de fecha ou nao fecha.
- Saida: faixa com rotulo de premissa, criterio de corte, teto de clientes do piloto e proxima conferencia datada.
- Prova: conta refeita a partir das premissas, registro de tempo, coorte e gasto com fonte. Print de plataforma sem denominador nao prova CPL.
- Risco: premissa tratada como fato, margem sem tempo, retencao presumida, custo brasileiro aplicado a Portugal e venda acima da capacidade.
- Escalada: preco fora do padrao, desconto, gasto, promessa, contratacao e escala vao para Thomas com fato, valor, risco, opcoes e recomendacao.

## 13. Parciais declarados

- Ticket, margem e fechamento de Lara e Alpha seguem premissas declaradas. Nao confirmados neste arquivo.
- Custo hora, imposto, ferramenta e horas por cliente nos exemplos de R$ 380 e 380 euros sao premissas de calculo, nao benchmark brasileiro nem portugues.
- Capacidade por gestor e pontos de carga sao premissas ate piloto com registro de tempo.
- Retencao de 6 meses da conta recorrente e premissa. So coorte real transforma em fato.
- Nenhum benchmark externo novo foi inventado ou citado aqui. Benchmark Brasil e Portugal auditavel e item proprio da lista mestra, com nao achado declarado quando for o caso.
