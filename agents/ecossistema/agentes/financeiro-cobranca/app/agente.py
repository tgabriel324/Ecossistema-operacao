#!/usr/bin/env python3
"""Porta da casa. O runtime comum fica em nucleo/runtime.py."""
import sys
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CASA.parent.parent / "nucleo"))
sys.path.insert(0, str(CASA / "app"))
import regras  # noqa: E402
from runtime import Runtime  # noqa: E402

RUNTIME = Runtime(CASA, regras)
AGENTE = RUNTIME.agente
banco = RUNTIME.banco
processar = RUNTIME.processar
status = RUNTIME.status

if __name__ == "__main__":
    RUNTIME.principal()
