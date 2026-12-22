#!/usr/bin/env python3
"""
Gera o catalogo de uso dos 266 cards do Vektor a partir de catalogo-bruto.json.

A regra deste gerador e simples: nenhum texto de uso nasce so da categoria.
Cada campo combina, por card, shortDesc, domínio, camposConfigEspecificos,
templateVisual com metricasExibidasNoCard e configLidaNoCard, defaults falsos
de metricas, blocosRecomendadosAposEsteNo, usoEmTemplates, usoEmBlocos e
specEstendido quando ele existe. A prova de unicidade fica em
PROVA-USO-ESPECIFICO.json e tambem conta o texto residual depois de retirar
label, type e shortDesc, para nao premiar troca de nome em frase generica.
"""

import collections
import json
import os
import re
import unicodedata


BASE = os.path.dirname(os.path.abspath(__file__))
BRUTO = os.path.join(BASE, "catalogo-bruto.json")
SAIDA_JSON = os.path.join(BASE, "catalogo-uso.json")
SAIDA_MD = os.path.join(BASE, "CATALOGO-USO-CARDS.md")
SAIDA_PROVA = os.path.join(BASE, "PROVA-USO-ESPECIFICO.json")
TRAVESSAO_GIGANTE = chr(8212)
TRAVESSAO_MEDIO = chr(8211)

CAMPOS_TEXTO = [
    "quandoUsar",
    "quandoNaoUsar",
    "entrada",
    "saida",
    "metricaQueMove",
    "pecaLigada",
    "erroComum",
    "travas",
    "configuracaoQueProva",
    "leituraVisualDoCard",
    "evidenciaEmTemplatesEBlocos",
]

SIGNIFICADO_CAMPO = {
    "exactMessage": "texto exato que a pessoa recebe, sem resumo inventado",
    "customerCondition": "condicao real da pessoa antes do toque",
    "owner": "dono nomeado da proxima acao",
    "window24hActive": "estado da janela de 24 horas",
    "followUpDeadlineHours": "prazo maximo do follow-up em horas",
    "nextStep": "proximo passo escrito como acao",
    "utmSource": "origem rastreavel do trafego",
    "utmCampaign": "campanha que permite separar esta entrada das outras",
    "cpc": "custo por clique observado, nunca chute de planejamento",
    "ctr": "taxa de clique observada na peca real",
    "themeConfig.emailSubject": "assunto exato do e-mail",
    "themeConfig.delayHours": "espera em horas antes da proxima acao",
    "themeConfig.showRate": "comparecimento observado nas calls",
    "themeConfig.callDurationMin": "duracao real da call em minutos",
    "themeConfig.webhookEndpoint": "endpoint que recebe ou envia o evento",
    "themeConfig.splitRatioA": "percentual da rota A no teste",
    "themeConfig.conditionExpr": "expressao da condicao que separa Sim e Nao",
    "productId": "produto ligado ao card, para preco e receita nao ficarem soltos",
    "metrics.avgTicket": "ticket medio observado do produto ou da oferta",
    "metrics.deliveryRate": "entrega observada do envio",
    "metrics.bounceRate": "falha de entrega observada",
    "metrics.optOutRate": "saida ou descadastro observado",
    "destUrl": "URL real de destino",
    "dailyBudget": "teto diario de gasto aprovado",
    "keyword": "palavra ou termo que dispara a acao",
    "format": "formato concreto da peca ou do canal",
    "message": "mensagem ou instrucao exata",
    "active": "liga e desliga operacional da regra",
    "slaMinutes": "prazo de atendimento em minutos",
    "cta": "acao pedida no botao ou na chamada",
    "platform": "plataforma onde a acao acontece",
    "audience": "publico ou segmento que recebe a acao",
    "objective": "objetivo escolhido na plataforma",
    "status": "estado operacional atual",
    "source": "origem do evento, da lista ou do sinal",
    "window": "janela de tempo da regra",
    "reason": "motivo classificado, sem texto livre perdido",
    "goal": "meta que a peca precisa mover",
    "hook": "gancho inicial da peca",
    "role": "papel responsavel pela execucao",
    "topic": "tema concreto da peca ou da conversa",
    "schedule": "data e horario da acao",
    "durationMin": "duracao prevista ou observada em minutos",
    "durationSec": "duracao prevista ou observada em segundos",
    "dailyLimit": "limite diario de volume",
    "subject": "assunto exato da mensagem",
    "steps": "quantidade de passos da cadencia",
    "eventName": "nome exato do evento rastreado",
    "discount": "desconto ou incentivo realmente aprovado",
    "price": "preco exibido ou cobrado",
    "sku": "produto ou SKU exato",
    "touches": "quantidade de toques da cadencia",
    "milestone": "marco que prova a passagem de estado",
    "targetPlan": "plano de destino da mudanca",
    "channel": "canal onde a acao acontece",
    "trigger": "evento que dispara a regra",
    "action": "acao executada quando a regra dispara",
    "coupon": "cupom ou codigo usado",
    "partner": "parceiro nomeado",
    "sender": "remetente que a pessoa ve",
    "title": "titulo exato da peca ou notificacao",
}

ROTULO_CAMPO_COMUM = {
    "exactMessage": "Mensagem exata",
    "customerCondition": "Condicao do cliente",
    "owner": "Responsavel",
    "window24hActive": "Janela 24h ativa",
    "followUpDeadlineHours": "Prazo de follow-up em horas",
    "nextStep": "Proximo passo",
    "utmSource": "utmSource",
    "utmCampaign": "utmCampaign",
    "cpc": "CPC",
    "ctr": "CTR",
    "themeConfig.emailSubject": "Assunto do e-mail",
    "themeConfig.delayHours": "Delay em horas",
    "themeConfig.showRate": "Show rate",
    "themeConfig.callDurationMin": "Duracao da call em minutos",
    "themeConfig.webhookEndpoint": "Endpoint webhook",
    "themeConfig.splitRatioA": "Percentual da rota A",
    "themeConfig.conditionExpr": "Expressao da condicao",
    "productId": "Produto ligado",
    "metrics.avgTicket": "Ticket medio",
    "metrics.deliveryRate": "Taxa de entrega",
    "metrics.bounceRate": "Taxa de bounce",
    "metrics.optOutRate": "Taxa de opt-out",
}

PAPEIS = {
    "estrutura_meta": {
        "nome": "estrutura ou ativo de midia",
        "gatilho": "a operacao precisa separar conta, publico, criativo ou ativo antes de gastar ou disparar",
        "abuso": "virar desenho de organograma sem conta, publico, criativo ou destino ligados",
        "entrada": "ativo, conta, publico ou peca ja identificados, com responsavel pela verba ou pela manutencao",
        "saida": "ativo pronto para receber trafego, ser pausado, ser trocado ou alimentar o proximo bloco sem misturar dono e verba",
        "metrica": "volume que atravessa a estrutura e custo para gerar a proxima acao, separados por ativo",
        "peca": "print ou registro da configuracao real do ativo, com identificadores conferiveis",
        "erro": "criar a estrutura no canvas e tratar nome bonito como se a conta ja estivesse configurada",
        "trava": "ativo identificado, dono da verba e estado operacional conferidos fora do canvas",
    },
    "publico": {
        "nome": "recorte de publico",
        "gatilho": "existe uma base, evento ou semente que precisa virar recorte nomeado antes do toque",
        "abuso": "servir de deposito de nomes sem criterio de entrada, exclusao e validade",
        "entrada": "pessoas ou eventos que satisfazem o criterio do recorte, com origem e data de corte",
        "saida": "grupo limpo e nomeado, pronto para receber, excluir ou reativar sem contaminar outra base",
        "metrica": "tamanho util do recorte e taxa de passagem para a primeira resposta ou visita",
        "peca": "definicao exportavel do recorte, com criterio, exclusoes e contagem conferida",
        "erro": "misturar cliente, lead frio e curioso no mesmo recorte e depois culpar a mensagem",
        "trava": "criterio de entrada, exclusao e validade escritos antes de qualquer envio",
    },
    "disparo": {
        "nome": "envio ativo para uma base",
        "gatilho": "ha base elegivel, mensagem aprovada e um proximo passo que depende da resposta ou do clique",
        "abuso": "substituir conversa, qualificacao ou fechamento, ou disparar para base sem consentimento e sem dono do retorno",
        "entrada": "base elegivel, canal liberado, mensagem exata e janela de envio definida",
        "saida": "pessoas separadas por entrega, leitura, clique, resposta, silencio e saida, cada grupo com destino proprio",
        "metrica": "entrega, abertura ou leitura, clique, resposta e opt-out por lote, nunca volume enviado sozinho",
        "peca": "mensagem exata aprovada, lote identificado e registro do canal usado",
        "erro": "comemorar volume disparado sem separar entregue, lido, respondido e bloqueado",
        "trava": "consentimento, lote, mensagem aprovada, dono do retorno e regra de opt-out antes do envio",
    },
    "conversa": {
        "nome": "conversa ou atendimento 1 a 1",
        "gatilho": "uma pessoa real precisa responder, ser qualificada, receber ajuda ou avancar com dono e prazo",
        "abuso": "esconder fila sem dono, simular atendimento humano ou deixar a pessoa esperando sem SLA",
        "entrada": "pessoa identificada, contexto da conversa, canal aberto e dono do atendimento",
        "saida": "decisao registrada, proximo passo com prazo ou passagem de bastao com resumo do que a pessoa disse",
        "metrica": "tempo de primeira resposta, conversas resolvidas ou avancadas e perda por espera",
        "peca": "roteiro ou mensagem exata, historico da conversa e dono visivel no card",
        "erro": "abrir conversa sem dono e sem prazo, depois tratar silencio da operacao como desinteresse do lead",
        "trava": "dono, SLA, contexto e proximo passo obrigatorios enquanto a conversa estiver aberta",
    },
    "reacao_positiva": {
        "nome": "sinal positivo da pessoa",
        "gatilho": "a pessoa fez uma acao observavel que aumenta prioridade ou abre uma janela de resposta",
        "abuso": "tratar curiosidade fraca como intencao de compra ou responder tarde demais para o sinal",
        "entrada": "evento datado ligado a uma pessoa e a peca que provocou a reacao",
        "saida": "pessoa priorizada para o toque certo, com prazo curto e contexto do sinal preservado",
        "metrica": "quantas pessoas com este sinal avancam para conversa, agenda, checkout ou compra",
        "peca": "registro do evento com horario, canal e peca que gerou o sinal",
        "erro": "somar reacao positiva no relatorio e nao mudar prioridade, dono nem velocidade de resposta",
        "trava": "sinal datado, pessoa identificada e prazo de resposta compativel com a forca do sinal",
    },
    "reacao_negativa": {
        "nome": "sinal negativo, falha ou encerramento",
        "gatilho": "aconteceu uma falha, recusa, bloqueio, vencimento ou perda que precisa sair da rota normal",
        "abuso": "continuar a cadencia normal, insistir no mesmo canal ou esconder a perda dentro de uma etapa bonita",
        "entrada": "evento de falha ou recusa ligado a pessoa, pedido, numero ou pagamento afetado",
        "saida": "rota de resgate, supressao, correcao ou encerramento classificado, sem novo toque indevido",
        "metrica": "quantidade e taxa deste evento, tempo ate o resgate e quantos voltam para a rota boa",
        "peca": "registro da falha com motivo, horario, canal e acao tomada",
        "erro": "marcar o problema no funil e deixar a automacao repetir o toque que causou o problema",
        "trava": "motivo classificado, supressao ou resgate definidos e dono da correcao nomeado",
    },
    "pagina_captura": {
        "nome": "pagina de captura ou qualificacao",
        "gatilho": "a pessoa precisa deixar dado, responder perguntas ou escolher um caminho numa tela propria",
        "abuso": "usar como pagina institucional, checkout ou conversa disfarcada",
        "entrada": "visitante com origem rastreavel e promessa compativel com o anuncio ou conteudo anterior",
        "saida": "lead capturado ou qualificado, com respostas preservadas e destino imediato nomeado",
        "metrica": "visitantes, conclusao do formulario ou quiz e custo por lead qualificado",
        "peca": "URL real, capa da pagina, perguntas ou campos exatos e destino pos-envio",
        "erro": "contar visita como lead e perder as respostas que justificam a qualificacao",
        "trava": "URL real, campos minimos, destino pos-envio e origem rastreavel antes de receber trafego",
    },
    "pagina_venda": {
        "nome": "pagina de oferta ou venda",
        "gatilho": "a pessoa precisa entender a oferta, ver prova, preco ou condicao e decidir o proximo clique",
        "abuso": "substituir checkout, contrato ou conversa quando a decisao exige pagamento ou negociacao",
        "entrada": "visitante aquecido ou com intencao compativel com a oferta apresentada",
        "saida": "clique para checkout, agenda, conversa ou saida classificada para remarketing",
        "metrica": "visitantes, clique no CTA, inicio de checkout ou agenda e receita atribuida com origem",
        "peca": "URL real, capa, oferta, prova, preco ou condicao e CTA exatos",
        "erro": "desenhar a pagina no funil sem URL viva ou com promessa diferente da peca que trouxe o visitante",
        "trava": "oferta, prova, CTA e destino conferidos na pagina real antes de medir conversao",
    },
    "pagina_conteudo": {
        "nome": "pagina de conteudo, prova ou experiencia",
        "gatilho": "a pessoa precisa aprender, comparar, confiar ou consumir algo antes de avancar",
        "abuso": "tratar leitura ou visita como intencao de compra sem um CTA e um sinal de passagem",
        "entrada": "visitante com duvida, interesse ou necessidade que esta pagina responde",
        "saida": "pessoa mais informada seguindo para captura, oferta, conversa ou remarketing com o tema preservado",
        "metrica": "visitantes, engajamento util, clique no proximo passo e leads gerados a partir do conteudo",
        "peca": "URL real, capa, conteudo publicado e CTA que liga o tema ao proximo passo",
        "erro": "publicar conteudo solto no canvas sem destino, sem origem e sem criterio de passagem",
        "trava": "tema, URL, CTA e criterio de passagem ligados ao mesmo assunto da pagina",
    },
    "checkout_oferta": {
        "nome": "checkout ou degrau de oferta",
        "gatilho": "a pessoa ja decidiu avancar e precisa pagar, aceitar um adicional ou escolher uma alternativa",
        "abuso": "usar para aquecer lead frio ou esconder preco, produto e condicao de pagamento",
        "entrada": "pessoa com produto, preco e condicao claros, vinda de oferta ou conversa anterior",
        "saida": "pagamento iniciado, adicional aceito ou recusado, alternativa escolhida ou abandono classificado",
        "metrica": "inicio, conclusao, ticket, receita e abandono por forma de pagamento ou degrau",
        "peca": "link real de checkout ou oferta, produto ligado, preco e condicao exibidos",
        "erro": "medir clique no checkout como venda e nao separar Pix, cartao, boleto, aceite e recusa",
        "trava": "produto, preco, condicao e link real conferidos antes de enviar qualquer pessoa",
    },
    "evento": {
        "nome": "evento ou mudanca de estado",
        "gatilho": "algo observavel aconteceu e o funil precisa mudar a pessoa de estado, fila ou prioridade",
        "abuso": "criar marco decorativo sem evento fonte, sem horario e sem consequencia operacional",
        "entrada": "evento datado, pessoa ou objeto identificado e origem do registro",
        "saida": "estado atualizado e proxima acao disparada, pausada ou encerrada conforme o evento",
        "metrica": "quantidade do evento, taxa sobre a etapa anterior e tempo ate a consequencia",
        "peca": "registro do evento com fonte, horario e identificador da pessoa ou do objeto",
        "erro": "marcar o evento manualmente sem fonte e depois usar o numero para decidir verba ou prioridade",
        "trava": "fonte do evento, horario e consequencia operacional definidos antes de contar",
    },
    "logica": {
        "nome": "regra, espera ou roteamento",
        "gatilho": "o fluxo precisa decidir, esperar, dividir, repetir ou parar com criterio explicito",
        "abuso": "esconder decisao humana, criterio comercial ou falta de dono dentro de uma caixinha de automacao",
        "entrada": "pessoa ou objeto com dados suficientes para a regra decidir sem chute",
        "saida": "rota escolhida, espera com prazo ou parada justificada, sempre com motivo registrado",
        "metrica": "quantos entram, quantos vao para cada rota, tempo parado e erro de roteamento",
        "peca": "regra escrita, criterio de entrada, rotas de saida e limite de repeticao ou espera",
        "erro": "criar condicao sem dado confiavel e deixar a pessoa cair na rota errada em silencio",
        "trava": "criterio testavel, rota de erro, limite e dono da regra antes de ativar",
    },
    "ciclo_vida": {
        "nome": "estado do lead ou do cliente",
        "gatilho": "a relacao mudou de nivel e a operacao precisa tratar a pessoa conforme o novo estado",
        "abuso": "usar estado como etiqueta solta, sem criterio de entrada, saida e tratamento diferente",
        "entrada": "pessoa que cumpriu o criterio deste estado, com historico que prova a mudanca",
        "saida": "tratamento compativel com o estado, promocao para o proximo nivel ou reciclagem com prazo",
        "metrica": "quantidade no estado, tempo medio parado e taxa de promocao ou perda",
        "peca": "criterio do estado, historico da pessoa e regra de tratamento deste nivel",
        "erro": "mudar a etiqueta sem mudar cadencia, dono, oferta ou prioridade",
        "trava": "criterio de entrada e saida do estado escritos e auditaveis no historico",
    },
    "comercial_humano": {
        "nome": "etapa comercial com humano",
        "gatilho": "uma pessoa da operacao precisa qualificar, apresentar, negociar, fechar ou recuperar a oportunidade",
        "abuso": "colocar lead frio sem sinal, esconder falta de agenda ou tratar tentativa como reuniao realizada",
        "entrada": "oportunidade com contexto, contato valido, dono comercial e horario ou prazo de acao",
        "saida": "decisao comercial registrada, proposta, reagendamento, perda classificada ou passagem de bastao",
        "metrica": "tentativas, comparecimento, avancos, fechamentos, ticket e motivo de perda",
        "peca": "agenda, roteiro, proposta, checklist ou registro da conversa comercial",
        "erro": "contar reuniao marcada como oportunidade quente sem confirmar presenca, decisor e proximo passo",
        "trava": "dono comercial, contexto, prazo e registro da decisao obrigatorios",
    },
    "dinheiro_resultado": {
        "nome": "resultado financeiro confirmado",
        "gatilho": "dinheiro entrou, contrato fechou, assinatura ativou ou comissao foi liberada com prova",
        "abuso": "contar promessa, checkout iniciado ou ticket de template como receita realizada",
        "entrada": "pagamento, contrato ou ativacao confirmados na fonte financeira ou comercial",
        "saida": "cliente ou receita reconhecidos, com onboarding, retencao, indicacao ou repasse disparados",
        "metrica": "receita confirmada, ticket, quantidade de compras ou contratos e origem do dinheiro",
        "peca": "comprovante, contrato, registro do gateway ou lancamento financeiro conferivel",
        "erro": "somar receita do template ou do checkout iniciado como se fosse dinheiro em caixa",
        "trava": "prova financeira, produto, valor e origem conciliados antes de reconhecer resultado",
    },
    "dinheiro_risco": {
        "nome": "risco financeiro ou cobranca",
        "gatilho": "pagamento falhou, venceu, foi contestado, cancelado ou precisa de recuperacao controlada",
        "abuso": "tratar inadimplencia como churn imediato ou continuar entregando sem regra de cobranca e retencao",
        "entrada": "cobranca, assinatura, pedido ou contrato com falha, vencimento ou disputa identificados",
        "saida": "pagamento recuperado, plano ajustado, acesso pausado, disputa defendida ou encerramento classificado",
        "metrica": "valor em risco, recuperacao, tempo de atraso, churn evitado e perda confirmada",
        "peca": "registro da cobranca, regra de retentativa, comunicacao enviada e dono financeiro",
        "erro": "mandar cobranca generica sem saber valor, vencimento, motivo da falha e consequencia do atraso",
        "trava": "valor, vencimento, motivo, regra de retentativa e dono financeiro antes do toque",
    },
    "rastreamento": {
        "nome": "rastreamento, dado ou atribuicao",
        "gatilho": "a operacao precisa provar origem, consentimento, identidade ou qualidade do dado antes de decidir",
        "abuso": "usar como enfeite tecnico enquanto campanha, CRM e financeiro continuam sem o dado",
        "entrada": "evento, clique, cadastro ou perfil com identificador e consentimento quando exigido",
        "saida": "dado limpo, atribuido, deduplicado ou bloqueado, pronto para campanha, CRM ou analise",
        "metrica": "cobertura do evento, duplicidade, perda de atribuicao e qualidade dos registros aceitos",
        "peca": "configuracao do evento, link rastreavel, regra de consentimento ou log de validacao",
        "erro": "instalar o card e nunca conferir se o evento chega deduplicado na plataforma e no CRM",
        "trava": "identificador, consentimento, deduplicacao e teste de chegada antes de confiar no dado",
    },
    "ecommerce_ops": {
        "nome": "operacao de e-commerce ou logistica",
        "gatilho": "pedido, produto, estoque, entrega, troca ou recompra mudaram de estado e exigem acao",
        "abuso": "tratar status interno como experiencia do cliente sem aviso, prazo e dono da excecao",
        "entrada": "pedido ou produto identificado, status atual e prazo prometido ao cliente",
        "saida": "cliente avisado, excecao tratada, entrega concluida, troca resolvida ou recompra disparada",
        "metrica": "pedidos no estado, tempo ate sair dele, excecoes, entrega no prazo e recompra",
        "peca": "registro do pedido, status no ERP ou transportadora e mensagem enviada ao cliente",
        "erro": "atualizar o status interno e deixar o cliente sem rastreio, prazo ou canal de ajuda",
        "trava": "pedido identificado, prazo, aviso ao cliente e dono da excecao definidos",
    },
    "saas": {
        "nome": "ciclo de vida SaaS ou assinatura",
        "gatilho": "usuario ou cliente entrou em trial, ativou, bateu limite, expandiu ou corre risco de sair",
        "abuso": "tratar cadastro como ativacao ou uso baixo como churn sem evento de valor e sem dono de retencao",
        "entrada": "conta identificada, plano ou trial atual e evento de uso que prova o estado",
        "saida": "ativacao, upgrade, recuperacao, retencao ou encerramento com motivo e proximo passo",
        "metrica": "ativacao, conversao de trial, expansao, retencao, churn e receita recorrente afetada",
        "peca": "registro da conta, evento de produto, plano atual e comunicacao ou oferta aplicada",
        "erro": "comemorar trial iniciado sem medir primeiro valor, limite atingido e conversao para pago",
        "trava": "conta, plano, evento de valor e dono da proxima acao ligados ao mesmo registro",
    },
    "email_evento": {
        "nome": "evento ou envio de e-mail",
        "gatilho": "o e-mail foi entregue, aberto, clicado, respondido, recusado ou precisa sair da regua",
        "abuso": "insistir em endereco ruim, confundir abertura com intencao ou ignorar descadastro",
        "entrada": "endereco, lista, assunto e envio identificados, com consentimento valido",
        "saida": "pessoa avancada, reenviada com novo angulo, limpa da base ou suprimida conforme o evento",
        "metrica": "entrega, abertura, clique, resposta, bounce e descadastro por envio ou lista",
        "peca": "assunto exato, lista, link clicado ou registro do provedor de e-mail",
        "erro": "olhar abertura isolada e nao separar clique, resposta, bounce e saida da lista",
        "trava": "consentimento, lista limpa, assunto registrado e supressao imediata quando pedida",
    },
    "cs": {
        "nome": "pos-venda, retencao ou prova social",
        "gatilho": "cliente comprou, entregou, avaliou, corre risco ou pode indicar e precisa de acompanhamento",
        "abuso": "pedir avaliacao ou indicacao antes da entrega, ou esconder insatisfacao atras de pesquisa",
        "entrada": "cliente identificado, entrega ou marco concluido e historico de satisfacao ou risco",
        "saida": "cliente ativado, recuperado, avaliando, depoendo, renovando ou indicando com consentimento",
        "metrica": "ativacao pos-compra, satisfacao, retencao, renovacao, avaliacoes e indicacoes geradas",
        "peca": "checklist de entrega, pesquisa, depoimento autorizado ou registro do acompanhamento",
        "erro": "pedir prova social de cliente ainda nao atendido e transformar pos-venda em cobranca disfarcada",
        "trava": "entrega conferida, consentimento para prova e dono do acompanhamento antes do pedido",
    },
    "ia_automacao": {
        "nome": "IA, agente ou automacao avancada",
        "gatilho": "uma tarefa repetivel precisa classificar, responder, rotear, esperar ou alertar com limite claro",
        "abuso": "deixar IA decidir preco, promessa, cancelamento ou excecao sem aprovacao humana e sem registro",
        "entrada": "contexto suficiente, dados permitidos, objetivo da automacao e regra de passagem para humano",
        "saida": "acao executada ou recomendada, com registro, limite respeitado e humano acionado quando necessario",
        "metrica": "tarefas concluidas, erro ou retrabalho, tempo economizado, passagem para humano e resultado comercial",
        "peca": "instrucao do agente, regra de roteamento, limite operacional e log da execucao",
        "erro": "automatizar a resposta e nao registrar contexto, limite, erro e momento de chamar humano",
        "trava": "objetivo, limite, dados permitidos, log e passagem para humano definidos antes de ativar",
    },
    "lancamento": {
        "nome": "fase de lancamento ou evento ao vivo",
        "gatilho": "existe data, fase, aula, abertura, fechamento ou reabertura que muda a oferta e a cadencia",
        "abuso": "criar urgencia sem data real, sem estoque ou sem mudanca verdadeira de fase",
        "entrada": "audiencia aquecida ou inscrita, calendario da fase e oferta valida naquele periodo",
        "saida": "audiencia movida para aula, grupo, checkout, lista de espera ou encerramento classificado",
        "metrica": "inscritos, presenca, clique, vendas por fase e perda entre abertura e fechamento",
        "peca": "calendario oficial, pagina ou live da fase, oferta valida e comunicacao enviada",
        "erro": "anunciar fechamento ou reabertura sem mudar preco, bonus, vaga ou acesso de verdade",
        "trava": "data, fase, oferta valida e regra de encerramento conferidos antes do aviso",
    },
    "infra_meta": {
        "nome": "infraestrutura Meta ou WhatsApp API",
        "gatilho": "ativo, numero, template, limite, saude ou contingencia precisam ser governados antes do disparo",
        "abuso": "usar ativo de contingencia como rotina, misturar cofre com operacao ou disparar sem limite e sem failover",
        "entrada": "ativo identificado, dono, status na Meta, limite atual e regra de uso ou isolamento",
        "saida": "ativo liberado, aquecido, pausado, substituido ou contestado sem duplicar fila nem perder historico",
        "metrica": "saude do ativo, limite usado, erro por codigo, bloqueio, entrega e tempo de recuperacao",
        "peca": "registro do ativo, status na Meta, limite, responsavel e plano de contingencia",
        "erro": "descobrir bloqueio, limite ou billing quebrado so depois que a fila ja foi disparada",
        "trava": "dono do ativo, status, limite, billing e failover conferidos antes de qualquer lote",
    },
    "fonte_trafego": {
        "nome": "fonte de trafego ou aquisicao",
        "gatilho": "pessoas novas ou reativadas entram por um canal identificavel e precisam de destino rastreavel",
        "abuso": "somar alcance, impressao ou visita sem origem, sem destino e sem proxima acao mensuravel",
        "entrada": "canal, peca, publico ou parceiro identificados, com link ou chamada rastreavel",
        "saida": "visitante, lead, conversa ou compra atribuidos a esta fonte, sem misturar com outro canal",
        "metrica": "volume util, custo por visita, lead ou conversa, taxa de passagem e receita atribuida",
        "peca": "anuncio, post, pagina do parceiro, QR, link rastreavel ou registro do canal real",
        "erro": "creditar resultado ao canal sem UTM, link, cupom ou registro que separe a origem",
        "trava": "origem rastreavel, destino vivo e custo ou esforco registrados antes de escalar",
    },
}

TIPOS_ESTRUTURA = {
    "meta_campaign", "meta_ad_set", "meta_ad_creative", "meta_catalog_dpa",
    "google_pmax", "google_shopping", "tiktok_shop", "marketplace_channel",
    "app_store_install", "affiliate_portal",
}
TIPOS_PUBLICO = {
    "audience_segment", "meta_retargeting", "meta_custom_audience",
    "meta_lookalike", "suppression_list", "lead_anonymous",
}
TIPOS_DISPARO = {
    "whatsapp_blast", "whatsapp_group", "email_blast", "sms_push", "voice_drop",
    "meta_ctwa", "meta_ctd", "ig_broadcast_channel", "wa_status", "rcs_message",
    "app_web_push", "cold_email", "linkedin_outreach", "telegram_channel",
    "email_newsletter", "launch_cart_open", "launch_cart_close", "launch_cart_reopen",
}
TIPOS_CONVERSA = {
    "whatsapp_flow", "manychat_dm", "direct_social", "ig_dm_manual",
    "live_chat_widget", "social_seller_qualify", "support_queue",
    "cs_reactive_support", "ai_chat_agent", "ai_voice_agent",
}
TIPOS_NEGATIVOS = {
    "wa_no_reply", "delivery_failed", "opt_out", "pix_expired",
    "checkout_abandon", "card_declined", "lead_lost", "msg_ask_later",
    "msg_objection", "msg_blocked", "msg_spam", "subscription_overdue",
    "offer_sold_out", "coupon_expired", "plan_downgrade", "no_show",
    "refund_chargeback", "email_bounce", "email_spam_unsub",
    "churn_request", "churn_confirmed", "chargeback_dispute",
    "antifraud_review", "ecom_delivery_issue", "ecom_return_exchange",
    "saas_trial_expiring", "cs_churn_risk_alert", "call_no_answer",
    "loss_reason_tagged", "support_escalation", "offboarding_page",
}
TIPOS_POSITIVOS = {
    "wa_read", "wa_link_click", "wa_reply", "msg_sent", "msg_delivered",
    "msg_audio_media", "msg_emoji_positive", "msg_saved_contact", "msg_typing",
    "ig_comment_keyword", "ig_new_follower", "ig_save_share", "form_submit",
    "add_to_cart", "video_retention", "meeting_showup", "email_delivered",
    "email_opened", "email_clicked", "email_replied", "email_double_optin",
    "ecom_view_item", "ecom_wishlist", "ecom_coupon_shipping",
    "page_engagement_event", "cta_click_event", "saas_activation",
}
TIPOS_LOGICA = {
    "condition_if", "split_ab", "wait_delay", "score_trigger", "auto_trigger",
    "auto_wait", "auto_condition", "auto_action", "flow_loop_retry",
    "business_hours_gate", "frequency_cap", "update_lead_field",
    "create_team_task", "subfunnel_call", "human_approval_gate",
    "ai_intent_sentiment", "ai_dynamic_copy", "ai_human_handoff",
    "ai_audio_transcript", "lead_round_robin",
}
TIPOS_DINHEIRO_RESULTADO = {
    "assisted_sale", "contract_won", "purchase", "subscription_mrr",
    "customer_active", "customer_vip", "commission_released",
    "contract_signed_kyc", "partial_payment", "customer_winback",
    "loyalty_cashback", "ecom_reorder",
}
TIPOS_DINHEIRO_RISCO = {
    "pix_generated", "subscription_overdue", "refund_chargeback",
    "payment_installments", "boleto_status", "payment_link_sent",
    "dunning_retry", "churn_request", "churn_confirmed", "chargeback_dispute",
    "antifraud_review", "b2b_invoice", "credit_approval",
}

ACENTOS = {
    "nao": "não", "configuracao": "configuração", "configuracoes": "configurações",
    "metrica": "métrica", "metricas": "métricas", "saida": "saída", "saidas": "saídas",
    "peca": "peça", "pecas": "peças", "dominio": "domínio", "dominios": "domínios",
    "pagina": "página", "paginas": "páginas", "trafego": "tráfego", "acao": "ação",
    "acoes": "ações", "operacao": "operação", "operacoes": "operações",
    "decisao": "decisão", "decisoes": "decisões", "condicao": "condição",
    "condicoes": "condições", "exclusao": "exclusão", "criterio": "critério",
    "criterios": "critérios", "publico": "público", "publicos": "públicos",
    "deposito": "depósito", "secao": "seção", "secoes": "seções",
    "instancia": "instância", "instancias": "instâncias", "tambem": "também",
    "proprio": "próprio", "propria": "própria", "provavel": "provável",
    "rapido": "rápido", "possivel": "possível", "compativel": "compatível",
    "especifico": "específico", "especifica": "específica", "especificos": "específicos",
    "alem": "além", "nucleo": "núcleo", "catalogo": "catálogo", "unico": "único",
    "unicos": "únicos", "generica": "genérica", "generico": "genérico", "mae": "mãe",
    "criacao": "criação", "proximo": "próximo", "proxima": "próxima",
    "responsavel": "responsável", "responsaveis": "responsáveis",
    "aquisicao": "aquisição", "atribuicao": "atribuição", "deduplicacao": "deduplicação",
    "validacao": "validação", "qualificacao": "qualificação", "apresentacao": "apresentação",
    "negociacao": "negociação", "recuperacao": "recuperação", "retencao": "retenção",
    "indicacao": "indicação", "avaliacao": "avaliação", "satisfacao": "satisfação",
    "ativacao": "ativação", "conversao": "conversão", "impressao": "impressão",
    "reuniao": "reunião", "reunioes": "reuniões", "sessao": "sessão", "sessoes": "sessões",
    "util": "útil", "visivel": "visível", "auditavel": "auditável", "testavel": "testável",
    "rastreavel": "rastreável", "conferivel": "conferível", "elegivel": "elegível",
    "automatico": "automático", "automatica": "automática", "tecnico": "técnico",
    "tecnica": "técnica", "juridico": "jurídico", "preco": "preço", "precos": "preços",
    "servico": "serviço", "servicos": "serviços", "negocio": "negócio",
    "anuncio": "anúncio", "anuncios": "anúncios", "conteudo": "conteúdo",
    "conteudos": "conteúdos", "numero": "número", "numeros": "números",
    "horario": "horário", "horarios": "horários", "calendario": "calendário",
    "relatorio": "relatório", "historico": "histórico", "duvida": "dúvida",
    "duvidas": "dúvidas", "objecao": "objeção", "objecoes": "objeções",
    "reacao": "reação", "reacoes": "reações", "interacao": "interação",
    "interacoes": "interações", "notificacao": "notificação", "notificacoes": "notificações",
    "comunicacao": "comunicação", "informacao": "informação", "organizacao": "organização",
    "automacao": "automação", "integracao": "integração", "personalizacao": "personalização",
    "segmentacao": "segmentação", "captacao": "captação", "contestacao": "contestação",
    "saude": "saúde", "codigo": "código", "codigos": "códigos", "analise": "análise",
    "diagnostico": "diagnóstico", "demonstracao": "demonstração", "bastao": "bastão",
    "comissao": "comissão", "comissoes": "comissões", "cobranca": "cobrança",
    "cobrancas": "cobranças", "inadimplencia": "inadimplência", "recorrencia": "recorrência",
    "experiencia": "experiência", "frequencia": "frequência", "sequencia": "sequência",
    "cadencia": "cadência", "audiencia": "audiência", "permanencia": "permanência",
    "ausencia": "ausência", "presenca": "presença", "orcamento": "orçamento",
    "lancamento": "lançamento", "logistica": "logística", "devolucao": "devolução",
    "reposicao": "reposição", "separacao": "separação", "emissao": "emissão",
    "solucao": "solução", "excecao": "exceção", "excecoes": "exceções",
    "midia": "mídia", "area": "área", "areas": "áreas", "so": "só", "ja": "já",
    "ate": "até", "apos": "após", "atraves": "através", "tras": "trás",
    "tres": "três", "mes": "mês", "meses": "meses", "esta": "está",
    "opcoes": "opções", "padrao": "padrão", "dimensoes": "dimensões",
    "evidencia": "evidência", "evidencias": "evidências", "leitura": "leitura",
    "assinatura": "assinatura", "reconhecivel": "reconhecível",
    "inspetor": "inspetor", "subtitle": "subtitle", "esforco": "esforço",
    "comecar": "começar", "comeca": "começa", "comecou": "começou",
    "faca": "faça", "fazer": "fazer", "fechar": "fechar", "conferir": "conferir",
    "minimo": "mínimo", "minimos": "mínimos", "maximo": "máximo", "maxima": "máxima",
    "otimo": "ótimo", "ultimo": "último", "ultima": "última", "primeiro": "primeiro",
    "segundo": "segundo", "terceiro": "terceiro", "conteudo": "conteúdo",
    "periodo": "período", "inicio": "início", "termino": "término",
    "calculo": "cálculo", "modulo": "módulo", "titulo": "título", "titulos": "títulos",
    "rotulo": "rótulo", "rotulos": "rótulos", "capitulo": "capítulo",
    "veiculo": "veículo", "veiculos": "veículos", "artigo": "artigo",
    "topico": "tópico", "topicos": "tópicos", "basico": "básico", "basica": "básica",
    "pratico": "prático", "pratica": "prática", "logica": "lógica", "logico": "lógico",
    "magico": "mágico", "unica": "única", "unicas": "únicas", "publica": "pública",
    "publicas": "públicas", "critico": "crítico", "critica": "crítica",
    "economico": "econômico", "historica": "histórica", "historico": "histórico",
    "tecnologia": "tecnologia", "estrategia": "estratégia", "estrategias": "estratégias",
    "politica": "política", "politicas": "políticas", "pratica": "prática",
    "dinamico": "dinâmico", "dinamica": "dinâmica", "estatico": "estático",
    "automatizada": "automatizada", "automatizado": "automatizado",
    "personalizado": "personalizado", "personalizada": "personalizada",
    "qualificado": "qualificado", "qualificada": "qualificada",
    "identificado": "identificado", "identificada": "identificada",
    "registrado": "registrado", "registrada": "registrada",
    "observado": "observado", "observada": "observada",
    "declarada": "declarada", "declarado": "declarado",
    "recomendado": "recomendado", "recomendada": "recomendada",
    "recomendados": "recomendados", "recomendadas": "recomendadas",
    "sao": "são", "entao": "então", "opcao": "opção", "alcancado": "alcançado",
    "alcancada": "alcançada", "conferiveis": "conferíveis", "auditaveis": "auditáveis",
    "possiveis": "possíveis", "elegiveis": "elegíveis", "compativeis": "compatíveis",
    "visiveis": "visíveis", "ha": "há", "vao": "vão", "relacao": "relação",
    "nivel": "nível", "medio": "médio", "media": "média", "silencio": "silêncio",
    "forca": "força", "avancar": "avançar", "avancadas": "avançadas",
    "avancos": "avanços", "conclusao": "conclusão", "formulario": "formulário",
    "intencao": "intenção", "consequencia": "consequência", "supressao": "supressão",
    "correcao": "correção", "definicao": "definição", "exportavel": "exportável",
    "exclusoes": "exclusões", "obrigatorios": "obrigatórios", "obrigatorio": "obrigatório",
    "cartao": "cartão", "expansao": "expansão", "renovacao": "renovação",
    "avaliacoes": "avaliações", "indicacoes": "indicações", "endereco": "endereço",
    "valido": "válido", "valida": "válida", "concluido": "concluído",
    "pos": "pós", "pre": "pré", "multi": "multi", "interacoes": "interações",
    "observavel": "observável", "confiavel": "confiável", "repeticao": "repetição",
    "promocao": "promoção", "atribuida": "atribuída", "atribuido": "atribuído",
    "deduplicado": "deduplicado", "deduplicada": "deduplicada",
    "identificadores": "identificadores", "conferiveis": "conferíveis",
    "operacional": "operacional", "comercial": "comercial", "financeiro": "financeiro",
    "financeira": "financeira", "recorrente": "recorrente", "recorrentes": "recorrentes",
}


def acentuar(texto):
    def trocar(match):
        palavra = match.group(0)
        corrigida = ACENTOS.get(palavra.lower())
        if not corrigida:
            return palavra
        if palavra.isupper():
            return corrigida.upper()
        if palavra[:1].isupper():
            return corrigida[:1].upper() + corrigida[1:]
        return corrigida
    return re.sub(r"[A-Za-zÀ-ÿ]+", trocar, texto)



def limpar(texto):
    if texto is None:
        return ""
    texto = str(texto)
    texto = texto.replace(TRAVESSAO_GIGANTE, ",").replace(TRAVESSAO_MEDIO, ",")
    texto = texto.replace("→", "para").replace("->", "para")
    texto = re.sub(r"\s+", " ", texto).strip()
    texto = re.sub(r"\s+([,.;:])", r"\1", texto)
    return acentuar(texto)


def sem_acento(texto):
    return "".join(
        c for c in unicodedata.normalize("NFKD", limpar(texto).lower())
        if not unicodedata.combining(c)
    )


def lista_pt(itens, limite=None):
    itens = [limpar(x) for x in itens if limpar(x)]
    if limite:
        itens = itens[:limite]
    if not itens:
        return ""
    if len(itens) == 1:
        return itens[0]
    return ", ".join(itens[:-1]) + " e " + itens[-1]


def dominio_limpo(no):
    dominio = limpar(no.get("dominioNoCatalogo") or no.get("dominio") or "")
    dominio = re.sub(r"^\d+\.\s*", "", dominio)
    dominio = re.sub(r"\s*\(\d+\)\s*$", "", dominio)
    dominio = re.sub(r"\s*\(Ciclo 100%\)\s*$", "", dominio)
    return dominio


def campos_config(no):
    prioridade_bloco = {
        "nodeSpec": 0,
        "whatsappConfig": 1,
        "whatsappConfig no inspetor": 1,
        "themeConfig": 2,
        "productId": 2,
        "metrics.avgTicket no inspetor": 2,
        "metrics de entregabilidade no inspetor": 2,
        "automationConfig": 2,
        "trafficConfig": 3,
        "sem campo especifico alem do comum": 9,
    }
    campos = []
    vistos = set()
    for bloco in no.get("camposConfigEspecificos") or []:
        nome_bloco = limpar(bloco.get("bloco"))
        for bruto in bloco.get("campos") or []:
            if isinstance(bruto, dict) and "key" in bruto:
                campo = {
                    "bloco": nome_bloco,
                    "chave": limpar(bruto.get("key")),
                    "rotulo": limpar(bruto.get("label") or bruto.get("key")),
                    "tipo": limpar(bruto.get("type")),
                    "opcoes": [limpar(x) for x in bruto.get("options") or []],
                    "padrao": bruto.get("defaultValue"),
                    "placeholder": limpar(bruto.get("placeholder")),
                    "sufixo": limpar(bruto.get("suffix")),
                    "condicao": limpar(bloco.get("condicao")),
                }
            elif isinstance(bruto, dict):
                chave = limpar(bruto.get("campo"))
                campo = {
                    "bloco": nome_bloco,
                    "chave": chave,
                    "rotulo": ROTULO_CAMPO_COMUM.get(chave, chave),
                    "tipo": "",
                    "opcoes": [],
                    "padrao": None,
                    "placeholder": "",
                    "sufixo": "",
                    "condicao": limpar(bruto.get("condicao") or bloco.get("condicao")),
                }
            else:
                chave = limpar(bruto)
                campo = {
                    "bloco": nome_bloco,
                    "chave": chave,
                    "rotulo": ROTULO_CAMPO_COMUM.get(chave, chave),
                    "tipo": "",
                    "opcoes": [],
                    "padrao": None,
                    "placeholder": "",
                    "sufixo": "",
                    "condicao": limpar(bloco.get("condicao")),
                }
            assinatura = (campo["chave"], campo["rotulo"])
            if assinatura in vistos:
                continue
            vistos.add(assinatura)
            campo["prioridade"] = prioridade_bloco.get(nome_bloco, 4)
            campo["significado"] = SIGNIFICADO_CAMPO.get(
                campo["chave"],
                "valor real de " + campo["rotulo"].lower() + " nesta operacao",
            )
            campos.append(campo)
    campos.sort(key=lambda c: c["prioridade"])
    return campos


def campos_especificos(no):
    return [
        c for c in campos_config(no)
        if c["bloco"] not in ("trafficConfig", "sem campo especifico alem do comum")
    ]


def descrever_campo(campo, detalhe=False):
    texto = campo["rotulo"] + " (`" + campo["chave"] + "`)"
    extras = []
    if detalhe and campo["opcoes"]:
        extras.append("opcoes do spec: " + lista_pt(campo["opcoes"], limite=6))
    if detalhe and campo["padrao"] is not None:
        extras.append("padrao falso do spec: " + limpar(campo["padrao"]))
    if detalhe and campo["placeholder"]:
        extras.append("placeholder de exemplo: " + campo["placeholder"])
    if detalhe and campo["sufixo"]:
        extras.append("unidade: " + campo["sufixo"])
    if extras:
        texto += " (" + "; ".join(extras) + ")"
    return texto


def frase_campos(no, limite=4, detalhe=False):
    especificos = campos_especificos(no)
    if especificos:
        return lista_pt(
            [descrever_campo(c, detalhe=detalhe) for c in especificos[:limite]]
        )
    config_lida = no.get("templateVisual", {}).get("configLidaNoCard") or []
    if config_lida:
        return (
            "sem campo especifico no inspetor alem do comum, entao a prova fica em "
            + lista_pt(config_lida, limite=4)
            + " e na peca real ligada ao card"
        )
    return "sem campo especifico no inspetor alem do comum, entao a prova fica na peca real ligada ao card"


def frase_trafego(no):
    chaves = {c["chave"] for c in campos_config(no)}
    if {"utmSource", "utmCampaign", "cpc", "ctr"} <= chaves:
        return (
            "Como é categoria traffic, o inspetor tambem cria trafficConfig com "
            "utmSource, utmCampaign, cpc e ctr. O card lê utmCampaign no visual, "
            "mas utmSource nao aparece nesse bloco do inspetor."
        )
    return ""


def papel_do_card(no):
    tipo = no["type"]
    dominio = sem_acento(dominio_limpo(no))
    texto = sem_acento(" ".join([
        tipo, no.get("label", ""), no.get("shortDesc", ""), dominio,
        str(no.get("templateVisual", {}).get("kind") or ""),
        str(no.get("templateVisual", {}).get("badgeTag") or ""),
    ]))
    if tipo.startswith(("meta_bm", "meta_waba", "meta_wa_chip", "meta_hsm",
                        "meta_health", "meta_failover", "meta_error",
                        "meta_warmup", "meta_quarantine")):
        return "infra_meta"
    if "rastreamento" in dominio or tipo in {
        "pixel_browser_event", "capi_server_event", "utm_shortlink",
        "lgpd_consent", "suppression_list", "data_enrichment",
        "profile_dedupe", "heatmap_replay", "crm_tag", "webhook_out",
        "webhook_source",
    }:
        return "rastreamento"
    if "ia, agentes" in dominio or tipo.startswith("ai_") or tipo in TIPOS_LOGICA and "automacao" in dominio:
        return "ia_automacao" if tipo.startswith("ai_") or "ia, agentes" in dominio else "logica"
    if "lancamento" in dominio or tipo.startswith("launch_") or tipo in {
        "offer_lot_change", "offer_sold_out", "coupon_expired",
        "webinar_reg", "webinar_live", "ig_live", "youtube_live",
    }:
        return "lancamento"
    if "pos-venda" in dominio or tipo.startswith("cs_"):
        return "cs"
    if "e-mail marketing" in dominio or tipo.startswith("email_"):
        return "email_evento"
    if "e-commerce" in dominio or tipo.startswith("ecom_"):
        return "ecommerce_ops"
    if tipo in TIPOS_DINHEIRO_RISCO:
        return "dinheiro_risco"
    if tipo in TIPOS_DINHEIRO_RESULTADO:
        return "dinheiro_resultado"
    if "pagamento, financeiro" in dominio or tipo.startswith("saas_"):
        return "saas"
    if tipo in TIPOS_ESTRUTURA:
        return "estrutura_meta"
    if tipo in TIPOS_PUBLICO:
        return "publico"
    if tipo in TIPOS_DISPARO:
        return "disparo"
    if tipo in TIPOS_CONVERSA:
        return "conversa"
    if tipo in TIPOS_NEGATIVOS:
        return "reacao_negativa"
    if tipo in TIPOS_POSITIVOS:
        return "reacao_positiva"
    if tipo in TIPOS_LOGICA or "condicoes" in dominio or "logica, score" in dominio:
        return "logica"
    if "ciclo de vida" in dominio or tipo.startswith("lead_") or tipo.startswith("customer_"):
        return "ciclo_vida"
    if "reacoes" in dominio:
        return "reacao_negativa" if any(x in texto for x in ["bloque", "spam", "objec", "depois"]) else "reacao_positiva"
    if no.get("categoria") == "page":
        if tipo in {"checkout", "order_bump", "upsell", "downsell", "ecommerce_cart",
                    "product_pdp", "pricing_table", "preorder_reserve",
                    "promo_wheel_page", "saas_paywall_limit"}:
            return "checkout_oferta"
        if tipo in {"optin", "quiz_interactive", "calendar_booking", "application",
                    "vip_group_page", "webinar_reg", "interactive_simulator",
                    "multistep_form", "waitlist_page", "lead_magnet_download"}:
            return "pagina_captura"
        if tipo in {"vsl", "landing", "presell", "home_page", "category_page"}:
            return "pagina_venda"
        return "pagina_conteudo"
    if no.get("categoria") == "sales":
        return "comercial_humano"
    if no.get("categoria") == "traffic":
        return "fonte_trafego"
    if no.get("categoria") == "action":
        return "evento"
    return "evento"


def tokens(texto):
    stop = {
        "de", "da", "do", "das", "dos", "e", "ou", "para", "com", "sem",
        "no", "na", "nos", "nas", "ao", "a", "o", "um", "uma", "por",
    }
    return {
        t for t in re.findall(r"[a-z0-9]+", sem_acento(texto))
        if len(t) > 2 and t not in stop
    }


def vizinho_confundivel(no, nos):
    meus = tokens(no["label"] + " " + no["shortDesc"] + " " + no["type"].replace("_", " "))
    melhor = None
    melhor_pontos = -1
    for outro in nos:
        if outro["type"] == no["type"]:
            continue
        dele = tokens(outro["label"] + " " + outro["shortDesc"] + " " + outro["type"].replace("_", " "))
        pontos = len(meus & dele) * 10
        if outro.get("dominioNoCatalogo") == no.get("dominioNoCatalogo"):
            pontos += 7
        if outro.get("categoria") == no.get("categoria"):
            pontos += 4
        tv_meu = no.get("templateVisual", {})
        tv_dele = outro.get("templateVisual", {})
        if tv_meu.get("kind") and tv_meu.get("kind") == tv_dele.get("kind"):
            pontos += 5
        if tv_meu.get("templateVisual") == tv_dele.get("templateVisual"):
            pontos += 3
        if outro.get("origem") == no.get("origem"):
            pontos += 1
        if pontos > melhor_pontos or (
            pontos == melhor_pontos and outro["indiceCatalogo"] < melhor["indiceCatalogo"]
        ):
            melhor = outro
            melhor_pontos = pontos
    return melhor


def mapa_titulos_blocos(nos):
    mapa = {}
    for no in nos:
        for uso in no.get("usoEmBlocos") or []:
            mapa[uso["blockId"]] = limpar(uso.get("blockTitle") or uso["blockId"])
    return mapa


def blocos_recomendados(no, mapa_blocos):
    return [
        mapa_blocos.get(bloco, bloco.replace("_", " ")) + " (`" + bloco + "`)"
        for bloco in no.get("blocosRecomendadosAposEsteNo") or []
    ]


def evidencia_uso(no):
    templates = no.get("usoEmTemplates") or []
    blocos = no.get("usoEmBlocos") or []
    partes = []
    if templates:
        descricoes = []
        for uso in templates:
            metricas = uso.get("metricsInstancia") or {}
            descricoes.append(
                limpar(uso.get("labelInstancia"))
                + " em " + limpar(uso.get("templateId"))
                + ", posicao " + str(uso.get("indiceNoTemplate"))
                + ", com metrics de instancia visitors=" + str(metricas.get("visitors"))
                + ", conversions=" + str(metricas.get("conversions"))
                + ", conversionRate=" + str(metricas.get("conversionRate"))
                + ", cost=" + str(metricas.get("cost"))
                + ", revenue=" + str(metricas.get("revenue"))
            )
        partes.append(
            "Aparece em template como " + "; ".join(descricoes)
            + ". Essas metrics sao da instancia do template, nao prova de operacao real."
        )
    else:
        partes.append(
            "Nao aparece em nenhum usoEmTemplates do catalogo bruto, entao template nao pode ser citado como prova deste card."
        )
    if blocos:
        descricoes = []
        for uso in blocos:
            descricoes.append(
                limpar(uso.get("labelInstancia"))
                + " no bloco " + limpar(uso.get("blockTitle"))
                + " (`" + limpar(uso.get("blockId")) + "`, chave " + limpar(uso.get("key")) + ")"
            )
        partes.append("Aparece em bloco como " + "; ".join(descricoes) + ".")
    else:
        partes.append(
            "Nao aparece em nenhum usoEmBlocos do catalogo bruto, entao o uso precisa nascer da operacao real, nao de bloco pronto."
        )
    return " ".join(partes)


def frase_spec(no):
    spec = no.get("specEstendido")
    tv = no.get("templateVisual") or {}
    if spec:
        return (
            "specEstendido kind " + limpar(spec.get("kind"))
            + ", badge " + limpar(spec.get("badgeTag"))
            + ", tom " + limpar(spec.get("accentTone"))
            + ", " + str(spec.get("qtdCampos")) + " campos no spec, card de "
            + str(spec.get("width")) + " por " + str(spec.get("height"))
        )
    anatomia = tv.get("anatomiaPagina") or {}
    if anatomia:
        return (
            "sem specEstendido, com anatomia de pagina " + limpar(anatomia.get("id"))
            + " e template " + limpar(tv.get("templateVisual"))
        )
    return "sem specEstendido, com template " + limpar(tv.get("templateVisual"))


def frase_visual(no):
    tv = no.get("templateVisual") or {}
    metricas = lista_pt(tv.get("metricasExibidasNoCard") or [])
    config = lista_pt(tv.get("configLidaNoCard") or [])
    partes = [
        "Template visual " + limpar(tv.get("templateVisual"))
        + " para " + no["label"] + " (`" + no["type"] + "`), no dominio "
        + dominio_limpo(no) + ".",
        "O card exibe " + metricas + ".",
        "O card le config de " + config + ".",
        "Leitura estrutural: " + frase_spec(no) + ".",
    ]
    anatomia = tv.get("anatomiaPagina") or {}
    if anatomia.get("nota"):
        partes.append(
            "Atencao visual: " + limpar(anatomia["nota"])
            + ". A capa desenhada pode parecer pagina de captura mesmo quando o card e outro tipo de pagina."
        )
    if tv.get("rendererEstendidoInalcancavelPorEsteCaminho"):
        partes.append(
            "O renderer estendido dedicado existe no spec, mas NodeCardBody captura este tipo antes, no ramo de pagina. Nao prometa a capa do renderer dedicado sem conferir a tela real."
        )
    if tv.get("templateVisual") == "extended_preview":
        partes.append(
            "Como o template e extended_preview, badge, tom e campos do spec ajudam a reconhecer o card, mas nao provam que a operacao existe."
        )
    return " ".join(partes)


def frase_defaults_fake(no):
    metricas = no.get("metricas") or {}
    criacao = metricas.get("criacaoEmBuildNewNode") or {}
    partes = [
        "defaultConversionRate=" + str(metricas.get("defaultConversionRate")) + "%",
        "visitors=" + str(criacao.get("visitors")),
        "conversions=" + str(criacao.get("conversions")),
        "conversionRate=" + str(criacao.get("conversionRate")) + "%",
        "cost=" + str(criacao.get("cost")),
        "revenue=" + str(criacao.get("revenue")),
    ]
    for chave in ("avgTicket", "openRate", "clickRate"):
        valor = criacao.get(chave)
        partes.append(chave + "=" + ("nao criado" if valor is None else str(valor)))
    return ", ".join(partes)


def frase_dashboard(no):
    dashboard = (no.get("metricas") or {}).get("dashboard") or {}
    entradas = []
    if dashboard.get("entraTotalTraffic") is True or str(dashboard.get("entraTotalTraffic", "")).startswith("sim"):
        entradas.append("soma em totalTraffic por categoria traffic")
    elif dashboard.get("entraTotalTraffic"):
        entradas.append("so soma em totalTraffic se nao tiver aresta de entrada")
    if dashboard.get("entraTotalLeads"):
        entradas.append("entra em totalLeads")
    if dashboard.get("entraTotalPurchases"):
        entradas.append("entra em totalPurchases")
    if dashboard.get("entraTotalRevenue"):
        entradas.append("entra em totalRevenue")
    if not entradas:
        entradas.append("nao entra nos totais de leads, compras ou receita do dashboard")
    return lista_pt(entradas)


def metrica_principal(no, papel):
    tv = no.get("templateVisual") or {}
    exibidas = " ".join(tv.get("metricasExibidasNoCard") or [])
    chaves = {c["chave"] for c in campos_config(no)}
    if "deliveryRate" in exibidas or "metrics.deliveryRate" in chaves:
        return "entrega, bounce e opt-out antes de abertura, clique ou resposta"
    if "openRate" in exibidas:
        return "abertura e clique sobre entregues, separados de resposta e compra"
    if "trafficConfig.cpc" in exibidas or "trafficConfig.ctr" in exibidas:
        return "CTR e CPC da peca, ligados ao volume que chega ao destino"
    if "showRate" in exibidas or "themeConfig.showRate" in chaves:
        return "comparecimento e duracao da call, separados de agendamento e fechamento"
    if "avgTicket" in exibidas or "metrics.avgTicket" in chaves or no.get("flags", {}).get("isRevenue"):
        return "receita confirmada e ticket medio, separados de clique, checkout iniciado e promessa"
    if papel in ("reacao_negativa", "dinheiro_risco"):
        return "taxa do evento ruim sobre a etapa anterior e recuperacao depois da acao corretiva"
    if papel in ("logica", "rastreamento", "infra_meta", "ia_automacao"):
        return "quantidade que entra, quantidade que sai certa e erro ou perda da regra"
    return "visitors como denominador e conversionRate como passagem para a proxima etapa nomeada"


def flags_texto(no):
    flags = no.get("flags") or {}
    ativas = []
    if flags.get("isWhatsApp"):
        ativas.append("isWhatsApp")
    if flags.get("isDispatch"):
        ativas.append("isDispatch")
    if flags.get("isRevenue"):
        ativas.append("isRevenue")
    if ativas:
        return "Flags declaradas no catalogo: " + lista_pt(ativas) + "."
    return "Nenhuma flag isWhatsApp, isDispatch ou isRevenue declarada neste item do catalogo."


def frase_paleta(no):
    partes = []
    for grupo in no.get("paleta") or []:
        secoes = lista_pt(grupo.get("sections") or [])
        texto = limpar(grupo.get("groupTitle")) + " (`" + limpar(grupo.get("groupId")) + "`)"
        if secoes:
            texto += ", secao " + secoes
        partes.append(texto)
    return lista_pt(partes) or "sem grupo de paleta registrado"


def frase_dimensoes(no):
    dimensoes = no.get("dimensoesCard") or {}
    return str(dimensoes.get("width")) + " por " + str(dimensoes.get("height"))


def frase_uso_contagem(no):
    templates = len(no.get("usoEmTemplates") or [])
    blocos = len(no.get("usoEmBlocos") or [])
    return (
        str(templates) + (" instancia em templates e " if templates == 1 else " instancias em templates e ")
        + str(blocos) + (" instancia em blocos no bruto" if blocos == 1 else " instancias em blocos no bruto")
    )


def frase_paleta_curta(no):
    partes = []
    for grupo in no.get("paleta") or []:
        secoes = lista_pt(grupo.get("sections") or [])
        texto = "`" + limpar(grupo.get("groupId")) + "`"
        if secoes:
            texto += " (" + secoes + ")"
        partes.append(texto)
    return lista_pt(partes) or "sem grupo de paleta registrado"


def frase_assinatura_operacional(no, mapa_blocos):
    return (
        "paleta " + frase_paleta_curta(no)
        + "; leitura visual " + frase_spec(no)
        + "; card de " + frase_dimensoes(no)
        + "; uso registrado: " + frase_uso_contagem(no)
        + "; saidas recomendadas: "
        + lista_pt(["`" + bloco + "`" for bloco in no.get("blocosRecomendadosAposEsteNo") or []])
    )


def travas_do_card(no, papel_info, mapa_blocos):
    especificos = campos_especificos(no)
    travas = []
    if especificos:
        travas.append(
            "Preencher " + frase_campos(no, limite=5)
            + " com valor da operacao real. Placeholder, opção padrão e exemplo do spec nao contam como configuracao."
        )
    else:
        travas.append(
            "Sem campo especifico alem do comum, ligar a peca real e escrever no subtitle o sinal exato: "
            + limpar(no["shortDesc"]) + "."
        )
    trava_papel = papel_info["trava"]
    travas.append(trava_papel[:1].upper() + trava_papel[1:] + " para " + no["label"] + ".")
    flags = no.get("flags") or {}
    if flags.get("isWhatsApp"):
        travas.append(
            "Flag isWhatsApp ativa: dono, janela de 24 horas, prazo de follow-up e proximo passo precisam estar no whatsappConfig ou no registro da conversa."
        )
    if flags.get("isDispatch"):
        travas.append(
            "Flag isDispatch ativa: lote, consentimento, mensagem aprovada, opt-out e dono do retorno travam o envio."
        )
    if flags.get("isRevenue"):
        travas.append(
            "Flag isRevenue ativa: valor so entra com prova financeira, produto ligado e origem conciliada."
        )
    travas.append(
        "Zerar ou substituir os defaults falsos antes de ler resultado: "
        + frase_defaults_fake(no) + "."
    )
    recomendados = blocos_recomendados(no, mapa_blocos)
    travas.append(
        "Saida precisa apontar para bloco ou etapa compativel. Recomendados após este nó: "
        + lista_pt(recomendados) + "."
    )
    if not (no.get("usoEmTemplates") or no.get("usoEmBlocos")):
        travas.append(
            "Sem uso em template nem bloco no bruto: nao vender como fluxo pronto. Criar so com peca, dono e metrica reais."
        )
    tv = no.get("templateVisual") or {}
    if tv.get("rendererEstendidoInalcancavelPorEsteCaminho"):
        travas.append(
            "Conferir a capa real na tela: o renderer estendido deste tipo não é alcançado pelo caminho atual do NodeCardBody."
        )
    elif (tv.get("anatomiaPagina") or {}).get("nota"):
        travas.append(
            "Conferir a capa real na tela: a anatomia cai no fallback de optin e pode enganar a leitura do card."
        )
    else:
        travas.append(
            "Template " + limpar(tv.get("templateVisual"))
            + " é leitura visual, não prova. A prova é a peça ligada e o dado observado."
        )
    return [limpar(t) for t in travas]


def montar_item(no, nos, mapa_blocos):
    papel = papel_do_card(no)
    info = PAPEIS[papel]
    vizinho = vizinho_confundivel(no, nos)
    dominio = dominio_limpo(no)
    campos = frase_campos(no, limite=4)
    campos_detalhe = frase_campos(no, limite=6, detalhe=True)
    recomendados = lista_pt(blocos_recomendados(no, mapa_blocos))
    uso = evidencia_uso(no)
    visual = frase_visual(no) + " Paleta: " + frase_paleta(no) + ". Dimensoes: " + frase_dimensoes(no) + ". Config especifica que a capa precisa refletir: " + campos + ". Saidas recomendadas: " + recomendados + "."
    defaults = frase_defaults_fake(no)
    indice = no["indiceCatalogo"]

    aberturas_usar = [
        "Use " + no["label"] + " (`" + no["type"] + "`) quando " + info["gatilho"] + ".",
        "Este card entra quando " + info["gatilho"] + ", e o nome disso no funil e " + no["label"] + " (`" + no["type"] + "`).",
        "A hora de criar " + no["label"] + " (`" + no["type"] + "`) e quando " + info["gatilho"] + ".",
        "Coloque " + no["label"] + " (`" + no["type"] + "`) no canvas somente quando " + info["gatilho"] + ".",
    ]
    quando_usar = " ".join([
        aberturas_usar[indice % len(aberturas_usar)],
        "No dominio " + dominio + ", o sinal que separa este card dos vizinhos é: " + limpar(no["shortDesc"]) + ".",
        "A configuração que precisa existir é " + campos + ".",
        flags_texto(no),
        "Depois dele, os blocos recomendados no bruto são " + recomendados + ".",
    ])

    quando_nao_usar = " ".join([
        "Nao use " + no["label"] + " para " + info["abuso"] + ".",
        "Tambem nao use como substituto de " + vizinho["label"] + " (`" + vizinho["type"] + "`), cujo sinal é: " + limpar(vizinho["shortDesc"]) + ".",
        "Se o fato real nao for \"" + limpar(no["shortDesc"]) + "\", este card esta errado mesmo estando no dominio " + dominio + ".",
        "Sem " + campos + ", ele vira desenho de " + info["nome"] + " sem operacao por tras.",
        "A assinatura que precisa bater é " + frase_assinatura_operacional(no, mapa_blocos) + ". Se a operacao nao bate com essa assinatura, escolha outro card.",
    ])

    entrada = " ".join([
        "Recebe " + info["entrada"] + ".",
        "Para " + no["label"] + ", a entrada precisa provar este fato: " + limpar(no["shortDesc"]) + ".",
        "Antes de contar volume, confira " + campos + ".",
        "Origem do card: " + limpar(no["origem"]) + ", categoria " + limpar(no["categoriaLabel"]) + " (`" + limpar(no["categoria"]) + "`), dominio " + dominio + ".",
        "A entrada tambem precisa ser reconhecivel na paleta " + frase_paleta(no) + " e na leitura " + frase_spec(no) + ", com uso registrado de " + frase_uso_contagem(no) + ".",
        "Ela so entra se puder sair para um destino compativel: " + recomendados + ". Entrada sem saída possível é enfeite no canvas.",
    ])

    saida = " ".join([
        "Entrega " + info["saida"] + ".",
        "No caso de " + no["label"] + ", a saida boa preserva o contexto de \"" + limpar(no["shortDesc"]) + "\" e nomeia o proximo dono ou bloco.",
        "Blocos recomendados após este nó no catálogo bruto: " + recomendados + ".",
        "Se a pessoa nao avancar, a saida precisa ser espera com prazo, resgate, supressao ou perda classificada, nao silencio dentro do card.",
        "A saida so fecha quando o destino recebe a config " + campos + " e o contexto da paleta " + frase_paleta(no) + ". Uso atual registrado: " + frase_uso_contagem(no) + ".",
    ])

    metrica = " ".join([
        "A métrica que move " + no["label"] + " é " + metrica_principal(no, papel) + ".",
        "Leitura do papel: " + info["metrica"] + ".",
        "No card, metricasExibidasNoCard são " + lista_pt(no["templateVisual"].get("metricasExibidasNoCard") or []) + ", e configLidaNoCard é " + lista_pt(no["templateVisual"].get("configLidaNoCard") or []) + ".",
        "Defaults falsos de criacao: " + defaults + ". Troque por dado observado antes de decidir verba, prioridade ou fechamento.",
        "No dashboard, este nó " + frase_dashboard(no) + ".",
        "Cruze o numero com a config " + campos + ", com a paleta " + frase_paleta(no) + " e com as saidas recomendadas " + recomendados + ". Sem esse cruzamento, a taxa vira numero solto.",
    ])

    peca = " ".join([
        "Peça ligada: " + info["peca"] + ".",
        "Para " + no["label"] + ", a peca precisa mostrar \"" + limpar(no["shortDesc"]) + "\" sem depender do desenho do template " + limpar(no["templateVisual"].get("templateVisual")) + ".",
        "Campos que amarram a peca ao card: " + campos_detalhe + ".",
        frase_trafego(no) or "Se nao houver peca real, marque estado honesto sem capa e nao invente print, URL, mensagem ou comprovante.",
        "Arquive a peca junto da assinatura operacional: " + frase_assinatura_operacional(no, mapa_blocos) + ".",
    ])

    especificos = campos_especificos(no)
    if especificos:
        campo_critico = especificos[0]
        detalhe_erro = (
            "O erro mais provável é deixar " + descrever_campo(campo_critico, detalhe=True)
            + " no padrao, no placeholder ou vazio, e ainda assim ler o card como operacao pronta."
        )
    else:
        detalhe_erro = (
            "O erro mais provável é confiar no subtitle e na capa do template, porque nao ha campo especifico alem do comum para provar \"" + limpar(no["shortDesc"]) + "\"."
        )
    tv = no.get("templateVisual") or {}
    if tv.get("rendererEstendidoInalcancavelPorEsteCaminho"):
        detalhe_visual = "Agrava o erro prometer a capa do renderer estendido, que não é alcançado por este caminho do NodeCardBody."
    elif (tv.get("anatomiaPagina") or {}).get("nota"):
        detalhe_visual = "Agrava o erro ler a anatomia fallback de optin como se fosse a pagina real deste tipo."
    else:
        detalhe_visual = "Agrava o erro tratar o template " + limpar(tv.get("templateVisual")) + " como prova da operacao."
    erro = " ".join([
        "Erro proprio de " + no["label"] + ": " + info["erro"] + ".",
        detalhe_erro,
        "Outro erro é ler defaultConversionRate=" + str(no["metricas"].get("defaultConversionRate")) + "% como resultado observado de \"" + limpar(no["shortDesc"]) + "\".",
        detalhe_visual,
        "Confundir com " + vizinho["label"] + " (`" + vizinho["type"] + "`) tambem quebra a leitura, porque o vizinho representa: " + limpar(vizinho["shortDesc"]) + ".",
        "O teste rápido é conferir se paleta, config e saida batem: " + frase_assinatura_operacional(no, mapa_blocos) + ".",
    ])

    configuracao = " ".join([
        "Configuracao que prova " + no["label"] + ": " + campos_detalhe + ".",
        "Blocos de config no bruto: " + lista_pt(sorted({limpar(b.get("bloco")) for b in no.get("camposConfigEspecificos") or []})) + ".",
        frase_trafego(no),
        "Estrutura: " + frase_spec(no) + ".",
        flags_texto(no),
        "Paleta: " + frase_paleta(no) + ". Dimensoes do card: " + frase_dimensoes(no) + ". Uso registrado: " + frase_uso_contagem(no) + ". Saidas recomendadas: " + recomendados + ".",
    ]).strip()

    evidencia = " ".join([
        "Evidencia de uso de " + no["label"] + " (`" + no["type"] + "`): " + uso,
        "Blocos recomendados depois dele: " + recomendados + ".",
        "Dominio " + dominio + ", sinal \"" + limpar(no["shortDesc"]) + "\".",
        "Identidade conferida para nao misturar instancia de outro card: config " + campos + "; " + frase_assinatura_operacional(no, mapa_blocos) + "; defaults falsos " + defaults + ".",
    ])

    item = {
        "indiceCatalogo": indice,
        "type": no["type"],
        "label": no["label"],
        "shortDesc": no["shortDesc"],
        "categoria": no["categoria"],
        "categoriaLabel": no["categoriaLabel"],
        "origem": no["origem"],
        "dominio": dominio,
        "dominioNoCatalogo": no["dominioNoCatalogo"],
        "papelOperacional": papel,
        "quandoUsar": limpar(quando_usar),
        "quandoNaoUsar": limpar(quando_nao_usar),
        "entrada": limpar(entrada),
        "saida": limpar(saida),
        "metricaQueMove": limpar(metrica),
        "pecaLigada": limpar(peca),
        "erroComum": limpar(erro),
        "travas": travas_do_card(no, info, mapa_blocos),
        "configuracaoQueProva": limpar(configuracao),
        "leituraVisualDoCard": limpar(visual),
        "evidenciaEmTemplatesEBlocos": limpar(evidencia),
        "vizinhoConfundivel": {
            "type": vizinho["type"],
            "label": vizinho["label"],
            "shortDesc": vizinho["shortDesc"],
        },
        "flags": no.get("flags"),
        "camposConfigEspecificos": no.get("camposConfigEspecificos"),
        "camposConfig": no.get("camposConfigEspecificos"),
        "templateVisual": no.get("templateVisual"),
        "templateVisualNome": tv.get("templateVisual"),
        "metricasDefaultsFake": {
            "defaultConversionRate": no["metricas"].get("defaultConversionRate"),
            "criacaoEmBuildNewNode": no["metricas"].get("criacaoEmBuildNewNode"),
            "dashboard": no["metricas"].get("dashboard"),
            "aviso": "Default de criação e template. Não é dado observado.",
        },
        "metricas": no.get("metricas"),
        "blocosRecomendadosAposEsteNo": no.get("blocosRecomendadosAposEsteNo"),
        "usoEmTemplates": no.get("usoEmTemplates"),
        "usoEmBlocos": no.get("usoEmBlocos"),
        "specEstendido": no.get("specEstendido"),
        "paleta": no.get("paleta"),
        "dimensoesCard": no.get("dimensoesCard"),
        "dimensoes": no.get("dimensoesCard"),
        "icone": no.get("icone"),
        "fontes": no.get("fontes"),
        "fonte": no.get("fontes"),
    }
    return item


def texto_campo(item, campo):
    valor = item[campo]
    if isinstance(valor, list):
        return " | ".join(limpar(x) for x in valor)
    return limpar(valor)


def texto_residual(item, campo):
    texto = texto_campo(item, campo)
    for trecho in (item["label"], item["type"], item["shortDesc"], limpar(item["shortDesc"])):
        if trecho:
            texto = re.sub(re.escape(trecho), " ", texto, flags=re.IGNORECASE)
    texto = re.sub(r"[^0-9A-Za-zÀ-ÿ%]+", " ", texto)
    return re.sub(r"\s+", " ", texto).strip().lower()


def prova_unicidade(itens):
    campos = {}
    for campo in CAMPOS_TEXTO:
        textos = [texto_campo(item, campo) for item in itens]
        residuais = [texto_residual(item, campo) for item in itens]
        contagem = collections.Counter(textos)
        duplicados = [
            {"texto": texto, "quantidade": qtd}
            for texto, qtd in contagem.items() if qtd > 1
        ]
        campos[campo] = {
            "total": len(textos),
            "textosUnicos": len(set(textos)),
            "percentualUnico": round(100 * len(set(textos)) / len(textos), 2),
            "textosUnicosResiduaisSemLabelTypeShortDesc": len(set(residuais)),
            "percentualUnicoResidual": round(100 * len(set(residuais)) / len(residuais), 2),
            "duplicados": duplicados[:10],
            "vazios": sum(1 for texto in textos if not texto),
            "menorTextoCaracteres": min(len(texto) for texto in textos),
            "maiorTextoCaracteres": max(len(texto) for texto in textos),
        }
    return campos


def cobertura_fontes(nos, itens):
    return {
        "totalCards": len(nos),
        "tiposUnicos": len({no["type"] for no in nos}),
        "labelsUnicos": len({no["label"] for no in nos}),
        "shortDescUnicos": len({no["shortDesc"] for no in nos}),
        "nucleo": sum(1 for no in nos if no["origem"] == "nucleo"),
        "estendidos": sum(1 for no in nos if no["origem"] == "estendido"),
        "categorias": dict(collections.Counter(no["categoria"] for no in nos)),
        "dominios": len({no["dominioNoCatalogo"] for no in nos}),
        "comCamposConfigEspecificos": sum(
            1 for no in nos if campos_especificos(no)
        ),
        "semCampoEspecificoAlemDoComum": sum(
            1 for no in nos if not campos_especificos(no)
        ),
        "camposNodeSpecTotal": sum(
            1
            for no in nos
            for bloco in no.get("camposConfigEspecificos") or []
            if bloco.get("bloco") == "nodeSpec"
            for _ in bloco.get("campos") or []
        ),
        "comTemplateVisual": sum(1 for no in nos if no.get("templateVisual")),
        "comMetricasExibidasNoCard": sum(
            1 for no in nos if no["templateVisual"].get("metricasExibidasNoCard")
        ),
        "comConfigLidaNoCard": sum(
            1 for no in nos if no["templateVisual"].get("configLidaNoCard")
        ),
        "comDefaultsFakeDeMetricas": sum(
            1 for no in nos if no.get("metricas", {}).get("criacaoEmBuildNewNode")
        ),
        "comBlocosRecomendadosAposEsteNo": sum(
            1 for no in nos if no.get("blocosRecomendadosAposEsteNo")
        ),
        "comUsoEmTemplates": sum(1 for no in nos if no.get("usoEmTemplates")),
        "instanciasEmTemplates": sum(len(no.get("usoEmTemplates") or []) for no in nos),
        "comUsoEmBlocos": sum(1 for no in nos if no.get("usoEmBlocos")),
        "instanciasEmBlocos": sum(len(no.get("usoEmBlocos") or []) for no in nos),
        "comSpecEstendido": sum(1 for no in nos if no.get("specEstendido")),
        "rendererEstendidoInalcancavel": sum(
            1 for no in nos
            if no["templateVisual"].get("rendererEstendidoInalcancavelPorEsteCaminho")
        ),
        "anatomiaPaginaFallbackOptin": sum(
            1 for no in nos
            if (no["templateVisual"].get("anatomiaPagina") or {}).get("nota")
        ),
        "papeisOperacionais": dict(collections.Counter(item["papelOperacional"] for item in itens)),
    }


def gerar_md(itens, prova):
    linhas = [
        "# Catálogo de uso dos cards Vektor",
        "",
        "266 tipos reconciliados: 98 do núcleo e 168 estendidos. Categorias: traffic 67, action 115, sales 45 e page 39.",
        "",
        "Regra mãe: card só existe se move pessoa, dinheiro ou decisão. Template visual não é dado real. Default de criação não é resultado. Capa real ou estado honesto sem capa. Dono e próximo passo sempre.",
        "",
        "Este catálogo foi regerado de catalogo-bruto.json usando, por card, shortDesc, domínio, camposConfigEspecificos, templateVisual com metricasExibidasNoCard e configLidaNoCard, defaults falsos de métricas, blocosRecomendadosAposEsteNo, usoEmTemplates, usoEmBlocos e specEstendido quando existe.",
        "",
        "## Prova de textos únicos por campo",
        "",
        "| Campo | Textos únicos | Total | Únicos sem label, type e shortDesc |",
        "| --- | ---: | ---: | ---: |",
    ]
    for campo in CAMPOS_TEXTO:
        dados = prova["camposTexto"][campo]
        linhas.append(
            "| " + campo + " | " + str(dados["textosUnicos"]) + " | "
            + str(dados["total"]) + " | "
            + str(dados["textosUnicosResiduaisSemLabelTypeShortDesc"]) + " |"
        )
    linhas += [
        "",
        "A prova completa fica em PROVA-USO-ESPECIFICO.json. A coluna residual retira label, type e shortDesc antes de contar, para não aprovar frase genérica com nome trocado.",
        "",
    ]
    for item in itens:
        linhas += [
            "## " + item["label"] + " · `" + item["type"] + "`",
            "",
            "Categoria: " + item["categoriaLabel"] + " (`" + item["categoria"] + "`). Origem: "
            + ("núcleo" if item["origem"] == "nucleo" else item["origem"])
            + ". Domínio: " + item["dominio"]
            + ". Papel operacional: " + acentuar(item["papelOperacional"].replace("_", " "))
            + ". Template visual: " + limpar(item["templateVisualNome"]) + ".",
            "",
            "Sinal do catálogo: " + item["shortDesc"] + ".",
            "",
            "Quando usar: " + item["quandoUsar"],
            "",
            "Quando não usar: " + item["quandoNaoUsar"],
            "",
            "Entrada: " + item["entrada"],
            "",
            "Saída: " + item["saida"],
            "",
            "Métrica que move: " + item["metricaQueMove"],
            "",
            "Peça ligada: " + item["pecaLigada"],
            "",
            "Erro comum: " + item["erroComum"],
            "",
            "Travas:",
        ]
        linhas += ["- " + trava for trava in item["travas"]]
        linhas += [
            "",
            "Configuração que prova: " + item["configuracaoQueProva"],
            "",
            "Leitura visual do card: " + item["leituraVisualDoCard"],
            "",
            "Evidência em templates e blocos: " + item["evidenciaEmTemplatesEBlocos"],
            "",
        ]
    return "\n".join(linhas).rstrip() + "\n"


def main():
    with open(BRUTO, encoding="utf-8") as arquivo:
        bruto = json.load(arquivo)
    nos = bruto["nos"]
    if len(nos) != 266:
        raise ValueError("Esperado 266 nos, encontrado " + str(len(nos)))
    if len({no["type"] for no in nos}) != 266:
        raise ValueError("Types duplicados no catalogo bruto")

    mapa_blocos = mapa_titulos_blocos(nos)
    itens = [montar_item(no, nos, mapa_blocos) for no in nos]
    campos_prova = prova_unicidade(itens)
    cobertura = cobertura_fontes(nos, itens)

    saida = {
        "total": len(itens),
        "regra": (
            "266 tipos reconciliados, 98 núcleo e 168 estendidos. "
            "Texto de uso nasce dos campos reais de cada card, não só da categoria. "
            "Template visual e default de criação nunca são dado real."
        ),
        "metodo": {
            "fonte": "catalogo-bruto.json",
            "camposUsadosPorCard": [
                "shortDesc",
                "dominioNoCatalogo",
                "camposConfigEspecificos",
                "templateVisual.metricasExibidasNoCard",
                "templateVisual.configLidaNoCard",
                "metricas.defaultConversionRate",
                "metricas.criacaoEmBuildNewNode",
                "blocosRecomendadosAposEsteNo",
                "usoEmTemplates",
                "usoEmBlocos",
                "specEstendido",
                "flags",
                "categoria",
                "origem",
            ],
            "prova": "PROVA-USO-ESPECIFICO.json",
        },
        "itens": itens,
    }

    prova = {
        "total": len(itens),
        "fonte": "catalogo-bruto.json",
        "arquivosGerados": [
            "gerar_catalogo_uso.py",
            "CATALOGO-USO-CARDS.md",
            "catalogo-uso.json",
            "PROVA-USO-ESPECIFICO.json",
        ],
        "metodo": (
            "Contagem exata de textos únicos por campo gerado. Também conta texto residual "
            "depois de retirar label, type e shortDesc, para provar que a unicidade não vem "
            "só de trocar o nome do card numa frase genérica."
        ),
        "coberturaDasFontesReais": cobertura,
        "camposTexto": campos_prova,
        "checks": {
            "total266": len(itens) == 266,
            "tiposUnicos266": len({item["type"] for item in itens}) == 266,
            "todosCamposTextoPreenchidos": all(
                dados["vazios"] == 0 for dados in campos_prova.values()
            ),
            "todosCamposTextoUnicos266": all(
                dados["textosUnicos"] == 266 for dados in campos_prova.values()
            ),
            "todosCamposTextoResiduaisUnicos266": all(
                dados["textosUnicosResiduaisSemLabelTypeShortDesc"] == 266
                for dados in campos_prova.values()
            ),
            "semTravessaoGiganteNosTextosGerados": all(
                TRAVESSAO_GIGANTE not in texto_campo(item, campo)
                for item in itens for campo in CAMPOS_TEXTO
            ),
        },
    }

    md = gerar_md(itens, prova)
    textos_saida = {
        "catalogo-uso.json": json.dumps(saida, ensure_ascii=False, indent=2) + "\n",
        "CATALOGO-USO-CARDS.md": md,
        "PROVA-USO-ESPECIFICO.json": json.dumps(prova, ensure_ascii=False, indent=2) + "\n",
    }
    for nome, conteudo in textos_saida.items():
        if TRAVESSAO_GIGANTE in conteudo:
            raise ValueError("Travessao gigante encontrado em " + nome)

    falhas = [nome for nome, ok in prova["checks"].items() if not ok]
    if falhas:
        raise ValueError("Prova reprovou: " + ", ".join(falhas))

    with open(SAIDA_JSON, "w", encoding="utf-8") as arquivo:
        arquivo.write(textos_saida["catalogo-uso.json"])
    with open(SAIDA_MD, "w", encoding="utf-8") as arquivo:
        arquivo.write(textos_saida["CATALOGO-USO-CARDS.md"])
    with open(SAIDA_PROVA, "w", encoding="utf-8") as arquivo:
        arquivo.write(textos_saida["PROVA-USO-ESPECIFICO.json"])

    print("Cards gerados:", len(itens))
    for campo in CAMPOS_TEXTO:
        dados = campos_prova[campo]
        print(
            campo + ": " + str(dados["textosUnicos"]) + "/" + str(dados["total"])
            + " unicos, residual "
            + str(dados["textosUnicosResiduaisSemLabelTypeShortDesc"])
            + "/" + str(dados["total"])
        )
    print("Prova:", SAIDA_PROVA)


if __name__ == "__main__":
    main()
