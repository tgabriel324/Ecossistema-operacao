# Auditoria independente, gestor de tráfego bruto itens 1 a 8, 18/12/2026

Auditor diferente de quem codou. Auditei contra `docs/LISTA-MESTRA-BRUTO-1-A-8-2026-12-18.md`, li as quatro frentes e a integração, rodei os testes eu mesmo, abri as imagens do item 8 e fiz sondas adversariais próprias em diretório temporário. Não editei código, não gastei, não publiquei, não enviei, não apaguei e não mexi em conta real. Sonda com fetch foi mock local. Teste clicável do front rodou em cópia em `/tmp`, para não gravar decisão nem sobrescrever print da pasta real.

Veredito curto: **1 sim, 7 parcial, 0 não**. Mas parcial nunca é pronto. O que existe é esqueleto local forte com trava boa em vários pontos, não gestor operando conta real. Thomas não tinha tudo. Tinha a forma de quase tudo, sem a ligação viva e com furos de cola que quebram o caminho banco, front e aprovação.

## Matriz por item

| Item | Estado | Evidência que eu rodei ou abri | Por que não é sim |
|---|---|---|---|
| 1 Conta ligada Meta e Google | parcial | `frente-a-contas-dados: npm test` passou 21 de 21, incluindo dry-run padrão, PAUSED forçado com pedido ACTIVE, publicar sem aprovação sem fetch, replay e divergência recusados, sem token antes do fetch, token fora de log, retorno e erro, Google mutate pausado e escalar em micros. Sonda minha com mock: criar real executou com `status: PAUSED` mesmo pedindo ACTIVE e token não voltou no retorno. | Nenhuma conta real ligada, nenhuma leitura viva, nenhuma campanha pausada criada e relida na conta. Estrutura incompleta para anunciar: Meta só cria campanha, sem conjunto, anúncio e criativo. Google só orçamento e campanha, sem grupo, palavra, anúncio e conversão. Ver furos G1, G2 e G3. |
| 2 Dado em tempo real e CRM | parcial | Mesma suíte 21 de 21: 7 tipos ingeridos, gravar e reler em instância nova, relatório bate, idempotência com mesmo conteúdo, conflito com conteúdo diferente, lote inválido não grava nada, segredo e dado pessoal recusados. Demo de exemplo em `data/exemplo/relatorio-demo.json` marcada exemplo, gasto 10000, voltou 38000, hash bate. | Tempo real não existe. Ingestão é chamada local. Sem webhook, sem CRM ligado, sem destino ligado, sem leitura viva de Meta ou Google alimentando o banco. Um escritor por vez e reescrita do JSONL inteiro. Ver furo M1. |
| 3 Fábrica de criativo | parcial | `frente-b-criativo-destino: npm test` passou 24 de 24. Conferi com ffprobe as 12 peças: 4 conceitos vezes 1080x1920, 1080x1350 e 1080x1080, todas exatas. Abri `antes-depois/peca-9x16.png`: selo EXEMPLO grande, hook queimado legível e inteiro. Travas de autorização, prova, preço sem fonte, CTA duplicado e travessão gigante testadas. Fadiga mata, mantém e fica inconclusiva sem volume. | Só asset de exemplo, gradiente com selo. Nenhuma foto ou vídeo real autorizado da Lara passou pelo pipeline. Edição fina de vídeo não existe, plano descreve e pipeline faz crop e hook. Autorização e prova são texto autodeclarado no JSON, sem conferência de fonte. Legenda de exemplo diz "Prova real: foto real" sobre asset marcado exemplo, frase perigosa se sair do exemplo. Copy sem acento. |
| 4 Destino que converte | parcial | Mesma suíte 24 de 24: UTM e código curto, sem UTM marca direto, formulário exige data futura, bairro e ocasião, mensagem pré-preenchida com código, resposta 5 min, follow-up 24h nunca após 20h30, agenda vazia não inventa vaga, evento gravado e relido, fluxo da landing com DOM mínimo. Li `destino/index.html`: selo de página de exemplo, faixa `R$ 000 a 000` rotulada exemplo, bloco de prova marcado até material real entrar. | Não publicado, número WhatsApp placeholder `5500000000000`, agenda vazia, preço de exemplo, prova vazia. Evento fica no localStorage da visitante e só chega ao banco por export manual. Resposta em 5 min e follow-up são função pura, sem responsável nomeado, sem relógio rodando, sem fila. |
| 5 Biblioteca por nicho | sim | `node validar.mjs` aprovou: 4 itens, maquiadora Lara, película Alpha, refrigeração Nyroh e molde, 111 afirmações seladas, 75 premissa e 36 provado. `node --test testes/*.test.mjs` passou 15 de 15, incluindo reprova sem fonte, sem selo, selo inventado, premissa sem como_validar, provado sem evidência, data futura, promessa garantida, conta errada, CAC sem base e travessão gigante. Li os 36 provados um a um: são fato, decisão, regra ou ausência registrada, nenhum criativo, custo ou bairro vencedor inventado. Alpha pausada com R$ 260,48, 96 cliques e 1 conversão não provada. | Sim no que a lista pediu, arquivo estruturado validado por script. Não é sim de resultado: 75 de 111 são premissa e isso está selado, não escondido. Ressalvas menores em M4. |
| 6 Teste automático com trava | parcial | Suíte da frente A: pré-registro com hash gravado e relido, regra adulterada ou trocada recusada, simulação mata, mantém e escala nos limiares, verba esgotada mata, escala sem conversão mínima não escala. Decisão sai com `exige_aprovacao: true` e `acao_automatica: false`. | Simulação não executa. Matar e escalar de verdade dependem do item 1 ligado e de aprovação por ação, e não há cola do motor para o adaptador nem para o front. Uma variável é só campo de texto livre, nada prova que só uma variável mudou. Janela é horas rodadas informadas por quem chama, sem relógio nem dado do banco. Limiares são premissa de quem registra. |
| 7 Vigia só no fogo | parcial | Suíte da frente A: sem fogo silêncio e nenhum alerta gravado, 5 fogos acordam, grava, relê e não reacorda o mesmo fogo, lead quente no limite de 5 min não acorda e passou acorda, fora da janela grava retido e dentro acorda. | Fixture não é fonte viva. Sem leitura real de campanha e lead, sem agendador rodando, sem canal que acorde a IA ou Thomas, sem prova de silêncio em operação. Janela usa relógio local do processo, fuso da operação não amarrado. Vigia hoje é função testada, não vigia de plantão. |
| 8 Front do dono | parcial | Abri `imagem-front.png`, `qa/lado-a-lado.png` e `qa/print-front.png` visualmente. Rodei `node qa/verificar.mjs` em cópia: 17 de 17, hero R$ 380, R$ 1.620 e R$ 1.240, selo EXEMPLO, uma decisão, abas Todos, Lara e Alpha pausada, aprovar grava e relê na tela e no servidor com valor, canal, público e texto, persiste ao recarregar, mudar para recusar grava sem apagar, decisão inválida recusada, fogo e celular sem rolagem lateral. | Não é 100% igual à imagem, ver furo M2. Dado é exemplo, `dados.json` real não existe na pasta, banco real não está relido na tela por caminho ligado. Decisão gravada no front não vira aprovação consumível do item 1, ver furo G4. Sem URL publicada, só 127.0.0.1 local. |
| Integração, cola banco, front e destino | parcial, com furo grave | `node --test integracao.test.js` passou 2 de 2: banco relido vira dado do front com número batendo, export do destino entra como conversa idempotente e nunca venda. | A cola não está ligada de ponta a ponta e quebra no caso sem decisão, ver furo G5. Ninguém gera `dados.json` na pasta do front automaticamente, rótulo de cliente sai cru pelo id, saudação fixa "Boa noite" e destino só entra por export manual. |

## Furos por gravidade

### Grave, segurança, dinheiro ou caminho quebrado

- G1, aprovação sem identidade. Sonda minha: qualquer processo que importe o registro grava aprovação com `aprovador: "Thomas"` e ela nasce válida, sem expiração por padrão. O hash amarra valor, canal, público e texto exatos, mas não prova quem aprovou. A própria frente A declara isso. Enquanto for assim, a trava do item 1 é trava contra divergência e replay, não trava contra o agente aprovar por Thomas. Fecha com aprovação na tela do dono amarrada ao hash, assinatura ou cofre que só Thomas abre, e expiração padrão curta.
- G2, criar campanha real sem aprovação. Sonda minha com fetch mock e modo real ligado: `criarCampanhaPausada` executou sem aprovação registrada. Nasce pausada, então não gasta, mas cria recurso em conta real fora da regra de aprovação com valor, canal, público e texto exatos. Pior, público e texto são validados e depois descartados, não vão no corpo e não entram em hash nenhum. Quem aprova não assina o que foi criado.
- G3, campanha incompleta vendida como plug pronto se lida rápido. Meta sem conjunto, público real, posicionamento, criativo e destino. Google sem grupo, palavra, anúncio, lance e conversão. Publicar essa campanha pausada não entrega anúncio no ar. O README declara a simplificação, a matriz da frente A também. O risco é leitura apressada virar promessa.
- G4, decisão do front não alimenta a trava do item 1. Aprovar no front grava `decisoes.jsonl` com valor, canal, público e texto, mas não cria registro em `aprovacoes.json`, não gera hash da ação, não tem conta, campanha nem orçamento de referência. São dois registros de aprovação que não se falam. Thomas aprova na tela e o adaptador continua sem aprovação consumível. Ou alguém registra de novo na mão, reabrindo o G1, ou nada executa.
- G5, integração quebra o front quando não há decisão. A integração gera `decisao: null` por padrão. Copiei `integracao/dados-front-exemplo.json` como `dados.json` em cópia do front e subi o servidor: GET respondeu, POST em `/api/decisao` derrubou o processo com `TypeError: Cannot read properties of null (reading 'id')` em `server.js`, fora do try. No navegador, `renderDecisao` lê `d.clienteId` sem tratar null e `relerDecisaoAnterior` lê `dados.decisao.id`. Ou seja, o dado que a cola produz no caso normal, sem decisão esperando, quebra a tela e mata o servidor. Os 2 testes da integração não cobrem abrir o front com o dado gerado.
- G6, selo de exemplo é só parâmetro. Sonda minha: `gerarDadosFront({ exemplo: false })` aceita sem prova nenhuma e o front passa a dizer "Dado real do banco do agente, relido agora". Nada amarra `exemplo: false` a fonte real conferida. Um chamador descuidado vende exemplo como real com um booleano.

### Médio, qualidade e confiança no número

- M1, banco aceita dinheiro sem origem e data futura. Sonda minha: venda de 999999 centavos sem origem, cliente livre e gasto em 2030 entraram e o relatório devolveu ROAS 9999,99. Idempotência e conflito estão bons, mas CRM fonte de verdade de dinheiro precisa recusar ou quarentenar venda sem origem marcada, cliente fora de cadastro e data futura. Hoje número bonito pode nascer de ingestão errada sem alarme.
- M2, front próximo da imagem, não igual. Comparação visual lado a lado: ordem, números, cartão de decisão, métricas e faixa do vigia seguem a imagem. Diferenças visíveis: foto antes e depois da imagem virou faixa bege marcada EXEMPLO, decisão certa contra rosto gerado, mas é diferença; palavra pausada em âmbar; vigia diz "Sem fogo agora" contra "Sem fogo" da imagem; quebra de linha da campanha morta diferente; respiro e proporção um pouco menores no construído. Pela regra experiência igual ou não manda, isto é parcial declarado, não igual. A frente D declara duas das diferenças, não todas.
- M3, idempotência fraca na cola do destino. Sonda minha: dois cliques sem id e sem timestamp geraram o mesmo id de evento e a ingestão estourou conflito de idempotência em vez de contar ou deduplicar limpo. Export real sem id estável quebra o lote inteiro.
- M4, selo provado da biblioteca inclui fonte fraca. 7 dos 36 provados citam missão ou tarefa da frente como fonte. São decisão e regra, não resultado, e a evidência diz isso. Mesmo assim, perfil da Lara selado provado com evidência "perfil não auditado nesta frente" é selo generoso. Não invalida o item 5, mas provado precisa significar conferido na fonte primária, não recebido na tarefa.
- M5, aprovação queima em erro de configuração. Sonda minha: com `permitirReal: false`, a aprovação foi consumida antes da trava de modo real e queimou sem fetch. Falha fechada está certa para chamada externa, errada para erro local previsível. Thomas teria que aprovar de novo por erro de chave do operador.
- M6, reaprovacão da mesma ação trava para sempre. Sonda minha: consumida uma aprovação, registrar a mesma ação exata de novo cria segundo registro com o mesmo id determinístico e o consumo encontra o primeiro, já consumido, e recusa replay. Não há caminho para Thomas aprovar de novo a mesma ação exata, por exemplo publicar de novo após pausa.
- M7, regressão da base não provada nesta auditoria. Rodei `npm test` na raiz de `gestor-trafego-agente` com teto de 100 segundos e a suíte não fechou dentro do teto. Não afirmo que a base quebrou. Afirmo que regressão obrigatória da lista mestra não tem prova fechada nesta entrega.

### Menor, detalhe que vira ruído

- Textos gerados da fábrica e da integração sem acento, enquanto front e biblioteca têm acento. Copy de cliente não pode sair assim.
- Saudação fixa "Boa noite, Thomas" na integração, errada de manhã e à tarde. Rótulo de aba sai pelo id cru do cliente, sem nome bonito nem pausada fora o caso alpha fixo no código.
- CAC do front de exemplo, R$ 42, não bate com gasto dividido por reservas e vendas do mesmo exemplo. É exemplo marcado, mas número de exemplo também ensina errado.
- Nenhum travessão gigante encontrado: busca em todo o bruto, fora mídia, voltou zero arquivo. Ponto limpo.
- Nenhuma promessa garantida achada em texto de cliente. Landing promete só meta de resposta rotulada como meta, biblioteca reprova promessa garantida por validador. Ponto limpo.
- Dado de exemplo está marcado em front, fábrica, destino, demo e integração. O risco não é falta de selo, é o G6, selo removível sem prova.

## O que está de fato bom e não deve regredir

- Dry-run padrão, modo real só com duas chaves juntas, token literal recusado, token fora de log, retorno e erro, erro de API redigido.
- Campanha sempre pausada na criação, mesmo pedindo ativa, nos dois canais.
- Hash de aprovação amarrando campos exatos, divergência recusada antes do fetch, replay recusado, expirada recusada.
- Banco com escrita atômica, gravar e reler, idempotência, conflito, lote que não grava pela metade, segredo e dado pessoal recusados.
- Motor com regra pré-registrada por hash e decisão que nunca executa sozinha.
- Vigia silencioso sem fogo e sem reacordar o mesmo fogo.
- Fábrica com dimensão provada por ffprobe nas 12 peças e trava antes de gerar.
- Biblioteca com premissa separada de provado e validador que reprova de verdade, testado por reprova, não só por aprovação.
- Front claro, número grande, uma decisão, decisão gravada e relida com registro que nunca apaga o anterior.

## Decisões externas com dono

| Decisão ou dado | Dono | Trava o que |
|---|---|---|
| Ligar conta Meta e Google, token pelo cofre, developer token, permissões mínimas | Thomas | Item 1 sair de mock, leitura viva, campanha pausada real criada e relida |
| Identidade forte da aprovação e expiração padrão | Thomas, com Kael desenhando | Fechar G1, G4 e G6 sem o agente aprovar por ele |
| Verba, público, texto e aprovação por ação | Thomas | Publicar, pausar, escalar e matar qualquer campanha |
| Foto e vídeo reais autorizados da Lara, com autorização registrada | Thomas e Lara | Item 3 sair do exemplo, criativo de cliente |
| Número WhatsApp real, faixa de preço real, agenda real e publicar landing | Thomas e Lara | Item 4 converter de verdade |
| Ticket, margem, recompra e fechamento reais de Lara e Alpha | Lara e Alpha, via Thomas | Premissa da biblioteca virar teto de piloto |
| Corrigir anúncio, página e medição da Alpha e aprovar religar | Thomas com Alpha | Alpha sair da pausa, hoje não religar |
| Margem, retenção, custo da hora e escopo do downsell Nyroh | Thomas | CAC e CPL de refrigeração saírem de fórmula |
| Publicar URL do front do dono | Thomas | Item 8 sair de 127.0.0.1 |
| Janela do vigia, fuso da operação e canal de wake | Thomas | Item 7 virar plantão de verdade |
| Responsável pela resposta em 5 min e pelo follow-up | Thomas | Item 4 cumprir prazo fora da função pura |

## Fechamento

Matriz final: item 5 sim. Itens 1, 2, 3, 4, 6, 7 e 8 parcial. Integração parcial com furo grave G5.

Ordem de correção que eu recomendo, grave primeiro: G5 quebra de cola, G4 decisão do front virando aprovação com hash, G1 identidade e expiração, G2 criação real com aprovação e público e texto assinados, G6 selo de exemplo amarrado a fonte, M6 reaprovacão, M5 queima em erro local, M1 quarentena de dinheiro sem origem, M3 id estável do destino, M2 igualdade visual ou diferença assumida por Thomas.

Nada aqui autoriza gastar, publicar, enviar ou mexer em conta real. O próximo sim de verdade é Thomas ligando conta e aprovando uma campanha pausada criada, relida na conta e mostrada no front com dado do banco, sem exemplo no meio.
