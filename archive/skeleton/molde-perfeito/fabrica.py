#!/usr/bin/env python3
"""CLI da fabrica de agentes do esqueleto mae.

Exemplo:
python3 fabrica.py gerar --destino /tmp/agente-funil --nome "Especialista em Funil" --tipo funil
python3 fabrica.py compatibilidade-trafego
Nenhum comando gasta, envia mensagem externa, apaga ou fecha negocio.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "maos-p0"))
from maos_p0 import fabrica


def main(argv=None):
    ap = argparse.ArgumentParser(prog="fabrica", description="Fabrica de agentes do esqueleto mae")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("gerar")
    p.add_argument("--destino", required=True); p.add_argument("--nome", required=True)
    p.add_argument("--tipo", default="generico", choices=sorted(fabrica.TIPOS))
    p.add_argument("--funcao")
    sub.add_parser("compatibilidade-trafego")
    p = sub.add_parser("plano-migracao"); p.add_argument("--destino", required=True)
    args = ap.parse_args(argv)
    try:
        if args.cmd == "gerar":
            resultado = fabrica.gerar_agente(args.destino, args.nome, args.tipo, args.funcao)
            resultado = {"destino": resultado["destino"], "prova": resultado["prova"]}
        elif args.cmd == "compatibilidade-trafego":
            resultado = fabrica.compatibilidade_trafego()
        else:
            resultado = fabrica.plano_migracao(args.destino)
        print(json.dumps(resultado, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        print(json.dumps({"erro": str(exc)}, ensure_ascii=False, indent=2))
        return 1


if __name__ == "__main__":
    sys.exit(main())
