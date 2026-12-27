# Nyroh OS — Operação de Demanda e Receita

Sistema operacional da **Nyroh** para empresas locais (entrada R$ 1.000/mês sem fidelidade, downsell R$ 380, verba de anúncio separada e paga direto nas contas do cliente).

> **Aviso importante de segurança (repositório público):** este repositório foi importado como referência em `tgabriel324/Ecossistema-operacao`. **Torne o repositório privado no GitHub** antes de adicionar qualquer processo confidencial, e **nunca** commite `.env`, banco vivo (`data/*.db`), tokens, sessões ou dados reais de clientes.

## Comece aqui

1. [Entrada Raphael](docs/entrada-raphael/00-COMECE-AQUI.md) — ordem de leitura e papéis.
2. [Operação pós entrada](docs/entrada-raphael/01-operacao/OPERACAO-POS-ENTRADA.md) — onboarding, entrega, retenção e crise.
3. [Sistema Nyroh](docs/sistema/README.md) — oferta, nichos, cérebros, fluxo e integrações.
4. [Ecossistema de agentes](agents/ecossistema/README.md) — 13 casas originais + núcleo.
5. [Arquivo histórico](archive/README.md) — `skeleton`, `ops`, `nivel-mercado` e voltas antigas preservados com hash verificado.
6. [Boilerplates](boilerplates/empresa/BOILERPLATE.md) — empresa, oferta vencedora e GEO.
7. [Estado e cobertura](docs/ESTADO-E-COBERTURA.md) — matriz honesta (`sim` / `parcial` / `nao`).
8. [Inteligência Nyroh](docs/inteligencia/README.md): regras, oferta vigente, site/SEO/GEO, diagnóstico, social/vídeo, tráfego, CRM/pós-venda, atendimento, exemplos e QA para Raphael e Luiz entregarem com qualidade máxima.
9. [Manifest](manifest.json) — proveniência arquivo por arquivo e SHA-256.
10. [Integração Nyroh Roadmap](docs/INTEGRACAO-NYROH-ROADMAP.md) — mecanismo dos 18 itens ligado peça por peça neste projeto, fonte única em `shared/nyroh-fonte-unica.ts`, ponte em `server/nyroh-integracao.ts`, gate em `scripts/verify_integracao_nyroh.py`.

## Arquitetura do app (`server.ts` + `src/`)

- **Banco real:** `node:sqlite` (`server/db.ts`) com migrations versionadas (`schema_migrations`), WAL, chaves estrangeiras, transações, backup/restore e 30+ tabelas (`tenant_id` em todo registro de cliente).
- **Segurança e RBAC (9 papéis):** `thomas`, `kael`, `raphael`, `luiz`, `vitor`, `cliente_dono`, `cliente_equipe`, `auditor`, `sistema`. Zero dados entregues antes do login (`/api/bootstrap` exige Bearer token HMAC de 12h). Rate limiting e proteção SSRF ativos.
- **Área do Cliente (8 telas mobile-first):** Hoje, Clientes e leads, Operação, Aprovações, Resultado, Informações essenciais, Arquivos e conta (LGPD), Ajuda.
- **Cockpit Interno Nyroh (7 telas, sem Vektor):** Dono, Operação, Clientes, Frentes, Agentes e scripts (17 agentes + 6 scripts reais + autocriação em sandbox com auditor diferente), Financeiro e margem, Qualidade e 10 adaptadores de integração.
- **Webhooks idempotentes:** `POST /api/webhooks/:provider` captura leads e confirmações de pagamento mesmo se a IA estiver indisponível.

## Como rodar local

```bash
npm install
cp .env.example .env
# Modo demo (seed claramente marcado EXEMPLO):
npm run dev
# Modo produção (sem dados de exemplo):
# NYROH_ENV=production SESSION_SECRET=<segredo-forte> NYROH_ADMIN_PASSCODE=<codigo> npm run build && npm start
```

## Verificação

```bash
npm run lint
npm run build
npm test
python3 scripts/scan_secrets.py
python3 scripts/smoke.py
python3 scripts/verify_manifest.py
python3 scripts/verify_integracao_nyroh.py
```

## Estado real (sem fingir produção)

- **Banco em nuvem (Postgres/Firestore):** pendente — SQLite local ativo no servidor (com backup/restore testados).
- **Integrações externas (WhatsApp Cloud, Meta, Google Ads, GBP, Gateway, Storage, E-mail):** adaptadores honestos prontos aguardando credenciais oficiais.
- **IA Gemini server-side:** 7 rotas prontas; exige `GEMINI_API_KEY` no servidor.
- **Repositório privado & auditoria humana independente:** ações pendentes com Thomas/Raphael.
