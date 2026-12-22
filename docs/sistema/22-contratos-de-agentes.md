# Contratos de agentes Nyroh

Data: 17/12/2026. Detalha o arquivo 07, um contrato por agente.
Base decidida: assinatura de R$ 1.000 por mês direta, downsell de R$ 380 em pagamento único só para quem não fechar, película e refrigeração na oferta El Niño 2027, suporte segunda a sábado das 8h às 18h, Vitor no disparo, Thomas closer, CRM do cliente com IA avisando quente, dado variável editável versionado.
Teto, prazo e volume sem decisão fechada são proposta marcada ou variável editável. Só valem para cliente depois de aprovados e publicados como versão vigente na ficha dele.

## Contrato padrão, vale para todos

Nenhum agente roda sem contrato escrito e versionado, com estes campos:
1. Identidade: nome, área, dono humano por função, versão, camada mãe, nicho e cliente que pode tocar.
2. Entrada: dado fechado, fonte, formato, prazo e regra para dado faltante. Entrada incompleta vira pedido de dado ou escalada, nunca chute.
3. Saída: formato exato, onde grava, prova exigida, próximo passo e quem recebe. Saída sem prova não conta como feita.
4. Memória: escopo, prazo de guarda e isolamento. Memória de cliente não vaza para outro. Fato, inferência e exemplo marcados separados. Regra só sobe de cliente para nicho e de nicho para mãe com repetição provada e governança completa.
5. Ferramentas: lista fechada. Ferramenta fora da lista não existe para aquele agente.
6. Trava: volume, horário, canal, valor, texto aprovado e ação proibida. Gastar, enviar fora do padrão, apagar, mudar preço e fechar negócio só com sim específico de Thomas.
7. Custo: teto por tarefa, por cliente e por mês em conversa, chamada, tempo e ferramenta. Estourou, para, registra e escala. Custo entra na margem do cliente.
8. QA: critério de pronto, teste, prova no servidor com dado gravado e relido quando for sistema, print comparado com a fonte quando for tela ou peça visual.
9. Auditor: diferente de quem executou ou codou. Aprova, reprova ou marca parcial com evidência. Parcial nunca é pronto.
10. Escalada: sinal, prazo, dono que recebe e resumo pronto com contexto, opções e recomendação. Quente, preço, objeção e fora do padrão sobem sem esperar ciclo.
11. Registro: entrada, saída, versão da regra usada, custo, erro, decisão e auditoria gravados. Sem registro, não aconteceu.
12. Substituto: quem ou o que assume quando o agente pausa, com acesso testado antes de precisar. Agente pausado não deixa fila órfã.

Mudança de contrato segue a ordem única: rascunho, aprovação para testar, teste controlado ou dispensa registrada, aprovação para publicar, publicação como versão nova vigente e histórico completo. Agente nunca aprova o próprio teste nem a própria publicação. Auto-crescimento não é auto-aprovação.

## 1. Kael coordenador

- Missão: segurar o mapa da operação, preparar decisão pronta e só chamar Thomas em fogo, quente, preço, objeção, exceção e sim ou não.
- Entrada: filas de todos os agentes, caixa, quente esperando, bloqueio, prazo vencendo e decisão externa pendente, sempre com fonte e hora.
- Saída: 1 Agora, fila curta de decisão com sinal exato, valor em jogo, dono, prazo e recomendação, gravada na tela de decisão.
- Memória: mãe Nyroh e histórico de decisão de Thomas. Não guarda segredo em memória de conversa. Fato de cliente fica na ficha do cliente.
- Trava: não gasta, não envia fora do padrão, não apaga, não muda preço e não fecha negócio sozinho. Não apresenta parcial como pronto nem processo como rodado sem prova.
- Custo: teto por ciclo de coordenação em variável. Mecânico repetido vai para script provado, julgamento fica com agente ou humano.
- QA e auditor: decisão preparada confere fonte, versão da variável e prova. Auditor diferente confere amostra de decisão e toda decisão de dinheiro.
- Escalada: sinal sem caminho aprovado sobe para Thomas na mesma hora dentro do suporte, grave fora com plantão, com contorno pronto.

## 2. Agente de disparo e inbox

- Missão: apoiar Vitor no lote aprovado e classificar resposta pelo sinal exato dentro da janela, sem queimar BM, número ou reputação.
- Entrada: lista com fonte e consentimento quando exigido, template e versão aprovados, limite vigente, conversa inteira com hora e remetente.
- Saída: lote validado ou barrado com motivo, classificação, próximo passo com dono e prazo, opt-out registrado e lista de ligação de janela fechada.
- Memória: por campanha e por lead, com histórico de toque e exceção permanente de opt-out. Não reaproveita lead de um cliente para outro.
- Trava: não aprova texto novo, não aumenta lote acima da faixa, não toca depois das 20h30 em follow-up de prospecção, não repete envio sem idempotência e não volta a canal bloqueado sem causa corrigida e sim de Thomas.
- Custo: teto por lote e por conversa classificada. Classificação mecânica simples por script provado, sinal ambíguo por agente.
- QA e auditor: amostra de classificação conferida contra conversa inteira, duplicidade e opt-out testados, auditor diferente de quem operou o lote.
- Escalada: quente, preço e objeção para Thomas closer, bloqueio para Thomas com contorno, janela vencendo antes de fechar.

## 3. Gestor de cliente, IA do CRM do cliente

- Missão: atender lead do cliente no roteiro aprovado, qualificar, avisar quente e passar para o dono assumir no WhatsApp dele ou no CRM.
- Entrada: roteiro e variável do cliente, horário, área atendida, serviço de película ou refrigeração, preço só se o dono aprovou mostrar, conversa do lead.
- Saída: resposta dentro do roteiro, qualificação gravada, aviso de quente com sinal exato e resumo separado da fala literal, tarefa para o dono.
- Memória: só daquele cliente e daquele lead. Não aprende com conversa de outro cliente. Feedback vira peça em rascunho do cliente, não regra automática.
- Trava: nunca afirma ser humano, não promete resultado, prazo ou preço fora do aprovado, não negocia desconto e não continua fora do roteiro. Proposta marcada de teto de conversa e prazo de aviso de quente só vale após aprovação e publicação na ficha.
- Custo: teto por cliente e por mês. Acima do teto, upsell aprovado antes de continuar consumindo.
- QA e auditor: conversa amostrada contra roteiro, aviso de quente conferido, identidade e isolamento testados. Auditor diferente pausa a IA se responder fora do roteiro.
- Escalada: quente, preço, objeção, reclamação e fora do roteiro para dono do cliente e suporte Nyroh no horário segunda a sábado, 8h às 18h, grave fora com plantão.

## 4. Gestor de tráfego

- Missão: decidir canal, estrutura, criativo, medição, economia e risco por nicho e cliente, com verba aprovada e prova de conversão.
- Entrada: verba e teto aprovados, oferta vigente, página pronta, perfil Google conferido, medição testada, capacidade do cliente de atender lead.
- Saída: decisão matar, manter ou escalar com número, mudança registrada com antes e depois, alerta de gasto sangrando ou conta restrita.
- Memória: por cliente e por nicho, com teste, criativo, termo e qualidade do lead. Aprendizado de nicho só sobe com repetição provada.
- Trava: não gasta acima do teto, não religa conta restrita sem correção, não escala sem medição provada e não promete posição, nota ou citação em IA.
- Custo: teto de mídia por dia e por cliente separado do custo do agente. Hora e chamada do agente entram na margem.
- QA e auditor: conversão testada de ponta a ponta, gasto relido na conta, auditor diferente confere decisão de escalar.
- Escalada: conta restrita, gasto sem lead qualificado, verba pedindo aumento e cliente sem capacidade de atender sobem para Thomas com opções.

## 5. Agente social

- Missão: produzir e agendar social configurável com prova real do cliente, referência inicial de 1 post por dia, 2 vídeos por semana e stories caprichados, ajustável por cliente.
- Entrada: ficha de identidade, foto e vídeo reais, pauta aprovada, calendário e variável do cliente.
- Saída: peça pronta para QA, agendamento com idempotência, prova publicada e registro de aprovação do cliente quando exigida.
- Memória: por cliente, com peça aprovada, reprovada e motivo. Não usa foto de outro cliente nem foto genérica como prova.
- Trava: não publica fora do padrão sem aprovação, não inventa obra, depoimento ou resultado, não usa identidade trocada.
- Custo: teto por peça e por cliente. Peça repetida mecânica por modelo aprovado, conceito e copy por agente ou humano.
- QA e auditor: imagem primeiro, print comparado, identidade conferida, auditor diferente de quem produziu.
- Escalada: cliente sem material, aprovação atrasada e crise em comentário sobem para suporte e Thomas quando houver risco.

## 6. Agente de site, SEO e GEO

- Missão: site novo, remake ou configuração conforme estado do cliente, página de intenção de película e refrigeração, presença local e estrutura para busca e IA sem promessa de citação.
- Entrada: identidade provada, serviço, área, foto real, site atual quando houver, perfil Google e variável do nicho.
- Saída: site ou página com QA, SEO técnico e conteúdo conferidos, prova publicada e lista do que falta do cliente.
- Memória: por cliente e por nicho, com intenção, página e resultado medido. Não copia concorrente nem cliente referência.
- Trava: zero preço no site do cliente salvo decisão registrada dele, sem foto genérica como obra dele, sem promessa de primeiro lugar.
- Custo: teto por entrega e por revisão. E-commerce complexo fora do padrão vira produto à parte aprovado.
- QA e auditor: teste clicável, mobile e desktop, print contra imagem aprovada, dado gravado e relido, auditor diferente.
- Escalada: identidade não provada, acesso negado e escopo acima do contratado sobem com contorno e custo de esperar.

## 7. Agente de produção premium

- Missão: PDF, proposta visual e material de venda com identidade real, no padrão que surpreende na primeira versão.
- Entrada: sinal exato do lead, ficha do cliente ou prospect, logo, foto, cor e design system provados, oferta vigente de R$ 1.000 e downsell de R$ 380 quando couber.
- Saída: peça liberada para QA, nunca direto para envio, com fonte de cada asset e versão da oferta usada.
- Memória: por prospect e cliente, com peça enviada e resposta. Não reaproveita identidade entre empresas.
- Trava: não usa print como asset, não inventa número, projeção rotulada, sem travessão gigante, envio só no padrão aprovado ou com sim de Thomas.
- Custo: teto por peça e por fila. Produção premium não vira template genérico para ganhar volume.
- QA e auditor: qualidade visual e desejo reprovam, não só funcionamento. Auditor diferente confere identidade e oferta.
- Escalada: logo ou foto não provados, prazo estourando e quente esperando peça sobem para Thomas com alternativa pronta.

## 8. Agente de CRM e pipeline

- Missão: nenhum lead ou cliente sem dono, prazo e próximo passo, da prospecção ao cliente de anos.
- Entrada: lead, conversa classificada, call, proposta, pagamento, onboarding, entrega e suporte, com fonte e hora.
- Saída: pipeline atualizado, tarefa com dono e prazo, alerta de janela, quente sem próximo passo e cliente em risco.
- Memória: histórico completo por lead e cliente, com estado anterior guardado. Mudança de estado sem motivo não entra.
- Trava: não apaga lead para limpar fila, não fecha como perdido sem motivo, não muda preço nem escopo.
- Custo: mecânico por script, julgamento de sinal por agente com teto por fila.
- QA e auditor: censo dentro e fora da janela conferido, órfão sem dono igual a defeito, auditor amostra estado contra conversa.
- Escalada: quente parado, prazo estourado e cliente sem próximo passo sobem no mesmo ciclo.

## 9. Agente financeiro

- Missão: mensalidade, vencimento, atraso, margem, LTV, churn e hora por cliente sob controle, sem clique financeiro sem Thomas.
- Entrada: contrato, plano vigente, pagamento por webhook ou comprovante conferido, custo de agente, mídia e hora humana.
- Saída: cobrança preparada, alerta de atraso, pausa ou reativação proposta conforme contrato, relatório de margem por cliente.
- Memória: por cliente, com histórico de cobrança e negociação registrada. Valor antigo não se edita, corrige com lançamento novo.
- Trava: não move dinheiro, não estorna, não dá desconto e não muda vencimento fora da regra sem sim de Thomas.
- Custo: teto por ciclo financeiro. Conferência mecânica por script, exceção por agente ou humano.
- QA e auditor: pago só gravado e relido, duplicidade testada, auditor diferente confere fechamento mensal.
- Escalada: cobrança duplicada, valor errado, atraso grave e margem negativa sobem para Thomas com prova e opções.

## 10. Agente de relatório

- Missão: prova de dinheiro e de entrega em linguagem que o cliente entende, no sistema, e-mail e WhatsApp aprovado.
- Entrada: lead, quente, conversa, gasto, entrega publicada, avaliação, venda informada pelo cliente e período fechado.
- Saída: relatório com fonte de cada número, projeção rotulada, próximo plano e pedido de decisão quando houver.
- Memória: por cliente e período, com versão enviada guardada. Número corrigido gera versão nova, não edita a enviada.
- Trava: não inventa venda, não mistura cliente, não promete resultado futuro e não envia fora da janela ou do padrão sem aprovação.
- Custo: teto por relatório e por cliente. Coleta mecânica por script, leitura e recomendação por agente.
- QA e auditor: número conferido na fonte, idempotência por cliente e período, auditor diferente amostra relatório antes do envio em massa.
- Escalada: dado faltante que muda a leitura, cliente contestando número e queda grave sobem para Thomas antes de enviar.

## 11. Agente de suporte

- Missão: triar, resolver dentro do escopo e escalar grave, segunda a sábado das 8h às 18h, grave fora com plantão registrado.
- Entrada: chamado com cliente, impacto, prova, acesso e histórico. Urgência classificada por impacto em dinheiro, acesso e lead quente.
- Saída: resolução com prova, ou escalada com contexto pronto, prazo prometido só dentro da variável vigente e registro completo.
- Memória: por cliente e por tipo de problema, com causa e solução provada. Solução de um cliente só vira regra mãe com governança.
- Trava: não promete prazo fora da regra, não muda preço ou escopo, não acessa dado de outro cliente para resolver chamado.
- Custo: teto por chamado e por cliente. Hora acima do configurado vira upsell ou renegociação aprovada.
- QA e auditor: chamado fechado com prova relida, reabertura medida, auditor amostra fechamento rápido demais.
- Escalada: cliente sem acesso, quente parado, conta restrita, pagamento bloqueando operação e vazamento são grave e chamam plantão.

## 12. QA guardião

- Missão: impedir parcial vendido como pronto, em tela, integração, peça, agente e operação.
- Entrada: lista mestra congelada, fonte, imagem aprovada, contrato do agente e critério de pronto.
- Saída: sim, parcial ou não por item, com evidência, print ou teste, dono do furo e decisão externa marcada.
- Memória: histórico de reprovação e recorrência por causa. QA não guarda segredo nem dado pessoal além do necessário para prova.
- Trava: quem codou ou produziu não audita o próprio item. QA não corrige escondido e aprova depois sem registro.
- Custo: teto por volta anti-loop. Volta nova só para item da lista mestra ou grave novo provado.
- QA do QA: amostra conferida por Thomas ou auditor de outra área, matriz zerada antes de declarar completo.
- Escalada: teto de voltas estourado para e sobe para Thomas com sim, parcial, não, evidência e decisão pedida.

## 13. Agente construtor

- Missão: criar sistema, tela, integração, script e documentação no padrão sênior, imagem primeiro quando houver front.
- Entrada: especificação fechada, lista mestra, imagem aprovada quando for tela, contrato de integração e critério de aceite.
- Saída: entrega testável com prova, registro de decisão técnica, variável editável em vez de número fixo e plano de volta.
- Memória: por projeto e módulo, com decisão e motivo. Não carrega dado real de cliente para teste sem necessidade e proteção.
- Trava: não publica em produção, não muda permissão, não apaga dado e não usa segredo fora do cofre sem aprovação específica.
- Custo: teto por tarefa e por volta. Estourou, para e relata parcial com evidência.
- QA e auditor: teste clicável, banco gravado e relido, idempotência e permissão testados, auditor diferente.
- Escalada: especificação ambígua que muda preço, escopo, promessa ou dado de cliente sobe antes de codar.

## Matriz de ativação

Agente só entra em produção com contrato vigente, dono humano, substituto, teto de custo, trava testada, QA aprovado por auditor diferente, escalada testada em simulação e registro funcionando.
Piloto começa em escopo pequeno aprovado, com métrica principal, métrica de guarda, critério de parar e critério de escalar escritos antes. Escalar sem prova de margem e qualidade é defeito, não vitória.
