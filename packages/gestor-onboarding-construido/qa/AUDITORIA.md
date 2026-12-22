# Auditoria independente, Gestor de Onboarding, 18/12/2026

Auditor diferente do construtor, olho de dono, Guardião de Qualidade Máxima.
Método: leitura de LISTA-MESTRA.md, README.md, CEREBRO.md, app/onboarding.py, testes, scripts, fixture e qa/prova.json. Referência e print abertos e comparados lado a lado. Testes do construtor rodados pelo auditor: 8 de 8 passando em 0,9s. Ataques próprios em banco temporário e servidor HTTP local em porta livre, via urllib, sem envio externo, sem gasto, sem apagar fora de temporário. Nenhum arquivo do projeto foi editado, só este relatório.

## Veredito

Parcial interno NÃO zerou. Matriz: 0 sim, 6 parcial, 2 não. Não está pronto para cliente real nem para publicar link. A base existe e os testes felizes passam, mas as travas que a lista mestra chama de graves furam com ataques simples, e o print de QA não é o front real.

Decisão externa de Thomas, nomeada e fora da conta de parcial interno: piloto com cliente real, publicação do link, conexão de conta real e configuração do ID oficial Nyroh real. Nada disso foi feito nem cobrado nesta auditoria.

## Furos graves primeiro, com prova

1. Operador sem autenticação nenhuma. POST /operador/<oid>/verificar sem login, sem token, sem sessão retornou 200 e marcou pedido como recebido com evidência "xxxxxxxx", depois revogou o mesmo pedido também sem autenticação. POST /criar sem autenticação retornou 200 e gerou link. GET /api/estado/<oid> sem token retornou 200 com empresa, pedidos, identificadores e dados dos passos. Quem souber ou vazar o oid manda no onboarding inteiro. O oid tem só 48 bits e aparece na tela de criação.
2. Senha e código de verificação entram disfarçados e ficam gravados em claro. Campo senha direto bloqueia, mas "senha: hunter2" digitado no identificador da BM foi aceito e gravado como identificador do pedido. Campo extra codigo_verificacao=123456 foi aceito e gravado nos dados do passo. Campo pwd=hunter2 também. A regra central do produto, nunca senha e nunca código de verificação, só barra a palavra exata no nome do campo e dois padrões de texto.
3. SSRF pelo campo site do cliente. conferir_publico busca qualquer URL que o cliente digitar, inclusive endereço interno. Prova: site http://127.0.0.1:<porta>/api/estado/<outro onboarding> foi buscado pelo servidor, retornou 200 e a conferência ficou gravada. Publicado assim, o cliente usa o servidor da Nyroh para varrer rede interna e metadados de nuvem.
4. Recebido sem evidência de verdade e transições livres. Evidência é qualquer texto de 8 caracteres, "xxxxxxxx" passou. Revogado volta para recebido, recebido volta para pendente apagando a evidência, recusado vira recebido sem novo pedido. Não há máquina de estados, não há tipo de evidência, não há quem verificou de verdade, o verificador é um texto padrão.
5. Admin total é autodeclarado pelo próprio cliente. Contrato sim, autorização sim e plano de devolução de 10 caracteres no formulário liberam admin_total_excecao. Nenhum contrato é conferido, nenhuma autorização é registrada fora do clique, nenhum dono aprova. A exceção mais perigosa da lista mestra virou três campos de formulário.
6. Token em claro dentro da prova. qa/prova.json guarda o link completo com o token, e conferi que o token confere com o hash gravado em qa/prova.sqlite3, ou seja, é um link válido vazado no repositório de QA. A promessa token só em hash vale no banco e quebra na prova.
7. Print de QA não é o front. qa/gerar_print.py desenha a tela com PIL, retângulo por retângulo. O print mostra título "Conecte sua BM da Meta", que o HTML real não tem, o título real é "BM da Meta". O print esconde o que o cliente real vê em todo passo: select de nível de acesso com opção admin total, checkbox de dono, bloco recolhido de contrato, autorização e plano de devolução. Comparado com a referência, o desenho imita bem, mas não prova nada sobre a tela servida. Print desenhado apresentado como print do front reprova no Guardião.
8. Prova defasada em relação ao código. qa/prova.json e qa/prova.sqlite3 têm pedidos empresa e site, que o código atual não gera, hoje o passo empresa_dominio gera só o pedido dominio, 9 pedidos no fluxo completo. A prova foi gerada por uma versão anterior e não reproduz com o código entregue.

## Furos de fluxo e experiência, olho de dono

9. Cliente fica travado no passo aguardando. Depois de registrar o passo 1, a tela continua na Etapa 1 de 8 porque o pedido está pendente e só o operador marca recebido. O cliente não consegue fazer os 8 passos numa sentada, que é a promessa de tirar burocracia. O teste de fluxo completo passa porque chama a API direto, fora da ordem que a tela impõe.
10. Um passo por vez não é imposto no servidor. Revisão como primeiro passo foi aceita e contou 1 de 8 pronto. Pixel antes de empresa foi aceito. A ordem é só desenho da tela.
11. Revisão não revisa e não revoga. Na Etapa 8 a tela não lista os pedidos recebidos, não mostra nível nem identificador, e não existe botão nem rota de revogar pedido ou link para o cliente. Revogar só existe como método interno revogar_link, sem rota HTTP. A frase "você poderá revogar a qualquer momento" não tem onde clicar.
12. Identificador vazio ou lixo vira pedido. BM vazia foi aceita, WhatsApp "abc" foi aceito, pixel "1" foi aceito. conferir_fixture existe e valida formato, mas nunca é chamada no fluxo, só no teste e num import morto do script. Conferência automática não confere o que o cliente digitou, não cruza pixel do site com pixel declarado, não cruza domínio com site.
13. Código de instalação não é gerado. A lista mestra e a tela prometem gerar o código que faltar, não há geração nenhuma no código, só a frase na tela.
14. Re-registrar passo já recebido bagunça o estado. O pedido recebido não atualiza, mas os dados do passo são sobrescritos e o passo volta para aguardando, divergindo do pedido. Cliente e operador passam a ver estados diferentes do mesmo ativo.
15. Trilha de auditoria adulterável sem detecção. Alterei o detalhe de um evento direto no SQLite e trilha_valida continuou True, porque ela só confere o encadeamento dos hashes, nunca recalcula o hash do conteúdo. Hash encadeado assim não prova integridade.
16. Vigia acorda de novo pelo mesmo fato. Dedup básico funciona, segunda chamada retorna vazio. Mas re-marcar o mesmo pedido como recusado muda atualizado_em, muda a chave de dedup e gera wake novo pelo mesmo fato. Pendente parado usa a data de criação, então pedido antigo recém mexido acorda como parado. Revogado, que é grave, nunca acorda.
17. Autocriação é declaração, não prova. Promover exige dois booleanos True passados por quem chama, nenhum teste roda, nenhum script é lido, não há hash, sandbox nem revogação. Mesmo auditor disfarçado passou duas vezes: construtor "kael" com auditor "kael " com espaço, e "Kael" com "kael". Script inexistente foi promovido.
18. Revogar link não revoga o resto. Depois de revogar, o token do cliente para de funcionar, isso está certo. Mas estado por oid continua aberto sem token, operador continua marcando pedido, e os pedidos continuam vivos. Revogação registrada existe, revogação completa não.
19. ID oficial placeholder vira pedido. Sem ID configurado, a instrução ao cliente sai com "ID-OFICIAL-NYROH-A-CONFIGURAR" e o fluxo anda normalmente. Cliente real receberia instrução impossível de cumprir sem nenhum bloqueio.

## O que passou de verdade

- Testes do construtor: 8 de 8, rodados pelo auditor.
- Token guardado só em hash no banco, link revogado para de abrir.
- Campo senha direto e admin total sem os três campos são bloqueados.
- Fluxo completo por API gera 9 pedidos pendentes, recebido em todos fecha 8 de 8, gravado e relido em SQLite novo.
- Conferência pública real funciona, example.com retornou 200 com título, e a fixture detecta pixel, GTM, GA4, Instagram, Facebook, WhatsApp, verificação Google e schema no HTML de exemplo, sem fingir conta real.
- Vigia silencioso sem novidade e dedup na repetição idêntica.
- HTTP local clicável: home, criar link, abrir link e registrar passo respondem.

## Matriz item a item da lista mestra

| Item | Veredito | Prova resumida |
|---|---|---|
| 1. Segurança, sem senha, cliente dono, oficial, admin total exceção, token hash, revogação | parcial | Token hash e bloqueio direto passam. Fura em senha disfarçada gravada, código de verificação aceito, operador sem autenticação, SSRF, admin total autodeclarado e token em claro na prova. |
| 2. Fluxo cliente, link guiado, 8 passos um por vez | parcial | 8 passos existem. Cliente trava no passo aguardando, ordem não é imposta no servidor, revisão não revisa nem revoga, código não é gerado. |
| 3. Conferência automática por fixture e entrada pública real | parcial | Pública real funciona e fixture valida formato. Fixture não é chamada no fluxo, identificador vazio ou lixo passa, sem cruzamento pixel, site e domínio. |
| 4. Pedido oficial pendente, recebido, recusado, revogado, prova em SQLite | parcial | Status e persistência existem e relêem. Recebido aceita evidência qualquer, transições são livres, operador sem autenticação, prova de QA defasada. |
| 5. Permissão, dono e trilha com hash encadeado | parcial | Níveis validados na forma e dono confirmado por checkbox. Dono é autodeclarado e a trilha aceita adulteração sem detectar. |
| 6. Scripts baratos, vigia, wake só grave, autocriação governada | parcial | Vigia silencioso com dedup básico. Re-marcado acorda de novo, revogado não acorda, autocriação só booleanos declarados e mesmo auditor disfarçado promove. |
| 7. Experiência, print comparado com referência, QA clicável, auditor diferente | não | HTTP clicável provado nesta auditoria. O print entregue é desenho PIL, não a tela real, com título que o front não tem e escondendo select de nível, checkbox e bloco admin. |
| 8. Matriz zerando parcial interno | não | 0 sim, 6 parcial, 2 não. Decisão externa de Thomas nomeada à parte: piloto real, publicar link, conta real, ID oficial real. |

## Contorno pronto, ordem grave primeiro

1. Autenticação de operador e fechar /api/estado e /criar atrás dela. Sem isso nada publica.
2. Recusar qualquer campo extra fora da lista branca do passo e barrar senha, pwd, otp e código de verificação em nome e valor, sem gravar o valor recusado.
3. Bloquear SSRF: só http e https públicos, resolver DNS e recusar IP privado, loopback e metadados, inclusive após redirect.
4. Máquina de estados do pedido, recebido só com evidência estruturada e verificador autenticado, revogado final sem volta direta.
5. Admin total fora do formulário do cliente, só com aprovação registrada de Thomas e contrato conferido.
6. Tirar token em claro da prova, regenerar prova com o código atual e print de verdade do HTML servido, comparado com a referência.
7. Cliente avança os 8 passos sem esperar recebido, revisão lista tudo com revogar clicável, fixture ligada ao fluxo recusando identificador inválido, código de instalação gerado ou promessa retirada da tela.
8. Trilha recalculando hash do conteúdo, vigia com chave por fato e não por atualizado_em, autocriação rodando teste bom e ruim de verdade com identidade normalizada de construtor e auditor.
