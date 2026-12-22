# Auditoria volta 2, olho de dono, construtor de funil Vektor Nyroh

Data: 21 de dezembro de 2026
Auditor: agente diferente de quem construiu, leitura sem explicação prévia.
Conferido por mim: AUDITORIA-OLHO-DONO.md da volta 1, LISTA-MESTRA-CONSTRUTOR.md, MATRIZ.md, CEREBRO-CONSTRUTOR.md, pacote redesenho-aquisicao/pacote-aquisicao-macro-filhos.json inteiro por contagem e amostra, validador_clareza.py lido e rodado na v2 e no pacote, test_validador.py rodado, catalogo/PROVA-USO-ESPECIFICO.json e amostra de catalogo-uso.json, importar_pacote.py lido, prova-importacao.json da volta 1.
Nada gasto, enviado, apagado ou tocado em produção.

## Veredito geral

Avanço real e grande sobre a volta 1. Ainda reprovado como pronto para entregar a Thomas como 100%.
Resultado: 6 sim, 5 parcial, 0 não por item da lista mestra. Na volta 1 foram 3 sim e 8 parcial.
O que fechou: macro de 3 fases, grade de canais 4, 6 e 11, portal neutro lead_mql sem oferta fake no pacote, decisão Sim, Não e espera com downsell R$ 380 e caminho do não nomeado por canal, nicho película e refrigeração no subtítulo de entrada, catálogo de uso específico por card e leis da auditoria no cérebro.
O que ainda reprova: filho continua com a mesma assinatura de types nos 21 canais, conversa sempre whatsapp_flow com a mesma config, documento de subfunil idêntico nos 21, validador com conjunto FAKE definido e nunca usado, pacote v3 sem importação nova e sem print novo. Sem print v3 aberto, clareza de tela continua não provada, e print da volta 1 é evidência do erro, nunca prova da correção.

## Conferência das correções pedidas na volta 1

1. Fake visível no desenho, corrigido no pacote. Busquei no pacote inteiro: 50% zero, R$ 50 zero, CTR zero, CPC zero, bio.link zero, seusite zero, qr.evento zero, Garantia 7d zero, 4.9 zero, 1.4k zero, Sem dono zero, lead_magnet_download zero. Portal do macro e das fases é sempre lead_mql, com dono e próximo passo no subtítulo. Métricas todas zero, ticket só em Cliente R$ 1.000 e Downsell R$ 380. Ressalva: isso prova o dado do pacote, não a tela. Template lifecycle_trigger do lead_mql, whatsapp_chat do whatsapp_flow e browser_window_page do downsell só se provam com print v3, que não existe.
2. Dinheiro fake do dashboard, nomeado e contido no dado. Pacote sem receita, sem custo e sem conversão inventada. Matriz nomeia que receita e lucro do print da volta 1 vieram de seed do servidor local de QA. Falta a prova de tela de que o dashboard v3 não herda esse seed. Sem print v3, parcial.
3. Dashboard lendo canal como etapa, melhorou no macro e não morreu na fase. Macro agora tem 3 nós de fase, então o dashboard do macro lê no máximo 3 fases em prioridade. Mas a fase Depois, expandir tem 11 portais de canal em grade de 2 colunas, e o dashboard ordena por x. Com visitors maior que zero, canal volta a virar etapa em cascata dentro da fase. A regra está escrita no cérebro, a prova de tela não existe e o risco de semântica continua aberto.
4. Filhos diferenciados, parcial. Entrada, captura, conversa e caminho do não têm rótulo próprio nos 21, por exemplo Follow-up pelo sinal no disparo, Nova tentativa com horário marcado na ligação, Retargeting de quem viu e não chamou no Meta Ads. OpsRules da entrada é própria por canal, com checklist próprio. Mas a assinatura de types é uma só nos 21 filhos: lead_mql, lead_mql, whatsapp_flow, lead_sql, closer_meeting, lead_opportunity, subscription_mrr, cs_welcome_kickoff, downsell, lead_mql. Config de conversa é idêntica nos 21, inclusive ligação quente, parceria e indicação virando whatsapp_flow com exactMessage vazia. Documento Como construir tem conteúdo idêntico nos 21, só muda o título. É caminho com nome próprio e esqueleto igual. Melhor que a volta 1, ainda não é 21 caminhos pensados por dentro.
5. Essência no filho, entrou. Decisão na call com arestas sim, fechou, não, preço e espera ou não nos 21. Downsell R$ 380 só com objeção de preço real, voltando para onboarding. Caminho do não volta para Call com Thomas quando esquenta. Onboarding Raphael e Luiz nos 21. Película e refrigeração no subtítulo de entrada dos 21, como texto, não como etiqueta estruturada. Proposta como nó sumiu e virou Decisão na call. A lista mestra pede conversa, call, proposta, cliente e onboarding. Quem lê o filho não vê a proposta de R$ 1.000 como peça própria.
6. Catálogo de uso, corrigido no essencial. PROVA-USO-ESPECIFICO.json mostra 11 campos de texto com 266 textos únicos em 266, inclusive residual sem label, type e shortDesc. Amostra lida por mim, lead_mql, whatsapp_flow, downsell e meta_ads, traz campo real de config, vizinho confundível com sinal próprio, defaults fake nomeados, template, paleta, dimensão e blocos recomendados. Dá para escolher entre lead_mql e lead_sql e entre meta_ads e meta_lead_ads sem explicação. Ressalva de qualidade: o esqueleto de frase por papel operacional ainda aparece, há erro de português como Sem sem campo específico, métrica de whatsapp_flow fala em entrega, bounce e opt-out, que é métrica de disparo e não de conversa 1 a 1, e o vizinho do downsell é presell, que não é a confusão real. Sim no critério da lista, com ressalva registrada.
7. Validador endurecido, parcial. Rodei eu mesmo: test_validador.py passou, v2 reprovada com exit 1, 146 nós e 10 erros nomeados, pacote aprovado com exit 0, macro 3 portais, fases 4, 6 e 11 portais, 21 filhos de 10 nós e 11 arestas. Confere sobreposição aproximada, portal lead_mql, altura sem exceção de portal, filho idêntico por rótulo, essência e ramo Sim e espera. Furos que eu achei lendo o código: o conjunto FAKE de types com template que inventa oferta está definido na linha 7 e nunca é usado, então entrada de filho com type fake passaria. Filho idêntico só compara type e label depois da entrada, e como 3 rótulos mudam, a assinatura de types igual nos 21 passa. Não confere childFunnelId vazio no pacote, string fake no texto, config de conversa idêntica, documento idêntico nem semântica do dashboard. Gate melhor, ainda com falso pronto possível.
8. Print novo, não existe. Julgamento no item 9 abaixo.

## Teste de 3 segundos, olho de dono, sobre o dado do pacote

Sem print v3, este teste é sobre estrutura e rótulo, não sobre tela. Tela continua não provada.

1. Macro, sim na estrutura. Três fases numeradas, Agora, vender, Depois, escalar, Depois, expandir, dono e próximo passo no subtítulo, zona de 540 por 560 por fase, sem aresta entre fases. Dono entende onde atacar primeiro. Falta número grande de decisão e gargalo, tudo zero honesto, então a próxima ação vem do subtítulo, não de um número.
2. Fase, sim na grade, parcial na altura. Agora, vender tem 4 canais em grade 2 por 2, cabe numa vista. Depois, escalar tem 6. Depois, expandir tem 11, zona de 1160 por 2200, último card em y 1860. Prioridade completa da fase 3 exige rolagem longa. Aceitável por ser a fase de depois, mas não é vista única.
3. Filho, parcial. Linha principal de 8 nós vai de x 60 até x 3140, largura total perto de 3400 com o card. Entrada e conversa aparecem, cliente e onboarding ficam fora da primeira vista e exigem rolagem horizontal longa. Decisão, downsell e caminho do não estão embaixo da decisão, o que lê bem. Dono entende o caminho pelo rótulo, não vê o caminho inteiro de uma vez.
4. Confiança no escrito, sim no pacote. Sem oferta inventada, sem número inventado, dono nomeado em portal e entrada, zero honesto. A desconfiança que resta é de template e de dashboard, e só print v3 resolve.

## Veredito por item da lista mestra

| Item | Veredito | Evidência e furo |
|---|---|---|
| 1. Catálogo completo 266 reconciliado | sim | Mantido da volta 1. 266 nós, types e labels únicos, 98 núcleo e 168 estendidos, categorias somam 266, fonte por item. PROVA-USO-ESPECIFICO.json reconfirma total, categorias, 25 domínios e cobertura das fontes reais. |
| 2. Uso, não uso, entrada, saída, métrica, peça e erro por card | sim | 11 campos com 266 textos únicos em 266, inclusive residual sem nome do card. Amostra com config real, vizinho confundível, defaults fake nomeados e blocos recomendados. Ressalva: esqueleto por papel, erro de português pontual, métrica de whatsapp_flow com cara de disparo e vizinho fraco no downsell. Não reprova o critério, fica como dívida de qualidade. |
| 3. Cérebro do agente atualizado, essência preservada | sim | Leis da auditoria entraram no CEREBRO-CONSTRUTOR.md: macro máximo 6 nós, portal neutro lead_mql, filho idêntico reprova, dinheiro fake grave, altura sem exceção, validador com sobreposição e essência, catálogo genérico não é especialista. Essência Nyroh, papéis e hierarquia preservados. Ressalva: lei da prova ainda fala em importar em duas passadas, e o importador v3 já é em três passadas, filhos, fases e macro. Corrigir o texto. |
| 4. Estudo visual de referências com cobertura honesta | sim | Mantido da volta 1, 498 linhas, cobertura separada entre aberto, busca e herdado, limite de vídeo e login nomeado. |
| 5. Regras anti emaranhado | sim | Causa raiz nomeada, dashboard ordena por x em buildWaterfallSteps. Regra de macro só com fase, canal dentro da fase, portal neutro, altura sem exceção e decisão Sim, Não e espera estão escritas e aplicadas no pacote. Ressalva: regra escrita não prova dashboard da fase, que ainda pode ler 11 canais como etapa quando houver volume. Isso cai nos itens 8 e 9, não na regra. |
| 6. Validador reprova v2 e aprova redesenho | parcial | Rodado por mim: v2 exit 1 com 10 erros, pacote exit 0 com macro 3, fases 4, 6 e 11 e 21 filhos de 10 nós, teste passou. Mas FAKE definido e nunca usado, filho com mesma assinatura de types passa, e não confere childFunnelId, string fake, config idêntica, documento idêntico nem dashboard. Aprovar aqui ainda não prova clareza nem caminho próprio. |
| 7. Redesenho aquisição, macro prioridade, 21 filhos próprios | parcial | Macro 3 fases e grade 4, 6 e 11, sim. Decisão Sim, Não e espera, downsell R$ 380 controlado, caminho do não próprio no rótulo e voltando para a call, nicho no subtítulo, onboarding Raphael e Luiz, sim. Parcial porque types são idênticos nos 21, conversa é sempre whatsapp_flow com a mesma config e mensagem vazia, documento de subfunil é idêntico nos 21 sem subfunil construível provado, proposta não existe como nó ou peça e nicho é texto em subtítulo, não etiqueta. |
| 8. Pacote importável por API e MCP, prova de criação e releitura | parcial | Importador em três passadas está correto na leitura: filhos primeiro, fases ligando canal por prioridade, macro ligando fase, releitura de macro, fases e filhos, e tentativa de MCP tools/list gravando na prova. Mas prova-importacao.json em arquivo ainda é a da volta 1, macro de 21 nós e filhos de 7 a 8 nós. Pacote v3 não tem importação nova provada, e prova de MCP em arquivo ainda não existe, só existe no código do importador. Preview online segue bloqueio externo nomeado, SSO Vercel com 302 sem sessão, dono Thomas ou rota autenticada do pai. |
| 9. Print canvas e dashboard comparado com referência de clareza | parcial | Não há print v3. Prints da volta 1, macro-canvas-1920.png e macro-dashboard-1920.png, são evidência do erro, fake de template e dinheiro de seed, e a matriz diz isso com honestidade. Julgamento: preview SSO é bloqueio externo nomeado com dono, Thomas ou rota autenticada do pai. Servidor local caído não é bloqueio externo, é contorno interno, porque o código local existe em workspace/vektor-deploy-2026-12-21 e servidor local se sobe de novo sem gastar, enviar ou tocar produção. Logo o item é parcial com uma parte externa nomeada, não bloqueio externo inteiro. Sem print de macro, fase, um filho de Agora, vender e dashboard v3 abertos e comparados, clareza de tela segue não provada. |
| 10. Matriz final sim parcial não com evidência e bloqueio nomeado | parcial | Matriz melhorou muito: nomeia auditoria da volta 1 reprovada, print da volta 1 como parcial reprovado, dinheiro fake de seed, importação v3 e print novo como parcial e preview SSO como não com dono. Ainda infla sim em validador endurecido e redesenho sim interno, onde este auditor acha parcial, e afirma importador pronto com prova MCP em arquivo, quando a prova em arquivo ainda é da volta 1 e sem MCP. Matriz honesta no grave, otimista no detalhe. |
| 11. Auditor diferente, olho de dono | sim | Esta auditoria volta 2, com validador rodado por mim, pacote contado por mim e furos nomeados por item, sem explicação prévia de quem construiu. |

## Furos que restam, em ordem de gravidade

1. Sem prova de tela v3. Nenhum print de macro, fase, filho e dashboard da correção. Tudo que fechou fechou no dado e no código. Template, dashboard e dinheiro de seed só se provam na tela aberta.
2. Filho com esqueleto igual nos 21. Mesma assinatura de types, conversa sempre whatsapp_flow com config idêntica e mensagem vazia, documento de construção idêntico. Rótulo próprio não é caminho próprio por dentro.
3. Validador com FAKE morto no código. Type que inventa oferta em entrada de filho não reprova. Filho idêntico por type passa. Gate ainda gera falso pronto.
4. Pacote v3 sem importação provada. Importador pronto não é importação feita. Prova em arquivo é da volta 1, com macro e filhos antigos, e sem MCP.
5. Dashboard da fase ainda pode ler canal como etapa. Fase Depois, expandir com 11 portais em grade, ordenada por x no dashboard quando houver volume.
6. Filho largo demais para vista única. Linha principal perto de 3400 de largura, cliente e onboarding fora da primeira vista.
7. Proposta ausente como peça e nicho só em texto. Decisão na call cobre o sim e o não, mas a proposta de R$ 1.000 não aparece como nó, documento ou peça ligada, e película e refrigeração não são etiqueta estruturada.
8. Matriz otimista no detalhe e cérebro desatualizado num ponto. Sim inflado em validador e redesenho, prova MCP em arquivo afirmada sem arquivo, e lei da prova falando em duas passadas quando o importador é de três.

## O que está bom e deve ser preservado

1. Macro de 3 fases com dono e próximo passo, sem aresta entre fases.
2. Grade de canais 4, 6 e 11 com portal neutro lead_mql e zero honesto.
3. Decisão Sim, Não e espera com downsell R$ 380 controlado e caminho do não voltando para a call.
4. Catálogo de uso específico com config real, vizinho confundível e defaults fake nomeados.
5. Leis da auditoria no cérebro e matriz nomeando print antigo como evidência de erro.
6. Importador em três passadas com releitura desenhada e MCP no código.

## Correção mínima para fechar

1. Subir o servidor local de novo, importar o pacote v3 nele, reler e gravar prova nova em arquivo, com MCP tools/list na mesma prova. Isso é contorno interno, sem custo e sem produção.
2. Print v3 aberto e comparado por escrito: macro, fase Agora, vender, um filho de Agora, vender e dashboard do macro e da fase. Conferir template sem fake, dashboard sem dinheiro de seed e sem canal virando etapa.
3. Diferenciar o filho por dentro pelo menos nos 4 de Agora, vender: conversa com type e config do canal, mensagem ou roteiro próprio quando houver, e documento de construção próprio. Ligação quente não pode ser whatsapp_flow genérico.
4. Ligar o conjunto FAKE no validador para entrada e portal, reprovar assinatura de types idêntica quando config e documento também forem idênticos, e conferir string fake e childFunnelId no pacote.
5. Colocar proposta de R$ 1.000 como peça ligada à decisão e nicho película e refrigeração como etiqueta, não só subtítulo.
6. Corrigir matriz e cérebro: validador e redesenho como parcial até print e importação v3, prova MCP só depois de existir em arquivo, lei da prova em três passadas.

## Bloqueio externo nomeado

Preview online protegido por SSO Vercel, 302 sem sessão. Dono: Thomas ou rota autenticada do pai. Homologação de Thomas abrindo macro, fase e um filho também é externa e pendente. Correção de template e de dashboard no front, se o print v3 mostrar que precisa, exige sim específico de Thomas, dono Thomas, porque front que funciona se preserva e produção não se toca sem aprovação.
Servidor local caído não entra como bloqueio externo. É item interno com contorno pronto, subir de novo e importar o v3 localmente.
