#!/usr/bin/env python3
"""Vigia barato do boilerplate: script classifica peca nova ou
alterada por agente destino, risco e wake. Sem novidade, silencio
com lista vazia. Agente so acorda em conflito, risco alto ou peca
sem destino."""
import argparse
import json
import sys
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CASA / "app"))
from distribuidor import vigiar_boilerplate  # noqa: E402

PADRAO_BOILERPLATE = (Path.home() / "workspace" / "boilerplate-empresa"
                      / "BOILERPLATE.md")
PADRAO_ESTADO = CASA / "estado" / "boilerplate-visto.json"


def vigiar(boilerplate=PADRAO_BOILERPLATE, estado=PADRAO_ESTADO):
    return vigiar_boilerplate(boilerplate, estado)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--boilerplate", default=str(PADRAO_BOILERPLATE))
    parser.add_argument("--estado", default=str(PADRAO_ESTADO))
    parser.add_argument("--emitir-nucleo", action="store_true",
                        help="publica boilerplate.atualizado no nucleo")
    args = parser.parse_args()
    resultado = vigiar(args.boilerplate, args.estado)
    if args.emitir_nucleo and resultado["novidades"]:
        sys.path.insert(0, str(CASA.parent.parent / "nucleo"))
        from nucleo import Nucleo
        nucleo = Nucleo(CASA.parent.parent / "nucleo" / "estado"
                        / "nucleo.db")
        resultado["evento"] = nucleo.publicar(
            "boilerplate.atualizado", "vigia-boilerplate",
            "bibliotecario-distribuidor",
            payload={"novidades": resultado["novidades"]})
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
