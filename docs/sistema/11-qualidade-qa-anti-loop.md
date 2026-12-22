# Qualidade, QA, aceitação e anti-loop

## Princípio
QA é guardião, não conferência de tela. Nada é pronto porque abriu, porque o agente disse que fez ou porque o card mudou de cor. Pronto é: usuário certo, na tela certa, clicando de verdade, com o dado gravado no banco, relido depois, e conferido por auditor diferente de quem construiu.

Qualidade absoluta preservada: PDF, site, identidade, foto, logo, copy e julgamento de sinal ficam com IA e agente. Script só no mecânico e repetido, provando que preserva personalização real. Nada genérico ou template no que cliente vê. Escala de abordagem não é escala de produção premium.

## Lista mestra congelada
Antes de codar ou corrigir, congelar a lista mestra da entrega:
1. Todas as fontes: decisão de Thomas, documento desta pasta, tela imagem primeiro, regra da mãe, do nicho e do cliente, versão vigente de cada variável envolvida e marcação do que é proposta e do que é decisão. Número em proposta marcada nunca entra na lista mestra como regra vigente nem como promessa ao cliente.
2. Cada item com: id, fluxo, usuário, entrada, ação clicável, resultado esperado na tela, registro esperado no banco, prova exigida, severidade e dono.
3. Critério de pronto, teto de voltas, tempo e tokens quando der medir, ordem grave primeiro: segurança, dinheiro, fluxo do cliente, detalhe.
4. Item novo no meio só entra se for grave provado. Detalhe menor vira pendência conhecida com dono, não abre volta nova.
5. Lista congelada não se edita em silêncio. Mudança gera registro com motivo, quem aprovou e o que muda no aceite. Ver governança no arquivo 15.

## Regra de fechamento de item
Item só fecha com as três provas juntas:
1. Teste clicável na tela: pessoa ou agente auditor executa o fluxo real, do clique inicial ao resultado final, sem atalho por banco, sem dado mocado apresentado como real.
2. Prova no servidor: dado gravado e relido. Relido significa consultar de novo depois de gravar, de preferência em nova leitura ou nova sessão, e mostrar id, valor antes, valor depois, dono, data e hora.
3. Evidência guardada: print aberto comparado com a fonte, link, id do registro, resultado do teste e nome do auditor. Sem rastro, item continua aberto.

Parcial nunca conta como pronto. Completo só com zero não e zero parcial na lista mestra, exceto decisão externa marcada com dono. Se não zerou dentro do teto, parar e relatar sim, parcial e não com evidência, para decisão de Thomas. Nunca continuar auditando sozinho em loop.

## Matriz de aceitação dos fluxos críticos
Cada fluxo abaixo é item obrigatório da lista mestra quando a fase correspondente entrar. O teste é sempre clicável e a prova é sempre banco relido.

### 1. Login, papel e isolamento
- Clicável: Thomas, Vitor, produção, suporte, financeiro, administrador e cliente logam e veem só a área do papel. Segundo fator obrigatório para Thomas, Vitor, financeiro, administrador e cliente dono é pedido no login e em aparelho novo. Cliente A tenta abrir lead, conversa, financeiro, relatório e variável do cliente B por tela e por link direto, e é barrado. Papel sem permissão da camada tenta propor, aprovar teste, aprovar publicação, publicar e voltar atrás variável da mãe, e é barrado em cada ação sem permissão.
- Banco relido: sessão, papel e tentativa barrada registrados. Nenhum dado do cliente B aparece na leitura do cliente A.
- Reprova na hora: vazamento entre clientes, papel vendo financeiro sem necessidade, acesso de quem saiu da função ainda ativo.

### 2. Lead, dedup, consentimento e exceção
- Clicável: subir lote, lead repetido por telefone e empresa é sinalizado, lead em exceção permanente não entra em toque, opt-out tira o lead de qualquer fila futura.
- Banco relido: fonte, nicho, cidade, consentimento ou base registrada, exceção e opt-out gravados e relidos na ficha. Contagem do lote bate: recebidos igual a novos mais duplicados mais barrados.
- Reprova na hora: toque em quem pediu saída, lote sem fonte, duplicado gerando conversa dupla.

### 3. Inbox única e janela de conversa
- Clicável: resposta nova aparece com transcrição exata, hora e remetente. Janela de 24 horas visível e contando. Janela expirada bloqueia texto livre e gera tarefa de ligação com dono e contexto.
- Banco relido: mensagem original imutável, classificação, janela até e próximo passo gravados. Resumo nunca substitui a fala exata do cliente.
- Reprova na hora: citação inventada, áudio sem transcrição virando citação, follow-up depois das 20h30 ou depois de 24 horas da última mensagem do cliente.

### 4. Pipeline, proposta e call
- Clicável: lead anda de etapa com dono, prazo e próximo passo. Fila A que pediu proposta tem prioridade máxima. Call marcada com horário preenchido. Preço falado e objeção registrados na ficha.
- Banco relido: histórico de etapa com quem moveu, quando e por quê. Lead quente sem próximo passo aparece como defeito no relatório, não como esquecimento.
- Reprova na hora: quente parado sem dono, etapa pulada sem registro, proposta enviada sem aprovação quando fora do padrão.

### 5. Material, PDF e site
- Clicável: ficha de identidade com logo, foto, cor e design system provados na fonte do cliente. Imagem primeiro aprovada no processo antes do front. PDF e site abertos e comparados lado a lado com a fonte e com a imagem.
- Banco relido: fonte de cada foto e logo, versão enviada, prova de envio, sequência aprovada e auditor registrado.
- Reprova na hora: foto genérica ou print no lugar de foto real sem prova de zero foto, logo de outro, preço no site do cliente, texto com travessão gigante, site sem as seções combinadas, front pior que a referência. Pior que a referência não manda, diz que não conseguiu.

### 6. Contrato, pagamento e onboarding
- Clicável: contrato simples gerado com escopo configurado, R$ 1.000, verba fora, suporte das 8h às 18h sem prometer dia da semana enquanto dias da semana forem proposta marcada, sem fidelidade, sem devolução. Downsell, quando houver, aparece como pagamento único de R$ 380, nunca como primeiro mês. Pagamento por Pix, cartão ou boleto registrado. Onboarding na proposta marcada de até 48 horas, com checklist.
- Banco relido: contrato, vencimento, método, status de pagamento e checklist relidos na ficha do cliente. Clique final de dinheiro é de Thomas, sistema prepara e prova, não transfere.
- Reprova na hora: cliente ativo sem pagamento registrado, escopo vendido diferente do configurado, onboarding sem dono.

### 7. CRM do cliente e IA de atendimento
- Clicável: cliente loga, vê só o lead dele, IA ligada ou desligada conforme configuração, IA se identifica como IA, qualifica, avisa quente na proposta marcada de até 5 minutos dentro do horário de suporte vigente, dono assume no WhatsApp ou no CRM.
- Banco relido: conversa, qualificação, aviso de quente com hora, quem assumiu e desfecho gravados. Teto de piloto em proposta marcada de 100 conversas por cliente por mês respeitado enquanto for a versão vigente aprovada, acima disso é upsell aprovado antes.
- Reprova na hora: IA afirmando ser humano, preço ou promessa fora do roteiro, quente sem aviso, conversa de um cliente aparecendo para outro.

### 8. Social, tráfego e presença local
- Clicável: calendário configurável por cliente, referência de 1 post por dia, 2 vídeos por semana, stories caprichados, aprovação registrada. Campanha com verba, página certa e medição de ligação e WhatsApp. Google Meu Negócio completo com foto real e avaliação pedida igual para todos.
- Banco relido: conteúdo publicado com prova, gasto de mídia, conversa gerada, decisão de matar, manter ou escalar com motivo.
- Reprova na hora: review gating, avaliação falsa, promessa de primeiro lugar, campanha escalando sem medição de conversa e fechamento, verba do cliente passando pela Nyroh sem regra escrita e sim de Thomas.

### 9. Financeiro, atraso e pausa
- Clicável: mensalidade, vencimento no dia da contratação e, em proposta marcada a aprovar como variável, lembrete 3 dias antes e no vencimento, graça de 3 dias, pausa de entrega não essencial e 7 dias pausa operação. Relatório mensal fechado na proposta marcada de até dia 5 útil.
- Banco relido: cobrança, pagamento, atraso, pausa e reativação gravados e reconciliados com gateway e nota quando existirem. Ver arquivo 14.
- Reprova na hora: operação rodando para quem não pagou o mês seguinte, devolução fora da regra, número de relatório que não bate com o banco.

### 10. Cancelamento, exportação e saída
- Clicável: cancelou, usa até o fim do mês pago, depois para, sem devolução. Exportação dos dados na proposta marcada de até 15 dias, a aprovar como variável. Site, domínio, contas de anúncio e conteúdo ficam com o cliente quando pagos e em nome dele.
- Banco relido: data de cancelamento, fim do acesso, exportação entregue com prova, retenção do que a lei e o contrato mandam guardar.
- Reprova na hora: conta do cliente presa na Nyroh, dado apagado sem regra, acesso aberto depois do fim do mês pago.

### 11. Backup, restauração e vigia
- Clicável: backup na cadência de proposta marcada diária, visível com data e tamanho, restauração testada na cadência de proposta marcada mensal em ambiente separado, vigia parado gera alerta, nunca silêncio.
- Banco relido: restauração abre os registros e a contagem bate com a origem. Alerta de vigia parado fica registrado com hora e dono.
- Reprova na hora: backup que nunca foi restaurado, automação pulando em silêncio, ciclo que não rodou e ninguém soube.

### 12. Motor de variáveis, versão, teste, aprovação e exceção
- Clicável: propor rascunho de variável da mãe, de nicho, de cliente e de campanha. Rascunho não muda operação nem tela do cliente. Aprovar teste com a alçada certa e tentar testar sem aprovação para testar em tema de Thomas, e ser barrado. Rodar teste só no escopo marcado, com cliente em teste identificado na ficha e cliente fora do teste seguindo na versão vigente. Aprovar publicação como decisão separada da aprovação do teste. Publicar e ver a versão nova vigente com vigência. Tentar publicar valor fora da faixa permitida, e ser bloqueado com exceção gravada. Voltar atrás e ver versão nova publicada com valor antigo, sem apagar histórico. Cliente antigo continua na versão que assinou até migração aprovada e registrada.
- Banco relido: variável, versão, teste ou dispensa registrada, aprovação para testar, aprovação para publicar, exceção e histórico de mudança gravados e relidos com id, camada, escopo, valor antes, valor depois, autor, aprovadores, motivo, data e hora. Só uma versão vigente por chave, camada e escopo. Histórico editado ou apagado reprova na hora.
- Reprova na hora: rascunho valendo como regra, teste sem aprovação para testar quando a alçada exige, publicação sem aprovação para publicar, aprovação única valendo para teste e publicação, valor fora da faixa publicado, teste vazando para fora do escopo, regra de cliente virando regra de nicho ou da mãe sem repetição provada e aprovação, número em proposta marcada aparecendo como vigente ou como promessa ao cliente, exceção sem dono ou sem prazo esperando em silêncio.

## QA de regra nova e de mudança de variável

Regra nova, script novo, template novo, preço interno novo, ciclo novo e configuração padrão nova só fecham na lista mestra quando provam a ordem única inteira, igual em todos os arquivos: rascunho com motivo, impacto, camada e faixa, aprovação para testar quando houver teste, teste com métrica principal, métrica de guarda, critério de parar e critério de escalar ou dispensa registrada, aprovação para publicar distinta, publicação como versão vigente com vigência e histórico imutável com volta atrás possível. Auditor diferente de quem propôs, de quem codou e de quem aprovou confere a prova. Item de regra nova sem fonte que separe decisão de Thomas de proposta marcada fica aberto. Mudança que afeta cliente pagante prova que cliente antigo mantém a versão assinada ou que houve migração aprovada e registrada. Exceção gerada pela mudança prova dono, prazo, opções, recomendação e decisão registrada.

## Severidade e ordem de correção
1. P0, segurança e dinheiro: vazamento entre clientes, pagamento errado, envio proibido, opt-out ignorado, conta restrita sem alerta. Para a entrega.
2. P1, fluxo do cliente: quente sem aviso, janela vencida sem tarefa, onboarding travado, relatório errado. Corrige antes de qualquer detalhe.
3. P2, qualidade visível: front abaixo da referência, copy fraca, foto errada, número grande que não se lê. Não manda para cliente, mas não trava o que já está provado.
4. P3, detalhe menor: vira pendência conhecida com dono e data, não abre volta nova sozinho.

## Anti-loop na prática
1. Teto definido antes de começar: voltas, tempo e, quando der medir, tokens. Proposta de padrão: até 3 voltas de correção por lista mestra, depois para e relata. Thomas pode mudar o teto por missão.
2. Cada volta só corrige item da lista mestra ou grave novo provado, com evidência do defeito antes de corrigir.
3. Auditor diferente de quem codou em toda entrega crítica. Quem construiu não aprova o próprio trabalho.
4. Regressão: corrigir um item não pode quebrar item já fechado. Fluxos críticos 1, 2, 6, 7, 9 e 12 rodam de novo a cada volta.
5. Não zerou no teto: relatório sim, parcial e não, com evidência item a item, risco de seguir assim e decisão pedida a Thomas. Homologação com pessoa real fecha o que auditor interno não fecha.

## Aceite de Thomas e do cliente piloto
1. Thomas aceita vendo a coisa funcionando, com print aberto comparado com a fonte, não por relatório de texto.
2. Cliente piloto aceita usando: logou, viu lead dele, recebeu aviso de quente, recebeu relatório que entende. Uso real registrado vale mais que teste interno.
3. Aceite parcial é registrado como parcial, com o que falta, dono e prazo. Nunca vira pronto por cansaço.

## Métricas de QA
Medir por entrega e por mês: itens da lista mestra fechados com prova, parcial e não restantes, defeitos que escaparam para cliente, itens reabertos, voltas gastas contra o teto, tempo entre defeito achado e corrigido, e quantas entregas foram barradas antes de chegar ao cliente. QA bom barra antes, não explica depois.

## Prova por entrega
Arquivo, link, print, teste clicável executado, dado gravado e relido com id, fonte citada, auditor nomeado e parcial declarado. Sem prova, não afirma que rodou, não afirma que agente trabalhou, não afirma que cliente foi atendido.

## Dado variável editável em QA

Critério de QA, severidade, teto de voltas, prazo de correção e lista de fluxo crítico são dados variáveis editáveis, com versão, aprovação, teste e histórico, pela ordem única. Proposta marcada de padrão de até 3 voltas continua proposta até Thomas aprovar ou mudar por missão. QA lê sempre a versão vigente do critério e registra qual versão usou em cada aceite. Mudar critério no meio da entrega gera registro com motivo e quem aprovou, e não rebaixa item já reprovado em silêncio.

## Fluxo de decisão em QA

1. Sinal: item reprovado, defeito escapando para cliente, parcial repetido, exceção gerada por regra nova, prazo de correção estourando.
2. Caminho aprovado: corrigir pela ordem grave primeiro, dentro do teto de voltas, com regressão dos fluxos críticos e auditor diferente conferindo.
3. Prazo: prazo de correção por severidade é variável editável. Prazo estourado alerta dono do item e Thomas quando for P0 ou P1.
4. Exceção sobe para Thomas: não zerou dentro do teto, defeito grave novo provado fora da lista mestra, critério de aceite em disputa e decisão externa que trava o fechamento. Sobe com sim, parcial e não, evidência item a item, risco de seguir assim e decisão pedida. Parcial nunca vira pronto por cansaço.
