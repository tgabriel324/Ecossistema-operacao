# Integrações detalhadas Nyroh

Data: 17/12/2026. Complementa o arquivo 10, sem mudar decisão fechada.
Decisões que valem aqui: assinatura de R$ 1.000 por mês direta, downsell de R$ 380 em pagamento único só para quem não fechar a assinatura, nichos película de controle solar e refrigeração e climatização na oferta El Niño 2027, suporte segunda a sábado das 8h às 18h, Vitor no disparo, Thomas closer final, CRM do cliente com IA avisando quente para o dono assumir.
Número de limite, prazo, tentativa e teto sem decisão fechada é proposta marcada ou variável editável. Só vira regra vigente depois de aprovado e publicado como versão vigente, com histórico.

## Regra mãe de integração

1. Nenhuma integração entra sem ficha: dono por função, finalidade, camada (mãe, nicho, cliente ou campanha), ambiente, credencial no cofre, limite conhecido, última prova de funcionamento, plano B escrito e alerta ligado.
2. Integração sem prova recente não se apresenta como funcionando. Tela mostra último sucesso, último erro e idade da prova.
3. Segredo nunca em código, documento, tela, log, mensagem ou planilha. Segredo mora no cofre, com acesso mínimo, rotação registrada e revogação no mesmo dia em que pessoa sai da função.
4. Toda chamada que cria efeito fora do sistema usa chave de idempotência. Repetir a mesma chamada com a mesma chave não cria segundo envio, segunda cobrança, segundo post nem segundo lead.
5. Todo evento que entra por webhook é gravado bruto antes de processar, com assinatura conferida quando o provedor oferece, id do evento, hora de recebimento e resultado do processamento. Processar duas vezes o mesmo evento não duplica efeito.
6. Retry só para erro temporário. Erro de permissão, template reprovado, número inválido, saldo, conta restrita e dado errado não se resolve repetindo igual. Para, classifica e escala com contorno.
7. Fila guarda tarefa com dono, prazo, tentativa e próximo passo. Limite estourado vira fila visível, nunca silêncio e nunca descarte escondido.
8. Gastar, enviar fora de padrão aprovado, apagar, mudar preço e fechar negócio pedem sim específico de Thomas, mesmo quando a integração permite tecnicamente.
9. Variável editável manda: limite, janela, template, teto, prazo de alerta, número de tentativas e gatilho de plano B são dado versionado por camada, com faixa permitida, aprovação para testar, teste ou dispensa registrada, aprovação para publicar, publicação e histórico. Aprovação para testar e aprovação para publicar são distintas.

## Padrão técnico comum

### Idempotência
- Chave gerada pelo sistema Nyroh antes da primeira tentativa, guardada com a intenção: quem pediu, o que, para quem, valor quando houver, versão da regra usada.
- Formato sugerido em proposta: entidade, id interno, ação e versão da intenção. Exemplo marcado como exemplo: envio, id do lote, id do lead, versão do template.
- Resposta perdida não é fracasso provado. Antes de repetir, consultar o provedor pelo id externo ou pela chave, quando houver consulta. Sem consulta possível, marcar incerto, segurar repetição e escalar se houver risco de duplicar cobrança ou envio.
- Webhook duplicado responde sucesso sem reprocessar efeito. Evento fora de ordem não volta estado: pagamento confirmado não volta para pendente por evento velho, conversa encerrada não reabre por status atrasado.

### Retry e fila morta
- Proposta inicial a aprovar: tentativas com espera crescente e variação aleatória, por exemplo 1 minuto, 5 minutos, 30 minutos e 2 horas, teto definido por integração na variável vigente.
- Cada tentativa grava hora, erro classificado, código do provedor sem segredo e decisão seguinte.
- Esgotou tentativa: vai para fila morta visível, com dono, prazo, impacto no cliente e botão de reprocessar só depois de causa corrigida registrada.
- Reprocessar fila morta é ação auditada. Quem reprocessa não apaga o erro anterior.

### Webhook
- Endpoint público só recebe, confere assinatura, grava bruto e responde rápido. Processamento pesado vai para fila interna.
- Assinatura inválida: recusar, registrar origem e hora, alertar se repetir. Nunca processar por confiança no corpo da mensagem.
- Relógio e ordem: guardar hora do provedor e hora de recebimento separadas. Janela de conversa de 24 horas se calcula pela hora da última mensagem do cliente, conferida na fonte.
- Teste de webhook em ambiente de teste ou evento controlado aprovado. Webhook de produção não se testa com cliente real sem sim de Thomas.

### Limite e ritmo
- Limite do provedor se lê na documentação oficial vigente e na conta real, nunca de memória. Valor lido entra na ficha com fonte e data.
- Limite interno Nyroh fica abaixo do limite do provedor, em variável editável, para sobrar margem para quente, suporte e correção.
- Ao aproximar do teto, sistema reduz lote novo antes de travar quente. Prioridade: conversa aberta dentro da janela, quente, suporte, cobrança vencendo, lote frio por último.
- Resposta de limite do provedor pausa a fila daquela integração, agenda retomada e avisa dono. Não troca de conta ou número em silêncio para fugir do limite.

### Segredo e cofre
- Cofre guarda token, chave de API, segredo de webhook, credencial de serviço e certificado. Tela mostra só nome do segredo, dono, última rotação e status, nunca o valor.
- Credencial separada por ambiente, por integração e, quando o provedor permite, por cliente. Agente usa credencial de serviço com escopo fechado, sem login humano.
- Rotação: criar nova, testar em escopo pequeno, publicar, revogar antiga, registrar. Vazamento suspeito: revogar primeiro, investigar depois, avisar Thomas na mesma hora.
- Segundo fator obrigatório para Thomas, Vitor, financeiro, administrador e cliente dono nas contas que permitem.

## 1. DataStorm e WhatsApp oficial

### Papel
Disparo aprovado de prospecção operado por Vitor, inbox e classificação, conversa dentro da janela de 24 horas, template aprovado fora da janela quando a regra permitir, CRM do cliente com IA atendendo lead e avisando quente para o dono assumir no WhatsApp dele ou no CRM.
Ponte não oficial não é padrão de escala. Só piloto supervisionado com risco escrito e sim de Thomas, nunca promessa ao cliente.

### Entrada e saída
- Entrada: mensagem do lead, status de entrega e leitura quando o provedor entrega, opt-out, erro de template, mudança de qualidade ou restrição de número e BM.
- Saída: template aprovado, resposta dentro da janela, aviso de quente, registro de opt-out e tarefa de ligação quando a janela fecha.
- Fala de cliente se guarda exata, com hora e remetente. Resumo nunca vira citação. Sem transcrição conferida, declarar não conferido.

### Limite
- Limite por número, por BM, por template e por lote são variáveis separadas. Lote frio nunca consome a margem reservada para conversa aberta e quente.
- Não tocar lead depois das 20h30 em follow-up de prospecção, regra vigente da operação. Suporte ao cliente segue segunda a sábado, 8h às 18h, grave fora com plantão.
- Qualidade do número e reclamação são métrica de guarda. Piorou, reduz volume e revisa lista, template e consentimento antes de novo lote.

### Webhook, retry e idempotência
- Webhook de mensagem e status com assinatura conferida, id do provedor como trava de duplicidade e gravação bruta.
- Envio com chave por lote, lead e versão de template. Status duplicado não muda estado duas vezes.
- Retry só em erro temporário de rede ou provedor. Número inválido, opt-out, template reprovado e conta restrita não recebem retry automático.
- Janela vencendo gera alerta antes de fechar. Janela fechada vira lista de ligação com prioridade e contexto, sem texto livre fora da regra.

### Bloqueio e plano B
- BM ou número bloqueado: pausar lote na mesma hora, proteger quem respondeu, registrar causa provável e não farmar BM igual.
- Contorno preparado: ligação em quente por Thomas ou closer, WhatsApp pessoal aprovado só em quem aceitou, presencial e parceria local.
- Retorno só com causa corrigida, template e lista revisados, lote pequeno de teste aprovado e sim de Thomas. Nova BM ou novo número sem causa corrigida é proibido.
- Cliente afetado recebe fato, impacto e próximo passo, sem promessa de prazo de liberação que a Meta não deu.

## 2. Google

Cobre Google Meu Negócio, Google Ads, busca e mapa quando aplicável, e-mail e agenda da operação quando conectados. Cada serviço tem ficha própria, mesmo dentro do mesmo provedor.

### Papel por serviço
- Perfil da empresa: presença local do cliente de película e refrigeração, categoria, área atendida, horário, foto real, avaliação e link de site e WhatsApp conferidos.
- Google Ads: campanha local supervisionada pelo gestor de tráfego, verba aprovada, medição de conversão conferida antes de escalar.
- Busca e mapa: fonte de sinal e de conferência de presença, nunca prova sozinha de resultado.

### Limite, webhook e retry
- Cota de API e limite de conta lidos na conta real e registrados com data. Leitura em lote respeita cota e cache com idade visível.
- Mudança em perfil, anúncio e verba é escrita auditada: antes, depois, quem aprovou, versão da regra. Gasto acima do teto aprovado não executa.
- Webhook ou notificação, quando o serviço oferece, segue o padrão comum. Sem webhook confiável, rotina de conferência agendada com prova de última leitura, nunca fingir tempo real.
- Retry em erro temporário e cota. Erro de permissão, conta suspensa e anúncio reprovado param e escalam com motivo literal do provedor.

### Idempotência e bloqueio
- Criar campanha, grupo, anúncio e conversão usa chave interna e consulta prévia por nome e id guardado, para não duplicar em repetição.
- Conta restrita ou gasto sangrando: pausar ou limitar conforme regra aprovada, preservar prova de gasto, avisar Thomas e cliente afetado, corrigir anúncio, página e medição antes de religar.
- Perfil suspenso ou avaliação removida: registrar, recorrer pelo caminho oficial quando couber, contorno com site, CRM e canal direto. Nunca esconder avaliação ruim nem prometer nota, posição ou citação em IA.

## 3. Meta

Cobre Meta Ads, Instagram e Facebook de conteúdo e anúncio, além da BM ligada ao WhatsApp oficial. BM de disparo e conta de anúncio são riscos separados, com ficha e plano B separados.

### Papel
- Meta Ads: demanda para película e refrigeração com criativo de prova real, diversidade de conceito e sinal qualificado, verba aprovada por cliente.
- Instagram e Facebook: social configurável do cliente, referência inicial de 1 post por dia, 2 vídeos por semana e stories caprichados, ajustável por variável do cliente.
- Publicação só com peça aprovada, identidade real e QA. Agente não publica fora do padrão sem aprovação.

### Limite, webhook e retry
- Limite de conta, BM, página e perfil lido na conta real. Publicação e anúncio têm fila própria, sem competir com quente de WhatsApp.
- Webhook de comentário, mensagem e status quando disponível, com assinatura e deduplicação. Sem prova de webhook, conferência agendada declarada.
- Retry temporário com teto. Conta restrita, criativo reprovado e permissão negada não repetem igual.
- Idempotência por peça, cliente, canal e janela de publicação. Repetir não posta duas vezes. Post duplicado detectado vira incidente com remoção só aprovada e registrada.

### Bloqueio e plano B
- Conta ou BM restrita: parar escrita naquela conta, proteger cliente, registrar motivo, contorno por Google local, CRM, reativação consentida e canal direto.
- Não criar conta nova para fugir de restrição sem causa corrigida e sim de Thomas.
- Verba não migra entre clientes. Saldo, gasto e teto são por cliente, com prova relida.

## 4. Pagamento

### Papel
Assinatura de R$ 1.000 por mês, downsell de R$ 380 em pagamento único, Pix, cartão e boleto, vencimento, atraso, pausa e reativação conforme contrato e variável vigente. Sem fidelidade mínima. Pagou o mês, usa o mês. Não pagou o seguinte, para. Cancelou, sem devolução.
Gateway principal e rota manual conferida como reserva. Nenhum agente move dinheiro sozinho. Clique final financeiro é de Thomas.

### Limite, webhook e retry
- Limite de transação, antifraude e prazo de confirmação por método entram na ficha com fonte do gateway. Boleto e Pix pendente não contam como pago.
- Webhook de pagamento com assinatura, id do evento e gravação bruta. Confirmação só marca pago depois de gravar e reler valor, cliente, vencimento e método.
- Retry de cobrança segue regra aprovada e respeita cliente: sem constrangimento, sem cobrança duplicada, sem cortar serviço fora do contrato.
- Link ou Pix novo invalida ou referencia o anterior de forma rastreável, para o cliente não pagar duas vezes pelo mesmo vencimento.

### Idempotência e erro grave
- Chave por cliente, vencimento e tipo: assinatura, downsell ou upsell aprovado. Mesmo vencimento não gera duas cobranças ativas sem decisão registrada.
- Cobrança duplicada ou valor errado: parar nova cobrança daquele cliente, preservar prova, Thomas decide correção e estorno. Agente prepara, não estorna sozinho.
- Pagamento fora do sistema só entra com comprovante gravado, conferido e relido. Print solto sem conferência não marca pago.

### Bloqueio e plano B
- Gateway fora: fila guarda cobrança, cliente recebe aviso claro com novo prazo quando couber, rota manual conferida entra com aprovação.
- Cartão recusado: oferecer Pix ou boleto dentro da regra, sem expor motivo sensível e sem repetir tentativa em rajada.

## 5. E-mail

### Papel
Relatório ao cliente também por e-mail, cobrança e aviso transacional, recuperação de acesso e registro de entrega. Relatório também vai no WhatsApp aprovado e dentro do sistema.

### Limite, webhook e retry
- Limite de envio do provedor e reputação do domínio são variáveis com alerta. Lote frio de e-mail não mistura com transacional.
- Webhook de entrega, abertura quando permitido, clique, bounce e reclamação, com deduplicação por id do provedor.
- Bounce permanente e reclamação viram supressão imediata daquela lista. Retry só temporário, com teto.
- Idempotência por relatório, cliente e período. Reenviar relatório é ação nova registrada, não duplicação silenciosa.

### Bloqueio e plano B
- Domínio ou conta com reputação ruim: pausar lote, proteger transacional, corrigir autenticação e lista, contorno por sistema e WhatsApp aprovado.
- Segredo de SMTP ou API no cofre, rotação registrada, remetente por finalidade separado quando o provedor permite.

## 6. Storage, arquivo e backup

### Papel
Foto real, logo, identidade, PDF, site, contrato, comprovante, relatório e prova de entrega. Arquivo de cliente isolado por cliente. Exemplo marcado nunca se mistura com arquivo real.

### Limite, webhook e retry
- Tamanho, tipo e cota por cliente em variável. Upload grande com retomada quando o provedor permite, conferência de integridade ao terminar.
- Evento de upload concluído, quando houver, deduplicado por id do arquivo e soma de verificação.
- Retry de upload e download temporário com teto. Arquivo corrompido ou soma divergente não vira entregável.
- Idempotência por soma de verificação e id interno: subir o mesmo arquivo de novo não duplica entregável nem apaga versão anterior.

### Acesso, bloqueio e plano B
- Link de arquivo com prazo e permissão mínima. Cliente só acessa o dele. Exportação de base é ação de dono, registrada.
- Storage fora: entregável não se marca como entregue sem prova acessível. Fila guarda publicação, contorno manual conferido só com aprovação.
- Backup com restauração testada em ciclo mensal, conforme arquivo 13. Backup sem teste de restauração é proposta de segurança, não prova.
- Apagar arquivo é arquivar com histórico e prazo de retenção, salvo obrigação legal ou decisão registrada de Thomas.

## Matriz de aceite de integração

Cada integração só entra em produção com esta lista zerada, auditor diferente de quem construiu:
1. Ficha completa com dono, limite com fonte e data, plano B e alerta testado.
2. Segredo no cofre, fora de código e log, rotação e revogação testadas em escopo seguro.
3. Webhook com assinatura, gravação bruta, duplicado e fora de ordem testados.
4. Idempotência provada repetindo a mesma intenção sem duplicar efeito.
5. Retry temporário provado e erro permanente sem retry provado.
6. Fila morta visível com dono e reprocessamento auditado.
7. Bloqueio simulado ou registrado com contorno pronto para aprovação.
8. Tela mostra status, última prova, último erro e impacto no cliente, sem vazar segredo nem dado de outro cliente.
9. Parcial nunca conta como pronto. Decisão externa pendente fica marcada com dono e prazo.
