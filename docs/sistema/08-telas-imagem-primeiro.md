# Telas, imagem primeiro

Regra: antes de construir qualquer front, criar imagem completa da tela, claro, clean, sem overload, número grande, uma ação por vez. Depois construir seguindo a imagem. Print aberto comparado com a fonte antes de mandar para Thomas. Front que não for igual à imagem aprovada não se manda como pronto, diz que não conseguiu e mostra a diferença.

## Mapa de telas, dono e descrição da imagem
Cada tela tem dono primário, quem mais vê, ação principal e descrição do que a imagem precisa mostrar antes de codar. Imagem inclui estado vazio, erro, carregando, sem permissão e sucesso.

1. Hoje de Thomas. Dono: Thomas. Vê também: ninguém por padrão. Imagem: número grande do caixa e do quente, 1 Agora no centro, fogo, só confirmar, preço e objeção em lista curta. Ação: decidir.
2. Disparo do Vitor. Dono: Vitor. Vê também: Thomas. Imagem: lote atual, BM, número, template, limite, bloqueio e resultado por lote em números grandes. Ação: subir lead, pausar ou liberar lote aprovado.
3. Inbox única. Dono: funcionário de atendimento e Thomas. Vê também: closer na conversa dele. Imagem: conversa exata, hora, remetente, janela de 24 horas, classificação e próximo passo. Ação: responder dentro do padrão ou escalar.
4. Pipeline macro. Dono: Thomas. Vê também: Vitor na etapa de disparo, closer na etapa de call. Imagem: disparo, resposta, proposta, call, fechamento, onboarding, entrega e renovação com contagem e prazo vencendo. Ação: destravar etapa parada.
5. Ficha do lead. Dono: dono da fila. Vê também: Thomas e closer. Imagem: empresa, nicho, cidade, sinal exato, material enviado, objeção, dono e prazo. Ação: próximo passo com hora.
6. Ficha do cliente. Dono: Thomas e suporte. Vê também: produção e financeiro na parte deles. Imagem: configuração dos R$ 1.000, entregável, lead, financeiro, feedback e relatório. Ação: ver saúde do cliente e decidir.
7. CRM do cliente. Dono: cliente dono e equipe dele por papel. Vê também: suporte Nyroh só com necessidade registrada. Imagem simples no celular: lead dele, IA ligada, quente para assumir, conversa, orçamento e fechamento. Ação: assumir quente e fechar.
8. Produção. Dono: funcionário de produção. Vê também: Thomas e QA. Imagem: ficha de identidade, imagem primeiro, PDF, site, QA, auditor e prova de envio. Ação: produzir e passar pelo QA.
9. Tráfego. Dono: agente gestor de tráfego com Thomas aprovando gasto. Vê também: cliente só no relatório dele. Imagem: campanha, verba, conversa qualificada, custo e decisão matar, manter ou escalar. Ação: aprovar decisão com número.
10. Social. Dono: agente social e produção. Vê também: cliente dono para aprovar. Imagem: calendário configurável, post, vídeo, story, aprovação e prova publicada. Ação: aprovar ou pedir ajuste.
11. Financeiro. Dono: Thomas e financeiro interno. Vê também: cliente dono só na fatura dele. Imagem: mensalidade, vencimento, atraso, LTV, churn, margem e hora por cliente. Ação: cobrar, pausar ou renovar.
12. Agentes. Dono: Thomas e QA. Vê também: funcionário só no agente da área dele. Imagem: área de cada agente, fila, ciclo, erro, custo, peça criada e auditoria. Ação: pausar agente, aprovar regra ou escalar.
13. Cérebro. Dono: Thomas. Vê também: agente só no escopo dele. Imagem: mãe, nicho e cliente, regra, fonte, aprendizado e exceção. Ação: promover, corrigir ou matar regra.
14. Relatório. Dono: cliente dono recebe, agente de relatório monta, Thomas confere exceção. Imagem: dinheiro, conversa, orçamento, fechamento, custo, próximo plano, envio por e-mail e WhatsApp. Ação: cliente entende e renova.
15. Configuração. Dono: Thomas, cliente dono só na parte dele. Imagem: usuário, permissão, integração, template, limite e backup, com link para as telas de variáveis e de exceções. Ação: mudar com registro, nunca direto na versão vigente sem passar pela ordem única.
16. Suporte, contrato e pagamento do cliente. Dono: cliente dono e suporte. Imagem: ticket, status, contrato vigente, fatura, método e comprovante. Ação: pedir ajuda, pagar ou baixar prova.
17. Variáveis e versões, motor de variáveis. Dono: Thomas. Vê também: funcionário e agente só nas variáveis da área e da camada deles, cliente dono só nas variáveis editáveis da ficha dele. Imagem: lista por camada mãe, nicho, cliente e campanha, chave, valor vigente em número grande, faixa permitida, dono, fonte, versão, status entre rascunho, aguardando aprovação para testar, em teste, aguardando aprovação para publicar, vigente e substituída, vigência e histórico legível. Valor em proposta aparece marcado como proposta, nunca como vigente. Ação: propor rascunho, aprovar teste, acompanhar teste, aprovar publicação, publicar e voltar atrás, cada ação só para quem tem permissão da camada, com segundo fator onde for obrigatório. Estado fora da faixa mostra bloqueio e caminho de exceção, não botão de forçar.
18. Exceções e aprovações. Dono: Thomas. Vê também: dono do caminho na exceção dele, cliente dono só na exceção que depende dele. Imagem: fila de exceção com sinal original, fonte, hora, camada, prazo vencendo em número grande, o que já foi tentado, opções com custo e risco, recomendação e custo de esperar. Aprovação para testar e aprovação para publicar aparecem como decisões separadas, nunca um botão único que aprova tudo. Ação: decidir, aprovar, reprovar ou devolver com pedido de prova, sempre com registro. Exceção resolvida sai da fila e fica no histórico, nunca é apagada.

## Quem vê o quê, resumo
Thomas vê decisão, não bagunça. Vitor vê disparo sem ruído. Funcionário vê só a fila e a ficha da função dele. Agente vê fila fechada com critério, sem tela humana, pela entrada do contrato dele. Cliente vê só o dele, simples no celular, com papel fino da equipe dele.

## Experiência
Claro, clean, sem overload, número grande, uma ação por vez, pensado para decisão rápida. Nada mocado como real, exemplo marcado como exemplo. Tela de cliente sem jargão interno, sem custo interno e sem regra da mãe.

## Estado das telas
Imagens principais criadas em 17/12/2026 na pasta imagens, 12 telas REPROVADAS por Thomas como rascunho genérico, não aprovadas e não autorizam codar front: decisão de Thomas, disparo do Vitor, inbox e classificação, produção premium, venda e fechamento, onboarding, entrega mensal, CRM do cliente com IA quente, agentes, financeiro, variáveis scripts e preços, nicho película e refrigeração El Niño 2027. Suporte segunda a sábado, 8h às 18h, aparece nas imagens. Estado vazio, erro, carregando e sem permissão ainda precisam imagem própria antes de codar cada tela.

## Dado variável editável nas telas

Tela nenhuma guarda número, prazo, limite ou texto aprovado fixo no código da tela. Toda tela lê a versão vigente da variável certa, na camada certa, e mostra quando importa qual versão está valendo, desde quando e com qual fonte. Número em proposta marcada aparece como proposta na tela interna e não aparece como promessa na tela do cliente. Ficha do cliente mostra a configuração vigente dele e o histórico de mudança da ficha. Tela de agente, de cérebro e de configuração mostram regra vigente, rascunho e teste separados, para ninguém confundir proposta com regra valendo.

## Versão, aprovação, teste e histórico nas telas

Ordem única, igual em todos os arquivos, visível na tela de variáveis e versões: rascunho, aprovação para testar quando houver teste, teste ou dispensa registrada, aprovação para publicar, publicação da versão vigente e histórico imutável. A tela mostra quem propôs, quem aprovou o teste, resultado do teste, quem aprovou a publicação, valor antes e depois e motivo. Voltar atrás é ação registrada que publica versão nova, não botão de apagar. Cliente em teste aparece marcado como teste na ficha e na tela dele quando a mudança o afetar.

## Fluxo de decisão nas telas

1. Sinal: quente, prazo vencendo, bloqueio, exceção nova, aprovação aguardando, teste batendo critério de parar.
2. Caminho aprovado: tela certa mostra a ação principal daquele sinal, uma ação por vez, com dono e prazo. Hoje de Thomas mostra fogo, quente, preço, objeção e exceção que depende dele, sem bagunça.
3. Prazo: prazo vencendo aparece em número grande na tela do dono do caminho. Prazo estourado muda o estado do item e gera alerta, não some da tela.
4. Exceção: sinal sem caminho aprovado, valor fora da faixa e tema de alçada de Thomas aparecem na tela de exceções e aprovações, prontos para decidir, com opções e recomendação. Tela de cliente nunca mostra exceção interna, custo interno nem regra da mãe.


## Inventário único consolidado

Lista mestra são as 18 telas do mapa acima. Os 12 arquivos em telas/ agrupam: decisão cobre Hoje e Pipeline, inbox cobre Inbox e Ficha do lead, produção cobre Produção e parte de Social, venda cobre proposta e call, onboarding cobre Ficha do cliente inicial, entrega cobre Tráfego, Social e Relatório, cliente CRM é CRM do cliente, agentes cobre Agentes e Cérebro, financeiro cobre Financeiro e Suporte contrato pagamento, variáveis cobre Variáveis e Configuração, nicho cobre cérebro de nicho, disparo é Disparo. Exceções e aprovações é subvisão obrigatória da tela de decisão e de variáveis, com arquivo próprio a criar antes de codar esse front. Imagem aprovada por tela, estado e mobile continua pendente e bloqueia front, decisão externa de aprovação visual de Thomas.
