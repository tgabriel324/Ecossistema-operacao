#!/usr/bin/env python3
"""Vigia barato: silencio sem novidade, wake so no importante."""
import json, sys
from pathlib import Path
def main():
    fila = Path(__file__).resolve().parent.parent / "fila.json"
    itens = json.loads(fila.read_text()) if fila.exists() else []
    graves = [i for i in itens if i.get("grave")]
    if not graves:
        return 0  # silencio, nenhum wake gasto
    print(json.dumps({"acordar": True, "motivo": "item grave", "itens": graves}))
    return 2
if __name__ == "__main__":
    sys.exit(main())
