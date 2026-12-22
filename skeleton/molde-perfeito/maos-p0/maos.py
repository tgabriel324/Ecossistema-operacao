#!/usr/bin/env python3
"""Entrada da CLI das maos P0. Uso: python3 maos.py --help"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from maos_p0.cli import main

if __name__ == "__main__":
    sys.exit(main())
