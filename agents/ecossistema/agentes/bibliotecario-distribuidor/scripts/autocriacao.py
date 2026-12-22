#!/usr/bin/env python3
"""Autocriacao governada: erro repetido vira script barato testado.
Promocao exige reprovar caso ruim, aprovar caso bom e auditor
diferente do construtor. Registro com revogacao."""
import json
import re
import sys
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent
REGISTRO = CASA / "autocriacao" / "registro.json"
sys.path.insert(0, str(CASA / "app"))
import distribuidor  # noqa: E402
AGENTES = set(distribuidor.AGENTES_CONHECIDOS)


def _norm(nome):
    import re as _re
    import unicodedata as _u
    texto = _u.normalize("NFKD", str(nome or ""))
    texto = "".join(c for c in texto if not _u.combining(c))
    return _re.sub(r"[^a-z0-9]", "", texto.lower())


def _ler_registro():
    if not REGISTRO.exists():
        return []
    if not distribuidor._arquivo_seguro(REGISTRO):
        raise ValueError("registro com link inseguro")
    dados = json.loads(REGISTRO.read_text(encoding="utf-8"))
    if not isinstance(dados, list) or not all(
            isinstance(item, dict) and
            {"erro", "padrao", "construtor", "auditor", "status"} <=
            set(item) for item in dados):
        raise ValueError("registro quebrado")
    return dados


def _gravar_registro(dados):
    REGISTRO.parent.mkdir(parents=True, exist_ok=True)
    if not distribuidor._arquivo_seguro(REGISTRO):
        raise ValueError("registro com link inseguro")
    REGISTRO.write_text(json.dumps(dados, ensure_ascii=False,
                                   indent=2), encoding="utf-8")


def revogar(erro, motivo, auditor):
    if auditor not in AGENTES:
        return {"revogado": False, "motivo": "auditor nao registrado"}
    if distribuidor.contem_segredo(str(erro)) or \
            distribuidor.contem_segredo(str(motivo)):
        erro = "erro-redigido"
        motivo = "motivo_redigido_pelo_guardiao"
    try:
        dados = _ler_registro()
    except Exception:
        return {"revogado": False, "motivo": "registro quebrado ou inseguro"}
    for item in dados:
        if item.get("erro") == erro and item.get("status") == "promovido":
            item["status"] = "revogado"
            item["motivo_revogacao"] = motivo
            item["revogado_por"] = auditor
            try:
                _gravar_registro(dados)
            except Exception:
                return {"revogado": False,
                        "motivo": "registro quebrado ou inseguro"}
            return {"revogado": True, "erro": erro}
    return {"revogado": False, "motivo": "script promovido nao achado"}


def promover(erro, padrao, caso_ruim, caso_bom, construtor, auditor):
    if auditor not in AGENTES:
        return {"promovido": False, "motivo": "auditor nao registrado"}
    if not _norm(construtor) or _norm(construtor) == _norm(auditor):
        return {"promovido": False, "motivo": "auditor igual ao construtor reprova"}
    if any(distribuidor.contem_segredo(str(v)) for v in
           (erro, padrao, caso_ruim, caso_bom, construtor)):
        return {"promovido": False,
                "motivo": "segredo bloqueado sem persistir"}
    try:
        re.compile(padrao)
    except Exception:
        return {"promovido": False, "motivo": "padrao invalido"}
    if not re.search(padrao, caso_ruim):
        return {"promovido": False, "motivo": "script nao reprova caso ruim"}
    if re.search(padrao, caso_bom):
        return {"promovido": False, "motivo": "script reprova caso bom"}
    try:
        dados = _ler_registro()
    except Exception:
        return {"promovido": False,
                "motivo": "registro quebrado ou inseguro"}
    if any(item.get("erro") == erro and item.get("padrao") == padrao
           and item.get("status") == "promovido" for item in dados):
        return {"promovido": False, "motivo": "promocao duplicada"}
    dados.append({"erro": erro, "padrao": padrao, "construtor": construtor,
                  "auditor": auditor, "status": "promovido"})
    try:
        _gravar_registro(dados)
    except Exception:
        return {"promovido": False,
                "motivo": "registro quebrado ou inseguro"}
    return {"promovido": True, "erro": erro}
