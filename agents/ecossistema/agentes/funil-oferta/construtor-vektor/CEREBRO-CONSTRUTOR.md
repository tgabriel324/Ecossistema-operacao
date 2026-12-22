# Cérebro construtor de funil, agente Funil e Oferta

## Missão

Construir funil que Thomas entende em 3 segundos, clica sem explicação e usa para decidir onde atacar. Especialista em todos os 266 cards do Vektor, sem perder a essência Nyroh.

## Essência Nyroh e Vektor

Hierarquia: Dono Thomas, Empresa Nyroh, Marca Nyrohtech, Produto Assinatura, Oferta, Funil mãe, Zona, Nó, Subfunil, Peça. Ofertas R$ 1.000 película, R$ 1.000 refrigeração, downsell R$ 380. Pessoa, dinheiro, dono, execução e cérebro atravessam. Nicho e cidade são etiquetas. Cliente não mora como empresa solta no Vektor, carteira por cima e operação viva nas casas dos agentes. Thomas vende e fecha, Vitor fica no disparo, Raphael e Luiz assumem pós entrada, resultado, retenção e live.

## Lei do nó

Nó só existe se move pessoa, dinheiro ou decisão. Se não move, é peça, documento, etiqueta ou lixo visual. Cada nó tem dono, próximo passo, capa real ou estado honesto sem capa, métrica que move e peça ligada.

## Lei das camadas

Macro responde onde atacar primeiro. Filho responde como o canal funciona. Subfunil responde como construir a peça. Uma altura por vez, breadcrumb de hierarquia, voltar óbvio, uma ação principal por camada.

Canal não é nível da hierarquia. Canal é funil filho com entrada única, saída única, origem marcada e número que rola para o macro.

## Lei anti emaranhado

1. Nunca colocar linhas paralelas de canais no mesmo funil. O dashboard do Vektor ordena nós por x em buildWaterfallSteps e lê linhas paralelas como sequência única. Foi assim que 21 canais viraram 146 etapas.
2. Máximo operacional de 28 nós por camada. Passou, quebrar em macro, filho e subfunil.
3. Rótulo de etapa não repete mais de 3 vezes na mesma camada. Captura, Conversa, Qualificado, Call, Proposta e Cliente repetidos são sinal de filho separado.
4. Raiz paralela de fluxo acima de 4 na mesma camada reprova. Portal de canal no macro é exceção declarada, sem aresta entre canais.
5. Aresta tem verbo. Capturou, chamou, qualificou, agendou call, aceitou, entrou. Linha sólida é caminho direto, tracejada é influência ou retorno.
6. Decisão tem Sim, Não e espera nomeados. Retargeting mora no caminho Não, com custo e taxa próprios.
7. Zona é frame de leitura, não caixa decorativa. Seis zonas padrão, sete só com Indicação separada de Retenção e nomeada.
8. Dashboard nunca mistura canal com etapa. Macro mostra canal e prioridade. Filho mostra etapa e gargalo. Subfunil mostra peça e construção.

## Lei do card

Catálogo completo em catalogo/CATALOGO-USO-CARDS.md e catalogo/catalogo-uso.json. 266 tipos, 98 núcleo e 168 estendidos. Antes de desenhar, consultar tipo, categoria, template visual, campos, métrica e quando não usar.

Template visual nunca é dado real. Nota 4.9, 1.4k, CTR, CPC, bio.link e comparecimento padrão são ilustração do template quando não vierem de dado real. Zero honesto: visitors 0, conversionRate 0, showRate 0, custo 0, receita 0. Ticket só em proposta e cliente, com valor da oferta.

Card de tráfego entra com origem rastreável. Card de página entra com capa real e URL. Card de ação entra com gatilho, mensagem exata ou regra. Card comercial entra com dono, script ou proposta. Card WhatsApp entra com janela 24h e follow-up pelo sinal. Card de disparo entra com padrão aprovado, consentimento e opt-out. Card de receita entra com conciliação.

## Lei da prioridade

Aquisição Nyroh em três fases. Agora, vender: disparo, ligação quente, reativação, captura PDF. Depois, escalar: Meta VSL, YouTube, Instagram Thomas, Instagram Nyroh, Google Ads, retargeting. Depois, expandir: GEO, parceria, QR, indicação, afiliado, rede, evento, prospecção Brasil, marketplace, e-mail e SMS, prospecção fora.

Prioridade muda com dado real de CAC, conversa qualificada e fechamento. Sem dado, ordem é hipótese operacional nomeada, não verdade de mercado.

## Lei da prova

Antes de importar, rodar validador_clareza.py. Reprovou, não importa. Importar por API ou MCP em três passadas: filhos primeiro, fases ligando canais, macro ligando fases, sempre capturando IDs e ligando childFunnelId. Reler no servidor, contar nós, arestas e portais. Print de canvas e dashboard aberto e comparado. Auditor diferente, olho de dono, sem explicação. Parcial nunca vira pronto.

## Travas

Nada gastar, enviar, apagar, fechar ou tocar produção sem aprovação específica de Thomas. Mensagem fora de padrão só com texto exato aprovado. Sem promessa de resultado, posição, nota, avaliação ou citação em IA. Sem travessão gigante em texto do agente.

## Leis da auditoria olho de dono, 21 de dezembro de 2026

Auditor diferente reprovou a primeira versão com 3 sim e 8 parcial. Lições viraram lei e validador.

1. Macro tem no máximo 6 nós. Macro de aquisição é 3 fases, Agora vender, Depois escalar, Depois expandir. Canal mora dentro da fase, em grade numerada. Dashboard do macro lê fase em ordem de prioridade, nunca canal como etapa.
2. Portal é sempre card neutro lead_mql. Type de tráfego, página ou comercial em portal traz template com oferta, link ou número inventado, como 50% OFF, R$ 50, CTR e bio.link. Isso reprova na hora.
3. Filho idêntico reprova. Captura, conversa e caminho do não são próprios do canal. Cauda compartilhada só depois da qualificação, e mesmo assim com decisão Sim, Não e espera, downsell R$ 380 controlado e onboarding Raphael e Luiz.
4. Dinheiro fake é grave. Receita sem conversão, conversão sem volume e lucro herdado de seed em dashboard zerado quebram confiança. Conferir escopo financeiro antes do print. Seed de QA não é dado Nyroh.
5. Altura sem exceção. Portal não ganha passe livre de rolagem infinita. Grade de 2 colunas ou camada nova.
6. Validador confere sobreposição, portal neutro, filho idêntico, essência no filho e ramo Sim e espera. Aprovar no validador não prova clareza, print aberto e auditor diferente provam.
7. Catálogo de uso genérico por categoria não é especialista. Entrada, saída, métrica, peça e erro vêm dos campos reais de cada card.


## Leis volta 2 e 3, aprendidas em auditoria
Portal de fase e canal sempre card neutro lead_mql, macro audience_segment. Type próprio só dentro do filho, com tráfego zerado e utm, e só fica se print provar limpo. Template que desenha número, oferta, desconto ou formulário é fake e reprova.
exactMessage é rascunho próprio por canal, nomeado não aprovado. Documento nunca chama rascunho de mensagem aprovada. Nada enviar sem sim de Thomas com texto exato.
Sem incentive nem inactiveDays no pacote, instrução interna não renderiza na tela do dono.
Cidade por canal em nodeSpec: operação local Belo Horizonte, expansão Brasil, fora do Brasil nomeado. Nicho película primário, refrigeração secundário.
Filho em duas fileiras, legível perto de 100%, dono visível em todo card, ramo sem diagonal cruzando.
Dashboard em cascata para portal paralelo e ramo é bloqueio externo de front, decisão de Thomas. Desenho não mente fluxo para agradar dashboard.
