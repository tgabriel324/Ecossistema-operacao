# Arquitetura e stack

## 1. Escopo deste documento

Este documento define a arquitetura técnica proposta do sistema Nyroh.

Produto de referência:

- Assinatura principal de R$ 1.000 por mês.
- Serviços incluídos: social media, site, SEO, GEO, Meta Ads, Google Ads e CRM.
- Downsell de R$ 380, com escopo menor e registrado em contrato.
- Nichos iniciais: película de controle solar e refrigeração e climatização.
- Contexto comercial: preparação para a demanda de verão e para o cenário El Niño em 2027, sem promessa de resultado, sem promessa de primeiro lugar, sem promessa de nota mínima e sem promessa de citação em IA.
- Suporte humano de segunda a sábado, das 8h às 18h, horário de Brasília.
- Vitor opera o disparo e a captação.
- Thomas é o closer e decide preço fora de padrão, fechamento, gasto, envio fora de padrão e exceção comercial.
- O cliente entra no CRM, vê os leads dele, atende, marca etapa e recebe aviso de lead quente gerado pela IA com regra auditável.
- Tudo que muda sem recodificar é variável editável, com versão, aprovação, teste e histórico.
- Três camadas: mãe, nicho e cliente. A mãe define o padrão. O nicho especializa. O cliente instancia e só sobrescreve o que a permissão dele permite.

Este documento não altera oferta, preço, promessa nem regra comercial. Ele traduz a operação em sistema construível, testável e operável.

## 2. Princípios de arquitetura

1. Fonte única de verdade no banco transacional. Planilha, print e memória de conversa não são fonte de verdade.
2. Monólito modular primeiro, microsserviço só com prova de gargalo. Escala por fila, cache e leitura, não por fragmentação prematura.
3. Assíncrono por padrão para disparo, webhook, IA, mídia, relatório e integração externa. Síncrono só para leitura e escrita curta do usuário logado.
4. Idempotência em toda escrita que pode repetir: webhook, disparo, cobrança, aviso de lead quente e publicação.
5. Multi-tenant por cliente desde o primeiro dia, com isolamento no banco e na aplicação. Um cliente nunca lê dado de outro.
6. Variável editável versionada em vez de constante escondida no código. Preço, texto, horário, limite, etapa, regra de lead quente e template vivem como dado governado.
7. Agente de IA é usuário de serviço com permissão fina, teto, log e aprovação humana onde a regra exige. IA não fecha negócio, não gasta, não apaga e não envia fora de padrão sozinha.
8. Observabilidade desde o primeiro deploy: log estruturado, métrica, trace, alerta e auditoria de negócio.
9. Backup só conta depois de restore testado. Backup sem restore é hipótese.
10. Segurança por padrão: menor privilégio, MFA para interno, segredo fora do código, criptografia em trânsito e em repouso.

## 3. Diagrama de contexto

```mermaid
flowchart TB
  Thomas[Thomas, dono e closer]
  Vitor[Vitor, disparo e captação]
  Equipe[Equipe interna Nyroh]
  Cliente[Cliente Nyroh, dono e equipe dele]
  Lead[Lead do cliente]
  Nyroh[Sistema Nyroh]
  Meta[Meta, WhatsApp API oficial, Instagram, Meta Ads]
  Google[Google, Ads, Perfil da Empresa, Search Console, Analytics]
  Pagamento[Gateway de pagamento]
  IA[Provedores de IA]
  Email[Email transacional]
  Thomas --> Nyroh
  Vitor --> Nyroh
  Equipe --> Nyroh
  Cliente --> Nyroh
  Lead --> Meta
  Meta --> Nyroh
  Nyroh --> Meta
  Nyroh --> Google
  Google --> Nyroh
  Nyroh --> Pagamento
  Pagamento --> Nyroh
  Nyroh --> IA
  Nyroh --> Email
```

Leitura do diagrama:

- Thomas, Vitor, equipe e cliente usam o mesmo sistema com permissões diferentes.
- Lead não loga. Lead conversa por canal externo, em geral WhatsApp, e o sistema registra a conversa no CRM do cliente certo.
- Meta e Google são integrações externas com webhook, limite de taxa e risco de bloqueio. Nenhuma regra crítica pode depender de uma única chamada síncrona a eles.
- Pagamento confirma por webhook assinado. Tela de sucesso não confirma pagamento.
- IA recebe só o contexto mínimo necessário, sem segredo, sem dado de outro cliente e sem permissão de escrita direta fora da API interna.

## 4. Diagrama de contêineres

```mermaid
flowchart LR
  subgraph ClienteWeb[Navegador e celular]
    Web[Web app Next.js, área interna e CRM do cliente]
    SiteCliente[Sites públicos dos clientes]
  end
  subgraph Borda[Borda]
    CDN[CDN e WAF]
    LB[Balanceador e TLS]
  end
  subgraph Aplicacao[Aplicação]
    API[API HTTP, monólito modular]
    Worker[Workers de fila]
    Scheduler[Agendador]
    Realtime[Tempo real, aviso de lead quente]
  end
  subgraph Dados[Dados]
    PG[(Postgres, fonte de verdade)]
    Redis[(Redis, fila, cache e trava)]
    Objeto[(Armazenamento de objetos, mídia e anexo)]
    Busca[(Busca, fase posterior se provada)]
  end
  subgraph Externo[Externo]
    Meta[Meta]
    Google[Google]
    Pay[Gateway]
    LLM[IA]
  end
  Web --> CDN --> LB --> API
  SiteCliente --> CDN
  API --> PG
  API --> Redis
  API --> Objeto
  Worker --> PG
  Worker --> Redis
  Worker --> Objeto
  Scheduler --> Redis
  API --> Realtime
  Worker --> Meta
  Worker --> Google
  Worker --> Pay
  Worker --> LLM
  Meta -->|webhook| API
  Google -->|webhook ou polling| Worker
  Pay -->|webhook| API
```

## 5. Diagrama ASCII de fluxo crítico, lead quente

```text
Lead manda mensagem no WhatsApp
        |
        v
Meta chama webhook da Nyroh
        |
        v
API valida assinatura, grava evento bruto, responde 200 rápido
        |
        v
Fila: processar evento
        |
        v
Worker identifica cliente, conversa e lead, grava mensagem
        |
        v
Motor de regra e IA classificam sinal com versão da regra registrada
        |
        +---- sinal fraco ----> CRM atualiza, sem aviso urgente
        |
        +---- sinal quente ---> cria alerta, aviso no CRM, push e email se configurado
                                      |
                                      v
                             Cliente ou Thomas age no CRM
                                      |
                                      v
                             Etapa, valor, próximo passo e histórico gravados
```

Regras deste fluxo:

- Webhook nunca espera IA. Webhook grava e enfileira.
- Classificação quente precisa guardar regra, versão, evidência e horário. Sem evidência, não é quente, é palpite.
- Aviso repetido do mesmo lead dentro da janela configurada é deduplicado por chave de idempotência.
- Fora do suporte seg a sáb 8h a 18h, o aviso fica registrado e a fila de atendimento mostra o próximo horário útil. Urgência comercial não vira promessa de atendimento fora do horário contratado.

## 6. Stack exata proposta

Aviso de governança: todas as versões abaixo são decisão técnica proposta, a travar no lockfile na criação do repositório e a atualizar por processo controlado. Nenhuma versão abaixo é fato de produção até existir lockfile, imagem e deploy registrados. Troca de versão maior exige teste, nota de mudança e aprovação técnica registrada.

### 6.1 Linguagem e runtime

| Peça | Versão proposta | Justificativa |
|---|---|---|
| Node.js | 22 LTS | LTS estável, suporte longo, ecossistema maduro, desempenho suficiente para API e worker. Travar em arquivo de versão do runtime e na imagem. |
| TypeScript | 5.x, travado no lockfile | Tipo estático reduz erro de contrato entre front, API, worker e integração. Modo estrito ligado. |
| Gerenciador de pacotes | pnpm 9.x ou 10.x, travado por campo packageManager | Instalação rápida, monorepo com workspace, lockfile único. |
| Formato de módulo | ESM | Padrão atual do Node, evita mistura de sistemas de módulo. |

### 6.2 Front e API

| Peça | Versão proposta | Justificativa |
|---|---|---|
| Next.js | 15.x, App Router, travado no lockfile | Uma base para área interna, CRM do cliente e páginas públicas, com renderização no servidor onde ajuda SEO e velocidade. |
| React | 19.x, conforme compatibilidade do Next.js travado | Componente, formulário e estado de interface maduros. Versão segue o Next.js, nunca solta. |
| Tailwind CSS | 4.x, travado no lockfile | Velocidade de construção com design system próprio por token. Cor e espaçamento vêm de token, não de valor solto. |
| Componentes | Biblioteca própria sobre primitivas acessíveis, por exemplo Radix UI travado | Acessibilidade, foco, teclado e diálogo corretos sem reinventar. Visual é Nyroh, não tema genérico. |
| Validação | Zod 3.x ou 4.x, travado | Mesmo esquema valida entrada da API, formulário e variável editável. |
| Formulário | React Hook Form travado, se provar ganho | Só entra se reduzir código repetido. Formulário simples pode ser nativo com Zod. |
| Gráfico | Biblioteca leve travada, escolha no início do front | Relatório precisa de número grande e leitura rápida. Gráfico pesado sem necessidade fica fora. |

Regra de front: imagem primeiro, depois código seguindo a imagem. Front claro, limpo, número grande, uma ação por vez. CRM do cliente prioriza lead quente, próximo passo e botão de ação, não painel cheio de gráfico.

### 6.3 Back, fila e tempo real

| Peça | Versão proposta | Justificativa |
|---|---|---|
| API | Route Handlers do Next.js para HTTP e serviço de domínio separado em pacote interno | Começa simples, sem segundo servidor para manter. Domínio fora da rota permite testar sem HTTP e reutilizar no worker. Se a API crescer além do Next.js, extrai para serviço Node próprio mantendo contrato. |
| Fila | BullMQ sobre Redis, versão travada | Fila madura em Node, retry com backoff, atraso, prioridade e job repetível. |
| Redis | 7.x gerenciado | Fila, cache curto, trava distribuída, limite de taxa e deduplicação. Redis não é fonte de verdade. |
| Tempo real | Server-Sent Events primeiro, WebSocket só com prova | Aviso de lead quente é servidor para cliente. SSE é mais simples, reconecta e passa por proxy com menos atrito. |
| Agendamento | Job repetível da fila mais registro no banco | Agendador sem registro no banco vira fantasma. Toda execução agendada grava início, fim e resultado. |
| Email transacional | Provedor com domínio autenticado, SPF, DKIM e DMARC | Convite, recuperação de senha, recibo e aviso. Email de marketing é outro fluxo, com consentimento próprio. |

### 6.4 Banco e dados

| Peça | Versão proposta | Justificativa |
|---|---|---|
| Postgres | 16 ou 17 gerenciado, travado por ambiente | Relacional, transação, constraint, índice, JSONB onde faz sentido, Row Level Security e extensão madura. |
| ORM e migração | Drizzle ORM travado, migração SQL versionada | SQL visível, tipo gerado, migração revisável. Alternativa aceitável é Prisma, mas a escolha é uma só e fica registrada. Não usar dois ORM. |
| Pool de conexão | PgBouncer ou pool do provedor gerenciado | Worker e API abrem muitas conexões. Pool evita derrubar o banco. |
| Objetos | S3 compatível, com versionamento e URL assinada curta | Foto do cliente, logo, PDF, áudio e anexo fora do banco. Banco guarda metadado, dono, hash e permissão. |
| Busca | Postgres com índice de texto primeiro | Busca de lead, conversa e cliente começa no Postgres. Motor de busca separado só com prova de volume e latência. |
| Cache | Redis com TTL curto e invalidação explícita | Configuração resolvida, permissão e leitura quente. Cache nunca guarda verdade sem versão. |

### 6.5 Integrações

| Integração | Uso | Regra |
|---|---|---|
| WhatsApp API oficial da Meta | Disparo aprovado, conversa, template, janela de 24h | Só número e BM autorizados. Template aprovado. Opt-out respeitado. Bloqueio gera plano B registrado, nunca contorno que viole termo da plataforma. |
| Meta Ads e Instagram | Campanha, criativo, métrica, publicação social | Token por cliente com menor escopo, expiração monitorada, gasto com teto e aprovação. |
| Google Ads | Campanha de busca local, conversão, custo | Verba do cliente separada da mensalidade Nyroh. Medição antes de religar campanha. |
| Google Perfil da Empresa | Presença local, avaliação, foto, horário | Sem review gating. Nunca segurar avaliação baixa fora do Google. |
| Search Console e Analytics | SEO, GEO e medição de site | Leitura para relatório e decisão. Dado de relatório guarda fonte e data da coleta. |
| Gateway de pagamento | Assinatura R$ 1.000, downsell R$ 380, cobrança, estorno | Webhook assinado confirma. Cartão nunca passa pelo servidor Nyroh. |
| IA | Classificação, resumo, rascunho, diagnóstico | Saída estruturada validada por esquema, custo por chamada registrado, dado mínimo, revisão humana onde a regra manda. |
| DataStorm ou ferramenta de disparo vigente | Captação operada por Vitor enquanto for o canal aprovado | O sistema Nyroh registra lead, consentimento, lote, texto e resultado. Ferramenta externa não vira fonte de verdade do CRM. |

### 6.6 Qualidade e operação

| Peça | Versão proposta | Justificativa |
|---|---|---|
| Teste unitário e integração | Vitest travado | Rápido, TypeScript nativo, bom para domínio e API. |
| Teste de ponta a ponta | Playwright travado | Teste clicável na tela, prova de fluxo real, captura para QA. |
| Lint e formato | ESLint e Prettier travados, ou Biome travado, um só caminho | Padrão único, sem debate por arquivo. |
| Contêiner | Docker, imagem Node LTS enxuta, usuário sem root | Mesmo artefato em teste e produção. |
| Infraestrutura como código | Terraform ou Pulumi, escolha única registrada | Ambiente reproduzível, mudança revisável. Clique manual em produção é exceção registrada. |
| CI | Pipeline no provedor do repositório | Instala pelo lockfile, roda tipo, lint, teste, migração em banco efêmero e build. |
| Erro e log | Coletor de erro e log estruturado, por exemplo Sentry e provedor de log | Erro com contexto, sem segredo e sem dado pessoal desnecessário. |
| Métrica e trace | OpenTelemetry | Trace de requisição, job e integração com o mesmo identificador de correlação. |

## 7. Hospedagem proposta

Decisão proposta, a confirmar por custo, região e conta existente antes do primeiro deploy pago. Gastar dinheiro exige aprovação específica de Thomas na hora.

### 7.1 Ambientes

| Ambiente | Uso | Dado |
|---|---|---|
| Local | Desenvolvimento | Dado fictício ou anonimizado. Nunca cópia crua de produção. |
| Teste | QA, homologação, auditor diferente de quem codou | Dado fictício realista, integração em modo teste. |
| Produção | Cliente real, dinheiro real, lead real | Dado real, acesso mínimo, backup e alerta ligados. |

Regras:

- Produção, teste e local têm banco, Redis, objeto, segredo e domínio separados.
- Migração roda em teste antes de produção, com a mesma versão do código.
- Deploy em produção é artefato imutável com versão, commit e migração registrados.
- Rollback de código é voltar o artefato. Rollback de banco é migração corretiva para frente, salvo restore de desastre aprovado.

### 7.2 Topologia de produção, fase inicial

```text
DNS e TLS
   |
CDN e WAF
   |
Balanceador
   +-- Web e API, 2 instâncias mínimas atrás do balanceador
   +-- Worker, 1 a N instâncias por fila
   +-- Agendador, 1 líder com trava no Redis e registro no banco
Postgres gerenciado com réplica ou backup contínuo conforme provedor
Redis gerenciado com persistência adequada à fila
Objetos S3 compatível com versionamento
Coletor de log, métrica, trace e erro fora da instância
```

Justificativa: duas instâncias web evitam queda em deploy e falha de uma máquina. Worker escala por fila sem escalar a web. Banco gerenciado reduz risco operacional de uma equipe pequena.

### 7.3 Região e latência

- Preferir região próxima do Brasil quando o provedor oferecer, por latência e por leitura simples de LGPD.
- Se a região for fora do Brasil, registrar base legal, contrato do provedor, transferência internacional e aviso na política de privacidade.
- Site público de cliente pode ficar em CDN global. CRM e API priorizam consistência e latência de escrita.

### 7.4 Escala por fase

| Fase | Sinal para escalar | Ação |
|---|---|---|
| Inicial | Dezenas de clientes | Monólito modular, 2 web, worker separado, Postgres gerenciado pequeno com pool. |
| Crescimento | Fila atrasando, leitura pesada, relatório lento | Mais worker por fila, índice, cache, réplica de leitura para relatório. |
| Volume alto | Webhook e disparo dominando, IA cara, busca lenta | Fila por prioridade e por cliente, limite por tenant, busca dedicada se provada, partição de tabela de evento e mensagem. |
| Fragmentação | Um módulo com escala e risco muito diferentes do resto | Extrair só esse módulo, com contrato e teste de contrato. Não fragmentar por moda. |

## 8. Autenticação, sessão e MFA

### 8.1 Quem loga

- Thomas: dono, acesso total interno, MFA obrigatório.
- Vitor: disparo e captação, acesso ao que a função exige, MFA obrigatório.
- Equipe interna: papel por função, MFA obrigatório.
- Cliente dono: administra o negócio dele, convida a equipe dele, vê financeiro do contrato dele.
- Equipe do cliente: atende lead e atualiza CRM dentro do negócio dela.
- Agente de IA: usuário de serviço, sem login humano, token de serviço com escopo, teto e expiração curta.
- Lead: não loga.

### 8.2 Método

- Email e senha forte com hash moderno, por exemplo Argon2id, ou provedor de identidade gerenciado com o mesmo nível de controle. A escolha é única e registrada.
- MFA por aplicativo autenticador TOTP para todo usuário interno. Código de recuperação de uso único, guardado com hash.
- MFA para cliente dono obrigatório sem exceção, e reforçado em ação sensível: trocar email, convidar administrador, ver contrato e trocar forma de pagamento.
- Sessão com cookie seguro, HttpOnly, SameSite, expiração curta para interno e renovação controlada. Sessão revogável no servidor.
- Recuperação de senha por link de uso único, curto, com invalidação das outras sessões após a troca.
- Trava progressiva contra tentativa repetida, com registro e alerta. Sem revelar se o email existe.
- Convite por link assinado, com papel, cliente, expiração e aceite registrado.

### 8.3 Autorização

- Permissão é papel mais escopo: interno Nyroh, cliente específico, nicho ou mãe.
- Toda rota declara permissão exigida. Rota sem declaração falha no teste.
- Banco aplica Row Level Security como segunda trava. Aplicação filtra e banco confirma.
- Ação sensível exige confirmação e, quando aplicável, MFA recente: apagar, exportar dado, trocar permissão, aprovar variável de preço, aprovar disparo em lote e fechar contrato.
- Impersonação de cliente por suporte só com motivo, tempo curto, banner visível, log completo e proibição de ação financeira. Sem impersonação silenciosa.

## 9. Backup, restore e desastre

### 9.1 O que entra no backup

- Postgres: backup automático diário e recuperação por ponto no tempo quando o provedor oferecer.
- Objetos: versionamento ligado, regra de retenção e cópia para outro local quando o custo aprovar.
- Configuração e infraestrutura como código no repositório.
- Segredo em cofre do provedor, com rotação. Segredo não entra em backup de arquivo solto.
- Fila Redis não é backup de verdade. Job importante tem registro no Postgres e pode ser recriado.

### 9.2 Metas propostas

| Item | Meta proposta |
|---|---|
| RPO, perda máxima de dado | Até 15 minutos com recuperação por ponto no tempo, ou até 24h se só houver backup diário, com o risco escrito e aceito. |
| RTO, tempo para voltar | Até 4h para falha de aplicação, até 24h para desastre de provedor, com comunicação ao cliente. |
| Retenção de backup de banco | 7 diários, 4 semanais e 3 mensais, ajustável por custo e obrigação legal. |
| Teste de restore | Mensal em ambiente isolado, com prova registrada. |
| Teste de desastre | Trimestral, mesa de exercício com dono e tempo medido. |

### 9.3 Procedimento de restore

1. Declarar incidente, dono e horário.
2. Parar escrita se houver risco de corromper mais.
3. Escolher ponto de restore e registrar motivo.
4. Restaurar em ambiente isolado primeiro.
5. Rodar conferência: contagem de cliente, contrato, lead, mensagem, cobrança e variável ativa.
6. Rodar teste clicável mínimo: login interno, login cliente, CRM, lead quente e cobrança em modo teste.
7. Apontar produção, comunicar, monitorar erro e fila.
8. Registrar o que foi perdido, quem foi afetado e o que muda para não repetir.

## 10. Observabilidade

### 10.1 Log

- Log estruturado em JSON: horário, nível, serviço, ambiente, identificador de correlação, usuário ou serviço, cliente quando houver, ação, resultado e duração.
- Nunca logar senha, token, código MFA, cartão, segredo ou corpo inteiro de mensagem sem necessidade. Mensagem de lead é dado pessoal e fica no banco com permissão, não espalhada em log.
- Erro de integração guarda provedor, código, tentativa e próximo retry, sem segredo.

### 10.2 Métrica de sistema

- Requisição por rota, latência p50, p95 e p99, erro 4xx e 5xx.
- Fila: tamanho, idade do job mais velho, sucesso, falha, retry e job morto.
- Banco: conexão, consulta lenta, trava, tamanho e réplica quando houver.
- Redis: memória, conexão e evicção.
- Worker: tempo por tipo de job e custo de IA por cliente e por nicho.

### 10.3 Métrica de negócio

- Lead novo, lead quente, tempo até primeiro atendimento, etapa, proposta, fechamento e perda com motivo.
- Disparo: lote, enviado, entregue, lido, respondido, opt-out, bloqueio e custo.
- Cliente: ativo R$ 1.000, downsell R$ 380, inadimplente, cancelado, renovação e suporte dentro e fora do horário.
- Variável: versão ativa, aprovação pendente, teste em andamento e reversão.
- Suporte seg a sáb 8h a 18h: fila, primeira resposta, resolução e estouro de SLA.

### 10.4 Alerta

| Alerta | Severidade | Ação |
|---|---|---|
| API fora ou erro 5xx acima do limiar | Crítica | Plantão interno, página de estado interna, comunicação se afetar cliente. |
| Webhook falhando ou fila velha | Alta | Pausar retry cego, ver provedor, reprocessar com idempotência. |
| BM, número ou conta de anúncio bloqueado | Alta | Plano B de canal, aviso a Thomas e Vitor, nenhum contorno contra termo da plataforma. |
| Cobrança falhando em massa | Alta | Conferir gateway, não cancelar cliente por falha do provedor sem regra aprovada. |
| Backup falhou ou restore não testado no prazo | Alta | Corrigir no mesmo dia útil, registrar risco. |
| Custo de IA acima do teto do cliente ou do dia | Média | Cortar job não essencial, revisar prompt e regra. |
| Lead quente sem atendimento dentro da janela | Média | Aviso no CRM e fila de suporte no horário útil. |

### 10.5 Auditoria de negócio

Auditoria é diferente de log técnico. Auditoria responde quem fez o quê, quando, em qual cliente, com qual valor antes e depois e com qual aprovação. Entram em auditoria: login sensível, permissão, variável, preço, contrato, disparo em lote, envio fora de padrão, exportação, apagamento, impersonação e decisão de IA que gera aviso ou rascunho aprovado.

## 11. Módulos do sistema

| Módulo | Responsabilidade | Não faz |
|---|---|---|
| Identidade e permissão | Usuário, papel, convite, MFA, sessão, escopo | Não decide regra comercial. |
| Camadas e variáveis | Mãe, nicho, cliente, variável, versão, aprovação, teste, histórico | Não envia mensagem nem cobra. |
| Cliente e contrato | Negócio, plano R$ 1.000, downsell R$ 380, vigência, renovação, cancelamento | Não guarda cartão. |
| Captação e disparo | Lista, consentimento, lote, template, envio, resultado, opt-out, bloqueio | Não fecha venda. |
| CRM e conversa | Lead, conversa, mensagem, etapa, tarefa, próximo passo, lead quente | Não inventa sinal sem evidência. |
| Site, SEO e GEO | Site do cliente, página, conteúdo, medição, presença local | Não promete posição nem citação. |
| Social e mídia | Calendário, criativo, publicação, Meta Ads, Google Ads, verba e métrica | Não gasta acima do teto aprovado. |
| Financeiro | Cobrança, fatura, pagamento, inadimplência, estorno, repasse quando houver | Não transfere dinheiro sem aprovação e regra. |
| Suporte | Chamado, SLA seg a sáb 8h a 18h, base de ajuda, escalação | Não promete atendimento fora do horário contratado. |
| IA e agentes | Classificação, resumo, rascunho, diagnóstico, custo, avaliação | Não aprova a própria saída onde humano é exigido. |
| Relatório | Número do cliente, da operação e do nicho, com fonte e período | Não mistura dado de cliente sem permissão. |
| Integração | Token, webhook, sincronização, limite, erro e plano B | Não esconde falha de provedor. |
| Administração | Configuração interna, auditoria, saúde do sistema | Não vira atalho para furar permissão. |

## 12. Três camadas na arquitetura

```text
Camada mãe
  padrão Nyroh: oferta, preço base, texto base, regra de qualidade, permissão, SLA
        |
        v
Camada nicho
  película: dor, prova, foto, termo de busca, objeção, sazonalidade de verão
  refrigeração: dor, prova, foto, termo de busca, objeção, manutenção e instalação
        |
        v
Camada cliente
  logo, foto real, cidade, bairro, telefone, horário, serviço, preço do cliente, equipe
```

Regras:

- Resolução de variável: cliente vence nicho, nicho vence mãe, quando a variável permite sobrescrita naquele nível.
- Variável travada na mãe não pode ser sobrescrita no cliente. Exemplo: promessa proibida, regra de opt-out e exigência de MFA interno.
- Toda resolução guarda origem: valor veio da mãe, do nicho ou do cliente, com versão de cada nível.
- Mudança na mãe não reescreve histórico do cliente. Ela cria nova versão e passa por aprovação e teste antes de virar ativa para quem herda.
- Nicho novo entra como pacote de variáveis, telas e regras, não como cópia do sistema.

## 13. Variável editável, versão, aprovação, teste e histórico

Toda variável governada tem: chave, nome legível, tipo, valor, camada dona, escopo, quem pode editar, quem aprova, estado, versão, teste exigido, vigência e histórico.

Estados: rascunho, em revisão, aprovada, em teste, ativa, substituída, revertida, arquivada.

Fluxo:

1. Autor cria rascunho a partir da versão ativa.
2. Sistema valida tipo, faixa, texto proibido, travessão gigante, promessa proibida e impacto.
3. Aprovador diferente do autor aprova quando a variável é sensível: preço, promessa, texto de disparo, regra de lead quente, permissão e SLA.
4. Teste roda em escopo pequeno: cliente piloto, nicho piloto ou percentual, com critério de sucesso escrito antes.
5. Ativação registra quem, quando, para quem e com qual versão anterior.
6. Histórico permite voltar para a versão anterior com um clique aprovado e registro do motivo.
7. Relatório e auditoria sempre mostram a versão que estava ativa no momento do fato.

Exemplos de variável: preço da assinatura, preço do downsell, horário de suporte, texto de abordagem, limite de disparo por lote, janela de deduplicação de lead quente, limiar de sinal quente, etapa do CRM, template de WhatsApp, verba máxima de mídia por cliente e tempo de SLA.

## 14. Segurança na arquitetura

- TLS em tudo, HSTS, cookie seguro e cabeçalho de segurança.
- Segredo em cofre, rotação, menor escopo e expiração. Token de cliente separado por cliente e por provedor.
- Criptografia em repouso no banco, objeto e backup.
- Dado pessoal minimizado, finalidade registrada, retenção definida e direito do titular atendido conforme LGPD.
- Exportação com permissão, registro, arquivo expirável e marca de quem exportou.
- Apagamento com regra legal: anonimiza quando precisa manter prova financeira ou contratual, apaga quando a lei e o contrato permitem.
- Dependência com varredura de vulnerabilidade, lockfile e atualização controlada.
- Upload com tipo permitido, tamanho máximo, antivírus quando houver risco e nome de arquivo gerado pelo sistema.
- Proteção contra injeção, XSS, CSRF, SSRF e abuso de taxa em rota pública e webhook.

## 15. Decisões abertas que precisam de trava

| Decisão | Dono | Trava |
|---|---|---|
| Provedor de hospedagem, banco, Redis e objeto | Thomas aprova gasto, técnica recomenda | Antes do primeiro deploy pago. |
| Gateway de pagamento e regra de inadimplência | Thomas | Antes de cobrar cliente real. |
| Provedor de IA e teto de custo por cliente | Thomas aprova gasto, técnica mede | Antes de ligar IA em produção. |
| Número, BM e template de WhatsApp por operação | Vitor opera, Thomas aprova lote fora de padrão | Antes de disparo real. |
| ORM final, Drizzle ou Prisma, um só | Técnica | Na criação do repositório, registrado aqui e no lockfile. |
| Provedor de identidade próprio ou gerenciado | Técnica com aprovação de custo | Antes de convidar cliente real. |
| Região de hospedagem e transferência internacional | Thomas com apoio jurídico quando preciso | Antes de dado real em produção. |

Nenhuma decisão aberta acima autoriza construir por cima do vazio. O que está aberto fica marcado como aberto, com dono, e o resto anda sem travar a operação inteira.


## Consolidação pós-auditoria, stack travada como proposta técnica única

Versão exata a travar no lockfile na fundação, sem alternativa paralela: Node 22 LTS, TypeScript 5.7, Next.js 15, React 19, Postgres 17, Redis 7, BullMQ 5, Drizzle ORM, Zod 3, pnpm 9. Provedor de hospedagem, identidade, gateway, IA, e-mail e storage são decisão externa com dono Thomas registrada no arquivo 27, não inventada aqui. MFA cliente dono obrigatório sem exceção.
