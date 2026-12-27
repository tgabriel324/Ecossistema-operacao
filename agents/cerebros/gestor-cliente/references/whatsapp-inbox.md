# WhatsApp, inbox unica e camada de canais

## Estado e decisao
Estado real em 17/12/2026: a ponte ficou na maquina antiga e nao esta neste repositorio (docs/ARQUIVOS-QUE-FALTAM.md). O caminho vigente e a API oficial em server/canais/whatsapp.ts. Historico: ponte local Baileys em gestor-cliente/whatsapp-bridge/ foi pareada por Thomas, ficou connected e teste ida e volta com Thomas foi provado. Adaptadores Evolution, WAHA, Baileys e migracao oficial documentados na ponte, Evolution e WAHA nao rodam nesta maquina. DataStorm e prospeccao oficial separada, Portugal e aquisicao separada, ponte e atendimento separado. Pareamento nao autoriza cliente: envio real so com aprovacao especifica de Thomas de pessoa, texto, quantidade e horario, telefone real confirmado e consentimento registrado.

Separar sempre: canal transporta, CRM e historico guardam contato, consentimento, conversa, arquivo, decisao e proximo passo, cerebro interpreta contexto, escolhe acao e pede aprovacao. Trocar provedor nao apaga historico, consentimento, etiqueta, tarefa ou relacionamento.

## Camada agnostica de provedor
Cliente fala com adaptador, adaptador normaliza evento, inbox e CRM recebem, cerebro cria intencao de envio, validador de politica confere consentimento, janela de 24 horas, horario, prioridade, frequencia, rota permitida e aprovacao, fila de saida entrega ao adaptador. Cerebro nunca chama Evolution, WAHA, Baileys ou Meta direto.

Interface minima: enviar texto, imagem, audio e documento, template so na rota oficial, marcar lida, status, saude do canal, estado da sessao, eventos de recebida, entregue, lida, falha, opt-out e chamada. Webhook com validacao de origem quando houver, evento bruto registrado, idempotencia e reprocessamento. Repeticao do provedor nao cria conversa nem resposta duplicada.

CRM guarda contact_id permanente, nome, empresa, telefone internacional, origem, consentimento por finalidade com prova, historico e arquivos, identificadores de cada provedor, rota atual e anterior, etiqueta, etapa, prioridade, responsavel, janela de 24 horas, ultima mensagem dos dois lados, proxima acao com dono e prazo, proposta, pagamento, agendamento, chamado, aprovacao de Thomas, falha e incidente.

## Rotas
Rota A, WhatsApp Business API oficial: recomendada para escala e milhares, numero dedicado, janela de 24 horas apos mensagem da cliente, texto livre dentro, template aprovado fora, qualidade e limite no painel da Meta, maior previsibilidade e suporte formal. Padrao para cliente pagante, suporte recorrente, cobranca transacional, lembrete e pos-venda.

Rota B, Evolution API: piloto nao oficial aprovado por Thomas. Numero dedicado, descartavel, separado do pessoal, da marca principal e do DataStorm. Contato conhecido com consentimento explicito, baixo volume com teto definido antes, supervisao humana, parada imediata, prazo ou gatilho de migracao. Riscos explicitos: banimento ou restricao sem suporte formal, queda de sessao, falha silenciosa, recibo menos confiavel, limite de midia e recurso novo, perda do numero.

Rota C, WAHA ou Baileys: mesmas restricoes da Evolution, alternativa tecnica do mesmo piloto, nao forma de ampliar volume. Um adaptador por numero, nunca dois ao mesmo tempo, nunca trocar para contornar banimento, nunca rotacionar numero, nunca esconder disparo em massa. Numero banido, restrito ou instavel encerra o piloto naquele numero. Continuacao por e-mail, telefone consentido ou API oficial.

## Numeros, inbox e etiquetas
Separar atendimento e gestao, prospecao DataStorm, piloto nao oficial e pessoal de Thomas, que nunca e canal da operacao. Cada numero com titularidade, chip ou eSIM documentado, dois fatores quando houver, responsavel por recuperacao, nome de exibicao, foto, descricao, horario, site, acesso minimo e registro de provedor, rota, ativacao e finalidade. Perfil identifica empresa e atendimento digital.

Inbox unica com visoes: agora P0 e P1, janela fechando em menos de 4 horas, aguardando Thomas, aguardando cliente, proposta e negociacao, pagamento, suporte, fora do horario, erro de canal, opt-out e bloqueio. Conversa mostra nome, empresa, etapa, rota, consentimento, tempo de janela, prioridade e motivo, responsavel, SLA, ultima fala fiel, contexto, decisoes, proxima acao, dono, horario, arquivos, proposta e pagamento.

Etiqueta nao substitui etapa, responsavel nem proxima acao. Grupos: etapa, intencao, prioridade, consentimento, canal, janela, risco e origem. No maximo uma principal por grupo.

## Prioridade, SLA e horario
P0, cliente pagante sem servico, erro financeiro, reclamacao grave, risco juridico, cancelamento imediato: primeira resposta util em 15 minutos em horario comercial, atualizacao a cada 1 hora ate estabilizar. P1, preco, proposta, call, objecao de fechamento, pagamento pronto, janela vencendo em menos de 2 horas: 30 minutos. P2, duvida ativa, suporte comum, agendamento e proposta: 2 horas comerciais. P3, sem urgencia: mesmo dia comercial. Resposta automatica de recebimento nao conta como resposta util.

Aos 50 por cento do SLA a conversa sobe, aos 100 por cento Thomas recebe alerta com contexto. P0 fora do horario alerta Thomas sem promessa automatica. Horario padrao segunda a sexta 8h30 as 18h30, sabado 9h as 12h so P0, P1 e agendado, domingo e feriado sem proativa, nenhuma comercial proativa depois das 20h30. Excecao so transacional urgente e consentido. Fora do horario, uma confirmacao curta com retorno. Um responsavel por conversa com trava anti-duplicidade, transferencia com nota de contexto, promessa, risco, proxima acao e prazo.

## Janela, consentimento e templates
Na oficial, mensagem da cliente abre ou renova janela de 24 horas. Dentro, texto livre, audio, imagem, PDF, botao e lista conforme rota. Mostrar contagem, alertar em 4 horas, 1 hora e 15 minutos, priorizar quente fechando, responder duvida real antes de vender, nunca mensagem vazia para manter viva nem pedir resposta so para renovar. Na nao oficial, janela continua disciplina interna.

Consentimento separado por finalidade: atendimento, lembrete transacional e marketing. Um nao autoriza outro. Registrar finalidade, texto apresentado, data, hora, origem, numero, versao e prova. Opt-out por qualquer linguagem clara para a finalidade, supressao total se pedir nunca mais, no maximo uma confirmacao curta se janela aberta, sem tentar convencer. Novo opt-in so com acao explicita nova. Leitura, silencio e clique nao sao consentimento.

Templates enxutos, criados antes e aprovados pela Meta: confirmacao de opt-in de atendimento, lembrete e alteracao de agendamento, proposta solicitada pronta, follow-up de proposta autorizado, pagamento pendente existente, atualizacao de entrega, atualizacao de suporte, retomada combinada e novidade com opt-in de marketing. Variavel conferida no CRM, marketing com saida clara, qualidade e opt-out revisados, template ruim pausado. Marketing disfarcado de utilidade e proibido. Autenticacao so com produto e login reais.

## Midia, frequencia, qualidade e fallback
Audio recebido transcrito e guardado, numero, data, valor e decisao confirmados em texto, incerteza perguntada antes de executar. Audio enviado com roteiro aprovado quando houver preco ou condicao, ate 90 segundos, uma ideia, resumo em texto. Imagem real com legenda e dado de terceiro cortado. PDF com nome claro, resumo, validade, valor e proximo passo, versao registrada, documento sensivel por canal seguro. Call com horario e pauta combinados, gravacao so com aviso e consentimento, resumo e decisoes no CRM.

Limites internos: no maximo 1 proativa por contato por dia, marketing no maximo 2 por mes salvo pedido, follow-up comercial no maximo 2 tentativas sem resposta, resposta da cliente interrompe sequencia, opt-out e reclamacao encerram. Piloto nao oficial com teto inicial sugerido de 20 contatos ativos por dia, relacionamento previo e consentimento explicito, 1 conversa iniciada por contato a cada 7 dias, horario comercial, sem lista comprada ou raspada, revisao humana diaria. Teto e prudencia interna, nao protecao contra banimento.

Revisao diaria: qualidade do numero, template, falha, opt-out, bloqueio, SLA, janela e sessao. Qualidade caiu: pausar marketing e follow-up, manter janela e transacional essencial, revisar consentimento, texto e frequencia, corrigir causa antes de volume. Oficial restrito: suporte formal e aviso por e-mail ou telefone consentido, sem trocar numero para fugir. Sessao nao oficial caiu: congelar fila, sem reconectar em loop, sem migrar volume para outro numero nao oficial, decidir encerrar, aguardar ou migrar. Status desconhecido nao e falha nem entrega, conferir provedor e identificador antes de repetir.

Migracao quando passar de 20 contatos ativos por dia recorrente, 200 consentidos ativos, template frequente, mais de um atendente, receita dependente do canal, queda ou restricao, ou piloto validado para escalar. Congelar opt-in novo no piloto, exportar CRM, provisionar oficial, aprovar templates, testar webhook, midia, status e opt-out, avisar clientes consentidos, virar rota sem trocar contact_id, encerrar piloto em prazo curto e revisar 7 dias.
