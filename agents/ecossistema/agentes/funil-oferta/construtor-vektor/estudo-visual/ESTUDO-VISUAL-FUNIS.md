# Estudo visual de funis para o construtor Vektor Nyroh

Data: 21 de dezembro de 2026
Destino: agente construtor Vektor, frente funil e oferta da Nyroh
Base lida antes: `~/workspace/vektor-deploy-2026-12-21/LEITORES-VISUAIS-FUNIL.md`
Limite cumprido: só leitura pública e escrita deste estudo. Nada gasto, nada enviado, nada apagado, produção não tocada.

## 1. Veredito para o construtor

O Vektor não deve copiar a tela de nenhuma ferramenta. Ele deve pegar o melhor mecanismo de cada uma e encaixar na essência Nyroh.

A frase que manda na construção é esta: uma linha só, dividida por áreas conectadas, um nível aberto por vez, capa real, número grande, uma ação, zero honesto.

Na prática, o construtor entrega quatro superfícies que nunca competem entre si:

1. Mapa. Mostra relação. É a tela principal. Zonas e nós ligados por arestas nomeadas.
2. Camada de números. Liga e desliga sobre o mapa. Não vira outra página cheia de gráfico.
3. Lista lateral recolhível. Mostra ordem, permite saltar e agrupar. Não substitui o mapa.
4. Gaveta de detalhe. Abre no clique do nó. Guarda peça, fonte, dono, tarefa e próximo passo. Fecha e volta ao mesmo lugar do mapa.

Se o construtor misturar as quatro na mesma altura, com mesmo peso, o resultado emaranha. Esse é o erro central que as fontes abaixo evitam, cada uma do seu jeito.

## 2. Essência Nyroh que nenhuma referência pode apagar

Hierarquia que o estudo preserva, nesta ordem:

1. Dono
2. Empresa
3. Marca
4. Produto
5. Oferta
6. Funil
7. Zona
8. Nó
9. Subfunil
10. Peça

Regras de essência:

1. Nicho, cidade e público são etiqueta. Não viram nível novo.
2. Canal não é nível. Canal é nó fonte dentro de uma zona, com etiqueta de canal. Canal filho é agrupamento recolhível dentro da zona ou dentro do subfunil, nunca uma zona nova disfarçada.
3. Pessoa, dinheiro, dono da execução e cérebro atravessam tudo. Não viram nível. Aparecem como camada, selo ou gaveta.
4. Se não move pessoa, dinheiro ou decisão, não é nó. É peça dentro de um nó.
5. Número rola para cima. Nó alimenta zona, zona alimenta funil, funil alimenta oferta, oferta alimenta empresa. Se um número não sabe para onde rola, ele não entra no macro.
6. Cliente vivo não mora como empresa solta no Vektor. A carteira Nyroh é vista por cima no Vektor. A operação viva mora nas casas dos agentes.
7. Capa real ou estado honesto sem capa coletada. Nunca imagem genérica fingindo conteúdo.
8. Número grande, um dominante por nó e por zona no macro, com rótulo, período e fonte curta.
9. Uma ação principal por camada. O resto fica menor, recolhido ou na gaveta.
10. Zero honesto. Sem dado real, mostra zero, sem dado ou sem coleta, com a palavra certa para cada caso. Nunca número de template com cara de resultado.

Nota de zonas. O padrão oficial registrado tem seis zonas: Descoberta, Interesse, Conversa, Fechamento, Entrega, Retenção e indicação. O arquivo anterior fala em sete zonas porque separa Retenção e Indicação. O construtor não inventa sétima zona para preencher grade. Se a tela mostrar sete, a sétima precisa ser Indicação separada de Retenção, nomeada, com aresta de retorno para Descoberta. Se mostrar seis, Retenção e indicação é uma zona só, com retorno nomeado. Nos dois casos, todas as zonas cabem em uma altura, sem rolagem para descobrir a última.

## 3. Cobertura honesta por fonte

Como ler esta tabela:

1. Aberto e lido significa que a página foi aberta nesta rodada e o texto extraído foi lido por inteiro, do início ao fim das linhas retornadas.
2. Busca lida significa que só o trecho de busca foi lido. Não conta como página aberta.
3. Herdado do arquivo anterior significa que a leitura foi registrada em `LEITORES-VISUAIS-FUNIL.md` e foi relida aqui como base. Não foi reaberta nesta rodada, salvo quando a tabela diz aberto de novo.
4. Nenhuma conta logada foi aberta. Nenhum vídeo foi assistido. Imagem de página não foi inspecionada pixel a pixel. Preço citado em busca não foi usado como regra de construção.

### 3.1 Fontes oficiais abertas nesta rodada

| Fonte | URL | O que abriu | O que a leitura sustenta |
|---|---|---|---|
| Funnelytics, Canvas Overview | https://docs.funnelytics.io/articles/canvas-overview | Aberto e lido, 54 linhas de texto extraído. Vídeo não assistido | Camadas ligáveis no mesmo canvas: Numbers, Flow, Forecast, Checklist e Notes. Flow usa cor e volume de pontos. Checklist e Notes viram selo no elemento, não texto solto |
| Funnelytics, Traffic Modes and Reading Data | https://docs.funnelytics.io/articles/traffic-modes-reading-data | Aberto e lido, 117 linhas. Vídeos não assistidos, imagens não inspecionadas em detalhe | Número embaixo de fonte, página e ação representa pessoa única. Número na linha é taxa de conversão entre dois ativos. Linha tracejada ignora passos do meio. Flow simplifica leitura sem número. Funnel Mode filtra só quem passou pelos elementos ligados |
| ClickFunnels, How to Add and Manage Funnel Steps | https://support.myclickfunnels.com/docs/how-to-add-and-manage-funnel-steps/ | Aberto e lido, 158 linhas | Tipos de passo separados em Page, External page e Custom HTML page, mais Conditional split e Split test no grupo Workflow. Split condicional e split test têm caminhos próprios e se juntam no fim. Passo carrega produto, workflow, evento e configuração no próprio passo |
| Geru, List Of Objects | https://support.geru.com/en/articles/12635295-list-of-objects | Aberto e lido, 83 linhas | Biblioteca de objetos com tipo próprio: Traffic Entry, Retargeting, Wait, Email, Opt-In Page, Sales Page, Order Form, Upsell, Downsell, Survey, Webinar, Application, Calendar, Phone, SMS, Chatbot, Notes, Shapes e Text. Objeto customizado é permitido |
| Geru, How To Add Retargeting | https://support.geru.com/en/articles/12635319-how-to-add-retargeting | Aberto e lido, 51 linhas. Imagens não inspecionadas em detalhe | Retargeting entra de dois jeitos: entrada separada de volta ao funil principal, ou preso ao caminho Não de um objeto. Tem custo próprio, proporção de divisão entre fontes e taxa de retorno própria |
| FunnelFox, Key concepts and architecture | https://funnelfox.com/docs/getting-started/concepts | Aberto e lido, 188 linhas | Hierarquia Organization, Project, Funnel, Screen ou Step, Element, com Action, Condition e Reply como conceitos separados. Projeto separa marca ou produto. Tela é etapa da jornada. Condição mostra ou esconde. Ação navega ou dispara comportamento |
| Miro, Marketing Funnel Templates and Examples | https://miro.com/templates/marketing-funnel/ | Aberto e lido, 109 linhas | Cinco seções clássicas, Awareness até Loyalty. A própria página admite o meio bagunçado, com loop de exploração e avaliação, vários toques por estágio e camada de Advocacy que realimenta Awareness |
| Miro, Customer Journey Cycle Concept Map | https://miro.com/templates/customer-journey-cycle-concept-map-by-rizwan-khawaja/ | Aberto e lido, 56 linhas. É template da comunidade Miroverse, não documentação de produto | Cinco estágios em ciclo, cada um com objetivo do cliente, emoção, toque, conteúdo, métrica e dono. Saída é mapa com donos e indicadores, mais backlog priorizado de correções |
| Whimsical, Mermaid code in Whimsical | https://whimsical.com/learn/boards/mermaid | Aberto e lido, 297 linhas | Diagrama gerado por texto vira forma editável. Subgraph vira grupo, pode aninhar e ter direção própria. Swimlane vira raia. Conector tem rótulo, tracejado, seta dupla e link invisível só para posicionar. Direção LR e TB são escolhas explícitas |
| Exemplo público, How to Map a Sales Funnel | https://www.unlearnacademy.in/guides/freelancing/how-to-map-a-sales-funnel | Aberto e lido, 190 linhas. Fonte secundária, não oficial de ferramenta | Mapa simples da esquerda para a direita, Traffic, Landing, Offer, Follow-up, Purchase. Começa simples e só depois detalha cada caixa com nome real. Número conhecido vai na seta. Maior queda entre duas caixas é o primeiro conserto. Vazamento ganha nota curta no mapa |

### 3.2 Fontes oficiais lidas por busca nesta rodada

| Fonte | URL | O que abriu | O que a leitura sustenta, com limite |
|---|---|---|---|
| Funnelytics, página de mapeamento | https://funnelytics.io/mapping | Busca lida, com trechos longos. Página também consta como aberta no arquivo anterior | Passo com tipo próprio, leitura da esquerda para a direita, forecast por passo com cenário conservador, esperado e melhor caso, nota, checklist e imagem no canvas, biblioteca de templates completos para duplicar e renomear |
| Funnelytics, página principal | https://funnelytics.io/ | Busca lida | Três camadas do mesmo mapa: desenhar, prever e medir. Número real e queda aparecem em cada passo |
| ClickFunnels, Exploring the Funnel Workflow Builder | https://support.myclickfunnels.com/docs/exploring-the-funnel-workflow-builder/ | Busca lida nesta rodada. Página consta como aberta no arquivo anterior | Quatro áreas: barra superior, início do funil com URL, painel de estatísticas à esquerda e canvas central com cartões de passo. Cartão tem nome, caminho, miniatura, produto ou workflow ligado e estatística rápida |
| Geru, Getting Started With Geru | https://support.geru.com/en/articles/12635311-getting-started-with-geru | Busca lida nesta rodada. Página consta como aberta no arquivo anterior | Arrastar objeto, conectar por aproximação ou por ponto, caminho Sim e caminho Não, simulação com totais acima de cada objeto e resultado final |
| FunnelFox, Editor overview | https://funnelfox.com/docs/editor/overview | Busca lida nesta rodada. Página consta como aberta no arquivo anterior | Canvas com telas em moldura de celular, zoom para ver todos os ramos, lista de telas à esquerda com grupo recolhível, fluxo padrão pela ordem da lista e ramificação por ação nomeada |
| FunnelFox, Funnel management dashboard | https://funnelfox.com/docs/dashboard/funnels | Busca lida | Lista de funis separa Acquisition e Cancellation como tipos com mesmo editor. Gestão de funil é lista, construção é canvas. São superfícies diferentes |
| Whimsical, busca de diagramas | https://whimsical.com/learn/boards/mermaid | Aberto, ver tabela acima | A busca também trouxe fonte secundária sobre Whimsical. Não foi usada como regra, porque a página oficial aberta já sustenta o padrão |

### 3.3 Fontes herdadas do arquivo anterior, relidas como base

Estas leituras vêm de `LEITORES-VISUAIS-FUNIL.md`. Elas continuam válidas como base e não foram reabertas nesta rodada, salvo indicação contrária na tabela acima.

| Fonte | URL | Estado herdado |
|---|---|---|
| Funnelytics, Mapping Fundamentals | https://docs.funnelytics.io/articles/mapping-fundamentals | Integral do texto extraído, vídeo não assistido |
| Funnelytics, Direct vs Indirect Line | https://docs.funnelytics.io/articles/direct-vs-indirect-line | Integral do texto extraído |
| Miro, Presentation mode | https://help.miro.com/hc/en-us/articles/34307373858450-Presentation-mode | Integral do texto extraído |
| Whimsical, Working with the infinite canvas | https://whimsical.com/learn/get-started/infinite-canvas | Integral do texto extraído |
| Whimsical, Presenting in Whimsical | https://whimsical.com/learn/boards/presenting | Integral do texto extraído |
| Nielsen Norman Group, Breadcrumbs | https://www.nngroup.com/articles/breadcrumbs/ | Parcial, trecho de busca oficial |
| Teste de primeira impressão, referência secundária | https://boostupblog.com/the-5-second-dashboard-test/ | Parcial, trecho de busca |

### 3.4 O que não foi coberto

1. Nenhuma tela logada de Funnelytics, ClickFunnels, Geru, FunnelFox, Miro ou Whimsical foi aberta.
2. Nenhum template pago foi duplicado. Nenhum canvas real de cliente foi inspecionado.
3. Vídeo de documentação não foi assistido. Onde a página é só vídeo com resumo em texto, a regra vem do resumo, e isso está marcado.
4. Exemplo público de agência com canvas real de cliente quase não existe sem login. O exemplo aberto nesta rodada é um guia público com exemplo nomeado, não um canvas vivo. Template de comunidade do Miro é exemplo público de estrutura, não prova de uso em operação.
5. Preço, plano e limite de objeto apareceram em busca. Não viram regra visual e não foram conferidos em página de preço oficial aberta.

## 4. O que cada ferramenta ensina de verdade

### 4.1 Funnelytics. O mapa é a conta

Lição nova em relação ao arquivo anterior: camada ligável resolve o emaranhado sem apagar informação.

1. Numbers, Flow, Forecast, Checklist e Notes são camadas do mesmo canvas. Ligar uma não obriga mostrar todas.
2. Flow mostra volume e saúde por cor e quantidade de pontos, para explicar sem ler número. Numbers volta quando a pergunta é quanto.
3. Forecast é camada separada do número real. Previsão e medição moram no mesmo desenho, mas nunca com a mesma cara.
4. Checklist e Notes viram selo no elemento. Tarefa e nota não flutuam soltas pelo canvas.
5. Número embaixo do nó é pessoa única que passou ali. Número na linha é conversão entre dois ativos. Nó responde quantos chegaram. Aresta responde quantos avançaram.
6. Linha tracejada tem significado fixo: conversão direta ignorando passos do meio, ou influência posterior. Não é enfeite.
7. Template é funil completo para duplicar e renomear. Começar do zero em canvas em branco é exceção, não padrão.
8. Cenário conservador, esperado e melhor caso ficam lado a lado no forecast. Um número só de previsão esconde o risco.

Tradução para o Vektor: o mapa Nyroh nasce com uma camada ligada por vez. Padrão de abertura é Mapa com número dominante. Flow vira leitura de volume quando Thomas quer explicar. Forecast só aparece com selo de previsão e premissa visível. Checklist vira selo de pendência no nó. Notes vira selo de cérebro no nó.

### 4.2 ClickFunnels. O passo carrega tudo dele

Lição nova: nem todo passo é página. Ramificação é passo de outro tipo, com nome próprio.

1. Page, External page e Custom HTML page são passos de conteúdo. Conditional split e Split test são passos de decisão. A tela separa os dois grupos na hora de adicionar.
2. Split condicional e split test abrem caminhos próprios e se juntam no fim. Ramificação sem ponto de retorno vira beco.
3. Cartão do passo junta nome, caminho, miniatura, produto ligado, workflow ligado e estatística rápida com período.
4. Início do funil é bloco próprio no topo, com URL e ações de abrir e copiar. Entrada não se mistura com o primeiro passo.
5. Painel de estatísticas fica à esquerda, separado do canvas central. Número agregado não disputa espaço com o desenho do fluxo.
6. Adicionar passo acontece no ponto exato entre dois passos, pelo círculo entre cartões. A posição no fluxo é a própria interface.

Tradução para o Vektor: nó de decisão tem forma e nome próprios, diferente de nó de conteúdo. Exemplo Nyroh: respondeu, aceitou call, pediu preço, fechou. Cada decisão abre caminho Sim e caminho Não, e os dois voltam para um nó nomeado ou terminam em estado nomeado, como lista de ligação. Produto e oferta ligados aparecem no cartão do nó de fechamento, não escondidos em outra tela.

### 4.3 Geru. O caminho do Não também é funil

Lição nova: objeto tem vocabulário fechado e retargeting é entrada, não remendo.

1. Biblioteca de objetos nomeia o que existe: entrada de tráfego, retargeting, espera, e-mail, página de captura, página de venda, formulário de pedido, upsell, downsell, pesquisa, webinar, aplicação, calendário, telefone, SMS, chatbot, nota, forma e texto.
2. Wait é objeto. Tempo de espera entre passos é desenhado, não imaginado.
3. Phone e Calendar são objetos. Ligação e agenda moram no mapa, não fora dele.
4. Caminho Sim e caminho Não saem do mesmo objeto com cor e direção próprias.
5. Retargeting preso ao caminho Não tem custo próprio, divisão entre fontes e taxa de retorno. Quem não converteu volta por uma porta desenhada, com número próprio.
6. Simulação mostra total acima de cada objeto e resultado final de receita, lucro e custo por aquisição.

Tradução para o Vektor: downsell de R$ 380 é objeto próprio depois do Não da oferta de R$ 1.000, não nota de rodapé. Espera de follow-up é nó de tempo com prazo nomeado, por exemplo aguardar até o próximo dia útil. Ligação de Thomas é nó com dono e janela. Retorno de quem não respondeu entra como aresta tracejada nomeada, com taxa real ou zero honesto.

### 4.4 FunnelFox. Hierarquia curta e tela real em moldura

Lição nova: separar organização, projeto e funil evita misturar marca com fluxo.

1. Organization contém Project. Project separa marca ou produto e guarda contexto, domínio, time e dado. Funnel é fluxo com telas, ações e condições.
2. Screen é etapa com tipo próprio para medição: Default, Auth, Checkout, Finish, Paywall e Upsell. Tipo não é só desenho, é como o dado é lido depois.
3. Action e Condition são conceitos separados da tela. Botão que navega e regra que mostra ou esconde não se escondem dentro da capa.
4. Canvas mostra tela real em moldura, com zoom para ver todos os ramos. Lista lateral agrupa e recolhe telas.
5. Fluxo padrão segue a ordem da lista. Ramificação é ação nomeada para tela específica ou condição nomeada.
6. Gestão separa funil de aquisição e funil de cancelamento na lista, com o mesmo editor. Tipo de funil é etiqueta de gestão, não editor novo.

Tradução para o Vektor: Empresa e Marca fazem o papel de contenção. Produto e Oferta fazem o papel de contexto. Funil é fluxo. Nó é tela ou ponto real. Ação e condição viram aresta nomeada e nó de decisão. Cancelamento e retenção são funil próprio ligado à zona de Retenção, não aba escondida.

### 4.5 Miro. Seção, frame e o meio bagunçado

Lição nova: o funil clássico em cinco seções é ponto de partida, não verdade da operação.

1. Seção nomeada organiza estágio. Frame é unidade de leitura e de apresentação, com grade para saltar.
2. O meio entre interesse e consideração tem loop de exploração e avaliação. Cliente volta, compara, some e reaparece. Desenhar só descida reta mente.
3. Vários toques moram na mesma seção. Um ícone por estágio esconde o trabalho real.
4. Advocacy realimenta Awareness. O fim do funil alimenta o começo. Sem essa aresta, retenção vira gaveta.
5. Template de ciclo pede, por estágio, objetivo, emoção, toque, conteúdo, métrica e dono. Estágio sem dono e sem métrica é desenho bonito sem operação.
6. Saída boa do mapa é backlog priorizado de correções com dono e prazo, não só o desenho.

Tradução para o Vektor: zona é seção e frame ao mesmo tempo. Dentro da zona moram vários nós de toque. Loop de quem está comparando aparece como aresta tracejada de retorno dentro de Interesse e Conversa. Indicação volta para Descoberta com aresta nomeada. Cada zona mostra dono e métrica dominante, ou mostra sem dono e sem dado de forma honesta.

### 4.6 Whimsical. Grupo, raia e direção explícita

Lição nova: agrupamento é estrutura, não cor de fundo.

1. Subgraph vira grupo, pode aninhar e ter direção própria dentro do desenho maior.
2. Swimlane vira raia. Raia separa dono, canal ou área sem quebrar o fluxo que atravessa as raias.
3. Conector tem rótulo, tracejado, seta dupla e link invisível só para posicionar. Posição também comunica, mesmo sem linha visível.
4. Direção é escolha declarada: esquerda para a direita ou cima para baixo. Misturar as duas sem regra emaranha.
5. Encaixar tudo na tela, zoom no selecionado, minimapa e seção dentro de seção resolvem canvas infinito.
6. Seção vira slide. O que está fora da seção é cortado na apresentação. Corte obriga decidir o que pertence àquela altura.

Tradução para o Vektor: subfunil é grupo aninhado com direção própria, aberto no clique e resumido no funil mãe. Canal filho é raia ou grupo recolhível dentro da zona. Dono da execução pode virar raia quando a pergunta é quem faz, e some quando a pergunta é fluxo. Direção dominante do Vektor é esquerda para a direita no macro e no funil. Cima para baixo só dentro de lista lateral e gaveta.

### 4.7 Exemplo público de mapa simples

O guia aberto nesta rodada mostra o mínimo que já funciona:

1. Cinco caixas em linha: tráfego, pouso, oferta, follow-up e compra.
2. Primeiro simples, depois detalhado com nome real de cada caixa. Nome real troca rótulo genérico. Reel com título real, página com nome real, oferta com condição real.
3. Número conhecido vai na seta entre caixas.
4. Maior queda entre duas caixas é o primeiro conserto.
5. Vazamento ganha nota curta colada no ponto do vazamento.
6. Mapa é compartilhado e corrigido com quem conhece a operação, antes de virar proposta.

Tradução para o Vektor: macro simples primeiro, detalhe real no clique. Nome genérico como Social, Site ou Ads só é aceito no macro se dentro dele houver nome real esperando no clique. Nota de vazamento mora no nó ou na aresta onde o vazamento acontece, com dono e próximo passo.

## 5. Padrões de clareza, em ordem de força

### 5.1 Uma direção dominante

Leitura principal da esquerda para a direita, do jeito que se explica falando. Retorno, loop e influência usam tracejado e voltam por baixo ou por cima, sem cruzar capa e número. Se uma aresta precisa cruzar o desenho inteiro, ela vira selo de ligação com nome do destino, clicável, em vez de linha atravessando a tela.

### 5.2 Um nível aberto por vez

Macro mostra zona. Clique na zona mostra nós da zona. Clique no nó complexo mostra subfunil. Clique na peça abre a peça. Nunca abrir zona, nó, subfunil e peça expandidos ao mesmo tempo na mesma altura. Breadcrumb de hierarquia mostra onde a pessoa está e permite subir um nível. Voltar é óbvio e grande.

### 5.3 Encaixe automático por camada

Toda camada abre encaixada em uma altura útil, sem rolagem para entender o todo daquela camada. Se não couber, o construtor reduz capa, espaçamento e texto secundário antes de reduzir nome, número grande e aresta. Se ainda não couber, ele agrupa em canal filho recolhível ou quebra em frames nomeados com avançar e voltar. Rolagem infinita não é solução de macro.

### 5.4 Tipo visual por nó

Nó tem forma reconhecível pelo tipo: fonte de tráfego, conteúdo, conversa, decisão, espera, ligação, agenda, proposta, pagamento, entrega, suporte e indicação. Tipo igual para tudo obriga ler texto pequeno para entender. Tipo próprio permite ler o desenho antes de ler as palavras.

### 5.5 Capa real com função

Capa prova o que existe dentro. Site mostra o site. Anúncio mostra o criativo. Post mostra o post. Conversa mostra a tela ou o selo do canal com nome real. Sem capa coletada, estado honesto com texto curto. Capa nunca é maior que o número dominante no macro. Capa serve para reconhecer, número serve para decidir.

### 5.6 Número no lugar da pergunta

Número embaixo ou dentro do nó responde quantos chegaram ali. Número na aresta responde quantos avançaram e qual foi a conversão. Número grande da zona responde como aquela etapa está. Número grande da empresa responde o resultado que importa agora. Cada número tem rótulo curto, período e fonte. Número sem período e sem fonte não entra.

### 5.7 Camada ligável, padrão enxuto

Abertura padrão mostra mapa, nome, capa, número dominante e aresta nomeada. Flow, Forecast, Checklist, Notes e detalhe de dinheiro são camadas que ligam no clique. Padrão enxuto não é falta de dado. É decisão de leitura. O dado continua a um clique, no mesmo lugar.

### 5.8 Mapa e lista coexistem, com papéis diferentes

Mapa mostra relação e gargalo. Lista mostra ordem, estado e salto rápido. Lista lateral é recolhível, agrupada por zona ou por canal filho, e marca onde a pessoa está no mapa. Clicar na lista destaca o nó no mapa. Clicar no mapa destaca o item na lista. Lista sem mapa esconde ramificação. Mapa sem lista dificulta saltar em funil longo.

### 5.9 Nome real vence rótulo genérico

No macro, nome curto de zona. Dentro da zona, nome real do nó. Dentro do nó, nome real da peça. Arquivo com nome técnico nunca vira título. Título é o que Thomas falaria em voz alta para explicar aquele ponto.

### 5.10 Cor só com significado fixo

Cor marca estado, não decora. Quente, gargalo, sem dado, previsão e concluído têm cor e selo próprios, com legenda de uma linha na própria tela. Cor nunca é o único sinal. Todo estado colorido também tem palavra curta. Se tudo é colorido, nada é prioridade.

## 6. Macro que Thomas entende em 3 segundos

Macro é demonstração de empresa organizada, não página longa.

Anatomia da abertura, de cima para baixo:

1. Linha de contexto. Breadcrumb curto: Dono, Empresa Nyroh, Marca Nyrohtech. Ao lado, período e fonte do número, em texto pequeno.
2. Linha de comando. Nome da empresa, um número dominante da empresa quando houver dado real, e uma ação principal da camada. Exemplo de forma: entrar na zona com gargalo, ou ver a fila quente. Só uma ação com peso de botão principal.
3. Linha do mapa. Zonas em sequência, ligadas por arestas nomeadas, todas visíveis em uma altura. Cada zona com nome grande, capa real ou estado honesto, um número grande com rótulo e período, dono curto e selo de pendência quando houver.
4. Linha de legenda. Uma linha só: linha sólida é fluxo principal, tracejada é retorno ou influência, selo é pendência, cor é estado. Legenda longe do desenho reprova.
5. Linha de saída. Retenção e indicação fecham o ciclo com aresta de retorno nomeada para Descoberta, quando esse retorno for real ou estiver desenhado como plano com selo de plano.

O que o macro não mostra:

1. Peça solta.
2. Subfunil expandido.
3. Tabela de métrica.
4. Configuração, sincronização e exportação com peso igual ao clique principal.
5. Número de outra empresa ou de exemplo na mesma tela sem separação clara de etiqueta.

Teste de 3 segundos do macro, herdado e mantido: mostrar a abertura por 3 segundos, esconder e perguntar quantas zonas, onde entra, para onde vai, qual número chamou atenção e onde clicaria. Reprova se a pessoa contar zona a menos, não souber a direção, ler número errado ou achar que é lista de cartões.

## 7. Prioridade visual, quem manda na tela

Prioridade não é gosto. É ordem de decisão.

Ordem de peso visual, do maior para o menor:

1. Gargalo ou quente que pede ação agora. Maior queda entre duas zonas ou dois nós, lead quente esperando, janela fechando. Ganha selo, cor de estado e posição no caminho de leitura. Só um gargalo principal por camada. O segundo gargalo espera na lista.
2. Número dominante da camada. Empresa no macro, zona na camada da zona, nó no funil.
3. Nome da zona ou do nó, grande e legível sem zoom.
4. Aresta nomeada com conversão, quando houver dado real.
5. Capa real, para reconhecer o ativo.
6. Dono e próximo passo, curtos.
7. Período, fonte e estado do dado, pequenos mas presentes.
8. Editar, sincronizar, exportar e configurar, menores e fora do caminho de leitura.

Regras de prioridade:

1. Tamanho, posição e espaço fazem a hierarquia antes da cor. Cor confirma, não cria prioridade sozinha.
2. Um elemento quente por camada. Se três coisas gritam, nenhuma manda.
3. Quente sem próximo passo nomeado não ganha destaque. Destaque exige dono e ação.
4. Sem dado não ganha cor de alerta. Sem dado ganha estado honesto neutro, com palavra sem coleta ou sem dado.
5. Previsão nunca tem o mesmo peso visual do número real. Previsão tem selo de previsão, premissa curta e cara diferente.
6. A ação principal da camada fica perto do número ou do gargalo que justifica a ação. Botão longe da razão obriga caçar sentido.

## 8. Canal filho, como desenhar sem virar emaranhado

Definição para o construtor: canal filho é um agrupamento recolhível de nós que pertencem ao mesmo canal, dentro de uma zona ou dentro de um subfunil, com uma entrada, uma saída e um número que rola para a zona.

Exemplos de forma na Nyroh, sem dado inventado:

1. Zona Descoberta com canais filhos Google, Meta, Instagram orgânico, indicação e disparo. Cada canal filho recolhido mostra capa ou selo do canal, nome, um número dominante e aresta de saída para Interesse ou Conversa.
2. Zona Conversa com canal filho WhatsApp DataStorm. Dentro dele, abertura, qualificação, objeção, proposta e follow-up. Recolhido, ele é um nó complexo. Aberto, ele é subfunil.
3. Zona Fechamento com canais filhos call, proposta enviada e pagamento. Cada um com dono e estado.

Regras do canal filho:

1. Canal filho tem borda ou fundo de grupo, nome no topo do grupo e selo de recolher e expandir. Grupo sem nome vira mancha.
2. Recolhido, canal filho ocupa o lugar de um nó. Expandido, ele toma a camada e os outros canais filhos recolhem ou saem da altura. Nunca expandir todos ao mesmo tempo.
3. Entrada única e saída única por canal filho no macro da zona. Aresta interna só aparece com o grupo aberto.
4. Número do canal filho é soma ou taxa dos nós internos, com regra escrita na gaveta. Se a soma não fecha com a zona, a tela mostra divergência, não esconde.
5. Canal filho não cria zona nova, não muda breadcrumb de hierarquia e não vira empresa. Breadcrumb ganha só o nome do grupo quando ele está aberto, como contexto de leitura.
6. Raia por canal só quando a pergunta da tela é comparar canal. Raia por dono só quando a pergunta é quem faz. Raia permanente polui o fluxo principal.
7. Canal sem nó real dentro não aparece como canal filho vazio no macro. Ele aparece na lista de canais planejados, com selo de plano, fora do caminho principal.

Anti padrão de canal filho: cinco canais abertos ao mesmo tempo, cada um com seis nós, aresta cruzando entre canais e número repetido em três lugares. Isso é o emaranhado que Thomas já reprovou.

## 9. Subfunil, como abrir sem perder o funil mãe

Definição: subfunil é o interior de um nó complexo. Ele destrincha no clique e joga resumo para o funil mãe.

Regras:

1. Nó com subfunil tem sinal visível de que abre por dentro, com nome do subfunil no botão ou no selo. Botão genérico sem nome reprova.
2. Abrir subfunil troca a camada, mantém breadcrumb e mostra voltar para o nó mãe com nome.
3. Subfunil tem entrada nomeada, saída nomeada e decisão de saída. Exemplo de forma: entra lead que respondeu, sai qualificado para call, não qualificado para lista de ligação, sem resposta para follow-up com prazo.
4. Caminho Sim e caminho Não aparecem dentro do subfunil. Quem não avança tem destino desenhado, não some.
5. Resumo que sobe para o funil mãe é um número dominante, uma taxa de saída e um selo de pendência. Detalhe interno não sobe.
6. Subfunil longo usa frames nomeados com avançar e voltar, ou lista lateral agrupada. Não usa rolagem infinita como única navegação.
7. Peça mora dentro do nó do subfunil, clicável, com capa real. Peça solta flutuando no canvas reprova.
8. Subfunil de benchmark e subfunil próprio usam o mesmo molde visual. Etiqueta diz próprio, cliente, concorrente ou teste. Molde igual permite comparar sem misturar dado.

## 10. Dashboard que não emaranha

Dashboard bom não é tela com tudo. É tela com relação clara entre importância, visibilidade e clique.

Anatomia que o construtor deve seguir:

1. Topo curto. Título da camada, breadcrumb, período, fonte e uma ação principal. Nada mais com peso igual.
2. Centro é mapa. O mapa ocupa a maior área e responde por onde a pessoa anda e onde trava.
3. Lateral recolhível é lista e filtro. Ordem, grupo, salto e estado. Recolhida por padrão em tela estreita.
4. Gaveta é detalhe. Abre no clique, mostra peça, fonte, dono, tarefa, histórico curto e próximo passo. Fecha sem perder o lugar.
5. Rodapé curto é legenda e estado do dado. Uma linha. Sem legenda separada em outra página.

Regras de dashboard:

1. Resumo primeiro, contexto depois, detalhe no clique. Quem precisa de detalhe clica. Quem só quer decidir não é obrigado a ler detalhe.
2. Gráfico só entra se responder pergunta que o mapa não responde. Comparar canal, ver tendência no tempo e ver distribuição são perguntas de gráfico. Fluxo e gargalo são perguntas de mapa.
3. Barra e linha para comparar e ver tendência. Pizza, medidor e gráfico em três dimensões ficam fora do padrão, porque leitura de ângulo e área é fraca e ocupa altura.
4. Mesmo número, mesmo formato em todo lugar. Mesma unidade, mesma casa decimal, mesmo rótulo de período.
5. Tabela é detalhe, não abertura. Tabela aparece na gaveta ou em camada própria, com busca e filtro quando a lista é grande.
6. Estado vazio é parte do dashboard. Sem dado, sem capa, sem dono e sem próximo passo aparecem com palavra honesta e ação para coletar ou atribuir, quando essa ação for permitida.
7. Carregando nunca mostra zero como se fosse resultado. Carregando, zero real e sem coleta são três estados diferentes, com três caras diferentes.

## 11. Anatomia mínima de nó, aresta e zona

### 11.1 Nó

Todo nó visível carrega, nesta ordem de peso:

1. Nome real, grande.
2. Tipo visual reconhecível.
3. Capa real ou estado sem capa coletada.
4. Um número dominante com rótulo, período e fonte curta, ou zero honesto.
5. Dono curto ou sem dono.
6. Selo de pendência, quente ou gargalo, só quando for verdade.
7. Sinal de clique quando abre subfunil, gaveta ou peça, com nome do destino.

Nó não carrega parágrafo, tabela, três números iguais nem botão de configuração com peso de ação principal.

### 11.2 Aresta

Toda aresta visível carrega:

1. Direção clara.
2. Nome curto com verbo e objeto. Exemplo de forma: vira lead, pede proposta, agenda call, fecha assinatura, indica cliente, volta para follow-up.
3. Um número só quando houver dado real: volume que avançou ou taxa de conversão, com período herdado da camada e dito na legenda ou no topo.
4. Estilo fixo: sólida para fluxo principal, tracejada para retorno, loop, influência ou conversão que ignora passos do meio. Legenda de uma linha explica os dois estilos na própria tela.

Aresta sem nome só é aceita dentro de subfunil curto onde a sequência é óbvia pelo nome dos nós. No macro e na zona, nomear é o padrão.

### 11.3 Zona

Toda zona visível carrega:

1. Nome grande da etapa.
2. Capa real representativa ou estado honesto.
3. Um número dominante com rótulo, período e fonte.
4. Dono da zona ou sem dono.
5. Selo de gargalo ou pendência quando for verdade.
6. Aresta de entrada e aresta de saída nomeadas, salvo entrada da primeira zona e retorno da última, que também são nomeados.

## 12. Real, previsão, plano e template, quatro caras diferentes

Misturar essas quatro coisas é a forma mais rápida de perder confiança na tela.

1. Real. Dado coletado, com período e fonte. Cara cheia, número grande.
2. Previsão. Conta com premissa. Selo de previsão, premissa curta visível, cenário quando houver mais de um. Nunca ocupa o lugar do número real sem dizer que é previsão.
3. Plano. Estrutura desenhada sem operação ainda. Selo de plano, número zero honesto ou sem coleta. Plano não ganha cor de resultado.
4. Template. Molde para duplicar e renomear. Vive em biblioteca separada, com etiqueta de template. Número de template nunca entra em tela de operação.

Regra de ouro: se Thomas perguntar de onde veio esse número, a tela responde em um clique, com fonte, período e regra de soma. Se não responder, o número sai do macro.

## 13. Anti padrões que reprovam na hora

1. Zona escondida abaixo da dobra ou fora da largura, exigindo rolagem para descobrir o todo.
2. Cartões soltos sem aresta, ou aresta sem nome e sem direção clara no macro.
3. Todos os canais filhos expandidos ao mesmo tempo.
4. Subfunil expandido dentro do macro, junto com zona e peça abertos.
5. Número pequeno, igual para tudo, sem rótulo, sem período e sem fonte.
6. Número de template, previsão ou exemplo com cara de resultado real.
7. Capa genérica, ícone igual para tudo ou nome de arquivo como título.
8. Peça solta no canvas, fora do nó dono dela.
9. Nó de decisão com a mesma cara de nó de conteúdo, escondendo onde a pessoa escolhe ou trava.
10. Caminho do Não sem destino desenhado. Quem não converte some do mapa e depois some do plano.
11. Retorno e indicação sem aresta, fazendo retenção parecer fim de linha.
12. Cor decorativa em tudo, sem legenda e sem palavra de estado.
13. Breadcrumb de histórico, nível sem destino real ou trilha quebrando em várias linhas e competindo com o título.
14. Zoom livre sem encaixe automático, sem voltar e sem saber em que camada está.
15. Lista lateral fixa ocupando o mapa em tela estreita, ou lista substituindo o mapa como abertura.
16. Gráfico ocupando a abertura quando a pergunta é fluxo e gargalo.
17. Tabela como primeira tela de funil.
18. Botão de editar, sincronizar ou exportar com peso igual ao clique principal da camada.
19. Legenda em outra página ou em texto longo longe do desenho.
20. Print de design apresentado como prova de tela logada funcionando. Leitura visual não prova clique, dado gravado nem importação.

## 14. Regras aplicáveis ao construtor, em formato de decisão

Se a camada é macro de empresa, então mostrar só zonas ligadas, um número por zona, uma ação principal e legenda de uma linha. Nada de peça, tabela ou subfunil aberto.

Se a zona tem mais nós do que cabem legíveis em uma altura, então agrupar por canal filho recolhível. Expandir um canal por vez.

Se o nó é complexo, então ele vira subfunil com entrada, saída, caminho Sim, caminho Não e resumo que sobe. Nó complexo sem subfunil vira caixa de texto gigante e reprova.

Se o passo é decisão, então forma própria, nome de pergunta curta e dois destinos nomeados que voltam para um nó ou terminam em estado nomeado.

Se quem não avança volta depois, então aresta tracejada nomeada de retorno, com prazo ou gatilho curto e taxa real ou zero honesto.

Se o dado é previsão, então selo de previsão, premissa visível e cara diferente do real. Se é plano, selo de plano. Se é template, biblioteca separada.

Se não há capa real, então estado sem capa coletada, com ação de coletar quando permitida. Nunca preencher com imagem genérica.

Se não há dado, então zero, sem dado ou sem coleta, cada um com sua palavra. Carregando nunca vira zero.

Se há gargalo, então um só ganha destaque por camada, com maior queda nomeada, dono e próximo passo. Os outros ficam na lista priorizada.

Se a tela é estreita, então lista lateral recolhe, breadcrumb mostra pai imediato e nível atual, e o mapa continua mostrando todas as zonas da camada, mesmo que capa encolha antes do nome e do número.

Se o funil é longo, então frames nomeados com avançar, voltar e grade de salto. Rolagem infinita não é navegação principal.

Se a pergunta é comparar canal ou ver tendência, então gráfico entra em camada própria ou gaveta. Se a pergunta é fluxo, mapa manda.

## 15. Orçamento de leitura por camada

Estes limites são proposta operacional deste estudo, derivados do padrão das fontes, não fato citado de ferramenta. Servem para o construtor decidir agrupar antes de encolher fonte até ilegível.

1. Macro de empresa: seis zonas, ou sete com Indicação separada. Uma linha de mapa. Um número por zona.
2. Camada de zona: até sete nós ou canais filhos recolhidos visíveis por altura. Passou disso, agrupar ou quebrar em frame nomeado.
3. Camada de funil: até nove nós visíveis por frame, contando decisão e espera. Passou disso, frame novo com nome de trecho.
4. Subfunil: até sete nós por frame. Peça não conta como nó, mora na gaveta do nó.
5. Lista lateral: grupo recolhível por zona ou canal filho. Item de lista tem nome, estado curto e selo. Sem parágrafo.
6. Gaveta de detalhe: uma peça principal em destaque, resto em lista curta com capa pequena e nome real.

Quando o orçamento estoura, a ordem de conserto é agrupar, depois quebrar em frame, depois encolher capa e espaçamento. Encolher nome e número é o último recurso e tem limite de legibilidade sem zoom.

## 16. Prova exigida antes de dizer que ficou claro

Clareza se prova na tela, não no código.

1. Print da abertura em tela cheia, com todas as zonas nomeadas visíveis ao mesmo tempo, arestas nomeadas e legenda de uma linha.
2. Print de uma zona aberta, com nós ou canais filhos recolhidos, breadcrumb atualizado e voltar visível.
3. Print de um subfunil aberto, com entrada, saída, caminho Sim, caminho Não e nome do nó mãe no voltar.
4. Print de uma gaveta de nó, com capa real ou estado honesto, número com período e fonte, dono e próximo passo.
5. Teste de 3 segundos no print do macro, com pessoa que não construiu a tela, sem explicação prévia.
6. Teste de clique por camada: entrar na zona, abrir canal filho, abrir subfunil, abrir peça e voltar três níveis sem se perder.
7. Prova separada de dado gravado e relido, quando a tela afirmar que salvou. Print bonito não prova gravação.
8. Conferência de zero honesto: nenhum número de template, previsão sem selo ou exemplo de outra empresa aparecendo como resultado Nyroh.

Sem os itens 1 a 6 visíveis, a entrega é parcial de leitura, mesmo que o código exista. Sem o item 7, nada se afirma sobre gravação. Sem o item 8, nada se afirma sobre resultado.

## 17. Ordem de construção recomendada

Grave primeiro, detalhe depois.

1. Encaixe do macro em uma altura, com todas as zonas e arestas nomeadas.
2. Anatomia de zona e nó com capa real ou estado honesto, número grande, dono e selo.
3. Breadcrumb de hierarquia, voltar por camada e encaixe automático ao trocar de camada.
4. Canal filho recolhível e subfunil com entrada, saída, Sim e Não.
5. Camadas ligáveis: números, fluxo, previsão, pendência e cérebro, com padrão enxuto na abertura.
6. Lista lateral agrupada e gaveta de detalhe com peça clicável.
7. Prioridade visual: um gargalo por camada, uma ação principal, cor só com significado.
8. Teste de 3 segundos, teste de clique e prova de dado gravado e relido, com auditor diferente de quem construiu.

## 18. Fecho para o agente construtor

Não construa um canvas infinito com tudo dentro. Construa uma linha só, dividida por áreas conectadas, que Thomas lê em 3 segundos no macro, entende no clique da zona, destrincha no subfunil e prova na peça.

Se uma escolha visual obrigar Thomas a rolar para descobrir, caçar legenda, adivinhar dono, confundir previsão com resultado ou perguntar onde clica, a escolha está errada, mesmo que esteja bonita.

Capa real. Número grande. Uma ação. Zero honesto. Um nível por vez.
