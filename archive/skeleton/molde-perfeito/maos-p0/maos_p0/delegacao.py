"""Mao 4: contrato de delegacao executavel.

Reprova delegacao sem qualquer campo do contrato minimo do molde.
Campo de texto com tipo errado reprova, lista com string vazia ou item
que nao e texto reprova, prazo no passado reprova. Nao julga qualidade
da missao, so presenca e forma mecanica. Entrada malformada reprova
limpo com motivo, nunca excecao para o chamador.
"""
from datetime import datetime, timezone

from .comum import hash_canonico, numero_valido, texto_valido, vazio

CAMPOS_TEXTO = [
    "missao",
    "contexto",
    "entrada",
    "saida_esperada",
    "criterio_pronto",
    "condicao_parada",
    "escalada",
    "dono_final",
]
CAMPOS_LISTA = ["fontes_obrigatorias", "provas_exigidas", "ferramentas_permitidas", "proibicoes"]


def _instante(valor):
    """Converte datetime ou numero epoch para datetime com fuso UTC."""
    if isinstance(valor, datetime):
        instante = valor
    elif numero_valido(valor):
        instante = datetime.fromtimestamp(valor, tz=timezone.utc)
    else:
        return None
    if instante.tzinfo is None:
        instante = instante.replace(tzinfo=timezone.utc)
    return instante


def validar_contrato(contrato, agora=None):
    erros = []
    if not isinstance(contrato, dict):
        return {"aprovado": False, "erros": ["contrato nao e objeto"], "hash": None}
    for campo in CAMPOS_TEXTO:
        if not texto_valido(contrato.get(campo)):
            erros.append(f"sem {campo} (texto nao vazio)")
    for campo in CAMPOS_LISTA:
        valor = contrato.get(campo)
        if (
            not isinstance(valor, list)
            or len(valor) == 0
            or not all(texto_valido(item) for item in valor)
        ):
            erros.append(f"sem {campo} (lista de textos nao vazios)")
    orcamento = contrato.get("orcamento")
    if not isinstance(orcamento, dict) or vazio(orcamento):
        erros.append("sem orcamento")
    else:
        valores = list(orcamento.values())
        if (
            not all(numero_valido(v) for v in valores)
            or any(v < 0 for v in valores)
            or not any(v > 0 for v in valores)
        ):
            erros.append("orcamento sem teto positivo numerico")
    prazo = contrato.get("prazo")
    if not texto_valido(prazo):
        erros.append("sem prazo (data ISO em texto)")
    else:
        try:
            instante_prazo = datetime.fromisoformat(prazo.strip().replace("Z", "+00:00"))
        except ValueError:
            erros.append(f"prazo nao e data ISO valida: {prazo}")
        else:
            instante_agora = _instante(agora) if agora is not None else datetime.now(timezone.utc)
            if instante_agora is None:
                erros.append("agora malformado, esperado numero ou datetime")
            elif _instante(instante_prazo) <= instante_agora:
                erros.append(f"prazo no passado: {prazo}")
    hash_contrato = None
    if not erros:
        try:
            hash_contrato = hash_canonico(contrato)
        except (TypeError, ValueError):
            erros.append("contrato malformado, nao serializavel em JSON valido")
    return {
        "aprovado": not erros,
        "erros": erros,
        "hash": hash_contrato if not erros else None,
    }
