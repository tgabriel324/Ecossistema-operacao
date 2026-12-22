#!/usr/bin/env python3
"""Autocriacao governada: erro repetido vira script barato testado.
Promocao exige reprovar caso ruim, aprovar caso bom e auditor
diferente do construtor. Registro com revogacao."""
import json
import re
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent
REGISTRO = CASA / "autocriacao" / "registro.json"


def promover(erro, padrao, caso_ruim, caso_bom, construtor, auditor):
    if construtor == auditor:
        return {"promovido": False, "motivo": "auditor igual ao construtor reprova"}
    if not re.search(padrao, caso_ruim):
        return {"promovido": False, "motivo": "script nao reprova caso ruim"}
    if re.search(padrao, caso_bom):
        return {"promovido": False, "motivo": "script reprova caso bom"}
    dados = []
    if REGISTRO.exists():
        dados = json.loads(REGISTRO.read_text(encoding="utf-8"))
    dados.append({"erro": erro, "padrao": padrao, "construtor": construtor,
                  "auditor": auditor, "status": "promovido"})
    REGISTRO.parent.mkdir(parents=True, exist_ok=True)
    REGISTRO.write_text(json.dumps(dados, ensure_ascii=False, indent=2),
                        encoding="utf-8")
    return {"promovido": True, "erro": erro}
