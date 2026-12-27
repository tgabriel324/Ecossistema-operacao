#!/usr/bin/env python3
"""Gate da integração Nyroh no projeto original.

Prova, sem executar código do app, que:
1. A fonte única existe em shared/nyroh-fonte-unica.ts com R$ 1.000,
   downsell R$ 380, suporte segunda a sábado das 8h às 18h e sem
   promessa de resultado.
2. server.ts e server/db.ts leem preço da fonte, sem mensalidade
   hardcoded na criação de tenant nem no seed da organização.
3. A ponte de decisão existe e o teste dela está ligado no npm test.
4. O mecanismo Python continua presente na pasta do roadmap.
5. Divergência conhecida (R$ 550 de recorrência, R$ 380 como entrada,
   suporte 8h30-18h30) só aparece em arquivo de histórico, hipótese
   ou referência antiga classificada na poda. Fora disso, reprova.

Poda aqui é índice e classificação, nunca apagar legado.
Uso: python3 scripts/verify_integracao_nyroh.py [raiz]
"""
import pathlib
import re
import sys

root = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1]
erros: list[str] = []
avisos: list[str] = []


def ler(rel: str) -> str:
    p = root / rel
    if not p.exists():
        erros.append(f"ausente: {rel}")
        return ""
    return p.read_text(encoding="utf-8", errors="replace")


fonte = ler("shared/nyroh-fonte-unica.ts")
for trecho in ["ofertaCentavos: 100_000", "downsellCentavos: 38_000",
               "inicioHora: 8", "fimHora: 18", "promessaResultado: false",
               "precoPlanoBrl"]:
    if trecho not in fonte:
        erros.append(f"fonte única sem: {trecho}")

server = ler("server.ts")
if "nyroh-fonte-unica" not in server or "precoPlanoBrl(plano)" not in server:
    erros.append("server.ts não lê preço da fonte única")
if 'plano === "downsell_380" ? 380 : 1000' in server:
    erros.append("server.ts ainda tem mensalidade hardcoded 380/1000")
if "/api/nyroh/fonte-unica" not in server:
    erros.append("server.ts sem rota interna da fonte única")

db = ler("server/db.ts")
if "nyroh-fonte-unica" not in db or "FONTE_UNICA.ofertaCentavos / 100" not in db:
    erros.append("server/db.ts não lê preço da organização da fonte única")

ponte = ler("server/nyroh-integracao.ts")
for fn in ["decisaoVigiaSilencio", "decisaoTrafego", "placarDinheiro",
           "estadoRetencao", "etapaCobranca", "whatsappPodeResponder"]:
    if fn not in ponte:
        erros.append(f"ponte sem decisão: {fn}")

pkg = ler("package.json")
if "nyroh-integracao-qa" not in pkg:
    erros.append("npm test não roda tests/nyroh-integracao-qa.ts")

mecanismo = root / "nyroh-ecossistema-roadmap-2026-12-27/src/nyroh_core/fonte_supervisor.py"
if not mecanismo.exists():
    erros.append("mecanismo Python ausente na pasta do roadmap")

readme = ler("README.md")
if "INTEGRACAO-NYROH-ROADMAP" not in readme:
    erros.append("README raiz não aponta a integração")

# Divergência conhecida fora de histórico/hipótese/referência classificada.
# Classificados na poda (docs/INTEGRACAO-NYROH-ROADMAP.md): boilerplate
# vencedor antigo, referências de cérebro antigas e archive inteiro.
classificados = ("archive/", "boilerplates/vencedor-nyroh/",
                 "agents/cerebros/", "nyroh-ecossistema-roadmap-2026-12-27/")
padroes = [
    (re.compile(r"R\$\s?550"), "recorrência R$ 550 divergente da fonte"),
    (re.compile(r"(entrada de|primeiro m[eê]s (de|por))\s*R\$\s?380|R\$\s?380\s+(de entrada|no primeiro m[eê]s(?!.*nunca))", re.I), "R$ 380 como entrada divergente da fonte"),
    (re.compile(r"8h30\s*(as|às|-)\s*18h30"), "suporte 8h30-18h30 divergente da fonte"),
]
skip = {".git", "node_modules", "dist", "data", "__pycache__"}
for p in root.rglob("*"):
    if not p.is_file() or p.suffix not in {".md", ".ts", ".tsx"}:
        continue
    rel = p.relative_to(root).as_posix()
    if any(part in skip for part in p.parts) or rel.startswith(classificados):
        continue
    if rel in {"scripts/verify_integracao_nyroh.py", "docs/INTEGRACAO-NYROH-ROADMAP.md",
               "shared/nyroh-fonte-unica.ts"}:
        continue
    texto = p.read_text(encoding="utf-8", errors="replace")
    for padrao, rotulo in padroes:
        if padrao.search(texto):
            erros.append(f"{rel}: {rotulo}")

# Compara valores do espelho TypeScript com o mecanismo Python.
if mecanismo.exists():
    py = mecanismo.read_text(encoding="utf-8", errors="replace")
    for trecho_py, trecho_ts in [("oferta_centavos: int = 100_000", "ofertaCentavos: 100_000"),
                                  ("downsell_centavos: int = 38_000", "downsellCentavos: 38_000"),
                                  ("suporte_inicio_hora: int = 8", "inicioHora: 8"),
                                  ("suporte_fim_hora: int = 18", "fimHora: 18")]:
        if trecho_py not in py or trecho_ts not in fonte:
            erros.append(f"espelho TS diverge do mecanismo Python: {trecho_ts}")

print("integracao_nyroh", "erros", len(erros), "avisos", len(avisos))
for e in erros:
    print("ERRO", e)
for a in avisos:
    print("AVISO", a)
sys.exit(1 if erros else 0)
