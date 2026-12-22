#!/usr/bin/env python3
"""Prova local ponta a ponta do bibliotecario, exemplo marcado.

Peca boa de vigia de gasto distribuida para gestor-trafego em
candidato, duplicada silenciada, peca ruim barrada sem instalar,
versao dois promovida e rollback para a um. Vigia do boilerplate
real roda e segunda leitura fica em silencio. Nada gasto, enviado,
apagado ou mexido em conta real.
"""
import copy
import hashlib
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

CASA = Path(__file__).resolve().parent
RAIZ = CASA.parent.parent
sys.path.insert(0, str(CASA / "app"))
sys.path.insert(0, str(CASA / "scripts"))
import distribuidor  # noqa: E402
from vigia_boilerplate import vigiar  # noqa: E402


def rodar():
    base = CASA / "pecas-exemplo"
    boa = json.loads((base / "peca-boa.json").read_text(encoding="utf-8"))
    ruim = json.loads((base / "peca-ruim.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(prefix="biblio-prova-") as tmp:
        dist = distribuidor.Distribuidor(Path(tmp) / "banco.db",
                                         Path(tmp) / "candidatos")
        trilha = []
        trilha.append({"passo": "peca_boa",
                       **dist.distribuir(boa, base)})
        trilha.append({"passo": "duplicada",
                       **dist.distribuir(boa, base)})
        trilha.append({"passo": "peca_ruim",
                       **dist.distribuir(ruim, base)})
        v2 = copy.deepcopy(boa)
        v2["versao"] = "2.0.0"
        v2["conteudo"] += "\nVersao dois aprovada com prova nova.\n"
        v2["hash_conteudo"] = hashlib.sha256(
            v2["conteudo"].encode()).hexdigest()
        base_v2 = Path(tmp) / v2["id"]
        base_v2.mkdir()
        from PIL import Image
        from PIL.PngImagePlugin import PngInfo
        imagem = Image.open(base / "print-peca.png")
        info = PngInfo()
        info.add_text("peca_id", v2["id"])
        info.add_text("versao", v2["versao"])
        info.add_text("hash_conteudo", v2["hash_conteudo"])
        imagem.save(base_v2 / "print-peca.png", pnginfo=info)
        v2["print_hash"] = hashlib.sha256(
            (base_v2 / "print-peca.png").read_bytes()).hexdigest()
        for campo, arquivo, rotulo in (
                ("teste", "evidencia-teste.txt", "teste"),
                ("auditoria", "auditoria.txt", "auditoria")):
            texto = (f"peca {v2['id']} versao {v2['versao']} "
                     f"hash_conteudo {v2['hash_conteudo']} "
                     f"auditor {v2['auditor']} {rotulo} aprovado\n")
            (base_v2 / arquivo).write_text(texto, encoding="utf-8")
            v2[campo] = {"resultado": "aprovado", "evidencia": arquivo,
                         "evidencia_hash": hashlib.sha256(
                             texto.encode()).hexdigest()}
        (base_v2 / "manifesto.json").write_text(
            json.dumps(v2, ensure_ascii=False, indent=2),
            encoding="utf-8")
        registro = base_v2.parent / "registro-auditor.jsonl"
        registro.write_text(json.dumps({
            "peca_id": v2["id"], "versao": v2["versao"],
            "hash_conteudo": v2["hash_conteudo"],
            "auditor": v2["auditor"], "resultado": "aprovado",
            "evidencia_hash": v2["auditoria"]["evidencia_hash"]},
            ensure_ascii=False) + "\n", encoding="utf-8")
        trilha.append({"passo": "versao_2",
                       **dist.distribuir(v2, base_v2)})
        trilha.append({"passo": "rollback",
                       **dist.rollback("gestor-trafego", boa["id"])})
        status = dist.status()
    # Vigia no boilerplate real, estado proprio da casa.
    primeira = vigiar()
    segunda = vigiar()
    assert trilha[0]["status"] == "promovida"
    assert trilha[1]["status"] == "duplicada" and trilha[1]["wake"] is False
    assert trilha[2]["status"] == "barrada" and trilha[2]["wake"] is True
    assert trilha[4]["rollback"] is True
    assert segunda["silencio"] is True
    saida = {"exemplo": True, "trilha": trilha, "banco": status,
             "vigia_boilerplate": {
                 "primeira_novidades": len(primeira["novidades"]),
                 "primeira_wake": primeira["wake"],
                 "segunda_silencio": segunda["silencio"],
                 "total_secoes": segunda["total_secoes"]}}
    destino = RAIZ / "relatorios" / "distribuicao-exemplo.json"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(saida, ensure_ascii=False, indent=2),
                       encoding="utf-8")
    print(json.dumps(saida, ensure_ascii=False, indent=2))
    return saida


if __name__ == "__main__":
    rodar()
