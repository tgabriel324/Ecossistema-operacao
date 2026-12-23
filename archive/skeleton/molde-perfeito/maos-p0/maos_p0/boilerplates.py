"""Mao 12: boilerplates vivos com gerador simples.

Variavel so entra com valor e fonte provada. Sem fonte, o gerador recusa
e lista a lacuna: nada generico fingindo ser cliente real. O gerador
monta estrutura, checklist e QA. Copy, identidade e julgamento continuam
com IA, agente e Thomas.
"""
import json
import re
from pathlib import Path

from .comum import texto_valido

PASTA_PADRAO = Path(__file__).resolve().parent.parent / "boilerplates"


def _indice(pasta):
    caminho = Path(pasta) / "indice.json"
    return json.loads(caminho.read_text(encoding="utf-8"))


def listar(pasta=None):
    return _indice(pasta or PASTA_PADRAO)["boilerplates"]


def gerar(tipo, variaveis, pasta=None):
    """variaveis: dict nome -> {valor, fonte}. Retorna estrutura ou recusa."""
    definicao = next((b for b in listar(pasta) if b["tipo"] == tipo), None)
    if definicao is None:
        raise ValueError(f"boilerplate fora do indice: {tipo}")
    if definicao.get("camada") not in ("nucleo-universal", "adaptador-operacao"):
        raise ValueError(f"boilerplate sem camada valida no indice: {tipo}")
    arquivo = Path(pasta or PASTA_PADRAO) / tipo / "BOILERPLATE.md"
    # Exatamente uma camada declarada, igual ao indice. Declarar as
    # duas camadas no arquivo nao passa.
    declaradas = []
    if arquivo.is_file():
        declaradas = [
            achado.group(1)
            for linha in arquivo.read_text(encoding="utf-8").splitlines()
            for achado in [re.match(r"\s*Camada:\s*([a-z-]+)", linha)]
            if achado
        ]
    if declaradas != [definicao["camada"]]:
        raise ValueError(f"boilerplate com camada divergente do arquivo: {tipo}")
    lacunas = []
    provadas = {}
    if variaveis is not None and not isinstance(variaveis, dict):
        return {"status": "recusado", "tipo": tipo,
                "lacunas": ["variaveis malformadas, esperado objeto"]}
    for nome in definicao["variaveis_obrigatorias"]:
        dado = (variaveis or {}).get(nome)
        if not isinstance(dado, dict):
            lacunas.append(f"variavel sem valor: {nome}")
        elif not texto_valido(dado.get("valor")):
            lacunas.append(f"variavel sem valor valido: {nome}")
        elif not texto_valido(dado.get("fonte")):
            lacunas.append(f"variavel sem fonte provada: {nome}")
        else:
            provadas[nome] = {"valor": dado["valor"], "fonte": dado["fonte"]}
    if lacunas:
        return {"status": "recusado", "tipo": tipo, "camada": definicao["camada"], "lacunas": lacunas}
    return {
        "status": "gerado",
        "tipo": tipo,
        "camada": definicao["camada"],
        "variaveis_provadas": provadas,
        "secoes": definicao["secoes"],
        "checklist": definicao["checklist"],
        "qa": definicao["qa"],
        "limite": (
            "estrutura gerada nao e peca pronta: copy, identidade real, foto,"
            " logo e julgamento entram com IA e agente, QA e auditor depois"
        ),
    }
