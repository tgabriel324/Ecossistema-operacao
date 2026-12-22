# Boilerplate de empresa, molde gigante

Ordem do Thomas em 12/12/2026: tudo que a gente faz e funciona vira boilerplate reaproveitável, reorganizado todo fim de dia, até o ponto de ele falar "quero montar uma empresa" e ela nascer praticamente criada, com vigia, cérebro, playbook, mensagens aprovadas, QA, front e rotinas.

## Fontes do molde, geralzão, não só DataStorm
O molde bebe de tudo que a gente já construiu desde o começo, não de um negócio só:
- DataStorm: funil, cérebro por cliente, vigia, PDF, follow-up.
- Playbooks de área: dinheiro, negócios, casa, saúde, conexões, metas, Meta Ads DR, sensores, aprovações em lote, simulação de decisão.
- Córtex e armazém de conversas: memória com fonte, busca por fato e verbatim.
- Painel da Vida e cerebelo: caixinhas do dia, inbox, resumo manhã e noite, só entra o decidido.
- MOVAI: identidade visual, landing, Instagram com rotina, regra de tudo configurável.
- Alpha Solar: criativo em ângulos, teste rápido de tráfego, sensor de concorrente.
- Airbnb permuta e portfólios: site pronto antes da abordagem, prova visual.
- Leads Maps e disparo: coleta, dossiê, roteiro de ligação, formato de número.
- Caderno do Kael, registro de correções e decisões: erro vira regra pra não repetir.
- Radar: loop aberto, risco chegando e oportunidade, solução pronta com sim ou não.

## Peças do molde, vindas do DataStorm
- Cérebro por cliente: registro com nome, empresa, nicho, etapa, histórico exato, próximo passo e prazo.
- Vigia em ciclo: detecta sinal, executa um por um com QA, silêncio sem novidade, urgência quando cliente responde.
- Script conferidor determinístico: lista pendências sem gastar IA.
- Mensagens padrão aprovadas pelo Thomas, nunca improvisadas em envio automático.
- Follow-up em camadas: texto em 1 hora, áudio depois, desativado até aprovação.
- QA obrigatório antes de avançar: conversa certa, lados certos, sem duplicar, fato com fonte, sem variável quebrada, sem travessão, entrega conferida.
- Front de acompanhamento lendo o cérebro.
- Regras absolutas: dinheiro, mensagem pra fora fora do padrão, apagar e fechar negócio sempre com Thomas.

## Como nasce uma empresa nova do molde
1. Thomas fala o nicho e a oferta.
2. Copia o molde: cérebro vazio, vigia, conferidor, playbook, mensagens a aprovar, front.
3. Thomas aprova mensagens e limites de gasto.
4. Liga o ciclo. Thomas só decide e fecha.

## Reorganização diária
Todo fim de dia, inventário do que foi criado ou melhorado, o que vira peça do molde, o que é específico de um negócio e fica fora, e atualização deste arquivo.

## Boilerplate de sistema 100% completo, qualquer projeto

Regra de Thomas em 12/12/2026: só falar que está 100% criado quando estiver. Nada de MVP ou esqueleto vendido como pronto. Checklist completo aplicado à Confiança em `~/workspace/diego-elaine/documentacao/09-checklist-sistema-100-completo.md`, parte genérica reutilizável aqui.

### Portão de verdade
- Estado separado sempre: documentado, codado, testado, homologado, em produção.
- Item só conclui com prova: teste, tela conferida, log, restauração testada, homologação ou aceite.
- Bloqueante aberto impede dizer 100%: dinheiro, segurança, privacidade, fatura, permissão, backup, deploy, suporte.
- Lacuna de valor vira configuração dentro de modelo aprovado, com limite, simulação, aprovação, vigência futura e auditoria. Modelo não se inventa.

### Checklist genérico reutilizável
- Produto: problema, utilizadores, papéis, vínculos, jornadas com exceção, escopo entra e não entra, regras com exemplo numérico, lacunas com dono, critério de pronto, métricas, legal, lançamento, piloto e rollback.
- UX mobile e PWA: imagem primeiro, design system original do cliente, componentes, estados completos, formulários claros, confirmação financeira, offline honesto, push com permissão, upload seguro, acessibilidade WCAG 2.2 AA, QA visual tela por tela.
- Arquitetura: diagrama, fronteiras, domínios, máquinas de estado, idempotência, transações de dinheiro, filas com retry e fila morta, timeout, degradação, cache sem ser verdade financeira, feature flags, versionamento de API e de regra.
- Frontend: stack suportada, autorização real no servidor, validação dupla, erros úteis, sem segredo no bundle, CSP, performance medida, testes de fluxo e regressão visual.
- Backend e APIs: contrato documentado, validação por schema, autorização por recurso, rate limit, paginação, upload validado, webhook assinado no corpo bruto com evento guardado e replay, jobs com lock, logs sem dado sensível, health check.
- Banco e dados: modelo canónico único, dinheiro exato, fuso correto, soft delete com histórico, auditoria só de acrescentar, unicidade no banco, índices reais, backup com restauração testada, RPO e RTO, migração ensaiada, exportação e retenção.
- Autenticação e segurança: registo, login, recuperação, convite, desativação, hash forte, segundo fator para dinheiro, sessão revogável, RBAC por papel e vínculo, campos sensíveis no servidor, OWASP e ASVS, segredos em cofre com rotação, scan de dependência, incidente com dono.
- Privacidade e conformidade: mapa de dados, finalidade, base legal, minimização, consentimento, direitos do titular, subprocessadores, retenção, fiscal validado com contador.
- Pagamento e financeiro: cálculo no servidor, checkout de provedor, webhook como verdade, idempotência, reconciliação, contas a pagar e receber, caixa batendo, fecho com aprovação, correção como ajuste novo, disputa e reembolso tratados.
- Testes e QA: unidade, integração, contrato, ponta a ponta, regressão visual, dinheiro com exemplo fechado, permissão papel por papel, webhook duplicado e fora de ordem, falha de provedor, carga, acessibilidade, homologação com dono.
- CI, CD e deploy: Git protegido, CI com lint, tipos, testes, build e scans, ambientes separados, deploy automatizado com versão, migração com backup, lançamento gradual, rollback testado e cronometrado, domínio, certificado e e-mail autenticado.
- Observabilidade e operação: logs com correlação, métricas de negócio e técnicas, dashboards, alertas com runbook, rastreio de erro, SLO, suporte com escalação, admin diagnostica sem banco, postmortem com ação.
- Documentação e entrega: README, manual por papel, API, dados, regras, segurança, operação, inventário de contas e custos, credenciais por cofre, treinamento, aceite final com pendências e risco assinado.

### Como nasce sistema novo do molde
1. Documentação completa antes de codar, produto, regras, dados, telas, APIs, segurança e fases.
2. Imagem primeiro nas telas principais, design system original, aprovação visual.
3. Código por fases na ordem do risco, dinheiro e permissão cedo, QA em cada fase.
4. Integração externa só declarada ligada com prova, webhook, idempotência e reconciliação.
5. Homologação, piloto, migração, rollback e suporte antes de abertura geral.
6. Só chamar 100% com portão inteiro provado e aceite do dono.

## Reorganização de 12/12/2026, fim do dia

Inventário do dia: Money Machine OS criado à noite, Swipe Vivo 2.0 com coleta real e rotina aprovada, plano de toques e resumos do DataStorm corrigido por Thomas, QA guardião e imagem primeiro registrados como regra, sistema da Confiança em correção total com auditoria, e tese do operador residente para apartamento top. Abaixo só o que vira peça reaproveitável do molde. O específico de cada negócio fica fora, citado só como exemplo no fim desta seção.

### Estrutura de empresa que nasce do molde, vinda do Money Machine OS
Fonte viva: `~/workspace/money-machine-os/`, com `README.md`, `SPEC.md`, inventário e QA em `dashboard/`. Na conferência de 12/12: 157 arquivos nas camadas, 116 documentos markdown, QA sem link quebrado e sem travessão gigante.
- Uma casa só por empresa, uma porta de entrada só: README e dashboard. Thomas nunca caça arquivo.
- Três níveis de leitura: AGORA com uma próxima ação por vez, ESTA SEMANA, BIBLIOTECA. Detalhe escondido até ser pedido. Organização pensada para ENTP com TDAH e dificuldade de clareza.
- Camadas fixas numeradas: 00 cérebro, 01 boilerplates, 02 playbooks, 03 checklists QA, 04 templates, 05 espionagem e coleta, 06 geradores, 07 agentes, 08 integrações, 09 kit semanal, 10 operação, 11 exemplo preenchido, 12 backlog e evolução, mais dashboard.
- Boilerplate em dois tamanhos: macro de empresa inteira e micro por modelo de negócio. Micros já criados em 12/12: afiliado de oferta validada, automação e IA para empresa, ecommerce de produto digital, infoproduto com VSL, leads para negócio local, micro SaaS, serviço productizado e WhatsApp disparo.
- Todo documento começa igual: para que serve, quando usar, entrada, saída, critério de pronto. Nome de arquivo diz o que é, sem sigla solta.
- Status honesto em cada peça: PRONTO, PRONTO SEM CHAVE, SAMPLE, FALTA THOMAS, FALTA TESTE REAL. Fato, estimativa e sample sempre separados, sample nunca entra no banco real.
- Exemplo preenchido obrigatório: uma oferta completa montada com o sistema, para a próxima empresa copiar o formato, não começar do zero.
- Inventário e QA gerados por script, não na mão: lista cada peça, caminho, status e o que falta para uso real, e confere links, testes e regras de texto.

### Modelo de operação e de decisão
Confirmado por Thomas em 12/12 às 22h43, vale para qualquer empresa do molde:
- Kael toca a operação inteira no dia a dia: pesquisar, escolher oportunidade dentro das regras, construir oferta, produto, copy, página, criativos, campanha, backend, medir e propor matar, iterar ou escalar.
- Thomas decide só o que Kael não pode decidir sozinho: gastar dinheiro ou subir orçamento fora de regra pré aprovada com limite, conta ou chave nova, mensagem externa fora de padrão aprovado, promessa ou risco jurídico, apagar, fechar negócio e compromisso no nome dele.
- Decisão chega pronta para Thomas em sim ou não, com a prova na frente. Nunca jogar a operação inteira nas costas dele.

### Espionagem e coleta automática com teto, Swipe Vivo 2.0
Fonte viva: `~/workspace/money-machine-os/05-swipe-vivo/`.
- Coleta de anúncios e ofertas que já estão no mercado, com banco real separado do banco sample, dedup, classificador, score de oportunidade e detector de vencedor com teste automatizado.
- Sem chave, o coletor registra SKIPPED e não quebra, e nenhum anúncio é inventado. Chave só no cofre e em variável de ambiente, nunca no código.
- Coleta real só é chamada de pronta depois de rodar com chave e conferir anúncio real com fonte, data e link. Em 12/12 a coleta real começou e o banco fechou o dia com 37 anúncios reais e 30 ofertas pontuadas.
- Rotina de coleta aprovada por Thomas em 12/12 às 23h25, padrão para qualquer vigia do molde: frequência fixa, teto de custo por busca e número máximo de buscas por rodada, só crédito gratuito ou orçamento pré aprovado, silêncio sem sinal novo, aviso curto só quando aparecer sinal importante.

### QA guardião e imagem primeiro no front
Regras de Thomas em 12/12, valem para todo front e sistema do molde:
- QA é guardião, não conferência de tela. Antes de codar ou corrigir, congelar a lista mestra de todas as fontes. Cada item só fecha com teste clicável na tela e prova no servidor, dado gravado e relido. Parcial nunca conta como pronto.
- Auditor diferente de quem codou. Só entregar como completo quando a matriz zerar não e parcial, restando apenas decisão externa marcada com dono. Cada item tem evidência, print ou teste, ou fica como furo aberto, sem rastro escondido.
- Imagem primeiro: antes de construir qualquer front, criar a imagem do front com a visão visual completa e só depois construir seguindo a imagem. Sempre, sem precisar de aprovação, exceto algo atípico ou quando Thomas pedir para aprovar. Essência visual: claro, clean, sem overload, número grande, uma ação por vez.
- Front construído sem imagem prévia é erro de processo, e a correção de 12/12 às 23h05 reforçou isso depois de uma visão de front considerada muito ruim.

### Follow-up por sinal do cliente, não por relógio
Linhas corrigidas por Thomas em 12/12, fonte em `~/workspace/datastorm-pipeline/plano-toques-e-resumos-2026-12-12.md`. Reaproveitável em qualquer operação de conversa e venda:
- Follow-up é linha de raciocínio pelo sinal, nunca regra fixa de relógio. O respiro conta de quando o cliente falou, não da hora marcada. Quem disse que estava ocupado não recebe toque em cima do sinal.
- Se o follow-up ficar programado para depois das 20h30, não manda naquela noite, fica para o outro dia. Regra de Thomas em 12/12 às 23h19.
- Toque é conexão adaptada ao que aconteceu com cada cliente, sem pressão, sem empurrar preço nem vaga garantida. Quem leu a proposta e silenciou recebe abordagem que responde a dúvida que ele já mostrou, não cobrança genérica.
- Mensagem de proposta contextualiza o momento, noite ou fim de semana, inclui a frase de respeito ao tempo do cliente e fecha pedindo permissão para enviar. No exemplo aprovado: "pra não tomar seu tempo" e "Posso te mandar aqui?".
- Resumo para cliente que pediu é centrado no benefício principal da oferta, com prova real do cliente, e só afirma falta de algo quando isso foi conferido. Quando não foi conferido, falar em conferir e completar.
- Envio fora do padrão aprovado só depois de mostrar o texto exato para Thomas e ele aprovar. Exceções por cliente ficam registradas no cérebro, quem Thomas conduz no pessoal sai do ciclo automático.

### Entrada sem capital em ativo parado, operador residente
Tese montada em 12/12, fonte em `~/workspace/research_notes/ap-top-operador-residente/report.md`. Peça de negociação reaproveitável, registrada aqui como modelo, sem abordagem a ninguém:
- Em vez de comprar ou alugar pelo caminho comum, entrar como operador comercial residente em ativo parado, morando ou usando a unidade em troca de gerar demanda e receita para o dono ou operador com portfólio.
- Troca amarrada a resultado mensurável: meta de receita incremental de 1,5 vez o valor mensal da unidade ocupada somando o período de prova de 90 dias, relatório semanal, vistoria, pagamento do consumo e saída programada se não bater.
- Ranking de alvos com fato, inferência e não verificado separados, sem afirmar vacância ou aceitação sem prova. Contato só com aprovação de Thomas sobre alvo e mensagem exata. Em 12/12 Thomas mandou deixar esse tema em off até ele retomar.

### Padrão de vigia e rotina do molde
Generalizado das rotinas de 12/12, DataStorm de 10 em 10 minutos, apartamentos na OLX de hora em hora e coleta do Swipe Vivo:
- Toda rotina nasce com frequência, teto de custo, fonte, registro de estado e critério de aviso definidos antes de ligar.
- Silêncio sem novidade. Aviso curto só com sinal novo importante, e aviso urgente quando o sinal exige Thomas assumir, por exemplo cliente respondendo a uma proposta.
- Rotina só leitura detecta sinal e atualiza registro e front. Envio, gasto e fechamento continuam fora do automático, salvo padrão aprovado com limite.

### Específico de negócio, fora do molde, só exemplo
- DataStorm e Nyroh: clientes, filas, PDFs enviados, oferta Black Friday de R$ 380 e textos por cliente. O que entrou no molde foi o método de follow-up, resumo e vigia, não os casos.
- Money Machine OS: ofertas e scores do dia, como Cicatribem e Quiropraxia Maxx, e o exemplo RespondeAí Local. O que entrou foi a estrutura, os micros e a coleta com teto.
- Confiança, Diego e Elaine: regras, telas e auditoria do sistema deles. O que entrou foi o checklist de sistema 100% completo e o QA guardião.
- Apartamento top em BH: alvos ranqueados e links. O que entrou foi o modelo de operador residente, em off.
- OLX apartamentos BH: critérios de busca e anúncios do dia. O que entrou foi o padrão de vigia com silêncio sem novidade.

## Reorganização de 13/12/2026, fim do dia

Inventário do dia: sites prêmio em fila para quem pediu PDF, skill de trava de mensagem criada, cadência do vigia flexibilizada por demanda, janela de 24 horas e ligação como recuperação definidos, auditoria semanal de erros e ritmo do Thomas atualizados, bloco interno de fluxos separados por serviço guardado sem aprovação, espelho do front do DataStorm capturado, limites honestos da espionagem de ofertas conferidos no banco real, e Confiança Repara seguindo em rodadas sem QA fechado. Abaixo só o que vira peça reaproveitável do molde. O específico de cada negócio fica fora, citado só como exemplo no fim desta seção.

### Site prêmio como prova de fechamento
Peça nova mais importante do dia, provada em fila real em 13/12. Reaproveitável em qualquer empresa que vende site, página ou serviço visual para negócio local:
- Quem entra na fila: quem já pediu a proposta ou o PDF e ficou de responder, sem site ou com site ruim ou quebrado. Não gastar site prêmio em quem silenciou sem sinal. PDF primeiro para volume, site pronto como prova de fechamento para quem respondeu quente.
- Surpreendente já na primeira versão, nunca depois de cobrança. Primeira versão com cara de IA ou de template não passa. Imagem primeiro por cliente, com a visão completa, e construção seguindo a imagem, com QA comparando.
- Identidade real obrigatória: procurar tudo que puder até encontrar logo, foto, cores e design system reais do cliente, em site, Instagram, Google e fachada. Nunca genérico, nunca identidade inventada. Se não achou, a peça fica segurada com a lacuna declarada, não sai pronta.
- UI e UX próprias por nicho e por cliente, nada de formato igual para todos. Mínimo de 12 sessões, mobile primeiro, abertura com a logo real, movimento com propósito, copy na dor do nicho, SEO completo e chamada direta para o canal de venda.
- Fato do negócio conferido antes de publicar: área atendida, endereço, formas de pagamento, serviços e números. Número, endereço ou condição inventados viram correção do cliente e custam confiança.
- Entrega personalizada pelo sinal real de cada cliente. Frase que nasceu para um cliente não se copia para os outros. Quem Thomas conduz no pessoal recebe só pelo pessoal, nunca pelo canal de disparo.
- Link de cliente só em endereço público próprio e curto, conferido aberto na tela antes de mandar. Nunca link interno de ferramenta, que expira e entrega o segredo do processo. Link errado já enviado se corrige na hora, subindo a versão certa e reenviando, mesmo já tendo mandado.
- QA de site prêmio: desktop e mobile conferidos em print, sessões contadas, logo e cores reais, link aberto, destino certo e texto de entrega relido contra o sinal daquele cliente.

### Trava de segurar e soltar mensagem externa
Skill criada em 13/12 em `~/workspace/custom-skills/messaging_hold_release_gate/SKILL.md`, amendando o envio de mensagens. Vale para qualquer operação que fala com cliente:
- Fazer, segurar e enviar são três estados separados. Aprovação para fazer não é aprovação para enviar. Aprovação para um canal ou um dono do toque não vale para outro canal ou outro dono.
- Aprovação em lote vale só dentro do escopo fechado: destinatários, texto ou modelo, quantidade e janela de tempo. Mudou qualquer parte, pede aprovação nova.
- Segurada do Thomas se propaga para todo cron, ciclo e automação que pode mandar para aquele destinatário, antes da próxima rodada. Promessa no chat não segura ciclo nenhum. Escrever a trava no estado que o ciclo realmente lê, reler a definição atualizada e só então anunciar que segurou.
- Se não dá para provar que a trava chegou a todos os caminhos que enviam, o ciclo vira só leitura ou pausa. Envio incerto nunca se repete no fundo.
- Antes de envio agendado, reler na hora: ordem mais recente do Thomas, última resposta do cliente, lista de seguradas, dono do toque, canal e texto exato aprovado. Se algo não bate, não envia e avisa.
- Aceito, entregue e lido são estados diferentes, relatados só até onde o serviço confirma. Envio bloqueado ou adiado se relata com o motivo, sem silêncio sobre a mudança.
- Áudio não transcrito, anexo não lido e pessoa ou negócio não identificados ficam marcados como não confirmados. Não construir proposta, resumo ou follow-up em cima disso.

### Operação por sinal, fila e cadência flexível
Correções de Thomas em 13/12, valem para qualquer operação de conversa, venda ou vigia do molde:
- Fila por sinal do cliente, não pela ordem em que as tarefas caíram: primeiro quem pediu proposta ou preço, depois proposta para quem confirmou ser o responsável, depois follow-up dentro da janela, e o resto espera. Tentar tudo junto atrasa o quente.
- Um item travado não trava a operação inteira. Pula, anota a dúvida com dono e segue o resto da fila. Divergência de nome de empresa não trava a proposta feita em cima do nome da pessoa, mas material personalizado espera a identidade resolvida.
- Cadência do vigia segue a demanda, não relógio fixo: com disparo ou movimento rodando, ciclo de 1 em 1 minuto. Esfriou, volta para 10 em 10 minutos. Kael percebe a demanda e ajusta sozinho, sem Thomas ter que mandar.
- Janela de 24 horas conta da última mensagem do cliente, não da última enviada pelo operador. Não adiar follow-up a ponto de passar a janela e cair em modelo de novo. A varredura cobre todos os quentes, não só a lista inicial da rodada. Teto de horário da noite e janela se leem juntos, quem vencer primeiro manda preparar e avisar Thomas antes.
- Primeiro follow-up leve e personalizado pelo contexto, sem tom de cobrança. Ligação só depois de passar a janela de 24 horas e se o follow-up não resolver, como recuperação com reforço de oferta, não como cobrança.
- Fechamento sem ponta solta: preço cedo, próximo passo com hora marcada, ligação no mesmo dia em que o quente responde, nunca terminar conversa em depois eu chamo. Debrief de venda por caso concreto, neste lead você fez isso, eu faria desse jeito, lead a lead, nunca princípio genérico primeiro.
- Copy se adapta à situação que sai do padrão: quem já pediu para mandar não recebe a mensagem de proposta de novo. Nesse caso, falar que está preparando, pedir um feedback ao menos e depois mandar. Inteligência de situação não é mudança da regra geral.
- Resposta automática do cliente não é lead quente. Boas-vindas, fora de horário e conteúdo não suportado não viram sinal de ação sem confirmação humana real.

### Auditoria de erros e regras duras
Auditoria semanal salva em `~/workspace/kael/auditoria-erros-2026-12-13.md` e ritmo em `~/workspace/kael/ritmo-thomas.md`, atualizados em 13/12. Peça de governança do molde:
- Trava só existe com prova relida: estado, horário e ordem mais recente conferidos antes de anunciar e antes de enviar. Dizer segurei sem provar não segura nada.
- Em conversa de cliente, transcrever quem disse o que, na ordem, antes de resumir ou propor toque. Conclusão sem fala citada não entra. Se a fala não está na conversa lida, escrever que não achou, nunca completar. Repetir fala de cliente sem conferir custa a confiança do Thomas.
- Toda contagem sai com fonte única declarada, lista do que entrou, lista do que ficou fora, recorte separado do total e critério congelado antes de contar. Se o critério mudar, a contagem nova substitui a antiga com o motivo escrito na mesma linha.
- Toda entrega declara canal, versão e estado do link na mesma mensagem. Interno atualizado não é entregue. Link público na versão velha se diz velho, com a palavra velho, até republicação aprovada.
- Número velho sempre com data e hora da leitura e tamanho do buraco. Sem leitura nova, dizer sem leitura nova. Sensor bloqueado sem acesso não prova ausência de sinal, só prova que não leu, e o alerta não se repete a cada rodada.
- Memória com dois frescores separados: conversa verbatim e fatos consolidados. Fato recente se busca no verbatim, sempre com fonte, chat e data. Fato consolidado atrasado não responde sozinho sobre o passado recente.
- Erro repetido depois de correção sobe de nível e vira regra dura no playbook do tema, não só registro. Auditoria de erros e leitura de ritmo do Thomas são relatórios separados, um julga o Kael, o outro observa o padrão do Thomas, cada um com dono, formato e consequência próprios. Padrão só entra com evidência datada, episódio único vira observação, não regra.

### Delegação e reação a QA reprovado
Linhas pedidas por Thomas em 13/12, com implementação automática ainda pendente de verificação, registrada aqui como padrão a cumprir, não como agente já criado:
- Delegar com contrato curto: missão fechada, contexto mínimo necessário, critério de pronto, travas, formato de saída e QA independente de quem executou. Sem fila e escopo fechado, agente interno é o próprio Kael disfarçado e não resolve sobrecarga.
- Boilerplate tem que ser vivo e executável, não documento bonito. Peça do molde só vale se roda, é lida pelo ciclo ou é conferida por script.
- QA reprovado dispara reação automática: parar, achar a causa raiz no processo, corrigir a regra ou o script, refazer a rodada e rodar QA de novo até zerar parcial. Correção registrada não é correção aplicada.
- Rodada de refazer tem teto e critério de parada combinados, para não ficar em loop sem chegar no que Thomas quer. Teste escrito por quem codou não é prova sozinho. Homologação com o dono real fecha o que teste interno não fecha.

### Fluxo separado por serviço, proposta guardada
Bloco interno em `~/workspace/datastorm-pipeline/fluxos-separados-ads-social.md`, criado em 13/12 a pedido de Thomas e ainda não aprovado para execução. Entra no molde como modelo de desenho, com status de proposta:
- Cada serviço vendido em fluxo próprio precisa de três peças: uma isca que a pessoa queira receber, um material que prove que Thomas entendeu o negócio dela e um fechamento que faça sentido para aquele serviço. Trocar a palavra do serviço na mensagem não cria fluxo novo, porque a dor, a prova e o critério de entrada mudam.
- Critério de entrada por serviço antes da isca: quem não tem a base mínima daquele serviço volta para o fluxo que resolve a base, em vez de receber oferta que queima dinheiro dele.
- Material de diagnóstico com a cara do cliente, dado real do nicho e da região, concorrente real e a estrutura do que seria feito, fechando com a oferta oficial e sem promessa que não se cumpre.
- Serviço recorrente se vende com pacote fechado, quantidade certa de entrega por mês. Sem pacote fechado, mensalidade baixa vira escravidão de entrega.
- Testar um fluxo novo de cada vez, com fatia menor só de lead elegível, sem dividir o volume a ponto de não ler resultado. Métrica de decisão é receita por mil contatos e o que fica depois de dois meses, não taxa de resposta.

### Espionagem de ofertas com limite honesto
Conferência direta do banco em 13/12, fonte em `~/workspace/money-machine-os/05-swipe-vivo/`:
- Nenhuma biblioteca de anúncios mostra faturamento. Escala só se infere por sinais, muitas variações, tempo ativo, países, tráfego e preço, sempre rotulado como estimativa, nunca como fato.
- Fontes em camadas: fonte de descoberta acha o suspeito, fonte de confirmação cruza o mesmo anunciante em outro canal, e gravidade de afiliados e tráfego entram como sinais separados. Biblioteca que busca por anunciante não busca por nicho, e isso se declara antes de prometer varredura.
- Estado honesto da peça: radar de triagem não é máquina de dinheiro nem modelador automático completo. Banco com anúncio real, oferta pontuada e vídeo guardado se relata com os números conferidos e com o que ainda está em zero, campanhas, testes, vendas e transcrição.
- Vídeo de anúncio se baixa e guarda na coleta, porque link de biblioteca expira. Print ou card de texto no painel não substitui o vídeo guardado.
- Conector próprio de coleta nasce com documento, comando e teto de custo, chave só no cofre, e coleta sem chave registra pulado sem inventar dado. Exemplo do dia: conector Apify em `~/workspace/custom-connectors/custom.apify/`.

### Captação de leads em matriz e inteligência por nicho e região
Método descrito por Thomas em 13/12, sistema dele ainda a estudar, sem execução aprovada:
- Varredura em matriz para não deixar buraco: todos os nichos escolhidos numa região, depois todos os nichos na próxima região, com nichos e bairros mapeados antes de rodar.
- Coleta bruta e lista limpa são etapas separadas, com dedup antes de abordar de novo e foto e dado do negócio guardados na coleta. Análise de design e identidade entra só no lead quente personalizado, não na lista inteira.
- Inteligência de exploração: identificar o nicho e a região que deram mais certo e explorar aquilo até terminar, só então ir para o próximo. Volume sem organização não vira vantagem.
- Estimativa de tempo e custo de coleta se marca como estimativa não verificada até rodar de verdade com fonte e limite respeitados.

### Espelho de front de sistema de referência
Captura feita em 13/12 em `~/workspace/datastorm-front-espelho/`, para estudar e um dia montar operação própria sem ficar na mão de fornecedor:
- Capturar todas as telas acessíveis, abas e diálogos principais em print, com inventário do que foi capturado, do que ficou fora e do que não existe como página na conta. Cobertura declarada, lacuna nomeada, nunca tudo baixado sem prova.
- Guardar HTML e assets públicos junto dos prints, em pasta privada, sem compartilhamento público. Captura de tela de sistema pode mostrar credencial e dado de contato, então o espelho inteiro é sensível por padrão e o valor de credencial nunca se registra em texto.
- Front espelhado não é sistema pronto. A parte difícil é o back-end, filas, webhook, janela de conversa e idempotência, e isso se diz antes de estimar prazo de clone.

### Criativo em ângulos com teste rápido
Reforçado em 13/12 no trabalho de criativos, reaproveitável em qualquer empresa que anuncia:
- Cinco ângulos juntos na largada, sinal em dois a três dias e fraco morto rápido, sem plano lento de um ângulo por vez.
- Prova visual desde o começo, na lógica que Thomas já definiu para aquele nicho, com logo real ou nenhum logo. Criativo novo no mínimo no nível do anterior aprovado, copy aprovada antes de produzir vídeo.

### Específico de negócio, fora do molde, só exemplo
- DataStorm e Nyroh: clientes, filas, sites e PDFs enviados, reações, janela de cada lead e oferta de R$ 380. O que entrou no molde foi site prêmio, trava de mensagem, fila por sinal e cadência flexível, não os casos.
- Leal, S-Monteiro, MobyDick, Raj, Red Cell, Acqua, Pinturas, Fox e dma: identidade, links e textos de cada um. O que entrou foi o padrão de identidade real, link curto próprio e entrega personalizada.
- Confiança Repara, Diego e Elaine: rodadas, matriz e telas do sistema deles. O que entrou foi teto de rodadas, QA independente e homologação com dono.
- Money Machine OS e Swipe Vivo: ofertas, scores e buscas do dia. O que entrou foi limite honesto de espionagem e fonte em camadas.
- Fluxos de Ads e social da Nyroh: preços, critérios e perguntas abertas. O que entrou foi o desenho de fluxo por serviço, ainda como proposta não aprovada.
- Captação de leads do Thomas: sistema no Google AI Studio, meta de milhões de leads e nichos dele. O que entrou foi matriz nicho por região e exploração por resultado.
- SendGreen e Rodolfo: token e instância pendentes. O que entrou foi sensor bloqueado não prova ausência.

## Reorganização de 14/12/2026, fim do dia

Inventário do dia: cérebro do disparo virou fonte única de verdade com QA gate executável, molde de agente perfeito criado e provado com exemplo bom aprovado e exemplo ruim reprovado, 13 agentes especialistas montados e rodados em sequência real até o design da Central, com auditor diferente reprovando construir ou vender ainda, CRM de ligações com fila de 100 leads e QA clicável, pesquisa de SEO local com boilerplate vivo e QA próprio, kit de confiança para fechamento, teste de oferta universal ainda sem oferta aprovada, e piloto WhatsApp-first como proposta. Abaixo só o que vira peça reaproveitável do molde. O específico de cada negócio fica fora, citado só como exemplo no fim desta seção.

### Cérebro fonte única e decisão que vira código
Peça mais importante do dia. Fonte viva: `~/workspace/datastorm-pipeline/REGRA-DECISAO-LINHA-RACIOCINIO.md`, `~/workspace/datastorm-pipeline/qa_gate.py` e campo de regras do registro da operação. Reaproveitável em qualquer empresa do molde:
- Decisão de linha de raciocínio é a que muda como os próximos casos parecidos são tratados. Fato pontual fica no histórico do caso. Teste rápido: se amanhã aparecer outro caso parecido, essa decisão muda o que eu faço? Se sim, atualiza na mesma hora, antes do próximo caso, não no fim do dia.
- Regra só na conversa não é trava. A mesma regra vigente vive em quatro lugares ao mesmo tempo: documento da regra, instruções do vigia ou ciclo, registro que o ciclo lê e código do QA gate quando a regra é verificável por máquina. Correção vira código, não anotação.
- Prova de que ligou: ler de volta o trecho alterado em cada arquivo, rodar o gate nos casos bom e ruim mostrando a saída, validar o registro e confirmar que os dados dos casos não mudaram. Gate reprovou, não envia, sem exceção por pressa.
- Gate confere prova, não campo preenchido. Manifesto de entrega declara fontes com link, foto e logo reais com link de fonte de cada uma, cores, design system, classe do que o cliente já tem e tipo de entrega. Auditoria de 14/12 provou o furo: a primeira versão aprovava manifesto inventado porque conferia preenchimento. A versão reforçada reprovou o manifesto falso em 16 itens e o texto fraco em 4, e aprovou o caso bom. Limite honesto declarado: script barra campo vazio, prova faltando e erro conhecido. Verdade da fonte e qualidade premium quem confere é auditor abrindo as fontes.
- Regras que nasceram de erro real e viraram trava de máquina: material de proposta e prova visual vão juntos na mesma sequência para quem pediu, nunca um sozinho. Quem já tem ativo bom não recebe remake, recebe análise dos outros serviços com checkup e score. Nunca entregar sem foto real sem provar zero foto em todas as fontes, galeria completa, Street View, Instagram, Facebook e site atual, cada fonte aberta registrada com link e resultado. Identidade real com certeza antes de usar, nunca print de atalho, nunca mockup, nunca genérico. Delegação de texto para cliente vai com texto exato colado na tarefa, subagente não inventa texto a partir de resumo.
- Conferência desta reorganização: `qa_gate.py decisao` aprovado, confirmando regra, vigia e registro carregando as mesmas decisões.

### Molde de agente perfeito e time de especialistas
Fontes vivas: `~/workspace/agente-molde-perfeito/` com blueprint, template, scripts e reações e `qa_gate_molde.py`, e `~/workspace/agentes-especialistas/` com 13 especialistas. Peça central do molde, porque é ela que faz uma empresa nova nascer com time:
- Agente nasce completo antes da tarefa: identidade, função única, entrada, saída, limite, cérebro, memória, sentidos, linguagem, ação, aprendizado, regra, trava, script, reação, métrica, critério de pronto e auditor. Primeiro ser completo, depois função. Sem isso, agente vira script solto.
- Cada especialista tem pasta própria com agente, treino, matriz de QA e manifesto. O gate aprova o manifesto bom e reprova o ruim, provado em 14/12 e reconferido nesta reorganização: exemplo bom aprovado, exemplo ruim reprovado em 16 itens, de identidade vazia a falta de auditor.
- Os 13 papéis que cobrem uma empresa inteira: pesquisa de identidade e mercado, produto e oferta, design UI UX, arquitetura e banco, front, back e API, IA de conversa, QA guardião, auditor independente, segurança e LGPD, vendas e script, suporte e pós, métrica e escala. Empresa nova copia os papéis que o modelo dela pede, não inventa time do zero.
- Sequência real com prova por peça, nunca atalho vendido como processo: cada agente entrega saída visível, o próximo consome a saída anterior, auditor diferente do construtor fecha com matriz. Em 14/12 a sequência real chegou ao design da Central e o auditor reprovou construir ou vender, matriz de 23 itens com 11 sim, 8 parcial e 4 não. Direção aprovada não é produto pronto, e isso se diz com os números.
- Erro vira regra, correção vira trava, resultado vira métrica, dúvida vira pergunta limpa, sucesso vira padrão repetível. Dinheiro, mensagem fora do padrão aprovado, apagar e fechar negócio param e chamam Thomas, em qualquer agente.


- Atualizacao do esqueleto de agente e squad, 17/12/2026, aprovada por Thomas depois de pesquisa de videos, artigos, papers, GitHub e frameworks: skill antes de persona, squad so vence agente unico quando decomponivel, paralelo, verificavel e com fronteiras limpas, paralelizar leitura, pesquisa e critica, serializar escrita acoplada e decisao final sob dono unico, supervisor para producao premium, cliente, dinheiro e mensagem externa, swarm com handoff para triagem e roteamento, paralelo com consolidacao para pesquisa, agente unico com skills para contexto continuo, validador adversarial para QA. O cerebro sugere, as regras decidem, as travas executam, a memoria registra, Thomas aprova o que muda o mundo. Blueprint vivo em `~/workspace/agente-molde-perfeito/BLUEPRINT.md`, gate reforcado em `qa_gate_molde.py` reprovando manifesto sem identidade e dono, estado, memoria tipada, percepcao com fonte, skills, ferramentas e permissoes, ciclos, topologia com motivo, dono unico de escrita, verificador, orcamento, anti-loop, idempotencia, trace, custo por sucesso verificado, seguranca, aprendizado governado e estado honesto. Os 13 especialistas foram atualizados no padrao novo sem fingir que estao treinados ou vivos: fila real, script proprio, carregamento automatico de contexto e missao real registrada continuam pendentes por especialista quando aplicavel, dono Kael.

### CRM de ligações para lead frio
Fonte viva: `~/workspace/crm-ligacoes-menino/`, com fila, checkup, build e QA clicável. Reaproveitável em qualquer operação de ligação:
- Fila separada por temperatura: quem demonstrou interesse ou recebeu proposta e silenciou fica com o dono da venda. O CRM de ligação recebe só quem não demonstrou interesse, com preferência para quem respondeu automática. Recusa, não responsável e empresa fechada ficam fora. Misturar as filas queima o quente e confunde quem liga.
- Prioridade por diagnóstico, não por ordem da lista: primeiro quem não tem o ativo principal, depois quem tem ativo ruim, depois quem tem ativo bom para oferecer outros serviços. Cada classe tem oferta e diagnóstico próprios no card. Quem tem ativo bom nunca recebe proposta de refazer o que já funciona.
- Checkup automático antes da ligação: leitura real do site do lead, SSL, robots, sitemap, llms, título, descrição, canonical, títulos, texto, ALT, links internos, viewport, schema, analytics e pixels, com score de 0 a 100 e corte declarado. Erro de leitura se registra como erro, score nunca se inventa. Limites do checkup declarados no próprio relatório, home sem JavaScript pode parecer pior do que é.
- Card um por vez na ordem da fila, resultado e observação salvos no banco e avanço para o próximo pendente. Telefone grande, copiar, ligar, QR que abre o discador e WhatsApp no mesmo card. Telefone fixo marcado, porque fixo não é WhatsApp.
- Script em modo ligação: overlay grande parte por parte na linguagem exata aprovada, abertura assumindo que é o responsável, nunca perguntando se é ele que cuida do comercial, sinal específico da empresa, diagnóstico por classe e fechamento para a call. Objeções clicáveis no card: ocupado, manda no WhatsApp, já tenho, sem interesse, preço e não é comigo.
- Front que já funciona se preserva: opção nova entra sem destruir layout, script, materiais e links que o operador já usava. QA de 14/12: 34 de 34 em desktop e mobile, dois contextos isolados, resultado salvo no banco de produção e visto no outro navegador, dado de QA limpo depois, com o limite honesto de que o clique rodou local ligado à API real.

### SEO local vivo, amplitude com coerência
Fonte viva: `~/workspace/research_notes/seo-foda/`, com síntese executável, boilerplate de site SEO local, checklist de QA e `qa_seo_local.py`. Reaproveitável em qualquer empresa que vende presença local:
- Dois momentos que não se misturam: amostra que fecha, enxuta e surpreendente, e reestruturação completa só depois que o cliente fecha. Misturar os dois gasta a entrega inteira em quem ainda não pagou ou entrega amostra rasa para quem já fechou.
- Amplitude com coerência: cobrir serviço, área, prova e dúvida com páginas que fazem sentido juntas, mapa de URLs com hub de serviços, página mãe por serviço, hub de áreas só com área real e diferença real, sobre com responsável verificável, avaliações com prova real e contato completo. Página de área sem demanda, prova local e diferença real não nasce.
- Schema mínimo e honesto, só o que é verdade do negócio. Arquivos técnicos simples e testados: robots, sitemap só com canônica indexável, favicon e imagem social reais. Seção de GEO explícita para leigo, para a empresa ser entendida também pelas respostas das IAs.
- Promessa honesta: processo, estrutura e prova se prometem. Ranking, agenda cheia e faturamento não se prometem. Mito, correlação e causa separados na pesquisa, e regra dura só entra depois de auditoria independente.
- Sistema vivo separado em teste antes de misturar na operação: prova de ranking real ainda pendente se declara pendente, não se vende como provado.

### Produto WhatsApp-first, CRM no bastidor, proposta de piloto
Fonte: `~/workspace/proactivity/nyroh-whatsapp-first-14-12/piloto-whatsapp-first.md`. Estado honesto: proposta de Kael a partir da direção fechada por Thomas em 14/12, piloto de 30 dias sem aprovação para testar ou construir. Entra no molde como desenho de produto, não como produto vivo:
- O dono vive no WhatsApp dele, não no sistema. Ordem de trabalho: WhatsApp do cliente final onde a conversa nasce, WhatsApp do dono onde cai só quente, exceção e confirmação, CRM inteligente no bastidor registrando, qualificando, agendando, cobrando follow-up e gerando relatório. Dash é apoio, não lugar de trabalho.
- Quem responde, definido antes de vender: IA responde o padrão só com informação aprovada pelo dono por escrito. Humano entra na exceção, reclamação, negociação e risco de promessa errada. Dono entra no quente, com resumo curto no WhatsApp dele. Fora do horário combinado, acolhe, qualifica e agenda retorno, sem prometer plantão que não existe. Toda conversa marcada com quem falou, para auditar e melhorar.
- Trava de volume e custo antes de ligar: franquia de conversas por plano, tarifa da plataforma acima da franquia e verba de anúncio do cliente com estimativa antes, custo de IA dentro do limite e upgrade combinado antes de estourar, nunca surpresa. Reativação só de base com relação anterior, lote limitado e saída fácil.
- Piloto concierge antes de automatizar tudo: um nicho só, bastidor operado com processo escrito, relatório semanal curto no WhatsApp do dono e métricas semanais de resposta, qualificação, quente entregue, agendamento, fechamento relatado, horas humanas e custo. Critério de matar, ajustar ou escalar decidido antes de começar. Quatro provas que o produto precisa mostrar: retenção depois do período incluso, margem sem o dono virar suporte, custo barato de trazer cliente e vantagem difícil de copiar na operação e nos dados do nicho.

### Kit de confiança para o fechamento
Fonte: `~/workspace/proactivity/confianca-instagram-14-12/kit-confianca.md`. Estado honesto: pronto para Thomas decidir, nada postado e nada enviado. O método entra no molde:
- Disparo abre a porta, confiança fecha. Quando o cliente pede preço, a confiança já tem que estar pronta no bolso: quem sou eu, amostra real do caso dele, processo, portfólio e call curta para tirar dúvida. Preço sem cara, prova e processo vira desculpa para sair.
- Resposta de confiança amarra quatro coisas na mesma conversa: quem é o responsável, o que já foi entregue como amostra, como funciona o processo e qual é o próximo passo. Texto exato aprovado por Thomas antes de qualquer envio, como toda mensagem fora do padrão.
- Perfil social mínimo que resolve em 10 segundos: bio dizendo quem ajuda quem a conseguir o quê, destaques de começo, prova, bastidores e dúvidas, grade inicial com cara real, prova em tela cheia, diagnóstico explicado, bastidor, erro comum, antes e depois, processo e convite. Objetivo não é virar influenciador, é o cliente clicar e pensar que é gente real que entrega.
- Sete vídeos curtos gravados numa sentada, uma ideia por vídeo: apresentação, dor, prova de processo, ângulo da estação, ativo bom não basta, objeção de confiança e convite. Nunca inventar depoimento, número de cliente ou resultado para encher o perfil.

### Teste de oferta universal e máquina de venda diária
- Oferta universal se testa por categoria de promessa e solução, não por nicho solto: ticket mínimo ou assinatura mínima definidos antes, ideias pontuadas por critério de corte e primeiro teste A/B desenhado antes de disparar. Métrica de decisão é receita por mil contatos e o que fica depois, não taxa de resposta. Em 14/12 a lista de 30 ideias foi achada fraca e nenhuma oferta foi aprovada, então entra o método de teste, não entra oferta nenhuma como vigente.
- Ângulo sazonal reutilizável sem garantia: preparar em dezembro para entrar em janeiro com a agenda cheia, enquanto o concorrente ainda pensa em começar. Narrativa de timing, nunca promessa de agenda.
- Máquina de venda diária: vender todo dia, sem dia zero, bloco de venda antes de qualquer projeto, meta de contatos por dia, Kael prepara lista, material e mensagem na noite anterior e Thomas chama e fecha. Prospecção de call só no chat, sem criar front para isso.

### Fila de abordagem com janela e censo
Skill criada em 14/12 em `~/workspace/custom-skills/outreach_queue_window_discipline/SKILL.md`, formalizando a operação por sinal que já estava no molde:
- Fila viva anda lead a lead por sinal e prazo de janela de resposta, com censo completo de quem está dentro e fora da janela. Um item travado não trava a fila, pula, anota com dono e segue.
- Janela expirada sai do texto livre e vira lista organizada de ligação com prioridade e contexto. Resposta automática não é lead quente sem confirmação humana real.

### Vigia de marketplace sem intermediário
Regra dura de 14/12 vinda da busca de imóveis, reaproveitável em qualquer vigia de anúncio:
- Filtro de anunciante particular ativo e conferido na tela, mais conferência de selo e anunciante dentro do anúncio. Intermediário se exclui mesmo com selo de particular. Filtro ligado não prova anunciante limpo, quem prova é a conferência caso a caso.
- Silêncio sem novidade que atenda, aviso só quando aparecer novo dentro do critério. Ampliação de fonte só com aprovação, não por conta do vigia.

### Específico de negócio, fora do molde, só exemplo
- DataStorm e Nyroh: clientes, filas, sites e PDFs do dia, exceções por cliente e oferta de R$ 380. O que entrou no molde foi cérebro fonte única, gate com prova, CRM de ligações e fila com janela, não os casos.
- Central de clientes e design da Nyroh: telas, preços e correções pendentes do design. O que entrou foi sequência de especialistas com auditor e desenho WhatsApp-first como proposta, sem construir nem vender.
- Oferta universal: as 30 ideias e o ranking do dia. O que entrou foi o método de teste A/B, nenhuma oferta aprovada.
- Kit de confiança: Instagram, vídeos e textos da Nyroh e do Thomas. O que entrou foi o método de confiança pronta no fechamento, nada postado.
- SEO local: cliente usado no teste vivo e mapa de amplitude dele. O que entrou foi boilerplate, dois momentos e QA, com prova de ranking ainda pendente.
- Imóveis em BH: critérios, anúncios e abordagem preparada aguardando aprovação. O que entrou foi vigia sem intermediário com conferência na tela.

### Processo perfeito, cortex por agente, 15/12/2026
Ordem de Thomas depois do erro Silvano, logo de Instagram trocando a fachada azul do Google: agente especialista faz exatamente o que Kael faria, com contexto inteiro e cortex proprio por missao, nunca resumo. Sistema executavel em `~/workspace/cortex-agente/`: PROCESSO-PERFEITO.md, cortex.py que cria e confere os 8 arquivos do cortex, exemplos bom e ruim Silvano. Trava de maquina em `qa_gate.py processo`: cortex completo lido e atualizado, ficha obrigatoria do lead com fonte por campo, conversa inteira, Google primeiro identidade com Instagram e Facebook so confirmando, print evidencia nunca asset, imagem primeiro com especificacao, QA gate exit 0, auditor diferente, matriz zero parcial e zero nao salvo decisao externa com dono, Kael confere a prova. Sem fonte provada ou divergencia de identidade: para no item, registra no cortex, reporta, segue a fila, nunca troca identidade nem inventa. Molde de agente reprova manifesto sem cortex_proprio, cada especialista tem CORTEX.md, regra e vigia DataStorm e registro de regras carregam a mesma decisao, prova por qa_gate.py decisao.

## Reorganização de 15/12/2026, fim do dia

Inventário do dia: processo perfeito com córtex por agente criado e ligado ao gate, registrado no fim da seção anterior ainda em 15/12 e não duplicado aqui, 8 scripts mecânicos sobre o registro com detector de ação vencendo, limite de execuções automáticas estourado e vigia pulado em silêncio, auditoria completa do funil somente leitura, análise de tudo que temos em 6 frentes, regra anti-loop e regra experiência igual ou não manda, skill de fidelidade visual e skill de modo de resposta, Backlog publicado com QA clicável, site prêmio de reserva direta publicado e não enviado, Confiança Repara fechado dentro do teto em homologação, desenho de teste A/B registrado sem aprovação para executar, e ideia dos scripts que faltam guardada sem aprovação para criar. Abaixo só o que vira peça reaproveitável do molde. O específico de cada negócio fica fora, citado só como exemplo no fim desta seção.

### Motor mecânico sobre a fonte única, script não é ciclo
Fonte viva: `~/workspace/datastorm-pipeline/scripts/`, com README, testes e provas contra o registro real. Reaproveitável em qualquer operação com registro único:
- Oito papéis mecânicos que toda operação do molde copia: relógio de janela e prazo, censo da fila, classificação por frase exata auditável com ambíguo indo para agente, coleta de identidade com fonte por dado e fonte que exige olho humano marcada como tal, QA expandido de máquina, métrica com não informado honesto, alerta de vigia que não rodou e montagem de proposta padrão só com variável provada com fonte verificável.
- Script roda fora do ciclo de agente, sem gastar ficha, e atua sobre a fonte única de verdade, nunca cria outra. Saída em JSON com ações e texto, para o ciclo ler sem interpretar prosa.
- Classificação mecânica só fecha o óbvio: automática, recusa clara, não é comigo, confirmar e aceitar por frase exata. Ambíguo, áudio, objeção e preço vão para agente. Sinal negado na mesma mensagem com aceite explícito é aceite, aceite junto de sinal real é contradição e vai para agente.
- Limite honesto declarado no README da peça: script só sabe o que está no registro e nas fontes públicas que ele alcança. Ele não lê a tela do sistema sozinho, não finge fonte que exige olho humano e não decide sinal ambíguo, identidade divergente, qualidade nem preço.
- Script testado em gaveta não é operação rodando. Em 15/12, 7 dos 8 scripts estavam sem chamador automático provado e só o relógio estava ligado em ciclo real pelo detector. Peça do molde só conta como viva com chamador, orçamento de execução e alerta com destinatário provados, o resto se relata como gaveta bem testada.
- Detector barato antes do agente caro: processo leve confere de tempos em tempos a saída do relógio e só acorda agente com ação vencendo de verdade, com dedup por item. Poll sem ação não gasta ficha de agente. Habilitar detector é decisão registrada, e dry run limpo mais caminho de acordar provado sem gravar estado vêm antes de ligar.

### Orçamento de execuções automáticas, vigia que não estoura o teto
Lição dura de 15/12, vale para toda rotina do molde:
- Toda automação nasce dentro de um orçamento total de execuções por dia da plataforma. Somar a demanda de todas as rotinas antes de ligar qualquer uma. Vigia sozinho pedindo mais execuções que o teto inteiro é defeito de desenho, não azar.
- Cadência segue janela útil e demanda: fora do horário em que pode agir, rotina não roda gastando ficha. Com movimento, ciclo curto. Esfriou, ciclo espaçado. Detector barato cobre o intervalo entre ciclos de agente.
- Execução pulada nunca grava status de sucesso. Pulado, falhado e sem leitura são estados próprios, visíveis no mesmo dia, porque silêncio de vigia parado custa cliente quente sem segunda etapa.
- Alerta sem destinatário não é alerta. Todo vigia declara quem recebe o aviso quando ele para, quando a sessão cai e quando o teto estoura, e o caminho do aviso é testado, não presumido.
- Sessão única de sistema externo é ponto único de falha declarado. Sem acesso à infraestrutura, não presumir API, webhook nem controle que não existe. Desenhar a operação dentro da realidade de acesso provada, tela logada e registro local, e declarar o teto de alcance da tela quando ele existir.
- Enxugar rotina que mexe em várias frentes ao mesmo tempo só com aprovação de Thomas, porque o corte atinge operação, memória e painel juntos. Proposta de enxugamento chega com conta fechada por rotina, não com promessa genérica de caber.

### Auditoria de funil somente leitura
Fonte viva: `~/workspace/datastorm-pipeline/auditoria-funil-2026-12-15/`, com censo, três frentes com saída própria e auditor diferente. Método reaproveitável em qualquer funil:
- Auditoria de diagnóstico é somente leitura por padrão: nada enviado, nenhum registro alterado, e o relatório declara isso na primeira linha com o corte de data e hora.
- Censo fecha o total: cada etapa com quantidade e leitura, vivos e encerrados somando o universo, e quem está fora do registro contado à parte com nome e motivo. Universo invisível para script é número do relatório, não nota de rodapé.
- Vazamento se nomeia por causa, não por sensação: prazo vencido, registro atrasado, cliente que falou por último sem resposta, quente sem dono e sem data de próximo passo. Funil que vaza por prazo não se conserta com mais lead.
- Urgência em camadas com dono e janela: hoje dentro da janela, amanhã dentro da janela ou ligação, janela expirada vira ligação. Cada item com última fala transcrita, hora e próximo passo, e divergência entre fontes marcada como divergência, nunca resolvida no chute.
- Material pronto se separa em liberável, aguardando decisão, bloqueado e obsoleto, com risco de anexo errado nomeado quando existem versões mortas na pasta. Versão final única marcada é regra de produção, não capricho.
- Quem o dono assumiu sem próximo passo datado entra como lista própria. Dono conduzindo sem data é trava contra duplicar, não é plano.

### Análise de tudo que temos, matriz sem ideia repetida
Fonte viva: `~/workspace/datastorm-pipeline/analise-tudo-que-temos-2026-12-15/`, 6 frentes em paralelo somente leitura, um arquivo por frente, auditoria separada. Peça de governança do molde:
- Antes de propor peça nova, inventariar o que já existe em quatro colunas: já temos e funciona com prova, já temos mas não está ligado ou é parcial com o furo exato, duplicado ou morto, e falta de verdade em ordem grave primeiro, perder cliente, duplicar, qualidade e velocidade.
- Ideia que repete peça existente não entra como novidade. Arquitetura que presume acesso que não temos não entra como plano. Realidade dura de acesso vai escrita na primeira página da análise.
- Número com prova e contradição resolvida à vista: contagem de teste rodada na análise, capacidade de produção provada por dia, escala testada em sintético separada do gargalo real, que costuma ser entrada manual, sessão e limite de execução, não o script.
- Conclusão honesta de escala: qualidade comprada com tempo de agente por unidade quebra em volume, e isso se diz com o número provado de pacotes por dia, nunca com promessa de que agente em paralelo resolve sozinho.
- Lacuna conhecida vira ideia guardada com dono de decisão, sem construir antes da hora. Exemplo do dia: os 10 scripts que faltam de verdade em `~/workspace/ideias/scripts-datastorm-que-faltam-2026-12-15.md`, guardados por ordem de Thomas para analisar mais tarde, nada aprovado para criar.

### Regra anti-loop, missão grande com teto
Regra de Thomas em 15/12, vale para toda missão grande do molde:
- Antes de começar, congelar lista mestra, critério de pronto, teto de voltas, tempo e tokens quando der para medir, e ordem grave primeiro: segurança, dinheiro, fluxo do cliente, depois detalhe.
- Cada volta só corrige item da lista mestra ou grave novo provado. Detalhe menor vira pendência conhecida com dono e não abre volta nova.
- Auditor diferente de quem codou, teste clicável na tela e prova no servidor com dado gravado e relido, como já estava no QA guardião.
- Se a matriz não zerar dentro do teto, parar e relatar sim, parcial e não com evidência, pedindo decisão de Thomas. Nunca continuar auditando sozinho nem inventar loop. Homologação com pessoa real fecha o que auditor interno não fecha.
- Matriz que não muda entre voltas é sinal de teto atingido, não de insistir mais uma. Estado honesto ao fechar: homologação não é ideal, não é 100% e não é go-live.

### Experiência igual ou não manda, fidelidade visual com prova
Regra de Thomas em 15/12 e skill criada no dia em `~/workspace/custom-skills/visual_reference_fidelity/SKILL.md`:
- Antes de mandar qualquer front, Kael confere ele mesmo, com print aberto comparado com a fonte. Se não for 100% igual à experiência de referência, nem manda. Falar que não conseguiu em vez de entregar piorado.
- Referência congelada antes de construir: imagem aprovada, experiência de produto nomeada, front anterior aprovado ou identidade do próprio cliente, com traços conferíveis de layout, navegação, densidade, interação, tipografia, cor e espaçamento. Nível de referência é piso, nunca desenho para copiar, e identidade de outro cliente nunca se clona.
- Ativo real primeiro: galeria completa do Google, site, Instagram, Facebook e Street View abertos antes de desenhar, logo provada como sendo do cliente, foto real na melhor qualidade com fonte registrada, design system extraído do material real. Zero foto só com prova de todas as fontes abertas.
- Logo integrada à composição, nunca colada, encaixotada ou flutuando sobre a abertura. Mídia íntegra: foto sem corte que importa, vídeo na orientação, velocidade e peso do original conferidos na página entregue.
- Portão lado a lado antes da entrega: print do pronto na mesma largura da referência, comparação elemento por elemento e clique atravessando a peça. Imagem de design nunca se apresenta como print do construído, e igualdade não conferida nunca se afirma.
- Front de cliente sem nenhum valor ou preço, conferido no HTML entregue e não só na intenção. Referência mínima de site prêmio subiu em 15/12: sites de reserva direta feitos para hosts são o piso, e a peça da operação tem que ser muito mais forte que eles, nunca só igual.

### Configurável pelo dono dentro do sistema, decisão delegada vira ajuste
Linha reafirmada por Thomas em 15/12 no fechamento da rodada da Confiança, reaproveitável em todo sistema do molde:
- Escolha de negócio que o dono final pode ajustar não vira decisão que Thomas fecha uma a uma. Vira configuração dentro do sistema, flexível, com o sistema inteiro coerente automaticamente a partir dela.
- Divisão de valor configurável por componente, cada percentual ajustável separado, e o resto do sistema, orçamento, fatura, garantia e pagamento, recalcula sozinho a partir da configuração vigente.
- Configuração com limite, simulação antes de valer, vigência futura e auditoria de quem mudou, como já estava no portão de verdade do sistema 100% completo. Modelo de configuração se aprova uma vez, valor dentro do modelo é do dono.
- Não ficou provado se a implementação atual já faz isso por completo, e essa frase acompanha a peça. Direção aprovada não se relata como comportamento provado do sistema.

### Registro estruturado que aguenta escala
Furos provados pela auditoria e pela análise de 15/12, viram exigência de nascimento de qualquer registro do molde:
- Lead vivo sem dono, sem próxima ação e sem prazo estruturado não passa na escrita. Dono, janela, última mensagem do cliente e próximo passo são campos com data e hora, nunca inferidos de texto livre por regex.
- Identidade estável antes de produzir e antes de enviar: id próprio, telefone obrigatório quando o canal é telefone e chave de deduplicação conferida. Quase duplicado perigoso se resolve antes do material, não depois do envio.
- Vocabulário fechado: etapa, status, certeza e tipo de evento saem de lista oficial única. Status em texto livre com dezenas de valores únicos quebra censo, script e auditoria ao mesmo tempo.
- Material como objeto único com estado, fonte, versão final marcada e link, em vez do mesmo material espalhado em vários campos. Histórico com tipo de evento, quem fez e canal, além do carimbo.
- Validação na escrita com esquema fechado e trava de concorrência, reconciliação periódica entre tela, registro e material pronto, e quem está fora do registro entra ou encerra com motivo. Registro que só o agente escreve na mão é ponte manual declarada, não integração.

### Quente de preço sai do texto comum, áudio e call com hora
Ajuste aprovado por Thomas em 15/12, sem mexer no resto do funil. Reaproveitável em qualquer operação de conversa:
- Lead quente que pergunta preço, fala caro ou vou pensar sai do texto comum para áudio curto do dono com nome, empresa e sinal daquele cliente, convidando para call curta com dois horários marcados. Preço cedo, hora marcada, nunca terminar em depois eu chamo.
- Biblioteca de áudios estratégicos gravados pelo dono, com gravação guardada no sistema, para os momentos certos do fluxo. Áudio de biblioteca é padrão aprovado, áudio fora do padrão continua precisando de aprovação na hora.
- Dúvida de como é possível melhorar se responde com o mecanismo, não com promessa: o ativo principal fazendo a plataforma confiar e impulsionar a presença local e a indicação na pesquisa, mais a estratégia para ser indicado nas respostas das IAs. Presença básica que o cliente já tem não é a venda, a venda é o que falta para ser encontrado e escolhido.
- Antes de mexer no funil que já roda, manter o fluxo original e a inteligência atual para não perder lead. Ajuste aprovado entra cirúrgico, o resto fica intocado até decisão nova.

### Teste A/B desenhado sem executar, controle intocado
Desenho apresentado por Thomas em 15/12 em `~/workspace/datastorm-pipeline/teste-ab-2026-12-15.md`, só executar quando ele falar. Entra no molde como modelo de desenho, com status de proposta:
- Cada fluxo por serviço com seu A/B próprio e variação para call, porque dor, prova e critério de entrada mudam por serviço. Fluxo atual é o grupo controle e não muda durante a comparação, senão não dá para saber o que causou a diferença.
- Hipótese escrita antes do teste, na pergunta que o teste responde, por exemplo prova chegando tarde demais contra oferta parecendo produto solto sem dor concreta. Produção pesada antecipada só entra no teste com qualidade, verdade da prova, custo e tempo de resposta medidos junto.
- Prova antecipada por classe do que o cliente já tem: sem ativo, ativo novo mais diagnóstico e print da pesquisa real na região mostrando quem aparece. Ativo ruim, ativo refeito mais diagnóstico do que vaza. Ativo bom, estratégia de amplitude e indicação, nunca remake.
- Execução só com lote, quantidade, texto exato, critério de divisão dos grupos e período definidos e aprovados. Documento de ideia não autoriza disparo, produção em lote, mudança de fluxo nem promessa comercial nova.
- Métrica de decisão continua receita por mil contatos e o que fica depois, não taxa de resposta, como já estava no método de teste de oferta.

### Automação existente se audita antes de confiar
Leitura somente leitura de 15/12 do único fluxo automático da plataforma, reaproveitável ao entrar em qualquer sistema herdado:
- Inventariar automação que já existe na conta antes de desenhar a nossa: gatilhos exatos, espera, estado ligado ou pausado e mensagem inteira relida. Fluxo pausado com variável quebrada entre colchetes é risco adormecido, religar sem corrigir manda texto quebrado para cliente.
- Variável literal não resolvida reprova no QA de máquina e na leitura humana. Mensagem automática só religa com variável provada preenchendo em caso real conferido.
- Em toda abertura do sistema de conversa, primeiro bater o olho na lista de mensagens recentes inteira e abrir cada conversa nova, antes da fila antiga. Quem aceita a proposta entra automaticamente na segunda etapa de produção e envio, e a operação segue se atualizando sem Thomas precisar cobrar de novo.
- Fala de cliente passada a Thomas só transcrita exata, com hora e quem mandou. Resumo nunca vira citação e, sem transcrição, dizer não conferido. Lead bloqueado por divergência de identidade vira tarefa de destravar com prova, dono e próximo passo, nunca estado final esquecido.

### Ferramenta interna nasce com banco limpo e QA na URL pública
Exemplo do dia: Backlog publicado em 15/12 para Thomas organizar checklists em ordem de prioridade, fonte em `~/workspace/backlog-app/`. O método entra no molde:
- Ferramenta interna de uso diário nasce com banco funcionando e vazio e limpo para o dono começar, sem dado de teste misturado com dado real. Dado de QA se limpa depois do teste e isso se declara.
- QA clicável na URL pública, não só local, com print desktop e mobile guardados junto do código. Parcial visual se declara parcial: essência igual à imagem conceito não é pixel igual, e a frase acompanha a entrega.
- Modo de resposta também é peça do molde, skill criada em 15/12 em `~/workspace/custom-skills/response_mode_complete_organized/SKILL.md`: calma, só pergunta e só me fala são modo só resposta, sem construir nem card proativo dentro da pergunta. Explicação pedida sai completa e organizada no chat, um item embaixo do outro, separando confirmado, proposta e desconhecido. Correção de Thomas se repara na mesma volta, refazendo a resposta inteira no formato certo.

### Específico de negócio, fora do molde, só exemplo
- DataStorm e Nyroh: clientes, filas, envios do dia, janelas de cada lead, oferta de R$ 380 mantida para quem adiou e textos por cliente. O que entrou no molde foi motor mecânico, orçamento de execuções, auditoria de funil, quente de preço e teste A/B como desenho, não os casos.
- Hotel de reserva direta publicado em 15/12 com fotos reais e nenhuma mensagem enviada, aguardando aprovação para o WhatsApp pessoal, com divergência de endereço entre fontes para confirmar antes de virar oficial. O que entrou foi o piso de referência e a confirmação de fato divergente antes de publicar como oficial.
- Confiança Repara, Diego e Elaine: matriz fechada no teto, telas e decisões externas deles, nada enviado a eles. O que entrou foi anti-loop na prática e configurável pelo dono, sem afirmar que a implementação já faz tudo.
- FunilMapa encerrado por decisão de Thomas em 15/12 até ele retomar, e diagrama de fluxo em quadro visual ainda sem os ramos de decisão e mensagens exatas. O que entrou foi experiência igual ou não manda, não a ferramenta.
- SendGreen desligado na gaveta por decisão de Thomas, operação importante é a atual. O que entrou foi rotina morta não fica ligada pedindo execução, e corpo de rotina desligada não pode continuar dizendo que fica ligada.
- Backlog, checklists e prioridades de Thomas. O que entrou foi ferramenta interna com banco limpo e QA na URL pública.

## Reorganização de 16/12/2026, fim do dia

Inventário do dia: qualidade absoluta formalizada por Thomas, missão motor com orquestrador ligando os scripts nos pontos do fluxo e orçamento de execuções recalculado, Projeto Dois Pés na Porta 2027 como único teste vigente e ideia futura registrada em documento separado, método GEO completo com fato, consenso e hipótese separados, boilerplate vencedor de oferta operada com benchmarking provado, captação em blocos com dedup e validação de canal antes do disparo, caixinhas limpas com dedup semântico e loop da noite no cerebelo, restauração literal de front a partir do zip original com auditoria que reprovou parcial, e geradores do Money Machine OS com exemplos de saída e QA de inventário. Abaixo só o que vira peça reaproveitável do molde. O específico de cada negócio fica fora, citado só como exemplo no fim desta seção.

### Qualidade absoluta, o que é de agente e o que é de script
Regra de Thomas em 16/12/2026, vale para toda empresa que nasce do molde:
- Peça que o cliente vê e julga continua com IA e agente: diagnóstico, site, identidade, foto e logo reais, design system, copy e julgamento de sinal. Nada genérico, nada de template disfarçado de personalização.
- Script e automação só no mecânico e repetido: captura, validação, reconciliação, fila, prova de envio e QA objetivo. Automação nova só entra provando que preserva a personalização real da peça.
- Escala de abordagem não é escala de produção premium. Abordar mais gente não autoriza produzir pior para cada um. Se o volume quebra a qualidade, o gargalo se declara com número, não se esconde atrás de automação.
- QA objetivo barra o erro de máquina, auditor diferente julga qualidade. Um não substitui o outro.

### Motor ligado nos pontos do fluxo, com orçamento provado
Fonte viva: `~/workspace/datastorm-pipeline/missao-motor-2026-12-16/RELATORIO.md`, `~/workspace/datastorm-pipeline/scripts/orquestrador.py` e seção 10 de `~/workspace/datastorm-pipeline/REGRA-DECISAO-LINHA-RACIOCINIO.md`. A peça de ontem era o motor mecânico em gaveta, a de hoje é o motor com chamador:
- Orquestrador único liga cada script no ponto certo do fluxo: abertura do ciclo roda alerta, censo e relógio antes da fila antiga, mensagem nova transcrita roda classificação, confirmação de responsável roda proposta padrão com QA, aceite roda coleta de identidade, pré-envio roda QA expandido e fechamento roda métrica, censo e alerta.
- Saída compacta em JSON com exit de cada script. Exit de reprovação para aquele item sem travar a fila, exit de entrada inválida volta para o agente corrigir a ficha. Saída completa só sob pedido, para auditoria, sem despejar o registro inteiro no contexto.
- Gate antes de acordar agente: madrugada e fora de janela se barram em processo barato, sem gastar ficha. Vigia com teto diário de wakes, alerta de silêncio com destinatário nomeado, dedup e teto de avisos por dia.
- Orçamento fechado com conta, não com promessa: somar agendadas oficiais mais pior caso de wakes com teto e deixar margem declarada abaixo do limite da plataforma. Front de pipeline lê espelho do registro sem acordar agente, coleta de memória roda mecânica com wake só em falha.
- Matriz honesta ao fechar: sim, parcial e não, com parcial nomeando a prova viva que falta, o horário dela e o dono. Código pronto com prova viva pendente é parcial, nunca pronto. Decisão que é do dono fica listada como decisão dele, com o custo de cada opção em execuções por dia quando for o caso.

### Oferta operada em bundle, serviço concluído vira prova
Fonte viva: `~/workspace/boilerplate-vencedor-nyroh/BOILERPLATE-VENCEDOR.md`, criado em 16/12/2026. Modelo reaproveitável para negócio local de serviço:
- A venda não é ativo parado, é operação semanal: cada serviço concluído vira pedido neutro de avaliação para todos os clientes atendidos, indicação e retorno programado, cada orçamento recebe follow-up com origem registrada, e o dono recebe prova mensal curta com conversas, orçamentos, avaliações, ligações e citações.
- Bundle de presença completa: diagnóstico com concorrentes, perfil local impecável, site citável por serviço, WhatsApp organizado, reputação operada e medição em IA. Presença isolada ancora preço para baixo, operação que toca receita sustenta recorrência.
- Benchmarking com prova antes de precificar: concorrente direto e indireto com preço, fonte e data de consulta, estudo com tamanho de amostra e viés declarado, política oficial da plataforma citada. Preço sugerido nasce dessa conta, com entrada promocional e recorrência separadas e verba de anúncio fora.
- Fato, inferência e hipótese em três linhas separadas no documento da oferta. Hipótese de preço e de retenção se valida com primeiros clientes e churn em prazo declarado, nunca se vende como fato.
- Métrica em 30, 60 e 90 dias amarrada a comportamento operado, base implantada, avaliações pedidas para todos, follow-up rodando, medição repetida, e não a promessa de posição. Nunca prometer primeiro lugar, nota mínima, quantidade de avaliações, remoção de negativa verdadeira, citação garantida em IA nem agenda cheia. Garantia honesta é processo, prova e medição.
- Risco principal nomeado antes de vender: dono que não alimenta serviço concluído, custo de mensagem sem franquia, suporte virando gargalo e sazonalidade fora do pico. Operação mínima sem quebrar qualidade escrita junto da oferta, com o que é script e o que é agente.

### GEO medido, ser nomeado pelas IAs sem hype
Fonte viva: `~/workspace/geo-metodo-nyroh/METODO-GEO-NYROH.md`, método completo criado em 16/12/2026:
- GEO de verdade é entidade consistente, fato completo, página legível por máquina, prova original, avaliação real, menção fora do site e medição repetida. Arquivo secreto, schema especial e texto escondido para robô são hype sem prova e não se vendem.
- Não existe posição fixa em IA. Existe frequência de menção, citação e recomendação em amostra repetida. Ler não é citar, citar não é recomendar, recomendar não é clique. Cada camada se mede separada, por motor, cidade e período, com o mesmo painel de prompts congelado.
- Diagnóstico antes de promessa: painel de perguntas como o cliente do cliente pergunta, sem o nome da empresa nos prompts de descoberta, baseline em poucos motores bem medidos, execuções repetidas em conversa nova, mapa de concorrentes mais nomeados e das fontes mais citadas, auditoria de entidade e de técnica item a item.
- Correção na ordem que importa para negócio local: perfil local com categoria certa e serviços um a um, avaliações recentes que descrevem serviço e bairro pedidas a todos sem seleção, página por serviço com resposta direta e passagem citável, diretórios e listas locais consistentes, menção fora do site.
- Venda honesta do serviço: medir como a IA responde, descobrir quem ela recomenda e por quais fontes, corrigir o que está errado, entrar nas fontes certas e provar a mudança rodada após rodada. Número de laboratório e multiplicador de tráfego de IA não viram promessa para cliente local.

### Teste sazonal com capacidade real e documento separado para o futuro
Fonte viva: `~/workspace/datastorm-pipeline/fluxo-dois-pes-na-porta-2027.md` e `~/workspace/your_files/ideia-futura-call-na-segunda-mensagem.md`, decisões de Thomas em 16/12/2026:
- Um teste vigente por vez, com documento próprio, nicho, janela e regra de parada. Fluxo anterior não roda junto, senão não dá para saber o que causou o resultado.
- Escassez só com cota real controlada: vagas declaradas são as vagas que a operação aguenta, a fala muda quando resta uma e para ou muda quando fecha. Diagnóstico gratuito mesmo sem fechar reduz o risco de aceitar ouvir, e a proposta fecha com pergunta simples de permissão para mandar.
- Narrativa de próximo ciclo: montar a estrutura no mês fraco para chegar tracionando no mês de maior procura, com o fator de demanda nomeado e sem garantir resultado. O material de diagnóstico fala a língua do projeto, o ativo do cliente fala a língua do cliente.
- Preço perguntado sai do texto para call com dois horários contados do momento do envio, horário marcado fica preenchido. Valor posterior à entrada promocional fora da mensagem, pergunta sobre ele volta para o dono responder na hora.
- Follow-up curto depois de silêncio sobre a prova, com fato novo de vagas e convite para call, dentro da janela e do horário permitido. Exceção de horário vale só para o dia declarado e fica escrita como exceção daquele dia.
- Métrica do teste definida antes: confirmaram ser responsável, aceitaram receber, leram a prova, perguntaram preço, aceitaram call e fecharam.
- Ideia futura em documento separado, com a frase de que não entra no teste de hoje e não altera o documento principal. Definido e futuro nunca se misturam no mesmo fluxo, e a redação escolhida pelo dono se usa como ele disse, sem melhorar para outro enquadramento.

### Captação em blocos, dedup e validação de canal antes de abordar
Fonte viva: `~/workspace/leads-vitor/16-12-26/`, com listas brutas, únicas e validadas separadas em arquivos próprios:
- Coleta em matriz de nicho por região, entregue em blocos numerados, para abordar por recorte e saber de onde cada lead veio. Bloco é unidade de controle, não só de arquivo.
- Funil de lista com contagem em cada etapa e arquivo separado por etapa: bruto coletado, único depois de dedup, com telefone, validado no canal de abordagem. Só a lista validada entra em disparo, e a perda entre etapas fica visível em número.
- Validação de canal antes de gastar abordagem: número que não existe no canal não recebe mensagem, não entra em métrica de conversão e não polui a fila. Lista bruta sem validação fica guardada como bruta, nunca se mistura com a validada.

### Rotina do dono, caixinhas limpas e loop da noite
Fonte viva: `~/workspace/cerebelo/README.md`, seção de 16/12/2026, com `call_boxes.py`, `loop_noite.py`, `inbox_organizer.py` e `qa_call_boxes.py`:
- Caixinha por tipo de ação, sempre com Só Confirmar, Fogo e 1 Agora único. Dedup semântico entre caixinhas e entre fontes, com pulados logados, vencido fora do Fogo, teto de pendentes triados e teto de Não Fiz e Retomar com resto contado e estacionado.
- Frescor declarado dentro da própria caixinha: prévia gerada antes da consolidação se declara prévia com a defasagem, conteúdo idêntico ao do dia anterior se descarta como cópia com ausência honesta, backup antes de sobrescrever qualquer estado.
- Loop da noite em ordem fixa depois da consolidação da memória: organizar inbox, rodar o loop, sugestão de fora com a coisa pronta, montar caixinhas do dia seguinte e reler com QA semântico independente lendo os arquivos gerados.
- Gatilho da call da manhã sem spam: processo barato confere a janela, teto de um chamado por dia, marcador cala o gatilho se o dono falar primeiro. Sem sinal do dono não dá para saber que ele acordou, e esse limite se declara no desenho em vez de fingir detecção.

### Restauração literal de front e dado real sem mock
Fonte viva: `~/workspace/vektor-original/qa/RELATORIO.md`, rodadas de 16/12/2026:
- Front que já funciona se preserva literal da fonte: restaurar os arquivos originais byte a byte, tirar funcionalidade acrescentada sem pedido, e só mexer fora do front, backend, banco e trava de servidor, quando a ordem é voltar à experiência de antes.
- Comparação com prova: diff contra a fonte nomeando arquivo por arquivo o que mudou e por quê, print lado a lado na mesma largura, QA clicável atravessando telas, abas e mobile, persistência provada salvando, relendo do banco e restaurando.
- Dado real sem mock disfarçado: exemplo mocado esvaziado ou declarado exemplo, percentual sem passagem histórica provado removido ou declarado desenho, métrica zerada é o dado real e se diz isso, botão que não faz nada de verdade sai.
- Auditor diferente pode reprovar parcial mesmo com QA verde, e a reprovação fica registrada com os furos e o dono de cada parcial. Igualdade de casca não é igualdade de experiência completa, e parcial aceito é decisão do dono, não do construtor.
- Nível de profundidade em canvas denso, macro, fase e detalhe só mostrando e escondendo o que já existe, é desenho a aprovar com imagem sobre print real antes de construir. Ligação resumida entre etapas é conteúdo novo e não se vende como só mostrar e esconder sem o sim do dono.

### Gerador com exemplo de saída e QA de inventário
Fonte viva: `~/workspace/money-machine-os/dashboard/INVENTARIO.md`, `~/workspace/money-machine-os/dashboard/QA.md` e `~/workspace/money-machine-os/06-geradores/exemplos/`:
- Cada gerador do molde, oferta, ângulos, página, criativos, campanha, recuperação, calculadora e roteiro de vídeo, guarda um exemplo de saída ao lado, para quem usa saber o formato esperado antes de rodar.
- Documento de peça do molde declara entrada, saída e critério de pronto, e o QA de inventário confere isso em massa: documentos sem os três campos, links relativos quebrados, testes rodados e banco real separado do banco de exemplo, com contagem de cada um.
- O que o QA não prova se escreve no próprio QA: coleta com teto de gasto, venda real dependendo de teste aprovado, transcrição faltando, jurídico e fiscal para validar com profissional. Inventário completo não é operação provada.

### Específico de negócio, fora do molde, só exemplo
- DataStorm e Nyroh: nichos de refrigeração e películas, valores de entrada e assinatura do teste, texto exato da segunda mensagem, follow-up de vagas e leads do dia. O que entrou no molde foi teste sazonal com cota real, oferta operada em bundle e motor ligado nos pontos do fluxo, não os casos nem os preços.
- Listas de leads de 16/12/2026 com suas contagens por etapa. O que entrou foi captação em blocos com dedup e validação de canal, não os leads.
- VektorFunnel e o zip original de Thomas, com nós, decisões e leads do registro dele. O que entrou foi restauração literal com prova e dado real sem mock, não a ferramenta nem o fluxo.
- Painel da Vida, caixinhas e call da manhã de Thomas. O que entrou foi caixinha limpa com dedup, frescor declarado e loop da noite em ordem fixa, não o conteúdo pessoal.
- Money Machine OS e suas camadas. O que entrou foi gerador com exemplo de saída e QA de inventário com limite declarado, não as ofertas de exemplo.

## Maos P0 executaveis do molde de agente, 17/12/2026

Empresa que nasce do molde usa as maos P0 em `~/workspace/agente-molde-perfeito/maos-p0/`: pacote de contexto por missao, blackboard tipado, fila duravel com dono unico, contrato de delegacao executavel, policy engine com aprovacao por hash, tool gateway com catalogo e idempotencia, QA objetivo, dataset de falhas, trace com custo por sucesso verificado, saude do squad, skills carregaveis e boilerplates com variavel provada, incluindo o boilerplate empresa. Rodar: `python3 maos.py --help` naquela pasta, testes com `python3 -m unittest discover -s tests`. Estado honesto: testado localmente, nao ligado em operacao real de nenhuma empresa ainda.

## Camadas do esqueleto de agente, correcao de 17/12/2026

Thomas corrigiu a mistura de camada: projeto consome esqueleto, esqueleto nao depende de projeto. Nucleo universal do agente, adaptadores de operacao e instancias de projeto estao separados em `~/workspace/agente-molde-perfeito/maos-p0/CAMADAS.md`. Empresa que nasce do molde e instancia que consome nucleo e adaptador. DataStorm, MOVAI, Confianca, Money Machine e sistema universal de autoridade nao definem o esqueleto.

## Reorganização de 17/12/2026, fim do dia

Inventário do dia: esqueleto de agente, mãos P0 e separação de camadas já registrados acima neste mesmo dia e não duplicados aqui, cérebros de gestor de tráfego e de gestor de cliente criados e complementados, operação viva de atendimento com ponte local, recuperação automática e nervo construídos e testados localmente, pesquisa ampla de produtos com córtex de pesquisa separado e trava de cobertura, modelo de portfólio de negócios com testes semanais, regra do contorno diante de canal bloqueado, Painel do dono como máquina principal, plataforma de comunidade e movimentos com auditorias visuais reprovando pronto, permuta de operador residente executada em lote aprovado com contorno de canal, e auditoria de tráfego pago terminando em pausa por medição insuficiente. Abaixo só o que vira peça reaproveitável do molde. O específico de cada negócio fica fora, citado só como exemplo no fim desta seção.

### Cérebro de gestor de tráfego pago
Fonte viva: `~/workspace/custom-skills/gestor-trafego-cerebro/SKILL.md`, com referências de diagnóstico, Google, Meta, vídeo, native, criativo, tracking, oferta, testes, nichos, economia, aprendizado e ciclos de vida. Estado honesto: pronta para piloto supervisionado, benchmark Brasil e Portugal por nicho não achado auditável e evals ainda não rodados com respondente e auditor diferente.
- Diagnóstico e matemática antes de canal e criativo: oferta, ticket, margem, valor do cliente no tempo, fechamento, capacidade, área, prova, destino, tracking, histórico, caixa e prazo. Conta que não fecha se diz não, com proposta de oferta, recorrência ou canal orgânico.
- Canal por intenção e economia, não por moda: busca pronta no Google local primeiro para serviço local, demanda latente visual em Meta com diversidade real de conceito, consideração em vídeo, native fora de serviço local pequeno. Site único sem recorrência não sustenta frio pago.
- Tracking antes de mídia e CRM como fonte de verdade de dinheiro: evento de otimização é lead qualificado ou venda devolvida do CRM, não clique. Sem sinal de qualidade, a plataforma otimiza para curioso.
- Criativo como segmentação: cada peça com nível de consciência, filtro de público, situação, prova real, formato, legenda e chamada única. Estrutura simples, teste grosso, uma variável por vez, hipótese e regra de matar e escalar pré-registradas.
- Ciclos de vida por cliente e do gestor: diário protege dinheiro e lead, semanal decide matar, manter ou escalar, quinzenal corrige oferta, página, filtro e criativo, mensal prova resultado e prepara renovação, trimestral planeja estação e verba, semestral revisa contrato, preço, escopo e expansão. Ciclo sem dono, substituto, janela, fonte conferida e prova gravada e relida é parcial declarado, nunca rotina viva.
- Auto-crescimento sem auto-aprovação: feedback negativo vira causa classificada, peça em rascunho, eval, auditor diferente, piloto só aprovado e regra promovida por escopo, com regressão e medição de recorrência. Gastar, enviar fora de padrão, apagar, mudar preço ou fechar continua pedindo sim específico.
- Nicho primeiro: núcleo universal, depois camada do nicho ou nicho paralelo. Genérico é base, nunca entrega final. Benchmark sem fonte auditável não vira número, método de piloto manda.

### Cérebro de gestor de cliente e operação viva supervisionada
Fontes vivas: `~/workspace/custom-skills/gestor-cliente-cerebro/SKILL.md`, `~/workspace/gestor-cliente/operacao-viva/README.md`, `~/workspace/gestor-cliente/recuperacao/README.md` e `~/workspace/gestor-cliente/nervo/README.md`. Estado honesto: ponte local pareada e connected com teste ida e volta provado, operação local com CRM, pipeline, inbox, financeiro, onboarding, agenda, SLA, relatórios, login e backup, auditor ainda com parciais, atendimento automático pausado por Thomas em 17/12 às 18h22 até ele retomar, e nenhum uso com cliente sem aprovação específica de pessoa, texto, quantidade e horário.
- Gestor honesto supervisionado: natural, com nome e memória, apresentado como gestor da operação e assistente digital supervisionado, nunca afirma ser humano, nunca inventa vida pessoal. Perguntou, verdade simples, com opção de chamar o dono.
- CRM é a fonte de verdade de cliente, conversa, consentimento, pipeline e prova. Canal é transporte substituível. Rota de escala é API oficial com número dedicado e janela de 24 horas. Ponte não oficial só como piloto escolhido, número dedicado, consentimento, baixo volume, supervisão, plano de migração e risco declarado, sem evasão, sem spam e sem disparo frio.
- Fluxo obrigatório: ler ficha viva e última conversa, classificar etapa, intenção, gravidade, risco, janela e consentimento, conferir fato na fonte, escolher autonomia, responder com reconhecimento, fato, prova e uma próxima ação, registrar conversa, decisão, aprovação, prova, dono e prazo. Sem registro, não aconteceu.
- Operação viva local separada em ponte, watcher, backend e front, só em endereço local, nenhuma mensagem sai sem aprovação humana registrada. Watcher observa mudança sem ler conteúdo, log leva só tipo, contagem e status, nunca texto de cliente nem número.
- Recuperação automática: bootstrap com trava única, supervisor com reinício progressivo, verificação periódica silenciosa quando saudável, backup criptografado com checksum e retenção, estado desejado que parar desativa e subir reativa. QR velho nunca se escaneia, só QR fresco gerado depois do início da recuperação. Troca real de máquina não provada se declara não provada.
- Fila segura de envio: antes de enviar, item vira enviando e grava atômico. Queda no meio vira incerto para revisão e nunca reenvia sozinho. Idempotência evita duplicar criação e aprovação repetida.
- Nervo de mensagem nova: ingestão por marca d'água com dedup, agrupamento por conversa com espera por prioridade, transcrição de áudio local, lote reivindicado com lease acordando agente, rascunho exato salvo para o dono aprovar, editar ou segurar. Fogo fura espera, madrugada segura normal, teto de agentes, lotes e wakes por dia, cliente barulhento não monopoliza a fila.
- Escala honesta desenhada e não implementada: uma célula de piloto prova fluxo e qualidade, não milhares. Caminho é células isoladas por grupo, banco com claim transacional, fila morta, API oficial, aprovação por risco e métricas por prioridade e célula. Premissa ilustrativa se rotula ilustrativa, nunca benchmark.

### Pesquisa ampla com trava de cobertura e córtex separado
Fontes vivas: `~/workspace/custom-skills/wide_research_coverage_gate/SKILL.md` e `~/workspace/cortex-pesquisa/README.md`. Nasceu do erro de apresentar coleta grande como leitura integral.
- Critério exato congelado antes de coletar, nas palavras de quem pediu: tipo de fonte, tema, lugar, recência e quantidade. Vizinho próximo é outro critério, curso não é mentoria, listagem não é leitura, link coletado não é vídeo assistido.
- Nível de cobertura por fonte no próprio registro: coletada com snippet, aberta, lida ou assistida integral, falhou ao abrir. Só conta como integral quem abriu a fonte e trabalhou do conteúdo completo, não de título, descrição ou resumo indexado.
- Entrega abre com a cobertura em palavras simples, quantas fontes em cada nível, e nomeia o resultado pelo que ele é, mapa de sinais ou leitura profunda. Achado provado em fonte integral separado de padrão sugerido por snippet. Recontagem de auditor se declara recontagem, nunca leitura.
- Córtex de pesquisa separado do córtex de conversas: pesquisa de mercado não contamina fato de conversa, consolidação recontável por script, front e PDF gerados da mesma base, evidência parcial declarada na fonte e alegação de faturamento rotulada alegação, não auditoria.
- Leitura de produto reutilizável: motores mãe com filhos nichados, entregável por nicho, preço sugerido marcado não validado em venda e exploração sem aprovação não vira construção nem escolha de produto.

### Portfólio de negócios em testes semanais e piloto concierge
Modelo definido por Thomas em 17/12/2026, fontes de exemplo em `~/workspace/negocio-kael-500-dia/` e `~/workspace/negocio-kael-15k-30-dias/`:
- Dois negócios novos testados por semana, tocados sozinhos pelo operador, matar rápido o que não der sinal, continuar, melhorar e escalar o que der certo, e na semana seguinte abrir mais dois testes. Portfólio vivo, não aposta única.
- Comparativo de rotas antes de escolher: ticket, clientes necessários para a meta, velocidade da primeira venda, problema central e decisão por rota, com rota principal, segunda vertical, reserva e não liderar declarados. Narrativa boa com conta ruim perde para conta que fecha.
- Piloto concierge antes de produto: entrega manual operada com processo escrito, digest priorizado em vez de lista bruta, ficha de viabilidade com fonte oficial, data de leitura e campo não confirmado, amostra antes da venda, página de oferta, mensagens prontas, contrato e onboarding em checklist, calculadora de funil e QA de entrega. Fora de escopo escrito junto da oferta, sem promessa que não se cumpre.
- Gateway configurado uma vez com o dono e depois operação sem ficar pedindo. Nome, domínio, contrato, primeiro lote, texto, gasto, envio e fechamento que amarram o dono continuam pedindo aprovação específica. Meta de receita é meta de trabalho, nunca promessa de renda ou de saída.

### Regra do contorno e aquisição sem canal único
Regra de Thomas em 17/12/2026, nascida de canal principal bloqueado e venda parada:
- Tudo que der errado, pensar na mesma hora em como contornar e já trazer o caminho alternativo preparado, em vez de só relatar o bloqueio. Bloqueio de canal vira outro canal, trava de perfil vira reclassificação do alvo, e o relatório do erro vem junto com a rota nova pronta para aprovação.
- Empresa do molde não depende de um canal só de aquisição. Canal travado é gargalo declarado com número e contorno, e a meta de operação é ter vários canais funcionando em paralelo, cada um com dono, padrão aprovado e métrica, ligando primeiro os que o dono escolher.
- Contorno nunca é disfarce para quebrar regra de plataforma, esconder avaliação, fingir ser humano ou prometer o que não se cumpre. Contorna-se o canal, não a verdade.
- Critério de qualidade por missão definido e averiguado por quem executa, não só funcionamento, teste e permissão. Qualidade visual e desejo também reprovam.

### Painel do dono como máquina principal
Fontes vivas: `~/workspace/painel-vivo-thomas/SPEC.md`, `CRITERIO-QUALIDADE.md`, `AGENTES-E-MAOS.md` e `INVENTARIO-COFRE.md`. Estado honesto: construído localmente com QA e reauditoria, pegada visual ainda decisão do dono, link público ainda na versão anterior aguardando sim para publicar.
- Prioridade de construção: a máquina pessoal que ajuda a fazer qualquer projeto vem antes do projeto da vez. O dono vive por decisões, a máquina avança o máximo sozinha e só chama no que depende dele, com uma ação Agora por vez e captura em menos de 10 segundos.
- Só entra o decidido ou confirmado como fato. Exemplo marcado como exemplo, nada mocado como real, desconhecido como desconhecido, dado velho com carimbo. Gastar, enviar, apagar e fechar com sim específico, decisão chega inteira com pergunta, resposta pronta, cliente, dinheiro, risco, reversibilidade e prazo.
- Agentes visíveis e operáveis no painel, cada um declarando a camada, núcleo universal, adaptador de operação ou instância de projeto. Cofre cataloga caminho e metadado de sistemas, boilerplates e arquivos, nunca conteúdo de credencial.
- Front vivo que muda com estado real, imagem primeiro, print lado a lado com a referência em desktop e mobile, clique provado no servidor com dado gravado e relido, idempotência provada, teste em banco temporário sem sujar dado real. Em 3 segundos o dono sabe o Agora, o fogo e onde está o sim dele, senão a tela reprovou.

### Plataforma de comunidade, movimentos e critério visual que reprova
Fontes vivas: `~/workspace/vyroh/DECISOES-THOMAS.md`, `~/workspace/vyroh/app/CRITERIO-QUALIDADE-VISUAL.md` e auditorias visuais da pasta do app. Estado honesto: construída localmente, não publicada, pagamento simulado e login demo, auditorias visuais reprovaram como pronta e parcial foi recusado pelo dono.
- Plataforma inteira do jeito decidido, sem portão inventado de teste, MVP ou diagnóstico que o dono não decidiu. Front, back e full stack no código que já vai ser usado, nada meia boca nem protótipo cru vendido como pronto.
- Usuários criam movimentos próprios dentro da plataforma, cada movimento com identidade própria dentro do mesmo design system. Cor oficial é decisão registrada, cor morta pelo dono não volta como oficial, movimento de usuário pode ter identidade própria sem virar cor da plataforma.
- Critério visual com poder de reprovar: imagem de referência antes do código, screenshot lado a lado, experiência por papel sem dashboard único, uma ação principal por tela, vida visual com pessoa, prova, etapa e ajuda, zero card genérico repetido, zero emoji como ícone, zero etiqueta técnica para usuário comum, zero número pobre de exemplo como herói, mobile sem quebra, back e permissão intactos, testes passando e auditor diferente.
- Volta de correção com teto e furos nomeados pelo auditor, buscando matriz zerada de auditor diferente de quem corrigiu. Não zerou no teto, para e relata sim, parcial e não com evidência e decisão do dono.

### Permuta executada em lote aprovado, com contorno de canal
Atualização da peça de operador residente de 12/12/2026, fonte em `~/workspace/research_notes/ap-top-operador-residente/lista-pronta-2026-12-17.md`:
- Lista mestra congelada e auditada antes de abordar, alvo por alvo com fato confirmado, estimativa rotulada e não verificado separados. Calendário não prova vacância, estimativa de terceiro não prova unidade, decisor nem abertura para permuta.
- Correção de ICP no meio entra na hora e reclassifica a fila inteira antes do próximo toque. Categoria que o dono recusou sai do alvo, mesmo com score alto.
- Lote aprovado cobre só aquele lote, canal e texto. Canal bloqueado ou sem contato provado vira contorno preparado para aprovação, outro canal público do mesmo alvo, sem inventar número nem identidade. Bloqueio de cada alvo registrado com motivo, dono e próximo passo, e réplica só depois do dono ver a resposta exata.
- Abordagem registrada com canal, horário e leitura quando houver, e silêncio relatado como silêncio, nunca como interesse.

### Tráfego pago pausado por medição insuficiente
Peça de governança nascida da auditoria ao vivo de 17/12/2026:
- Auditoria de conta lê custo, cliques e conversão registrada no período, e separa conversão registrada de contato provado. Conversão sem provar conversa ou ligação não prova venda nem lead.
- Com medição insuficiente, a decisão pronta para o dono é pausar, com confirmação da plataforma registrada, e religar só depois de corrigir anúncio, página e medição. Conta parada com motivo é melhor que verba queimando sem sinal qualificado.
- Pausa aprovada, campanhas pausadas nomeadas e condição de religar escrita na mesma decisão, para ninguém religar por esquecimento.

### Específico de negócio, fora do molde, só exemplo
- Gestores de tráfego e de cliente da Nyroh, clientes, nichos, ponte pareada, senha temporária a trocar, contatos sem telefone confirmado e wake pausado. O que entrou no molde foi cérebro por função, operação viva supervisionada, recuperação, nervo e escala honesta, não os casos nem os acessos.
- Vyroh, nome, domínio registrado, design claro com verde sinal, movimentos e auditorias do app local. O que entrou foi plataforma inteira sem portão inventado, movimento de usuário e critério visual que reprova, não a marca nem as telas.
- Painel da Vida de Thomas, caixinhas, cofre e pegadas visuais em escolha. O que entrou foi painel do dono como máquina principal, só fato decidido e agente operável por camada, não o conteúdo pessoal.
- Negócio do Kael, meta diária, Mesa de Editais e Resgate de App como rotas apresentadas sem aprovação para publicar ou enviar, gateway não confirmado. O que entrou foi portfólio de dois testes por semana e piloto concierge com comparativo de rotas, não a rota nem os preços.
- Pesquisa de produtos de 17/12/2026, ideias, vídeos, nichos, entregáveis e fontes coletadas. O que entrou foi trava de cobertura e córtex de pesquisa separado, não as ideias nem os preços sugeridos.
- BM bloqueada, disparo tentado e canais propostos sem aprovação para montar. O que entrou foi regra do contorno e aquisição sem canal único, não a proposta de canais.
- Permuta de moradia em BH, alvos, operadores abordados e bloqueios por alvo. O que entrou foi lote aprovado com contorno de canal e reclassificação de ICP, não os alvos.
- Alpha Solar, conta, custo, cliques e campanhas pausadas. O que entrou foi pausa por medição insuficiente com condição de religar, não a conta.

## Reorganização de 18/12/2026, fim do dia

Inventário do dia: Guardião de Qualidade Máxima criado como skill permanente, regra nunca aceitar parcial, agente arquiteto que domina o esqueleto e cria especialistas, autocriação governada em todos os agentes, agente gestor de tráfego construído localmente e ainda em voltas internas, arquitetura em casas com núcleo comum leve, Guardião da Base Boa para zip que o dono sobe, documentação completa de sistema em 55 arquivos na pasta conferida nesta reorganização, esteira diária de fechamento do córtex rodada com dados reais e ainda parcial, benchmark em camadas navegáveis com asset visual por nó, e onboarding guiado de acessos do cliente criado localmente à noite. Abaixo só o que vira peça reaproveitável do molde. O específico de cada negócio fica fora, citado só como exemplo no fim desta seção.

### Guardião de Qualidade Máxima e nunca parcial
Fontes vivas: `~/workspace/guardiao-qualidade-maxima/` com README, checklist, matriz, modelos, testes e `guardiao.py`, e skill em `~/workspace/custom-skills/guardiao-qualidade-maxima/SKILL.md`. Estado honesto: blindagem forte e ainda não gate absoluto em toda entrega.
- Toda entrega passa por referência ou imagem primeiro, lista mestra congelada, critério de desejo e experiência, prova no lugar real, print aberto comparado com a referência e auditor diferente com olho de dono clicando e tentando entender sem explicação.
- Parcial nunca vira pronto e nunca é entrega aceita. Parcial é estado temporário de trabalho, com furo aberto, dono interno e próximo passo nomeado, até dar 100% interno com contorno, volta interna, auditor diferente e prova no lugar real. Decisão externa com dono é o único item que pode restar fora do 100% interno, nomeado sem disfarce. Furo interno disfarçado de decisão externa reprova.
- Impossível vira contorno provado com alternativa pronta. O dono só recebe decisão pronta ou bloqueio real com contorno.
- Reprova na hora: imagem quebrada, nome de arquivo vazando na tela, emaranhado, camada não navegável, anúncio ou prova só em resumo quando o pedido era visual destrinchado, experiência confusa, local apresentado como deploy, preview como produção, fixture como conta real e parcial disfarçado de pronto.
- Contagem, importação, teste local e auditor de lista não aprovam sozinhos. Prova de qualidade é experiência real conferida, não inventário.

### Agente arquiteto e autocriação governada
Fonte viva: `~/workspace/agente-arquiteto/` com cérebro, lista mestra, `arquiteto.py`, exemplos, testes, auditoria e pasta de autocriação. Estado honesto: provado localmente gerando exemplo, nenhuma frente auditada pronta como completo só por isso.
- Um agente arquiteto domina o esqueleto mãe e cria agentes especializados, cada um com peças próprias da função e peças compartilhadas da blindagem. Empresa nova não monta time do zero, pede ao arquiteto os papéis que o modelo dela exige.
- Autocriação em todos os agentes, esqueletos e casas: se reconstruir, aprender com erro, transformar julgamento repetido em script barato, testar, auditar por agente diferente e promover só com prova. Script novo só promove reprovando caso ruim, aprovando caso bom e com auditor diferente do construtor. Reprovação depois de promovido revoga e acorda com prova relida.
- Wake só no importante, script vigia o repetido. Auditoria sem gastar muitos wakes: script barato primeiro, agente só no grave, novo ou experiência de dono, em lote e silêncio sem novidade.
- Governo que não muda: o cérebro sugere, as regras decidem, as travas executam, a memória registra e o dono aprova o que muda o mundo, gastar, enviar fora de padrão, apagar, fechar e mexer em conta real.

### Arquitetura em casas com núcleo comum leve
Fonte viva: `~/workspace/nyroh-casas/` com relatório de 18/12/2026 e esqueletos locais. Estado honesto: casas locais preparadas, nenhum repositório remoto criado ou subido, próximo passo externo com dono nomeado.
- Não colocar tudo num sistema gigante no começo. Guarda-chuva por cima, cada agente com front próprio, URL própria e banco próprio, ligado por núcleo comum leve de cliente, empresa, marca, usuário, permissão, contrato, plano, evento, aprovação, log de decisão e link entre agentes.
- Cada agente atualiza o próprio front para o dono abrir a URL e ver o que ele faz, gasta, pausa, escala, aprende e espera aprovação. Área do cliente simples depois, mostrando resultado, relatório, próximo passo, aprovação e conversa.
- Sistema gigante só quando a operação provada pedir. Casa nova nasce de esqueleto com README, guardião, documento de banco e controle de versão, declarando que esqueleto não é agente vivo completo.
- Subida com trava: repositório privado, branch de atualização, diff, preview antes de produção, guardião, testes, print antes e depois, auditor diferente e produção só com sim específico. Asset binário nunca se omite para caber em rota de subida, porque omitir quebra a base.

### Guardião da Base Boa, zip do dono é base sagrada
Fonte viva: `~/workspace/vektor-guardiao-base-boa/` com regra, lista mestra, manifesto com hash, `guardiao.py`, comparador rápido de zip, processo automático e testes. Reaproveitável em qualquer sistema que o dono entrega pronto e pede melhoria.
- Zip que o dono sobe é base sagrada, nunca mexer nele. Melhoria só em cópia nova e dali para cima, com diff, regressão, print antes e depois, auditor diferente e rollback.
- Manifesto da base com hash geral, hash por arquivo, contagens, rotas e schema. Comparador rápido por diretório central do zip, caminho, tamanho e CRC, sem extrair, para veredito quase instantâneo antes da comparação completa.
- Candidato igual, aditivo e ruim testados, aprovação nominal registrada. Veredito sim segue para auditoria final, parcial não conta como pronto, não reprova e para.
- Pacote sobre pacote atualiza pelo mesmo identificador, sem soma inteligente por camada que ninguém provou. Deploy atual fica intacto, candidato em preview, promoção só com QA clicável e sim específico.

### Documentação completa antes de construir e tela nasce profunda
Fonte de exemplo: `~/workspace/nyroh-sistema-documentacao/`, 55 arquivos conferidos nesta reorganização, mais zip de entrega. O método entra no molde, o conteúdo do negócio não.
- Documentação chamada completa inclui visão, oferta, fluxo macro, usuários e permissões, agentes, telas, dados, integrações, qualidade, segurança e jurídico, operação, financeiro, roadmap, arquitetura e stack, especificação de código, modelo de dados físico, API completa, um arquivo por tela com aceite e estados, contratos de agentes, runbooks e dependências com tetos. Sem arquitetura, stack e especificação, não se chama completa.
- Mensagem, script, preço e variáveis são dados editáveis dentro do sistema, não fixos no código. Oferta muda sem programador.
- Imagem de tela reprovada como rascunho não autoriza front. Cada etapa nasce profunda e funcional, nunca básica agora e detalhada depois. Login ou admin com dado de exemplo se declara exemplo, sem backend real dito na mesma frase.
- Decisões externas restantes nomeadas com dono: aprovação visual, hospedagem, gateway, nota fiscal, advogado e LGPD, CNPJ e foro, escopo e custo da hora humana.

### Agente de função com bruto completo e trava de segredo
Fonte de exemplo: `~/workspace/gestor-trafego-agente/`, estado honesto em 18/12/2026 de 7 sim, 8 parcial temporário e 0 não, aguardando reauditoria por auditor diferente, nada gasto nem mexido em conta real. O padrão entra no molde, o estado parcial não vira pronto.
- Missão bruto de um agente de função em oito frentes: conta ligada, dado no CRM, fábrica da peça que ele opera, destino rastreado, biblioteca por nicho, teste automático, vigia só no fogo e front do dono. Sem conta, token, material, agenda e dado reais, cada frente fica parcial nomeada, não sim.
- Trava de segredo e identificador pessoal por estrutura, não por palavra solta: valor antes ou depois de papel ou documento, em texto, campo, estrutura aninhada, wake e URL, bloqueia sem persistir em nenhum destino. Objeto comum provado passa, vizinho novo dos dois lados entra no teste.
- Coletor de métrica mapeia conceito e unidade para canônico ou para com erro claro. Dinheiro nunca cai em campo extra silencioso, duplicidade divergente para, e taxa, comissão, reembolso e saque nunca viram receita.
- Registro de código gerado igual ao código real, com contagem medida igual ao arquivo de registro. Fixture grande com falso positivo contado e declarado, nunca escondido. Sonda de auditor fora dos testes do construtor, porque teste de quem codou não prova sozinho.

### Benchmark em camadas navegáveis com asset visual por nó
Aprendizado de 18/12/2026, reaproveitável em qualquer mapa, funil ou benchmark do molde:
- Conteúdo visual real dentro de cada nó: site renderizado na capa, logo, fotos, vídeos, criativos e anúncios destrinchados, nunca só resumo, contagem ou nome de arquivo.
- Camadas navegáveis de verdade: subfunil fractal, empresa, marca e produto em camadas que o dono clica e entende sem explicação. Camada invisível, asset sem capa e emaranhado reprovam, mesmo com importação completa.
- Benchmark vive dentro do sistema de trabalho em camadas, não solto em pasta ou arquivo pelado. Julgamento do dono de muito ruim e esquisito demais para a frente, sem mandar para o cliente nem para produção sem aprovação dele.

### Onboarding guiado de acessos sem senha
Fonte viva: `~/workspace/gestor-onboarding/` com app local, cérebro, lista mestra, fixtures, testes e scripts. Estado honesto: construído localmente à noite em 18/12/2026, sem uso com cliente real registrado nesta reorganização.
- Link guiado para o cliente passar acesso sem burocracia enorme, sem senha, continuando dono dos ativos. Um passo por vez: empresa e domínio, busca, gerenciador de anúncios, página e rede social, mensageria, conta de anúncio, pixel e tag, revisão e revogação.
- Cada ativo gera pedido oficial registrado com status pendente, recebido, recusado ou revogado. Recebido exige evidência conferida. Senha recusada por desenho, parceiro ou admin operacional como padrão, admin total só exceção com contrato, autorização registrada e plano de devolução.
- Conferência automática pública de site, domínio, pixel, gerenciador de tags, analytics, redes, mensageria, verificação e schema, antes de pedir o que já dá para ver. Fixture valida formato sem fingir conta real.
- Token do operador só em hash, nunca enviado ao cliente, trilha de auditoria com hash encadeado, revogação de pedido e de link. Vigia barato silencioso sem novidade, wake só em recusado ou pendente parado, com dedup.

### Esteira diária de fechamento e memória por conversa
Fonte viva: `~/workspace/armazem-conversas/esteira-diaria/` com script, taxonomia, estado e testes. Estado honesto: construída e rodada com dados reais em 18/12/2026, ainda não completa depois de muitas auditorias.
- Fechamento do dia vira esteira mecânica: documento do dia por conversa, pessoal fora do sistema de trabalho, aprovação automática de fato desligada, evento estrutural sem texto e fila parada sem API declarada como parada.
- Decisão pendente nomeada entre parcial supervisionado com frente desligada ou volta focada nos graves. Execução futura se prova rodando no horário, não se promete.
- Córtex em camadas como modelo: córtex geral, cérebro de cada projeto e extensão por agente, com frescor de verbatim e de fato consolidado separados e fonte em toda resposta sobre o passado.

### Específico de negócio, fora do molde, só exemplo
- Nyroh, oferta de assinatura, nichos, admin, área do sócio e decisões externas da documentação. O que entrou no molde foi casas com núcleo leve, documentação completa e tela nasce profunda, não a oferta nem as telas.
- Vektor e Au!Happy, zips, previews, benchmark da empresa do cliente e julgamento de muito ruim. O que entrou foi Guardião da Base Boa e benchmark em camadas com asset por nó, não o conteúdo nem o cliente.
- Gestor de tráfego, voltas internas, fixture e parciais do dia. O que entrou foi agente de função com bruto completo, trava de segredo por estrutura e registro igual ao código, não o estado parcial.
- Córtex e conversas de Thomas, contagens de mensagens e fatos. O que entrou foi esteira diária de fechamento e córtex em camadas, não o conteúdo pessoal.
- Onboarding da Nyroh, ativos e passos dos canais dela. O que entrou foi acesso guiado sem senha com dono dos ativos e revogação, não os canais.

### Bibliotecario distribuidor de pecas, noite organiza e distribui
Atualizacao de 19/12/2026, aprovada por Thomas. Fonte viva:
`~/workspace/nyroh-ecossistema-agentes/agentes/bibliotecario-distribuidor/`
com front, banco, fila, scripts, cerebro, lista mestra, testes e
prova exemplo. Estado honesto: provado localmente, candidato local
nao e producao, publicar e ligar em casa viva dependem de sim do dono.
- Organizar a noite nao basta. Peca nova ou melhorada do boilerplate
  precisa chegar no agente que precisa, senao vira museu bonito.
- Script barato vigia o boilerplate por secao e hash, classifica
  agente destino, versao, compatibilidade e risco, e fica em
  silencio sem novidade. Distribuicao comum nao acorda agente.
- Bibliotecario e agente com casa propria e dono unico. Julga
  conflito de versao, peca sem destino e risco alto, com wake so
  no importante.
- Arquiteto instala em candidato separado, nunca sobrescreve a casa
  destino no escuro. Guardiao aprova com teste aprovado e evidencia,
  print imagem conferivel, dado gravado e relido e auditor diferente
  do construtor. Peca ruim e barrada sem instalar, faltas nomeadas.
- Promocao e ponteiro de versao no banco do bibliotecario. Versao
  anterior fica guardada, rollback volta o ponteiro e nada se apaga
  para promover. Mesma peca e versao com hash diferente e conflito.
- Risco alto, gastar, enviar externo, apagar, fechar, senha, token
  e conta real, exige sim especifico do dono registrado. Segredo no
  conteudo bloqueia sem persistir.
- Eventos no nucleo: `peca.nova` e `boilerplate.atualizado` entram,
  `peca.distribuida` vai para operacao, `peca.barrada` para o
  auditor, `peca.conflito` acorda o bibliotecario e rollback emite
  distribuida com a versao anterior.

## Reorganização de 19/12/2026, fim do dia

Inventário do dia: ecossistema de agentes em casas próprias provado localmente com teste de carga, bibliotecário distribuidor criado e já registrado na seção anterior ainda em 19/12 e não duplicado aqui, hierarquia oficial de 9 níveis aprovada, candidato de sistema atualizado a partir de zip novo com preview de escrita isolada e produção provada intacta, benchmark máximo enriquecido e fechado internamente como parcial honesto, PDF de oferta refeito por benefício, primeiro post social publicado a partir da versão aprovada anterior, auditoria SEO e GEO de duas empresas com correções só em candidato, documento completo de operação para operadores futuros com versão visual, link e PDF, e skill de status de capacidade com prova. Abaixo só o que vira peça reaproveitável do molde. O específico de cada negócio fica fora, citado só como exemplo no fim desta seção.

### Ecossistema de casas gerado por registro, com carga provada local
Fonte viva: `~/workspace/nyroh-ecossistema-agentes/`, relatório em `RELATORIO-FINAL.md`. Estado honesto: provado localmente, front de cada casa ainda estático de exemplo, regra de domínio confere payload declarado e não conta real, piloto, publicação e conta real seguem decisão externa do dono.
- Arquiteto gera casa a partir de registro único de agentes, sem reinventar peça existente, reutilizada por referência. Cada casa nasce com front fogo primeiro, banco próprio, fila, scripts, cérebro, lista mestra, regra de domínio executável, testes e relatório próprio.
- Falha fechada em toda casa: gastar, enviar externo, apagar e fechar negócio bloqueiam sem sim específico do dono registrado. Autocriação governada e vigia barato silencioso, wake só no fogo, entram em toda casa desde o nascimento, não como remendo depois.
- Prova ponta a ponta com exemplo marcado: fechamento bloqueado sem aprovação e liberado com sim, gasto bloqueado, e cada função atravessando o núcleo comum leve de cliente, empresa, marca, usuário, permissão, contrato, plano, evento, aprovação e log de decisão.
- Carga se prova com número e limite dito na mesma frase: enxurrada de eventos exemplo publicada em lote, repetição inteira deduplicada, consumo em lote limitado, retry com espera e fila morta no teto, backup com hash e rollback com releitura. Carga local exemplo prova fila e núcleo, não prova produção com cliente real, rede e banco hospedado.
- Auditorias cruzadas entre frentes, auditor diferente do construtor de cada casa, furos nomeados com dono e próxima volta dentro do teto. Contagem de testes do ecossistema só vale com processo separado por casa, incluindo domínio.

### Hierarquia oficial de trabalho e dinheiro, carteira por cima e operação nas casas
Fonte viva: `~/workspace/vektor/HIERARQUIA-OFICIAL.md`, aprovada por Thomas em 19/12/2026. Reaproveitável em qualquer empresa do molde que precise enxergar funil, dinheiro e execução sem virar emaranhado:
- Nove níveis fixos: Dono, Empresa, Marca, Produto ou Oferta, Funil mãe, Zona, Nó, Subfunil e Peça. Nicho, cidade e público são etiquetas, não nível novo. Empresa própria, de cliente, concorrente observado ou teste muda só a etiqueta.
- Zonas padrão do funil mãe: Descoberta, Interesse, Conversa, Fechamento, Entrega, Retenção e indicação. Nó é ponto real onde a pessoa passa ou decide, com capa visual real, número grande, dono e próximo passo. Nó complexo abre em subfunil por dentro e joga resumo para o funil mãe.
- Atravessam tudo sem virar nível: Pessoa e o caminho que ela percorreu, Dinheiro com custo e receita por nó rolando para cima, Dono da execução e Cérebro com regra e aprendizado ligados ao nó onde nasceram.
- Regras contra emaranhado: se não move pessoa, dinheiro ou decisão, não é nó, é peça dentro de um nó. Na tela abre um nível por vez, macro limpo e detalhe só no clique. Todo número rola para cima, nó alimenta zona, zona alimenta funil, funil alimenta oferta, oferta alimenta empresa.
- Cliente não mora como empresa solta no mapa. O mapa guarda carteira de clientes por cima e canais de aquisição como funis mãe separados desembocando em conversa e fechamento. A operação viva do cliente fica nas casas dos agentes, ligada à carteira. Mapa enxerga, guarda, liga e comanda, não vira sistema gigante único.
- Cada agente com casa e front próprios dentro de um padrão de design system comum, ajustando a própria casa de forma inteligente conforme a função e o que acontece na operação. Padrão comum não significa tela igual para todos.

### Preview seguro a partir de base nova, escrita isolada e produção provada
Fonte de exemplo: `~/workspace/vektor/atualizacao-2026-12-19/` com `RELATORIO.md` e `RELATORIO-PREVIEW.md`. O método entra no molde, o sistema e os links não:
- Fontes congeladas antes de mexer: base nova intocada com hash conferido no início e no fim, base anterior e adaptador mais recente confirmado por data e conteúdo, comparações registradas em arquivo.
- Merge de três vias com ancestral quando o script automático para nos apagados, como manda o guardião. Conflito se resolve à mão e se registra um a um. Se a base nova afrouxa autenticação, o candidato mantém o modelo estrito provado e a divergência vira decisão nomeada do dono, nunca presumida. Escrita nunca passa só por origem declarada pelo cliente, que fora do navegador se forja.
- Ação de IA que grava nasce em modo só prévia por padrão e só aplica com aprovação explícita das operações. Sem chave, erro claro nomeando a chave que falta, nunca resultado inventado nem gasto sem sim.
- Preview só com sim específico sobre o candidato exato, com escrita isolada por prefixo ou ambiente próprio e leitura semeada do estado real quando isso é o que se quer provar. Produção provada intacta com registro antes e depois do mesmo deployment, conferido por auditor independente.
- Transporte de preview não é candidato byte a byte e se diz assim: o que entrou, o que ficou fora e por quê, desvios só no pacote de transporte com motivo provado em volta dentro do teto, candidato intocado.
- QA no preview real separa o que foi provado por rota e releitura do que falta clique visual logado. Sem print da tela logada, item fica parcial nomeado e o clique do dono é o que fecha, sem vender preview como produção.

### Benchmark máximo com contagem honesta e escopo sem invasão
Aprendizado de 19/12/2026 no fechamento interno de benchmark, reaproveitável em qualquer coleta e espionagem do molde:
- Coletado, baixado, individualizado e aberto em detalhe são quatro contagens diferentes e se relatam separadas, por empresa, nunca somadas num número que parece ser de uma só. Amostra do topo por impressões não é grade inteira e se chama amostra.
- Capa só entra provada. Nó sem capa provada fica sem capa de forma honesta, arte ambígua não vira capa. Contagem reconciliada peça a peça, com filtro de empresa aplicado item a item quando a coleta mistura concorrentes.
- Escopo sem invasão definido pelo dono antes de coletar: o que fica fora por ser invasivo sai do pacote mesmo que seja fácil de pegar, e o resto, oferta, site, anúncio um a um, conteúdo, funil e oportunidade, se enriquece ao máximo.
- Autorização de ferramenta logada vale só para o escopo exato autorizado, só leitura, e não se transfere para outra operação. Coleta que depende do aparelho do dono fica pendente nomeada quando ele fecha o aparelho, sem fingir que rodou.
- Fechamento interno parcial se relata como parcial, com matriz de auditor diferente e lacunas nomeadas com dono, mesmo depois de enriquecer muito. Volume de material não zera parcial, e nada vai para o cliente antes da experiência limpa provada no destino que ele abre.

### PDF de oferta por benefício, capa que se entende em segundos
Método fechado por Thomas em 19/12/2026, reaproveitável em qualquer material de venda do molde:
- Capa já mostra de cara o preço e, com símbolos, tudo que tem dentro, para a pessoa entender rápido antes de ler qualquer explicação. Depois explica por que as peças juntas fazem funcionar, e só então onboarding e processo.
- Linguagem simples primeiro: benefício grande dizendo o que aquilo faz para o cliente, termo técnico pequeno embaixo. Cliente pergunta o que isso faz, então o material responde antes de ele perguntar.
- Sem narrativa dramática e sem vender a tecnologia como argumento. Vende sistema, processo e operação, o que o cliente recebe e por que é bom para a empresa dele.
- Fecho com um clique só para o canal de conversa do dono, com mensagem pré-preenchida sobre a oferta, conferido clicável no arquivo final. Rede social no fecho só se o dono pedir naquele material.
- Justificativa de preço baixo com qualidade alta se trabalha como peça própria, processo padronizado, molde por nicho e sistema conectado tirando desperdício. Em 19/12 isso ficou como direção pedida, sem texto final aprovado, então entra o método e não uma frase pronta.
- Material pronto sem aprovação final do dono se relata assim, sem enviar a cliente e sem presumir aprovação pela entrega.

### Conteúdo social com benchmark visual real e versão aprovada preservada
Aprendizado de 19/12/2026 na produção e publicação do primeiro post, reaproveitável em qualquer empresa do molde:
- Benchmark de conteúdo antes de criar, com imagens reais dos posts de referência, capa e slides seguintes de cada exemplo. Reconstrução visual do padrão não é benchmark visual e reprova, porque o dono precisa ver o visual de verdade para julgar.
- Logo e design system reais conferidos na fonte oficial da marca, com cores medidas. Cor clara de mescla entra pontual para não ficar tudo num fundo só, sem virar nova identidade dominante e sem trocar o design system.
- Copy aprovada se preserva literal. Mudar só o elemento nomeado pelo dono, design, por exemplo, sem piorar a copy no caminho. Versão nova com copy piorada, logo fora ou design mais pobre reprova mesmo se a intenção era melhorar.
- Foto do dono só entra quando ele pede para aquela peça. Capa fala direto com o público certo para ele reconhecer que é para ele, e conceito nomeado se explica antes de puxar para o contexto da oferta.
- Quando a versão nova piora, restaura e publica a versão aprovada anterior em vez de insistir na pior. Publicação só com aprovação da versão exata, conferida pública depois de postar.

### Entrega que abre, baixa e compartilha do lado do dono
Regra reforçada em 19/12/2026 depois de documento visual que o dono não conseguiu baixar nem compartilhar:
- Entregável só é pronto quando abre, baixa e compartilha do lado de quem recebe. Link público conferido abrindo sem login e arquivo baixável acompanhando a versão visual, sem enviar a ninguém sem aprovação.
- Documento de operação para quem vai assumir uma frente nasce em duas camadas: mapa visual curto de cards para entender o todo e documento completo em seções abaixo para operar sem depender de quem construiu. Publicar link segue decisão do dono.

### Auditoria SEO e GEO com entidade consistente e correção só em candidato
Fonte de exemplo: `~/workspace/auditoria-seo-geo-alpha-dominio-2026-12-19/RELATORIO.md` e relatórios de correção dos candidatos. O método entra no molde, as empresas não:
- Diagnóstico separa base que pode aparecer em cauda longa de invisibilidade por bloqueio técnico de indexação, com evidência de código e busca pública, sem promessa de dominar busca cabeça nem de citação em IA.
- Entidade consistente em todo lugar: nome, endereço, telefone, horário, site, categoria do perfil e serviços um a um iguais no site, no perfil e no schema. Categoria errada no perfil faz mapa e IA entenderem o negócio errado.
- Arquitetura por intenção: página mãe por serviço, área só com prova local real, FAQ e schema honestos, resposta direta e tabela comparável para ser citável. Lista de cidade solta e página clone de área viram sinal fraco.
- Mídia de outra empresa vazando no site, inclusive nome de arquivo, reprova. Cada empresa com fotos próprias confirmadas, e dado que falta, preço, garantia, prazo, pagamento e contato, fica como lacuna com dono antes de indexar.
- Correção interna só em candidato, produção intocada, bloqueio de indexação mantido até sim de produção e indexação. Medição depois: prompts de descoberta, problema, comparação, preço, urgência e confiança, executados mais de uma vez, com taxa de menção, recomendação, citação e precisão.

### Status de capacidade com prova por peça
Skill criada em 19/12/2026 em `~/workspace/custom-skills/capability_status_proof/SKILL.md`, formalizando o estado honesto que o molde já exigia:
- Toda peça se coloca numa escada antes de ser descrita: desenhada, escrita, testada localmente, conectada à conta ou dado real, provada em uso real. A afirmação carrega o degrau na própria frase.
- Peças só conversam entre si depois que um evento real atravessou e o lado que recebe foi relido. Pasta compartilhada, schema comum e exemplo local provam desenho, não conversa.
- Conjunto completo só depois de censo do conjunto inteiro, total achado, total aberto ou construído e total faltando, reconciliado com o que o dono sabe que fez ou pediu.
- Trabalho rodando só se afirma com prova que o dono abre e vê, página mudando, arquivo crescendo, log fresco ou resultado chegando. Pedido aceito não é prova de início, e superfície parada que o dono está olhando se acredita e se investiga antes de tranquilizar.
- Parada, bloqueio ou parcial aparece na mesma mensagem em que se descobre, com sim, parcial e não, evidência, decisão do dono e contorno preparado. Frente pausada pelo dono sai do relatório e da sugestão até ele retomar.

### Desenho de aquisição, propostas de 19/12 ainda sem execução aprovada
Ideias levantadas por Thomas em 19/12/2026, registradas como desenho a testar, nenhuma aprovada para montar nas mensagens do dia:
- Ponto de venda parceiro físico com QR levando a página de venda e depois à conversa, comissão ao estabelecimento por cliente fechado. Cenário de muitos pontos se trata como cenário, não como plano fechado.
- Resposta direta terminando em agendamento, com marcação de horário de call já no final da própria página de venda.
- Afiliado com ticket do primeiro mês e recorrência menor nos meses seguintes enquanto o cliente ficar, com alerta de caixa registrado: primeiro mês no zero para a empresa pede versão mais segura antes de fechar o modelo.
- Lista de canais de aquisição se monta completa para enxergar o mapa, disparo segmentado, anúncio para página e call, busca paga e orgânica, social, vídeo curto, ponto físico, parceria, indicação, afiliado, prospecção direta, reativação de base própria, evento, captura com material e conversa, retargeting e diretório local. Listar canal não aprova montar todos, cada canal entra com teste, teto e métrica próprios.

### Específico de negócio, fora do molde, só exemplo
- Nyroh, oferta de assinatura, PDF, primeiro post, escala e metas ditas no dia. O que entrou no molde foi PDF por benefício, conteúdo com benchmark visual real e desenho de aquisição como proposta, não preço, meta nem post.
- Benchmark da empresa cliente do dia, contagens, nós e lacunas. O que entrou foi contagem honesta, capa só provada e escopo sem invasão, não o conteúdo nem o cliente.
- Sistema de funil, zip, preview e hierarquia aplicada nele. O que entrou foi hierarquia de 9 níveis, carteira por cima e preview com escrita isolada, não telas nem links.
- Empresas de película auditadas, candidatos e lacunas de confirmação. O que entrou foi auditoria SEO e GEO com entidade consistente, não os casos.
- Documento para os operadores futuros da operação. O que entrou foi entrega que abre, baixa e compartilha e documento em duas camadas, não o conteúdo.
- Ecossistema de agentes da Nyroh e bibliotecário distribuidor. O que entrou foi casa gerada por registro, carga provada local e distribuição de peça já registrada, não os agentes nem o estado parcial.

## Reorganização de 20/12/2026, fim do dia

Inventário do dia: regra só termina 100% criada, verdade e clareza cobradas com fala bem falada, áudio para baixar e encaminhar virando arquivo baixável com skill própria, camada local nível mercado implementada no ecossistema de agentes com auditor diferente ainda reprovando parcial, formato de pacote de ecossistema conferido na fonte mais recente depois de resposta errada corrigida pelo dono, escopo de benchmark estreitado para terminar o objeto principal, desenho de operação pós entrada com papéis, crise, cobrança e reserva aprovados, backlog da operação jogado para organizar a ordem, VSL com filtro de perfil explorada com imagem primeiro e posicionamento sem expor a oferta, e contorno de conta de anúncio criada pelo dono do ativo no perfil dele. Abaixo só o que vira peça reaproveitável do molde. O específico de cada negócio fica fora, citado só como exemplo no fim desta seção.

### Só termina 100%, parcial é estado de trabalho, nunca entrega
Regra criada em 20/12/2026, vale para toda missão de qualquer empresa do molde:
- Missão só fecha quando a matriz zerar parcial e não, com prova no lugar real e auditor diferente de quem construiu. Enquanto houver parcial, continua volta interna, contorno e coleta, sem entregar parcial como resultado final e sem ficar relatando parcial como se fosse entrega.
- Bloqueio não encerra a missão. Registra, contorna por outra frente e continua nas frentes que andam. Item travado nunca trava a operação inteira.
- Só para e chama o dono em bloqueio externo real, decisão dele, gasto, envio para fora, apagar, fechar negócio ou dado pessoal. Nesses casos nomeia o item, o dono da decisão e o contorno já preparado, pronto para sim ou não.
- Decisão externa com dono nomeado é o único item que pode restar fora do 100% interno, dito sem disfarce. Todo o resto é trabalho ainda aberto, com dono interno e próximo passo.

### Verdade, clareza e fala bem falada
Cobrança de 20/12/2026 depois de fala confusa e embolada. Peça de comunicação do molde:
- Sinceridade acima de enrolação. Quando não der para fazer, dizer direto que não dá, o que falta e qual é o contorno. Nunca mentir, enrolar ou fingir processo, agente, pesquisa ou QA que não rodou.
- Fala bem falada, com pontos e gramática, frase curta e um escopo por vez. Completo não é despejar opção, é responder o que foi perguntado, organizado, um item embaixo do outro, sem economizar palavra e sem resumão.
- Antes de negar uma capacidade do próprio sistema, inspecionar a fonte mais recente que o dono nomeou e todas as rotas dela, não só a óbvia. Resposta errada sobre o que o sistema já faz custa mais confiança que a lacuna real. No exemplo do dia, a importação de empresa, marca e produto já existia numa aba específica e a primeira resposta disse que não.

### Entrega que o dono consegue baixar, guardar e encaminhar
Correção de 20/12/2026, com skill criada em `~/workspace/custom-skills/downloadable_audio_handover/SKILL.md`:
- Áudio que o dono precisa baixar ou encaminhar vai como arquivo baixável, como zip, nunca só como áudio normal de conversa, que ele não consegue baixar nem encaminhar. A correção nasceu depois do mesmo erro repetido duas vezes no dia.
- Vale para todo entregável do molde: pronto é o que abre, baixa, guarda e compartilha do lado de quem recebe, conferido desse lado antes de dizer pronto. Link bonito que não baixa e arquivo que não encaminha são parcial, não entrega.
- Erro repetido depois de correção vira skill ou trava escrita na mesma hora, não só pedido de desculpa. A skill nova amenda a peça base e passa a valer para as próximas entregas daquele tipo.

### Esqueleto nível mercado em camada local, com dry-run e prova adversarial
Fonte viva: `~/workspace/nyroh-ecossistema-agentes/nivel-mercado/`, implementada em 20/12/2026 a pedido do dono, com auditor diferente fechando parcial e grave aberto. O desenho entra no molde, o estado parcial se declara parcial:
- Camadas que um esqueleto de agente nível mercado precisa ter antes de ligar em cliente real: observabilidade, fila idempotente, recuperação de falha, segurança, avaliação, controle de custo, memória, teste de caos, adaptadores oficiais em dry-run, front de exemplo e autocriação governada.
- Adaptador oficial nasce em dry-run: monta a chamada real, mostra o que faria e não executa nada em conta real sem sim específico. Nada gasto, enviado, publicado ou ligado a cliente real se relata como exatamente isso, sem inflar.
- Autocriação só promove peça com sandbox provado por sonda adversarial do auditor, não pela palavra de quem construiu. No exemplo do dia o auditor furou o sandbox em sonda e o item ficou grave aberto, mesmo com a camada inteira implementada e testada localmente. Teste de quem codou não fecha segurança.
- Esqueleto, inteligência e dado de cliente são escopos separados. Comparar ou construir esqueleto não mistura dado real, API final nem integração que o dono excluiu daquela rodada.

### Pacote de ecossistema importável, formato conferido na fonte
Aprendizado de 20/12/2026 com o sistema de mapa de funis do dono. Reaproveitável em qualquer molde que importa e exporta estrutura:
- Pacote que cria empresa, marca e produto num sistema precisa trazer o arquivo de manifesto no formato exato que a tela de sincronização espera, com as coleções nomeadas do jeito que o sistema lê. Zip cheio de arquivo sem o manifesto certo não importa nada, e isso se confere antes de gerar, não depois.
- Importação só se diz provada depois de clicar na prévia e na aplicação e reler o que entrou. Gerar o pacote é metade do caminho, a outra metade é a prova dentro do sistema de destino.
- Repositório oficial único por sistema, nomeado e registrado, com cópia antiga pública marcada como antiga e fora de desenvolvimento paralelo. Dois repositórios vivos do mesmo sistema viram divergência silenciosa.
- Coleta de benchmark com escopo estreitado pelo dono: o objeto principal se termina 100%, concorrente não precisa ter absolutamente tudo baixado. Limite de plataforma, como erro 429, se registra como lacuna com contagem por tipo, texto coletado separado de criativo coletado, grade separada de post solto, nunca um número único que esconde o buraco.

### Operação pós entrada, papéis, crise e dinheiro protegido
Desenho aprovado em 20/12/2026 para a operação de assinatura do dono. O modelo de papéis entra no molde, nomes e percentuais ficam fora:
- Venda e fechamento ficam com o dono da empresa enquanto ele é o closer. Depois do fechamento, ele delega a operação pós entrada para operadores nomeados, resultado, manutenção do cliente e agentes dessa operação. Preparar os operadores começa antes dos primeiros clientes chegarem, não depois.
- Crise e cancelamento têm escada fixa: primeiro a IA tenta resolver dentro do padrão, depois os operadores humanos, só depois o dono. O dono não é suporte de primeira linha da própria empresa.
- Onboarding com IA e acompanhamento humano nomeado, cobrança automática, reserva de caixa, imposto, nota, jurídico e plano para canal caído entram no desenho desde o começo, aprovados como peças da operação, não como improviso quando o primeiro problema aparecer.
- Remuneração de operador e de canal se explora com cenários antes de fechar, percentual sobre primeira mensalidade separado de percentual sobre recorrência, e risco de quem traz o cliente dito em voz alta. Cenário explorado não é acordo fechado, e nada se promete a ninguém antes do dono fechar o número.
- Backlog da operação se organiza em ordem de prioridade com o dono jogando tudo de uma vez e a organização devolvendo sequência, dono e critério por item. Estratégia do dia se aprova de manhã, rotina e KPI acompanham a operação, e meta de automação alta no médio prazo é desenho, não promessa de dispensa de humano hoje.

### VSL com filtro de perfil e posicionamento sem expor a oferta
Explorado em 20/12/2026, sem aprovação para construir a página nem decisão de canal. Entra como desenho de aquisição a testar:
- Página de vídeo de venda começa com filtro de perfil, quem faz tudo sozinho e quem já delega e está insatisfeito são dores diferentes, com hook e lead diferentes para cada um. Se os dois perfis não couberem numa narrativa só, duas VSLs por nicho valem mais que uma genérica.
- A VSL termina em agendamento de call, não em botão solto. Narrativa forte por nicho, prova e próximo passo com hora marcada fecham a página.
- Imagem da página primeiro, mostrada ao dono, e imagem não é aprovação para construir. Construir só depois do sim dele sobre a imagem.
- Posicionamento público não precisa expor a oferta inteira com preço e tudo dentro, para não facilitar concorrente. Movimento que puxa as pessoas pela jornada e pelo problema, oferta completa só na conversa de venda. Canal de escala, anúncio em rede social ou vídeo com a própria VSL, se decide com teste, teto e métrica, e valor de custo de aquisição citado em conversa é estimativa, não medição.

### Conta de anúncio nasce no dono do ativo
Contorno usado em 20/12/2026 depois de restrição no computador do operador:
- Conta de anúncio se cria dentro da estrutura da cliente e o cartão se configura no perfil dela, pelo link oficial entregue a ela. Operador não cria conta no nome alheio nem toca em cartão de cliente.
- Link entregue ao dono da empresa não prova envio à cliente, conta criada, cartão configurado, gasto nem ativação. Cada estado se relata só até onde há prova, e o resto fica como pendência com dono.
- Restrição de acesso no lado do operador vira contorno na mesma hora, rota oficial pelo dono do ativo, em vez de só relato de bloqueio.

### Específico de negócio, fora do molde, só exemplo
- Nyroh, assinatura, escala, metas, backlog, VSL, imagem da página e posicionamento do dia. O que entrou no molde foi operação pós entrada, escada de crise, VSL com filtro e posicionamento sem expor a oferta, não preço, meta nem página.
- Ecossistema de agentes e camada nível mercado, contagens de teste e grave de sandbox. O que entrou foi esqueleto em camadas com dry-run e prova adversarial, não o estado parcial.
- Sistema de mapa de funis, repositórios, zips e formato de manifesto. O que entrou foi pacote importável conferido na fonte e repositório oficial único, não telas nem links.
- Benchmark da empresa cliente do dia, contagens, lacunas e limites de coleta. O que entrou foi escopo estreitado com objeto principal 100% e lacuna contada por tipo, não o conteúdo.
- Cliente de película, conta de anúncio e cartão dela. O que entrou foi conta nasce no dono do ativo, não o caso.
- Moradia, quartos e apartamentos do dia, córtex, esteira e painel. O que entrou foi entrega baixável e verdade com clareza, não anúncios nem estado do painel.
