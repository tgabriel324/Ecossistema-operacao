# Arquivo histórico (`archive/`)

Esta pasta preserva sem perda o material de laboratório e versões históricas anteriores à unificação do **Nyroh OS**:

- `archive/skeleton/` — molde antigo e experimentos iniciais do arquiteto.
- `archive/ops/` — regras sanitizadas antigas do DataStorm e QA histórico.
- `archive/agents_ecossistema_nivel-mercado/` — rodadas históricas de avaliação.
- `archive/gestor-trafego-voltas/` — testes históricos `frente-b-volta*.test.js` em drift após expansão de fixtures.
- `archive/gestor-trafego-bruto/`: primeira versão, em quatro frentes, do gestor de tráfego.
- `archive/gestor-trafego-listas/`: listas mestras das voltas 1 a 26. A vigente é `packages/gestor-trafego-construido/docs/LISTA-MESTRA.md`.

O script `scripts/verify_manifest.py` valida os hashes SHA-256 originais apontando para estes caminhos arquivados sem falsificar proveniência.
