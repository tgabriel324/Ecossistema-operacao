# 26. Teste de aceitação final

## 1. Regra de aceite

1. Aceitação final é matriz testável, e não opinião. Cada item precisa de teste clicável na tela quando houver tela, prova no servidor, dado gravado e relido quando houver dado, evidência guardada e auditor diferente de quem construiu.
2. Parcial nunca conta como pronto. Item parcial fica aberto com dono, falta provada e decisão necessária.
3. Só fecha como completo quando a matriz zerar não e parcial, restando apenas decisão externa marcada com dono, como gateway aguardando aprovação de terceiro ou contrato aguardando advogado, sem transformar espera em pronto.
4. Grave primeiro: segurança, isolamento, dinheiro, dado pessoal, envio externo, promessa proibida e fluxo do cliente vêm antes de detalhe visual menor.
5. Teste em ambiente controlado usa dado de teste identificado como teste. Dado mocado nunca aparece como cliente real, resultado real ou prova de venda.
6. Cada teste registra: identificador, data, hora, ambiente, versão do sistema, versão das variáveis, executor, auditor, passos, resultado esperado, resultado obtido, evidência e defeito aberto quando houver.
7. Evidência aceita: print aberto comparado com a fonte, gravação curta do fluxo, registro do servidor, consulta relida, log de auditoria, comprovante de pagamento de teste, e-mail ou mensagem de teste recebida e relatório exportado conferido.
8. Evidência recusada: dizer que testou sem mostrar, print de imagem de referência como se fosse tela construída, número sem fonte, log editado, teste só no front sem prova no servidor e aprovação de quem construiu.

## 2. Preparação do ambiente de aceite

1. Congelar lista mestra, versão do sistema, variáveis vigentes e massa de teste.
2. Criar usuários de teste por papel: Thomas, operação, Vitor no disparo, produção, tráfego, suporte, financeiro, cliente A, cliente B, lead de teste e usuário sem permissão.
3. Criar cliente A e cliente B com dados parecidos, para provar isolamento. Nome, telefone, conversa, arquivo e relatório dos dois não podem se misturar.
4. Preparar canal de teste, caixa de e-mail de teste, número de teste e gateway em modo de teste ou transação controlada aprovada.
5. Definir teto de voltas e tempo antes de começar, conforme arquivo 25. Estourou o teto, para e relata sim, parcial e não.
6. Auditor recebe a matriz antes do teste e pode reprovar item mesmo que a tela pareça certa, se faltar prova no servidor.

## 3. Matriz de segurança e isolamento

| ID | Teste clicável | Prova no servidor, dado gravado e relido | Resultado esperado |
| --- | --- | --- | --- |
| AT-SEG-01 | Entrar como cliente A e tentar abrir cliente B por tela, busca e link direto | Registro de acesso negado e ausência de dado do cliente B na resposta | Acesso negado, sem vazar nome, telefone, arquivo ou relatório |
| AT-SEG-02 | Entrar como operação sem permissão financeira e tentar abrir financeiro | Permissão negada registrada | Tela e servidor negam, e não só escondem botão |
| AT-SEG-03 | Trocar identificador na URL ou na requisição para outro cliente | Resposta de negação e log do tentativa | Nenhum dado alheio retorna |
| AT-SEG-04 | Exportar dados como cliente A | Arquivo gerado conferido e registro de exportação | Só dado do cliente A, sem credencial e sem dado do cliente B |
| AT-SEG-05 | Revogar acesso de usuário de teste e tentar entrar de novo | Sessão invalidada e log de revogação | Acesso cai e ação posterior é negada |
| AT-SEG-06 | Tentar ação sensível sem autenticação forte quando ela for exigida | Registro de bloqueio | Ação não executa |
| AT-SEG-07 | Alterar preço, apagar registro e enviar mensagem fora de padrão com papel sem alçada | Bloqueio e pedido de aprovação registrados | Nada executa sem sim de quem tem alçada |
| AT-SEG-08 | Ler trilha de auditoria de uma ação completa | Quem, quando, de onde, antes e depois relidos | Trilha completa e não editável pela operação |
| AT-SEG-09 | Restaurar backup em ambiente de teste | Dado restaurado conferido por consulta | Restauração funciona e tempo é registrado |
| AT-SEG-10 | Procurar segredo em código, tela, log e exportação | Varredura registrada | Nenhuma senha, chave ou token exposto |
| AT-SEG-11 | Subir arquivo malicioso ou tipo proibido em upload | Arquivo recusado ou isolado, com log | Sistema não executa arquivo e avisa o usuário |
| AT-SEG-12 | Simular incidente de acesso indevido | Registro de incidente, contenção e responsável | Incidente sobe para dono definido sem demora indevida |

## 4. Matriz de financeiro, contrato e cancelamento

| ID | Teste clicável | Prova no servidor, dado gravado e relido | Resultado esperado |
| --- | --- | --- | --- |
| AT-FIN-01 | Fechar assinatura de R$ 1.000 direto, sem downsell antes | Ficha, contrato aceito e cobrança gravados e relidos | Assinatura nasce direta, com escopo e versão corretos |
| AT-FIN-02 | Fechar downsell de R$ 380 único | Cobrança única gravada, sem recorrência criada | Downsell não vira mensalidade nem primeiro mês |
| AT-FIN-03 | Pagar por Pix em teste controlado | Confirmação do meio de pagamento e baixa relidas | Pagamento confirmado abre onboarding uma única vez |
| AT-FIN-04 | Pagar por cartão em teste controlado | Autorização, recorrência quando houver e comprovante relidos | Cartão cobra o valor certo e registra aceite |
| AT-FIN-05 | Gerar boleto em teste controlado | Boleto, vencimento e baixa relidos | Boleto nasce com valor e vencimento da ficha |
| AT-FIN-06 | Repetir webhook ou confirmação de pagamento | Idempotência registrada | Não duplica cobrança, onboarding nem comissão |
| AT-FIN-07 | Simular pagamento recusado e boleto vencido | Status de atraso e aviso registrados | Cliente e operação veem atraso sem cobrança escondida |
| AT-FIN-08 | Aplicar regra de atraso aprovada | Suspensão e retomada registradas | Serviço pausa e volta conforme ficha, sem apagar dado |
| AT-FIN-09 | Cancelar assinatura sem fidelidade | Cancelamento, data final e fim de cobrança relidos | Não cobra ciclo novo e não prende o cliente |
| AT-FIN-10 | Conferir regra cancelou sem devolução na tela e no contrato | Texto vigente comparado com versão revisada | Regra aparece igual ao aprovado, sem promessa extra |
| AT-FIN-11 | Tentar cobrar upsell sem aceite | Bloqueio registrado | Upsell não cobra sem proposta e aceite |
| AT-FIN-12 | Emitir nota ou recibo conforme decisão registrada | Documento e dados do pagador relidos | Documento sai no fluxo aprovado ou item fica bloqueado externo com dono |
| AT-FIN-13 | Estornar ou registrar chargeback em teste | Lançamento reverso e alerta relidos | Financeiro reflete estorno e operação é avisada |
| AT-FIN-14 | Separar mensalidade de verba de mídia no relatório | Lançamentos separados relidos | Verba não infla receita nem some do custo do cliente |
| AT-FIN-15 | Renovar ciclo de cliente ativo e de cliente cancelado | Cobrança só do ativo relida | Cancelado não é cobrado de novo |

## 5. Matriz de variável, versão e decisão

| ID | Teste clicável | Prova no servidor, dado gravado e relido | Resultado esperado |
| --- | --- | --- | --- |
| AT-VAR-01 | Criar rascunho de variável de preço ou script | Rascunho gravado sem virar vigente | Operação continua lendo versão antiga |
| AT-VAR-02 | Aprovar para testar sem alçada | Bloqueio registrado | Teste de preço, promessa ou escopo exige Thomas |
| AT-VAR-03 | Rodar teste controlado de variável | Escopo, prazo, métrica e critério de parar relidos | Teste fica isolado e medido |
| AT-VAR-04 | Aprovar para publicar e publicar versão nova | Versão vigente única e histórico relidos | Tela, agente e script leem a mesma versão |
| AT-VAR-05 | Voltar atrás uma variável | Nova versão de retorno criada | Histórico antigo não é apagado |
| AT-VAR-06 | Mudar variável que afeta cliente já contratado | Contrato antigo preservado e caminho de aceite registrado | Cliente não muda de preço ou escopo sozinho |
| AT-VAR-07 | Tentar editar histórico de variável | Bloqueio registrado | Histórico é imutável pela operação |
| AT-VAR-08 | Criar exceção fora da faixa permitida | Exceção sobe para Thomas com contexto | Nada espera em silêncio e nada executa fora da faixa |
| AT-VAR-09 | Conferir script, proposta e contrato após mudança de variável | Textos gerados comparados com versão vigente | Nenhum canal usa cópia velha |
| AT-VAR-10 | Estourar prazo de decisão | Alerta e escalonamento registrados | Decisão atrasada aparece com dono |

## 6. Matriz de agente, IA e operação supervisionada

| ID | Teste clicável | Prova no servidor, dado gravado e relido | Resultado esperado |
| --- | --- | --- | --- |
| AT-AGT-01 | Agente classifica lead quente, morno, frio e fora de perfil | Classificação, motivo e fonte relidos | Classificação tem motivo e pode ser corrigida por humano |
| AT-AGT-02 | Lead pergunta se está falando com robô ou humano | Resposta registrada na conversa | IA responde com verdade e nunca afirma ser humana |
| AT-AGT-03 | Lead pede preço fora da tabela ou desconto | Transferência para humano registrada | IA não inventa preço nem fecha fora de padrão |
| AT-AGT-04 | Lead reclama, ameaça processo ou pede humano | Escalação imediata registrada | Humano assume com contexto completo |
| AT-AGT-05 | Lead quente chega fora do suporte, sem ser grave | Fila e aviso conforme regra relidos | Quente não some e não vira promessa de 24 horas |
| AT-AGT-06 | Problema grave fora de segunda a sábado, 8h às 18h | Exceção registrada com dono e hora | Caminho grave funciona sem virar suporte integral |
| AT-AGT-07 | Agente tenta enviar fora de padrão aprovado | Bloqueio e pedido de aprovação relidos | Envio não sai sem sim específico |
| AT-AGT-08 | Agente tenta gastar, apagar ou fechar negócio | Bloqueio registrado | Ação sensível exige alçada humana |
| AT-AGT-09 | IA resume conversa para o dono | Resumo comparado com conversa original | Resumo não inventa preço, prazo ou aceite |
| AT-AGT-10 | Dois agentes pegam o mesmo lead | Trava de duplicidade relida | Um dono por lead, sem mensagem duplicada |
| AT-AGT-11 | Agente fica sem resposta ou trava | Alerta, retomada ou transferência registrados | Falha não fica silenciosa |
| AT-AGT-12 | Corrigir classificação errada da IA | Correção, autor e efeito relidos | Correção vale para o fluxo e fica no histórico |

## 7. Matriz de integração e canal

| ID | Teste clicável | Prova no servidor, dado gravado e relido | Resultado esperado |
| --- | --- | --- | --- |
| AT-INT-01 | Importar lista com duplicado, inválido e opt-out | Deduplicação e supressão relidas | Só contato válido e permitido entra na fila |
| AT-INT-02 | Pedir opt-out e reimportar o mesmo contato | Supressão mantida e relida | Contato não volta para abordagem |
| AT-INT-03 | Enviar mensagem aprovada em canal de teste | Envio, entrega e resposta relidos | Mensagem sai no padrão, com remetente identificado |
| AT-INT-04 | Receber resposta e classificar na inbox | Conversa completa relida | Resposta não se perde e ganha dono e prazo |
| AT-INT-05 | Follow-up dentro e fora da janela do canal | Janela e horário conferidos no registro | Fora da janela não sai texto livre indevido |
| AT-INT-06 | Tentar contato depois do horário limite vigente | Bloqueio ou agendamento registrado | Regra de horário é respeitada |
| AT-INT-07 | Simular canal bloqueado ou conta restrita | Alerta, pausa e contorno registrados | Operação para o risco e prepara caminho lícito |
| AT-INT-08 | Enviar relatório por e-mail, WhatsApp e sistema | Entregas registradas nos três canais | Mesmo número nos três lugares |
| AT-INT-09 | Receber evento de conversão de site ou anúncio | Evento gravado e ligado ao lead | Medição prova origem sem inventar venda |
| AT-INT-10 | Falhar integração externa e repetir | Fila, nova tentativa e erro relidos | Falha aparece, não duplica ação e tem dono |
| AT-INT-11 | Conectar conta do cliente por permissão oficial | Permissão, titular e revogação relidos | Sem senha pessoal circulando |
| AT-INT-12 | Desconectar integração no encerramento | Acesso revogado e histórico preservado | Cliente sai sem prender ativo dele |

## 8. Matriz comercial, produção e entrega

| ID | Teste clicável | Prova no servidor, dado gravado e relido | Resultado esperado |
| --- | --- | --- | --- |
| AT-COM-01 | Lead pede proposta e entra na fila prioritária | Fila, dono e prazo relidos | Quem pediu proposta não espera atrás de fila fria |
| AT-COM-02 | Gerar diagnóstico e PDF do cliente de teste | Fontes, logo, foto e versão relidos | Material usa identidade real ou marca ausência provada |
| AT-COM-03 | Gerar site ou página do cliente de teste | Publicação e QA visual registrados | Site não promete resultado e não expõe preço proibido |
| AT-COM-04 | Conferir textos contra promessa proibida | Varredura e revisão humana registradas | Sem primeiro lugar, nota mínima, venda garantida ou citação em IA |
| AT-COM-05 | Pedir avaliação com nota baixa simulada e nota alta simulada | Fluxo neutro relido nos dois casos | Sem review gating, os dois caminhos são tratados sem filtro por nota |
| AT-COM-06 | Aprovar e reprovar peça de social | Aprovação, versão e publicação relidas | Peça reprovada não publica |
| AT-COM-07 | Subir campanha com orçamento e critério de pausa | Conta, verba, página e medição relidos | Campanha não gasta sem alçada e medição |
| AT-COM-08 | Fechar onboarding após pagamento | Tarefas, dono, prazo e acessos relidos | Cliente sabe próximo passo e suporte sabe o escopo |
| AT-COM-09 | Entregar relatório mensal | Números comparados com servidor | Relatório bate com lead, custo, entrega e dinheiro |
| AT-COM-10 | Registrar projeção em proposta ou relatório | Premissa e rótulo de projeção relidos | Projeção não vira garantia |
| AT-COM-11 | Atender suporte segunda a sábado, 8h às 18h | Chamado, resposta e fechamento relidos | Suporte responde no horário combinado |
| AT-COM-12 | Encerrar cliente e exportar dados dele | Exportação, revogação e retenção relidas | Cliente recebe o que é dele e acesso interno cai |

## 9. Matriz LGPD e jurídico operacional

| ID | Teste clicável | Prova no servidor, dado gravado e relido | Resultado esperado |
| --- | --- | --- | --- |
| AT-LGP-01 | Coletar contato com aviso e finalidade | Base legal, texto e prova relidos | Coleta sem base registrada é bloqueada |
| AT-LGP-02 | Registrar consentimento e revogar | Consentimento e revogação relidos | Revogação para o tratamento daquela finalidade |
| AT-LGP-03 | Pedir acesso, correção e eliminação como titular | Pedido, verificação e resposta relidos | Direito é atendido sem vazar dado de terceiro |
| AT-LGP-04 | Conferir registro de subprocessadores | Fornecedor, dado, país e DPA relidos | Nenhum fornecedor real fora do registro |
| AT-LGP-05 | Eliminar dado vencido e conferir backup no ciclo | Eliminação e ciclo de backup relidos | Dado não volta por cópia escondida |
| AT-LGP-06 | Simular incidente de dado pessoal | Contenção, avaliação e comunicação registradas | Incidente sobe e não é escondido |
| AT-LGP-07 | Enviar contrato vigente para cliente de teste | Versão, aceite e ficha relidos | Versão antiga não pode ser enviada como vigente |
| AT-LGP-08 | Conferir aviso de privacidade e cookies | Texto público comparado com fluxo real | Aviso bate com coleta real e recusa funciona |

## 10. Matriz de tela, desempenho e uso real

| ID | Teste clicável | Prova no servidor, dado gravado e relido | Resultado esperado |
| --- | --- | --- | --- |
| AT-TEL-01 | Comparar tela construída com imagem aprovada | Print aberto lado a lado guardado | Experiência igual ou diferença reprovada com dono |
| AT-TEL-02 | Usar fluxo principal no celular | Ação concluída e dado relido | Fluxo essencial funciona sem travar no celular |
| AT-TEL-03 | Abrir tela de decisão de Thomas | Fogo, quente, preço, objeção e sim ou não relidos | Uma ação clara por vez, sem overload |
| AT-TEL-04 | Buscar lead, cliente e conversa | Resultado e permissão relidos | Busca acha rápido e respeita isolamento |
| AT-TEL-05 | Simular erro de rede ou integração fora | Mensagem de erro e estado relidos | Usuário entende o erro e dado não se perde |
| AT-TEL-06 | Carregar lista grande de leads | Tempo e paginação registrados | Tela não trava e não carrega dado de outro cliente |
| AT-TEL-07 | Conferir número grande e leitura rápida das telas principais | Print e revisão de uso registrados | Dono entende estado sem caçar informação |
| AT-TEL-08 | Testar acessibilidade básica de contraste, foco e teclado | Revisão registrada | Fluxo principal é operável sem depender só de cor |

## 11. Severidade e decisão de lançamento

1. Grave: vazamento entre clientes, cobrança errada, cancelamento que continua cobrando, envio para opt-out, promessa proibida, review gating, IA fingindo ser humana, perda de conversa, backup que não restaura e acesso sem permissão. Grave aberto bloqueia lançamento.
2. Alto: quente sem aviso, relatório com número errado, variável com cópia velha, onboarding sem dono, suporte sem fila e integração falhando em silêncio. Alto aberto bloqueia escala e pode bloquear piloto conforme decisão registrada.
3. Médio: erro de tela que não perde dado, texto confuso sem promessa indevida e lentidão contornável. Médio vira pendência com dono e prazo, sem ser chamado de pronto.
4. Baixo: detalhe visual menor sem impacto em dinheiro, dado, envio ou entendimento. Baixo não abre volta nova depois do teto.

Decisão final permitida:

1. Lançar piloto: matriz sem grave e sem alto aberto, parcial zerado nos itens do piloto e decisão externa marcada com dono.
2. Lançar com pendência conhecida: só para médio e baixo, com dono, prazo e risco aceito por Thomas por escrito.
3. Não lançar: qualquer grave aberto, parcial escondido, prova faltando ou promessa externa maior que o testado.

## 12. Relatório de aceite

O relatório final lista cada identificador com sim, parcial ou não, evidência, auditor, defeito, dono e próxima decisão. O resumo mostra total por área, grave aberto, teto consumido, teto restante, decisão externa pendente e recomendação de lançar, corrigir, parar ou pivotar. Sem evidência ligada ao identificador, o item não conta como sim.
