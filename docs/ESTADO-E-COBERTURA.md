# Estado e cobertura — Nyroh OS v2

Atualizado com foco exclusivo na **Nyroh** (sem Vektor na aplicação). Parcial nunca é tratado como pronto.

## Matriz honesta

| Área | Item | Status | Evidência / Bloqueio | Dono |
|---|---|---|---|---|
| Segurança & Auth | Login seguro, 9 papéis, RBAC, bootstrap protegido (`401`) | sim | `server/auth.ts`, `server/security.ts`, `tests/qa.ts` | — |
| Segurança & Auth | Isolamento real por tenant e bloqueio de custo interno para cliente | sim | Testado na API + `ClientPortal` separado | — |
| Segurança & Auth | Rate limit, SSRF guard, recuperação de senha e log de auditoria | sim | `server/security.ts`, `server/scripts-pool.ts`, `audit_logs` | — |
| Banco | SQL real (`node:sqlite`), migrations, transações, 30+ tabelas e backup/restore | sim | `server/db.ts` + teste automatizado de backup/restore | — |
| Banco | Postgres/Firestore gerenciado em nuvem | nao | Firebase recusado pelo usuário; SQLite local ativo | Thomas |
| Experiência | Área do Cliente (8 telas mobile-first) e Cockpit Interno (7 telas) | sim | `src/components/ClientPortal.tsx` e `InternalCockpit.tsx` | — |
| Agentes & Fila | 17 agentes, 6 scripts reais, webhooks idempotentes offline-safe | sim | `server/db.ts`, `server.ts` `/api/webhooks/:provider` | — |
| IA & Sandbox | 7 fluxos Gemini estruturados server-side com custo registrado | parcial | Fluxos prontos; falta `GEMINI_API_KEY` nos Secrets | Thomas |
| IA & Sandbox | Fronteira forte para execução de código não confiável em produção | parcial | `node:vm` + segregação de auditor; prod exige container isolado | Engenharia |
| Integrações | WhatsApp Cloud, Meta, Google Ads, GBP, DNS, E-mail, Gateway, Storage | nao | 10 adaptadores honestos aguardando credenciais oficiais | Thomas / Cliente |
| Repositório | README, `archive/`, `verify_manifest.py`, `smoke.py`, `scan_secrets.py` | sim | Links e hashes validados | — |
| Repositório | Tornar repositório GitHub privado | nao | Configuração externa no GitHub | Thomas |
| Auditoria | Auditor humano independente + prints reais com cliente piloto | nao | Aguarda teste com Thomas, Raphael, Luiz e cliente real | Thomas / Raphael |

## Regras

- `EXEMPLO` nunca é exibido como dado real.
- `NYROH_ENV=production` não carrega dados de exemplo nem troca rápida de papel.
- Nenhum segredo, banco vivo ou dado real de cliente deve entrar no Git.
