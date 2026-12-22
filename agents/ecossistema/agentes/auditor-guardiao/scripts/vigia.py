#!/usr/bin/env python3
"""Vigia barato: silencioso sem novidade, wake so no importante."""
import json
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent


def vigiar():
    fila = CASA / "fila" / "fila.jsonl"
    if not fila.exists():
        return {"wake": False, "motivo": "sem novidade"}
    linhas = [json.loads(l) for l in fila.read_text(encoding="utf-8").splitlines() if l.strip()]
    urgentes = [l for l in linhas if l.get("wake")]
    estado = CASA / "estado" / "vigia.json"
    vistos = 0
    if estado.exists():
        vistos = json.loads(estado.read_text(encoding="utf-8")).get("vistos", 0)
    novos = urgentes[vistos:]
    estado.parent.mkdir(parents=True, exist_ok=True)
    estado.write_text(json.dumps({"vistos": len(urgentes)}), encoding="utf-8")
    return {"wake": bool(novos), "novos_urgentes": len(novos)}


if __name__ == "__main__":
    print(json.dumps(vigiar(), ensure_ascii=False))
