# 27. Checklist de completude e decisões

## 1. Como usar este checklist

1. Este arquivo confere se cada exigência tem casa na documentação e lista decisão pendente com dono. Ele não decide nada sozinho.
2. Status usados: fechada, quando Thomas decidiu e está registrado; proposta, quando Kael ou agente propôs e ainda não virou decisão; pendente, quando falta decisão; bloqueada externa, quando depende de terceiro, como gateway, advogado ou plataforma; a conferir, quando o arquivo esperado ainda não foi localizado nesta pasta no momento da conferência.
3. Proposta nunca vira promessa ao cliente. Pendente nunca é preenchida com número inventado. Bloqueada externa nunca é relatada como pronta.
4. Dono padrão de decisão comercial, preço, promessa, escopo, gasto, envio fora de padrão, apagar e fechar negócio: Thomas. Dono de execução pode ser Kael, agente ou operação, sem tirar de Thomas a decisão que é dele.
5. Conferência feita sobre os arquivos presentes nesta pasta, incluindo o arquivo 19 de API completa.

## 2. Decisões fechadas conferidas

| Exigência | Arquivo principal | Arquivos de apoio | Status |
| --- | --- | --- | --- |
| Assinatura de R$ 1.000 por mês direta, sem R$ 380 antes | 02-oferta-1000-e-downsell-380.md | README.md, 14-financeiro-contrato-renovacao.md, 24-juridico-contrato-lgpd.md | Fechada |
| Downsell de R$ 380 em pagamento único, nunca primeiro mês | 02-oferta-1000-e-downsell-380.md | 14-financeiro-contrato-renovacao.md, 24-juridico-contrato-lgpd.md | Fechada no preço e na natureza, escopo detalhado pendente |
| Sem fidelidade mínima | 02-oferta-1000-e-downsell-380.md | 14-financeiro-contrato-renovacao.md, 24-juridico-contrato-lgpd.md | Fechada |
| Cancelou, sem devolução | 14-financeiro-contrato-renovacao.md | 24-juridico-contrato-lgpd.md | Fechada como decisão comercial, redação final pendente de advogado |
| Sem promessa de resultado | 01-visao-e-promessa.md | 02-oferta-1000-e-downsell-380.md, 24-juridico-contrato-lgpd.md | Fechada |
| Nichos película de controle solar e refrigeração e climatização | 03-nichos-pelicula-refrigeracao.md | README.md, 25-roadmap-dependencias-e-tetos.md | Fechada |
| Oferta El Niño 2027 para esses nichos | 03-nichos-pelicula-refrigeracao.md | README.md, 24-juridico-contrato-lgpd.md | Fechada, sem promessa de demanda |
| Suporte de segunda a sábado, das 8h às 18h | 13-operacao-ciclos-escala.md | README.md, 24-juridico-contrato-lgpd.md, 26-teste-de-aceitacao-final.md | Fechada |
| Problema grave fora do horário de suporte | 13-operacao-ciclos-escala.md | 24-juridico-contrato-lgpd.md | Fechada como exceção, definição de grave pendente |
| Pagamento por Pix, cartão e boleto | 14-financeiro-contrato-renovacao.md | 24-juridico-contrato-lgpd.md, 26-teste-de-aceitacao-final.md | Fechada no meio, gateway pendente |
| CRM com login do cliente e IA avisando quente | 05-fluxo-macro-disparo-ate-anos.md | 06-usuarios-areas-permissoes.md, 07-agentes-construtores-e-operando.md | Fechada |
| Vitor só disparo por enquanto, Thomas closer final na call | 05-fluxo-macro-disparo-ate-anos.md | 06-usuarios-areas-permissoes.md, 13-operacao-ciclos-escala.md | Fechada por enquanto |
| Canais além do disparo com dinheiro entrando | 10-integracoes-canais-bloqueio.md | 25-roadmap-dependencias-e-tetos.md | Fechada na ordem geral, ordem fina pendente |
| Relatório por e-mail, WhatsApp e sistema | 13-operacao-ciclos-escala.md | 26-teste-de-aceitacao-final.md | Fechada |
| Upsell quando volume, custo ou escopo subir | 14-financeiro-contrato-renovacao.md | 02-oferta-1000-e-downsell-380.md | Fechada no gatilho, preço pendente |
| Sistema sob medida como produto à parte | 02-oferta-1000-e-downsell-380.md | 14-financeiro-contrato-renovacao.md | Fechada |
| Dado variável editável com versão, aprovação, teste e histórico | README.md | 01 a 15, 25-roadmap-dependencias-e-tetos.md, 26-teste-de-aceitacao-final.md | Fechada como regra de desenho |
| Imagem da tela antes de construir front | 08-telas-imagem-primeiro.md | imagens/, telas/, 21-telas-aceite-e-estados.md | Fechada como processo |
| QA guardião, auditor diferente e parcial nunca pronto | 11-qualidade-qa-anti-loop.md | 26-teste-de-aceitacao-final.md | Fechada como processo |
| Anti-loop com teto de voltas e tempo | 11-qualidade-qa-anti-loop.md | 25-roadmap-dependencias-e-tetos.md | Fechada como processo, tetos por fase a congelar |
| Zero travessão gigante em texto | README.md | Todos os arquivos | Fechada como regra de escrita, conferência final pendente por arquivo |

## 3. Mapa de completude por tema

| Exigência | Arquivo principal | Apoio e prova | Status |
| --- | --- | --- | --- |
| Visão, problema, promessa permitida e proibida | 01-visao-e-promessa.md | 24-juridico-contrato-lgpd.md | Completo na documentação |
| Oferta de R$ 1.000, downsell de R$ 380 e matemática | 02-oferta-1000-e-downsell-380.md | 14-financeiro-contrato-renovacao.md | Completo, escopo fino do downsell pendente |
| Nichos, calor, El Niño 2027 e sazonalidade | 03-nichos-pelicula-refrigeracao.md | 13-operacao-ciclos-escala.md | Completo na documentação |
| Três camadas e cérebros do sistema | 04-tres-camadas-cerebros.md | 07-agentes-construtores-e-operando.md, 22-contratos-de-agentes.md | Completo na documentação |
| Fluxo macro do disparo até anos de cliente | 05-fluxo-macro-disparo-ate-anos.md | 13-operacao-ciclos-escala.md, 23-operacao-runbooks.md | Completo na documentação |
| Usuários, áreas e permissões | 06-usuarios-areas-permissoes.md | 12-seguranca-juridico-lgpd.md, 26-teste-de-aceitacao-final.md | Completo, alçadas finas pendentes |
| Agentes construtores e agentes operando | 07-agentes-construtores-e-operando.md | 22-contratos-de-agentes.md | Completo na documentação |
| Telas com imagem primeiro | 08-telas-imagem-primeiro.md | imagens/, telas/, 21-telas-aceite-e-estados.md | Completo, aprovação visual por tela pendente de uso |
| Dados e modelo de banco conceitual | 09-dados-banco-modelo.md | 18-modelo-de-dados-fisico.md | Completo na documentação |
| Integrações, canais e bloqueio | 10-integracoes-canais-bloqueio.md | 20-integracoes-detalhadas.md | Completo, canal real depende de conta e política |
| Qualidade, QA e anti-loop | 11-qualidade-qa-anti-loop.md | 26-teste-de-aceitacao-final.md | Completo na documentação |
| Segurança, jurídico e LGPD em visão de sistema | 12-seguranca-juridico-lgpd.md | 24-juridico-contrato-lgpd.md | Completo, revisão jurídica pendente |
| Operação, ciclos e escala | 13-operacao-ciclos-escala.md | 23-operacao-runbooks.md, 25-roadmap-dependencias-e-tetos.md | Completo, números de cadência em proposta |
| Financeiro, contrato e renovação | 14-financeiro-contrato-renovacao.md | 24-juridico-contrato-lgpd.md | Completo, gateway e nota pendentes |
| Roadmap de construção inicial | 15-roadmap-construcao.md | 25-roadmap-dependencias-e-tetos.md | Completo, tetos a congelar por fase |
| Arquitetura e stack | 16-arquitetura-e-stack.md | 17-especificacao-de-codigo.md | Presente na pasta, conferência de conteúdo fora deste arquivo |
| Especificação de código | 17-especificacao-de-codigo.md | 16-arquitetura-e-stack.md, 18-modelo-de-dados-fisico.md | Presente na pasta, conferência de conteúdo fora deste arquivo |
| Modelo de dados físico | 18-modelo-de-dados-fisico.md | 09-dados-banco-modelo.md | Presente na pasta, conferência de conteúdo fora deste arquivo |
| 19-api-completa.md | API completa, rotas, entrada, saída, erro, permissão, idempotência e webhook | 16, 17, 18, 20 | Conferido na pasta |
| Integrações detalhadas | 20-integracoes-detalhadas.md | 10-integracoes-canais-bloqueio.md | Presente na pasta, conferência de conteúdo fora deste arquivo |
| Telas, aceite e estados | 21-telas-aceite-e-estados.md | 08-telas-imagem-primeiro.md, telas/ | Presente na pasta, conferência de conteúdo fora deste arquivo |
| Contratos de agentes | 22-contratos-de-agentes.md | 07-agentes-construtores-e-operando.md | Presente na pasta, conferência de conteúdo fora deste arquivo |
| Operação e runbooks | 23-operacao-runbooks.md | 13-operacao-ciclos-escala.md | Presente na pasta, conferência de conteúdo fora deste arquivo |
| Contrato modelo, LGPD, DPA, opt-out e review gating | 24-juridico-contrato-lgpd.md | 12-seguranca-juridico-lgpd.md | Completo como modelo, uso pendente de advogado |
| Roadmap, dependências, tetos e critério de parar | 25-roadmap-dependencias-e-tetos.md | 15-roadmap-construcao.md, 11-qualidade-qa-anti-loop.md | Completo, tetos propostos a aprovar |
| Aceitação final testável | 26-teste-de-aceitacao-final.md | 11-qualidade-qa-anti-loop.md | Completo como matriz, execução pendente |
| Completude e decisões pendentes | 27-checklist-completude-e-decisoes.md | README.md | Este arquivo |
| Imagens das telas | imagens/ | 08-telas-imagem-primeiro.md, telas/ | Presente, 12 imagens listadas na pasta |
| Descrição tela a tela | telas/ | imagens/, 21-telas-aceite-e-estados.md | Presente, 12 telas descritas |

## 4. Conferência de exigências sensíveis

| Exigência sensível | Onde está tratada | Regra conferida | Falta |
| --- | --- | --- | --- |
| Promessa proibida | 01, 02, 24 e 26 | Sem primeiro lugar, nota mínima, avaliação, citação em IA, venda ou retorno garantidos | Revisão de cada texto real antes de publicar |
| Review gating | 24 e 26 | Proibido filtrar avaliação por nota ou segurar nota baixa fora do Google | Testar fluxo neutro com nota baixa e alta |
| Consentimento e opt-out | 10, 12, 20 e 24 | Base legal registrada, supressão consultada antes de abordar | Base final por fluxo com advogado |
| DPA e subprocessadores | 12 e 24 | Registro vivo, país, função, dado e contrato | Lista real das ferramentas usadas |
| Retenção e direitos do titular | 12, 24 e 26 | Regra por categoria e caminho de pedido | Prazos finais com advogado e encarregado |
| IA sem fingir ser humana | 07, 22, 24 e 26 | Transparência e transferência para humano | Textos finais e limites de autonomia |
| Isolamento entre clientes | 06, 09, 12, 18 e 26 | Cliente não vê dado de outro cliente | Teste executado com prova no servidor |
| Financeiro sem cobrança errada | 14, 24 e 26 | Pix, cartão, boleto, cancelamento e downsell único | Gateway, nota e regras de atraso |
| Variável sem cópia velha | README, 25 e 26 | Versão vigente única com histórico | Faixas e alçadas finais |
| Agente sem ação sensível sozinho | 07, 22, 24 e 26 | Gasto, envio fora de padrão, apagar e fechar exigem alçada | Alçadas por papel registradas |
| Integração com falha visível | 10, 20 e 26 | Falha aparece, não duplica e tem dono | Contas reais e webhooks testados |
| Suporte segunda a sábado, 8h às 18h | 13, 24 e 26 | Horário fechado e exceção grave separada | Definição de grave e fila de plantão |
| Escala sem perder qualidade | 13 e 25 | Piloto antes de escala, matar o que não der sinal | Coorte, margem e suporte medidos |

## 5. Decisões pendentes com dono

Nenhuma decisão abaixo foi tomada neste arquivo. Opções são apenas caminhos para Thomas decidir, com apoio jurídico, contábil ou técnico quando indicado.

| ID | Decisão pendente | Dono | Trava o quê | Opções para decidir, sem escolha feita |
| --- | --- | --- | --- | --- |
| DEC-01 | Gateway de pagamento para Pix, cartão e boleto | Thomas | Cobrança recorrente, webhook, chargeback e baixa automática | Gateway único para os três meios, meios separados, ou início controlado com um meio e entrada dos outros depois |
| DEC-02 | Nota fiscal, recibo, regime e dados de emissão | Thomas, com contador | Cobrança formal e contrato completo | Nota por ciclo, nota por pagamento, recibo quando cabível, sempre conforme orientação contábil |
| DEC-03 | Razão social, CNPJ, endereço e representante que assinam | Thomas | Contrato, nota, gateway e conta | Empresa existente, empresa nova ou outro arranjo lícito definido com contador e advogado |
| DEC-04 | Advogado revisor e versão final do contrato e do DPA | Thomas | Uso do contrato com cliente | Revisão completa antes do piloto ou revisão por partes com trava de uso até fechar |
| DEC-05 | Encarregado de dados e canal do titular | Thomas, com advogado | Aviso de privacidade e direitos do titular | Pessoa interna, pessoa externa ou estrutura definida com orientação jurídica |
| DEC-06 | Escopo exato e prazo do downsell de R$ 380 | Thomas | Proposta, produção e expectativa do cliente | Site e base, diagnóstico e base, ou outro escopo fechado com limite escrito |
| DEC-07 | Vencimento padrão, graça, multa, juros e suspensão por atraso | Thomas, com advogado | Cobrança, pausa e retomada | Regra única para todos ou regra por meio de pagamento, sempre na ficha |
| DEC-08 | Exceções à regra cancelou sem devolução | Thomas, com advogado | Cancelamento, arrependimento e serviço não iniciado | Manter regra com limites legais escritos ou criar exceção comercial expressa |
| DEC-09 | Definição de problema grave fora do suporte | Thomas | Plantão, promessa ao cliente e custo | Lista fechada de graves ou critério por impacto com dono de plantão |
| DEC-10 | Tempo de resposta do suporte dentro do horário | Thomas | SLA, fila e contratação | Meta interna sem promessa contratual ou SLA na ficha com consequência definida |
| DEC-11 | Autonomia da IA e teto de conversa por cliente | Thomas | Atendimento, custo e risco de erro | Rascunho humano, resposta automática em padrão fechado ou autonomia maior após piloto |
| DEC-12 | Verba mínima de tráfego por nicho e por cliente | Thomas, com gestor de tráfego | Campanha, promessa de teste e margem | Mínimo por nicho, mínimo por cidade ou teste sem tráfego pago no início |
| DEC-13 | Titularidade de conta de anúncio, Google, Instagram, site e domínio | Thomas, com advogado | Entrada, saída e retenção do cliente | Conta do cliente desde o início ou criação assistida com transferência registrada |
| DEC-14 | Subprocessadores aprovados e países de tratamento | Thomas, com encarregado | LGPD, DPA e uso de IA | Lista mínima do piloto ou lista ampla já revisada antes de escalar |
| DEC-15 | Prazos de retenção por categoria de dado | Thomas, com advogado e contador | Eliminação, backup e prova | Tabela final por categoria com prazo e dono de eliminação |
| DEC-16 | Base legal final de prospecção por canal | Thomas, com advogado | Disparo, ligação, e-mail e escala | Consentimento comprovável ou outra base validada com registro completo |
| DEC-17 | Foro, assinatura eletrônica e forma de aceite | Thomas, com advogado | Contrato e prova de contratação | Aceite em tela, assinatura eletrônica ou assinatura tradicional conforme canal |
| DEC-18 | Reajuste da mensalidade e regra para cliente antigo | Thomas | Renovação de anos e margem | Preço travado por período, reajuste anual avisado ou nova proposta por ciclo |
| DEC-19 | Preço e gatilho de upsell por volume, cidade e unidade | Thomas | Expansão sem prejuízo | Tabela de upsell, proposta caso a caso com piso, ou pacote por faixa de volume |
| DEC-20 | Faixas permitidas e alçadas do motor de variáveis | Thomas | Autonomia da operação e dos agentes | Alçada estreita no piloto ou alçada maior com auditoria reforçada |
| DEC-21 | Tamanho, cidade e nicho da coorte piloto | Thomas | Piloto, suporte e critério de escalar | Coorte pequena de um nicho, coorte dos dois nichos ou piloto por cidade |
| DEC-22 | Ordem fina dos canais depois do disparo | Thomas | Aquisição e gasto de mídia | Instagram, YouTube, Google e Meta em ordem definida por sinal e caixa |
| DEC-23 | Frequência final de social e aprovação de conteúdo | Thomas | Escopo de R$ 1.000 e custo de produção | Referência inicial mantida, reduzida ou configurada por cliente na ficha |
| DEC-24 | Prazo de onboarding e primeira entrega | Thomas | Expectativa, suporte e cancelamento cedo | Prazo padrão por escopo ou prazo fechado caso a caso na ficha |
| DEC-25 | Exportação de dados no encerramento, formato e prazo | Thomas, com advogado | Saída do cliente e LGPD | Exportação padrão do sistema ou exportação assistida com prazo na ficha |
| DEC-26 | Marca, domínio e uso do nome Nyroh em contrato e site | Thomas | Identidade, contrato e presença pública | Manter nome de trabalho, registrar marca ou trocar antes de escalar |
| DEC-27 | Contratação e dono de suporte, produção e tráfego na escala | Thomas | Qualidade, custo e margem | Contratar por gargalo provado, freelancer por demanda ou agente com supervisão |


## 6. Checklist antes de vender a primeira assinatura

1. Contrato, DPA, aviso de privacidade e ficha de escopo revisados pelo advogado.
2. Gateway decidido, conta aprovada e pagamento de teste confirmado e relido.
3. Nota ou recibo definido com contador.
4. Escopo do R$ 1.000 e escopo do downsell de R$ 380 fechados em ficha padrão.
5. Suporte de segunda a sábado, das 8h às 18h, com fila, dono e definição de grave.
6. Base legal, opt-out e supressão testados.
7. Isolamento entre cliente A e cliente B testado com prova no servidor.
8. IA testada sem fingir ser humana e com transferência para humano.
9. Textos de venda conferidos contra promessa proibida e review gating.
10. Matriz do arquivo 26 sem grave aberto e sem parcial escondido.
11. Decisões DEC-01 a DEC-17 fechadas ou marcadas como bloqueio externo com dono, sem venda prometendo o que falta.
12. Thomas aprovou preço, promessa, escopo e texto final que o cliente vai ver.

## 7. Checklist antes de escalar

1. Piloto com conversão, custo humano, suporte, cancelamento e margem medidos.
2. Qualidade premium mantida sem template genérico chamado de premium.
3. Canal novo com base legal, política conferida, dono e critério de matar.
4. Nicho novo com oferta, script, produção, suporte e jurídico próprios.
5. Subprocessadores, retenção e direitos do titular funcionando em volume.
6. Financeiro sem cobrança duplicada, sem cobrar cancelado e com estorno tratado.
7. Variáveis com alçada e histórico auditados.
8. Agentes com trava de duplicidade, transferência e falha visível.
9. Relatório batendo com servidor em e-mail, WhatsApp e sistema.
10. Decisão de escalar registrada por Thomas, com teto novo e critério de parar.

## 8. Resultado desta conferência

1. A documentação presente cobre visão, oferta, nichos, camadas, fluxo, permissões, agentes, telas, dados, integrações, QA, segurança, operação, financeiro, roadmap, arquitetura, código, dados físicos, integrações detalhadas, telas e estados, contratos de agentes, runbooks, jurídico e LGPD, roadmap com tetos, aceitação final e este checklist.
2. Arquivo 19 de API completa conferido na pasta e mapeado acima.
3. As decisões que travam venda e escala estão listadas com dono, em especial gateway, nota, contrato final, escopo do downsell, atraso, grave fora do suporte, autonomia da IA, subprocessadores, retenção e base legal de prospecção.
4. Nada neste checklist autoriza vender, cobrar, disparar ou publicar promessa nova. Autorização continua sendo decisão registrada de Thomas, com revisão jurídica quando o item exigir.
