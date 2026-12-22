# Telas, aceite e estados Nyroh

Data: 17/12/2026. Liga cada tela de telas/ ao aceite clicável, aos estados obrigatórios e ao critério visual de reprovação.
Base decidida: assinatura de R$ 1.000 por mês direta, downsell de R$ 380 em pagamento único só depois de não fechar a assinatura, película e refrigeração na oferta El Niño 2027, suporte segunda a sábado das 8h às 18h, Vitor no disparo, Thomas closer, CRM do cliente com IA avisando quente, dado variável editável versionado.

## Aviso sobre imagens atuais

As imagens em imagens/ são genéricas e foram reprovadas por Thomas como rascunho. Elas não são referência aprovada, não provam tela pronta e não autorizam codar front seguindo aquele visual.
Regra que vale: especificação completa em telas/, imagem nova completa da tela e dos estados, conferência visual, só depois front seguindo a imagem aprovada. Front construído a partir de rascunho reprovado nasce reprovado.

## Regra mãe de aceite de tela

1. Aceite é por tela e por estado, não por sensação geral. Cada tela fecha com lista mestra congelada, teste clicável na tela real, dado gravado e relido do servidor e print aberto comparado lado a lado com a imagem aprovada.
2. Auditor diferente de quem construiu. Quem codou não aprova a própria tela.
3. Parcial nunca aparece como pronto, na tela nem no relatório. Parcial mostra o que fechou, o que falta, dono e prazo.
4. Zero não e zero parcial para declarar pronta, exceto decisão externa registrada com dono e prazo, declarada como pendência e não como aceite.
5. Mobile e desktop conferidos sem corte, sem overflow, com ação principal alcançável e número grande legível.
6. Dado mocado nunca aparece como real. Exemplo só marcado como exemplo. Proposta marcada como proposta, nunca como vigente nem promessa ao cliente.
7. Variável editável aparece com camada, versão vigente e histórico acessível para quem tem permissão. Tela não esconde se o valor é mãe, nicho, cliente ou campanha.
8. Permissão fina por papel e por cliente. Quem não tem permissão não vê dado, não vê botão e não descobre pela busca, por link direto ou por erro detalhado.

## Estados obrigatórios em toda tela

### Carregando
Esqueleto no formato da tela, sem número falso piscando, sem botão ativo sobre dado que ainda não chegou. Se demorar além do prazo da variável vigente, vira erro com plano B, não gira para sempre.

### Vazio
Explica o que falta, por que falta, quem destrava e qual é a próxima ação permitida para aquele papel. Vazio bom não é tela branca nem texto genérico. Exemplo de sentido: sem quente esperando é sucesso operacional e se diz assim, sem inventar tarefa.

### Erro
Diz o que falhou em linguagem clara, o que foi preservado, o que não foi feito, plano B e botão tentar de novo só quando repetir for seguro e idempotente. Erro técnico detalhado fica no registro para dono da integração, sem vazar segredo nem dado de outro cliente.

### Sem permissão
Tela limpa, sem vazar nome, valor, contagem ou existência do dado protegido. Mostra caminho para pedir acesso ao dono certo. Tentativa registrada quando for ação sensível.

### Sucesso
Prova gravada e relida do servidor: id, hora, quem fez, antes e depois quando houver mudança. Mensagem bonita sem reler o banco não é sucesso.

### Parcial
Mostra fechado, falta, dono, prazo e impacto. Ação principal vira destravar o item mais grave. Parcial de integração, de onboarding ou de entrega nunca se pinta de verde como pronto.

### Bloqueio externo
BM, número, API, pagamento, Google, Meta, e-mail ou storage caído mostram contorno preparado, custo de esperar e dono do contorno. Bloqueio relatado sem rota alternativa pronta reprova no aceite.

## Critério visual de reprovação, vale para as 12 telas

Reprova, sem discussão de gosto solto, quando:
1. Parece genérica, dashboard de card branco, cara de IA ou abaixo da imagem aprovada daquela tela.
2. Usa imagem genérica de imagens/ como referência final ou copia rascunho reprovado por Thomas.
3. Tem overload, mais de uma ação principal competindo, número importante pequeno ou hierarquia que obriga caçar botão.
4. Esconde prazo, dono, próximo passo, fonte, prova, versão da variável ou impacto em dinheiro.
5. Mistura proposta com vigente, exemplo com real, ou cliente com outro cliente.
6. Identidade do cliente trocada, foto genérica no lugar de foto real, logo não provado, print usado como asset ou preço no site do cliente sem decisão registrada dele.
7. Estado vazio, erro, carregando, sem permissão, sucesso ou parcial sem imagem própria aprovada antes de codar, ou estado quebrado descoberto só no teste.
8. Texto com travessão gigante, promessa de resultado, projeção sem rótulo ou fala de cliente resumida como citação.
9. Mobile corta ação principal, número ou prazo. Desktop estica sem respiro e perde leitura em segundos.
Visual aprovado é claro, clean, sem overload, número grande, uma ação por vez, pensado para ENTP com TDAH, identidade Nyroh consistente e desejo de produto premium que Thomas mostraria com orgulho.

## Aceite tela por tela

### 1. Decisão de Thomas
Fonte: [telas/01-decisao-thomas.md](telas/01-decisao-thomas.md)
- Aceite clicável: decidir fogo, quente, preço, objeção e exceção a partir da fila, aprovar, reprovar, devolver pedindo prova e adiar com hora, tudo gravado e relido.
- Vazio: sem decisão pendente, mostra caixa, quentes e próximo fogo com hora, sem inventar urgência.
- Erro e parcial: decisão salva pela metade mostra o que gravou e o que falta, sem fechar o item.
- Sem permissão: só Thomas decide gasto, envio fora do padrão, apagar, preço e fechamento. Outro papel nem vê valor em jogo protegido.
- Sucesso: decisão com prova, dono seguinte e prazo criados na mesma ação.
- Reprova visual se Thomas precisar ler parágrafo para entender o 1 Agora, ou se fogo e rotina tiverem o mesmo peso.

### 2. Disparo do Vitor
Fonte: [telas/02-vitor-disparo.md](telas/02-vitor-disparo.md)
- Aceite clicável: subir lista, conferir validação, opt-out e duplicidade, liberar só lote aprovado, pausar lote e ver bloqueio na hora.
- Vazio: sem lote, mostra próximo lote permitido, limite vigente e o que falta aprovar.
- Erro e bloqueio: BM ou número restrito pausa, protege janela de quem respondeu e mostra contorno de ligação e canal aprovado.
- Sem permissão: Vitor opera disparo e não aprova texto novo, preço ou exceção. Thomas supervisiona e decide retorno de canal bloqueado.
- Sucesso: lote com id, template e versão, limite consumido e prova de envio por lead, sem duplicar em retry.
- Reprova visual se limite, qualidade do número e risco de bloqueio não forem o número grande da tela.

### 3. Inbox e classificação
Fonte: [telas/03-inbox-classificacao.md](telas/03-inbox-classificacao.md)
- Aceite clicável: abrir conversa inteira, ver fala exata com hora e remetente, classificar pelo sinal, responder padrão, escalar preço e objeção e transformar janela fechada em ligação.
- Vazio: sem conversa nova, mostra janela vencendo e fila antiga separadas, sem misturar prioridade.
- Erro e parcial: mensagem não enviada fica visível com causa e tentativa, nunca some nem marca como respondida.
- Sem permissão: atendimento vê a fila dele, closer vê preço e objeção dele, cliente nunca vê inbox da Nyroh.
- Sucesso: próximo passo com dono e prazo gravados, janela de 24 horas recalculada da última fala do cliente.
- Reprova visual se resumo parecer citação, se janela não tiver contagem clara ou se houver dois botões principais.

### 4. Produção premium
Fonte: [telas/04-producao-premium.md](telas/04-producao-premium.md)
- Aceite clicável: montar PDF, site e material com logo, foto, cor e design system provados do cliente, imagem primeiro e liberar para QA.
- Vazio: sem material do cliente, lista o que falta pedir e o que já tem prova, sem preencher com foto genérica.
- Erro e parcial: peça sem identidade provada fica parcial com dono e prazo, não avança para envio.
- Sem permissão: produção cria, QA aprova, quem produziu não aprova a própria peça.
- Sucesso: peça com fonte de cada asset, versão, print comparado e QA registrado.
- Reprova visual se tiver cara de IA, identidade trocada, print como asset, preço no site do cliente ou seção genérica de película e refrigeração sem dor real do nicho.

### 5. Venda e fechamento
Fonte: [telas/05-venda-fechamento.md](telas/05-venda-fechamento.md)
- Aceite clicável: Thomas closer fecha assinatura de R$ 1.000, registra objeção, só então oferece downsell de R$ 380 com escopo fechado, gera cobrança e contrato sem promessa de resultado.
- Vazio: sem quente para fechar, mostra próximo quente, call marcada e motivo de perda recente, sem empurrar downsell para quem não recusou a assinatura.
- Erro e parcial: pagamento pendente não marca fechado. Contrato sem assinatura fica parcial com dono e prazo.
- Sem permissão: financeiro confere, não muda valor. Desconto, escopo e prazo fora do padrão pedem sim de Thomas.
- Sucesso: cliente, plano, valor, vencimento e onboarding criados e relidos, projeção rotulada como projeção.
- Reprova visual se R$ 380 parecer oferta principal, se R$ 1.000 parecer pacote engessado ou se promessa de resultado aparecer em qualquer estado.

### 6. Onboarding
Fonte: [telas/06-onboarding.md](telas/06-onboarding.md)
- Aceite clicável: acesso, perfil Google, site, social, tráfego, CRM do cliente e responsável provados um a um, com cliente dono entrando no login dele.
- Vazio: cliente novo sem material mostra pedido único organizado e prazo, sem cobrar item por item em rajada.
- Erro e parcial: item travado por acesso do cliente fica parcial com dono do lado certo, sem culpar cliente por trava interna.
- Sem permissão: cliente vê só o onboarding dele. Equipe dele por papel limitado e convite com prazo.
- Sucesso: operação ligada com prova de cada acesso e primeira entrega com data.
- Reprova visual se checklist esconder o item que trava dinheiro ou se sucesso aparecer antes de login e CRM provados.

### 7. Entrega mensal
Fonte: [telas/07-entrega-mensal.md](telas/07-entrega-mensal.md)
- Aceite clicável: ver e operar presença local, site com SEO e GEO, social configurável, Google Ads, Meta Ads, CRM, reativação consentida e relatório do mês.
- Vazio: mês sem entrega ainda mostra plano, data e dono, sem relatório vazio fingindo resultado.
- Erro e parcial: canal caído mostra impacto, contorno e o que foi entregue nos outros canais.
- Sem permissão: cliente vê resumo e prova dele, custo interno e margem só para Thomas e financeiro.
- Sucesso: relatório gravado e enviado por sistema, e-mail e WhatsApp aprovado, com número conferido na fonte.
- Reprova visual se métrica vaidade ocupar o lugar de lead, quente, venda e dinheiro, ou se social configurável parecer pacote fixo igual para todo cliente.

### 8. CRM do cliente com IA quente
Fonte: [telas/08-cliente-crm-ia-quente.md](telas/08-cliente-crm-ia-quente.md)
- Aceite clicável: cliente dono vê só os leads dele no celular, IA atendendo no roteiro aprovado, aviso de quente e botão assumir quente levando ao WhatsApp ou à conversa no CRM.
- Vazio: sem lead, explica canal ligado, última prova de funcionamento e o que a Nyroh está fazendo, sem inventar lead.
- Erro e parcial: IA pausada ou fora do roteiro mostra humano assumindo, fala exata registrada e causa em correção.
- Sem permissão: isolamento total entre clientes, equipe do cliente por papel, exportar e apagar só dono com registro.
- Sucesso: quente assumido com hora, dono e próximo passo, IA nunca afirmando ser humano.
- Reprova visual se cliente precisar de manual para assumir quente, se aviso não for o elemento maior ou se lead de outro cliente aparecer em qualquer estado, inclusive erro e busca.

### 9. Agentes operando
Fonte: [telas/09-agentes.md](telas/09-agentes.md)
- Aceite clicável: ver cada agente, fila, ciclo, custo, erro, peça criada por feedback, auditoria e pausar agente com confirmação e consequência escrita.
- Vazio: agente sem fila mostra último ciclo provado e próximo ciclo, sem fingir trabalho.
- Erro e parcial: agente parado, teto estourado ou auditoria parcial aparecem como fogo ou parcial com dono, nunca silêncio.
- Sem permissão: funcionário só no agente da área dele. Agente não aprova a própria peça nem muda permissão.
- Sucesso: exceção decidida por Thomas com versão da regra, custo e prova gravados.
- Reprova visual se custo por cliente, erro repetido e escalada ficarem escondidos atrás de gráfico bonito.

### 10. Financeiro
Fonte: [telas/10-financeiro.md](telas/10-financeiro.md)
- Aceite clicável: mensalidade de R$ 1.000, downsell de R$ 380, vencimento, atraso, pausa, reativação, margem, LTV, churn e hora por cliente, com cobrança preparada e clique final de Thomas.
- Vazio: sem vencimento grave, mostra caixa recorrente, próximo vencimento e cliente em risco, sem alerta falso.
- Erro e parcial: pagamento incerto, duplicado ou valor errado para nova cobrança e sobe para Thomas com prova.
- Sem permissão: cliente só na fatura dele. Financeiro interno não edita valor sem registro e sim de Thomas.
- Sucesso: pago só com comprovante ou webhook conferido, gravado e relido.
- Reprova visual se atraso, margem negativa ou hora estourada não forem leitura de segundos, ou se downsell misturar com recorrência.

### 11. Variáveis, scripts e preços
Fonte: [telas/11-variaveis-scripts-precos.md](telas/11-variaveis-scripts-precos.md)
- Aceite clicável: propor rascunho, aprovar para testar, testar ou dispensar com motivo, aprovar para publicar, publicar versão vigente e voltar atrás criando versão nova.
- Vazio: variável sem versão vigente mostra que não vale para cliente e quem aprova.
- Erro e parcial: teste sem métrica de guarda ou publicação sem aprovação distinta fica bloqueado com motivo claro.
- Sem permissão: ver, propor, aprovar teste, aprovar publicação, publicar e voltar atrás são permissões separadas por camada.
- Sucesso: versão vigente com camada, faixa, dono, fonte, vigência e histórico completo relidos.
- Reprova visual se proposta e vigente tiverem a mesma cor e peso, ou se preço, script e prazo parecerem texto solto editável sem versão.

### 12. Nicho El Niño 2027
Fonte: [telas/12-nicho-elnino-2027.md](telas/12-nicho-elnino-2027.md)
- Aceite clicável: operar película e refrigeração com dor, linguagem, script, criativo, página e métrica próprios dentro da mãe Nyroh, ajustando filho nichado sem quebrar regra mãe.
- Vazio: nicho sem campanha ativa mostra prova de demanda, capacidade e próximo teste aprovado, sem prometer verão nem resultado.
- Erro e parcial: script ou criativo reprovado fica em rascunho do nicho, sem vazar para cliente.
- Sem permissão: Vitor, closer e agentes do nicho só na camada deles. Mudança de oferta e preço sobe para Thomas.
- Sucesso: versão do filho nichado publicada com teste, métrica principal e métrica de guarda.
- Reprova visual se película e refrigeração parecerem o mesmo cliente genérico de calor, ou se El Niño 2027 virar promessa de agenda cheia garantida.

## Matriz final de entrega de tela

Para cada uma das 12 telas, registrar sim, parcial ou não em: imagem aprovada, estados com imagem própria, teste clicável, banco gravado e relido, permissão e isolamento, variável vigente, integração e bloqueio, mobile, desktop, print comparado e auditor diferente.
Entrega completa só com zero não e zero parcial, exceto decisão externa com dono e prazo declarada. Rascunho genérico de imagens/ não conta como imagem aprovada em nenhum item.
