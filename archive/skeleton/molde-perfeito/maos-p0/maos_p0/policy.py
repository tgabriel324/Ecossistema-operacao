"""Mao 5: policy engine deterministico.

Decide permitir, negar ou pedir aprovacao fora do modelo. Aprovacao vale
so para o hash exato da proposta, aprovada pelo aprovador configurado, padrao do adaptador atual Thomas, com expira_em
obrigatorio e validade maxima de 24 horas a partir de agora. Aprovacao
sem expira_em e invalida, nao vale para sempre. Mudou a proposta, a
aprovacao nao vale.

Orcamento confere o maior entre valor e custo contra o
orcamento_restante declarado. Promessa proibida e orcamento estourado
negam mesmo com aprovacao: aprovacao nao cria orcamento nem autoriza
promessa falsa. Gasto com valor ou custo positivo sem
orcamento_restante declarado nunca permite, nem com aprovacao: pede
aprovacao com o motivo de declarar o orcamento, porque sem orcamento
declarado nao ha o que conferir.

Entrada malformada (valor como texto, hora como texto, janela errada,
tipo errado em campo conhecido, proposta nao serializavel em JSON)
nega limpo com motivo, nunca levanta excecao para o chamador.
"""
import time

from .adaptadores import CONFIG_POLICY_PADRAO, promessas_proibidas_operacao
from .comum import garantias_de_resultado, hash_canonico, numero_valido, texto_valido

ACOES_LEITURA = {"leitura", "rascunho", "proposta"}
ACOES_SENSIVEIS = {"gasto", "envio_externo", "exclusao", "fechamento", "compromisso"}
ACOES_CONHECIDAS = ACOES_LEITURA | ACOES_SENSIVEIS

# Validade maxima da aprovacao: expira_em obrigatorio, no futuro e no
# maximo 24 horas depois de agora. Sem expira_em, aprovacao invalida.
VALIDADE_MAXIMA_APROVACAO_SEG = 24 * 3600

_CAMPOS_NUMERICOS = ("valor", "custo", "orcamento_restante", "hora")
_CAMPOS_BOOLEANOS = ("destino_novo", "padrao_aprovado", "contem_dado_pessoal")


def hash_proposta(proposta):
    return hash_canonico(proposta)


def _negar(motivos, h=None):
    if isinstance(motivos, str):
        motivos = [motivos]
    return {"decisao": "negar", "motivos": motivos, "hash": h}


def _aprovacao_valida(proposta, aprovacao, agora, h, aprovador="Thomas"):
    if not isinstance(aprovacao, dict):
        return False, "sem aprovacao"
    if not aprovador or not aprovacao.get("aprovador") or aprovacao.get("aprovador") != aprovador:
        return False, f"aprovador nao e {aprovador}"
    if not isinstance(aprovacao.get("hash"), str) or aprovacao.get("hash") != h:
        return False, "aprovacao nao bate com o hash exato da proposta"
    expira = aprovacao.get("expira_em")
    if expira is None:
        return False, "aprovacao sem expira_em e invalida, nao vale para sempre"
    if not numero_valido(expira):
        return False, "aprovacao com expira_em malformado, esperado numero"
    if agora > expira:
        return False, "aprovacao expirada"
    if expira - agora > VALIDADE_MAXIMA_APROVACAO_SEG:
        return False, "aprovacao com validade longa demais, maximo de 24 horas"
    return True, "aprovacao valida para esta proposta exata"


def _validar_forma(proposta, agora):
    """Retorna lista de motivos de entrada malformada, vazia se a forma ok."""
    erros = []
    if not numero_valido(agora):
        erros.append("agora malformado, esperado numero")
    if not texto_valido(proposta.get("acao")):
        erros.append("proposta sem acao valida, esperado texto nao vazio")
        return erros
    for campo in _CAMPOS_NUMERICOS:
        valor = proposta.get(campo)
        if valor is not None and not numero_valido(valor):
            erros.append(f"campo {campo} malformado, esperado numero")
    for campo in ("valor", "custo"):
        valor = proposta.get(campo)
        if numero_valido(valor) and valor < 0:
            erros.append(f"{campo} negativo")
    restante = proposta.get("orcamento_restante")
    if numero_valido(restante) and restante < 0:
        erros.append("orcamento_restante negativo")
    hora = proposta.get("hora")
    if numero_valido(hora) and not (0 <= hora <= 24):
        erros.append(f"hora fora do intervalo de 0 a 24: {hora}")
    for campo in _CAMPOS_BOOLEANOS:
        valor = proposta.get(campo)
        if valor is not None and not isinstance(valor, bool):
            erros.append(f"campo {campo} malformado, esperado booleano")
    texto = proposta.get("texto")
    if texto is not None and not isinstance(texto, str):
        erros.append("campo texto malformado, esperado texto")
    destino = proposta.get("destino")
    if destino is not None and not isinstance(destino, str):
        erros.append("campo destino malformado, esperado texto")
    janela = proposta.get("janela")
    if janela is not None:
        if (
            not isinstance(janela, (list, tuple))
            or len(janela) != 2
            or not all(numero_valido(v) for v in janela)
            or not (0 <= janela[0] <= janela[1] <= 24)
        ):
            erros.append("campo janela malformado, esperado [inicio, fim] entre 0 e 24")
    return erros


def avaliar(proposta, aprovacao=None, agora=None, config=None):
    """Retorna decisao: permitir, negar ou pedir_aprovacao, com motivos.

    proposta: acao, destino, destino_novo, padrao_aprovado, valor, custo,
    orcamento_restante, hora (0 a 24), janela [inicio, fim],
    contem_dado_pessoal, texto.
    """
    config = {**CONFIG_POLICY_PADRAO, **(config or {})}
    agora = time.time() if agora is None else agora
    if not isinstance(proposta, dict):
        return _negar("proposta malformada, esperado objeto")
    try:
        h = hash_proposta(proposta)
    except (TypeError, ValueError):
        return _negar("proposta malformada, nao serializavel em JSON valido")
    erros_forma = _validar_forma(proposta, agora)
    if erros_forma:
        return _negar(erros_forma, h)
    acao = proposta["acao"]
    if acao not in ACOES_CONHECIDAS:
        return _negar(f"acao desconhecida: {acao}", h)

    if config.get("verificar_promessas", True):
        alvos = config.get("alvos_promessa")
        promessas = (
            garantias_de_resultado(proposta.get("texto"), alvos=alvos)
            if alvos is not None else promessas_proibidas_operacao(proposta.get("texto"))
        )
    else:
        promessas = []
    if promessas:
        return _negar([f"promessa proibida no texto: {p}" for p in promessas], h)

    # Orcamento confere o maior entre valor e custo. Valor alto com custo
    # baixo nao escapa, e custo alto com valor baixo tambem nao.
    comprometido = max(proposta.get("valor") or 0, proposta.get("custo") or 0)
    restante = proposta.get("orcamento_restante")
    if restante is not None and comprometido > restante:
        return _negar(
            f"orcamento estourado: maior entre valor e custo {comprometido} "
            f"maior que restante {restante}",
            h,
        )

    precisa_aprovacao = []
    # Gasto positivo sem orcamento declarado: aprovacao nao substitui a
    # conferencia. Fica pedindo ate declarar orcamento_restante.
    gasto_sem_orcamento = (
        acao == "gasto" and comprometido > 0 and restante is None
    )
    if gasto_sem_orcamento:
        precisa_aprovacao.append(
            "gasto sem orcamento_restante declarado, aprovacao nao cria "
            "orcamento: declare o orcamento para conferir"
        )
    if acao == "gasto" and proposta.get("valor") is None and proposta.get("custo") is None:
        precisa_aprovacao.append("gasto sem valor nem custo declarado")
        gasto_sem_orcamento = True
    if acao in ACOES_SENSIVEIS:
        if acao == "envio_externo" and proposta.get("padrao_aprovado") and not proposta.get("destino_novo"):
            pass  # envio dentro de padrao ja aprovado, destino conhecido
        else:
            precisa_aprovacao.append(f"acao sensivel: {acao}")
    if proposta.get("destino_novo"):
        precisa_aprovacao.append("destino novo")
    if proposta.get("contem_dado_pessoal") and acao not in ACOES_LEITURA:
        precisa_aprovacao.append("dado pessoal em acao com efeito")
    if acao == "envio_externo":
        hora = proposta.get("hora")
        janela = proposta.get("janela")
        if hora is None or janela is None:
            precisa_aprovacao.append("envio externo sem hora ou janela declarada")
        else:
            inicio, fim = janela
            if not (inicio <= hora <= fim):
                precisa_aprovacao.append(
                    f"horario fora da janela: {hora} fora de {inicio} a {fim}"
                )

    if not precisa_aprovacao:
        return {"decisao": "permitir", "motivos": ["dentro da regra"], "hash": h}

    valida, motivo_aprovacao = _aprovacao_valida(proposta, aprovacao, agora, h, config.get("aprovador", "Thomas"))
    if valida and not gasto_sem_orcamento:
        return {
            "decisao": "permitir",
            "motivos": precisa_aprovacao + [motivo_aprovacao],
            "hash": h,
        }
    motivos = precisa_aprovacao + [motivo_aprovacao]
    if valida and gasto_sem_orcamento:
        motivos.append("aprovacao valida, mas sem orcamento declarado nao permite")
    return {"decisao": "pedir_aprovacao", "motivos": motivos, "hash": h}
