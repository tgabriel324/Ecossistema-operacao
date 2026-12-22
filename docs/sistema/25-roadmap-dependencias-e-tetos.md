# 25. Roadmap, dependências e tetos

## 1. Como ler este roadmap

1. Este arquivo ordena a construção. Ele não muda decisão fechada e não transforma proposta em decisão.
2. Decisões fechadas que mandam no roadmap: assinatura de R$ 1.000 por mês direta, downsell de R$ 380 em pagamento único, sem fidelidade, cancelou sem devolução conforme regra a revisar juridicamente, sem promessa de resultado, nichos película de controle solar e refrigeração e climatização na oferta El Niño 2027, suporte de segunda a sábado das 8h às 18h, pagamento por Pix, cartão e boleto.
3. Tempo e teto abaixo são tetos de trabalho propostos para congelar no início de cada fase. Eles só viram compromisso interno depois de aprovados por Thomas ou por quem ele delegar com alçada registrada. Sem aprovação, servem como limite de planejamento e alerta, e não como promessa a cliente.
4. Fase não anda por empolgação. Fase anda quando a dependência anterior tem prova, o critério de pronto está escrito e o auditor é diferente de quem construiu.
5. Grave primeiro, sempre: segurança, dinheiro, fluxo do cliente, dado pessoal, envio externo e só depois detalhe visual menor.
6. Parcial nunca conta como pronto. Item parcial fica aberto com dono, prova do que falta e decisão necessária.

## 2. Ordem geral e caminho crítico

Caminho crítico, nesta ordem:

1. Congelar decisões, variáveis e lista mestra.
2. Fundação de identidade, permissão, isolamento por cliente, auditoria e backup.
3. Motor de variáveis com versão, aprovação, teste e histórico.
4. Núcleo comercial: captação, inbox, classificação, CRM interno, follow-up e janela de conversa.
5. Produção premium: diagnóstico, PDF, site, Google, social e aprovação.
6. Venda e fechamento: proposta, call, contrato, pagamento e onboarding.
7. Cliente no sistema: login, CRM do cliente, IA supervisionada, aviso de quente e suporte.
8. Entrega mensal: tráfego, social, reputação sem review gating, relatório de dinheiro e renovação.
9. Piloto controlado com cliente real e auditoria de aceite.
10. Escala por canal e por nicho, só com sinal medido e teto de qualidade respeitado.

Trabalho paralelo permitido: imagem das telas, textos, pesquisa de nicho, modelo jurídico e desenho de relatório podem andar em paralelo, desde que não virem promessa ao cliente antes da dependência que os sustenta estar pronta.

Trabalho proibido fora de ordem:

1. Escalar disparo antes de base legal, opt-out, supressão e canal provados.
2. Vender assinatura antes de contrato, pagamento, onboarding e suporte terem caminho testado.
3. Ligar IA atendendo lead de cliente antes de isolamento, transferência para humano e registro de conversa estarem provados.
4. Cobrar recorrente antes de cancelamento, atraso, suspensão e retomada estarem testados.
5. Publicar tela nova antes da imagem da tela e da comparação visual aprovadas no processo.
6. Prometer prazo, escopo ou número que ainda está como proposta.

## 3. Fases

### Fase 0. Congelamento e lista mestra

Objetivo: transformar decisão, proposta e pendência em lista única, sem mistura.

Entra: arquivos 01 a 15, 24, 26 e 27, decisões fechadas do README e pendências com dono.

Sai: lista mestra congelada, critério de pronto por item, dono, severidade, dependência, teto de voltas, teto de tempo e decisão externa marcada com dono.

Dependências: nenhuma técnica. Depende de Thomas decidir o que só ele decide.

Critério de pronto: cada item tem dono, arquivo fonte, status fechada, proposta, pendente ou bloqueada externa, e teste de aceite ligado ao arquivo 26.

Parar se: decisão essencial estiver sendo tratada como fechada sem registro. Nesse caso, volta para decisão, e não para código.

Teto proposto: 2 voltas de consolidação. Tempo proposto: até 2 dias úteis de trabalho focado. Estourou, Thomas decide cortar escopo, aceitar pendência com dono ou mudar o teto.

### Fase 1. Fundação segura

Objetivo: ninguém vê dado de outro cliente, ninguém age sem permissão e tudo fica registrado.

Entra: modelo de dados, usuários, áreas, permissões, ambientes, backup, logs, segredos e separação por cliente.

Sai: login, papéis, isolamento provado, trilha de auditoria, backup restaurado em teste, gestão de acesso e revogação.

Dependências: Fase 0. Decisão de provedor e subprocessadores antes de dado real entrar.

Critério de pronto: testes de segurança e isolamento do arquivo 26 aprovados por auditor diferente, com prova no servidor e dado gravado e relido.

Parar se: houver vazamento entre clientes, acesso administrativo sem registro, segredo em código ou backup que não restaura. Isso é grave e trava as fases seguintes.

Teto proposto: 3 voltas de correção. Tempo proposto: 1 a 2 semanas de construção focada, conforme escopo congelado. Volta só corrige item da lista mestra ou grave novo provado.

### Fase 2. Motor de variáveis e decisão

Objetivo: preço, escopo, script, prazo, limite e regra operacional mudam sem código novo e sem cópia velha.

Entra: variáveis por camada mãe, nicho, cliente e campanha, faixa permitida, alçada, rascunho, aprovação para testar, teste, aprovação para publicar, publicação, histórico e voltar atrás.

Sai: variável vigente única lida por tela, agente, script, proposta, contrato e relatório, com prova de quem mudou, quando, de quanto para quanto e por quê.

Dependências: Fase 1. Faixas e alçadas decididas ou marcadas como proposta sem uso em cliente.

Critério de pronto: mudar variável em teste propaga para os pontos certos, não altera contrato já aceito sem caminho contratual, histórico não é editável e voltar atrás cria versão nova.

Parar se: duas versões vigentes competirem, agente ler cópia velha ou mudança de preço afetar cliente sem aceite.

Teto proposto: 3 voltas. Tempo proposto: 1 semana após a fundação, em paralelo parcial com a Fase 3 apenas no desenho, sem uso real antes do aceite.

### Fase 3. Núcleo comercial e inbox

Objetivo: disparo, resposta, classificação, follow-up e quente sem perder janela e sem abordar quem saiu.

Entra: origem de lead, importação, validação, supressão, canal oficial ou canal aprovado, inbox, classificação, fila A e fila B, follow-up por sinal, janela de 24 horas quando o canal exigir, limite de horário e lista de ligação para janela fechada.

Sai: lead entra, é deduplicado, respeita opt-out, recebe só mensagem aprovada, resposta é classificada, quente sobe para Thomas e cada passo tem prova.

Dependências: Fase 1, Fase 2, base legal e textos aprovados, canal disponível e política do canal conferida.

Critério de pronto: teste clicável de importar, suprimir, enviar em ambiente controlado, receber, classificar, seguir follow-up e encerrar, com dado gravado e relido no servidor.

Parar se: canal bloquear, opt-out falhar, mensagem sair fora de padrão, janela for ignorada ou lead quente ficar sem dono. Bloqueio de canal gera contorno lícito preparado, e nunca disfarce para burlar plataforma.

Teto proposto: 3 voltas. Tempo proposto: 1 a 2 semanas. Escala de volume não entra nesta fase, só piloto controlado.

### Fase 4. Produção premium

Objetivo: diagnóstico, PDF, site, Google e social com identidade real do cliente e qualidade que gera desejo.

Entra: coleta de logo, foto, cor, prova, serviço, área, preço quando o cliente autorizar, diagnóstico, PDF, site, perfil do Google, social e aprovação.

Sai: pacote de produção com fonte de cada ativo, versão, aprovação, publicação e prova visual comparada com a referência.

Dependências: Fase 2 para variáveis, Fase 3 para fila e sinal, imagem da tela antes do front, ativos reais do cliente ou prova de ausência.

Critério de pronto: nenhum material genérico como se fosse do cliente, nenhuma foto falsa apresentada como real, nenhum preço no site do cliente quando a regra vigente proibir, nenhuma promessa proibida e QA visual aprovado.

Parar se: logo ou foto forem de outro negócio, material parecer template genérico, promessa proibida entrar ou aprovação do cliente for presumida.

Teto proposto: 2 voltas por peça padrão e 3 voltas no sistema de produção. Tempo proposto: 1 a 2 semanas para o sistema, com tempo por cliente medido no piloto antes de virar promessa.

### Fase 5. Venda, contrato, pagamento e onboarding

Objetivo: fechar R$ 1.000 direto ou downsell de R$ 380 único sem improviso jurídico e financeiro.

Entra: proposta, call, objeção, ficha de escopo, contrato revisado, aceite, Pix, cartão, boleto, nota ou recibo conforme decisão, onboarding e primeira entrega.

Sai: cliente paga, contrato e ficha ficam guardados, pagamento é confirmado, onboarding tem dono e prazo, suporte sabe quem é o cliente e o que foi prometido.

Dependências: Fase 2, Fase 4 para prova de produção, arquivo 24 revisado, gateway decidido, decisão de nota e de atraso registrada.

Critério de pronto: compra de teste e compra real controlada passam por aceite, pagamento, confirmação, falha de pagamento, cancelamento, atraso, suspensão e retomada, com dado financeiro gravado e relido.

Parar se: cobrança duplicar, cancelamento continuar cobrando, downsell virar recorrência, contrato enviado for versão antiga ou pagamento confirmado não abrir onboarding.

Teto proposto: 3 voltas. Tempo proposto: 1 semana após gateway e contrato destravados. Sem gateway e sem contrato revisado, a fase fica bloqueada externa com dono, e não é maquiada como pronta.

### Fase 6. Cliente no sistema e IA supervisionada

Objetivo: dono vê lead dele, IA atende e qualifica dentro do caminho aprovado e quente chama humano.

Entra: login do cliente, CRM do cliente, conversa, classificação, aviso de quente, transferência para WhatsApp ou humano, suporte de segunda a sábado das 8h às 18h e exceção grave fora do horário.

Sai: cliente acessa só o que é dele, lead novo entra, IA responde dentro do padrão, quente avisa com contexto, humano assume e histórico fica completo.

Dependências: Fase 1, Fase 2, Fase 3, Fase 5, textos e limites da IA aprovados, DPA e subprocessadores registrados.

Critério de pronto: IA nunca afirma ser humana, transfere nos casos definidos, não inventa preço ou disponibilidade, não mistura cliente e aviso de quente chega com prova.

Parar se: IA responder fora de padrão em caso grave, lead quente não avisar, cliente ver dado alheio ou conversa sumir do histórico.

Teto proposto: 3 voltas. Tempo proposto: 1 a 2 semanas, com piloto supervisionado antes de qualquer autonomia maior.

### Fase 7. Entrega mensal, tráfego, reputação e relatório

Objetivo: cliente sente operação todo mês e enxerga dinheiro, lead, custo e próximo passo.

Entra: calendário de entrega, social configurável, tráfego com verba do cliente, Google, reputação sem review gating, relatório por e-mail, WhatsApp e sistema, renovação e upsell.

Sai: mês entregue com prova, relatório honesto, custo separado de resultado, projeção rotulada, renovação ou cancelamento registrados e upsell só com aceite.

Dependências: Fase 4, Fase 5, Fase 6, contas de anúncio e medição conferidas, regra de reputação do arquivo 24.

Critério de pronto: relatório bate com dado do servidor, verba não se mistura com mensalidade, avaliação não é filtrada por nota, renovação não cobra quem cancelou e upsell não entra sem aceite.

Parar se: relatório mostrar número sem fonte, campanha gastar sem alçada, reputação virar review gating ou renovação cobrar indevido.

Teto proposto: 2 voltas no primeiro ciclo e 1 volta de ajuste por ciclo mensal depois do piloto. Tempo proposto: primeiro ciclo completo medido antes de prometer cadência menor.

### Fase 8. Piloto controlado

Objetivo: provar a operação inteira com poucos clientes reais, sem esconder parcial.

Entra: clientes piloto dos nichos película e refrigeração, volume limitado, suporte reforçado, auditoria diária de exceção e matriz do arquivo 26.

Sai: decisão de escalar, corrigir, parar ou pivotar, com número real de conversão, custo, tempo humano, cancelamento, suporte e satisfação.

Dependências: Fases 1 a 7 aprovadas no aceite. Piloto não substitui teste de segurança, financeiro e isolamento.

Critério de pronto: matriz de aceite zerada em não e parcial, restando só decisão externa com dono, e piloto com prova de venda, entrega, suporte, cobrança e relatório.

Parar se: qualidade cair, suporte estourar, cliente não entender o que comprou, cancelamento revelar promessa mal vendida ou custo humano matar a margem.

Teto proposto: 1 ciclo de piloto por coorte, com no máximo 2 voltas de correção grave durante o ciclo. Tempo proposto: 30 dias de operação observada, salvo decisão registrada de encurtar ou alongar com motivo.

### Fase 9. Escala por canal, nicho e anos

Objetivo: crescer sem perder qualidade, margem e controle.

Entra: novos canais com dinheiro entrando, Instagram, YouTube, Google e Meta, novos nichos, upsell por volume, nova cidade, nova unidade, retenção de anos e melhoria contínua.

Sai: canal novo com dono, custo, conversão, risco de bloqueio e critério de matar. Nicho novo com oferta, script, produção e suporte próprios. Cliente antigo com histórico, renovação e expansão registrados.

Dependências: piloto aprovado, margem conhecida, suporte dimensionado, canal com base legal e política conferida.

Critério de pronto: escala mantém aceite, suporte dentro do horário combinado, qualidade premium, margem positiva e cancelamento sob controle.

Parar se: volume derrubar qualidade, canal bloquear de forma repetida, suporte virar gargalo sem dono ou crescimento depender de promessa proibida.

Teto proposto: 1 canal novo e 1 nicho novo por vez, até prova contrária. Tempo proposto: revisão de escala a cada ciclo mensal, com matar rápido o que não der sinal no prazo congelado.

## 4. Tabela de dependências

| Item | Depende de | Bloqueia | Dono do destrave | Prova de destrave |
| --- | --- | --- | --- | --- |
| Lista mestra | Decisões e arquivos | Todas as fases | Thomas e Kael | Lista congelada com dono e status |
| Isolamento por cliente | Fundação segura | CRM do cliente, IA, relatório | Construção e auditor | Teste de acesso cruzado negado |
| Motor de variáveis | Fundação e alçadas | Preço, script, escopo e agente | Thomas nas alçadas | Versão vigente única com histórico |
| Canal de prospecção | Base legal, opt-out e política do canal | Disparo e escala | Thomas, advogado e operação | Envio controlado e supressão provada |
| Produção premium | Ativos reais e imagem da tela | Proposta forte e entrega | Produção e cliente | QA visual e fonte dos ativos |
| Contrato | Revisão do advogado | Venda assinada | Thomas e advogado | Versão final registrada |
| Gateway | Decisão de Thomas e conta aprovada | Pix, cartão, boleto e recorrência | Thomas | Pagamento de teste confirmado e relido |
| Nota ou recibo | Decisão fiscal e contador | Cobrança formal completa | Thomas e contador | Documento emitido em teste ou fluxo aprovado |
| IA do cliente | Isolamento, textos e transferência | Atendimento supervisionado | Operação e auditor | Conversa de teste com transferência provada |
| Tráfego | Conta, página e medição | Campanha paga | Gestor de tráfego e cliente | Evento de conversão conferido |
| Reputação | Regra sem review gating | Pedido de avaliação | Operação | Fluxo neutro testado com nota baixa e alta |
| Piloto | Fases anteriores aceitas | Escala | Thomas | Matriz zerada e ciclo observado |
| Escala | Piloto, margem e suporte | Canal e nicho novos | Thomas | Número real e critério de matar |

## 5. Tetos, voltas e anti-loop

1. Cada fase congela lista mestra, critério de pronto, teto de voltas, teto de tempo, auditor e ordem de gravidade antes de construir.
2. Volta de correção só corrige item da lista mestra ou grave novo provado. Detalhe menor vira pendência conhecida com dono, e não abre volta nova.
3. Auditor é diferente de quem construiu. Quem construiu não aprova a própria entrega.
4. Teste precisa ser clicável na tela quando houver tela, e precisa de prova no servidor com dado gravado e relido quando houver dado, dinheiro, permissão, envio ou variável.
5. Se a matriz não zerar dentro do teto, para. O relatório mostra sim, parcial e não com evidência, custo do próximo passo e decisão que Thomas precisa tomar.
6. Continuar auditando sozinho depois do teto é proibido. Inventar volta nova para perseguir detalhe menor também é proibido.
7. Grave novo provado pode interromper a fase, mas precisa de evidência, severidade e entrada formal na lista.
8. Tempo estourado não vira entrega parcial disfarçada. Ou corta escopo com decisão, ou muda o teto com decisão, ou para e relata.

## 6. Critério de pronto, parar, corrigir, escalar e pivotar

Pronto significa: item da lista mestra com teste aprovado, evidência guardada, auditor diferente, dado gravado e relido quando aplicável e nenhuma promessa externa além do provado.

Corrigir quando: o erro é conhecido, está na lista, cabe no teto e não exige decisão nova de preço, escopo, promessa ou risco jurídico.

Parar quando: há risco de segurança, dado pessoal, dinheiro, envio indevido, promessa proibida, review gating, cobrança errada ou qualidade abaixo do padrão premium.

Escalar quando: piloto provou conversão, entrega, suporte, margem e retenção inicial, e o gargalo é volume, e não qualidade ou entendimento da oferta.

Pivotar quando: o sinal real mostrar que nicho, canal, preço, escopo ou promessa permitida não sustentam a operação, mesmo com execução correta. Pivotar exige decisão de Thomas e nova lista mestra, e não mudança silenciosa de agente.

Matar quando: canal, nicho ou teste não der sinal no prazo congelado, consumir suporte ou dinheiro sem caminho crível e continuar só por teimosia.

## 7. Riscos e contornos preparados

| Risco | Sinal cedo | Contorno lícito preparado | O que nunca fazer |
| --- | --- | --- | --- |
| Canal de disparo bloqueado | Queda de entrega, restrição, aviso da plataforma | Pausar volume, revisar base legal e texto, usar canal aprovado alternativo, ligação e canais de conteúdo com dinheiro entrando | Trocar de número para burlar, disfarçar remetente, insistir em quem saiu |
| BM ou conta de anúncio bloqueada | Anúncio parado, conta restrita | Revisar política, página e medição, usar conta do cliente correta, canal orgânico e busca local enquanto resolve | Prometer desbloqueio, usar conta de terceiro para fugir de regra |
| Gateway atrasado | Conta não aprovada, webhook falhando | Pix manual controlado com conferência, boleto ou cartão por caminho aprovado, venda só com registro financeiro | Cobrar em conta pessoal sem registro, confirmar pagamento sem prova |
| Contrato atrasado | Advogado sem retorno, cláusula aberta | Vender só com aceite revisado disponível ou pausar assinatura e usar downsell com ficha revisada, conforme decisão jurídica | Assinar modelo não revisado como se estivesse pronto |
| IA respondendo errado | Reclamação, preço inventado, quente sem aviso | Reduzir autonomia, voltar para rascunho humano, corrigir variável e testar de novo | Esconder erro, afirmar que era humano, apagar conversa |
| Suporte estourando | Fila fora do horário, atraso repetido | Limitar coorte, reforçar triagem, ajustar escopo e preço com decisão | Prometer 24 horas sem equipe, deixar cliente sem resposta em silêncio |
| Qualidade premium caindo | Material genérico, retrabalho, cliente comparando com template | Reduzir volume, voltar para produção assistida por agente com QA e medir tempo real | Escalar template chamando de premium |
| Cancelamento alto | Saída no primeiro ciclo, reclamação de promessa | Revisar venda, onboarding, primeira entrega e relatório, sem mudar regra de devolução sem decisão e revisão | Prender cliente, dificultar cancelamento, prometer resultado para reter |

## 8. Marcos de decisão de Thomas

1. Antes da Fase 3: base legal de prospecção, canal e texto padrão.
2. Antes da Fase 5: gateway, nota ou recibo, vencimento, atraso, contrato final e escopo do downsell.
3. Antes da Fase 6: autonomia da IA, textos, transferência e definição de problema grave fora do suporte.
4. Antes da Fase 8: tamanho da coorte piloto, nicho e cidade do piloto e critério de matar.
5. Antes da Fase 9: canal novo, nicho novo, contratação e teto de suporte.
6. A qualquer tempo: preço, promessa, escopo, gasto, envio fora de padrão, apagar dado e fechar negócio fora do padrão.

## 9. Saída de cada revisão de roadmap

Toda revisão termina com: fase atual, itens sim, parcial e não, evidência, teto consumido, teto restante, bloqueio com dono, contorno preparado, próximo passo único e decisão que só Thomas pode tomar. Sem isso, a revisão é conversa, e não governança.
