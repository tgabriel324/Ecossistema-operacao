# Nyroh Ecossistema

Fonte única versionada da inteligência Nyroh para Thomas, Raphael e Luiz. Repositório privado `nyroh-ecossistema`.

## Comece aqui

1. [Entrada Raphael](docs/entrada-raphael/00-COMECE-AQUI.md), ordem de leitura e papéis.
2. [Operação pós entrada](docs/entrada-raphael/01-operacao/OPERACAO-POS-ENTRADA.md), onboarding, entrega, retenção, crise e checklists.
3. [Sistema Nyroh](docs/sistema/README.md), oferta, nichos, cérebros, fluxo, telas, dados, integrações e runbooks.
4. [Ecossistema de agentes](agents/ecossistema/README.md), 13 casas, núcleo, nível mercado, testes e estado real.
5. [Esqueleto mãe](skeleton/molde-perfeito/README.md) e [arquiteto](skeleton/arquiteto/README.md), molde, autocriação e scripts.
6. [Boilerplates](boilerplates/empresa/BOILERPLATE.md), empresa, vencedor Nyroh e GEO.
7. [Vektor](vektor/HIERARQUIA-OFICIAL.md), hierarquia e canais. Código de produção do Vektor fica no repositório próprio dele.
8. [Estado e cobertura](docs/ESTADO-E-COBERTURA.md), o que está sim, parcial ou não, sem fingir produção.
9. [Manifest](manifest.json), proveniência arquivo por arquivo, hash, redações e quarentena.

## Mapa

- `agents/`: ecossistema com 13 casas e cérebros de cliente, tráfego e guardião.
- `skeleton/`: molde perfeito e arquiteto de agentes.
- `packages/`: gestor de tráfego construído, gestor de onboarding construído e Guardião executável.
- `boilerplates/`: empresa, oferta vencedora e método GEO.
- `docs/`: sistema, operação, entrada Raphael e oferta.
- `ops/`: DataStorm sanitizado, regras, vigia e QA, sem registro de leads.
- `assets/`: plano de R$ 1.000, VSL, carrossel Jevons e documento de operação.
- `scripts/`: varredura de segredos e smoke test do repositório.

## Regras

Nunca commitar segredo, `.env` real, banco vivo, sessão, dado de cliente ou contato privado. Use `.env.example`. Estado de execução fica fora do Git. Parcial nunca vira pronto. Admin Nyroh, Money Machine e MOVAI estão pausados e fora desta frente ativa.

## Verificação

```bash
python3 scripts/scan_secrets.py
python3 scripts/smoke.py
python3 scripts/verify_manifest.py
python3 agents/ecossistema/testes/rodar_todos.py
```
