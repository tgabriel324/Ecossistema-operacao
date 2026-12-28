# O que falta trazer da máquina antiga

Vários documentos citam `~/workspace/...`, uma pasta que existia na máquina onde o projeto nasceu. Conferido em 27/12/2026 comparando cada citação com o `manifest.json`.

## Já está aqui, só mudou de lugar

| Citado como | Aqui é |
|---|---|
| `agente-arquiteto` | `archive/skeleton/arquiteto` |
| `agente-molde-perfeito` | `archive/skeleton/molde-perfeito` |
| `boilerplate-empresa` | `boilerplates/empresa/BOILERPLATE.md` |
| `boilerplate-vencedor-nyroh` | `boilerplates/vencedor-nyroh/BOILERPLATE-VENCEDOR.md` |
| `custom-skills/gestor-cliente-cerebro`, `gestor-trafego-cerebro` | `agents/cerebros/gestor-cliente`, `agents/cerebros/gestor-trafego` |
| `geo-metodo-nyroh` | `boilerplates/geo-nyroh/METODO-GEO-NYROH.md` |
| `gestor-onboarding` | `packages/gestor-onboarding-construido` (24 arquivos de 517) |
| `gestor-trafego-agente` | `packages/gestor-trafego-construido` e `archive/gestor-trafego-*` |
| `guardiao-qualidade-maxima` | `packages/guardiao-qualidade-maxima` |
| `nyroh-ecossistema-agentes` | `agents/ecossistema` |
| `nyroh-ecossistema-roadmap-2026-12-27` | `packages/nyroh-core` |
| `nyroh-sistema-documentacao` | `docs/sistema` |
| `datastorm-pipeline` (parte) | `archive/ops/datastorm` |

## Não está aqui e faz falta

| Pasta | Por que importa | Quem traz |
|---|---|---|
| `gestor-cliente` | O CRM antigo e a ponte de WhatsApp, 10.078 arquivos. Se houver conversa real, ela serve de prova para a IA. | Thomas |
| `armazem-conversas` | Conversas guardadas. Entram em `evals/` com nome trocado, num arquivo que nunca sobe. | Thomas |
| `agents/ecossistema/agentes/auditor-guardiao/estado/provas-pecas.jsonl` | O registro das aprovações do auditor. Sem ele a distribuição de peças entre agentes fica bloqueada, de propósito. | Thomas |
| `vektor-guardiao-base-boa`, `vektor-deploy-2026-12-21` | Base usada pelo construtor de funis e por `test_validador.py`. | Thomas |
| `nyroh-primeiro-post-jevons-v2/logo-fonte` | Logo que os scripts de PDF em `assets/plano-1000/scripts` usam. | Thomas |
| `central-clientes`, `benchmarking-auhappy` | Referência de produto e design. | Thomas |

O que foi separado na importação por poder ter segredo ou dado pessoal está em `manifest.json`, na lista `quarantine` (51 itens).

## Pode ficar para trás

Notas soltas de outros projetos (`kael`, `negocio-kael-*`, `money-machine-os`, `research_notes`, `cortex-*`, `vyroh`, `ideias` e parecidas). São citadas uma ou duas vezes e nenhum código depende delas.

## Como trazer

Copie para uma pasta fora do repositório, tire token, sessão, telefone e nome de cliente, e só então mova para dentro. `python scripts/scan_secrets.py` confere antes de subir.
