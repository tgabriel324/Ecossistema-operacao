# API completa

## 1. Escopo e convenções

Este documento define a API HTTP do sistema Nyroh: rota, método, entrada, saída, erro, permissão, idempotência, paginação e webhook.

Contexto: assinatura de R$ 1.000 por mês, downsell de R$ 380, social, site, SEO, GEO, Meta Ads, Google Ads e CRM, nichos de película e refrigeração, suporte seg a sáb 8h a 18h, Vitor no disparo, Thomas closer, cliente no CRM com aviso de lead quente, variável editável com versão, aprovação, teste e histórico, três camadas mãe, nicho e cliente.

Convenções:

- Base: `/api/v1`.
- Formato: JSON, UTF-8, campo em `camelCase` na API e `snake_case` no banco.
- Dinheiro: inteiro em centavos, com `moeda`. Exemplo: R$ 1.000 é `100000`, R$ 380 é `38000`.
- Tempo: ISO 8601 em UTC na API. Tela converte para America/Sao_Paulo.
- Identificador: UUID em texto.
- Autenticação de usuário: cookie de sessão seguro ou token de acesso curto conforme a trava de identidade. Serviço e IA usam token de serviço com escopo.
- Toda resposta carrega `requestId` para correlação com log e auditoria.
- Rota sem permissão declarada não entra. Permissão é conferida no servidor e reforçada por Row Level Security.
- Texto visível ao cliente nunca usa travessão gigante. Validação barra na entrada de copy, template e variável de texto.

## 2. Erro padrão

```json
{
  "erro": {
    "codigo": "LEAD_SEM_CONSENTIMENTO",
    "mensagem": "Este contato recusou mensagens neste canal.",
    "campos": [
      { "campo": "canal", "codigo": "OPT_OUT_ATIVO", "mensagem": "Canal bloqueado por opt-out." }
    ],
    "requestId": "req_01J..."
  }
}
```

| HTTP | Uso |
|---|---|
| 400 | Requisição malformada |
| 401 | Sem login, sessão vencida ou MFA pendente |
| 403 | Logado sem permissão |
| 404 | Não existe ou não pode saber que existe |
| 409 | Conflito de versão, estado ou idempotência |
| 422 | Regra de negócio ou validação de campo |
| 429 | Limite de taxa, com tempo de espera |
| 500 | Erro interno genérico |
| 502 e 503 | Provedor externo fora ou manutenção, com retry orientado |

Código de erro é estável. Mensagem pode melhorar sem quebrar cliente da API. Detalhe interno, pilha, SQL, token e segredo nunca vão na resposta.

## 3. Paginação, filtro e ordenação

Lista grande usa cursor:

```text
GET /api/v1/clientes/{clienteId}/leads?limite=50&cursor=eyJ...&etapa=novo&temperatura=quente
```

Saída:

```json
{
  "dados": [],
  "pagina": {
    "limite": 50,
    "proximoCursor": "eyJ...",
    "temMais": true
  },
  "requestId": "req_01J..."
}
```

Regras:

- `limite` padrão 50, máximo 200. Acima do máximo volta 422 ou é cortado com aviso no contrato da rota. A escolha é única: cortar para 200 e declarar no retorno.
- Cursor é opaco, assinado ou validado, e carrega ordenação e filtro essencial. Cursor de outro cliente falha.
- Ordenação padrão de lead e conversa: atividade recente primeiro, com identificador como desempate estável.
- Filtro desconhecido volta 422. Filtro não vira consulta livre no banco.
- Busca textual tem tamanho mínimo, limite de taxa e escopo de cliente.

## 4. Idempotência

Escrita repetível exige cabeçalho:

```text
Idempotency-Key: 7f3a...-uuid-do-cliente-da-api
```

Regras:

- Mesma chave, mesmo usuário, mesma rota e mesmo corpo: devolve a resposta original sem repetir efeito.
- Mesma chave com corpo diferente: 409 `IDEMPOTENCIA_CONFLITO`.
- Chave guardada por janela mínima de 24h, maior em cobrança e disparo conforme retenção.
- Webhook usa identificador do provedor como chave quando existir, mais hash do corpo.
- Disparo, cobrança, publicação, aviso de lead quente e aceite de contrato são idempotentes por desenho, mesmo se o cliente da API esquecer a chave, usando chave natural do negócio.

## 5. Permissões usadas neste documento

| Permissão | Quem tem no padrão |
|---|---|
| `dono.total` | Thomas |
| `disparo.operar` | Vitor e Thomas |
| `disparo.aprovar_fora_padrao` | Thomas |
| `crm.interno.ler` e `crm.interno.escrever` | Equipe interna conforme função |
| `crm.cliente.ler` e `crm.cliente.escrever` | Cliente dono e equipe do próprio cliente |
| `variavel.ler`, `variavel.editar`, `variavel.aprovar`, `variavel.ativar` | Conforme camada e sensibilidade |
| `financeiro.interno` | Thomas e financeiro interno |
| `financeiro.cliente` | Cliente dono, só o contrato dele |
| `suporte.interno` | Suporte Nyroh |
| `suporte.cliente` | Cliente, só chamado dele |
| `midia.operar`, `midia.aprovar_gasto` | Operação e Thomas para teto e exceção |
| `admin.sistema` | Thomas e técnica autorizada |
| `servico.ia`, `servico.worker` | Token de serviço com escopo e teto |

Cliente nunca acessa rota interna. Interno acessa dado de cliente conforme função, com auditoria em ação sensível. IA não tem rota de fechamento, gasto, apagamento nem envio fora de padrão.

## 6. Autenticação e sessão

### 6.1 Rotas

| Método e rota | Entrada | Saída | Permissão | Erro principal |
|---|---|---|---|---|
| POST `/auth/login` | `email`, `senha` | Sessão, usuário, `mfaPendente` quando houver | Público com limite de taxa | 401 credencial inválida sem revelar existência |
| POST `/auth/mfa/verificar` | `codigo` | Sessão completa | Usuário com MFA pendente | 401 código inválido, 429 excesso |
| POST `/auth/mfa/ativar` | `codigo` de confirmação | MFA ativo e códigos de recuperação uma única vez | Logado, interno obrigatório | 422 código inválido |
| POST `/auth/logout` | Nenhuma | 204 | Logado | 401 sem sessão |
| GET `/auth/eu` | Nenhuma | Usuário, papéis, clientes acessíveis, permissões efetivas | Logado | 401 |
| POST `/auth/recuperar-senha` | `email` | 202 genérico | Público com limite | Sempre genérico para não revelar conta |
| POST `/auth/redefinir-senha` | `token`, `novaSenha` | 204 e sessões revogadas | Token válido | 422 token vencido ou senha fraca |
| POST `/convites` | `email`, `papel`, `clienteId` opcional | Convite criado sem token cru na resposta | Dono, cliente dono no escopo dele | 403 fora do escopo, 409 já membro |
| POST `/convites/{token}/aceitar` | `nome`, `senha`, aceite de termos | Usuário e sessão | Token válido | 422 vencido ou já usado |
| GET `/sessoes` | Paginação | Sessões do próprio usuário | Logado | 401 |
| DELETE `/sessoes/{sessaoId}` | Nenhuma | 204 | Dono da sessão ou admin | 403, 404 |

Regras: MFA obrigatório para interno. Ação sensível pode exigir MFA recente e devolver 401 com código `MFA_RECENTE_EXIGIDO`. Login tem trava progressiva e auditoria de falha sem guardar senha.

## 7. Camadas, nichos e variáveis

### 7.1 Nichos

| Método e rota | Entrada | Saída | Permissão |
|---|---|---|---|
| GET `/nichos` | Filtro `estado` | Lista com película, refrigeração e futuros | Interno e cliente lê o dele |
| POST `/nichos` | `chave`, `nome`, `descricao` | Nicho criado | `dono.total` ou admin autorizado |
| GET `/nichos/{nichoId}` | Nenhuma | Nicho e variáveis herdadas resumidas | Interno |
| PATCH `/nichos/{nichoId}` | Campos editáveis e `version` | Nicho atualizado | Admin autorizado, com auditoria |

### 7.2 Variáveis

| Método e rota | Entrada | Saída | Permissão | Idempotência e erro |
|---|---|---|---|---|
| GET `/variaveis` | `camada`, `nichoId`, `clienteId`, `busca`, cursor | Lista com versão ativa e estado | `variavel.ler` no escopo | 403 fora do escopo |
| POST `/variaveis` | `chave`, `nome`, `descricao`, `tipoValor`, `camadaDona`, escopo, `validacao`, `sensivel`, `exigeTeste` | Variável com primeira versão em rascunho | `variavel.editar` na camada | Idempotência recomendada, 409 chave duplicada no escopo |
| GET `/variaveis/{variavelId}` | Nenhuma | Variável, ativa, rascunhos, histórico resumido | `variavel.ler` | 404 sem acesso |
| GET `/variaveis/{variavelId}/versoes` | Cursor | Versões com autor, estado, motivo e vigência | `variavel.ler` |  |
| POST `/variaveis/{variavelId}/versoes` | `valor`, `motivo` | Nova versão em rascunho | `variavel.editar` | 422 valor fora da validação, promessa proibida ou travessão gigante |
| POST `/variaveis/{variavelId}/versoes/{versaoId}/enviar-revisao` | `comentario` opcional | Versão em revisão | Autor ou editor | 409 estado inválido |
| POST `/variaveis/{variavelId}/versoes/{versaoId}/aprovar` | `comentario` | Versão aprovada | `variavel.aprovar`, diferente do autor se sensível | 403 mesmo autor em sensível |
| POST `/variaveis/{variavelId}/versoes/{versaoId}/recusar` | `comentario` obrigatório | Versão recusada e histórico | `variavel.aprovar` | 422 sem comentário |
| POST `/variaveis/{variavelId}/versoes/{versaoId}/testes` | `escopoTeste`, `criterioSucesso`, `criterioFalha`, `inicioEm`, `fimEm` | Teste criado | Editor e aprovador conforme sensibilidade | 422 critério vazio |
| PATCH `/variaveis/{variavelId}/versoes/{versaoId}/testes/{testeId}` | `resultado`, `evidencia` | Teste atualizado | Responsável do teste | 409 teste encerrado |
| POST `/variaveis/{variavelId}/versoes/{versaoId}/ativar` | `motivo`, escopo quando teste vira geral | Versão ativa e anterior substituída | `variavel.ativar` | Idempotente por versão, 422 sem aprovação ou teste exigido |
| POST `/variaveis/{variavelId}/reverter` | `versaoDestinoId`, `motivo` | Versão destino reativada como nova ativação registrada | `variavel.ativar` e aprovação se sensível | 409 destino arquivado |
| GET `/variaveis/resolver` | `chave`, `clienteId` ou `nichoId` | Valor resolvido, camada origem, versão de cada nível | Leitura no escopo | 404 chave inexistente |

Exemplo de resolução:

```json
{
  "chave": "suporte.horario",
  "valor": { "dias": ["seg", "ter", "qua", "qui", "sex", "sab"], "inicio": "08:00", "fim": "18:00", "fuso": "America/Sao_Paulo" },
  "origem": "mae",
  "versoes": { "mae": 3, "nicho": null, "cliente": null },
  "requestId": "req_01J..."
}
```

Herança: cliente vence nicho, nicho vence mãe, só onde a sobrescrita é permitida. Variável travada na mãe devolve 403 ao tentar sobrescrever no cliente.

## 8. Clientes, contrato e financeiro

### 8.1 Clientes

| Método e rota | Entrada | Saída | Permissão |
|---|---|---|---|
| GET `/clientes` | `nichoId`, `estado`, `cidade`, busca, cursor | Lista interna resumida | Interno conforme função |
| POST `/clientes` | Nome, nicho, cidade, contato, responsável | Cliente em onboarding ou prospecto | Interno autorizado |
| GET `/clientes/{clienteId}` | Nenhuma | Cliente completo no escopo | Interno ou membro do cliente |
| PATCH `/clientes/{clienteId}` | Campos editáveis e `version` | Cliente atualizado | Interno ou cliente dono em campo permitido |
| POST `/clientes/{clienteId}/logo` | Arquivo validado | Objeto de logo real | Interno ou cliente dono |
| POST `/clientes/{clienteId}/fotos` | Arquivo, legenda, origem | Foto registrada | Interno ou cliente dono |
| GET `/clientes/{clienteId}/membros` | Cursor | Membros e papéis | Cliente dono ou interno |
| POST `/clientes/{clienteId}/membros/convites` | `email`, `papel` | Convite | Cliente dono ou interno |
| DELETE `/clientes/{clienteId}/membros/{membroId}` | `motivo` | 204 | Cliente dono ou interno, com auditoria |

Cliente lê e edita só o próprio negócio. Campo interno, como nota comercial e margem, nunca vai na resposta do cliente.

### 8.2 Planos e contratos

| Método e rota | Entrada | Saída | Permissão | Erro |
|---|---|---|---|---|
| GET `/planos` | Nenhuma | Plano R$ 1.000, downsell R$ 380, serviços e limite | Interno e cliente |  |
| POST `/clientes/{clienteId}/contratos` | `planoId`, `inicioEm`, `diaCobranca`, origem | Contrato em rascunho com preço congelado | Thomas ou interno autorizado | 422 plano inativo |
| POST `/contratos/{contratoId}/enviar-aceite` | Canal de envio aprovado | Contrato aguardando aceite | Interno autorizado | 409 estado inválido |
| POST `/contratos/{contratoId}/aceitar` | Aceite, termos versão, identidade conferida | Contrato ativo | Cliente dono ou registro interno aprovado | Idempotente, 409 já aceito com termos diferentes |
| POST `/contratos/{contratoId}/trocar-plano` | Novo plano, motivo, vigência | Contrato atualizado ou novo contrato conforme regra | Thomas | 422 downsell sem motivo registrado |
| POST `/contratos/{contratoId}/pausar` | Motivo e prazo | Contrato pausado | Thomas | 409 estado inválido |
| POST `/contratos/{contratoId}/cancelar` | Motivo, data efetiva | Contrato cancelado e próximos passos | Thomas ou cliente dono conforme contrato | Auditoria obrigatória |
| GET `/clientes/{clienteId}/contrato-atual` | Nenhuma | Contrato, plano, preço, vigência, estado | Cliente dono ou interno | 404 sem contrato |

Troca de R$ 1.000 para R$ 380 é downsell registrado, com escopo menor e data. Nunca é desconto silencioso sem mudança de escopo.

### 8.3 Cobrança e pagamento

| Método e rota | Entrada | Saída | Permissão | Idempotência |
|---|---|---|---|---|
| GET `/clientes/{clienteId}/cobrancas` | Estado, competência, cursor | Lista de cobranças | Financeiro interno ou cliente dono |  |
| POST `/contratos/{contratoId}/cobrancas` | `competencia`, vencimento opcional | Cobrança pendente e link quando houver | Financeiro interno ou sistema | Chave por contrato e competência |
| POST `/cobrancas/{cobrancaId}/link-pagamento` | Método permitido | Link do gateway | Financeiro ou cliente dono | Reusa link válido |
| POST `/cobrancas/{cobrancaId}/cancelar` | Motivo | Cobrança cancelada | Financeiro interno | 409 já paga |
| POST `/cobrancas/{cobrancaId}/estornar` | Valor, motivo | Estorno solicitado | Thomas ou financeiro autorizado, MFA recente | Idempotência obrigatória |
| GET `/financeiro/resumo` | Período, nicho, plano | Recebido, pendente, vencido, cliente ativo por plano | Financeiro interno |  |

Cartão nunca passa pela API Nyroh. Pagamento confirma por webhook do gateway. Tela de retorno só mostra estado consultado no banco.

## 9. Captação e disparo

| Método e rota | Entrada | Saída | Permissão | Regra |
|---|---|---|---|---|
| GET `/captacao/contatos` | Nicho, cidade, estado, busca, cursor | Contatos de captação | Vitor, Thomas, interno autorizado | Telefone mascarado conforme função |
| POST `/captacao/contatos` | Nome, empresa, telefone, nicho, cidade, fonte | Contato deduplicado ou criado | Vitor ou interno | 409 duplicado ambíguo para revisão |
| POST `/captacao/contatos/importar` | Arquivo ou lista validada, fonte, nicho | Relatório de importação com aceito, duplicado e recusado | Vitor ou interno | Idempotência por lote de importação |
| PATCH `/captacao/contatos/{contatoId}` | Responsável confirmado, estado, consentimento | Contato atualizado | Vitor ou interno | Opt-out não é revertido sem prova |
| POST `/disparos/lotes` | Nicho, canal, template ou variável de texto, público, janela | Lote em rascunho ou aguardando aprovação | Vitor | Fora de padrão exige Thomas |
| POST `/disparos/lotes/{loteId}/aprovar` | Comentário | Lote aprovado | Thomas quando fora de padrão, regra aprovada quando padrão | Auditoria com texto exato e quantidade |
| POST `/disparos/lotes/{loteId}/iniciar` | Nenhuma | Lote enviando e jobs criados | Vitor | Idempotente, respeita limite, janela, consentimento e opt-out |
| POST `/disparos/lotes/{loteId}/pausar` | Motivo | Lote pausado | Vitor ou Thomas | Job pendente para, enviado não volta |
| GET `/disparos/lotes/{loteId}` | Nenhuma | Totais por estado, bloqueio e custo | Vitor, Thomas, interno |  |
| GET `/disparos/lotes/{loteId}/itens` | Estado, cursor | Itens com destino mascarado | Vitor, Thomas |  |
| POST `/opt-out` | Canal, telefone ou email, origem | Opt-out registrado | Interno, sistema ou link público assinado | Idempotente |
| GET `/canais/saude` | Nenhuma | BM, número, conta e integração com estado e plano B | Interno | Bloqueio visível, sem contorno ilegal |

Lote aprovado cobre só aquele lote, pessoas, texto, quantidade e horário. Mudou texto, público ou quantidade fora do padrão, aprova de novo.

## 10. CRM do cliente e lead quente

### 10.1 Leads

| Método e rota | Entrada | Saída | Permissão |
|---|---|---|---|
| GET `/clientes/{clienteId}/leads` | Etapa, temperatura, origem, responsável, busca, cursor | Lista ordenada por atividade recente | CRM do próprio cliente ou interno |
| POST `/clientes/{clienteId}/leads` | Nome, telefone, origem, serviço de interesse | Lead criado ou deduplicado com aviso | CRM escrever |
| GET `/clientes/{clienteId}/leads/{leadId}` | Nenhuma | Lead, conversa resumida, sinal, tarefa e histórico | CRM ler no escopo |
| PATCH `/clientes/{clienteId}/leads/{leadId}` | Etapa, temperatura, responsável, próximo passo, prazo, valor estimado, `version` | Lead atualizado | CRM escrever |
| POST `/clientes/{clienteId}/leads/{leadId}/fechar` | Valor fechado, data, observação | Lead fechado | CRM escrever, auditoria |
| POST `/clientes/{clienteId}/leads/{leadId}/perder` | Motivo obrigatório | Lead perdido | CRM escrever |
| POST `/clientes/{clienteId}/leads/{leadId}/reabrir` | Motivo | Lead reaberto | CRM escrever |
| GET `/clientes/{clienteId}/crm/resumo` | Período | Novo, quente, aguardando, fechado, perdido, tempo de primeira resposta | CRM ler |

Lead aberto e quente exige próximo passo e prazo. API devolve 422 se tentar marcar quente sem próximo passo, salvo regra variável aprovada em contrário registrada.

### 10.2 Conversa e mensagem

| Método e rota | Entrada | Saída | Permissão | Regra |
|---|---|---|---|---|
| GET `/clientes/{clienteId}/conversas` | Estado, não lida, cursor | Conversas por atividade recente | CRM ler |  |
| GET `/clientes/{clienteId}/conversas/{conversaId}/mensagens` | Cursor para trás | Mensagens em ordem cronológica | CRM ler | Anexo por URL assinada curta |
| POST `/clientes/{clienteId}/conversas/{conversaId}/mensagens` | Texto ou objeto, canal | Mensagem enfileirada ou enviada | CRM escrever | Idempotência obrigatória, janela e template conferidos |
| POST `/clientes/{clienteId}/conversas/{conversaId}/ler` | Até mensagem | Não lidas zeradas até o ponto | CRM ler |  |
| POST `/clientes/{clienteId}/leads/{leadId}/tarefas` | Título, prazo, responsável | Tarefa | CRM escrever |  |
| PATCH `/clientes/{clienteId}/tarefas/{tarefaId}` | Estado, prazo, responsável | Tarefa atualizada | CRM escrever |  |

Mensagem fora da janela do WhatsApp exige template aprovado. Texto livre fora da janela volta 422 `JANELA_WHATSAPP_FECHADA` com próximo passo: template, ligação ou espera de nova mensagem do lead.

### 10.3 Lead quente e aviso

| Método e rota | Entrada | Saída | Permissão |
|---|---|---|---|
| GET `/clientes/{clienteId}/alertas-lead-quente` | Estado, cursor | Alertas com evidência, sinal e versão da regra | CRM ler |
| POST `/clientes/{clienteId}/alertas-lead-quente/{alertaId}/visto` | Nenhuma | Alerta visto | CRM ler |
| POST `/clientes/{clienteId}/alertas-lead-quente/{alertaId}/atendido` | Próximo passo e prazo | Alerta atendido e lead atualizado | CRM escrever |
| POST `/clientes/{clienteId}/alertas-lead-quente/{alertaId}/dispensar` | Motivo | Alerta dispensado com histórico | CRM escrever |
| GET `/clientes/{clienteId}/avisos/stream` | Último evento conhecido | Fluxo SSE de aviso novo | CRM ler, sessão válida |

Evento SSE:

```text
event: lead_quente
id: alerta_uuid
data: {"alertaId":"...","leadId":"...","clienteId":"...","resumo":"Pediu preço e horário de visita.","criadoEm":"2026-12-18T12:00:00Z"}
```

Reconecção usa último identificador e busca o que faltou pela rota de alertas. SSE não substitui banco. Aviso também pode ir por email e push conforme variável do cliente, sempre deduplicado.

## 11. Site, SEO, GEO, social e mídia

| Método e rota | Entrada | Saída | Permissão | Regra |
|---|---|---|---|---|
| GET `/clientes/{clienteId}/site` | Nenhuma | Site, domínio, estado, páginas | Interno ou cliente dono |  |
| PATCH `/clientes/{clienteId}/site` | Domínio, estado, configuração permitida | Site atualizado | Interno autorizado | Domínio validado e posse conferida |
| GET `/clientes/{clienteId}/site/paginas` | Cursor | Páginas e estado | Interno ou cliente |  |
| POST `/clientes/{clienteId}/site/paginas` | Caminho, título, descrição, conteúdo | Página em rascunho | Interno ou cliente com permissão de conteúdo | Sem preço do cliente por padrão, sem promessa proibida |
| POST `/clientes/{clienteId}/site/paginas/{paginaId}/publicar` | Versão aprovada | Página publicada | Interno autorizado ou cliente dono conforme contrato | Auditoria e cache invalidado |
| GET `/clientes/{clienteId}/seo/resumo` | Período | Busca, página, presença local e fonte da coleta | Interno ou cliente | Dado com data e fonte, sem promessa de posição |
| GET `/clientes/{clienteId}/presenca-local` | Nenhuma | Perfil, horário, avaliação e sincronização | Interno ou cliente | Sem review gating |
| POST `/clientes/{clienteId}/avaliacoes/{avaliacaoId}/resposta` | Texto de resposta | Resposta enfileirada ou publicada | Interno ou cliente conforme padrão | Fora de padrão exige aprovação |
| GET `/clientes/{clienteId}/social/calendario` | Período | Conteúdo por estado e canal | Interno ou cliente |  |
| POST `/clientes/{clienteId}/social/conteudos` | Canal, formato, legenda, objeto, agendamento | Conteúdo em rascunho | Interno ou cliente | Legenda validada |
| POST `/clientes/{clienteId}/social/conteudos/{conteudoId}/aprovar` | Comentário | Conteúdo aprovado | Aprovador definido no contrato | Autor diferente quando sensível |
| POST `/clientes/{clienteId}/social/conteudos/{conteudoId}/agendar` | Data e hora | Conteúdo agendado e job criado | Interno autorizado | Idempotente |
| GET `/clientes/{clienteId}/campanhas` | Plataforma, estado, cursor | Campanhas Meta e Google | Mídia operar ou cliente lê | Cliente não vê dado de outro |
| POST `/clientes/{clienteId}/campanhas` | Plataforma, objetivo, verba diária, teto mensal | Campanha em rascunho | Mídia operar | Teto obrigatório |
| POST `/clientes/{clienteId}/campanhas/{campanhaId}/aprovar` | Teto confirmado | Campanha aprovada | `midia.aprovar_gasto` | Gasto acima do teto volta 422 |
| POST `/clientes/{clienteId}/campanhas/{campanhaId}/pausar` | Motivo | Campanha pausada | Mídia operar ou Thomas | Registro imediato |
| GET `/clientes/{clienteId}/midia/resumo` | Período | Custo, clique, conversão, lead e fonte | Interno ou cliente | Verba separada da mensalidade |

## 12. Suporte

| Método e rota | Entrada | Saída | Permissão |
|---|---|---|---|
| GET `/suporte/chamados` | Estado, prioridade, cliente, cursor | Fila interna com SLA | Suporte interno |
| POST `/clientes/{clienteId}/suporte/chamados` | Assunto, descrição, categoria, anexo opcional | Chamado com SLA calculado seg a sáb 8h a 18h | Suporte cliente |
| GET `/clientes/{clienteId}/suporte/chamados` | Estado, cursor | Chamados do próprio cliente | Suporte cliente ou interno |
| GET `/suporte/chamados/{chamadoId}` | Nenhuma | Chamado, mensagens e SLA | Suporte interno ou dono do chamado |
| POST `/suporte/chamados/{chamadoId}/mensagens` | Texto e anexo opcional | Mensagem registrada | Participante do chamado |
| PATCH `/suporte/chamados/{chamadoId}` | Estado, prioridade, responsável | Chamado atualizado | Suporte interno |
| POST `/suporte/chamados/{chamadoId}/resolver` | Resumo da solução | Chamado resolvido | Suporte interno |
| GET `/suporte/horario` | Nenhuma | Horário vigente resolvido da variável | Público logado |

Fora do horário, abertura continua permitida e a resposta informa o próximo período útil. Sistema não promete atendimento imediato fora do contrato.

## 13. Integração e administração

| Método e rota | Entrada | Saída | Permissão |
|---|---|---|---|
| GET `/clientes/{clienteId}/integracoes` | Nenhuma | Provedor, conta mascarada, estado, expiração | Interno ou cliente dono | Token nunca volta |
| POST `/clientes/{clienteId}/integracoes/{provedor}/conectar` | Código de autorização do provedor | Integração conectada | Cliente dono ou interno autorizado | Escopo mínimo |
| POST `/clientes/{clienteId}/integracoes/{integracaoId}/desconectar` | Motivo | Integração revogada | Cliente dono ou Thomas | Auditoria |
| POST `/clientes/{clienteId}/integracoes/{integracaoId}/sincronizar` | Tipo de sincronização | Job criado | Interno autorizado | Idempotente por janela |
| GET `/admin/saude` | Nenhuma | API, banco, fila, worker, webhook e backup resumidos | Admin | Sem segredo |
| GET `/admin/filas` | Fila e estado | Tamanho, idade, falha e fila morta | Admin |  |
| POST `/admin/filas/{fila}/mortos/{jobId}/reprocessar` | Motivo | Job reenfileirado | Admin com auditoria | Só job idempotente ou aprovado |
| GET `/admin/auditoria` | Cliente, ator, ação, período, cursor | Auditoria filtrada | Thomas ou admin autorizado | Exportação separada e registrada |
| POST `/admin/exportacoes` | Escopo, formato, motivo | Exportação enfileirada com expiração | Permissão específica e MFA recente | Arquivo assinado e auditado |
| GET `/admin/relatorios/operacao` | Período, nicho | Captação, disparo, cliente, suporte, financeiro e IA | Interno conforme função | Fonte e período no retorno |

## 14. Webhooks recebidos

Webhook responde rápido, valida assinatura, grava evento bruto, deduplica e enfileira. Processamento pesado é do worker.

| Rota | Provedor | Validação | Efeito |
|---|---|---|---|
| GET `/webhooks/meta/whatsapp` | Meta | Token de verificação configurado | Devolve desafio válido |
| POST `/webhooks/meta/whatsapp` | Meta | Assinatura do aplicativo, corpo bruto preservado para conferir | Mensagem, entrega, leitura, template e opt-out viram job |
| POST `/webhooks/meta/ads` | Meta | Assinatura e conta conhecida | Lead de formulário e estado de conta viram job |
| POST `/webhooks/google/ads` | Google quando aplicável | Segredo ou assinatura conforme integração | Conversão e lead viram job, polling cobre o resto |
| POST `/webhooks/pagamento` | Gateway | Assinatura, evento único, valor e contrato conferidos no worker | Pagamento, falha, estorno e assinatura atualizam cobrança |
| POST `/webhooks/email` | Provedor de email | Assinatura | Entrega, abertura quando permitida, bounce e reclamação atualizam contato |

Regras:

- Assinatura inválida: 401 ou 403, evento registrado sem processar efeito, alerta se repetir.
- Evento repetido: 200 com estado duplicado, sem repetir efeito.
- Evento desconhecido: 200 ou 202 com registro ignorado, para não gerar retry infinito do provedor, salvo provedor que exige erro.
- Corpo bruto com dado pessoal tem retenção curta e acesso restrito.
- Resposta 200 não significa efeito concluído. Significa recebido e gravado. Estado do efeito fica em `evento_webhook` e no job.

## 15. Webhooks enviados e integração de saída

Quando a Nyroh avisar sistema externo autorizado, por exemplo CRM parceiro do cliente:

- Assinatura HMAC com segredo por destino, horário no cabeçalho e identificador de evento.
- Retry com backoff, teto, fila morta e tela de reenvio aprovado.
- Carga mínima: tipo, identificador, cliente, horário e link para consultar a API. Dado pessoal só com finalidade e permissão.
- Destino precisa ser HTTPS, com proteção contra SSRF e lista de destino aprovada.
- Evento enviado fica registrado com resposta do destino e tentativa.

Eventos iniciais: `lead.criado`, `lead.quente`, `lead.etapa_alterada`, `contrato.ativo`, `cobranca.paga`, `chamado.resolvido`.

## 16. Limite de taxa e abuso

| Superfície | Limite proposto, variável governada |
|---|---|
| Login e recuperação | Baixo por IP e por conta, com trava progressiva |
| Rota pública | Por IP e por rota |
| API logada | Por usuário e por cliente, maior para leitura do CRM |
| Envio de mensagem | Por cliente, canal, número e janela |
| Disparo | Por lote aprovado, número, BM e provedor, sempre abaixo do limite do provedor |
| IA | Por cliente, finalidade, custo diário e concorrência |
| Exportação | Baixo, com aprovação e MFA recente |
| Webhook | Sem limite que derrube provedor legítimo, com proteção contra corpo gigante e assinatura inválida repetida |

Resposta 429 carrega tempo de espera quando for seguro informar. Limite estourado em canal externo pausa e avisa, não força retry.

## 17. Contrato, teste e mudança da API

- Esquema de entrada e saída versionado no pacote de contrato.
- Teste de rota cobre sucesso, validação, permissão, cliente cruzado, idempotência, paginação e erro de provedor falso.
- Mudança que quebra contrato exige nova versão de caminho ou período de compatibilidade registrado.
- Campo novo opcional é compatível. Remover campo, mudar tipo ou mudar significado é quebra.
- Documentação da API muda no mesmo pacote do código. Rota sem documentação não está pronta.
- Exemplo em documentação usa dado fictício. Nunca telefone, email, token ou nome de cliente real em exemplo.


## Consolidação pós-auditoria, rotas que faltavam

Aprovação de variável separada: POST /variaveis/versoes/{id}/aprovacoes/testar e POST /variaveis/versoes/{id}/aprovacoes/publicar, corpo {decisao, motivo}, saída {aprovacao_id, tipo, status}, erros 403 sem alçada, 409 estado inválido, permissão alçada da camada. Exceções: GET /excecoes, POST /excecoes/{id}/decisao, permissão Thomas ou dono do caminho. Proposta: POST /propostas, GET /propostas/{id}, POST /propostas/{id}/enviar com aprovação quando fora de padrão. Call: POST /calls, PATCH /calls/{id}/resultado. Produção: GET /producao/fila, POST /producao/{id}/qa. Onboarding: GET /clientes/{id}/onboarding, PATCH item. Entrega e relatório: GET /clientes/{id}/entregas, GET /clientes/{id}/relatorios/{periodo}. Agentes: GET /agentes, POST /agentes/{id}/pausar, GET /agentes/{id}/execucoes. Decisão Thomas: GET /decisoes/hoje, POST /decisoes/{id}. Direitos do titular: POST /privacidade/solicitacoes, GET status, permissão encarregado e Thomas. Todas com erro padrão, idempotência em escrita, paginação por cursor em lista e auditoria.
