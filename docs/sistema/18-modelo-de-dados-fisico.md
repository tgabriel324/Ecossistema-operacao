# Modelo de dados físico

## 1. Escopo e convenções

Este documento define tabelas, campos, tipos, chaves, índices, constraints, migração, retenção e Row Level Security do sistema Nyroh.

Contexto: assinatura de R$ 1.000 por mês, downsell de R$ 380, social, site, SEO, GEO, Meta Ads, Google Ads e CRM, nichos de película e refrigeração, suporte seg a sáb 8h a 18h, Vitor no disparo, Thomas closer, cliente no CRM com aviso de lead quente, variável editável com versão, aprovação, teste e histórico, três camadas mãe, nicho e cliente.

Convenções físicas:

- Banco: Postgres gerenciado, versão proposta a travar por ambiente conforme arquitetura.
- Nome de tabela e coluna em `snake_case`, singular para tabela de entidade quando fizer sentido no padrão escolhido, aplicado sem exceção depois da trava. Neste documento os nomes estão em singular para leitura.
- Chave primária: `uuid` gerado no servidor, salvo tabela de evento de alto volume onde a escolha pode ser `bigint` sequencial com justificativa registrada. UUID evita colisão entre ambiente e não expõe contagem.
- Dinheiro: `bigint` em centavos. R$ 1.000 é `100000`. R$ 380 é `38000`. Moeda em coluna separada, padrão `BRL`.
- Tempo: `timestamptz` em UTC. Data de negócio sem hora é `date`. Horário de suporte guarda fuso em variável e campo de exibição.
- Texto curto: `text` com constraint de tamanho quando houver limite de negócio. Evitar `varchar` sem motivo.
- Estado: `text` com constraint de valores permitidos, ou tipo enumerado do Postgres se a equipe travar essa escolha. Constraint é mais fácil de migrar.
- JSON: `jsonb` só para valor variável, evento bruto e metadado flexível. Campo estável é coluna.
- Exclusão: `deleted_at` para exclusão lógica onde histórico importa. Exclusão física só por retenção, LGPD ou correção aprovada com auditoria.
- Auditoria comum: `created_at`, `updated_at`, `created_by`, `updated_by` quando houver autor humano ou serviço.
- Versão otimista: `version integer` em registro editável concorrente.
- Telefone: formato internacional normalizado em coluna própria, com hash para busca quando precisar proteger. Telefone cru só onde a operação precisa e com permissão.
- Email: normalizado em minúsculas, único onde a regra manda, com verificação separada.

## 2. Diagrama entidade relacionamento resumido

```mermaid
erDiagram
  USUARIO ||--o{ MEMBRO_CLIENTE : participa
  CLIENTE ||--o{ MEMBRO_CLIENTE : tem
  NICHO ||--o{ CLIENTE : especializa
  CLIENTE ||--o{ CONTRATO : assina
  CONTRATO ||--o{ COBRANCA : gera
  COBRANCA ||--o{ PAGAMENTO : recebe
  CLIENTE ||--o{ LEAD : recebe
  LEAD ||--o{ CONVERSA : conversa
  CONVERSA ||--o{ MENSAGEM : contem
  LEAD ||--o{ ALERTA_LEAD_QUENTE : gera
  CLIENTE ||--o{ CAMPANHA : anuncia
  CLIENTE ||--o{ SITE : publica
  CLIENTE ||--o{ CHAMADO_SUPORTE : abre
  VARIAVEL ||--o{ VARIAVEL_VERSAO : versiona
  VARIAVEL_VERSAO ||--o{ VARIAVEL_APROVACAO : aprova
  VARIAVEL_VERSAO ||--o{ VARIAVEL_TESTE : testa
  LOTE_DISPARO ||--o{ ITEM_DISPARO : contem
  CLIENTE ||--o{ LOTE_DISPARO : recebe
```

## 3. Identidade, permissão e camada

### 3.1 `usuario`

| Campo | Tipo | Regra |
|---|---|---|
| `id` | uuid PK | Gerado no servidor |
| `nome` | text | Obrigatório, 2 a 120 caracteres |
| `email` | text | Obrigatório, único entre ativos, normalizado |
| `email_verificado_em` | timestamptz | Nulo até verificar |
| `senha_hash` | text | Hash moderno, nunca senha crua, nulo se login for só por provedor |
| `mfa_ativo` | boolean | Obrigatório para interno |
| `mfa_segredo_cifrado` | text | Cifrado, nunca em log |
| `tipo` | text | `interno`, `cliente`, `servico` |
| `estado` | text | `ativo`, `convidado`, `suspenso`, `desativado` |
| `ultimo_login_em` | timestamptz | Atualizado no login |
| `created_at`, `updated_at`, `deleted_at` | timestamptz | Auditoria e exclusão lógica |

Índices: único parcial em `email` onde `deleted_at is null`. Índice em `estado`.

### 3.2 `papel` e `permissao` e `usuario_papel`

- `papel`: `id uuid PK`, `chave text unique`, `nome text`, `escopo text` com valores `mae`, `nicho`, `cliente`, `interno`, `descricao text`.
- `permissao`: `id uuid PK`, `chave text unique`, por exemplo `crm.lead.ler`, `disparo.lote.aprovar`, `variavel.preco.aprovar`, `financeiro.cobranca.ler`.
- `papel_permissao`: PK composta `papel_id`, `permissao_id`, FK para ambos, `created_at`.
- `usuario_papel`: `id uuid PK`, `usuario_id FK`, `papel_id FK`, `cliente_id FK nulo`, `nicho_id FK nulo`, `concedido_por FK usuario`, `concedido_em`, `revogado_em`, `motivo text`. Único parcial para concessão ativa do mesmo usuário, papel e escopo.

Papéis iniciais: `dono_nyroh` para Thomas, `operador_disparo` para Vitor, `equipe_interna`, `suporte`, `financeiro_interno`, `cliente_dono`, `cliente_equipe`, `agente_ia`.

### 3.3 `sessao` e `convite` e `token_servico`

- `sessao`: `id uuid PK`, `usuario_id FK`, `token_hash text unique`, `mfa_confirmado_em`, `ip_hash text`, `user_agent_resumo text`, `expira_em`, `revogada_em`, `created_at`.
- `convite`: `id uuid PK`, `email text`, `cliente_id FK nulo`, `papel_id FK`, `token_hash text unique`, `expira_em`, `aceito_em`, `convidado_por FK`, `created_at`.
- `token_servico`: `id uuid PK`, `nome text`, `escopo jsonb`, `token_hash text unique`, `teto_custo_centavos bigint`, `expira_em`, `revogado_em`, `ultimo_uso_em`.

### 3.4 `nicho`

| Campo | Tipo | Regra |
|---|---|---|
| `id` | uuid PK |  |
| `chave` | text unique | `pelicula`, `refrigeracao`, futuros |
| `nome` | text | Nome legível |
| `descricao` | text | Dor, oferta e limite do nicho |
| `estado` | text | `ativo`, `piloto`, `arquivado` |
| `created_at`, `updated_at` | timestamptz |  |

### 3.5 `cliente`

Negócio cliente da Nyroh. Não confundir com lead do cliente.

| Campo | Tipo | Regra |
|---|---|---|
| `id` | uuid PK | Tenant principal |
| `nicho_id` | uuid FK nicho | Obrigatório |
| `nome_fantasia` | text | Obrigatório |
| `razao_social` | text | Opcional até contrato |
| `documento_tipo` | text | `cpf`, `cnpj`, nulo |
| `documento_hash` | text | Para conferir sem expor, documento cru cifrado se precisar |
| `cidade` | text | Cidade de atuação |
| `uf` | text | 2 letras, constraint |
| `telefone_principal` | text | Normalizado |
| `whatsapp_principal` | text | Normalizado |
| `email_principal` | text | Normalizado |
| `site_url` | text | URL pública quando existir |
| `logo_objeto_id` | uuid FK objeto | Logo real do cliente |
| `cores_marca` | jsonb | Cor real extraída ou aprovada, com fonte |
| `estado` | text | `prospecto`, `onboarding`, `ativo`, `inadimplente`, `pausado`, `cancelado` |
| `responsavel_nyroh_id` | uuid FK usuario | Dono interno do relacionamento |
| `created_at`, `updated_at`, `deleted_at` | timestamptz |  |

Índices: `nicho_id`, `estado`, `cidade` com `uf`, busca textual em nome.

### 3.6 `membro_cliente`

Liga usuário ao cliente com papel fino.

Campos: `id uuid PK`, `cliente_id FK`, `usuario_id FK`, `papel_id FK`, `estado text`, `convidado_por`, `aceito_em`, `removido_em`, `created_at`, `updated_at`. Único parcial ativo por `cliente_id` e `usuario_id`.

## 4. Variável editável, versão, aprovação, teste e histórico

### 4.1 `variavel`

| Campo | Tipo | Regra |
|---|---|---|
| `id` | uuid PK |  |
| `chave` | text | Único por camada dona e escopo, por exemplo `oferta.preco_assinatura_centavos` |
| `nome` | text | Legível para Thomas e equipe |
| `descricao` | text | O que muda se mexer |
| `tipo_valor` | text | `centavos`, `inteiro`, `decimal`, `texto`, `texto_longo`, `booleano`, `lista`, `objeto`, `horario`, `duracao` |
| `camada_dona` | text | `mae`, `nicho`, `cliente` |
| `nicho_id` | uuid FK nulo | Preenchido quando dona é nicho |
| `cliente_id` | uuid FK nulo | Preenchido quando dona é cliente |
| `permite_sobrescrita_nicho` | boolean |  |
| `permite_sobrescrita_cliente` | boolean |  |
| `sensivel` | boolean | Exige aprovador diferente |
| `exige_teste` | boolean |  |
| `validacao` | jsonb | Faixa, tamanho, padrão, valores permitidos |
| `estado` | text | `ativa`, `arquivada` |
| `created_at`, `updated_at` | timestamptz |  |

Constraint: camada dona combina com FK. Mãe sem nicho e sem cliente. Nicho com nicho e sem cliente. Cliente com cliente.

Índice único: `chave`, `camada_dona`, `nicho_id`, `cliente_id` com tratamento de nulo por índice parcial ou coluna de escopo gerada.

### 4.2 `variavel_versao`

| Campo | Tipo | Regra |
|---|---|---|
| `id` | uuid PK |  |
| `variavel_id` | uuid FK |  |
| `numero_versao` | integer | Único por variável, crescente |
| `valor` | jsonb | Valor validado pelo tipo |
| `estado` | text | `rascunho`, `em_revisao`, `aprovada`, `em_teste`, `ativa`, `substituida`, `revertida`, `arquivada` |
| `autor_id` | uuid FK usuario |  |
| `motivo` | text | Por que mudar |
| `vigente_de` | timestamptz | Nulo até ativar |
| `vigente_ate` | timestamptz | Nulo se ativa |
| `versao_anterior_id` | uuid FK variavel_versao nulo | Linha do tempo |
| `created_at`, `updated_at` | timestamptz |  |
| `version` | integer | Trava otimista |

Índices: único `variavel_id` e `numero_versao`. Único parcial de uma ativa por variável. Índice em `estado` e `vigente_de`.

Constraint: só uma ativa por variável. Valor validado na aplicação e, onde possível, por constraint de faixa para número simples.

### 4.3 `variavel_aprovacao`

Campos: `id uuid PK`, `variavel_versao_id FK`, `aprovador_id FK usuario`, `decisao text` com `aprovada` e `recusada`, `comentario text`, `decidido_em timestamptz`. Constraint na aplicação: aprovador diferente do autor quando `sensivel` é verdadeiro. Registro de tentativa recusada fica no histórico.

### 4.4 `variavel_teste`

Campos: `id uuid PK`, `variavel_versao_id FK`, `escopo_teste jsonb` com cliente piloto, nicho piloto ou percentual, `criterio_sucesso text`, `criterio_falha text`, `inicio_em`, `fim_em`, `resultado text` com `em_andamento`, `passou`, `falhou`, `cancelado`, `evidencia jsonb`, `responsavel_id FK`.

### 4.5 `variavel_resolucao_log`

Guarda origem quando fato importante usa variável: disparo, cobrança, lead quente e relatório.

Campos: `id uuid PK`, `variavel_id FK`, `versao_usada_id FK`, `camada_origem text`, `cliente_id FK nulo`, `nicho_id FK nulo`, `contexto_tipo text`, `contexto_id uuid`, `valor_usado jsonb`, `resolvido_em timestamptz`.

Retenção longa, porque explica fato passado.

## 5. Contrato, cobrança e pagamento

### 5.1 `plano`

Campos: `id uuid PK`, `chave text unique` com `nyroh_1000` e `downsell_380`, `nome text`, `preco_centavos bigint`, `moeda text`, `periodo text` com `mensal`, `servicos jsonb`, `estado text`, `variavel_preco_id FK nulo`. Preço muda por variável aprovada, contrato guarda o preço fechado.

### 5.2 `contrato`

| Campo | Tipo | Regra |
|---|---|---|
| `id` | uuid PK |  |
| `cliente_id` | uuid FK |  |
| `plano_id` | uuid FK |  |
| `preco_fechado_centavos` | bigint | Congelado no fechamento, 100000 ou 38000 nos planos atuais |
| `moeda` | text | `BRL` |
| `inicio_em` | date |  |
| `fim_previsto_em` | date | Nulo se recorrente sem fim |
| `dia_cobranca` | integer | 1 a 28 por constraint |
| `estado` | text | `rascunho`, `aguardando_assinatura`, `ativo`, `inadimplente`, `pausado`, `cancelado`, `encerrado` |
| `closer_id` | uuid FK usuario | Thomas no fechamento padrão |
| `origem` | text | Canal e lote que gerou |
| `termos_versao` | text | Versão aceita |
| `aceito_em` | timestamptz |  |
| `cancelado_em`, `motivo_cancelamento` | timestamptz, text |  |
| `created_at`, `updated_at`, `version` |  |  |

Índices: `cliente_id`, `estado`, `dia_cobranca`.

### 5.3 `cobranca`

Campos: `id uuid PK`, `contrato_id FK`, `cliente_id FK`, `competencia date`, `valor_centavos bigint`, `moeda text`, `vencimento date`, `estado text` com `pendente`, `paga`, `vencida`, `cancelada`, `estornada`, `gateway text`, `gateway_cobranca_id text`, `link_pagamento text`, `idempotencia_chave text unique`, `created_at`, `updated_at`.

Índices: único `contrato_id` e `competencia` para mensalidade sem duplicar. Índice em `estado` e `vencimento`. Único em `gateway` e `gateway_cobranca_id` quando preenchido.

### 5.4 `pagamento`

Campos: `id uuid PK`, `cobranca_id FK`, `valor_centavos bigint`, `metodo text`, `estado text`, `gateway_evento_id text unique`, `pago_em timestamptz`, `estornado_em timestamptz`, `detalhe jsonb` sem dado de cartão, `created_at`.

Constraint: soma de pagamentos confirmados não passa do valor da cobrança sem regra de crédito registrada.

## 6. Captação, disparo e consentimento

### 6.1 `contato_captacao`

Pessoa ou empresa abordada antes de virar cliente ou lead do cliente.

Campos: `id uuid PK`, `nicho_id FK`, `nome text`, `empresa text`, `telefone text`, `whatsapp text`, `email text`, `cidade text`, `uf text`, `fonte text`, `fonte_detalhe jsonb`, `consentimento_estado text` com `desconhecido`, `consentiu`, `recusou`, `opt_out`, `responsavel_confirmado boolean`, `estado text`, `created_at`, `updated_at`.

Índices: telefone normalizado, whatsapp, nicho com cidade, estado. Deduplicação por telefone e nicho com regra de revisão humana em caso ambíguo.

### 6.2 `lote_disparo`

| Campo | Tipo | Regra |
|---|---|---|
| `id` | uuid PK |  |
| `operador_id` | uuid FK usuario | Vitor no padrão |
| `nicho_id` | uuid FK |  |
| `cliente_id` | uuid FK nulo | Quando disparo é para cliente específico |
| `canal` | text | `whatsapp_oficial`, `email`, `instagram`, `ligacao`, outro aprovado |
| `template_chave` | text | Template aprovado ou variável de texto |
| `variavel_texto_versao_id` | uuid FK nulo | Versão exata do texto |
| `quantidade_planejada` | integer |  |
| `quantidade_enviada` | integer | Atualizado por item |
| `estado` | text | `rascunho`, `aguardando_aprovacao`, `aprovado`, `enviando`, `pausado`, `concluido`, `bloqueado`, `cancelado` |
| `aprovado_por` | uuid FK nulo | Thomas quando fora de padrão |
| `aprovado_em` | timestamptz |  |
| `janela_inicio`, `janela_fim` | timestamptz | Horário permitido |
| `created_at`, `updated_at` | timestamptz |  |

Constraint: lote fora de padrão não sai de `aguardando_aprovacao` sem aprovador.

### 6.3 `item_disparo`

Campos: `id uuid PK`, `lote_id FK`, `contato_id FK nulo`, `lead_id FK nulo`, `destino_mascarado text`, `estado text` com `pendente`, `enviado`, `entregue`, `lido`, `respondido`, `falhou`, `opt_out`, `bloqueado`, `provedor_id text`, `idempotencia_chave text unique`, `tentativas integer`, `ultimo_erro_codigo text`, `enviado_em`, `entregue_em`, `lido_em`, `respondido_em`, `created_at`, `updated_at`.

Índices: `lote_id` com `estado`, `provedor_id`, `idempotencia_chave` único.

### 6.4 `consentimento` e `opt_out`

- `consentimento`: `id uuid PK`, `contato_id FK nulo`, `lead_id FK nulo`, `cliente_id FK nulo`, `canal text`, `finalidade text`, `estado text`, `fonte text`, `evidencia jsonb`, `registrado_em`, `revogado_em`.
- `opt_out`: `id uuid PK`, `telefone_hash text`, `email_hash text`, `canal text`, `motivo text`, `registrado_em`, `origem text`. Índice por hash e canal. Opt-out bloqueia disparo futuro no canal, sem apagar prova legal mínima.

## 7. CRM, lead, conversa e lead quente

### 7.1 `lead`

Lead do cliente Nyroh. Exemplo: pessoa pedindo orçamento de película para o cliente.

| Campo | Tipo | Regra |
|---|---|---|
| `id` | uuid PK |  |
| `cliente_id` | uuid FK | Tenant, obrigatório |
| `nicho_id` | uuid FK | Herdado do cliente, guardado para relatório |
| `nome` | text |  |
| `telefone` | text | Normalizado |
| `whatsapp` | text | Normalizado |
| `email` | text |  |
| `cidade` | text |  |
| `origem` | text | `meta_ads`, `google_ads`, `site`, `perfil_google`, `indicacao`, `disparo`, `organico`, `outro` |
| `campanha_id` | uuid FK nulo |  |
| `etapa` | text | Etapa do CRM, validada por variável do cliente ou nicho |
| `temperatura` | text | `frio`, `morno`, `quente`, `perdido`, `fechado` |
| `valor_estimado_centavos` | bigint | Valor do serviço do cliente, não da Nyroh |
| `responsavel_id` | uuid FK usuario nulo | Quem atende no cliente ou na Nyroh |
| `proximo_passo` | text | Obrigatório para lead aberto quente |
| `proximo_passo_em` | timestamptz | Prazo do próximo passo |
| `ultima_mensagem_em` | timestamptz | Para janela e follow-up |
| `janela_whatsapp_ate` | timestamptz | Fim da janela de 24h quando aplicável |
| `motivo_perda` | text | Obrigatório ao perder |
| `fechado_em`, `perdido_em` | timestamptz |  |
| `created_at`, `updated_at`, `deleted_at`, `version` |  |  |

Índices: `cliente_id` com `etapa`, `cliente_id` com `temperatura` e `ultima_mensagem_em`, `cliente_id` com `whatsapp`, `proximo_passo_em` onde etapa aberta.

Constraint: lead fechado ou perdido exige data correspondente. Lead perdido exige motivo.

### 7.2 `conversa`

Campos: `id uuid PK`, `cliente_id FK`, `lead_id FK`, `canal text`, `provedor_conversa_id text`, `estado text` com `aberta`, `aguardando_cliente`, `aguardando_equipe`, `encerrada`, `ultima_mensagem_em`, `nao_lidas integer`, `created_at`, `updated_at`. Único por provedor e conversa externa quando houver.

### 7.3 `mensagem`

| Campo | Tipo | Regra |
|---|---|---|
| `id` | uuid PK |  |
| `cliente_id` | uuid FK | Tenant repetido para RLS e índice |
| `conversa_id` | uuid FK |  |
| `lead_id` | uuid FK |  |
| `direcao` | text | `entrada`, `saida` |
| `autor_tipo` | text | `lead`, `cliente_equipe`, `nyroh`, `ia`, `sistema` |
| `autor_id` | uuid FK usuario nulo |  |
| `tipo` | text | `texto`, `audio`, `imagem`, `documento`, `template`, `sistema` |
| `corpo` | text | Texto quando houver |
| `objeto_id` | uuid FK objeto nulo | Anexo |
| `provedor_mensagem_id` | text | Único por provedor |
| `estado_entrega` | text | `recebida`, `enviando`, `enviada`, `entregue`, `lida`, `falhou` |
| `transcricao` | text | Áudio transcrito com marca de origem |
| `enviada_em`, `recebida_em` | timestamptz |  |
| `created_at` | timestamptz |  |

Índices: `conversa_id` com `created_at`, `cliente_id` com `created_at`, único parcial em provedor e mensagem externa.

Partição futura por mês quando volume provar. Retenção conforme contrato e LGPD.

### 7.4 `sinal_lead` e `alerta_lead_quente`

- `sinal_lead`: `id uuid PK`, `cliente_id FK`, `lead_id FK`, `mensagem_id FK nulo`, `tipo_sinal text` com exemplos `pediu_preco`, `pediu_visita`, `pediu_horario`, `comparando_concorrente`, `urgencia`, `regra_variavel_versao_id FK`, `pontuacao integer`, `evidencia text`, `modelo_ia text`, `prompt_versao text`, `criado_em`.
- `alerta_lead_quente`: `id uuid PK`, `cliente_id FK`, `lead_id FK`, `sinal_id FK`, `estado text` com `novo`, `avisado`, `visto`, `atendido`, `expirado`, `dispensado`, `avisado_em`, `visto_em`, `atendido_por FK nulo`, `atendido_em`, `canais_aviso jsonb`, `idempotencia_chave text unique`, `created_at`.

Constraint: alerta quente exige sinal com evidência. Deduplicação por lead e janela configurada na variável.

### 7.5 `tarefa_crm`

Campos: `id uuid PK`, `cliente_id FK`, `lead_id FK nulo`, `responsavel_id FK`, `titulo text`, `descricao text`, `prazo_em timestamptz`, `estado text`, `concluida_em`, `created_at`, `updated_at`. Índice por responsável, estado e prazo.

## 8. Site, SEO, GEO, social e mídia

### 8.1 `site_cliente` e `pagina_site`

- `site_cliente`: `id uuid PK`, `cliente_id FK unique`, `dominio text unique nulo`, `url_publica text`, `estado text`, `publicado_em`, `versao_atual text`, `created_at`, `updated_at`.
- `pagina_site`: `id uuid PK`, `site_id FK`, `cliente_id FK`, `caminho text`, `titulo text`, `descricao_seo text`, `conteudo jsonb`, `estado text`, `publicado_em`, `created_at`, `updated_at`. Único por site e caminho.

Regra: nenhum preço do serviço do cliente no site público salvo decisão registrada do cliente e da Nyroh em variável própria. Padrão é sem preço.

### 8.2 `objeto`

Arquivo em armazenamento de objetos.

Campos: `id uuid PK`, `cliente_id FK nulo`, `dono_tipo text`, `chave_objeto text unique`, `nome_original text`, `tipo_mime text`, `tamanho_bytes bigint`, `hash_sha256 text`, `largura integer`, `altura integer`, `origem text` com `cliente`, `nyroh`, `lead`, `ia`, `publico boolean`, `created_at`, `deleted_at`.

Índices: `cliente_id`, `hash_sha256`, `tipo_mime`.

### 8.3 `conteudo_social` e `publicacao_social`

- `conteudo_social`: `id uuid PK`, `cliente_id FK`, `canal text`, `formato text`, `legenda text`, `objeto_id FK nulo`, `estado text` com `ideia`, `rascunho`, `aprovado`, `agendado`, `publicado`, `falhou`, `agendado_para`, `aprovado_por`, `created_at`, `updated_at`.
- `publicacao_social`: `id uuid PK`, `conteudo_id FK`, `provedor_id text`, `url_publica text`, `publicado_em`, `metrica_resumo jsonb`, `created_at`.

### 8.4 `campanha` e `metrica_campanha_dia`

- `campanha`: `id uuid PK`, `cliente_id FK`, `plataforma text` com `meta`, `google`, `nome text`, `objetivo text`, `estado text`, `verba_diaria_centavos bigint`, `teto_mensal_centavos bigint`, `provedor_campanha_id text`, `inicio_em date`, `fim_em date`, `aprovado_por FK`, `created_at`, `updated_at`.
- `metrica_campanha_dia`: `id uuid PK`, `campanha_id FK`, `cliente_id FK`, `dia date`, `impressoes bigint`, `cliques bigint`, `custo_centavos bigint`, `conversoes numeric`, `leads integer`, `fonte text`, `coletado_em timestamptz`. Único por campanha e dia e fonte.

Constraint: verba e teto maiores ou iguais a zero. Campanha ativa exige aprovação e teto.

### 8.5 `presenca_local` e `avaliacao_google`

- `presenca_local`: `id uuid PK`, `cliente_id FK`, `provedor text`, `provedor_local_id text`, `nome text`, `endereco jsonb`, `horario jsonb`, `estado text`, `sincronizado_em`.
- `avaliacao_google`: `id uuid PK`, `cliente_id FK`, `provedor_avaliacao_id text unique`, `nota integer` de 1 a 5, `texto text`, `autor_nome text`, `respondida boolean`, `resposta_texto text`, `publicada_em`, `created_at`.

Regra: avaliação baixa nunca é escondida por desenho do sistema. Resposta é pública e aprovada quando fora de padrão.

## 9. Suporte, integração, evento e auditoria

### 9.1 `chamado_suporte`

Campos: `id uuid PK`, `cliente_id FK`, `aberto_por FK usuario`, `assunto text`, `descricao text`, `categoria text`, `prioridade text`, `estado text` com `aberto`, `em_atendimento`, `aguardando_cliente`, `resolvido`, `fechado`, `sla_primeira_resposta_ate timestamptz`, `sla_resolucao_ate timestamptz`, `primeira_resposta_em`, `resolvido_em`, `responsavel_id FK nulo`, `created_at`, `updated_at`.

SLA calculado com variável de horário seg a sáb 8h a 18h e feriado quando cadastrado. Fora do horário, prazo corre para o próximo período útil, salvo contrato diferente registrado.

### 9.2 `integracao_cliente`

Campos: `id uuid PK`, `cliente_id FK nulo`, `provedor text`, `conta_externa_id text`, `escopo jsonb`, `token_cifrado text`, `refresh_cifrado text`, `expira_em`, `estado text` com `conectada`, `expirada`, `bloqueada`, `revogada`, `erro`, `ultimo_erro_codigo text`, `sincronizado_em`, `created_at`, `updated_at`.

Único por cliente, provedor e conta externa. Token nunca em log nem em resposta de API.

### 9.3 `evento_webhook`

Campos: `id uuid PK`, `provedor text`, `tipo_evento text`, `provedor_evento_id text`, `assinatura_valida boolean`, `corpo jsonb`, `cabecalho_resumo jsonb`, `estado text` com `recebido`, `processando`, `processado`, `falhou`, `ignorado`, `tentativas integer`, `idempotencia_chave text unique`, `recebido_em`, `processado_em`, `erro_codigo text`.

Índices: provedor com tipo e recebido, estado com recebido. Retenção do corpo bruto curta quando houver dado pessoal, com resumo preservado para auditoria.

### 9.4 `outbox_evento` e `job_registro`

- `outbox_evento`: `id uuid PK`, `tipo text`, `agregado_tipo text`, `agregado_id uuid`, `cliente_id FK nulo`, `carga jsonb`, `estado text`, `publicado_em`, `created_at`. Índice por estado e criado.
- `job_registro`: `id uuid PK`, `fila text`, `tipo text`, `cliente_id FK nulo`, `referencia_id uuid`, `estado text`, `tentativas integer`, `ultimo_erro_codigo text`, `iniciado_em`, `concluido_em`, `created_at`.

### 9.5 `auditoria`

| Campo | Tipo | Regra |
|---|---|---|
| `id` | uuid PK |  |
| `ator_tipo` | text | `usuario`, `servico`, `ia`, `sistema` |
| `ator_id` | uuid | Usuário ou serviço |
| `acao` | text | Código estável |
| `cliente_id` | uuid FK nulo | Tenant afetado |
| `entidade_tipo` | text |  |
| `entidade_id` | uuid |  |
| `antes` | jsonb | Sem segredo |
| `depois` | jsonb | Sem segredo |
| `motivo` | text | Obrigatório em ação sensível |
| `aprovacao_id` | uuid nulo | Quando houver |
| `correlacao_id` | text | Liga log e trace |
| `criado_em` | timestamptz |  |

Índices: cliente com criado, entidade com criado, ator com criado. Auditoria não é editável pela aplicação. Correção é novo registro.

### 9.6 `execucao_ia`

Campos: `id uuid PK`, `cliente_id FK nulo`, `finalidade text`, `modelo text`, `prompt_versao text`, `entrada_resumo jsonb`, `saida_validada jsonb`, `custo_centavos bigint`, `tokens_entrada integer`, `tokens_saida integer`, `estado text`, `criado_em`. Sem segredo e sem dado de outro cliente.

## 10. Índices, constraints e desempenho

Regras gerais:

- Toda FK tem índice, salvo prova contrária registrada.
- Lista do CRM ordena por atividade recente e filtra por cliente. Índice composto começa por `cliente_id`.
- Busca por telefone usa coluna normalizada indexada dentro do cliente.
- Relatório por dia usa tabela de métrica diária, não varredura de mensagem.
- Consulta lenta acima do limiar entra em revisão com plano de execução.
- Índice único parcial protege ativo, ativa e concessão vigente sem bloquear histórico.
- Constraint de faixa protege dinheiro, nota, dia de cobrança, quantidade e pontuação.
- Constraint de estado protege máquina de estado. Transição inválida também é barrada no domínio.

Exemplos de constraint em SQL conceitual:

```sql
alter table contrato add constraint contrato_preco_nao_negativo
  check (preco_fechado_centavos >= 0);
alter table contrato add constraint contrato_dia_cobranca_valido
  check (dia_cobranca between 1 and 28);
alter table avaliacao_google add constraint avaliacao_nota_valida
  check (nota between 1 and 5);
create unique index variavel_uma_ativa
  on variavel_versao (variavel_id)
  where estado = 'ativa';
create unique index cobranca_competencia_unica
  on cobranca (contrato_id, competencia);
```

## 11. Row Level Security

Objetivo: mesmo com bug na aplicação, cliente não lê nem escreve dado de outro cliente.

Modelo:

- Tabelas com tenant têm `cliente_id` direto: lead, conversa, mensagem, campanha, chamado, cobrança, alerta, tarefa, conteúdo, site e métrica.
- Sessão do banco recebe contexto por transação: `app.usuario_id`, `app.papel`, `app.cliente_id` quando o acesso é de cliente, `app.interno` quando é equipe Nyroh autorizada.
- Política de leitura de cliente: `cliente_id = current_setting('app.cliente_id')::uuid`.
- Política interna: usuário interno com permissão da aplicação pode ler conforme função. Banco não substitui permissão fina, ele é a segunda trava.
- Worker usa papel de serviço com escopo declarado por job. Job de um cliente roda com contexto daquele cliente.
- Tabela sem tenant, como nicho e variável da mãe, tem política por papel: leitura ampla interna, escrita só com permissão de variável.
- Variável de cliente só é lida e escrita dentro daquele cliente. Variável de nicho é lida por quem opera o nicho e escrita por quem tem permissão de nicho ou mãe.
- Auditoria é inserção pela aplicação e leitura só interna autorizada. Sem update e sem delete pela aplicação.
- Teste obrigatório: conectar como cliente A e tentar ler, atualizar e apagar lead do cliente B. Tudo falha.

Cuidado: pool de conexão precisa limpar contexto a cada transação. Contexto vazado entre requisições é falha crítica e tem teste próprio.

## 12. Migração

1. Migração numerada e imutável depois de aplicada em produção.
2. Pipeline sobe banco efêmero, aplica todas as migrações e roda teste de integração.
3. Migração compatível com código anterior durante deploy: adiciona coluna nula, preenche, depois exige.
4. Remoção em duas fases com intervalo e backup.
5. Migração longa usa índice concorrente quando o Postgres exigir e janela registrada.
6. Dado de referência, como nicho película e refrigeração, plano R$ 1.000 e downsell R$ 380, entra por migração ou semente versionada e idempotente.
7. Rollback de migração destrutiva não é promessa. Plano é correção para frente ou restore aprovado.
8. Toda migração declara impacto, tempo estimado, trava esperada e plano de conferência.

## 13. Retenção e LGPD

| Dado | Retenção proposta | Motivo |
|---|---|---|
| Contrato, cobrança e pagamento | Prazo legal e fiscal aplicável, com orientação contábil e jurídica | Prova comercial e fiscal |
| Auditoria | Mínimo de 5 anos ou prazo legal maior quando aplicável | Prova de decisão e aprovação |
| Mensagem de lead | Vigência do contrato do cliente mais prazo definido em contrato e política | Operação do CRM e prova de atendimento |
| Evento bruto de webhook | 90 dias para corpo completo, resumo por mais tempo | Depuração sem guardar dado pessoal à toa |
| Log técnico | 30 a 90 dias conforme custo e incidente | Operação |
| Objeto de cliente | Vigência mais janela de exportação após cancelamento | Devolução e encerramento |
| Contato sem consentimento e sem relação | Revisão periódica e apagamento quando sem finalidade | Minimização |
| Opt-out | Enquanto precisar provar e respeitar a recusa, com hash mínimo | Cumprir a recusa |
| Backup | Conforme política de backup da arquitetura | Recuperação |

Direito do titular: acesso, correção, exportação e apagamento passam por fluxo com identidade conferida, prazo, registro e exceção legal explicada. Apagar lead não apaga prova financeira que a lei manda guardar. Anonimizar é caminho quando a prova precisa ficar sem identificar a pessoa.

## 14. Semente inicial

Dados que nascem com o sistema, por semente idempotente:

- Nichos: película e refrigeração.
- Planos: Nyroh R$ 1.000 por mês e downsell R$ 380, com serviços e limite escritos.
- Papéis e permissões iniciais.
- Variáveis da mãe: horário de suporte seg a sáb 8h a 18h, preço base, downsell, regra de opt-out, promessa proibida, janela de deduplicação de lead quente, limiar inicial de sinal quente e SLA.
- Variáveis de nicho: dor, objeção, termo de busca, prova e sazonalidade de película e refrigeração, sem promessa de resultado.
- Etapas padrão do CRM por nicho, editáveis no cliente dentro do limite permitido.
- Templates aprovados só entram ativos depois de aprovação real do provedor e de Thomas quando fora de padrão.

Semente não cria cliente fictício em produção. Cliente fictício é só em teste, marcado e fora de relatório real.


## Consolidação pós-auditoria, entidades que faltavam

Camada de variável inclui campanha: enum camada = mae, nicho, cliente, campanha. Escopo campanha referencia campanha_id. variavel_aprovacao tem tipo_aprovacao enum testar, publicar, unique versao_id mais tipo_aprovacao mais aprovador_id, sem aprovação única valendo para os dois. Estados únicos em toda documentação: rascunho, aguardando_aprovacao_testar, em_teste, aguardando_aprovacao_publicar, vigente, substituida, arquivada.

Tabelas adicionais, mesmo padrão PK uuid, criado_em, atualizado_em, RLS por cliente quando aplicável, índice por cliente_id, status e prazo: proposta(id, lead_id, cliente_id, oferta_versao_id, valor_centavos, escopo_json, status, enviada_em, prova), call_agendada(id, lead_id, closer_id, inicio, fim, status, resultado, gravacao_consentida), ficha_escopo(id, cliente_id, contrato_id, configuracao_json, versao), producao_item(id, cliente_id, tipo, identidade_prova, status_qa, auditor_id, prova_envio), relatorio_mensal(id, cliente_id, periodo, metricas_json, enviado_email_em, enviado_whatsapp_em), agente(id, chave, versao_contrato, teto_custo_centavos, escopo, status), agente_execucao(id, agente_id, entrada_hash, saida_json, custo_centavos, status, auditor_id), excecao(id, sinal_fonte, sinal_hora, camada, escopo_id, caminho_tentado, prazo, dono_id, opcoes_json, recomendacao, decisao, decidido_por, status), decisao_thomas(id, excecao_id, tipo, decisao, motivo, criado_em). Downsell é plano tipo unico, periodo_meses nulo, constraint impede recorrência.
