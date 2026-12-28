#!/usr/bin/env python3
"""Confere o projeto inteiro. E o mesmo comando do CI.

Uso: python scripts/conferir.py [casa] [nucleo] [casas] [app]
Sem argumento roda tudo. As partes nao dependem uma da outra, entao rodam
ao mesmo tempo, quatro por vez. No fim mostra o que passou, o que falhou e
o que nao deu para rodar aqui.
"""
import os
import pathlib
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed

RAIZ = pathlib.Path(__file__).resolve().parents[1]
PY = sys.executable
CORE = "packages/nyroh-core"
os.environ.setdefault("PYTHONIOENCODING", "utf-8")
os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
os.environ.setdefault("NYROH_PYTHON", PY)
# Somente para teste. Producao define o seu, com 32 letras ou mais.
os.environ.setdefault("NYROH_FONTE_SEGREDO", "segredo-somente-de-teste-local-0123456789")
npm = shutil.which("npm") or "npm"

GRUPOS = {
    "casa": [
        ("segredos no codigo", [PY, "scripts/scan_secrets.py"], "."),
        ("estrutura", [PY, "scripts/smoke.py"], "."),
        ("integracao", [PY, "scripts/verify_integracao_nyroh.py"], "."),
        ("procedencia", [PY, "scripts/verify_manifest.py"], "."),
    ],
    "nucleo": [
        ("sondas do nucleo", [PY, "scripts/ci_local.py", "--sondas"], CORE),
        ("testes do nucleo", [PY, "scripts/ci_local.py"], CORE),
        ("servidor do nucleo", [PY, "services/nucleo/testes/test_servidor.py"], "."),
    ],
    "casas": [
        ("testes das casas", [PY, "agents/ecossistema/testes/rodar_todos.py"], "."),
        ("ponta a ponta das casas", [PY, "agents/ecossistema/e2e.py"], "."),
    ],
    "app": [
        ("tipos", [npm, "run", "lint"], "."),
        ("testes do app: banco", [npm, "run", "test:banco"], "."),
        ("testes do app: servidor", [npm, "run", "test:servidor"], "."),
        ("testes do app: ia", [npm, "run", "test:ia"], "."),
        ("build", [npm, "run", "build"], "."),
        ("pacote de trafego", [npm, "test", "-w", "packages/gestor-trafego-construido"], "."),
    ],
}

pedidos = sys.argv[1:] or list(GRUPOS)
if any(p not in GRUPOS for p in pedidos):
    sys.exit(__doc__)
resultado, passos = [], []
for grupo in pedidos:
    daqui = GRUPOS[grupo]
    if grupo == "nucleo" and not shutil.which("bwrap"):
        # A sandbox do nucleo so existe no Linux. Dizer que nao rodou e
        # diferente de dizer que passou.
        resultado += [("NAO RODOU", n + " (precisa de Linux com bubblewrap)") for n, _, _ in daqui[:2]]
        daqui = daqui[2:]
    passos += daqui


def rodar(passo):
    nome, comando, pasta = passo
    r = subprocess.run(comando, cwd=RAIZ / pasta, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return nome, r.returncode == 0, r.stdout.decode("utf-8", "replace")


sys.stdout.reconfigure(encoding="utf-8")
with ThreadPoolExecutor(4) as fila:
    for feito in as_completed([fila.submit(rodar, p) for p in passos]):
        nome, ok, saida = feito.result()
        # De quem passou basta o fim; de quem falhou, tudo.
        print(f"\n== {nome}\n" + (saida if not ok else "\n".join(saida.splitlines()[-4:])), flush=True)
        resultado.append(("ok" if ok else "FALHOU", nome))
print("\n" + "\n".join(f"{e:10} {n}" for e, n in resultado))
sys.exit(any(e == "FALHOU" for e, _ in resultado))
