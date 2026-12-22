# Três camadas, três cérebros

## Camada 1, mãe
O que se repete em todo nicho: sistema, fluxo, CRM, financeiro, QA, agente, trava, relatório, segurança, ciclo de operação e regra de decisão. Construir uma vez com qualidade.

## Camada 2, nicho
Dor, linguagem, ticket, canal, script, criativo, página, objeção, sazonalidade, parceiro e métrica do segmento. Película e refrigeração nascem primeiro. Novo nicho só entra com cérebro nichado escrito e teste de venda.

## Camada 3, cliente
Negócio dele: logo, foto, cor, bairro, oferta, preço, equipe, capacidade, histórico, feedback, resultado real e configuração dos R$ 1.000. Personalização real, nunca genérico trocando nome.

## Herança e limite
Cliente herda nicho, nicho herda mãe. Regra de cliente não vira regra de nicho sem repetição provada. Regra de nicho não vira mãe sem prova em mais de um nicho. Dado de cliente nunca vaza para outro.

## Córtex
Córtex geral guarda decisão e memória com fonte. Cérebro de nicho guarda aprendizado do segmento. Ficha do cliente guarda fato dele. Agente lê só a camada que precisa para a tarefa.

## Modelo de dado variável editável

Este é o modelo único de dado variável editável das três camadas. Vale para preço, prazo, limite, script, template, quantidade, regra e texto aprovado. Nada disso fica fixo em código nem solto em documento. Sistema lê sempre a versão vigente da variável certa, na camada certa.

### Estrutura de cada variável
1. Chave: nome único e estável, por exemplo oferta.preco_assinatura, social.posts_por_dia, suporte.horario_inicio, nicho.pelicula.script_qualificacao.
2. Camada: mãe, nicho, cliente ou campanha. Campanha é instância temporária ligada a um cliente ou a um teste.
3. Tipo e unidade: dinheiro, quantidade, prazo, horário, texto, lista, sim ou não, faixa de valor.
4. Valor vigente: o valor que vale agora, com data e hora de início da vigência.
5. Faixa permitida: mínimo e máximo já aprovados para ajuste sem nova aprovação de Thomas. Valor fora da faixa é exceção e o sistema bloqueia publicar.
6. Dono: função responsável pela variável, não só pessoa. Função importa, pessoa ocupa a função.
7. Fonte ou prova: decisão de Thomas, teste com resultado, número do cliente ou documento que sustenta o valor.
8. Versão e status: número da versão e estado atual entre rascunho, aguardando aprovação para testar, em teste, aguardando aprovação para publicar, aprovado, vigente, substituído e arquivado. Aprovação para testar e aprovação para publicar são registros distintos, com aprovador, data, hora e alçada de cada uma.
9. Alçada de aprovação: quem pode aprovar o teste e quem pode aprovar a publicação naquela variável, por camada. Ver permissão por camada no arquivo 06.
10. Histórico: lista completa e imutável de versões, com autor, aprovador, motivo, valor antes e depois, teste vinculado e prova.

### Herança entre camadas
Cliente herda nicho, nicho herda mãe. Se a ficha do cliente tem valor próprio aprovado, vale o do cliente. Se não tem, vale o do nicho. Se o nicho não tem, vale o da mãe. Sobrescrever na camada de baixo nunca muda a camada de cima. Regra de cliente só vira regra de nicho com repetição provada e aprovação. Regra de nicho só vira mãe com prova em mais de um nicho e aprovação. Dado de um cliente nunca aparece na ficha de outro.

Exemplo: social configurável nasce na mãe com referência de 1 post por dia, 2 vídeos por semana e stories caprichados. Nicho pode ajustar formato que funciona melhor nele. Cliente tem na ficha a quantidade contratada dele. O sistema entrega pela ficha do cliente e registra qualquer diferença para a referência.

### Versão, aprovação, teste e histórico
Ordem única, igual em todos os arquivos, sem ordem paralela:
1. Rascunho: qualquer proposta entra como rascunho com motivo, impacto esperado e camada afetada. Rascunho não vale para operação nem para cliente.
2. Aprovação para testar: quando houver teste, a alçada definida na variável aprova o teste antes de ele começar. Preço, promessa, escopo, fidelidade, envio fora de padrão, gasto, apagar e fechar negócio são alçada de Thomas também para testar.
3. Teste: quando impacto pede, a proposta roda em escopo pequeno, com quem entra no teste marcado, prazo fechado, métrica principal, métrica de guarda, critério de parar e critério de escalar escritos antes. Teste não altera a versão vigente de quem está fora dele. Sem teste, a dispensa fica registrada com motivo.
4. Aprovação para publicar: alçada definida na variável, vendo resultado do teste ou dispensa registrada. É aprovação distinta da aprovação para testar. Ajuste dentro da faixa permitida já aprovada pode ser aprovado na operação, com o mesmo registro.
5. Publicação: aprovado vira versão nova vigente, com vigência a partir de data e hora registradas. Versão anterior vira substituída e continua legível para auditoria e para cliente que assinou naquela versão.
6. Histórico e volta atrás: histórico nunca é editado nem apagado. Voltar atrás publica versão nova com o valor antigo e o motivo da volta. Toda leitura importante do sistema consegue responder qual versão valia naquele dia, para aquele cliente.

### Trava de qualidade do modelo
Variável sem dono, sem fonte ou sem faixa permitida não publica. Mudança sem motivo não publica. Teste sem critério de parar não começa. Valor fora da faixa não publica e vira exceção. Texto de cliente, script e template seguem o mesmo modelo, com a trava extra de zero travessão gigante e zero promessa proibida conferidos antes de publicar.

## Fluxo de decisão entre camadas

1. Sinal: fato captado com fonte, hora, camada e dono da leitura. Sinal de cliente não vira sinal de nicho sem repetição. Sinal de nicho não vira sinal de mãe sem prova em mais de um nicho.
2. Caminho: rota aprovada para aquele sinal naquela camada, com dono, próximo passo e variável que controla o caminho.
3. Prazo: tempo máximo do caminho, guardado como variável editável da camada. Prazo estourado gera alerta ao dono e registro no histórico do caso.
4. Exceção: sinal sem caminho aprovado, valor fora da faixa, prazo estourado sem resolução, conflito entre camadas ou tema de alçada de Thomas sobe para Thomas com sinal, camada, o que já foi tentado, opções, recomendação e custo de esperar.

Decisão de Thomas em exceção vira registro e pode virar caminho aprovado novo, faixa nova ou versão nova de variável. Exceção repetida pelo mesmo motivo é falha do modelo, não rotina. O modelo se corrige para ela não subir de novo.
