# Auditoria olho de dono, construtor de funil Vektor Nyroh

Data: 21 de dezembro de 2026
Auditor: agente diferente de quem construiu, leitura sem explicação prévia.
Escopo conferido: LISTA-MESTRA-CONSTRUTOR.md, MATRIZ.md, CEREBRO-CONSTRUTOR.md, prints prova/macro-canvas-1920.png e prova/macro-dashboard-1920.png abertos, catálogo 266, validador rodado por mim na v2 e no pacote, prova de importação, pacote macro e 21 filhos.
Nada gasto, enviado, apagado ou tocado em produção.

## Veredito geral

Reprovado como pronto. Não entregar a Thomas como 100%.
Resultado: 3 sim, 8 parcial, 0 não por item da lista mestra.
Parcial nunca é pronto. A estrutura macro mais filhos é o avanço real e resolve o emaranhado de 146 etapas numa camada só. O que reprova é a essência ainda fake na tela e no conteúdo: template com número e oferta inventados, dashboard que ainda lê canal como etapa em sequência e mostra dinheiro fake, 20 filhos com a mesma cauda copiada, catálogo de uso genérico por categoria e validador cego para esses furos.

## Teste de 3 segundos, olho de dono

Canvas macro:
1. Fases, sim. Em 3 segundos leio três colunas, Agora vender, Depois escalar, Depois expandir, com cor própria.
2. Prioridade, sim parcial. Número 01 a 21 no título de cada card diz a ordem. Mas a tela de 1920 só mostra o topo, cerca de 9 cards inteiros ou cortados. O resto exige rolagem longa numa zona Depois expandir de 4450 de altura. Prioridade completa não cabe numa vista.
3. Onde clicar, sim. Botão preto Entrar no subfunil em cada card é óbvio.
4. O que atacar agora, parcial. A coluna Agora vender tem 4 canais, mas nenhum número grande de decisão, nenhum gargalo, nenhuma ação única destacada. Todos os cards têm o mesmo peso e o mesmo zero pequeno. Dono entende a ordem, não entende a próxima ação única.
5. Confiança no que está escrito, não. O card 01 diz Sem dono no print, embora o subtítulo do pacote diga Dono Vitor. O card 03 anuncia 50% OFF 1º mês, oferta que não existe na essência Nyroh. O card 14 anuncia R$ 50 p/ ambos, comissão de indicação não aprovada. Meta mostra 4.9, 1.4k, CTR 2.1% e CPC R$ 0.58. YouTube mostra CTR 1.8%. Google orgânico mostra CTR 4.8%, seusite.com.br/oferta e Garantia 7d. Instagram mostra bio.link/oferta. QR mostra qr.evento/checkin. Isso é template fake com cara de dado e de oferta. Zero honesto está só nas métricas pequenas do rodapé do card.
6. Sobreposição, não achei card sobre card no macro nem nos filhos pela conferência de coordenadas com dimensão do catálogo. O problema visual não é sobreposição, é altura, rolagem, card cortado na borda inferior do print e fake dentro do card.

Dashboard macro:
1. Emaranhado, sim, ainda emaranhado na semântica. Saiu de 146 etapas para 21 etapas mapeadas, mas continua lendo 21 canais paralelos como funil em sequência, com Topo no canal 01 e perda de menos 0% nos outros 20. Canal não é etapa. O próprio cérebro do construtor proíbe isso na lei 8 e a entrega viola a lei.
2. Número mentiroso, grave. Com tudo zero no topo, a tabela mostra Taxa Etapa 100% para os 21 canais. A barra roxa aparece preenchida mesmo com volume 0.
3. Dinheiro fake, gravíssimo. O bloco financeiro do dashboard, no escopo Nyroh Aquisição Macro Prioridade, mostra Receita Bruta R$ 1.251.524,00, Anúncios mais Custos R$ 54.260,00, Lucro Líquido Real R$ 1.197.264,00 e Margem Real 95.66%. Nada disso é dado Nyroh. A MATRIZ.md não nomeia esse furo. Só nomear template Meta e Google subestima o problema.
4. Decisão em 3 segundos, não. Dez caixas de KPI zeradas, lista de 21 canais como cascata e gargalo genérico não dizem onde atacar. Dizem só que não há dado, e ainda assim mostram lucro milionário embaixo.

## Veredito por item da lista mestra

| Item | Veredito | Evidência e furo |
|---|---|---|
| 1. Catálogo completo 266 reconciliado | sim | Conferi catalogo-bruto.json. 266 nós, 266 types únicos, 266 labels únicos, 98 núcleo mais 168 estendidos, categorias traffic 67, action 115, sales 45, page 39, soma 266. Cada item tem categoria, campos, template visual, métrica, ícone e fonte com arquivo e linha. Duplicado de paleta e ícone nomeado, não escondido. |
| 2. Uso, não uso, entrada, saída, métrica, peça e erro por card | parcial | CATALOGO-USO-CARDS.md tem 266 seções e os 7 campos em todas. Mas é template de script, não especialista por card. Entrada tem 1 texto único para os 266. Saída tem 1 texto único. Erro comum tem 1 texto único. Quando não usar, métrica que move e peça ligada têm só 4 textos únicos, um por categoria. Quando usar só troca o nome do card. Isso não ensina a escolher entre cards parecidos nem o erro próprio de cada um. |
| 3. Cérebro do agente atualizado, essência preservada | parcial | CEREBRO-CONSTRUTOR.md existe, ponteiro na casa CEREBRO.md existe, hierarquia, ofertas, papéis de Thomas, Vitor, Raphael e Luiz estão escritos. Mas o cérebro não impediu a própria entrega de violar zero honesto, decisão Sim Não espera, dashboard sem misturar canal com etapa e capa real. Falta regra operacional de escolher card cujo template não inventa oferta nem número, e falta gate contra dinheiro fake herdado do dashboard. Documento bom, governo ainda fraco. |
| 4. Estudo visual de referências com cobertura honesta | sim | estudo-visual/ESTUDO-VISUAL-FUNIS.md, 498 linhas, separa aberto e lido, busca lida e herdado, nomeia limite de vídeo, login e imagem. Regras aplicáveis claras, uma linha só, um nível por vez, capa real, número grande, zero honesto. Ressalva registrada no próprio estudo, parte da cobertura é busca e herdado, não página aberta nesta rodada. |
| 5. Regras anti emaranhado | parcial | As 8 leis estão certas no papel e a causa raiz está nomeada, dashboard ordena por x em buildWaterfallSteps. Mas a entrega ainda emaranha no dashboard, 21 canais como sequência, e a regra de altura ganhou exceção de portal que deixa o macro com 3900 de altura aprovado. Falta regra contra filho idêntico, template fake e dinheiro fake de escopo herdado. |
| 6. Validador reprova v2 e aprova redesenho | parcial | Rodei eu mesmo. test_validador.py passou. Na v2, canal-aquisicao-nyroh-v2.json, saída reprovada, exit 1, 146 nós, 125 arestas, 10 erros nomeados. No pacote, aprovado, exit 0, macro 21 portais e 21 filhos de 7 a 8 nós. Mas o validador é cego para o que reprova no olho de dono: não confere sobreposição, template fake, oferta inventada, dinheiro fake, filho idêntico, ausência de downsell, ausência de decisão Sim Não, childFunnelId vazio no pacote e dashboard lendo canal como etapa. Aprovar aqui não prova clareza. |
| 7. Redesenho aquisição, macro prioridade, 21 filhos próprios | parcial | Macro com 3 fases e 21 portais numerados, sim. Cada filho desemboca em conversa, qualificado, call, proposta, cliente R$ 1.000 e onboarding Raphael e Luiz, com origem no subtítulo, sim. Caminho curto próprio, não. 20 dos 21 filhos têm a cauda idêntica Captura, Conversa, Qualificado, Call com Thomas, Proposta, Cliente, Onboarding, com os mesmos types. Só muda o card de entrada e o checklist dele. Captura como lead_magnet_download depois de ligação quente, indicação, parceria e afiliado não faz sentido de canal. Não há decisão Sim, Não e espera, não há caminho de não fechou com retargeting ou follow-up, não há downsell R$ 380, não há película nem refrigeração, não há subfunil construível provado dentro do filho. A aresta Call para Proposta chamada não fechou na call ainda sugere que proposta é só resgate, sem ramo de fechou na call. É esqueleto repetido, não 21 caminhos pensados. |
| 8. Pacote importável por API e MCP, prova de criação e releitura | parcial | prova-importacao.json mostra importação local em 127.0.0.1:4177, 21 filhos com status 201, macro fnl-d3664ed3 com 21 nós e 21 portais com filho, releitura com nome, nós e arestas por filho. Importador em duas passadas está correto, filhos primeiro, macro depois com childFunnelId. Mas o pacote sozinho tem childFunnelId vazio, depende do importador. Preview online não foi provado, bloqueio externo nomeado na matriz, SSO Vercel com 302 sem sessão, dono Thomas ou rota autenticada do pai. Prova de MCP não está em arquivo na pasta prova, só afirmada na matriz. Local sim, preview e MCP em arquivo não. |
| 9. Print canvas e dashboard comparado com referência de clareza | parcial | Os dois prints existem em 1920 e foram abertos por mim. Canvas mostra fases e botão de entrada. Mas mostra só o topo do macro, cards cortados, fake de template e Sem dono contraditório. Dashboard mostra 21 etapas em sequência, taxa 100% com zero e dinheiro fake milionário. Não há print de filho nem de subfunil, não há comparação escrita print contra referência. Print como prova de existência, sim. Print como prova de clareza, não. |
| 10. Matriz final sim parcial não com evidência e bloqueio nomeado | parcial | MATRIZ.md existe e nomeia bloqueio de preview com dono. Mas infla sim: marca uso por card sim, validador sim, redesenho sim e print sim onde o olho de dono acha parcial. Omite dinheiro fake do dashboard, 50% OFF, R$ 50 de indicação, Sem dono no card 01, filhos idênticos, catálogo de uso genérico e ausência de downsell e de nichos. Template fake nomeado só para Meta e Google, parcial subestimado. |
| 11. Auditor diferente, olho de dono | sim | Esta auditoria. Veredito de reprovação como pronto, com furos nomeados por item, sem explicação prévia de quem construiu. |

## Furos graves em ordem

1. Dinheiro fake no dashboard do macro, receita de R$ 1.251.524,00 e lucro de R$ 1.197.264,00 com margem 95.66% num funil zerado. Isso quebra confiança na hora e pode induzir decisão errada.
2. Oferta fake em card, 50% OFF 1º mês na reativação e R$ 50 p/ ambos na indicação. Não é só número ilustrativo, é promessa comercial que Thomas nunca aprovou.
3. Dashboard ainda lê canal como etapa, 21 etapas em cascata com perda entre canais que não têm relação de sequência. O emaranhado diminuiu de tamanho, não morreu.
4. Filhos idênticos, 20 de 21 com a mesma cauda e os mesmos types. Template repetido fingindo caminho próprio de canal.
5. Essência incompleta no desenho, sem downsell R$ 380, sem película, sem refrigeração, sem decisão Sim Não espera, sem retargeting no caminho do não, sem ramo de fechamento na call.
6. Catálogo de uso genérico, entrada, saída e erro com 1 texto para 266 cards. Especialista de card ainda não existe, existe índice completo com texto de categoria.
7. Validador com exceção que aprova altura 3900 e cego para fake, sobreposição, filho idêntico e semântica do dashboard. Gate fraco gera falso pronto.
8. Macro alto demais para decisão, zona Depois expandir com 4450 de altura e print mostrando só o topo. Prioridade existe no número, não na vista inteira.
9. Dono contraditório na tela, card 01 Sem dono no print contra Dono Vitor no pacote. Template manda mais que o dado gravado.
10. Matriz otimista demais, sim onde é parcial e omissão dos furos graves acima. Sem corrigir a matriz, a próxima volta nasce enganada.

## O que está bom e deve ser preservado

1. Catálogo bruto de 266 com fonte por item, reconciliação fechada e duplicado nomeado.
2. Causa raiz do emaranhado identificada no código, dashboard ordena por x.
3. Estrutura macro com fases e portal para filho, sem aresta entre canais, resolvendo as 146 etapas numa camada.
4. Importação local em duas passadas com releitura no servidor, 22 criações provadas em arquivo.
5. Estudo visual com cobertura honesta e regras de clareza aplicáveis.
6. Papéis certos no desenho, Thomas fecha, Vitor no disparo, Raphael e Luiz no onboarding.

## Correção mínima para a próxima volta

1. Tirar ou neutralizar todo fake visível sem mudar front por conta própria: escolher type de card sem oferta e número inventados no template, ou registrar decisão externa de Thomas para corrigir o front. Inclui 50% OFF, R$ 50, 4.9, CTR, CPC, bio.link, seusite, qr.evento, Garantia 7d e Sem dono.
2. Resolver o dinheiro fake do dashboard no escopo do macro, ou nomear como bloqueio externo com dono e prova, sem deixar lucro milionário em funil zerado.
3. Fazer o dashboard do macro ler canal como canal, ranking por prioridade e fase, nunca cascata de retenção entre canais. Se o front não permite, nomear bloqueio com dono em vez de marcar sim.
4. Diferenciar os filhos por canal de verdade, pelo menos nos 4 de Agora vender primeiro, com captura, conversa e decisão próprias, ramo Sim, Não e espera, downsell R$ 380 onde couber e nicho película e refrigeração como etiqueta visível.
5. Reescrever o uso por card onde a escolha importa, entrada, saída, métrica, peça e erro próprios por type, sem texto único para 266.
6. Endurecer o validador: reprovar filho idêntico, altura de macro sem exceção cega, card com template fake conhecido, ausência de decisão e de downsell quando a essência pede, e sobreposição por coordenada e dimensão.
7. Print novo de canvas inteiro cabendo a prioridade, print de um filho de Agora vender e print de dashboard sem fake, abertos e comparados por escrito.
8. Matriz refeita sem sim inflado, com os furos desta auditoria fechados um a um ou nomeados como decisão externa com dono.

## Bloqueio externo nomeado

Importação no preview online segue bloqueada por SSO Vercel sem sessão, dono Thomas ou rota autenticada do pai, conforme MATRIZ.md. Isso não bloqueia as correções internas acima. Correção de template e de dashboard que exija mudar front precisa de sim específico de Thomas, dono Thomas, porque front que funciona se preserva e produção não se toca sem aprovação.
