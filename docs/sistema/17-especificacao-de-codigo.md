# Especificação de código

## 1. Escopo

Este documento define como o código do sistema Nyroh é organizado, escrito, testado, revisado e entregue.

Contexto que o código precisa respeitar:

- Assinatura principal de R$ 1.000 por mês com social, site, SEO, GEO, Meta Ads, Google Ads e CRM.
- Downsell de R$ 380 com escopo menor registrado.
- Nichos iniciais de película e refrigeração, com leitura de verão e El Niño em 2027 sem promessa de resultado.
- Suporte de segunda a sábado, das 8h às 18h.
- Vitor no disparo, Thomas como closer e dono das aprovações sensíveis.
- Cliente loga no CRM, atende lead e recebe aviso de lead quente com evidência.
- Variável editável com versão, aprovação, teste e histórico.
- Três camadas: mãe, nicho e cliente.

Versões de linguagem, framework e biblioteca são decisão técnica proposta a travar no lockfile, conforme o documento de arquitetura. Código sem lockfile travado não entra em produção.

## 2. Monorepo

### 2.1 Estrutura de pastas

```text
nyroh/
  apps/
    web/                  Area interna, CRM do cliente e paginas publicas
    worker/               Jobs de fila, webhook processado, IA, relatorio
    scheduler/            Disparo de job agendado com registro no banco
  packages/
    domain/               Regra de negocio pura, sem HTTP e sem banco direto
    db/                   Esquema, migracao, consulta e repositorio
    api-contract/         Esquema de entrada e saida, tipo compartilhado
    auth/                 Sessao, MFA, permissao e escopo
    variables/            Motor de variavel, camada, versao e aprovacao
    integrations/         Meta, Google, pagamento, email e IA
    ui/                   Design system, componente e token
    observability/        Log, metrica, trace, erro e auditoria
    testing/              Fabrica de dado ficticio, servidor falso e ajuda de teste
    config/               Configuracao tipada e validada na subida
  infra/
    terraform-ou-pulumi/  Infraestrutura como codigo, escolha unica
    docker/               Imagem de web, worker e scheduler
  docs/
    decisoes/             Registro de decisao tecnica
    runbooks/             Incidente, restore, bloqueio de canal e cobranca
  scripts/
    mecanicos/            Captura, validacao, reconciliacao e QA objetivo
  package.json
  pnpm-workspace.yaml
  pnpm-lock.yaml
  turbo.json              Se provar ganho, senao fica fora
```

Regras da estrutura:

- `apps` monta e expõe. Regra de negócio mora em `packages/domain` e nos serviços de aplicação.
- `packages/ui` não chama API direto. Componente recebe dado e emite ação.
- `packages/integrations` isola provedor externo. Domínio não conhece formato cru da Meta, do Google ou do gateway.
- `scripts/mecanicos` só faz trabalho mecânico e repetido: captura, validação, reconciliação, fila, prova de envio e QA objetivo. Peça que o cliente vê, como PDF, site, copy, identidade e julgamento de sinal, fica com IA e agente supervisionado, nunca com script genérico.
- Pasta nova exige dono e motivo. Pasta genérica chamada `utils` sem dono é proibida. Utilidade entra no pacote do assunto dela.

### 2.2 Fronteira entre pacotes

| De | Pode depender de | Não pode depender de |
|---|---|---|
| apps/web | domain, db por serviço, api-contract, auth, variables, ui, observability | integrations direto da tela, segredo no navegador |
| apps/worker | domain, db, variables, integrations, observability | ui, componente React |
| packages/domain | api-contract quando for tipo puro, variables por interface | db, HTTP, provedor externo, relógio escondido sem injeção |
| packages/db | domain para tipo de entidade | ui, rota HTTP |
| packages/integrations | api-contract, observability, config | domain com regra comercial escondida |
| packages/ui | token e tipo de apresentação | db, auth de servidor, segredo |

Violação de fronteira falha no lint ou no teste de arquitetura. Não é questão de gosto, é trava.

## 3. Módulos de domínio

Cada módulo tem a mesma anatomia:

```text
packages/domain/src/<modulo>/
  entidades.ts          Tipo e invariante
  servicos.ts           Caso de uso
  regras.ts             Regra pura testavel
  erros.ts              Erro de dominio com codigo estavel
  eventos.ts            Evento de negocio emitido
  permissoes.ts         Permissao exigida por acao
  testes/               Teste unitario do modulo
```

Módulos iniciais:

1. `identidade`: usuário, convite, papel, MFA, sessão.
2. `camadas`: mãe, nicho, cliente, herança.
3. `variaveis`: variável, versão, aprovação, teste, ativação, reversão.
4. `clientes`: negócio, responsável, cidade, serviço, foto, logo.
5. `contratos`: plano R$ 1.000, downsell R$ 380, vigência, renovação, cancelamento.
6. `captacao`: lista, consentimento, lote, disparo, opt-out, bloqueio.
7. `crm`: lead, conversa, mensagem, etapa, tarefa, próximo passo.
8. `lead-quente`: sinal, regra, evidência, aviso, deduplicação.
9. `site-seo-geo`: site, página, conteúdo, medição, presença local.
10. `social-midia`: calendário, criativo, publicação, campanha Meta e Google, verba.
11. `financeiro`: cobrança, pagamento, inadimplência, estorno.
12. `suporte`: chamado, SLA seg a sáb 8h a 18h, escalação.
13. `ia`: classificação, resumo, rascunho, custo, avaliação.
14. `relatorios`: número com fonte, período e versão da regra.
15. `integracoes`: token, webhook, sincronização, limite, plano B.
16. `auditoria`: quem fez, o quê, antes, depois, aprovação.

Regra de módulo novo: nasce com dono, permissão, erro, evento, teste e tela ou job que o usa. Módulo sem uso real não nasce.

## 4. Padrão de código

### 4.1 Linguagem e estilo

- TypeScript em modo estrito. `any` proibido salvo fronteira externa validada e comentada com motivo.
- Nome em português para conceito de negócio quando o termo é do negócio: `leadQuente`, `variavelEditavel`, `camadaCliente`. Nome técnico consagrado pode ficar em inglês: `webhook`, `token`, `job`, `cache`.
- Função faz uma coisa, recebe dependência por parâmetro e devolve resultado tipado.
- Efeito colateral fica na borda: banco, fila, HTTP, relógio, aleatório e provedor externo são injetados.
- Dinheiro é inteiro em centavos no código e no banco. R$ 1.000 vira `100000`. R$ 380 vira `38000`. Float para dinheiro é proibido.
- Data e hora em UTC no banco e no código interno. Exibição em America/Sao_Paulo. Horário de suporte é regra de negócio com fuso explícito.
- Texto que o cliente vê nunca usa travessão gigante. Validação automática barra o caractere em copy, template e variável de texto.
- Comentário explica por quê, nunca repete o quê. Decisão relevante vira registro em `docs/decisoes`.

### 4.2 Validação

- Toda entrada externa passa por esquema Zod: corpo, consulta, parâmetro, webhook, variável e saída de IA.
- Saída de IA é dado não confiável. Valida esquema, faixa, texto proibido e permissão antes de gravar ou mostrar como fato.
- Erro de validação devolve campo, código e mensagem legível, sem vazar estrutura interna.
- Variável editável valida tipo, faixa, camada, permissão de sobrescrita e promessa proibida antes de sair do rascunho.

### 4.3 Transação e consistência

- Escrita que muda mais de uma tabela roda em transação.
- Evento de negócio é gravado na mesma transação da mudança, em tabela de outbox, e publicado depois pelo worker. Sem evento perdido e sem evento fantasma.
- Job de fila carrega identificador, não objeto inteiro. Worker relê o estado atual no banco.
- Trava otimista por versão em registro editável por duas pessoas: variável, lead, contrato e chamado.
- Idempotência por chave única em webhook, cobrança, disparo, aviso e publicação.

### 4.4 Configuração

- Configuração de ambiente é validada na subida. Faltou variável obrigatória, o processo não sobe.
- Segredo vem de cofre ou variável de ambiente do provedor. Segredo nunca entra no repositório, no log, na tela ou no pacote do navegador.
- Regra de negócio que muda sem deploy não é variável de ambiente. É variável editável governada no banco.
- Feature flag é variável editável com dono, prazo e critério de remoção. Flag eterna é dívida registrada.

## 5. Erro

### 5.1 Taxonomia

| Classe | Exemplo | Resposta |
|---|---|---|
| Validação | Campo faltando, valor fora da faixa | 400 ou 422, campo e código, sem retry |
| Autenticação | Sessão vencida, MFA pendente | 401, pede login ou MFA |
| Permissão | Cliente tentando ler lead de outro | 403 ou 404 conforme vazamento, log de auditoria |
| Conflito | Versão velha, chave de idempotência repetida com corpo diferente | 409, mostra estado atual |
| Regra de negócio | Disparo sem consentimento, gasto acima do teto | 422 com código estável e próximo passo |
| Provedor externo | Meta fora, Google com limite, gateway lento | Retry com backoff quando seguro, senão fila morta com alerta |
| Interno | Falha inesperada | 500 genérico para fora, detalhe no log com correlação |

### 5.2 Regras

- Erro de domínio tem código estável em caixa alta com sublinhado, por exemplo `LEAD_SEM_CONSENTIMENTO`, `VARIAVEL_SEM_APROVACAO`, `TETO_DE_MIDIA_EXCEDIDO`.
- Mensagem para usuário é em português claro, diz o que aconteceu e qual é o próximo passo. Sem código de pilha, sem nome de tabela, sem segredo.
- Retry só onde repetir é seguro: leitura, webhook idempotente, job idempotente e provedor com chave de idempotência. Cobrança e disparo sem idempotência não repetem no escuro.
- Backoff exponencial com jitter, teto de tentativas e fila morta visível na administração.
- Erro repetido vira alerta por taxa, não por cada ocorrência solta.

## 6. Log, métrica e auditoria no código

- Logger único do pacote `observability`. `console.log` solto é proibido em produção.
- Todo log carrega correlação, serviço, ambiente e, quando houver, usuário, cliente e job.
- Dado pessoal em log é mínimo. Telefone e email aparecem mascarados quando o log precisa identificar sem expor.
- Métrica nasce junto com o fluxo: contador, duração e resultado. Fluxo crítico sem métrica não está pronto.
- Auditoria é chamada explícita no caso de uso sensível, gravada na mesma transação quando possível.
- Trace atravessa HTTP, fila e integração com o mesmo identificador.

## 7. Segurança no código

1. Autenticação e permissão no servidor, sempre. Esconder botão não é permissão.
2. Consulta ao banco sempre com escopo de cliente. Teste prova que cliente A não lê cliente B.
3. Row Level Security no Postgres como segunda trava, com usuário de banco sem poder de furar a política.
4. Saída para HTML escapada pelo framework. HTML cru de usuário ou de IA é proibido sem sanitização aprovada.
5. Upload valida tipo real do arquivo, tamanho, dono e destino. Arquivo servido por URL assinada curta.
6. URL externa buscada pelo servidor passa por lista de destino permitido e proteção contra SSRF.
7. Webhook valida assinatura, horário e replay antes de processar.
8. Token de integração criptografado em repouso, com escopo mínimo e rotação.
9. Dependência nova exige motivo, licença conferida, tamanho e manutenção. Biblioteca abandonada não entra.
10. Segredo vazado é incidente: revoga, rotaciona, audita uso e registra.

## 8. Teste

### 8.1 Pirâmide

| Nível | O que prova | Ferramenta proposta |
|---|---|---|
| Unitário | Regra pura: preço, herança de variável, sinal quente, SLA, permissão | Vitest |
| Integração | API com banco efêmero, fila falsa ou real isolada, webhook assinado | Vitest com banco de teste |
| Contrato | Formato de integração externa e de saída de IA | Esquema e fixture versionada |
| Ponta a ponta | Fluxo clicável na tela: login, CRM, lead quente, variável, cobrança em modo teste | Playwright |
| Visual | Tela igual à imagem aprovada, sem regressão grosseira | Captura comparada com tolerância registrada |
| Carga | Webhook, fila e leitura do CRM sob volume esperado | Ferramenta de carga antes de campanha grande |

### 8.2 Regras de teste

- Correção de bug nasce com teste que falha antes e passa depois.
- Regra de dinheiro, permissão, consentimento, opt-out, variável e lead quente exige teste unitário e de integração.
- Teste não chama provedor real. Provedor é falso com fixture do contrato real, sem segredo e sem dado pessoal.
- Dado de teste é fictício e realista: película em Belo Horizonte, refrigeração em cidade quente, cliente com foto e logo fictícios marcados como teste.
- Teste instável é tratado como falha. Desligar teste para passar pipeline exige registro, dono e prazo.
- Cobertura é sinal, não meta cega. Módulo crítico tem cobertura alta de regra. Tela simples não precisa de teste unitário de cada botão se o fluxo ponta a ponta cobre.

### 8.3 QA guardião

Antes de entregar frente ou fluxo:

1. Lista mestra congelada com todas as fontes: pedido, imagem, regra, tela, API, banco e integração.
2. Cada item fecha com teste clicável na tela e prova no servidor, dado gravado e relido.
3. Auditor diferente de quem codou confere.
4. Parcial nunca conta como pronto. Matriz com sim, parcial e não, evidência por item.
5. Teto de voltas, tempo e custo definido antes. Não zerou no teto, para, relata e pede decisão.
6. Front só vai para Thomas se estiver igual à experiência de referência e à imagem aprovada. Pior que a referência não manda, diz que não conseguiu.

## 9. Front no código

- Imagem primeiro: visão visual completa aprovada internamente antes de construir, salvo pedido de aprovação de Thomas.
- Design system por token: cor, fonte, espaçamento, raio, sombra e estado. Valor solto repetido vira token.
- Componente com estado completo: carregando, vazio, erro, sucesso, sem permissão e fora do horário de suporte.
- Acessibilidade: foco visível, teclado, rótulo, contraste e alvo de toque adequado no celular.
- CRM do cliente pensado para celular e pressa: lead quente no topo, nome grande, botão de WhatsApp, etapa e próximo passo em uma ação.
- Número grande, uma ação por vez, sem overload. Painel interno pode ser denso onde a operação exige, mas continua legível.
- Foto real do cliente, logo real e cor real quando a peça é do cliente. Mockup marcado como mockup, nunca como real.
- Nenhum preço do serviço do cliente aparece no site público dele. Preço Nyroh aparece só onde a oferta manda.

## 10. API no código

- Rota fina: valida entrada, chama caso de uso, traduz erro, devolve saída. Regra não mora na rota.
- Contrato compartilhado em `api-contract`, com esquema de entrada e saída por rota.
- Versionamento por caminho quando houver quebra: `/api/v1`. Mudança compatível não quebra cliente.
- Paginação por cursor em lista grande. Página por número só em lista pequena e estável.
- Idempotência por cabeçalho em escrita repetível, com registro da resposta.
- Resposta de erro única, conforme o documento de API.
- Rota nova nasce com permissão declarada, teste de permissão e documentação atualizada.

## 11. Banco no código

- Migração versionada, revisada e testada em banco efêmero no pipeline.
- Migração destrutiva em duas fases: primeiro para de usar, depois remove, com backup e janela registrada.
- Consulta crítica tem índice provado por plano de execução em volume realista.
- N mais um é bug. Lista com relação usa junção ou carga em lote.
- JSONB só onde a forma varia de verdade, como valor de variável e evento bruto. Campo de negócio estável é coluna tipada.
- Constraint no banco para invariante que não pode furar: único, chave estrangeira, faixa e estado válido.

## 12. Fila e job no código

| Fila | Job | Prioridade |
|---|---|---|
| `webhook` | Processar evento de Meta, Google e pagamento | Alta |
| `lead-quente` | Classificar sinal e avisar | Alta |
| `disparo` | Enviar lote aprovado respeitando limite e janela | Média, com teto por cliente e por número |
| `midia` | Sincronizar campanha, métrica e publicação | Média |
| `ia` | Resumo, rascunho, diagnóstico | Baixa ou média conforme espera do usuário |
| `relatorio` | Gerar relatório e exportação | Baixa |
| `email` | Convite, aviso, recibo | Média |
| `manutencao` | Limpeza, retenção, reconciliação | Baixa, fora do pico |

Regras:

- Job é idempotente ou declara por que não é e qual trava impede repetição.
- Job guarda tentativa, erro, próximo retry e dono do dado.
- Fila morta tem tela, alerta e reprocessamento manual aprovado.
- Limite por cliente, por número e por provedor evita um cliente derrubar os outros.
- Disparo respeita consentimento, opt-out, template aprovado, janela e horário. Fora de padrão exige aprovação registrada antes do job existir.

## 13. IA no código

- Prompt é variável governada ou arquivo versionado com teste, nunca texto solto escondido em função.
- Saída estruturada com esquema. Texto livre de IA não vira fato sem validação.
- Contexto mínimo: só o cliente, a conversa e a regra necessários. Nunca dado de outro cliente.
- Custo, modelo, versão do prompt, entrada resumida e saída validada ficam registrados para auditoria, sem segredo.
- Avaliação com conjunto de casos: lead quente de película, lead frio, objeção de preço, pedido de visita, opt-out e conversa ambígua. Mudança de prompt ou modelo roda a avaliação antes de ativar.
- IA sugere, humano aprova onde a regra manda: envio fora de padrão, preço, promessa, fechamento e gasto.
- Falha de IA degrada com regra determinística simples e aviso honesto, nunca com invenção.

## 14. Revisão, branch e entrega

- Branch curta por tarefa, com nome do assunto. Produção só recebe código revisado e com pipeline verde.
- Revisão por pessoa diferente de quem codou em mudança sensível: dinheiro, permissão, variável, disparo, integração e migração.
- Commit pequeno e legível, mensagem que diz o porquê.
- Pull request com lista mestra, evidência de teste, captura de tela quando há front e risco declarado.
- Deploy com versão, commit, migração e responsável registrados. Deploy manual sem registro é proibido.
- Rollback ensaiado: voltar artefato e, se houver migração, plano de correção para frente.

## 15. Definição de pronto

Uma entrega só está pronta quando:

1. Regra escrita e variável governada onde a regra muda sem deploy.
2. Permissão declarada e testada, incluindo cliente não lendo outro cliente.
3. Teste unitário da regra e teste de integração do fluxo.
4. Teste clicável na tela quando há tela, com captura conferida contra a imagem.
5. Prova no servidor: dado gravado, relido e auditado.
6. Log, métrica, erro e alerta do fluxo ligados.
7. Documentação atualizada no mesmo pacote.
8. Auditor diferente conferiu e a matriz zerou sim, restando só decisão externa com dono marcado.
9. Sem travessão gigante em texto visível, sem promessa proibida e sem preço indevido em site de cliente.
10. Backup e restore considerados quando a mudança toca dado crítico.

Parcial é relatado como parcial, com evidência e próximo passo. Nunca como pronto.
