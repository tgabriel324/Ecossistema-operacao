"""Mao 1: montador de pacote de contexto por missao.

Recebe missao, especialista, fontes e regras. Gera pacote pequeno e fechado.
Fonte obrigatoria faltando recusa o pacote e marca a lacuna. Fonte
declarada presente sem referencia nem conteudo nao vazio nao conta como
presente: presente exige referencia ou conteudo de verdade. Orcamento
negativo recusa. Nunca inventa fonte, regra, decisao ou erro antigo: o
que nao veio na entrada vira lacuna declarada, nao texto preenchido.
Entrada malformada recusa com lacuna, nunca excecao para o chamador.
"""
import json

from .comum import numero_valido, texto_valido, vazio

CAMPOS_TEXTO = ["objetivo", "especialista", "criterio_pronto", "condicao_parada", "dono"]
CAMPOS_LISTA = ["regras", "travas", "provas_exigidas"]
CAMPOS_OBRIGATORIOS = CAMPOS_TEXTO + CAMPOS_LISTA + ["orcamento"]
CAMPOS_OPCIONAIS = ["decisoes", "erros_antigos", "prazo", "escalada"]


def _lista_texto_valida(valor):
    return (
        isinstance(valor, list)
        and len(valor) > 0
        and all(texto_valido(item) for item in valor)
    )


def _lacunas_orcamento(orcamento):
    if vazio(orcamento):
        return ["campo obrigatorio vazio: orcamento"]
    if numero_valido(orcamento):
        if orcamento < 0:
            return ["orcamento negativo"]
        return []
    if isinstance(orcamento, dict):
        lacunas = []
        for chave, valor in orcamento.items():
            if not numero_valido(valor):
                lacunas.append(f"orcamento malformado em {chave}, esperado numero")
            elif valor < 0:
                lacunas.append(f"orcamento negativo em {chave}: {valor}")
        return lacunas
    return ["orcamento malformado, esperado numero ou objeto de numeros"]


def montar_pacote(missao, max_chars=12000):
    """Monta o pacote de contexto. Retorna dict com status e lacunas.

    missao.fontes: lista de dicts com nome, obrigatoria (bool), referencia
    ou conteudo, presente (bool, padrao True se ha referencia ou conteudo).
    Presente True sem referencia nem conteudo nao vazio e lacuna.
    """
    if not isinstance(missao, dict):
        return {
            "status": "recusado",
            "lacunas": ["missao malformada, esperado objeto"],
            "fontes": [],
            "tamanho_chars": 0,
            "max_chars": max_chars if numero_valido(max_chars) else None,
        }
    lacunas = []
    if not numero_valido(max_chars) or max_chars <= 0:
        lacunas.append("max_chars malformado, esperado numero positivo")
        max_chars = 12000
    for campo in CAMPOS_TEXTO:
        if not texto_valido(missao.get(campo)):
            lacunas.append(f"campo obrigatorio vazio ou malformado: {campo}")
    for campo in CAMPOS_LISTA:
        if not _lista_texto_valida(missao.get(campo)):
            lacunas.append(
                f"campo obrigatorio vazio ou malformado: {campo} "
                "(lista de textos nao vazios)"
            )
    for campo in ("decisoes", "erros_antigos"):
        valor = missao.get(campo)
        if valor is not None and not (
            isinstance(valor, list) and all(texto_valido(i) for i in valor)
        ):
            lacunas.append(f"campo malformado: {campo} (lista de textos nao vazios)")
    lacunas.extend(_lacunas_orcamento(missao.get("orcamento")))

    fontes = missao.get("fontes")
    if not isinstance(fontes, list) or len(fontes) == 0:
        lacunas.append("campo obrigatorio vazio ou malformado: fontes (lista nao vazia)")
        fontes = []
    fontes_ok = []
    for fonte in fontes:
        if not isinstance(fonte, dict) or not texto_valido(fonte.get("nome")):
            lacunas.append("fonte sem nome valido")
            continue
        nome = fonte["nome"]
        obrigatoria = fonte.get("obrigatoria")
        if obrigatoria is not None and not isinstance(obrigatoria, bool):
            lacunas.append(f"fonte malformada, obrigatoria nao e booleano: {nome}")
            continue
        presente = fonte.get("presente")
        if presente is not None and not isinstance(presente, bool):
            lacunas.append(f"fonte malformada, presente nao e booleano: {nome}")
            continue
        tem_prova = not vazio(fonte.get("referencia")) or not vazio(fonte.get("conteudo"))
        if presente is True and not tem_prova:
            lacunas.append(
                f"fonte declarada presente sem referencia nem conteudo: {nome}"
            )
            continue
        presente_efetivo = tem_prova and presente is not False
        if obrigatoria and not presente_efetivo:
            lacunas.append(f"fonte obrigatoria faltando: {nome}")
        elif presente_efetivo:
            fontes_ok.append(
                {
                    "nome": nome,
                    "obrigatoria": bool(obrigatoria),
                    "referencia": fonte.get("referencia"),
                    "conteudo": fonte.get("conteudo"),
                }
            )

    pacote = {
        "objetivo": missao.get("objetivo"),
        "especialista": missao.get("especialista"),
        "fontes": fontes_ok,
        "regras": missao.get("regras") or [],
        "travas": missao.get("travas") or [],
        "decisoes": missao.get("decisoes") or [],
        "erros_antigos": missao.get("erros_antigos") or [],
        "criterio_pronto": missao.get("criterio_pronto"),
        "provas_exigidas": missao.get("provas_exigidas") or [],
        "orcamento": missao.get("orcamento"),
        "prazo": missao.get("prazo"),
        "condicao_parada": missao.get("condicao_parada"),
        "escalada": missao.get("escalada"),
        "dono": missao.get("dono"),
    }
    try:
        tamanho = len(json.dumps(pacote, ensure_ascii=False, allow_nan=False))
    except (TypeError, ValueError):
        lacunas.append("pacote malformado, nao serializavel em JSON valido")
        tamanho = 0
    pacote["tamanho_chars"] = tamanho
    pacote["max_chars"] = max_chars
    if tamanho > max_chars:
        lacunas.append(
            f"pacote estourou orcamento de contexto: {tamanho} chars, teto {max_chars}"
        )
    pacote["lacunas"] = lacunas
    pacote["status"] = "recusado" if lacunas else "pronto"
    return pacote
