# Matriz da missão, volta 8, correção do auditor

Último veredito de auditor diferente: 13 sim, 4 parcial, 1 não, sobre
a volta 7. A volta 8 corrigiu internamente os cinco itens apontados,
16, 13, 1, 2 e a consequência no 14. Nenhum auditor independente
novo rodou sobre a volta 8 ainda, então esta matriz não inventa
veredito novo. Ela separa o mecanismo interno provado por execução
do que continua externo e sem prova.

Prova interna executada em 27/12/2026: `python3 scripts/ci_local.py`
verde, 309 testes, cobertura por módulo de 85,1% a 95,7% com piso de
85% por módulo, conferência de SLA nos documentos ok, 17 sondas do
núcleo ok, manifesto de 33 arquivos com SHA-256, `CI LOCAL OK`.
Testes novos da volta 8 em `tests/test_volta8_auditoria.py`, 12
testes, e sondas novas no CI para sandbox, fonte assinada, leitura
do supervisor e aprovador owner-only.

Correções da volta 8, mecanismo interno:

- Item 16, sandbox real: peça só executa no bubblewrap provado por
  sonda na mesma configuração, sem rede, raiz mínima somente
  leitura, escrita só no `/tmp` em tmpfs de 16 MB, uid 65534,
  ambiente limpo, limites de CPU, memória, arquivo, descritores e
  timeout. Member só executa dentro dela, com permissão
  `executar_sandbox`. Sem bwrap ou sem prova, nada executa, fail
  closed, nenhum teste registrado como falha da peça, promoção não
  consome aprovação nem instala. Evidência gravada diz só o provado,
  versão do bwrap, sonda, limites, exit code e hashes.
- Item 13, aprovador alinhado: `AprovadorPrecoValidado` nasce e age
  com `aprovar_excecao`, a mesma permissão de
  `nucleo.aprovar_excecao_preco`, só owner. Admin não nasce
  aprovador de preço, `aprovador_papel` diferente de owner recusa.
- Item 1, fonte assinada: publicar versão que governa assina com
  HMAC-SHA256 cuja chave deriva do segredo do servidor
  `NYROH_FONTE_SEGREDO`, mínimo 32 caracteres e nunca gravado,
  amarrado a tenant, usuário, email e hash da credencial do owner
  da sessão, com hash da versão anterior na cadeia. Carga de
  arquivo, `from_dict`, estado comum e restauração do padrão
  confere cada assinatura. V2 forjada, sem assinatura, adulterada,
  com segredo errado ou sem segredo recusa, fail closed. Única
  versão sem assinatura aceita é o bootstrap canônico v1 exato.
- Item 2, leitura governada: `missao`, `checkpoints`, `painel` e
  `vigia_decisoes` de supervisor que governa exigem sessão interna
  do tenant, viewer fora. Persistido sem autoridade ligada não lê.
  Rascunho em memória sem autoridade lê sem sessão e não governa.
- Item 14, consequência: `publicar_fonte` e `aprovar_excecao` só
  owner, `executar_sandbox` owner, admin e member, as três em
  `ACOES_SENSIVEIS`, no manifesto e nas sondas do CI.

| Item | Mecanismo interno | Externo pendente |
|---|---|---|
| 1 Fonte única | sim, selada, versionada e assinada pelo owner | segredo de produção e autoridade de preço em operação real |
| 2 Supervisor mecânico | sim, estado, handoff e leitura governada com sessão | operação com time real |
| 3 Três cérebros | sim, precedência e conflito | conteúdo real de nicho e cliente |
| 4 Onboarding comercial | sim, validação e SLA | cliente real entrando |
| 5 Social editorial | sim, pauta e métrica | conta e publicação reais |
| 6 Site, SEO, GEO e Google | sim, validadores e painel | site, Google e medição reais |
| 7 Tráfego | sim, contrato e decisão | Meta e Google Ads com verba |
| 8 CRM timeline | sim, linha do tempo | base real de leads |
| 9 WhatsApp | sim, classificação e rascunho | número, API e envio reais |
| 10 Suporte | sim, SLA comercial | atendimento real |
| 11 Placar de dinheiro | sim, gargalo e dono | número real de caixa |
| 12 Retenção | sim, máquina de estados | cliente real retido |
| 13 Cobrança | sim, ator validado, aprovador de preço owner-only e reconciliação | pagamento real recebido |
| 14 Banco, login, papéis, tenant e backup | sim, schema 6, permissões e ações sensíveis da volta 8 | hospedagem e conta reais |
| 15 Teste automático e CI | sim, CI local verde com 17 sondas | execução remota no GitHub, workflow instala bubblewrap |
| 16 Autocriação | sim, sandbox bubblewrap provada e instalação | bwrap no host de produção e peça promovida em operação |
| 17 Poda por índice | sim, vigente único no banco | apagar legado, decisão de Thomas |
| 18 Núcleo base mínimo sem agente | sim, mecanismo | front oficial sobre a base |

## Externo restante, com dono

1. Reauditoria independente sobre a volta 8: supervisor agenda,
   auditor diferente de quem executou. Até lá o veredito segue
   13 sim, 4 parcial, 1 não.
2. Segredo do servidor de produção `NYROH_FONTE_SEGREDO` e
   bubblewrap no host de produção: Thomas ou quem implanta define,
   sem segredo fonte além do bootstrap não publica nem carrega e
   sem bwrap nenhuma peça executa, por desenho fail closed.
3. Execução remota do CI no GitHub: depende de repositório remoto e
   push, decisão de Thomas. Workflow presente, instala bubblewrap
   e chama o mesmo script, sem execução remota afirmada.
4. Contas e credenciais reais de Meta, Google, WhatsApp e pagamento:
   Thomas fornece e aprova, gasto só com aprovação específica.
5. Deploy, hospedagem e front oficial: blueprint fechado e imagem
   primeiro, aprovação de Thomas.
6. Cliente real operando e resultado de venda: operação comercial,
   fora desta base.
7. Apagar legado: decisão de Thomas, poda aqui é índice, nunca apagar.

Nada gasto, enviado, apagado ou fechado nesta missão.
