# Dados e banco, modelo

## Entidades
Empresa, lead, contato, conversa, mensagem, classificação, proposta, call, contrato, cliente, configuração, entregável, campanha, conteúdo, avaliação, relatório, pagamento, usuário, papel, agente, tarefa, auditoria, nicho, aprendizado, variável, versão de variável, teste, aprovação, exceção e histórico de mudança.

## Campos que não podem faltar
Fonte do lead, consentimento, telefone validado, nicho, cidade, etapa, dono, prazo, próximo passo, sinal exato, janela de conversa, preço falado, objeção, material enviado, prova de envio, configuração do cliente, verba, custo, fechamento e feedback.

## Variável, configuração que muda sem recodificar
O que muda por mãe, nicho, cliente, campanha ou oferta é variável gravada, não código escondido, no mesmo modelo do arquivo 04. Toda variável tem chave única e estável, camada, escopo, tipo e unidade, valor vigente, faixa permitida, dono por função, fonte ou prova, versão, status, alçada de aprovação para testar, alçada de aprovação para publicar, vigência e histórico de mudança. Status possíveis: rascunho, aguardando aprovação para testar, em teste, aguardando aprovação para publicar, aprovado, vigente, substituído e arquivado.

1. Variável da mãe: oferta vigente, teto de conversa de IA, horário de suporte, dias da semana do suporte ainda em proposta marcada, regra de follow-up, limite de lote e critério de QA. Alçada de Thomas. Ajuste dentro de faixa permitida já aprovada por Thomas pode ser aprovado e publicado na operação, por função nomeada, com o mesmo registro. Fora da faixa, o banco recusa publicar e grava exceção.
2. Variável de nicho: dor, prova, objeção comum, página de intenção, criativo que funciona e sazonalidade de película e refrigeração. Muda com aprendizado auditado, pela ordem única, e vale só naquele nicho.
3. Variável de cliente: configuração dos R$ 1.000, serviço ligado, verba, cidade atendida, horário, preço do serviço dele, texto aprovado da IA, número oficial e papel da equipe dele. Cliente dono muda a parte dele dentro da faixa, Nyroh muda a parte operacional com registro. Mudança que altera escopo, preço ou promessa pede aprovação de Thomas e, quando afetar o combinado, do cliente dono.
4. Variável de campanha e lote: template, BM, número, limite diário, lista, opt-out e resultado. Vitor opera dentro do aprovado. Template novo e limite acima da faixa pedem aprovação para testar e aprovação para publicar de Thomas.
5. Variável de agente: teto de custo, volume, horário, ferramenta liberada e critério de escalada, conforme contrato do agente. Agente não muda a própria trava.
6. Segredo não é variável comum: chave, token e senha ficam fora do banco de negócio, em cofre, nunca em tela, log ou relatório. No banco fica só a referência e o status da conexão.

Herança: cliente herda nicho, nicho herda mãe. Valor próprio aprovado na camada de baixo vale para aquele escopo e nunca muda a camada de cima. Só existe uma versão vigente por chave, camada e escopo. Variável nova nasce em rascunho com padrão seguro, nunca já vigente. Valor fora do tipo ou da faixa permitida é recusado, registrado e vira exceção quando alguém insistir. Mudança de variável que afeta preço, envio ou promessa pede sim de Thomas ou do cliente dono, conforme a alçada da variável.

## Entidades do motor de variáveis

1. Variável: id, chave, camada, escopo com nicho, cliente ou campanha quando houver, tipo, unidade, faixa permitida, dono por função, fonte ou prova, alçada de teste, alçada de publicação e status atual.
2. Versão de variável: id, variável, número da versão, valor, status, autor do rascunho, motivo, impacto esperado, vigência de início e fim, versão anterior substituída e prova. Versão substituída continua legível. Cliente que assinou em versão anterior guarda referência para aquela versão na ficha e no contrato, até migração aprovada e registrada.
3. Teste: id, versão em teste, escopo do teste com quem entra marcado, prazo, métrica principal, métrica de guarda, critério de parar, critério de escalar, resultado medido e decisão final. Teste não altera a versão vigente de quem está fora do escopo. Dispensa de teste é registro próprio, com motivo e quem dispensou.
4. Aprovação: id, versão, tipo com aprovação para testar ou aprovação para publicar, aprovador, alçada usada, decisão, data, hora e observação. Os dois tipos são registros distintos. Sem aprovação do tipo certo, o banco não deixa testar nem publicar.
5. Exceção: id, sinal original com fonte e hora, camada, escopo, caminho aprovado tentado, prazo, dono, opções com custo e risco, recomendação, custo de esperar, decisão, quem decidiu, quando e status. Exceção repetida pelo mesmo motivo liga para a exceção anterior e sinaliza falha do modelo.
6. Histórico de mudança: evento imutável com quem, o quê, camada, escopo, valor antes, valor depois, versão, teste vinculado, aprovações, motivo, data e hora. Correção entra como evento novo. Voltar atrás publica versão nova com valor antigo, nunca apaga nem edita histórico.

## Versão, aprovação, teste e histórico no banco

Ordem única, igual em todos os arquivos, travada no banco e não só na tela: rascunho, aprovação para testar quando houver teste, teste ou dispensa registrada, aprovação para publicar, publicação da versão vigente e histórico imutável. O banco recusa publicar sem aprovação para publicar, recusa testar sem aprovação para testar quando a alçada exige, recusa valor fora da faixa e recusa segunda versão vigente para a mesma chave, camada e escopo. Leitura importante responde qual versão valia naquele dia, para aquele cliente, naquele nicho.

## Regras de dado
Dado real separado de projeção e de exemplo. Exemplo marcado como exemplo. Telefone e dado pessoal com acesso mínimo e isolamento por cliente em toda consulta. Histórico imutável de mensagem e decisão, correção entra como novo registro, não apaga o antigo. Backup testado com restauração provada, em cadência de proposta marcada de backup diário e restauração mensal, a aprovar como variável.

## Banco e escala
Nasce e valida dentro do Muse e em serviço simples quando necessário. Piloto com dezenas de clientes. Centenas pedem banco escalável, fila e rotina mecânica. Milhares de usuários simultâneos e disparo em massa pedem servidor próprio e API oficial. Migração sem perder cérebro, regra e dado.

## Fonte única
Registro vivo é fonte de verdade da operação. Tela, relatório e agente leem da mesma fonte. Divergência entre card e fila é defeito, não detalhe.

## Esquema mínimo
Cliente tem id, nome, nicho, cidade, status, configuração, vencimento. Lead tem id, cliente ou campanha, telefone único por origem, etapa, dono, prazo, consentimento. Conversa tem lead, canal, janela até, última mensagem. Pagamento tem cliente, valor, método, vencimento, status. Tarefa tem dono, prazo, prova, auditor. Usuário tem papel, cliente quando for equipe do cliente, segundo fator obrigatório ou onde couber conforme o arquivo 06, e status. Agente tem contrato, versão, teto de custo e escopo. Auditoria tem quem, o quê, quando, antes, depois e resultado. Variável, versão de variável, teste, aprovação, exceção e histórico de mudança seguem as entidades do motor de variáveis acima.

Retenção: conversa e financeiro pelo prazo legal e contratual, lead sem consentimento excluído ou anonimizado. Proposta marcada de cadência, a aprovar como variável: backup diário e restauração testada mensalmente. Exportação só por papel autorizado, com registro.

## Fluxo de decisão no banco

1. Sinal: fato gravado com fonte, hora, camada, escopo e dono da leitura. Sinal sem fonte não vira decisão.
2. Caminho: rota aprovada gravada como variável ou regra vigente, com dono, próximo passo e prazo. Execução grava prova e resultado.
3. Prazo: prazo de cada caminho é variável editável. Prazo estourado grava alerta e muda o status do caso, nunca espera em silêncio.
4. Exceção: sinal sem caminho aprovado, valor fora da faixa, prazo estourado sem resolução, conflito entre camadas e tema de alçada de Thomas gravam exceção pronta para decidir. Decisão de Thomas grava registro e pode gerar rascunho de caminho novo, faixa nova ou versão nova, pela ordem única.
