# Arquivo histórico (`archive/`)

Esta pasta preserva sem perda o material de laboratório e versões históricas anteriores à unificação do **Nyroh OS**:

- `archive/skeleton/` — molde antigo e experimentos iniciais do arquiteto.
- `archive/ops/` — regras sanitizadas antigas do DataStorm e QA histórico.
- `archive/agents_ecossistema_nivel-mercado/` — rodadas históricas de avaliação.
- `archive/gestor-trafego-voltas/` — testes históricos `frente-b-volta*.test.js` em drift após expansão de fixtures.

O script `scripts/verify_manifest.py` valida os hashes SHA-256 originais apontando para estes caminhos arquivados sem falsificar proveniência.
