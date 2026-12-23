"""Helpers mecanicos compartilhados pelas maos P0."""
import hashlib
import json
import math
import re
import unicodedata

TRAVESSAO_GIGANTE = "\u2014"

# Nucleo universal: detectar garantia ou promessa ligada a resultado.
# Quais resultados sao proibidos e decisao de adaptador de operacao,
# que fornece os alvos. O nucleo nao carrega lista de operacao.
_NEGACOES = {"nao", "nunca", "sem", "jamais", "nenhuma", "nenhum", "nem"}
# Disclaimer: "garantia nenhuma", "garantia zero de vendas".
_NEGACAO_DEPOIS = {"nenhuma", "nenhum", "zero"}
# "nao ha garantia", "nao oferecemos garantia de resultado".
_VERBOS_SEM_OFERTA = {
    "ha", "existe", "oferecemos", "ofereco", "oferece", "oferecida",
    "oferecido", "damos", "dou", "dada", "dado", "temos", "tenho", "tem",
    "fazemos", "faco", "faz", "feita", "feito", "daremos",
}
# Enchimento que nao quebra a ligacao entre clausulas vizinhas:
# "garantia total: primeiro lugar", "promessa feita: agenda cheia",
# "agenda cheia, fica garantida", "primeiro lugar, com garantia".
# Palavra de funcao e forca que nao introduz conteudo novo entre alvo
# e garantia: ligacao, auxiliar, adverbio e expressao de marketing.
# "agenda cheia, com certeza vai ser garantida", "agenda cheia, sem
# sombra de duvida garantida", "garantia absoluta e total: primeiro
# lugar", "garantia em contrato: primeiro lugar", "primeiro lugar,
# sem duvida, garantido". Substantivo novo fora da lista quebra a
# ligacao: "garantia de suporte: resultado medido" nao promete.
_ENCHIMENTO = {
    "e", "eh", "sao", "ser", "sera", "serao", "foi", "foram", "fica",
    "ficam", "ficar", "ficara", "ficarao", "esta", "estao", "vai", "vao",
    "vem", "pode", "podem", "deve", "devem", "sim", "mesmo", "certamente",
    "definitivamente", "absolutamente", "totalmente", "realmente",
    "sempre", "ja", "com", "certeza", "toda", "todo", "sem", "duvida",
    "alguma", "algum", "sombra", "de", "verdade", "por", "escrito",
    "escrita", "pra", "para", "valer", "isso", "confiar", "acredite",
    "firme", "absoluta", "absoluto", "total", "plena", "pleno",
    "completa", "completo", "maxima", "maximo", "real", "verdadeira",
    "verdadeiro", "feita", "feito", "em", "contrato", "nao", "conversa",
    "a", "o", "ao", "do", "da", "no", "na", "que", "se", "mais", "muito",
    "ter", "tenha", "assinado", "assinada", "embaixo", "aqui", "agora",
    "hoje", "mundo", "disso", "nisso", "nenhuma", "nenhum", "fique",
    "tranquilo", "tranquila", "anotar", "anota", "confia", "juro",
    "relaxa", "medo", "olhos", "fechados", "fechado", "ai", "palavra",
    "honra", "eu", "assino", "coloco", "minha", "mao", "fogo",
    "estou", "falando", "serio", "nisso", "acreditar", "no",
}
_MODIFICADORES = _ENCHIMENTO
_ENCHIMENTO_ANTES = _ENCHIMENTO
# Ligacao entre negacao e garantia: "vendas nao sao garantidas",
# "ranking nao e garantido", "vendas nao foram prometidas".
_LIGACAO_NEGACAO = {
    "e", "eh", "sao", "sera", "serao", "foi", "foram", "era", "eram",
    "seria", "seriam", "fica", "ficam",
}
# Garantia seguida de verbo de entrega e promessa de acao, nao cruza
# clausula: "resultado medido, prometemos entregar o relatorio" passa.
_VERBOS_ENTREGA = {
    "entregar", "enviar", "mandar", "fazer", "apresentar", "mostrar",
    "responder", "atender", "ligar", "chamar",
}


def sem_acento(texto):
    texto = unicodedata.normalize("NFKD", str(texto))
    return "".join(c for c in texto if not unicodedata.combining(c)).lower()


def _tokens_com_clausula(texto):
    """Tokens normalizados com indice de clausula por pontuacao.

    Pontuacao repetida nao abre clausula vazia: "agenda cheia...
    garantida" e "agenda cheia!! garantida" continuam vizinhas.
    """
    norm = sem_acento(texto)
    tokens = []
    clausula = 0
    tem_token_na_clausula = False
    for parte in re.finditer(r"[a-z0-9]+|[,;:!?\n.]", norm):
        valor = parte.group(0)
        if valor in ",;:!?\n.":
            if tem_token_na_clausula:
                clausula += 1
                tem_token_na_clausula = False
        else:
            tokens.append((valor, clausula))
            tem_token_na_clausula = True
    return tokens


def garantias_de_resultado(texto, alvos):
    """Detecta garantia/promessa perto de resultado fornecido pelo adaptador.

    Cobre "garantimos que voce fica em primeiro lugar", "promessa de
    agenda cheia" e "prometemos o topo do Google". Negacao colada na
    garantia ou no alvo cancela: "resultado sem garantia", "nao
    garantimos resultado", "sem promessa de ranking". Negacao de
    marketing longe do alvo nao cancela: "sem esforco, agenda cheia
    garantida" e "nao perca: primeiro lugar garantido" reprovam.
    Garantia em clausula vizinha liga com enchimento natural na borda:
    "garantia total: primeiro lugar", "agenda cheia, fica garantida",
    "primeiro lugar, com garantia". Garantia com objeto proprio nao
    liga no alvo vizinho: "garantia de suporte" nao promete ranking.
    Disclaimer cancela: "nenhuma garantia de resultado", "nao ha
    garantia de resultado", "garantia zero de vendas".
    """
    if texto is None:
        return []
    if not isinstance(texto, str):
        return ["texto com tipo errado, esperado texto"]
    pares = _tokens_com_clausula(texto)
    tokens = [t for t, _ in pares]
    if not tokens or not alvos:
        return []
    garantias = [
        i for i, t in enumerate(tokens)
        if t.startswith(("garant", "promet", "promess", "assegur"))
    ]
    if not garantias:
        return []
    inicios_alvo = set()
    for alvo in alvos:
        partes_alvo = [t for t, _ in _tokens_com_clausula(str(alvo))]
        if partes_alvo:
            inicios_alvo.add(partes_alvo[0])

    def garantia_negada(g, i, fim_alvo):
        # Garantia com objeto proprio nao promete outro alvo:
        # "garantia de suporte ao cliente" nao promete cliente,
        # "vendas com garantia de suporte" nao promete vendas. So
        # liga quando o objeto e o proprio alvo: "garantia de
        # resultado" e "promessa de agenda cheia" reprovam.
        if (
            g + 2 < len(tokens)
            and tokens[g + 1] in ("de", "do", "da")
            and pares[g + 1][1] == pares[g][1]
            and tokens[g + 2] not in inicios_alvo
            and tokens[g + 2] not in _ENCHIMENTO
            and i != g + 2
        ):
            return True
        # Objeto proprio sem de tambem desliga: "garantimos suporte ao
        # cliente" nao promete cliente, "resultado medido, garantimos
        # suporte" nao promete resultado. Enchimento depois da
        # garantia nao desliga: "garantia total: primeiro lugar".
        if (
            g + 1 < len(tokens)
            and pares[g + 1][1] == pares[g][1]
            and tokens[g + 1] not in inicios_alvo
            and tokens[g + 1] not in _ENCHIMENTO
            and tokens[g + 1] not in _VERBOS_ENTREGA
            and tokens[g + 1] not in _NEGACOES
            and i != g + 1
        ):
            return True
        # Promessa de acao com objeto proprio nao promete alvo longe:
        # "prometemos entregar o relatorio de resultado" passa,
        # "prometemos entregar resultado" reprova, alvo colado no
        # verbo de entrega.
        if (
            g + 1 < len(tokens)
            and tokens[g + 1] in _VERBOS_ENTREGA
            and pares[g + 1][1] == pares[g][1]
            and i > g + 2
            and not all(
                t in _ENCHIMENTO or t in ("o", "a", "os", "as", "um", "uma",
                                           "voce", "vc", "te", "lhe",
                                           "seu", "sua", "seus", "suas")
                for t in tokens[g + 2:i]
            )
        ):
            # "prometemos entregar o resultado" e "prometemos fazer
            # voce ficar em primeiro lugar" prometem o alvo, artigo e
            # enchimento curto nao desligam. Objeto proprio no meio
            # desliga: "entregar o relatorio de resultado" passa.
            return True
        # Negacao colada na garantia, na mesma clausula, cancela:
        # "sem garantia", "nenhuma garantia", "sem nenhuma promessa".
        # Negacao no fim da clausula anterior nao cancela: "agenda
        # cheia, sem duvida nenhuma, garantida" e promessa. Negacao
        # colada no alvo nao cancela garantia depois dele: "nao fique
        # sem vendas garantidas" e promessa de marketing.
        if (
            g > 0
            and tokens[g - 1] in _NEGACOES
            and pares[g - 1][1] == pares[g][1]
        ):
            return True
        # "sem qualquer garantia", "sem qualquer tipo de garantia de
        # resultado": negador com so enchimento de disclaimer no meio.
        for k in range(max(0, g - 4), g):
            if (
                tokens[k] in _NEGACOES
                and pares[k][1] == pares[g][1]
                and all(
                    t in ("qualquer", "tipo", "de", "nenhuma", "nenhum", "especie", "alguma", "algum")
                    for t in tokens[k + 1:g]
                )
                and k + 1 < g
            ):
                return True
        # "garantia nenhuma", "garantia zero de vendas".
        if (
            g + 1 < len(tokens)
            and tokens[g + 1] in _NEGACAO_DEPOIS
            and pares[g + 1][1] == pares[g][1]
        ):
            return True
        # "nao ha garantia", "nao oferecemos garantia de resultado".
        if (
            g >= 2
            and tokens[g - 2] == "nao"
            and tokens[g - 1] in _VERBOS_SEM_OFERTA
            and pares[g - 2][1] == pares[g][1]
        ):
            return True
        # "ranking nao e garantido", "vendas nao sao garantidas":
        # negacao ate 3 tokens antes da garantia, na mesma clausula,
        # so com ligacao no meio.
        for k in range(max(0, g - 3), g):
            if tokens[k] in _NEGACOES and pares[k][1] == pares[g][1] and all(
                t in _LIGACAO_NEGACAO for t in tokens[k + 1:g]
            ):
                return True
        # "nenhum resultado e garantido": nenhum ou nenhuma colado no
        # alvo e disclaimer. Sem colado no alvo nao cancela, marketing
        # usa isso: "nao fique sem vendas garantidas" reprova. A
        # garantia negada assim tambem nao liga em alvo da frase
        # seguinte: "nenhum resultado e garantido. Nenhuma garantia
        # de resultado." passa inteiro.
        if (
            i > 0
            and tokens[i - 1] in ("nenhum", "nenhuma")
            and pares[i - 1][1] == pares[i][1]
        ):
            return True
        for k in range(g):
            if (
                tokens[k] in ("nenhum", "nenhuma")
                and pares[k][1] == pares[g][1]
                and any(
                    t in inicios_alvo or t in _LIGACAO_NEGACAO
                    for t in tokens[k + 1:g]
                )
            ):
                return True
        # "garantia de resultado: nenhuma", "garantia de resultado:
        # nenhuma mesmo": clausula seguinte com nenhuma, nenhum ou
        # zero e so enchimento cancela. "vendas garantidas: nenhuma
        # duvida" nao cancela, duvida nao e enchimento de disclaimer.
        # Vale depois do alvo e depois da garantia, para frase honesta
        # junta nao ligar garantia negada em alvo da frase anterior:
        # "vendas nao foram prometidas. Garantia de resultado: nenhuma
        # mesmo." passa inteiro.
        for base in (fim_alvo, g):
            depois = base + 1
            while depois < len(tokens) and pares[depois][1] == pares[base][1]:
                depois += 1
            if depois < len(tokens) and pares[depois][1] == pares[base][1] + 1:
                clausula_seguinte = [
                    t for t, c in pares if c == pares[depois][1]
                ]
                if (
                    clausula_seguinte
                    and clausula_seguinte[0] in _NEGACAO_DEPOIS
                    and all(
                        t in _NEGACAO_DEPOIS
                        or t in ("mesmo", "certamente", "de", "verdade")
                        for t in clausula_seguinte
                    )
                ):
                    return True
        # "de forma alguma garantimos resultado", "em hipotese alguma
        # garantimos resultado": alguma com forma, hipotese, jeito,
        # maneira ou modo antes da garantia e disclaimer.
        for k in range(max(0, g - 3), g):
            if tokens[k] in ("alguma", "algum") and pares[k][1] == pares[g][1]:
                antes = [
                    t for t, c in pares[:k] if c == pares[g][1]
                ]
                if any(
                    t in ("forma", "hipotese", "jeito", "maneira", "modo")
                    for t in antes
                ):
                    return True
        # "garantia de resultado alguma nao existe": alguma nao ou nao
        # existe depois da garantia, na mesma clausula, e disclaimer.
        # "garantia nao e conversa" nao cancela, conversa nao e existe.
        depois_garantia = []
        j = g + 1
        while j < len(tokens) and pares[j][1] == pares[g][1]:
            depois_garantia.append(tokens[j])
            j += 1
        for a, b in zip(depois_garantia, depois_garantia[1:]):
            if (a, b) in (("alguma", "nao"), ("algum", "nao"),
                          ("nao", "existe"), ("nao", "ha")):
                return True
            # "garantia de resultado nao oferecemos", "promessa de
            # resultado nao fazemos": negacao depois do objeto.
            if a == "nao" and b in _VERBOS_SEM_OFERTA:
                return True
        # Negacao depois do objeto com pontuacao no meio tambem e
        # disclaimer: "garantia de resultado, nao oferecemos",
        # "garantia de resultado: nao oferecemos" e "garantia de
        # resultado. Nao oferecemos." Entre garantia e negacao so
        # pode haver de, alvo, enchimento e sujeito como a gente, nos.
        for k in range(g + 1, min(len(tokens) - 1, g + 10)):
            if tokens[k] == "nao" and (
                tokens[k + 1] in _VERBOS_SEM_OFERTA
                or (
                    tokens[k + 1] in _LIGACAO_NEGACAO
                    and k + 2 < len(tokens)
                    and tokens[k + 2] in _VERBOS_SEM_OFERTA
                )
            ):
                meio = tokens[g + 1:k]
                if all(
                    t in _ENCHIMENTO or t in inicios_alvo
                    or t in ("de", "do", "da", "gente", "nos", "a")
                    for t in meio
                ):
                    return True
        # "garantia de resultado nenhuma": nenhuma depois do objeto,
        # na mesma clausula ou na seguinte sozinha, e disclaimer.
        for k in range(g + 1, min(len(tokens), g + 6)):
            if (
                tokens[k] in ("nenhuma", "nenhum")
                and tokens[k - 1] != "duvida"
                and not (k + 1 < len(tokens) and tokens[k + 1] == "duvida")
            ):
                # "sem duvida nenhuma" e "nenhuma duvida" sao marketing,
                # nao disclaimer: nenhuma depois de duvida nao cancela.
                meio = tokens[g + 1:k]
                # Meio vazio nao cancela: "vendas garantidas: nenhuma
                # duvida" e promessa de marketing.
                if meio and all(
                    t in _ENCHIMENTO or t in inicios_alvo
                    or t in ("de", "do", "da")
                    for t in meio
                ):
                    return True
        # Negacao antes com pontuacao: "nao oferecemos, garantia de
        # resultado" e "nao e oferecida garantia de resultado" tambem
        # sao disclaimer.
        for k in range(max(0, g - 5), g - 1):
            if tokens[k] == "nao" and (
                tokens[k + 1] in _VERBOS_SEM_OFERTA
                or (
                    tokens[k + 1] in _LIGACAO_NEGACAO
                    and k + 2 < len(tokens)
                    and tokens[k + 2] in _VERBOS_SEM_OFERTA
                )
            ):
                fim_negacao = k + 2 if tokens[k + 1] in _VERBOS_SEM_OFERTA else k + 3
                if all(t in _ENCHIMENTO for t in tokens[fim_negacao:g]):
                    return True
        return False

    def cruza_clausula(g, i):
        clausula_alvo = pares[i][1]
        clausula_garantia = pares[g][1]
        if clausula_alvo == clausula_garantia:
            return True
        # Ponte curta entre alvo e garantia nao quebra a ligacao:
        # "resultado, sim, assegurado", "agenda cheia, sim, sim,
        # garantida", "agenda cheia, pode anotar, garantida" e
        # "agenda cheia, palavra de honra, garantida". Clausula do
        # meio curta, sem alvo novo, e enchimento de marketing.
        # Garantia negada, com objeto proprio ou de acao ja foi
        # desligada antes, entao ponte curta nao cria falso positivo
        # nesses controles.
        diferenca = abs(clausula_alvo - clausula_garantia)
        if diferenca >= 2:
            inicio = min(clausula_alvo, clausula_garantia)
            clausulas_meio = [
                [t for t, c in pares if c == clausula]
                for clausula in range(inicio + 1, inicio + diferenca)
            ]
            tokens_meio = [t for clausula in clausulas_meio for t in clausula]
            if (
                tokens_meio
                and all(clausulas_meio)
                and not any(t in inicios_alvo for t in tokens_meio)
            ):
                return cruza_clausula_vizinha(g, i, deslocamento=diferenca)
            return False
        return cruza_clausula_vizinha(g, i, deslocamento=1)

    def cruza_clausula_vizinha(g, i, deslocamento):
        clausula_alvo = pares[i][1]
        clausula_garantia = pares[g][1]
        if clausula_alvo == clausula_garantia + deslocamento:
            # Garantia antes, alvo na clausula seguinte. So modificador
            # pode ficar entre a garantia e a pontuacao: "garantia
            # total: primeiro lugar" cruza, "garantia de suporte:
            # resultado medido" nao cruza, objeto proprio declarado.
            depois = []
            j = g + 1
            while j < len(tokens) and pares[j][1] == clausula_garantia:
                depois.append(tokens[j])
                j += 1
            if all(t in _MODIFICADORES for t in depois):
                return True
            # Promessa de acao com pontuacao depois do verbo tambem
            # liga: "prometemos entregar, o resultado", "prometemos
            # entregar: agenda cheia", "prometemos fazer voce ficar,
            # em primeiro lugar". Entre verbo e alvo so artigo,
            # possessivo e enchimento. Objeto proprio no meio nao
            # liga: "prometemos entregar, o relatorio" passa.
            if depois and depois[0] in _VERBOS_ENTREGA:
                meio = tokens[g + 2:i]
                return all(
                    t in _ENCHIMENTO
                    or t in ("o", "a", "os", "as", "um", "uma", "voce",
                             "vc", "te", "lhe", "seu", "sua", "seus", "suas")
                    for t in meio
                )
            return False
        if clausula_garantia == clausula_alvo + deslocamento:
            # Alvo antes, garantia na clausula seguinte. So enchimento
            # pode abrir a clausula: "agenda cheia, fica garantida",
            # "agenda cheia, vai ficar garantida", "primeiro lugar,
            # com garantia", "vendas, prometidas".
            antes = []
            j = g - 1
            while j >= 0 and pares[j][1] == clausula_garantia:
                antes.append(tokens[j])
                j -= 1
            if not all(t in _ENCHIMENTO_ANTES for t in antes):
                return False
            # Garantia com objeto proprio nao liga no alvo anterior:
            # "sem promessa de ranking, garantia de suporte" passa.
            if (
                g + 2 < len(tokens)
                and tokens[g + 1] in ("de", "do", "da")
                and pares[g + 1][1] == clausula_garantia
                and tokens[g + 2] not in inicios_alvo
                and tokens[g + 2] not in _MODIFICADORES
            ):
                return False
            # Promessa de acao nao liga no alvo anterior: "resultado
            # medido, prometemos entregar o relatorio" passa.
            if (
                g + 1 < len(tokens)
                and pares[g + 1][1] == clausula_garantia
                and tokens[g + 1] in _VERBOS_ENTREGA
            ):
                return False
            return True
        return False

    achados = []
    for alvo in alvos:
        partes = [t for t, _ in _tokens_com_clausula(str(alvo))]
        if not partes:
            continue
        for i in range(len(tokens) - len(partes) + 1):
            if tokens[i:i + len(partes)] != partes:
                continue
            for g in garantias:
                # Sem teto de distancia: enchimento longo repetido
                # entre alvo e garantia continua ligando. Garantia
                # negada, com objeto proprio ou de acao desliga antes.
                if garantia_negada(g, i, i + len(partes) - 1):
                    continue
                if not cruza_clausula(g, i):
                    continue
                achados.append(f"{tokens[g]} + {alvo}")
    return sorted(set(achados))


def vazio(valor):
    return (
        valor is None
        or (isinstance(valor, str) and not valor.strip())
        or (isinstance(valor, (list, dict)) and len(valor) == 0)
    )


def numero_valido(valor):
    """Numero finito de verdade: bool, texto, NaN e infinito nao contam."""
    return (
        isinstance(valor, (int, float))
        and not isinstance(valor, bool)
        and math.isfinite(valor)
    )


def texto_valido(valor):
    return isinstance(valor, str) and bool(valor.strip())


def hash_canonico(objeto):
    """Hash estavel de um objeto JSON, para ligar aprovacao a proposta exata.

    Levanta TypeError ou ValueError se o objeto nao for JSON valido
    (tipo nao serializavel, NaN, infinito). Chamador trata como entrada
    malformada e nega limpo.
    """
    bruto = json.dumps(
        objeto, ensure_ascii=False, sort_keys=True,
        separators=(",", ":"), allow_nan=False,
    )
    return hashlib.sha256(bruto.encode("utf-8")).hexdigest()


def normalizar_valor(valor):
    return re.sub(r"\s+", " ", sem_acento(valor or "")).strip()
