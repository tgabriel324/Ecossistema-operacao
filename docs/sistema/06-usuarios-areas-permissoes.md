# Usuários, áreas e permissões

## Princípio
Permissão fina, papel mínimo necessário, isolamento total por cliente. Quem não precisa ver, não vê. Quem não precisa aprovar, não aprova. Toda ação sensível gera registro de quem fez, quando, em qual cliente, com qual resultado. Acesso removido no mesmo dia em que a pessoa sai da função. Senha forte para todos. Segundo fator obrigatório para Thomas, Vitor, financeiro, administrador e cliente dono, sem exceção entre arquivos. Segundo fator onde couber para os demais papéis. Aparelho novo pede segundo fator de quem tem segundo fator ativo, e de papel obrigatório sempre.

## Thomas, dono
Vê tudo. Decide fogo, quente, preço, objeção, aprovação, dinheiro, contrato e fechamento. Tela com 1 Agora, número grande, uma ação por vez. Único papel que pode aprovar gasto, envio fora do padrão, apagar dado, mudar preço, liberar exceção e fechar negócio em nome da Nyroh.

## Vitor, disparo
Sobe lead, vê BM, número, template, limite, bloqueio, lote e resultado por lote. Não vê financeiro de cliente nem conversa fora da área dele sem necessidade registrada. Pode pausar lote por risco de bloqueio, não pode mudar oferta, preço nem texto aprovado sem sim de Thomas.

## Funcionário interno, por função
Função importa, pessoa pode trocar. Cada funcionário entra só na sua área.

1. Ligação e atendimento: liga, qualifica, agenda call, registra sinal exato, passa quente para closer. Vê ficha do lead da sua fila, não vê financeiro nem cérebro mãe.
2. Produção: site, social, criativo e material, com ficha de identidade e QA antes de entregar. Vê cliente atribuído, não vê lead de disparo nem margem.
3. Closer: call, preço, objeção e fechamento. Por enquanto Thomas. Depois, pessoa treinada com roteiro, gravação aprovada e auditoria. Vê quente e proposta, não altera contrato sozinho.
4. Suporte: responde dentro do escopo das 8h às 18h. Dias decididos por Thomas: segunda a sábado. Até aprovar, suporte não promete dia da semana ao cliente. Grave fora do horário vigente é cliente sem acesso, lead quente parado, conta restrita ou pagamento bloqueando operação. Vê ticket e status do cliente, não vê custo interno.
5. Financeiro interno: cobrança, atraso, conciliação e nota. Vê pagamento e contrato, não vê conversa de lead nem altera entrega.
6. Ligação por enquanto é Thomas ou pessoa nomeada por ele, fila sem dono não existe.

## Cliente, papel fino dentro do negócio dele
Cliente loga e vê só o dele: lead dele, conversa, entregável, relatório, financeiro dele e suporte. Configura IA de atendimento dentro do aprovado. Não vê outro cliente, custo interno, margem, regra da mãe nem lead de disparo da Nyroh.

Dentro do cliente, papel separado por pessoa da equipe dele:

1. Cliente dono: tudo do negócio dele. Convida e remove equipe, aprova conteúdo, configura IA, vê financeiro, altera dados da empresa, pede suporte, cancela ou renova conforme contrato. Único do lado do cliente que pode aprovar gasto de mídia e mudar preço do serviço dele.
2. Gerente do cliente: vê lead, conversa, relatório e entregável. Atribui vendedor, aprova conteúdo se o dono delegar por escrito no sistema. Não vê fatura se o dono não liberar, não remove o dono, não muda contrato.
3. Vendedor ou atendente do cliente: vê só lead atribuído a ele ou fila liberada pelo dono. Responde conversa, registra orçamento, marca fechamento. Não exporta base inteira, não vê financeiro, não muda configuração da IA.
4. Financeiro do cliente: vê fatura, vencimento, método de pagamento e comprovante. Não vê conversa nem lead.
5. Só leitura do cliente: vê relatório e entregável, não responde, não aprova, não exporta.
6. Equipe do cliente loga com papel limitado ao negócio dele, convite com prazo, remoção imediata pelo dono ou por Thomas em caso de risco.

## Agente como usuário de serviço
Gestor de tráfego, gestor de cliente, social, SEO GEO, site, CRM, financeiro e QA. Cada um com área, memória, ciclo, trava e prova. Agente tem credencial própria de serviço, escopo fechado por cliente e por tarefa, sem login humano, sem acesso a outro cliente. Agente não aprova o próprio trabalho em entrega crítica, não muda permissão, não apaga dado, não move dinheiro.

## Lead
Não loga. Existe como conversa, etapa, prazo, consentimento e próximo passo. Dado do lead só aparece para dono da fila, cliente dono daquele lead e agente atribuído.

## Matriz fina, regra de leitura
Para cada recurso vale ver, criar, editar, aprovar, exportar e apagar como permissões separadas. Exemplo: vendedor do cliente pode ver e editar lead dele, não pode exportar nem apagar. Produção pode criar entregável, não pode aprovar a própria entrega. Vitor pode criar lote, não pode aprovar texto novo. Financeiro pode ver pagamento, não pode editar valor sem registro e sim de Thomas. Exportação de base, apagar, mudar preço, mudar permissão e liberar exceção são sempre ação de dono, com registro.

## Travas de permissão
Isolamento por cliente em toda consulta, nunca confiar só na tela. Tentativa de acesso fora do escopo bloqueia e registra. Sessão com prazo, aparelho novo pede segundo fator. Compartilhar login é proibido, cada pessoa tem o seu. Auditoria de acesso revisada em ciclo de proposta marcada semanal, por Thomas ou QA, cadência guardada como variável.

## Dado variável e permissão por camada

Permissão de variável é separada por camada e por ação: ver, propor rascunho, aprovar teste, aprovar publicação, publicar, voltar atrás e ver histórico são permissões distintas. Quem propõe nunca aprova o próprio teste nem a própria publicação em tema crítico. Agente propõe rascunho e executa teste aprovado, nunca aprova, publica ou volta atrás sozinho.

1. Camada mãe: Thomas vê, aprova teste, aprova publicação e autoriza voltar atrás. Kael, funcionário da área e agente podem propor rascunho com sinal e prova. Ajuste dentro de faixa permitida já aprovada por Thomas pode ter teste e publicação aprovados na operação, por função nomeada, com o mesmo registro. Fora da faixa, o sistema bloqueia publicar e vira exceção para Thomas. Cliente não vê variável da mãe.
2. Camada nicho: Thomas aprova teste e publicação de script de abordagem, promessa, preço filtro e canal novo. Operação pode propor e, dentro do padrão aprovado, aprovar ajuste de criativo. Vitor propõe variável de disparo do nicho, não aprova texto novo nem muda oferta. Cliente de outro nicho não vê.
3. Camada cliente: cliente dono vê e muda a parte dele dentro da faixa aprovada, por exemplo quantidade contratada de social, IA ligada ou desligada e equipe dele, com registro. Gerente do cliente só muda o que o dono delegar por escrito no sistema. Vendedor, financeiro do cliente e só leitura não mudam variável. Nyroh muda a parte operacional da ficha com registro, e mudança que altera escopo, preço ou promessa para aquele cliente pede aprovação de Thomas e, quando afetar o combinado, do cliente dono antes de publicar. Cliente nunca vê variável de outro cliente nem da mãe.
4. Camada campanha e lote: Vitor cria e opera lote dentro de template, limite e lista já aprovados. Template novo, limite acima da faixa, lista sem origem clara e qualquer envio fora de padrão pedem aprovação para testar e aprovação para publicar de Thomas. Pausar lote por risco de bloqueio Vitor pode, e a pausa fica registrada.
5. Variável de agente: teto de custo, volume, horário, ferramenta liberada e critério de escalada seguem o contrato do agente. Thomas aprova teto e ferramenta nova. Agente não muda a própria trava.
6. Exceção: liberar exceção de preço, promessa, escopo, gasto, envio fora de padrão, apagar e fechar negócio é só Thomas. Exceção dentro de faixa já aprovada pode ser resolvida pelo dono do caminho, registrada, sem subir. Quem resolve exceção não apaga o registro dela.
7. Histórico: leitura de histórico segue a mesma camada. Thomas lê tudo. Funcionário lê o da área dele. Cliente dono lê o histórico da ficha dele. Tentativa de ler ou mudar variável fora da camada bloqueia e registra, igual a tentativa de abrir dado de outro cliente.

## Versão, aprovação, teste e histórico em permissão

Ordem única, igual em todos os arquivos: rascunho, aprovação para testar quando houver teste, teste ou dispensa registrada, aprovação para publicar, publicação da versão vigente e histórico imutável. Mudança de papel, de alçada e de faixa permitida também é dado variável e segue a mesma ordem. Acesso removido no mesmo dia em que a pessoa sai da função continua valendo, e a remoção fica no histórico com quem removeu e quando. Segundo fator obrigatório para Thomas, Vitor, financeiro, administrador e cliente dono vale também para aprovar teste, aprovar publicação, publicar e voltar atrás variável crítica.

## Fluxo de decisão em permissão

1. Sinal: pedido de acesso, tentativa barrada, função nova, pessoa saindo, cliente pedindo mudança fora da faixa, agente pedindo ferramenta nova.
2. Caminho aprovado: papel mínimo necessário, convite com prazo para equipe do cliente, remoção imediata pelo dono ou por Thomas em risco, ajuste dentro da faixa pela função nomeada.
3. Prazo: prazo de cada caminho é variável editável. Cadência de auditoria de acesso em proposta marcada semanal. Prazo estourado alerta o dono do caminho.
4. Exceção sobe para Thomas: acesso a financeiro sem necessidade, permissão de apagar ou exportar base, mudança de alçada, cliente pedindo ver regra da mãe ou dado de outro, e qualquer liberação fora da faixa. Sobe com sinal, camada, quem pediu, risco, opções e recomendação.
