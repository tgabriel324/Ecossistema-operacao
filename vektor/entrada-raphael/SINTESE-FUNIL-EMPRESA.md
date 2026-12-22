# Síntese profunda e mapa final corrigido, Vektor Nyroh

Base: corpus mestre em 00-CORPUS-MESTRE-E-REGISTRO-DE-LEITURA.md e leituras 01 a 06. Nenhum livro pago foi lido integralmente. Conceito abaixo vem de fonte aberta e lida, com cluster indicada. Desenho nosso está rotulado como desenho nosso.

## 1. Erro do zip Nyroh, explicado sem enrolação

Thomas subiu o zip e não viu Empresa Nyroh organizada. Ele tinha razão. Causas provadas no arquivo e na leitura 06:

1. O zip era conjunto em etapas, não snapshot único. Dentro havia zip 00 de sincronizar empresa, marca e produto, 13 pacotes de funil separados e script ligar-nyroh.py para conectar. Quem sobe um arquivo espera uma importação. O desenho exigia três operações e um script externo. Erro de desenho do pacote, não de Thomas.
2. O workspace.json atual só declara companies, brands e products, 1 empresa, 1 marca e 4 produtos, fato conferido na leitura 06. Empresa pode nascer. Funil organizado não nasce, porque funil, zona, nó, aresta, subfunil e peça não estavam declarados no mesmo contrato que o sincronizador lê. Manifesto próprio não é schema para o sincronizador.
3. Os 13 pacotes entraram como funis soltos, sem pai Empresa, Marca e Produto no mesmo registro. Resultado visual do print: Vektor Digital Holding de exemplo continua sendo a empresa visível, Nyroh vira funil mãe avulso, subfunis escondidos em barra.
4. Peça virou documento dentro do nó, sem entidade reutilizável nem uso rotulado. Pessoa e dinheiro viraram texto no documento, sem entidade viva, sem estágio, sem lançamento. Por isso o mapa parecia desenho, não operação.
5. Mãe com 10 nós em linha, capa pequena, sem número grande, sem dono, sem próximo passo visível. Contenção, fluxo, conteúdo e transversal misturados numa árvore só. A lógica ficou confusa porque quatro planos diferentes foram achatados.

Correção que o desenho nosso impõe, apoiado nas leituras integrais de Airtable, Notion e Camunda e rebaixando trecho da leitura 06 a hipótese: um zip snapshot único, um workspace.json na raiz com schema declarado, todas as coleções, pai por externalId estável, associação rotulada, prévia com criar, atualizar, manter, conflito, órfão e duplicado, snapshot anterior e rollback, aplicação pai antes de filho, releitura e reimportação com criar zero. Sem script externo para ligar. Ao abrir, tem que aparecer Dono, Nyroh, Nyrohtech, Assinatura, funil mãe limpo. Sem isso, reprovado. Detalhe de contrato e ordem de 19 passos na leitura 06.

## 2. Mapa final, quatro planos que nunca se achatam

### Plano A, contenção. Quem pertence a quem
Dono, Empresa, Marca, Produto, Oferta, Funil.
Um pai primário por registro. Secundário só por associação rotulada, leitura 06.
Produto é o que se entrega e se opera. Oferta é a promessa comercial com preço, garantia, bônus, escassez, nome e função econômica, leitura 01 Hormozi. Kennedy entra só como catálogo oficial lido, sem autoridade de detalhe, correção pós auditoria. Assinatura Nyroh é Produto. Assinatura R$ 1.000 para película, R$ 1.000 para refrigeração e downsell R$ 380 controlado são Ofertas do mesmo Produto, com custo de servir declarado, porque preço desenha a empresa, leitura 05 Ramanujam, Y Combinator e Sequoia. Downsell só vale se custo de adquirir e servir cair junto.
Empresa carrega Canvas, caixa, custo de servir, CAC, churn, margem, payback e ciclo de conversão de caixa, leitura 03 Strategyzer e Scaling Up. Marca carrega promessa, prova e critério de compra que ela quer resetar, leitura 01 Holmes mensagem mãe educacional.

### Plano B, fluxo. Como pessoa, dinheiro e decisão se movem
Funil, Zona, Nó, Aresta, Subfunil.
Zona é frame e rollup, não estágio comercial, leituras 04 Miro e Whimsical e 06. Zonas Nyroh: Descoberta, Interesse e diagnóstico, Conversa, Fechamento, Ativação, Entrega e retenção, Expansão e indicação. Cada zona com pergunta que responde, métrica, dono e gargalo.
Nó só existe se move pessoa, dinheiro ou decisão. Se não move, é Peça. Cada nó declara entrada, saída, conversão esperada, tempo de espera, custo, responsável, próximo passo e caixa de dados estilo VSM, leitura 04 Lean. Nó também declara usuário, necessidade, visibilidade e estágio de evolução Genesis, Custom, Product ou Commodity, leitura 04 Wardley.
Aresta guarda condição, taxa de conversão, tempo de ciclo e valor. Número mora na aresta, não só no desenho, leitura 02 Funnelytics e McClure. Aresta de retorno é obrigatória onde há loop, leitura 02 Reforge.
Subfunil é nó que abre mapa próprio no clique, um nível por vez, breadcrumb sempre visível. Subfunis Nyroh: disparo, Instagram, VSL, conversa WhatsApp, call e proposta, onboarding, entrega e operação, agentes, carteira e retenção, financeiro, governança, nichos El Niño 2027.
Estado atual separado de estado futuro, leitura 04 VSM. Forecast separado de real, leitura 02 Funnelytics. Desenho bonito sem número real é hipótese rotulada.

### Plano C, conteúdo. O que se mostra, fala e prova
Peça reutilizável e Uso da peça no nó.
Peça existe uma vez: criativo, copy, PDF, página, mensagem, áudio, script, prova, relatório, slide Jevons, imagem VSL. Uso diz o papel naquele nó: capa, anúncio, prova, mensagem, fechamento, onboarding. Mesma peça, vários usos, métrica por uso.
Peça se avalia por consciência Schwartz, job Christensen, equação de valor Hormozi, especificidade e teste Hopkins, leitura 01, 02 e 05. Correção pós auditoria: AIDA saiu como autoridade porque nenhuma fonte lida sustenta, e Kennedy não entra como autoridade de detalhe porque só o catálogo oficial foi lido.
Mensagem mãe educacional reseta critério de compra e alimenta todos os canais, leitura 01 Holmes. Cérebro de nicho guarda desejo existente, dor, crença, critério antigo e critério novo. Peça mãe gera anúncio, página, WhatsApp, call e conteúdo sem reinventar a tese.
Feature shock é risco nomeado da oferta com tudo dentro, leitura 05. Núcleo pago, pacote por segmento e função fora do núcleo separados no mapa, senão R$ 1.000 vira promessa impossível de operar.

### Plano D, transversal. O que atravessa tudo e vive
Pessoa, Oportunidade, Dinheiro, Tarefa, Executor, Cérebro.
Pessoa tem lifecycle e tempo no estágio, separados do pipeline, leitura 02 HubSpot. Empresa cliente é conta centro, pessoa é contato com papel, oportunidade é a venda, leitura 02 Salesforce. Lifecycle, estágio da oportunidade e placement atual no nó são três campos separados, leitura 06.
Oportunidade carrega pipeline, estágio, probabilidade, valor ponderado, Won e Lost, job com circunstância, push, pull, hábito, ansiedade e alternativa atual, leituras 02 HubSpot e Christensen. Nicho é etiqueta, não explicação.
Dinheiro previsto na oportunidade separado de lançamento real. Dinheiro real é evento com data, valor, origem e prova. Rollup sobe Nó, Zona, Funil, Oferta, Empresa, calculado, nunca digitado em cada nível, leitura 06. Número digitado quebra a prova.
Tarefa nasce de exceção e de tempo estourado no estágio, com Executor e prazo, leitura 02 GoHighLevel workflows e leitura 03 EOS. Tarefa não é resultado. Meta de ciclo declara tipo, Rock compromisso ou OKR stretch ou aprendizado, com dono, número, prazo e fonte, leitura 03.
Executor é papel em contexto, cadeira antes de pessoa, leitura 03 EOS Accountability Chart e Team of Teams. Thomas fechamento e decisão estratégica, Vitor disparo, Raphael e Luiz pós entrada, Kael e agentes produção. Papel mora na relação, não no nome da pessoa.
Cérebro guarda decisão, premissa, aprendizado e regra. Cérebro forte muda fluxo de informação, regra e auto-organização governada, não só relatório, leitura 04 Meadows. PR e FAQ antes de Produto e Oferta virarem verdade, leitura 03 Working Backwards. Scorecard em camadas, poucos números para o Dono, detalhe por zona e nó, exceção sobe, leituras 03 EOS e Working Backwards.

## 3. Regras duras que a leitura impõe ao Vektor

1. Identidade antes de desenho. Entidade só é entidade com externalId estável e ciclo próprio. Nome é label, nunca chave, leitura 06.
2. Associação com atributo vira registro de junção. Oportunidade, cobrança, participação, execução e aprendizado são junções com campos próprios, leituras 04 Airtable e 06.
3. Órfão aparece para correção. Registro sem contenção e sem aresta não some, entra em fila de órfãos na prévia, leitura 04.
4. Restrição única visível. Marcador da restrição atual, passo POOGI ativo, dono e prova. Tarefa e capacidade se subordinam à restrição antes de elevar, leitura 04 TOC. Hoje a restrição Nyroh é canal e fechamento, não desenho de tela.
5. Loop só vale com reinvestimento medido. Entrada, ação, saída, reinvestimento, taxa e tempo de ciclo, leitura 02 Reforge. Indicação, prova, parceiro e dado sem reinvestimento são desejo, não loop.
6. Retenção é uso, não pagamento. Cliente pagando sem uso é churn anunciado. Coorte, ação central, largura e profundidade de uso, motivo de saída registrado, leituras 02 Reforge e 05 Lenny parcial.
7. Aquisição declara método e operador. Core Four e Lead Getters, lead engajado separado de contato, volume diário, gargalo e critério de engajamento por aresta, leitura 01 Hormozi Leads.
8. Começo manual e estreito antes de escala. Recrutar um a um, instalação acompanhada, nicho contido, primeiro cliente defensor, leitura 05 Graham e a16z. Escala depois de prova, sem esconder o manual que encanta nem prender a operação em Thomas para sempre.
9. Medir até o dinheiro. Custo por cliente, receita contra CAC, preço com conversão e receita, coorte e ativação, leitura 05 Hopkins, Sequoia e Y Combinator. Métrica que não chega a cliente, margem e permanência é peça solta.
10. Amostra pedida, com pequeno esforço e próximo passo. Brinde jogado barateia, leitura 05 Hopkins. Site prêmio e diagnóstico seguem essa regra.

## 4. Conflitos entre autores, com decisão Vektor registrada

1. Funil linear contra loop. Decisão: fluxo principal linear por zonas, aresta de retorno obrigatória em retenção, indicação, prova e dado. Sem retorno medido, não chama de loop.
2. Lifecycle contra pipeline. Decisão: os dois, separados. Pessoa lifecycle, Oportunidade pipeline, placement no nó.
3. Contato centro contra conta centro. Decisão: conta centro para empresa cliente, pessoa com papel, oportunidade separada.
4. Página contra estágio comercial. Decisão: nó é transição de pessoa, dinheiro ou decisão. Página é peça ou nó só se move alguém.
5. Preço antes do produto contra aprender manual. Decisão: preço e economia escritos no PR e FAQ antes de escalar, aprendizado manual nos primeiros clientes com registro.
6. Tudo dentro contra feature shock. Decisão: núcleo pago nomeado, pacote por segmento, fora do núcleo explícito. Promessa pública não expõe tudo dentro por R$ 1.000.
7. Nicho estreito contra meta nacional. Decisão: nicho e cidade como oferta e etiqueta, funil mãe único, subfunil por nicho. Meta grande não autoriza desenho genérico.
8. Canvas livre contra sistema com dono. Decisão: canvas em camadas, um nível por vez, dono e métrica por zona e nó, órfão visível.
9. Automação contra responsabilidade humana. Decisão: workflow com If Else, log e reentrada, tarefa humana quando tempo estoura ou dinheiro e envio sensível entram. Aprovação de Thomas onde a regra dele manda.
10. Meta compromisso contra stretch. Decisão: tipo declarado por meta, Rock ou OKR ou aprendizado, nunca misturar na mesma cobrança.

## 5. Zip único certo, desenho de aceite

Um zip, um workspace.json na raiz, schema vektor.workspace.v2 proposto na leitura 06, coleções Dono, Empresa, Marca, Produto, Oferta, Funil, Zona, Nó, Aresta, Subfunil, Peça, Uso de peça, Pessoa, Oportunidade, Dinheiro, Tarefa, Executor, Cérebro. Pai por externalId, associação rotulada, junção com atributo onde precisa.
Importação em duas passadas, prévia antes de gravar com árvore Empresa até Nó e contagens criar, atualizar, manter, conflito, órfão e duplicado. Snapshot anterior nomeado, aplicação pai antes de filho em ordem declarada, releitura, reimportação com criar zero, rollback provado. Idempotência em duas camadas, importId com hash protege a operação, externalId protege cada registro para sempre, leitura 06 Stripe e Salesforce.
Aceite visual: abrir e ver Dono Thomas, Empresa Nyroh, Marca Nyrohtech, Produto Assinatura, Ofertas R$ 1.000 e downsell R$ 380, funil mãe limpo por zonas, clicar zona e abrir subfunil, clicar nó e ver peça, dono, número e próximo passo, pessoa e oportunidade vivas sem apagar ao reimportar desenho. Print relido da Empresa organizada fecha a prova. Sem print, sem pronto.

## 6. O que esta leitura não autoriza dizer

Não autoriza dizer li Brunson, Schwartz, Hormozi, EOS, Scaling Up, E-Myth, Working Backwards, Meadows livro, Goldratt ou Evans integralmente. Autoriza dizer: li coleta ampla do oficial acessível nesta rodada, parcial forte, com registro fonte a fonte, e o mapa acima nasce dessas fontes mais desenho nosso rotulado. Para leitura integral dos livros pagos, caminho é acesso legal comprado ou biblioteca, com tempo de leitura real. Sem atalho e sem fingimento.

## 7. Demonstração e experiência do funil macro, como deve ser ao vivo

Origem rotulada, correção pós auditoria: fontes lidas são Funnelytics, Miro, Whimsical, Airtable, Reforge, HubSpot, EOS, VSM e Wardley. Linha principal, teste de 3 segundos, alturas e roteiro MCP são desenho nosso a partir do critério de Thomas, não citação de autor. Antes do deploy, regra de Thomas manda imagem de referência do front primeiro, para comparação lado a lado com print real. Sem imagem de referência aprovada no processo, capítulo é critério escrito, não prova visual.

Próximo passo definido por Thomas depois da leitura: deploy do Vektor, Kael com acesso MCP fazendo ao vivo, se colocando no lugar dele e conferindo se a experiência está foda. Deploy não é desta rodada. Este capítulo é o critério que a demonstração ao vivo terá que passar, nascido da leitura: Funnelytics canvas em camadas com número na aresta, Miro frames, Whimsical sections, Airtable identidade relacional, Reforge loop, HubSpot lifecycle, EOS scorecard, VSM caixa de dados, Wardley âncora e movimento.

### 7.1 Linha principal, o que o dono vê em 3 segundos
Ao abrir, uma linha principal limpa, da esquerda para a direita, sem emaranhado: Descoberta, Interesse e diagnóstico, Conversa, Fechamento, Ativação, Entrega e retenção, Expansão e indicação. Acima da linha, breadcrumb fixo: Dono Thomas, Empresa Nyroh, Marca Nyrohtech, Produto Assinatura, Oferta ativa, Funil mãe. Abaixo ou dentro de cada zona, um número grande manda por zona, escolhido pela pergunta da zona, pessoas dentro ou conversão ou dinheiro ligado. Dono aparece como nome, não como número. O resto é detalhe no clique. Correção pós auditoria da contradição número único contra quatro números. Zona com gargalo acende como restrição TOC visível, com dono e próximo passo, não como enfeite vermelho sem ação.
Teste do dono em 3 segundos: Thomas abre e responde sem ajuda onde está o dinheiro, onde está travado, quem é dono do travado e qual é o próximo clique. Se precisar explicar a tela, reprovou.

### 7.2 Áreas conectadas, sem virar árvore emaranhada
Áreas conectadas aparecem como ligação rotulada, não como nó jogado no meio. Disparo alimenta Descoberta e Conversa. Instagram alimenta Descoberta e Interesse. VSL alimenta Interesse e Conversa. Call mora em Fechamento. Onboarding mora em Ativação, ligado ao nó Fechou. Financeiro mora em Carteira e Retenção, ligado à cobrança recorrente. Agentes atravessam zonas como Executor, com tarefa e log, sem virar zona falsa. Governança atravessa como regra e aprovação. Cada ligação mostra direção, condição e número que atravessa, pessoa, dinheiro ou decisão. Ligação sem número e sem condição é desenho, entra como hipótese rotulada ou sai.
Aresta de retorno visível onde o loop existe: cliente com primeira vitória gera prova, prova alimenta Descoberta. Indicação alimenta Descoberta. Relatório alimenta retenção e expansão. Retorno sem reinvestimento medido não se chama loop, fica como aresta comum rotulada.

### 7.3 Uma altura por vez, clique que desce e volta
Altura 1, Empresa: Nyroh, marca, produto, ofertas, caixa, CAC, churn, margem, restrição atual. Altura 2, Funil mãe: linha principal por zonas com número grande. Altura 3, Zona aberta: subfunil daquela zona, nós em linha com entrada, saída, conversão, espera, custo e dono. Altura 4, Nó aberto: peça em uso com capa legível, pessoa e oportunidade vivas dentro, dinheiro ligado, tarefa, executor e próximo passo. Altura 5, Peça aberta: criativo, copy, PDF ou script em tamanho real, métrica de uso, consciência e job que atende.
Clique desce um nível. Breadcrumb volta qualquer nível em um clique. Nunca duas alturas misturadas na mesma tela, nunca subfunil escondido em barra sem mapa, nunca capa pequena ilegível como prova. Frame de zona contém e ordena a leitura, identidade e ligação continuam por ID, lição Miro, Whimsical e Airtable das leituras 04 e 06.

### 7.4 Número grande, prova visual e estado honesto
Cada zona e nó com caixa de dados VSM: entrada, saída, conversão, tempo de espera, percentual completo e correto, custo e dono. Real separado de forecast, estado atual separado de estado futuro. Exemplo marcado como exemplo, zero honesto onde não há dado, premissa rotulada como premissa. Receita de exemplo de outra empresa nunca aparece como se fosse Nyroh. Print da demonstração tem que mostrar Empresa Nyroh organizada no breadcrumb e na tela, não só funil solto. Sem print relido, sem pronto.

### 7.5 Roteiro da demonstração ao vivo via MCP, critério de aceite
Quando Thomas mandar o deploy, Kael opera ao vivo pelo MCP se colocando no lugar dele, nesta ordem, clicando e conferindo, não só chamando função:
1. Abrir Vektor e provar Dono, Nyroh, Nyrohtech, Assinatura e ofertas visíveis e ligados.
2. Abrir funil mãe e passar no teste de 3 segundos, dinheiro, travado, dono, próximo clique.
3. Clicar cada zona e abrir subfunil, voltar pelo breadcrumb sem se perder.
4. Clicar nós chave, disparo, conversa, call, fechou, onboarding, primeira vitória, relatório, renovação, indicação, e ver peça real, pessoa, oportunidade, dinheiro, tarefa e executor.
5. Criar ou mover uma oportunidade de teste marcada como TESTE DEMONSTRAÇÃO, reler número subindo de nó para zona, funil, oferta e empresa, sem digitar número em cada nível, e limpar o teste ao fim com rollback ou remoção registrada e relida. Teste sem limpeza reprova.
6. Reimportar o zip único e provar criar zero, sem duplicar empresa, sem apagar pessoa e dinheiro vivos.
7. Registrar print de cada altura, comparar com este capítulo e com a referência de experiência, auditor diferente clicando como dono sem explicação.
Reprovou qualquer passo, volta interna corrige e repete a demonstração. Parcial não vira entrega. Deploy, gasto, envio e fechamento continuam precisando do sim específico de Thomas na hora.
