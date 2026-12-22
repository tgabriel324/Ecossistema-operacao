"""Mao 7: QA objetivo mecanico.

Identidade, texto, front e servidor. Nao julga qualidade, gosto, copy ou
sinal humano. Front sem browser prova estrutura declarada, nao prova
visual, clique real nem mobile real: limite declarado em todo resultado.
Marcador de front dentro de comentario HTML, script ou style nao conta:
comentario e removido antes de conferir viewport, data-testid,
limite-visual e elemento obrigatorio. Preco proibido cobre variacoes
obvias em real, caixa baixa, com ou sem espaco e valor seguido de reais.
Matriz vazia, status desconhecido e parcial declarado pronto reprovam.
Entrada malformada reprova limpo com motivo, nunca excecao.
Nucleo generico. Preco proibido e promessa proibida sao regras de
adaptador ligadas pelo chamador, nao lei universal do esqueleto.
"""
import re
import sqlite3
from html.parser import HTMLParser
from pathlib import Path

from .adaptadores import promessas_proibidas_operacao
from .comum import (
    TRAVESSAO_GIGANTE,
    garantias_de_resultado,
    normalizar_valor,
    numero_valido,
    sem_acento,
    vazio,
)

PADROES_PLACEHOLDER = [
    r"\{\{[^}]+\}\}",
    r"\[(nome|empresa|telefone|cidade|valor|cliente)[^\]]*\]",
    r"lorem ipsum",
    r"nome da empresa aqui",
    r"seu texto aqui",
]
# TODO e XXX so em caixa alta: "todo mes" em portugues nao e placeholder.
PADROES_PLACEHOLDER_CAIXA_ALTA = [r"\bTODO\b", r"\bXXX\b"]
# Preco proibido e regra de adaptador configuravel pelo chamador.
# Formatos obvios: R$ 380, r$380, R 380, R380, BRL 380, 380 BRL,
# 380 reais, trezentos e oitenta reais, 380,00 e 380.00 sem moeda.
_NUMERO_EXTENSO = (
    r"(?:zero|um|uma|dois|duas|tres|quatro|cinco|seis|sete|oito|nove|dez|"
    r"onze|doze|treze|quatorze|catorze|quinze|dezesseis|dezessete|dezoito|"
    r"dezenove|vinte|trinta|quarenta|cinquenta|sessenta|setenta|oitenta|"
    r"noventa|cem|cento|duzentos|duzentas|trezentos|trezentas|quatrocentos|"
    r"quatrocentas|quinhentos|quinhentas|seiscentos|seiscentas|setecentos|"
    r"setecentas|oitocentos|oitocentas|novecentos|novecentas|mil|milhao|"
    r"milhoes|bilhao|bilhoes)"
)
PADROES_PRECO = [
    r"r\s*\$[\s:,\-]*\d",
    r"(?<![a-z0-9])r\s*\d[\d.,]*\b",
    r"\bbrl[\s:,\-]*\d",
    r"\b\d[\d.,]*[\s:,\-]*brl\b",
    r"\b\d[\d.,]*[\s:,\-]*(mil\s+)?reais\b",
    r"\b\d[\d.,]*[\s:,\-]*real\b",
    rf"\b{_NUMERO_EXTENSO}(?:\s+e\s+{_NUMERO_EXTENSO}|\s+{_NUMERO_EXTENSO})*[\s:,\-]*reais\b",
    rf"\b{_NUMERO_EXTENSO}(?:\s+e\s+{_NUMERO_EXTENSO}|\s+{_NUMERO_EXTENSO})*\s+real\b",
    rf"\b{_NUMERO_EXTENSO}(?:\s+e\s+{_NUMERO_EXTENSO}|\s+{_NUMERO_EXTENSO})*"
    r"\s*(?:/\s*(?:\d+[\s-]*)?(?:mes|meses|ano|anos|semana|semanas|dia|dias|trimestre|semestre|quinzena|bimestre)\b|"
    r"(?:(?:a cada|por cada|cada|por|ao|no|todo|toda)\s+(?:\d+[\s-]*)?"
    r"(?:mes|meses|ano|anos|semana|semanas|dia|dias|trimestre|trimestres|semestre|semestres|quinzena|quinzenas|bimestre|bimestres)|"
    r"mensais|mensal|mensalmente|anual|anualmente|semanal|diario|"
    r"trimestral|semestral|quinzenal|bimestral)\b)",
    rf"\b(?:\d[\d.,]*|{_NUMERO_EXTENSO}(?:\s+e\s+{_NUMERO_EXTENSO}|\s+{_NUMERO_EXTENSO})*)"
    r"\s*(?:/|(?:a cada|por cada|cada|por)\s+)"
    rf"\s*{_NUMERO_EXTENSO}(?:\s+e\s+{_NUMERO_EXTENSO}|\s+{_NUMERO_EXTENSO})*"
    r"\s+(?:mes|meses|ano|anos|semana|semanas|dia|dias|trimestre|trimestres|semestre|semestres|quinzena|quinzenas|bimestre|bimestres)\b",
    r"\b\d{1,3}(?:\.\d{3})*,\d{2}\b",
    r"\b\d+,\d{2}\b",
    r"\b\d+\.\d{2}\b",
    r"\breais[\s:,\-]*\d",
    r"\b\d[\d.,]*[\s,\-]*r\s*\$",
    rf"r\s*\$[\s:,\-]*{_NUMERO_EXTENSO}\b",
    rf"\b{_NUMERO_EXTENSO}(?:\s+e\s+{_NUMERO_EXTENSO}|\s+{_NUMERO_EXTENSO})*[\s,\-]*r\s*\$",
    # Preco sem moeda ou com outra moeda, em contexto de preco:
    # 380/mes, valor: 380, por apenas 380 por mes, a partir de 380,
    # $380, US$ 380, 380 dolares, 380 euros.
    r"\b\d[\d.,]*\s*/\s*(mes|ano|semana|dia)\b",
    r"\bvalor[\s:,\-]*\d",
    r"\b(apenas|so|somente)\s+\d",
    r"\b\d[\d.,]*\s+(apenas|somente|so)\b",
    r"\ba partir de\s+\d",
    r"(?<![a-z])\$\s*\d",
    r"\bus\s*\$\s*\d",
    r"\b\d[\d.,]*[\s:,\-]*(dolares|euros|usd|eur)\b",
    r"\b(usd|eur)[\s:,\-]*\d",
    r"\b(preco|valor|investimento|mensalidade|custa|custo|mensal)[a-z]*"
    r"(?:\s+(?:e|eh|fica|em|de|so|apenas|por|no|na|ao|a|final|total|unico|unica|fechado|fechada|mensal|promocional|especial|fixo|fixa|inicial|reduzido|reduzida))*[\s:,\-=]*\d",
    r"\b\d[\d.,]*\s*(?:/\s*(?:\d+[\s-]*)?(?:mes|meses|ano|anos|semana|semanas|dia|dias|trimestre|trimestres|semestre|semestres|quinzena|quinzenas|bimestre|bimestres|mensal|anual|semanal|diario|trimestral|semestral|quinzenal|bimestral)\b|"
    r"(?:(?:a cada|por cada|cada|por|ao|no|todo|toda)\s+(?:\d+[\s-]*)?"
    r"(?:mes|meses|ano|anos|semana|semanas|dia|dias|trimestre|trimestres|semestre|semestres|quinzena|quinzenas|bimestre|bimestres))|"
    r"mensais|mensal|mensalmente|anual|anualmente|semanal|semanalmente|"
    r"diario|diariamente|trimestral|trimestralmente|semestral|"
    r"semestralmente|quinzenal|quinzenalmente|bimestral|bimestralmente)\b",
]
PADRAO_PRECO = PADROES_PRECO[0]
STATUS_MATRIZ = {"sim", "parcial", "nao"}


def _resultado(erros, limite=None):
    resultado = {"aprovado": not erros, "erros": erros}
    if limite:
        resultado["limite"] = limite
    return resultado


def qa_identidade(campos, criticos, referencias=None):
    """campos: dict campo -> {valor, fonte}. referencias: campo -> valor esperado."""
    erros = []
    if not isinstance(campos, dict):
        return _resultado(["campos de identidade malformados, esperado objeto"])
    if not isinstance(criticos, (list, tuple)) or len(criticos) == 0:
        return _resultado(["criticos malformados, esperado lista nao vazia"])
    if referencias is not None and not isinstance(referencias, dict):
        return _resultado(["referencias malformadas, esperado objeto"])
    referencias = referencias or {}
    for campo in criticos:
        if not isinstance(campo, str) or not campo.strip():
            erros.append(f"campo critico malformado: {campo!r}")
            continue
        dado = campos.get(campo)
        if not isinstance(dado, dict):
            erros.append(f"campo critico sem valor: {campo}")
            continue
        if vazio(dado.get("valor")):
            erros.append(f"campo critico sem valor: {campo}")
            continue
        if vazio(dado.get("fonte")):
            erros.append(f"campo critico sem fonte: {campo}")
        esperado = referencias.get(campo)
        if esperado is not None and normalizar_valor(dado["valor"]) != normalizar_valor(esperado):
            erros.append(
                f"divergencia de identidade em {campo}: achado '{dado['valor']}',"
                f" referencia '{esperado}'"
            )
    return _resultado(erros)


def qa_texto(texto, preco_proibido=False, base_dir=None, promessa_proibida=True, alvos_promessa=None):
    erros = []
    if texto is None:
        texto = ""
    if not isinstance(texto, str):
        return _resultado(["texto malformado, esperado texto"])
    if TRAVESSAO_GIGANTE in texto:
        erros.append("travessao gigante proibido no texto")
    for padrao in PADROES_PLACEHOLDER:
        if re.search(padrao, texto, re.IGNORECASE):
            erros.append(f"placeholder no texto: {padrao}")
    for padrao in PADROES_PLACEHOLDER_CAIXA_ALTA:
        if re.search(padrao, texto):
            erros.append(f"placeholder no texto: {padrao}")
    if preco_proibido:
        norm = sem_acento(texto)
        if any(re.search(padrao, norm) for padrao in PADROES_PRECO):
            erros.append("preco presente onde preco e proibido")
    if promessa_proibida:
        achadas = (
            garantias_de_resultado(texto, alvos_promessa)
            if alvos_promessa is not None else promessas_proibidas_operacao(texto)
        )
        for promessa in achadas:
            erros.append(f"promessa proibida no texto: {promessa}")
    if base_dir is not None:
        try:
            base = Path(base_dir)
        except (TypeError, ValueError):
            erros.append("base_dir malformado")
            return _resultado(erros)
        for alvo in re.findall(r"\]\(([^)]+)\)", texto):
            alvo = alvo.strip().split("#")[0]
            if not alvo or alvo.startswith(("http://", "https://", "mailto:", "#")):
                continue
            if not (base / alvo).exists():
                erros.append(f"link local quebrado: {alvo}")
    return _resultado(erros)


_TAGS_IGNORADAS = ("script", "style", "template", "noscript")
_TAGS_VAZIAS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "source", "track", "wbr",
}


def _elemento_invisivel(tag, attrs):
    """Invisivel declarado no proprio arquivo nao prova front.

    hidden, aria-hidden, display none, visibility hidden e input
    hidden estao escritos no HTML, na mesma familia de template e
    noscript. O que exige browser continua fora: classe CSS externa,
    visual, clique e mobile reais.
    """
    if "hidden" in attrs:
        return True
    if attrs.get("aria-hidden", "").strip().lower() == "true":
        return True
    if tag == "input" and attrs.get("type", "").strip().lower() == "hidden":
        return True
    return _declaracao_invisivel(attrs.get("style", ""))


def _avaliar_expressao_css(expressao):
    """Avalia aritmetica CSS simples: 1-1, 0*1, 10px-10px, 50%.

    Retorna texto do valor com unidade, ou None se nao for numero
    simples. Unidade diferente entre parcelas nao avalia.
    """
    texto = expressao.strip()
    unidades = set(re.findall(r"\d\s*(px|em|rem|%|pt|vh|vw)", texto))
    if len(unidades) > 1:
        return None
    unidade = unidades.pop() if unidades else ""
    limpo = re.sub(r"(px|em|rem|%|pt|vh|vw)", "", texto)
    if not re.fullmatch(r"[0-9.+\-*/()\s]+", limpo):
        return None
    try:
        valor = eval(limpo, {"__builtins__": {}}, {})
    except Exception:
        return None
    if not isinstance(valor, (int, float)):
        return None
    if valor == int(valor):
        return f"{int(valor)}{unidade}"
    return f"{valor}{unidade}"


def _simplificar_funcoes_css(estilo):
    """calc, min, max e clamp numericos viram o valor calculado.

    opacity:calc(1-1) vira opacity:0, width:clamp(0px,0px,10px) com
    overflow hidden vira caixa zero, scale(calc(0)) vira scale(0).
    """
    for _ in range(10):
        achado = re.search(r"(calc|min|max|clamp)\(", estilo)
        if not achado:
            return estilo
        inicio = achado.start()
        abre = achado.end() - 1
        profundidade = 0
        fecha = None
        for indice in range(abre, len(estilo)):
            if estilo[indice] == "(":
                profundidade += 1
            elif estilo[indice] == ")":
                profundidade -= 1
                if profundidade == 0:
                    fecha = indice
                    break
        if fecha is None:
            return estilo
        conteudo = estilo[abre + 1:fecha]
        # Argumentos separados por virgula no topo.
        argumentos = []
        atual = ""
        profundidade = 0
        for caractere in conteudo:
            if caractere == "(":
                profundidade += 1
            elif caractere == ")":
                profundidade -= 1
            if caractere == "," and profundidade == 0:
                argumentos.append(atual)
                atual = ""
            else:
                atual += caractere
        argumentos.append(atual)
        valores = [_avaliar_expressao_css(arg) for arg in argumentos]
        if any(valor is None for valor in valores):
            # Funcao interna ainda nao simplificada: tenta a proxima.
            resto = _simplificar_funcoes_css(estilo[fecha + 1:])
            if resto == estilo[fecha + 1:]:
                # Simplifica dentro e tenta de novo uma vez.
                dentro = _simplificar_funcoes_css(conteudo)
                if dentro == conteudo:
                    return estilo
                estilo = estilo[:abre + 1] + dentro + estilo[fecha:]
                continue
            estilo = estilo[:fecha + 1] + resto
            continue
        numeros = [float(re.match(r"-?[0-9.]+", valor).group(0)) for valor in valores]
        unidade = re.search(r"(px|em|rem|%|pt|vh|vw)$", valores[0])
        unidade = unidade.group(1) if unidade else ""
        funcao = achado.group(1)
        if funcao == "calc":
            resultado = numeros[0]
        elif funcao == "min":
            resultado = min(numeros)
        elif funcao == "max":
            resultado = max(numeros)
        else:
            resultado = max(numeros[0], min(numeros[1], numeros[2])) if len(numeros) >= 3 else numeros[0]
        texto_resultado = (
            f"{int(resultado)}{unidade}" if resultado == int(resultado)
            else f"{resultado}{unidade}"
        )
        estilo = estilo[:inicio] + texto_resultado + estilo[fecha + 1:]
    return estilo


def _declaracao_invisivel(declaracoes):
    """Declaracao CSS que esconde, inline ou em bloco style interno."""
    # Comentario CSS inline nao muda declaracao: display/*x*/:none e
    # opacity:/*x*/0 escondem igual.
    texto = re.sub(r"/\*.*?\*/", "", str(declaracoes), flags=re.DOTALL)
    estilo = re.sub(r"\s+", "", texto.lower())
    # calc, min, max e clamp numericos viram o valor calculado antes
    # das conferencias: opacity:calc(1-1), opacity:max(0,0),
    # width:clamp(0px,0px,10px), scale(min(0,1)).
    estilo = _simplificar_funcoes_css(estilo)
    if "display:none" in estilo:
        return True
    if "visibility:hidden" in estilo or "visibility:collapse" in estilo:
        return True
    if "color:transparent" in estilo:
        return True
    # Cor com alfa zero: color:rgba(0,0,0,0), hsla com alfa zero.
    if re.search(r"color:(?:rgba|hsla)\([^)]*,\s*(?:0+(?:\.0*)?|\.0+)%?\)", estilo):
        return True
    # opacity zero declarado no arquivo e invisivel: opacity:0,
    # opacity:0.0, opacity:0%, opacity:.0, opacity:00, opacity:calc(0)
    # e com !important depois do zero. transform scale zero e
    # font-size zero tambem sao invisivel declarado.
    if re.search(
        r"opacity:\(?(?:0+(?:\.0*)?|\.0+)%?\)?(?:!important)?(?:;|$)",
        estilo,
    ):
        return True
    # Scale zero em qualquer eixo esconde: scale(0), scale(0,0),
    # scale(0,1), scale(1,0) e com porcentagem, scale(0%).
    zero = r"(?:0+(?:\.0*)?|\.0+)%?"
    if re.search(
        rf"transform:[^;]*scale[xy]?\(\(?(?:{zero}(?:,[^)]*)?|[^,)]*,{zero})\)",
        estilo,
    ):
        return True
    # scale3d com escala x ou y zero esconde igual.
    achado_scale3d = re.search(r"scale3d\(([^)]*)\)", estilo)
    if achado_scale3d:
        valores = [v.strip() for v in achado_scale3d.group(1).split(",")]
        if len(valores) >= 2 and (
            re.fullmatch(zero, valores[0]) or re.fullmatch(zero, valores[1])
        ):
            return True
    # Matrix com escala zero em qualquer eixo e translate para fora
    # da tela escondem: matrix(0,0,0,1,0,0), matrix(1,0,0,0,0,0) e
    # matrix3d com escala x ou y zero.
    if re.search(
        rf"transform:[^;]*matrix\(\s*(?:{zero}\s*,[^)]*|[^,]*,[^,]*,[^,]*,\s*{zero}\s*,)",
        estilo,
    ):
        return True
    achado_matrix3d = re.search(r"matrix3d\(([^)]*)\)", estilo)
    if achado_matrix3d:
        valores = [v.strip() for v in achado_matrix3d.group(1).split(",")]
        if len(valores) >= 6 and (
            re.fullmatch(zero, valores[0]) or re.fullmatch(zero, valores[5])
        ):
            return True
    for achado in re.finditer(r"translate[xy]?\((-?\d+)", estilo):
        if abs(int(achado.group(1))) >= 999:
            return True
    # Clip total: inset de 50% ou mais com ou sem calc, circle zero,
    # rect zero e polygon so com zero.
    if re.search(r"clip-path:inset\(\(?(?:[5-9]\d|100)%", estilo):
        return True
    if re.search(rf"clip-path:circle\(\s*{zero}", estilo):
        return True
    # Espaco removido na normalizacao: rect(0 0 0 0) vira rect(0000).
    zero_unidade = r"(?:0+(?:\.0*)?|\.0+)(?:px|em|rem|%)?"
    if re.search(rf"clip:rect\((?:{zero_unidade}[\s,]+){{3}}{zero_unidade}\s*\)", estilo):
        return True
    if re.search(r"clip:rect\(0+(?:px)?\)", estilo):
        return True
    achado_polygon = re.search(r"clip-path:polygon\(([^)]*)\)", estilo)
    if achado_polygon:
        pontos = re.findall(r"[0-9.]+%?", achado_polygon.group(1))
        if pontos and all(re.fullmatch(zero, ponto) for ponto in pontos):
            return True
    if re.search(
        r"font-size:\(?(?:0+(?:\.0*)?|\.0+)"
        r"(?:px|em|rem|%|pt)?\)?(?:!important)?(?:;|$)",
        estilo,
    ):
        return True
    # Caixa zero em qualquer dimensao com overflow escondido nao
    # mostra nada: width, height, max-width ou max-height zero, com
    # calc e !important tambem.
    dimensao_zero = (
        r"(?:^|;)(?:max-)?(?:width|height):\(?(?:min\()?"
        r"(?:0+(?:\.0*)?|\.0+)(?:px|em|rem|%)?(?:,[^)]*)?\)?"
        r"(?:!important)?(?:;|$)"
    )
    # min com zero em qualquer posicao ou dentro de calc tambem e
    # caixa zero: min(10px,0px) e min(calc(0px),10px).
    dimensao_min_zero = (
        r"(?:^|;)(?:max-)?(?:width|height):min\([^)]*"
        r"(?:^|[,(\s])(?:0+(?:\.0*)?|\.0+)(?:px|em|rem|%)?(?:[,)\s]|$)"
    )
    if "overflow:hidden" in estilo and (
        re.search(dimensao_zero, estilo)
        or re.search(dimensao_min_zero, estilo)
    ):
        return True
    # Fora da tela declarado: left, top ou text-indent muito negativo.
    for achado in re.finditer(r"(?:left|top|text-indent):-(\d+)", estilo):
        if int(achado.group(1)) >= 999:
            return True
    return False


def _extrair_funcoes(texto, nomes):
    """Extrai :nome(...) com parenteses balanceados, funcao aninhada.

    Retorna lista de internos e texto sem as funcoes. main:is(:not(.y))
    e main:has(:is(span)) nao quebram no primeiro fecha parenteses.
    """
    internos = []
    resultado = ""
    indice = 0
    while indice < len(texto):
        achado = None
        for nome in nomes:
            prefixo = f":{nome}("
            if texto.startswith(prefixo, indice):
                achado = (nome, prefixo)
                break
        if achado is None:
            resultado += texto[indice]
            indice += 1
            continue
        abre = indice + len(achado[1]) - 1
        profundidade = 0
        fecha = None
        for posicao in range(abre, len(texto)):
            if texto[posicao] == "(":
                profundidade += 1
            elif texto[posicao] == ")":
                profundidade -= 1
                if profundidade == 0:
                    fecha = posicao
                    break
        if fecha is None:
            return None, texto
        internos.append((achado[0], texto[abre + 1:fecha]))
        indice = fecha + 1
    return internos, resultado


def _parte_seletor(texto):
    """Parte de seletor: universal, tag, classe, id, atributo e not.

    Exemplos: *, main, .x, main.x, [data-testid], main:not(.y).
    """
    negacoes = []
    alternativas = []
    descendentes = []
    # Uma passada so, funcao mais externa primeiro: main:is(:not(.y))
    # extrai is inteiro, nao o not de dentro.
    funcoes, texto = _extrair_funcoes(texto, ["not", "is", "where", "has"])
    if funcoes is None:
        return None
    for nome_funcao, interno in funcoes:
      if nome_funcao == "not":
        for trecho in _dividir_fora(interno, ","):
            complexo = _seletor_complexo(trecho.strip())
            if complexo is None:
                return None
            negacoes.append(complexo)
      elif nome_funcao in ("is", "where"):
        for trecho in _dividir_fora(interno, ","):
            complexo = _seletor_complexo(trecho.strip())
            if complexo is None:
                return None
            alternativas.append(complexo)
      else:
        relativos = []
        for trecho in _dividir_fora(interno, ","):
            trecho = trecho.strip()
            filho_direto = trecho.startswith(">")
            irmao = trecho[0] if trecho[:1] in ("+", "~") else None
            complexo = _seletor_complexo(trecho.lstrip(">+~").strip())
            if complexo is None:
                return None
            relativos.append((filho_direto, complexo, irmao))
        descendentes.append(relativos)
    atributos = []
    for nome, operador, valor in re.findall(
        r"\[\s*([a-z0-9_-]+)(?:\s*([~|^$*]?=)\s*['\"]?([^\]'\"]*?)['\"]?"
        r"(?:\s+[is])?)?\s*\]",
        texto,
    ):
        atributos.append((nome, operador or None, valor or None))
    texto = re.sub(r"\[[^\]]+\]", "", texto)
    estruturais = []
    for nome, argumento in re.findall(
        r":(first-child|last-child|only-child|first-of-type|last-of-type|"
        r"only-of-type|nth-child|nth-last-child|nth-of-type|"
        r"nth-last-of-type|empty|root)(?:\(([^)]*)\))?",
        texto,
    ):
        estruturais.append((nome, (argumento or "").strip()))
    texto = re.sub(
        r":(first-child|last-child|only-child|first-of-type|last-of-type|"
        r"only-of-type|nth-child|nth-last-child|nth-of-type|"
        r"nth-last-of-type|empty|root)(?:\([^)]*\))?",
        "", texto,
    )
    achado = re.fullmatch(r"(\*|[a-z][a-z0-9-]*)?((?:[.#][a-z0-9_-]+)*)", texto)
    if not achado:
        return None
    if (not achado.group(1) and not achado.group(2) and not atributos
            and not negacoes and not alternativas and not descendentes
            and not estruturais):
        return None
    return {
        "tag": None if achado.group(1) in (None, "*") else achado.group(1),
        "classes": re.findall(r"\.([a-z0-9_-]+)", achado.group(2)),
        "ids": re.findall(r"#([a-z0-9_-]+)", achado.group(2)),
        "atributos": atributos,
        "negacoes": negacoes,
        "alternativas": alternativas,
        "descendentes": descendentes,
        "estruturais": estruturais,
    }


def _dividir_fora(texto, separador):
    """Divide so fora de parenteses e colchetes: not(.y,.z) nao quebra."""
    partes = []
    atual = ""
    profundidade = 0
    for caractere in texto:
        if caractere in "([":
            profundidade += 1
        elif caractere in ")]":
            profundidade = max(0, profundidade - 1)
        if caractere == separador and profundidade == 0:
            partes.append(atual)
            atual = ""
        else:
            atual += caractere
    partes.append(atual)
    return partes


def _tokens_seletor(texto):
    """Tokens de seletor com combinador so fora de colchetes e parenteses.

    [class~='x'] nao quebra no ~ de dentro do atributo.
    """
    tokens = []
    atual = ""
    profundidade = 0
    for caractere in texto:
        if caractere in "([":
            profundidade += 1
            atual += caractere
        elif caractere in ")]":
            profundidade = max(0, profundidade - 1)
            atual += caractere
        elif profundidade == 0 and caractere in ">+~":
            if atual.strip():
                tokens.append(atual.strip())
            atual = ""
            tokens.append(caractere)
        elif profundidade == 0 and caractere.isspace():
            if atual.strip():
                tokens.append(atual.strip())
            atual = ""
        else:
            atual += caractere
    if atual.strip():
        tokens.append(atual.strip())
    return tokens


def _seletor_complexo(texto):
    """Seletor com combinadores: div main, body>main, span ~ main."""
    tokens = _tokens_seletor(texto.strip().lower())
    partes = []
    combinador = None
    if not tokens:
        return None
    for token in tokens:
        if token in (">", "+", "~"):
            combinador = token
            continue
        parte = _parte_seletor(token)
        if parte is None:
            return None
        partes.append((combinador, parte))
        combinador = " "
    return partes or None


def _regras_invisiveis(css):
    """Seletores de bloco style interno que escondem elemento.

    Casa universal, tag, classe, id, atributo, combinado, descendente,
    filho, irmao e not declarados no proprio arquivo. Classe CSS
    externa continua limite sem browser, nao entra aqui.
    """
    seletores = []
    # Comentario CSS nao muda seletor nem declaracao: main/*x*/ e
    # /*x*/main escondem igual a main.
    css = re.sub(r"/\*.*?\*/", "", css or "", flags=re.DOTALL)
    for seletor, declaracoes in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
        if not _declaracao_invisivel(declaracoes):
            continue
        for trecho in _dividir_fora(seletor, ","):
            partes = _seletor_complexo(trecho.strip())
            if partes:
                seletores.append(partes)
    return seletores


def _casa_parte(tag, attrs, parte, elemento=None):
    if parte["tag"] and tag != parte["tag"]:
        return False
    classes = attrs.get("class", "").lower().split()
    if any(classe not in classes for classe in parte["classes"]):
        return False
    if any(attrs.get("id", "").lower() != id_ for id_ in parte["ids"]):
        return False
    for nome, operador, valor in parte["atributos"]:
        if nome not in attrs:
            return False
        atual = attrs[nome].lower()
        if operador is None or valor is None:
            continue
        if operador == "=" and atual != valor:
            return False
        if operador == "^=" and not atual.startswith(valor):
            return False
        if operador == "$=" and not atual.endswith(valor):
            return False
        if operador == "*=" and valor not in atual:
            return False
        if operador == "~=" and valor not in atual.split():
            return False
        if operador == "|=" and atual != valor and not atual.startswith(valor + "-"):
            return False
    atual_elemento = elemento or {
        "tag": tag, "attrs": attrs, "ancestrais": [], "irmaos": [],
        "filhos": [],
    }
    if any(_casa_complexo(negada, atual_elemento) for negada in parte["negacoes"]):
        return False
    if parte["alternativas"] and not any(
        _casa_complexo(alternativa, atual_elemento)
        for alternativa in parte["alternativas"]
    ):
        return False
    for nome, argumento in parte.get("estruturais", []):
        todos = atual_elemento.get("irmaos_todos", [])
        posicao = atual_elemento.get("posicao", 1)
        total = len(todos) if todos else posicao
        do_tipo = [e for e in todos if e.get("tag") == tag] or [atual_elemento]
        posicao_tipo = sum(
            1 for e in todos[:posicao] if e.get("tag") == tag) or 1
        total_tipo = len(do_tipo)
        def _nth(valor, alvo):
            alvo = alvo.replace(" ", "").lower()
            if alvo == "odd":
                return valor % 2 == 1
            if alvo == "even":
                return valor % 2 == 0
            if alvo.isdigit():
                return valor == int(alvo)
            achado = re.fullmatch(r"([+-]?\d*)n([+-]\d+)?", alvo)
            if not achado:
                return False
            coef = achado.group(1)
            coef = 1 if coef in ("", "+") else -1 if coef == "-" else int(coef)
            resto = int(achado.group(2) or 0)
            if coef == 0:
                return valor == resto
            diferenca = valor - resto
            return diferenca % coef == 0 and diferenca // coef >= 0
        conferencias = {
            "first-child": posicao == 1,
            "last-child": posicao == total,
            "only-child": total == 1,
            "first-of-type": posicao_tipo == 1,
            "last-of-type": posicao_tipo == total_tipo,
            "only-of-type": total_tipo == 1,
            "nth-child": _nth(posicao, argumento),
            "nth-last-child": _nth(total - posicao + 1, argumento),
            "nth-of-type": _nth(posicao_tipo, argumento),
            "nth-last-of-type": _nth(total_tipo - posicao_tipo + 1, argumento),
            "empty": not atual_elemento.get("filhos"),
            "root": not atual_elemento.get("ancestrais"),
        }
        if not conferencias.get(nome, False):
            return False
    for relativos in parte["descendentes"]:
        filhos = atual_elemento.get("filhos", [])
        descendentes_todos = []
        fila = list(filhos)
        while fila:
            atual = fila.pop(0)
            descendentes_todos.append(atual)
            fila.extend(atual.get("filhos", []))
        casou = False
        for filho_direto, complexo, irmao in relativos:
            if irmao:
                todos = atual_elemento.get("irmaos_todos", [])
                posicao = atual_elemento.get("posicao", 1)
                seguintes = todos[posicao:posicao + 1] if irmao == "+" else todos[posicao:]
                if any(_casa_complexo(complexo, c) for c in seguintes):
                    casou = True
                    break
                continue
            if not filho_direto:
                if any(_casa_complexo(complexo, c) for c in descendentes_todos):
                    casou = True
                    break
                continue
            # has(>div>span) e has(>div span): primeira parte casa
            # filho direto, resto desce a partir dele.
            for candidato in descendentes_todos:
                if not _casa_complexo(complexo, candidato):
                    continue
                if candidato in filhos:
                    casou = True
                    break
                ancestrais = candidato.get("ancestrais", [])
                # Ancestral logo depois do elemento e o filho direto
                # do caminho ate o candidato.
                for posicao, ancestral in enumerate(ancestrais):
                    if ancestral.get("tag") == atual_elemento.get("tag") and \
                            ancestral.get("attrs") == atual_elemento.get("attrs"):
                        filho = (
                            ancestrais[posicao + 1]
                            if posicao + 1 < len(ancestrais) else candidato
                        )
                        if _casa_parte(
                            filho["tag"], filho["attrs"], complexo[0][1], filho
                        ):
                            casou = True
                        break
                if casou:
                    break
            if casou:
                break
        if not casou:
            return False
    return True


def _casa_complexo(partes, elemento):
    def casa_desde(indice, atual):
        combinador, parte = partes[indice]
        if not _casa_parte(atual["tag"], atual["attrs"], parte, atual):
            return False
        if indice == 0:
            return True
        combinador_antes = partes[indice][0] or " "
        if combinador_antes == ">":
            if not atual["ancestrais"]:
                return False
            return casa_desde(indice - 1, atual["ancestrais"][-1])
        if combinador_antes == "+":
            if not atual["irmaos"]:
                return False
            return casa_desde(indice - 1, atual["irmaos"][-1])
        if combinador_antes == "~":
            return any(casa_desde(indice - 1, irmao) for irmao in atual["irmaos"])
        return any(
            casa_desde(indice - 1, ancestral)
            for ancestral in atual["ancestrais"]
        )

    return casa_desde(len(partes) - 1, elemento)


def _casa_seletor(tag, attrs, seletores, ancestrais=(), irmaos=(), filhos=(),
                  elemento_real=None):
    """ancestrais e irmaos: listas de dict tag, attrs, ancestrais, irmaos."""
    elemento = elemento_real or {
        "tag": tag, "attrs": attrs,
        "ancestrais": list(ancestrais), "irmaos": list(irmaos),
        "filhos": list(filhos),
    }

    return any(_casa_complexo(partes, elemento) for partes in seletores)


class _ColetorFront(HTMLParser):
    """Coleta tag, atributo exato e texto fora de script e style.

    Comentario nao vira tag, texto solto com data-testid escrito nao
    vira atributo, e atributo parecido como data-testid-falso,
    meu-data-testid ou data-testidx nao conta como data-testid.
    Elemento invisivel declarado, ou dentro de ancestral invisivel,
    nao conta marcador nem texto.
    """

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = []
        self.textos = []
        self.css_interno = []
        self._pilha = []
        self._filhos_raiz = []

    def _bloqueado(self):
        return any(frame["bloqueado"] for frame in self._pilha)

    def _contexto(self):
        ancestrais = [
            {
                "tag": frame["tag"], "attrs": frame["attrs"],
                "ancestrais": frame["ancestrais"], "irmaos": frame["irmaos"],
                "filhos": frame["filhos"],
                "posicao": frame.get("posicao", 1),
                "irmaos_todos": frame.get("irmaos_todos", []),
            }
            for frame in self._pilha
        ]
        irmaos = list(self._pilha[-1]["filhos"]) if self._pilha else list(self._filhos_raiz)
        return ancestrais, irmaos

    def _registrar_filho(self, elemento):
        if self._pilha:
            self._pilha[-1]["filhos"].append(elemento)
        else:
            self._filhos_raiz.append(elemento)

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        atributos = {k.lower(): (v or "") for k, v in attrs}
        bloqueado = (
            self._bloqueado()
            or tag in _TAGS_IGNORADAS
            or _elemento_invisivel(tag, atributos)
        )
        ancestrais, irmaos = self._contexto()
        todos = self._pilha[-1]["filhos"] if self._pilha else self._filhos_raiz
        elemento = {
            "tag": tag, "attrs": atributos,
            "ancestrais": ancestrais, "irmaos": irmaos, "filhos": [],
            "posicao": len(irmaos) + 1, "irmaos_todos": todos,
        }
        if not bloqueado:
            self.tags.append(elemento)
        self._registrar_filho(elemento)
        if tag not in _TAGS_VAZIAS:
            self._pilha.append({
                "tag": tag, "attrs": atributos, "bloqueado": bloqueado,
                "ancestrais": ancestrais, "irmaos": irmaos,
                "filhos": elemento["filhos"],
                "posicao": elemento["posicao"], "irmaos_todos": todos,
            })

    def handle_startendtag(self, tag, attrs):
        tag = tag.lower()
        atributos = {k.lower(): (v or "") for k, v in attrs}
        ancestrais, irmaos = self._contexto()
        todos = self._pilha[-1]["filhos"] if self._pilha else self._filhos_raiz
        elemento = {
            "tag": tag, "attrs": atributos,
            "ancestrais": ancestrais, "irmaos": irmaos, "filhos": [],
            "posicao": len(irmaos) + 1, "irmaos_todos": todos,
        }
        self._registrar_filho(elemento)
        if self._bloqueado() or tag in _TAGS_IGNORADAS:
            return
        if _elemento_invisivel(tag, atributos):
            return
        self.tags.append(elemento)

    def handle_endtag(self, tag):
        tag = tag.lower()
        for indice in range(len(self._pilha) - 1, -1, -1):
            if self._pilha[indice]["tag"] == tag:
                del self._pilha[indice:]
                return

    def handle_data(self, data):
        if any(frame["tag"] == "style" for frame in self._pilha):
            self.css_interno.append(data)
            return
        if not self._bloqueado() and data.strip():
            ancestrais, _ = self._contexto()
            self.textos.append((data.strip(), ancestrais))


def qa_front(caminho_html, elementos_obrigatorios=None, limite_kb=512):
    """QA estrutural de front local, sem browser externo."""
    limite = (
        "sem browser: prova estrutura declarada no arquivo, nao prova visual,"
        " clique real, mobile real nem dado ao vivo"
    )
    erros = []
    if not numero_valido(limite_kb) or limite_kb <= 0:
        return _resultado(["limite_kb malformado, esperado numero positivo"], limite)
    if elementos_obrigatorios is not None and not isinstance(
        elementos_obrigatorios, (list, tuple)
    ):
        return _resultado(["elementos_obrigatorios malformado, esperado lista"], limite)
    try:
        caminho = Path(caminho_html)
    except (TypeError, ValueError):
        return _resultado(["caminho de front malformado"], limite)
    if not caminho.is_file():
        return _resultado([f"arquivo de front inexistente: {caminho}"], limite)
    html = caminho.read_text(encoding="utf-8", errors="replace")
    tamanho_kb = len(html.encode("utf-8")) / 1024
    if tamanho_kb > limite_kb:
        erros.append(f"front acima do limite declarado: {tamanho_kb:.0f} KB, teto {limite_kb} KB")
    coletor = _ColetorFront()
    try:
        coletor.feed(html)
        coletor.close()
    except Exception as exc:
        erros.append(f"html nao parseavel: {exc}")
    # Bloco style interno que esconde tag, classe ou id declarado no
    # proprio arquivo tambem nao conta marcador nem texto, inclusive
    # por ancestral. Classe CSS externa segue limite sem browser.
    seletores = _regras_invisiveis(" ".join(coletor.css_interno))
    tags = [
        (elemento["tag"], elemento["attrs"])
        for elemento in coletor.tags
        if not _casa_seletor(
            elemento["tag"], elemento["attrs"], seletores,
            elemento["ancestrais"], elemento["irmaos"], elemento["filhos"],
            elemento_real=elemento,
        )
        and not any(
            _casa_seletor(
                ancestral["tag"], ancestral["attrs"], seletores,
                ancestral["ancestrais"], ancestral["irmaos"],
                ancestral.get("filhos", []), elemento_real=ancestral,
            )
            for ancestral in elemento["ancestrais"]
        )
    ]
    if not any(tag == "meta" and attrs.get("name", "").lower() == "viewport"
               and attrs.get("content", "").strip()
               for tag, attrs in tags):
        erros.append("mobile nao declarado: sem meta viewport real")
    if not any(attrs.get("data-testid", "").strip() or attrs.get("data-estado", "").strip()
               for tag, attrs in tags):
        erros.append("estado nao testavel: sem data-testid nem data-estado real")
    if not any(
        (tag == "meta" and attrs.get("name", "").lower() == "limite-visual"
         and attrs.get("content", "").strip())
        or attrs.get("data-limite-visual", "").strip()
        for tag, attrs in tags
    ):
        erros.append("limite visual nao declarado: sem meta limite-visual real")
    # Elemento obrigatorio conta como tag, id, classe, data-testid,
    # data-estado ou texto visivel. Atributo falso nao conta.
    presentes = set()
    for tag, attrs in tags:
        presentes.add(tag)
        for chave in ("id", "data-testid", "data-estado"):
            if attrs.get(chave):
                presentes.add(attrs[chave])
        presentes.update(attrs.get("class", "").split())
    texto_visivel = " ".join(
        texto
        for texto, ancestrais in coletor.textos
        if not any(
            _casa_seletor(
                ancestral["tag"], ancestral["attrs"], seletores,
                ancestral["ancestrais"], ancestral["irmaos"],
                ancestral.get("filhos", []), elemento_real=ancestral,
            )
            for ancestral in ancestrais
        )
    )
    for elemento in elementos_obrigatorios or []:
        if not isinstance(elemento, str) or (
            elemento not in presentes and elemento not in texto_visivel
        ):
            erros.append(f"elemento obrigatorio faltando no front: {elemento}")
    if TRAVESSAO_GIGANTE in html:
        erros.append("travessao gigante proibido no front")
    return _resultado(erros, limite)


def qa_servidor_sqlite(caminho_db, tabela, coluna_chave, valor_chave, esperado=None):
    """Dado gravado e relido, sem duplicidade, campos conferidos."""
    erros = []
    for identificador in (tabela, coluna_chave):
        if not isinstance(identificador, str) or not re.fullmatch(
            r"[A-Za-z_][A-Za-z0-9_]*", identificador
        ):
            return _resultado([f"identificador invalido: {identificador}"])
    if esperado is not None and not isinstance(esperado, dict):
        return _resultado(["esperado malformado, esperado objeto"])
    try:
        caminho = Path(caminho_db)
    except (TypeError, ValueError):
        return _resultado(["caminho de banco malformado"])
    if not caminho.is_file():
        return _resultado([f"banco inexistente: {caminho_db}"])
    conn = sqlite3.connect(str(caminho_db))
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(
            f"SELECT * FROM {tabela} WHERE {coluna_chave} = ?", (valor_chave,)
        ).fetchall()
    except sqlite3.Error as exc:
        return _resultado([f"erro ao reler servidor: {exc}"])
    finally:
        conn.close()
    if len(rows) == 0:
        erros.append("dado nao gravado: leitura de volta vazia")
    elif len(rows) > 1:
        erros.append(f"duplicidade no servidor: {len(rows)} registros para a mesma chave")
    else:
        registro = dict(rows[0])
        for campo, valor in (esperado or {}).items():
            if registro.get(campo) != valor:
                erros.append(
                    f"campo relido diverge: {campo} gravado '{registro.get(campo)}',"
                    f" esperado '{valor}'"
                )
    return _resultado(erros)


def qa_matriz(itens, declarado_pronto):
    """Parcial ou nao na matriz reprova declaracao de pronto.

    Status e normalizado (espaco, caixa e acento nao escapam). Status
    desconhecido reprova sempre. Matriz vazia ou malformada reprova.
    Parcial nunca aprova como pronto: com declarado_pronto, reprova.
    Sem declarar pronto, parcial honesto nao reprova, mas nao vira sim.
    """
    erros = []
    if not isinstance(declarado_pronto, bool):
        erros.append("declarado_pronto malformado, esperado booleano")
        declarado_pronto = bool(declarado_pronto)
    if not isinstance(itens, (list, tuple)) or len(itens) == 0:
        erros.append("matriz vazia ou malformada, nada provado")
        return _resultado(erros)
    for item in itens:
        if not isinstance(item, dict):
            erros.append(f"item de matriz malformado: {item!r}")
            continue
        bruto = item.get("status")
        status = sem_acento(bruto).strip() if isinstance(bruto, str) else ""
        nome = item.get("nome")
        if status not in STATUS_MATRIZ:
            erros.append(f"status desconhecido na matriz: item '{nome}' esta {bruto!r}")
            continue
        if status in ("parcial", "nao"):
            if declarado_pronto:
                erros.append(
                    f"parcial vendido como pronto: item '{nome}' esta {status}"
                )
            elif status == "nao":
                erros.append(f"item nao na matriz: {nome}")
    return _resultado(erros)
