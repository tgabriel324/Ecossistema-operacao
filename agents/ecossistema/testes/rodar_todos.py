#!/usr/bin/env python3
"""Roda teste de cada casa em processo separado, sem colisao de modulo."""
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CODIGO = """
import functools, importlib.util, sys, tempfile
# No Windows um banco ainda aberto impede apagar a pasta temporaria.
tempfile.TemporaryDirectory = functools.partial(
    tempfile.TemporaryDirectory, ignore_cleanup_errors=True)
spec = importlib.util.spec_from_file_location("teste_casa", sys.argv[1])
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
total = 0
for nome in sorted(dir(mod)):
    if nome.startswith("test_"):
        getattr(mod, nome)()
        total += 1
print(total)
"""


def main():
    total = falhas = 0
    casas = sorted(p for p in (RAIZ / "agentes").iterdir() if p.is_dir())
    sem_teste = [p.name for p in casas if not list((p / "testes").glob("test_*.py"))]
    if len(casas) != 13 or sem_teste:
        print(f"casas {len(casas)}, sem teste {sem_teste}")
        return 1
    for teste in sorted((RAIZ / "agentes").glob("*/testes/test_*.py")):
        r = subprocess.run([sys.executable, "-c", CODIGO, str(teste)],
                           capture_output=True, text=True)
        if r.returncode == 0:
            total += int(r.stdout.strip().splitlines()[-1])
            print(f"OK {teste.parent.parent.name}")
        else:
            falhas += 1
            print(f"FALHA {teste.parent.parent.name}\n{r.stderr}")
    print(f"{total} testes passando, {falhas} casas com falha")
    return 1 if falhas else 0


if __name__ == "__main__":
    raise SystemExit(main())
