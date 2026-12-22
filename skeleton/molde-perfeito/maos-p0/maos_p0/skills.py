"""Mao 11: biblioteca de skills carregaveis.

Skill e conhecimento procedural sob demanda: metadados no indice,
conteudo completo carregado quando a missao pede. Skill incompleta
reprova na carga, nao entra calada. Secao obrigatoria exige titulo e
conteudo minimo de verdade: skill so com titulos e zero conteudo
reprova, secao com duas palavras tambem.
"""
import json
import re
from pathlib import Path

from .comum import sem_acento

SECOES_OBRIGATORIAS = [
    "Objetivo", "Entrada", "Saida", "Fontes", "Passos", "Travas",
    "Prova", "Metrica", "Quando nao usar",
]
# Conteudo minimo por secao, em caracteres uteis depois de tirar espacos
# e marcadores de lista. As skills reais tem 33 ou mais por secao.
CONTEUDO_MINIMO_SECAO = 20
PASTA_PADRAO = Path(__file__).resolve().parent.parent / "skills"


def _indice(pasta):
    caminho = Path(pasta) / "indice.json"
    return json.loads(caminho.read_text(encoding="utf-8"))


def listar(pasta=None):
    return _indice(pasta or PASTA_PADRAO)["skills"]


def _secoes(texto):
    """Mapa titulo normalizado -> conteudo, cortando em cada titulo ##."""
    secoes = {}
    atual = None
    linhas = []
    for linha in texto.splitlines():
        titulo = re.match(r"^##\s+(.+?)\s*$", linha)
        if titulo:
            if atual is not None:
                secoes[atual] = "\n".join(linhas)
            atual = sem_acento(titulo.group(1)).strip()
            linhas = []
        elif atual is not None:
            linhas.append(linha)
    if atual is not None:
        secoes[atual] = "\n".join(linhas)
    return secoes


def validar_texto_skill(texto):
    if not isinstance(texto, str) or not texto.strip():
        return {
            "aprovado": False,
            "secoes_faltando": list(SECOES_OBRIGATORIAS),
            "secoes_sem_conteudo": [],
            "erros": ["skill malformada, esperado texto nao vazio"],
        }
    secoes = _secoes(texto)
    faltando = []
    sem_conteudo = []
    for secao in SECOES_OBRIGATORIAS:
        conteudo = secoes.get(sem_acento(secao))
        if conteudo is None:
            faltando.append(secao)
            continue
        util = re.sub(r"[\s\-*#>`]+", " ", conteudo).strip()
        if len(util) < CONTEUDO_MINIMO_SECAO:
            sem_conteudo.append(secao)
            faltando.append(secao)
    return {
        "aprovado": not faltando,
        "secoes_faltando": faltando,
        "secoes_sem_conteudo": sem_conteudo,
        "erros": (
            [f"secao sem conteudo minimo: {s}" for s in sem_conteudo]
            + [f"secao faltando: {s}" for s in faltando if s not in sem_conteudo]
        ),
    }


def carregar(nome, pasta=None):
    pasta = Path(pasta or PASTA_PADRAO)
    entrada = next((s for s in listar(pasta) if s["nome"] == nome), None)
    if entrada is None:
        raise ValueError(f"skill fora do indice: {nome}")
    camada = entrada.get("camada")
    if camada not in ("nucleo-universal", "adaptador-operacao"):
        raise ValueError(f"skill sem camada valida no indice: {nome}")
    texto = (pasta / entrada["caminho"]).read_text(encoding="utf-8")
    # Exatamente uma camada declarada, igual ao indice. Declarar as
    # duas camadas no arquivo nao passa.
    declaradas = [
        achado.group(1)
        for linha in texto.splitlines()
        for achado in [re.match(r"\s*Camada:\s*([a-z-]+)", linha)]
        if achado
    ]
    if declaradas != [camada]:
        raise ValueError(f"skill com camada divergente do indice: {nome}")
    validacao = validar_texto_skill(texto)
    if not validacao["aprovado"]:
        raise ValueError(
            f"skill incompleta, secoes faltando ou sem conteudo: "
            f"{validacao['secoes_faltando']}"
        )
    return {"nome": nome, "descricao": entrada["descricao"], "camada": camada, "conteudo": texto}
