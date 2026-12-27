# Integração do mecanismo Nyroh no projeto original

Data: 27/12/2026. Decisão de Thomas: deixar do jeito que tem que ser,
mecanismo ligado no projeto original, não ilha em pasta separada.

O mecanismo executável dos 18 itens vive em
`nyroh-ecossistema-roadmap-2026-12-27/` (Python, 309 testes locais).
Esta integração liga esse mecanismo nas peças que já existiam neste
repositório, sem apagar legado. Poda aqui é índice e classificação.

## O que foi ligado em código

1. Fonte única: `shared/nyroh-fonte-unica.ts` é o espelho executável
   da fonte selada. R$ 1.000 direto, downsell R$ 380, sem fidelidade,
   sem promessa de resultado, suporte segunda a sábado das 8h às 18h,
   SLA por prioridade. `server.ts` cria tenant com `precoPlanoBrl(plano)`
   e expõe leitura autenticada em `GET /api/nyroh/fonte-unica`.
   `server/db.ts` semeia a organização lendo preço da fonte.
2. Ponte de decisão: `server/nyroh-integracao.ts`, funções puras sem
   banco e sem rede. Supervisor e vigia de silêncio, tráfego
   matar/manter/escalar/aguardar, placar de dinheiro com gargalo,
   retenção, régua de cobrança e trava de WhatsApp. A ponte decide,
   quem executa continua sendo o app original. Nada aqui gasta,
   envia, apaga ou fecha negócio.
3. Caller real da ponte: placar na rota interna, trava de WhatsApp antes de gastar IA no rascunho, régua de cobrança no worker de atraso. Vigia, tráfego e retenção seguem decisão testada aguardando caller no fluxo, parcial nomeado.
4. Teste ligado: `tests/nyroh-integracao-qa.ts` roda no `npm test`,
   ao lado de `tests/qa.ts`.
5. Gate: `scripts/verify_integracao_nyroh.py` reprova preço hardcoded
   de volta, fonte divergente e divergência conhecida fora de arquivo
   classificado. Entra na verificação do README raiz.

## Peça por peça, mecanismo e peça original

| Item | Mecanismo | Peça original neste repo | Ligação |
|---|---|---|---|
| 1 Fonte única | fonte_supervisor.py | shared/nyroh-fonte-unica.ts, server.ts, server/db.ts | preço e suporte lidos da fonte, rota interna, gate |
| 2 Supervisor | fonte_supervisor.py, vigia 5/10 min | agents/ecossistema/agentes/arquiteto, queue_jobs com dono, prazo e prova, server/worker.ts | decisaoVigiaSilencio na ponte, fila original executa |
| 3 Três cérebros | cerebros mãe, nicho, cliente | agents/cerebros, client_brains, niche_brains, docs/sistema/04 | ficha do app é o cérebro de cliente, precedência do mecanismo manda em conflito de preço e SLA |
| 4 Onboarding | onboarding comercial estruturado | packages/gestor-onboarding-construido, POST /api/tenants, PATCH onboarding | tenant nasce com preço da fonte, etapa de onboarding no banco |
| 5 Social | social editorial por nicho | content_assets, POST /api/ai/social-pack, docs/inteligencia/04 | pauta e métrica de dinheiro do mecanismo, publicação real depende de conta |
| 6 Site SEO GEO | validadores e painel GEO | site_pages, scripts-pool validador schema, POST /api/ai/site-seo-geo | validador original mais painel do mecanismo, sem promessa de posição |
| 7 Tráfego | contrato único, motor de decisão | packages/gestor-trafego-construido, campaigns, POST /api/ai/traffic-ads | decisaoTrafego na ponte, gasto só com aprovação e verba do cliente |
| 8 CRM | linha do tempo única | leads, messages, quotes, sales, losses, work_orders | timeline do app, gargalo do placar nomeia a etapa travada |
| 9 WhatsApp | classificação e rascunho supervisionado | messages, POST /api/ai/whatsapp-reply, agents/cerebros/gestor-cliente | whatsappPodeResponder trava opt-out e janela de 24h |
| 10 Suporte | SLA único em horário comercial | support_tickets, rotas /api/support | SLA da fonte única, segunda a sábado das 8h às 18h |
| 11 Placar | placar único de dinheiro | payments, sales, cost_ledger, computeAllMargins | placarDinheiro nomeia gargalo, sem somar canal duas vezes |
| 12 Retenção | máquina de estados | contracts, tenants saude_conta e risco_cancelamento, docs/sistema/14 | estadoRetencao na ponte |
| 13 Cobrança | máquina de estados e régua | payments, worker marca atraso e cria job com dedup | etapaCobranca na ponte, acima de 15 dias escala para Thomas |
| 14 Banco e login | schema, papéis, tenant, backup | server/db.ts node:sqlite, server/auth.ts, 9 papéis | app original já é a casa, mecanismo não duplica banco |
| 15 Teste e CI | CI local 309 testes | tests/qa.ts, tests/nyroh-integracao-qa.ts, scripts de verificação | npm test roda os dois, gate de integração no README |
| 16 Autocriação | sandbox, auditor diferente, revogação | server/sandbox.ts, rotas /api/scripts, bibliotecario-distribuidor | sandbox do app mais regra do mecanismo, promoção exige auditor diferente |
| 17 Poda | índice vigente e superado | archive, boilerplates, manifest.json | classificação abaixo, nada apagado |
| 18 Núcleo base | base mínima sem agente | server.ts, src, shared | agente é módulo sobre a base, nunca a base |

## Poda, vigente e superado, sem apagar

Vigente e mandando: fonte única, este documento, docs/inteligencia,
docs/sistema, app em server.ts, server, src e shared, mecanismo em
nyroh-ecossistema-roadmap-2026-12-27.

Superado como regra, preservado como histórico e referência:
boilerplates/vencedor-nyroh com entrada de 380 e recorrência de 550,
referências antigas em agents/cerebros com suporte 8h30-18h30 e
economia de site único, archive inteiro. Esses arquivos não mandam
em preço, horário nem SLA. O gate ignora só esses caminhos
classificados e reprova a mesma divergência em qualquer outro lugar.

## O que continua externo, com dono

1. CI remoto verde no GitHub: workflow depende de permissão de
   workflows do app GitHub, decisão e liberação de Thomas. O CI antigo
   já falhava no passo das 13 casas antes desta integração.
2. Contas reais de Meta, Google, WhatsApp e pagamento, com gasto só
   com aprovação específica de Thomas e verba na conta do cliente.
3. Deploy, hospedagem e front oficial sobre a base, com blueprint
   fechado e imagem primeiro.
4. Cliente real operando, resultado de venda e retenção medida.
5. Apagar legado classificado como superado, só com decisão de Thomas.
6. Repositório privado, pendente desde a importação, dono Thomas.
7. Natureza do downsell de R$ 380: docs/sistema fala pagamento único, app e fonte tratam como mensalidade recorrente do plano downsell_380. Conflito classificado aqui, decisão de Thomas, fonte não muda sozinha.

Nada gasto, enviado para fora além deste push autorizado, apagado ou
fechado nesta integração.
