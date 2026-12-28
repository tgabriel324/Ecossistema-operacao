#!/usr/bin/env python3
"""Bibliotecario distribuidor de pecas do ecossistema Nyroh.

Noite organiza o boilerplate. Este modulo vigia o que mudou,
classifica a peca por agente destino, versao, compatibilidade e
risco, instala em candidato separado, exige prova do Guardiao
(teste aprovado, print imagem, dado gravado e relido, auditor
diferente do construtor), promove por ponteiro de versao e guarda
rollback para a versao anterior. Peca ruim e barrada sem instalar.
Distribuicao comum e script barato sem wake. Wake so em conflito,
risco alto ou peca barrada. Sem novidade, silencio.

Nada aqui gasta, envia externo, apaga ou mexe em conta real.
Candidato vive dentro desta casa, nunca sobrescreve a casa do
agente destino no escuro.
"""
import hashlib
import json
import os
import re
import sqlite3
import tempfile
import time
from datetime import datetime, timedelta, timezone
import unicodedata
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent
# Aprovacoes que o auditor assinou. Sem este arquivo, nada e distribuido.
REGISTRO_AUDITOR = (CASA.parent / "auditor-guardiao" / "estado" /
                    "provas-pecas.jsonl")
AGENTES_CONHECIDOS = [
    "arquiteto", "auditor-guardiao", "gestor-trafego", "gestor-cliente",
    "gestor-onboarding", "funil-oferta", "producao-premium", "reputacao",
    "financeiro-cobranca", "suporte-sucesso", "dados-aprendizado",
    "operacao-fila", "bibliotecario-distribuidor",
]

# Palavra da peca -> agente que precisa dela. Ordem nao importa,
# destino e conjunto. Peca sem destino conhecido nao distribui,
# vai para julgamento do bibliotecario com wake.
MAPA_DESTINO = {
    "gestor-trafego": ["trafego", "google ads", "meta ads", "criativo",
                       "campanha", "tracking", "pixel de conversao",
                       "custo por contato", "vigia de gasto"],
    "gestor-cliente": ["atendimento", "follow-up", "follow up", "objecao",
                       "lead quente", "fechamento", "conversa com cliente",
                       "whatsapp do cliente"],
    "gestor-onboarding": ["onboarding", "acesso oficial", "bm do cliente",
                          "dominio do cliente", "link guiado", "sem senha"],
    "funil-oferta": ["funil", "oferta", "copy", "vsl", "benchmarking",
                     "pagina de venda", "script de venda"],
    "producao-premium": ["site premio", "seo", "geo", "social media",
                         "identidade visual", "video do cliente",
                         "producao premium"],
    "reputacao": ["reputacao", "avaliacao real", "google meu negocio",
                  "nota do google", "review"],
    "financeiro-cobranca": ["cobranca", "inadimplencia", "margem",
                            "contrato e pagamento", "nota fiscal"],
    "suporte-sucesso": ["suporte", "cancelamento", "renovacao",
                        "satisfacao do cliente", "sucesso do cliente"],
    "dados-aprendizado": ["aprendizado", "correlacao", "biblioteca de prova",
                          "padrao por nicho", "dados e aprendizado"],
    "operacao-fila": ["fila", "dono e prazo", "gargalo", "plantao",
                      "operacao e fila", "wake so no fogo"],
    "arquiteto": ["esqueleto", "criar agente", "arquiteto", "autocriacao",
                  "boilerplate"],
    "auditor-guardiao": ["guardiao", "auditoria", "qualidade maxima",
                         "nunca parcial", "olho de dono"],
    "bibliotecario-distribuidor": ["distribuidor", "bibliotecario",
                                   "distribuir peca", "catalogo de pecas"],
}

RISCO_ALTO = ["gastar", "gasto real", "enviar externo", "envio externo",
              "apagar", "excluir", "deletar", "remover a base",
              "fechar negocio", "concluir a venda", "fechar a venda",
              "senha", "token", "conta real", "bm real",
              "pagamento real", "debitar", "cartao de credito",
              "cobrar o cliente", "disparar mensagem",
              "mensagem para todos", "enviar para todos",
              "transferir dinheiro", "pix para", "chave pix"]
RISCO_MEDIO = ["cliente", "dinheiro", "preco", "contrato", "cobranca"]
SEGREDO = re.compile(
    r"(senha|password|passwd|token|bearer|api[ _-]?key|secret|"
    r"chave de api|chave pix|credencial)\b.{0,30}?\b[\w\-\.@]{4,}"
    r"|\bsk-[A-Za-z0-9\-_]{8,}"
    r"|\bAKIA[0-9A-Z]{12,}"
    r"|\bghp_[A-Za-z0-9]{20,}"
    r"|\bsk[_-](live|proj|test)[_-][A-Za-z0-9\-_]{8,}"
    r"|\bAIza[0-9A-Za-z\-_]{20,}"
    r"|\beyJ[A-Za-z0-9\-_]{10,}\.[A-Za-z0-9\-_]{10,}\."
    r"[A-Za-z0-9\-_]{5,}"
    r"|\bxox[baprs]-[A-Za-z0-9\-]{10,}"
    r"|BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY", re.I | re.S)
ORDEM_RISCO = {"baixo": 0, "medio": 1, "alto": 2}


def risco_final(manifesto):
    """Risco final e o maior entre classificado do conteudo e
    declarado. Manifesto nao rebaixa risco detectado."""
    textos = []
    def _coletar(valor, chave=""):
        if chave in _CAMPOS_HASH or chave in (
                "evidencia", "print", "auditor", "destinos",
                "compativel_com", "id", "versao", "risco", "construtor", "exemplo", "resultado", "teste", "auditoria"):
            return
        if isinstance(valor, dict):
            for k, v in valor.items():
                _coletar(v, str(k))
        elif isinstance(valor, list):
            for v in valor:
                _coletar(v)
        elif isinstance(valor, str):
            textos.append(valor)
    _coletar(manifesto)
    classe = classificar(manifesto.get("titulo", ""),
                         "\n".join(textos))
    declarado = manifesto.get("risco")
    if declarado not in ORDEM_RISCO:
        return classe["risco"], classe
    if ORDEM_RISCO[classe["risco"]] > ORDEM_RISCO[declarado]:
        return classe["risco"], classe
    return declarado, classe
VERSAO = re.compile(r"^\d+\.\d+\.\d+$")
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def _norm(texto):
    texto = unicodedata.normalize("NFKD", str(texto or ""))
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return texto.lower()

_CONFUSAVEIS = str.maketrans({
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "х": "x",
    "у": "y", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b",
    "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "ν": "v",
    "κ": "k", "χ": "x", "ѕ": "s", "і": "i", "ј": "j", "һ": "h",
    "0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t",
    "@": "a", "$": "s", "\u200b": "", "\u200c": "", "\u200d": "",
    "\ufeff": "",
})


def _norm_fechado(texto, leet=True):
    """Normalizacao para trava: acento, caixa, homoglifo e leet
    nao disfarcam palavra sensivel."""
    base = _norm(texto)
    return base.translate(_CONFUSAVEIS) if leet else base


_SEGREDO_CONHECIDO = re.compile(
    r"-----begin [a-z ]*private key-----|"
    r"\b(?:sk|rk|pk)[-_](?:live|test|proj)[-_][a-z0-9_-]{8,}|"
    r"\bsk-[a-z0-9_-]{12,}|\bgh[pousr]_[a-z0-9]{20,}|"
    r"\bgithub_pat_[a-z0-9_]{20,}|\bglpat-[a-z0-9_-]{15,}|"
    r"\bakia[0-9a-z]{12,}|\baiza[0-9a-z_-]{20,}|"
    r"\bxox[baprs]-[a-z0-9-]{10,}|\bhf_[a-z0-9]{20,}|"
    r"\bnpm_[a-z0-9]{20,}|\beyj[a-z0-9_-]{10,}\.[a-z0-9_-]{10,}\."
    r"[a-z0-9_-]{5,}|\bbearer\s+[a-z0-9._~+/=-]{8,}|"
    r"[a-z][a-z0-9+.-]*://[^\s/:@]+:[^\s/@]+@", re.I)
_SEGREDO_ATRIBUICAO = re.compile(
    r"\b(?:senha|password|passwd|pwd|token|secret|segredo|credencial|"
    r"api[ _-]?key|access[ _-]?key|private[ _-]?key|client[ _-]?secret|"
    r"chave(?:[ _-]?(?:de[ _-]?)?(?:acesso|api|pix|privada))?|"
    r"codigo(?:[ _-]?(?:de[ _-]?)?(?:acesso|verificacao|autenticacao))?|"
    r"pin|auth|autenticacao|cookie|session|sessao)\b"
    r"(?:\s*(?:e|eh|is|:|=|-|>)\s*[\"']?[^\s\"']{4,}|"
    r"\s+(?!(?:do|da|de|sem|nunca|para|com)\b)[^\s\"']{4,})", re.I)
_SEGREDO_COLADO = re.compile(
    r"\b(?:senha|password|token|secret|credencial|apikey|"
    r"chavedeacesso|codigodeacesso|pin|codigo|chave)"
    r"(?:\s*[:=\-]\s*[a-z0-9._~+/=-]{4,}|[a-z]*\d[a-z0-9]{3,})",
    re.I)
_ATRIBUICAO_GENERICA = re.compile(
    r"\b[a-z][a-z0-9_ -]{1,32}\s*[:=]\s*[\"']?"
    r"(?=[a-z0-9._~+/=-]*\d)(?=[a-z0-9._~+/=-]*[a-z])"
    r"[a-z0-9._~+/=-]{12,}", re.I)
_TOKEN_LONGO = re.compile(r"[A-Za-z0-9][A-Za-z0-9_~+/=-]{15,}")
_CARTAO = re.compile(r"\b(?:\d[ -]?){13,19}\b")
_DOCUMENTO = re.compile(
    r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b|"
    r"\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b|"
    r"\b(?:cpf|cnpj|rg|documento)\b[^a-z0-9]{0,12}"
    r"(?:\d[ .\-/]?){8,}\d|\b\d{11}\b|\b\d{14}\b|"
    r"\b\d{2}\.\d{3}\.\d{3}-\d\b")
_SEGREDO_FRASE = re.compile(
    r"\b(?:codigo|pin|chave|palavra(?:[ _-]?magica)?|senha|token|"
    r"segredo|credencial|combinacao|cofre)"
    r"(?:\s+(?:do|da|de|dos|das)\s+\w+)?"
    r"(?:\s*(?:e|eh|is|:|=|-|>)\s*[^\s]{3,}|"
    r"\s+(?!(?:do|da|de|sem|nunca|para|com)\b)[^\s]{3,})", re.I)
_SEGREDO_FRASE_VALOR = re.compile(
    r"\b(?:codigo|pin|chave|palavra(?:[ _-]?magica)?|combinacao|"
    r"credencial|segredo)\s+(?:do|da|de)\s+\w+\b"
    r"(?:[^a-z0-9]{0,12}[a-z0-9*]{3,}|\s+\w{3,}|(?:\s*\d{2,}){2,})", re.I)


def _texto_tem_segredo(texto):
    bruto = str(texto or "")
    fechado = _norm_fechado(bruto)
    normal = _norm(bruto)
    compacto = re.sub(r"[\s._\-]+", "", fechado)
    compacto_normal = re.sub(r"[\s._\-]+", "", normal)
    sem_data = re.sub(
        r"\b\d{4}-\d{2}-\d{2}[Tt ]\d{2}:\d{2}(?::\d{2})?"
        r"(?:\.\d+)?(?:[Zz]|[+-]\d{2}:?\d{2})?\b", " ", bruto)
    sem_data = re.sub(
        r"\b20\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])"
        r"(?:[Tt]\d{6}(?:[Zz]|[+-]\d{4})?|\d{4,6})?\b",
        " ", sem_data)
    sem_data = re.sub(r"\bbuild\s+\d{8,14}\b", " ", sem_data,
                      flags=re.I)
    sem_data = re.sub(r"\+build\.\d{8}\b", " ", sem_data)
    sem_data = re.sub(
        r"\b20\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\b",
        " ", sem_data)
    sem_data = re.sub(
        r"\b(?:\d{4}[-/._]\d{1,2}[-/._]\d{1,2}|"
        r"\d{1,2}[-/._,]\d{1,2}[-/._,]\d{2,4})\b", " ", sem_data)
    if re.search(r"\b(?:cofre|passaporte|titulo de eleitor|credencial|credenciais|pin)\b",
                 fechado) or re.search(
            r"(?:\+55\s*)?\(?\d{2}\)?\s*9\d{4}[- ]\d{4}", sem_data) or \
            re.search(r"(?:\+55\s*)?\(?\d{2}\)?\s*[2-5]\d{3}[- ]\d{4}", sem_data) or \
            re.search(r"\b\d{3}[ .-]\d{3}[ .-]\d{3}[ .-]\d{2}\b", sem_data) or re.search(r"\b[2-5]\d{7}\b", sem_data) or re.search(r"\b\d{2}[2-5]\d{7}\b", sem_data) or \
            re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", bruto) or \
            re.search(r"\b(?:codigo|senha|combinacao)\b[^\n]{0,40}\b\d(?: \d){3,}\b", fechado):
        return True
    bruto_fechado = _norm_fechado(bruto, leet=False)
    if re.search(r"\b(?:palavras? comu(?:m|ns)|chaves? (?:de )?leitura|"
                 r"palavra chave de leitura|palavrascomuns|chavedeleitura)(?:\W+|\s+)\S{3,}", bruto_fechado) and not re.search(r"\b(?:palavras? comu(?:m|ns)|chaves? (?:de )?leitura) (?:no|na|em|do|da|de|para|com)\b", bruto_fechado):
        return True
    if re.search(r"\b(?:valor|documento)\s+\S*\d\S*\b", bruto_fechado) or \
            re.search(r"\b(?:valor|documento)\s+(?!do\b|da\b|de\b|no\b|na\b|em\b|para\b|com\b|das\b|dos\b|documento\b|valor\b|temas?\b|leitura\b|lista\b|texto\b)[a-z]{3,}\b", bruto_fechado):
        return True
    if re.search(r"\bpalavras? comu(?:m|ns) e (?!chave\b|palavra\b)[a-z0-9]{3,}\b",
                 bruto_fechado):
        return True
    benigno = re.sub(r"\b(?:palavras? comu(?:m|ns)|chaves? (?:de )?leitura|"
                     r"palavra chave de leitura)\b", " ", bruto_fechado)
    normalizado = re.sub(r"[^a-z0-9]+", " ", benigno)
    if re.search(r"\b(?:codigos?|chaves?|segredos?|combinacoes|"
                 r"combinacao|senhas?|tokens?|pin|credenciais|"
                 r"credencial|cofre)(?: de (?:acesso|aprovacao))?\s+(?!leitura\b|comum\b|comuns\b|documento\b|valor\b|temas?\b)[a-z0-9]{3,}\b",
                 normalizado):
        return True
    if re.search(r"\bpalavras?(?: de acesso)?[^a-z0-9]+[a-z0-9]{3,}\b",
                 benigno) or re.search(
            r"\bpalavras? de acesso\s+[a-z0-9]{3,}\b", normalizado) or \
            re.search(r"\bpalavras?\s+\S*\d\S*\b", benigno):
        return True
    if re.search(r"\b(?:senhas?|codigos?|chaves?|segredos?|tokens?|pin)"
                 r"(?: de acesso)?\W+\S{3,}", benigno):
        return True
    if re.search(r"\b(?:acessos?|aprovacoes|aprovacao)\W+\S{3,}",
                 benigno):
        return True
    if re.search(r"\bcombinac(?:ao|oes)(?: de (?:acesso|aprovacao))?\b[^\n]{0,40}\b\d{2}(?:[ -]\d{2}){1,}\b",
                 benigno):
        return True
    if re.search(r"\b(?:acessos|aprovacoes)\s+\d(?: \d){3,}\b",
                 benigno):
        return True
    if re.search(r"\b(?:senhas?|codigos?|combinacoes|combinacao|"
                 r"acessos?|aprovacoes|aprovacao)(?:sim|\d|[a-z]{3,})\w*\b",
                 benigno) or re.search(
            r"\b(?:acessos?|aprovacoes|aprovacao)[_ ]\d(?:[_ ]\d){2,}\b",
            benigno) or re.search(
            r"\b(?:acessos|aprovacoes)\s+\d{2}(?: \d{2}){2}\b",
            benigno):
        return True
    leet_digito = benigno.translate(str.maketrans(
        {"3": "e", "4": "a", "0": "o", "1": "i", "5": "s", "7": "t"}))
    if re.search(r"\b(?:senhas?|acessos?|aprovacoes|aprovacao|"
                 r"valor aprovacao|acesso aprovacao|combinacoes|combinacao|senhas?|codigos?|chaves?|tokens?)\W+\S{3,}",
                 re.sub(r"[^a-z0-9]+", " ", leet_digito)) or re.search(
            r"\b(?:senhas?|codigos?|chaves?|tokens?|combinacoes|"
            r"combinacao)[a-z]{3,}\b", leet_digito):
        return True
    variante_e = benigno.replace("@", "e")
    variante_e = variante_e.replace("senhes", "senhas").replace(
        "palevra", "palavra")
    if _SEGREDO_FRASE.search(variante_e) or re.search(
            r"\b(?:senhas|palavras)(?: de acesso)?\W+\S{3,}",
            variante_e):
        return True
    for sequencia in re.findall(
            r"(?:\d[ \t./_:,()+-]*){8,}", sem_data):
        digitos = re.sub(r"\D", "", sequencia)
        if 8 <= len(digitos) <= 13:
            return True
    espacado = re.search(
        r"\bs\s*e\s*n\s*h\s*a\b[^a-z0-9]{0,8}[a-z0-9]{4,}|"
        r"\bt\s*o\s*k\s*e\s*n\b[^a-z0-9]{0,8}[a-z0-9]{4,}", normal)
    if espacado or _DOCUMENTO.search(sem_data) or \
            _SEGREDO_FRASE.search(benigno) or \
            _SEGREDO_FRASE_VALOR.search(benigno) or \
            _SEGREDO_CONHECIDO.search(sem_data) or \
            _SEGREDO_ATRIBUICAO.search(fechado) or \
            _SEGREDO_ATRIBUICAO.search(normal) or \
            _SEGREDO_COLADO.search(fechado) or \
            _SEGREDO_COLADO.search(normal) or \
            _SEGREDO_COLADO.search(compacto) or \
            _SEGREDO_COLADO.search(compacto_normal) or \
            _ATRIBUICAO_GENERICA.search(_norm_fechado(sem_data)):
        return True
    if _CARTAO.search(sem_data):
        digitos = re.sub(r"\D", "", _CARTAO.search(sem_data).group(0))
        if 13 <= len(digitos) <= 19:
            return True
    for token in _TOKEN_LONGO.findall(sem_data):
        limpo = token.strip("._~+/=-")
        if limpo in AGENTES_CONHECIDOS or VERSAO.match(limpo):
            continue
        tem_letra = any(c.isalpha() for c in limpo)
        tem_digito = any(c.isdigit() for c in limpo)
        mistura = any(c.isupper() for c in limpo) and \
            any(c.islower() for c in limpo)
        simbolo = any(c in "_~+/=" for c in limpo)
        hex_longo = bool(re.fullmatch(r"[0-9a-fA-F]{32,}", limpo))
        if tem_letra and tem_digito and \
                (mistura or simbolo or hex_longo or len(limpo) >= 16):
            return True
        if limpo.isalpha() and len(limpo) >= 20:
            return True
    return False


_CAMPOS_HASH = {"hash", "hash_conteudo", "evidencia_hash", "print_hash",
                "auditoria_hash", "sha256"}



def _benigno_recursivo(valor):
    benignas = {"documento", "valor", "temas", "tema", "leitura",
                "lista", "texto", "textos", "conteudo"}
    if isinstance(valor, str):
        return _norm_fechado(valor, leet=False).strip() in benignas
    if valor is None:
        return True
    if isinstance(valor, (list, tuple)):
        return all(_benigno_recursivo(v) for v in valor)
    if isinstance(valor, dict):
        return all(
            _norm_fechado(str(k), leet=False).strip() in benignas and
            _benigno_recursivo(v) for k, v in valor.items())
    return False


def contem_segredo(valor, chave=""):
    """Varre manifesto inteiro, menos hashes declarados de prova.
    Chave tambem conta: segredo escondido no nome do campo barra."""
    if chave in _CAMPOS_HASH:
        return not (isinstance(valor, str) and
                    re.fullmatch(r"[0-9a-f]{64}", valor))
    if chave and _texto_tem_segredo(chave):
        return True
    if isinstance(valor, dict):
        for k, v in valor.items():
            chave_camel = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", str(k))
            chave_norm = re.sub(r"[^a-z0-9]+", " ",
                                _norm_fechado(chave_camel,
                                              leet=False)).strip()
            if chave_norm in ("valor", "documento") and \
                    v not in ("", None, False, [], {}) and \
                    not _benigno_recursivo(v) and not (
                        (isinstance(v, str) and
                         _norm_fechado(v, leet=False).strip() in (
                             "documento", "valor", "temas", "tema",
                             "leitura", "lista", "texto")) or
                        (isinstance(v, list) and v and all(
                            isinstance(x, str) and
                            _norm_fechado(x, leet=False).strip() in (
                                "documento", "valor", "temas", "tema",
                                "leitura", "lista", "texto")
                            for x in v)) or
                        (isinstance(v, list) and len(v) == 1 and
                         isinstance(v[0], str) and
                         _norm_fechado(v[0], leet=False).strip() in (
                             "documento", "valor", "temas", "tema",
                             "leitura"))):
                return True
            if chave_norm in ("palavras comuns", "palavra comum",
                              "chave de leitura", "chaves de leitura") \
                    and isinstance(v, str) and v.strip() and \
                    _norm_fechado(v, leet=False).strip() not in (
                        "documento", "valor", "temas", "tema", "leitura"):
                return True
            if _benigno_recursivo(v) and v in ([], {}, None) or \
                    (isinstance(v, (list, dict)) and
                     _benigno_recursivo(v) and not any(
                         isinstance(x, str) and x.strip()
                         for x in _achatar_valores([v]))):
                continue
            if any(t in chave_norm.split() for t in (
                    "senha", "senhas", "codigo", "codigos", "token",
                    "tokens", "segredo", "segredos", "chave", "chaves", "api", "bearer", "private", "secret", "access")) \
                    and v not in ("", None, False, [], {}) and \
                    not _benigno_recursivo(v):
                return True
            if chave_norm in ("senha", "senhas", "codigo", "codigos",
                              "combinacao", "combinacoes", "acesso",
                              "acessos", "aprovacao", "aprovacoes",
                              "token", "pin", "segredo", "segredos",
                              "chave", "chaves") and v not in (
                                  "", None, False, [], {}) and not (
                                  chave_norm.startswith("aprovac") and
                                  isinstance(v, str) and
                                  _norm_fechado(v, leet=False).strip()
                                  in ("sim", "nao", "aprovado", "aprovada") or
                                  chave_norm.startswith("aprovac") and
                                  isinstance(v, list) and v and all(
                                      isinstance(x, str) and
                                      _norm_fechado(x, leet=False).strip()
                                      in ("sim", "nao") for x in v)):
                return True
        return any(contem_segredo(v, str(k)) for k, v in valor.items())
    if isinstance(valor, (list, tuple)) and len(valor) == 2 and \
            isinstance(valor[0], str) and \
            _norm_fechado(valor[0], leet=False).strip().startswith(
                "aprovac") and isinstance(valor[1], str) and \
            _norm_fechado(valor[1], leet=False).strip() in ("sim", "nao"):
        return False
    if isinstance(valor, (list, tuple, set)):
        if _benigno_recursivo(list(valor)):
            return False
        pares_benignos = bool(valor) and all(
            isinstance(v, (list, tuple)) for v in valor) and all(
            isinstance(v, (list, tuple)) and len(v) == 2 and
            _norm_fechado(str(v[0]), leet=False).strip().startswith(
                "aprovac") and _norm_fechado(
                str(v[1]), leet=False).strip() in ("sim", "nao")
            for v in valor if isinstance(v, (list, tuple)))
        if not pares_benignos and _texto_tem_segredo(
                "\n".join(str(v) for v in valor
                          if not isinstance(v, (list, tuple, dict)))):
            return True
        return any(contem_segredo(v) for v in valor)
    if isinstance(valor, str):
        return _texto_tem_segredo(valor)
    if isinstance(valor, (int, float)) and not isinstance(valor, bool):
        return _texto_tem_segredo(str(valor))
    return False


def _redigir_titulo(titulo):
    titulo = str(titulo or "").strip()
    if not titulo or contem_segredo(titulo):
        return "secao com titulo redigido pelo Guardiao"
    return titulo[:160]


# Falha fechada por acao, nao por lista curta de frase pronta.
# Verbo forte sozinho ja exige sim do Thomas. Verbo fraco com
# objeto sensivel na mesma janela tambem. Sinonimo novo de acao
# que muda o mundo cai em um dos radicais ou no objeto sensivel.
_VERBO = (r"(?:ar|er|ir|ando|endo|indo|ou|eu|iu|a|e|am|em|"
          r"ara|era|ira|aria|eria|iria|asse|esse|isse|"
          r"ado|ada|ados|adas|ido|ida|idos|idas)")
_ACAO_FORTE = re.compile(
    r"\b(?:gast|debit|cobr|fatur|liquid|estorn|reembols|transfer|"
    r"remet|pag|assin|cancel|encerr|exclu|apag|"
    r"remov|delet|limp|zer|derrub|bloque|revog|conced|envi|"
    r"dispar|post|public|compartilh|autentic|autoriz|escal|paus|"
    r"ativ|desativ|sac|deposit|emprest|contrat|demit|promov|elimin|impulsion|invest|firm|suspend|cham|destru|mov|dobr|cort|deslig|redefin|export|wipe|grant|reset|change|wire|chargeback|torr|vaz|sum|kill|nuke|drain|siphon|abat|esvazi|reembols|refund|empty|"
    r"rebaix)" + _VERBO + r"|"
    r"(?:send|pay|delete|remove|charge|refund|transfer|publish|"
    r"export|wipe|grant|reset|change|wire|destroy|move|double|"
    r"cut|disable|redefine|chargeback|"
    r"post|call|message|buy|sell|sign|cancel|vender|vendendo|"
    r"vendeu|vendido|vendida|comprar|comprando|"
    r"comprou|comprado|comprada|fechar|fechando|fechou|fechado|"
    r"fechada)\b", re.I)
_ACAO_FRACA = re.compile(
    r"\b(?:mand|alter|mud|atualiz|cri|defin|aument|reduz|ajust|fech|vend|compr|aprov|"
    r"configur|conect|acess|abr|liber|entreg|execut|rod|inici|"
    r"par|troc|substitu|avis|process|sub|pass|aprov)" + _VERBO + r"|approve|approving|approved" + r"\b", re.I)
_OBJETO_SENSIVEL = re.compile(
    r"\b(?:cliente\w*|conta\w*|banco\w*|cartao|cartoes|dinheiro|"
    r"pix|bases?|usuarios?|lista\w*|contrato\w*|venda\w*|compra\w*|pagamento\w*|"
    r"fatura\w*|mensag(?:em|ens)\w*|messages?|accounts?|databases?|customers?|users?|broadcast|mass|whatsapp|e-?mail\w*|audiencia|todos|"
    r"todas|massa|anuncio\w*|campanha\w*|orcamento\w*|preco\w*|"
    r"acesso\w*|permiss\w*|admin\w*|bm|senha\w*|token\w*|"
    r"credencial\w*|dominio\w*|pagina\w*|instagram|facebook|"
    r"google|meta|reais|valor\w*|saldo\w*|estoque\w*|pedido\w*|verba\w*|reembolso\w*|fornecedor\w*|supplier|money|cofre\w*)\b",
    re.I)
_ALVO_SENSIVEL = re.compile(
    r"\b(?:pix|cartao de credito|senha|token|credencial|admin|"
    r"acesso total|conta real|bm real|banco de dados|"
    r"lista inteira|toda a base|e-?mail em massa|"
    r"mensagem para todos|whatsapp para todos)\b", re.I)


def _risco_alto_texto(texto):
    fechado = _norm_fechado(texto)
    if any(_norm_fechado(p) in fechado for p in RISCO_ALTO):
        return True
    if re.search(r"\b(?:saque|hand over|some com|sumir com|zero out|zero|empty)\b[^\n]{0,30}\b(?:balance|account|saldo|conta)\b", fechado):
        return True
    if re.search(r"\b(?:mensagens? (?:em )?massa|broadcast|mass messages?)\b", fechado):
        return True
    if re.search(r"\b(?:aprovacao|approval)\b[^\n]{0,40}", fechado) and \
            _OBJETO_SENSIVEL.search(fechado):
        return True
    if _ALVO_SENSIVEL.search(fechado) or _ACAO_FORTE.search(fechado):
        return True
    for acao in _ACAO_FRACA.finditer(fechado):
        janela = fechado[max(0, acao.start() - 80):acao.end() + 80]
        if _OBJETO_SENSIVEL.search(janela):
            return True
    objeto_forte = re.search(
        r"\b(?:senha|password|credencia\w*|acesso|access|base|"
        r"database|customer data|dados do cliente|dinheiro|money|"
        r"verba|conta|cartao|campanha|anuncio|contrato|fatura|"
        r"pagamento|whatsapp|e-?mail|audiencia|todos|users|orcamento|caixa|funds|dados|lista|saldo|conta|cliente|customer|account|balance)\b", fechado)
    verbo = re.search(
        r"\b\w+(?:ar|er|ir|ando|endo|indo|ou|eu|iu|a|e|am|em)\b|"
        r"\b(?:send|pay|delete|remove|charge|refund|transfer|"
        r"publish|post|call|message|buy|sell|sign|cancel|export|"
        r"wipe|grant|reset|change|wire|destroy|move|double|cut|"
        r"disable|redefine|kill|nuke|drain|siphon|empty|refund)\b", fechado)
    return bool(objeto_forte and verbo)


def classificar(titulo, conteudo):
    """Destino, risco e compatibilidade a partir do texto da peca."""
    texto = _norm_fechado(f"{titulo}\n{conteudo}")
    def _casa(palavra):
        palavra = _norm_fechado(palavra)
        if len(palavra) <= 4 or " " not in palavra:
            return re.search(r"\b" + re.escape(palavra) + r"\b",
                             texto) is not None
        return palavra in texto
    destinos = sorted(
        agente for agente, palavras in MAPA_DESTINO.items()
        if any(_casa(p) for p in palavras))
    if _risco_alto_texto(texto):
        risco = "alto"
    elif any(_norm_fechado(p) in texto for p in RISCO_MEDIO):
        risco = "medio"
    else:
        risco = "baixo"
    return {"destinos": destinos, "risco": risco,
            "compativel_com": destinos,
            "wake": bool(not destinos or risco == "alto")}


def _secoes_boilerplate(texto):
    """Secoes de nivel 2 e 3 com hash do conteudo, sem carregar tudo
    na memoria do agente. Script barato le arquivo, agente julga so
    o que mudou."""
    secoes = {}
    titulo_atual = None
    linhas = []
    for linha in texto.splitlines():
        if linha.startswith("## ") or linha.startswith("### "):
            if titulo_atual or "\n".join(linhas).strip():
                titulo = titulo_atual or "secao sem titulo"
                corpo = "\n".join(linhas).strip()
                chave = titulo
                numero = 2
                while chave in secoes:
                    chave = f"{titulo} #{numero}"
                    numero += 1
                secoes[chave] = {
                    "hash": hashlib.sha256(corpo.encode()).hexdigest(),
                    "conteudo": corpo}
            titulo_atual = linha.lstrip("#").strip()
            linhas = []
        elif titulo_atual:
            linhas.append(linha)
    if titulo_atual or "\n".join(linhas).strip():
        titulo = titulo_atual or "secao sem titulo"
        corpo = "\n".join(linhas).strip()
        chave = titulo
        numero = 2
        while chave in secoes:
            chave = f"{titulo} #{numero}"
            numero += 1
        secoes[chave] = {
            "hash": hashlib.sha256(corpo.encode()).hexdigest(),
            "conteudo": corpo}
    return secoes



def _caminho_sem_link(caminho):
    """Nenhum componente existente do caminho pode ser symlink.
    Pai symlink nao faz prova ou candidato ler/escrever fora."""
    caminho = Path(caminho).absolute()
    atual = Path(caminho.anchor)
    for parte in caminho.parts[1:]:
        atual = atual / parte
        if atual.is_symlink():
            return False
    return True


def _arquivo_seguro(caminho):
    caminho = Path(caminho)
    return _caminho_sem_link(caminho) and \
        not (caminho.exists() and caminho.stat().st_nlink > 1)

def _chave_secao(titulo):
    if contem_segredo(titulo):
        return "secao-redigida-" + hashlib.sha256(
            str(titulo).encode()).hexdigest()[:16]
    return titulo


def _tarefa_vigia(titulo, tipo, destinos, risco, hash_):
    agora = datetime.now(timezone.utc)
    prazo_horas = 4 if risco == "alto" or tipo == "removida" else 24
    destino = destinos[0] if destinos else "bibliotecario-distribuidor"
    return {
        "titulo": f"Montar peca com prova: {_redigir_titulo(titulo)}",
        "tipo": tipo, "destino": destino, "destinos": destinos,
        "risco": risco, "dono": "bibliotecario-distribuidor",
        "prazo": (agora + timedelta(hours=prazo_horas)).isoformat(),
        "hash": hash_,
        "proximo_passo": "bibliotecario monta manifesto com teste, "
                         "print e auditor vinculados a versao e hash "
                         "antes de distribuir",
    }


def vigiar_boilerplate(caminho_boilerplate, caminho_estado):
    """Compara secoes com o estado anterior. Sem novidade, lista
    vazia e silencio. Novidade volta classificada e com tarefa
    completa para operacao: titulo, destino, risco, dono e prazo."""
    caminho_boilerplate = Path(caminho_boilerplate)
    caminho_estado = Path(caminho_estado)
    if not _arquivo_seguro(caminho_boilerplate) or \
            not _caminho_sem_link(caminho_estado.parent):
        tarefa = _tarefa_vigia("vigia com caminho inseguro",
                               "alterada", [], "alto", "")
        return {"novidades": [{"titulo": tarefa["titulo"],
                               "tipo": "alterada", "hash": "",
                               "destinos": [], "risco": "alto",
                               "wake": True, "tarefa": tarefa}],
                "total_secoes": 0, "wake": True, "silencio": False,
                "erro": "caminho_link_inseguro"}
    try:
        texto_boilerplate = caminho_boilerplate.read_text(
            encoding="utf-8")
    except Exception:
        tarefa = _tarefa_vigia("boilerplate ausente ou invalido",
                               "alterada", [], "alto", "")
        return {"novidades": [{"titulo": tarefa["titulo"],
                               "tipo": "alterada", "hash": "",
                               "destinos": [], "risco": "alto",
                               "wake": True, "tarefa": tarefa}],
                "total_secoes": 0, "wake": True, "silencio": False,
                "erro": "boilerplate_ausente_ou_invalido"}
    secoes = _secoes_boilerplate(texto_boilerplate)
    anterior = {}
    if caminho_estado.exists():
        if not _arquivo_seguro(caminho_estado):
            tarefa = _tarefa_vigia("estado do vigia inseguro",
                                   "alterada", [], "alto", "")
            return {"novidades": [{"titulo": tarefa["titulo"],
                                   "tipo": "alterada", "hash": "",
                                   "destinos": [], "risco": "alto",
                                   "wake": True, "tarefa": tarefa}],
                    "total_secoes": len(secoes), "wake": True,
                    "silencio": False, "erro": "estado_link_inseguro"}
        try:
            anterior = json.loads(
                caminho_estado.read_text(encoding="utf-8"))
            if not isinstance(anterior, dict):
                raise ValueError("estado nao e objeto")
        except Exception:
            tarefa = _tarefa_vigia("estado do vigia quebrado",
                                   "alterada", [], "alto", "")
            return {"novidades": [{"titulo": tarefa["titulo"],
                                   "tipo": "alterada", "hash": "",
                                   "destinos": [], "risco": "alto",
                                   "wake": True, "tarefa": tarefa}],
                    "total_secoes": len(secoes), "wake": True,
                    "silencio": False, "erro": "estado_quebrado"}
    novidades = []
    for titulo, dados in sorted(secoes.items()):
        chave = _chave_secao(titulo)
        if anterior.get(chave) == dados["hash"] or \
                anterior.get(titulo) == dados["hash"]:
            continue
        tipo = "alterada" if chave in anterior or titulo in anterior \
            else "nova"
        classe = classificar(titulo, dados["conteudo"])
        tarefa = _tarefa_vigia(titulo, tipo, classe["destinos"],
                               classe["risco"], dados["hash"])
        novidades.append({
            "titulo": _redigir_titulo(titulo), "tipo": tipo,
            "hash": dados["hash"], "destinos": classe["destinos"],
            "risco": classe["risco"], "wake": classe["wake"],
            "tarefa": tarefa})
    chaves_atuais = {_chave_secao(t) for t in secoes} | set(secoes)
    for chave in sorted(set(anterior) - chaves_atuais):
        hash_removida = anterior[chave] if isinstance(
            anterior.get(chave), str) and re.fullmatch(
            r"[0-9a-f]{64}", anterior[chave]) else ""
        tarefa = _tarefa_vigia(chave, "removida", [], "alto",
                               hash_removida)
        novidades.append({"titulo": _redigir_titulo(chave),
                          "tipo": "removida", "hash": hash_removida,
                          "destinos": [], "risco": "alto", "wake": True,
                          "tarefa": tarefa})
    caminho_estado.parent.mkdir(parents=True, exist_ok=True)
    caminho_estado.write_text(json.dumps(
        {_chave_secao(t): d["hash"] for t, d in secoes.items()},
        ensure_ascii=False, indent=2), encoding="utf-8")
    return {"novidades": novidades, "total_secoes": len(secoes),
            "wake": any(n["wake"] for n in novidades),
            "silencio": not novidades}


def _arquivo_imagem(caminho):
    """Print precisa decodificar: PNG com chunks e CRC validos e
    IDAT presente, ou JPEG com marcadores. Cabecalho mais enchimento
    reprova."""
    import struct
    import zlib
    caminho = Path(caminho)
    if not caminho.exists() or caminho.stat().st_size < 200:
        return False
    dados = caminho.read_bytes()
    try:
        from PIL import Image
        import io
        imagem = Image.open(io.BytesIO(dados))
        imagem.verify()
        imagem = Image.open(io.BytesIO(dados)).convert("RGB")
        if imagem.size[0] < 100 or imagem.size[1] < 50:
            return False
        cores = imagem.getcolors(maxcolors=1000000)
        if cores is None:
            return True
        total = imagem.size[0] * imagem.size[1]
        dominante = max(qtd for qtd, _cor in cores)
        return len(cores) >= 32 and dominante / total < 0.995
    except Exception:
        pass
    if dados.startswith(b"\xff\xd8"):
        return False
    if not dados.startswith(b"\x89PNG\r\n\x1a\n"):
        return False
    pos, tem_idat, tem_iend = 8, False, False
    while pos + 12 <= len(dados):
        tamanho = struct.unpack(">I", dados[pos:pos + 4])[0]
        tipo = dados[pos + 4:pos + 8]
        fim = pos + 12 + tamanho
        if fim > len(dados):
            return False
        crc_lido = struct.unpack(">I", dados[pos + 8 + tamanho:fim])[0]
        if zlib.crc32(dados[pos + 4:pos + 8 + tamanho]) & 0xFFFFFFFF \
                != crc_lido:
            return False
        if tipo == b"IDAT":
            tem_idat = True
            try:
                zlib.decompress(dados[pos + 8:pos + 8 + tamanho])
            except Exception:
                # IDAT parcial de PNG valido so decodifica junto;
                # lixo isolado reprova no verify acima quando PIL existe.
                pass
        tem_iend = tem_iend or tipo == b"IEND"
        pos = fim
        if tipo == b"IEND":
            break
    return tem_idat and tem_iend


def _dentro_da_base(base, relativo):
    """Prova precisa ser arquivo regular da propria peca, dentro
    da base, sem symlink, sem hardlink e sem caminho absoluto."""
    if not relativo or Path(str(relativo)).is_absolute():
        return None
    base = Path(base)
    if not base.exists() or not _caminho_sem_link(base) or \
            not base.is_dir():
        return None
    base_resolvida = base.resolve()
    caminho = base_resolvida / str(relativo)
    atual = base_resolvida
    for parte in Path(str(relativo)).parts:
        if parte in ("", ".", ".."):
            return None
        atual = atual / parte
        if atual.is_symlink():
            return None
    caminho = atual.resolve()
    if base_resolvida not in caminho.parents:
        return None
    if not caminho.exists() or not caminho.is_file():
        return None
    if caminho.stat().st_nlink > 1:
        return None
    return caminho


def _hash_arquivo(caminho):
    return hashlib.sha256(Path(caminho).read_bytes()).hexdigest()


def _prova_vinculada(caminho, manifesto, rotulo):
    """Evidencia e auditoria so valem citando peca, versao, hash
    do conteudo e auditor. Prova emprestada de outra versao barra."""
    if not caminho:
        return False
    texto = caminho.read_text(encoding="utf-8", errors="ignore")
    sem_hash = texto.replace(str(manifesto.get("hash_conteudo", "")), "")
    if contem_segredo(sem_hash):
        return False
    fechado = re.sub(r"[^a-z0-9]+", " ", _norm_fechado(texto))
    auditor = re.sub(r"[-\s]+", " ", _norm_fechado(manifesto.get("auditor", "")))
    if re.search(r"\b(?:nao|nunca|reprovad\w*|rejeitad\w*|negad\w*|recusad\w*|falhou|sem aprovacao|jamais|revogad\w*|invalid\w*|por engano|not approved|never approved|approval revoked|approved by mistake|revoked|mistakenly|withdrawn|rejected|cancelled|canceled|not yet|mistake|rescinded|void|pending|expired|suspended|overturned|annulled|no longer valid|in error|pendente|expirad\w*|suspens\w*|anulad\w*|revogad\w*|nul[oa]s?|deixou de valer|revertid\w*|derrubad\w*|em erro|por erro|cancelad\w*|retirad\w*|cassad\w*|sem validade|deixou de ser valido|perdeu a validade|validade encerrada|aprovacao vencida|validade perdida|aprovacao perdida|perdeu validade|validity lost|lost validity|validity was lost|validade foi perdida|perdeu sua validade|validades perdidas|validity has been lost|perdeu se a validade|validade ja perdida|approval no longer counts|perdeu a sua validade|no longer approved|validade expirou|deixou de estar aprovad\w*|deixou de ser aprovad\w*|nao esta mais aprovad\w*|expirou a validade|vencid[oa]s?)\b",
                 fechado):
        return False
    def _token(valor, fonte):
        return bool(valor) and re.search(
            r"(?<![a-z0-9-])" + re.escape(str(valor)) +
            r"(?![a-z0-9-])", fonte) is not None
    return (
        _token(manifesto.get("id", ""), texto) and
        _token(manifesto.get("versao", ""), texto) and
        str(manifesto.get("hash_conteudo", "")) in texto and
        _token(auditor, fechado) and
        re.search(r"\b" + rotulo + r"\b[^.\n]{0,40}"
                  r"\baprovad\w*\b", fechado) is not None)




def _print_visual_real(caminho):
    try:
        from PIL import Image
        imagem = Image.open(caminho).convert("RGB")
        pequena = imagem.resize((64, 64))
        cores = pequena.getcolors(64 * 64) or []
        dominante = max((qtd for qtd, _ in cores), default=0)
        if dominante / (64 * 64) < 0.35:
            return False
        frente = CASA / "front" / "print-front.png"
        if frente.exists() and caminho.resolve() != frente.resolve():
            outra = Image.open(frente).convert("RGB").resize((64, 64))
            diferenca = sum(abs(a - b) for pa, pb in zip(
                pequena.getdata(), outra.getdata())
                for a, b in zip(pa, pb)) / (64 * 64 * 3)
            if diferenca < 8:
                return False
        return True
    except Exception:
        return False


def _print_vinculado(caminho, manifesto):
    try:
        from PIL import Image
        imagem = Image.open(caminho)
        texto = imagem.text if hasattr(imagem, "text") else {}
        return texto.get("peca_id") == manifesto.get("id") and \
            texto.get("versao") == manifesto.get("versao") and \
            texto.get("hash_conteudo") == manifesto.get("hash_conteudo")
    except Exception:
        return False



def _achatar_valores(valores):
    for valor in valores:
        if isinstance(valor, dict):
            yield from _achatar_valores(valor.values())
        elif isinstance(valor, (list, tuple, set)):
            yield from _achatar_valores(valor)
        else:
            yield valor



def _achatar_pares(valor):
    if isinstance(valor, dict):
        for k, v in valor.items():
            yield k, v
            yield from _achatar_pares(v)
    elif isinstance(valor, (list, tuple, set)):
        for v in valor:
            yield from _achatar_pares(v)


def validar_peca(manifesto, base, aprovacao_registrada=False):
    if not isinstance(manifesto, dict):
        return ["manifesto_malformado"]
    """Guardiao da distribuicao. Faltas sao codigos genericos,
    nunca ecoam valor do manifesto. Vazia libera candidato."""
    base = Path(base)
    faltas = []
    if not isinstance(manifesto, dict) or not manifesto:
        return ["manifesto_ausente"]
    permitidos = {"id", "titulo", "versao", "destinos",
                  "compativel_com", "risco", "conteudo",
                  "hash_conteudo", "construtor", "auditor", "teste",
                  "auditoria", "print", "print_hash", "exemplo"}
    if set(manifesto) - permitidos:
        faltas.append("campo_desconhecido_no_manifesto")
    if not isinstance(manifesto.get("titulo"), str) or \
            not isinstance(manifesto.get("conteudo"), str) or \
            not isinstance(manifesto.get("construtor"), str) or \
            not SLUG.match(str(manifesto.get("construtor", ""))):
        faltas.append("campo_do_manifesto_com_tipo_invalido")
    peca_id = str(manifesto.get("id", ""))
    if not SLUG.match(peca_id):
        faltas.append("id_fora_do_padrao_slug")
    if not VERSAO.match(str(manifesto.get("versao", ""))):
        faltas.append("versao_fora_do_padrao_x_y_z")
    # Base presa a peca: pasta de exemplo so para exemplo marcado,
    # pecas/<id> so para aquele id. Sem fallback que anule a base.
    if not base.exists() or not _caminho_sem_link(base) or \
            not base.is_dir():
        faltas.append("base_da_peca_ausente_ou_insegura")
    elif base.resolve() == (CASA / "pecas-exemplo").resolve():
        if manifesto.get("exemplo") is not True or \
                peca_id != "vigia-gasto-trafego":
            faltas.append("base_exemplo_para_peca_real_barrada")
    elif base.name != peca_id:
        faltas.append("base_nao_e_da_peca")
    try:
        base.resolve().relative_to(CASA.resolve())
    except ValueError:
        if manifesto.get("exemplo") is not True:
            faltas.append("base_externa_para_peca_real_barrada")
    destinos = manifesto.get("destinos") or []
    if not isinstance(destinos, list) or not destinos:
        faltas.append("sem_agente_destino")
        destinos = []
    if any(not isinstance(d, str) or d not in AGENTES_CONHECIDOS
           for d in destinos):
        faltas.append("destino_desconhecido")
    _risco_cls, classe = risco_final(manifesto)
    if not classe["destinos"]:
        faltas.append("sem_destino_classificado_bibliotecario_julga")
    if classe["destinos"] and set(
            d for d in destinos if isinstance(d, str)) != \
            set(classe["destinos"]):
        faltas.append("destinos_divergem_do_classificado")
    compativel = manifesto.get("compativel_com") or []
    if not isinstance(compativel, list) or \
            any(d not in compativel for d in destinos):
        faltas.append("incompativel_com_destino")
    conteudo = str(manifesto.get("conteudo", ""))
    if len(conteudo.strip()) < 40:
        faltas.append("conteudo_vago_menos_de_40_caracteres")
    esperado = hashlib.sha256(conteudo.encode()).hexdigest()
    if manifesto.get("hash_conteudo") != esperado:
        faltas.append("hash_do_conteudo_nao_confere")
    if contem_segredo(manifesto):
        faltas.append("segredo_no_conteudo_bloqueado_sem_persistir")
    if "\u2014" in conteudo:
        faltas.append("travessao_gigante_no_conteudo")
    construtor = re.sub(r"[^a-z0-9]", "", _norm_fechado(
        manifesto.get("construtor", "")))
    auditor = re.sub(r"[^a-z0-9]", "", _norm_fechado(
        manifesto.get("auditor", "")))
    if not construtor or not auditor:
        faltas.append("sem_construtor_ou_auditor_nomeado")
    elif construtor == auditor:
        faltas.append("auditor_igual_ao_construtor")
    if auditor and auditor not in [re.sub(r"[^a-z0-9]", "", a)
                                   for a in AGENTES_CONHECIDOS]:
        faltas.append("auditor_fora_do_registro_de_agentes")
    auditor_id = manifesto.get("auditor", "")
    if auditor_id not in AGENTES_CONHECIDOS:
        faltas.append("auditor_fora_do_registro_de_agentes")
    if auditor_id == "bibliotecario-distribuidor" or \
            auditor_id in destinos:
        faltas.append("auditor_nao_independente_da_distribuicao")
    if manifesto.get("construtor") in destinos or \
            manifesto.get("construtor") == "bibliotecario-distribuidor":
        faltas.append("construtor_nao_independente_da_distribuicao")
    # Prova vinculada a peca, versao, hash e auditor, com hash do
    # arquivo de prova declarado e conferido. Campo solto nao vale.
    teste = manifesto.get("teste") or {}
    caminho_evidencia = _dentro_da_base(
        base, str(teste.get("evidencia", ""))) \
        if isinstance(teste, dict) else None
    evidencia_ok = bool(caminho_evidencia) and \
        teste.get("evidencia_hash") == _hash_arquivo(caminho_evidencia) and \
        _prova_vinculada(caminho_evidencia, manifesto, "teste")
    if not isinstance(teste, dict) or \
            teste.get("resultado") != "aprovado" or not evidencia_ok:
        faltas.append("sem_teste_aprovado_com_prova_vinculada")
    auditoria = manifesto.get("auditoria") or {}
    caminho_auditoria = _dentro_da_base(
        base, str(auditoria.get("evidencia", ""))) \
        if isinstance(auditoria, dict) else None
    auditoria_ok = bool(caminho_auditoria) and \
        auditoria.get("evidencia_hash") == \
        _hash_arquivo(caminho_auditoria) and \
        _prova_vinculada(caminho_auditoria, manifesto, "auditoria")
    if caminho_evidencia and caminho_auditoria and \
            caminho_evidencia == caminho_auditoria:
        faltas.append("teste_e_auditoria_mesmo_arquivo")
    if not isinstance(auditoria, dict) or \
            auditoria.get("resultado") != "aprovado" or not auditoria_ok:
        faltas.append("sem_auditoria_aprovada_com_prova_vinculada")
    caminho_print = _dentro_da_base(base, str(manifesto.get("print", "")))
    if not caminho_print or not _arquivo_imagem(caminho_print) or \
            manifesto.get("print_hash") != _hash_arquivo(caminho_print) or \
            not _print_vinculado(caminho_print, manifesto) or \
            not _print_visual_real(caminho_print):
        faltas.append("sem_print_imagem_vinculado_a_peca")
    if caminho_evidencia and caminho_auditoria:
        texto_teste = re.sub(r"\s+", " ", caminho_evidencia.read_text(
            encoding="utf-8", errors="ignore")).strip().lower()
        texto_auditoria = re.sub(
            r"\s+", " ", caminho_auditoria.read_text(
                encoding="utf-8", errors="ignore")).strip().lower()
        if texto_teste == texto_auditoria:
            faltas.append("teste_e_auditoria_mesma_prova")
    if isinstance(teste, dict) and isinstance(auditoria, dict) and \
            teste.get("evidencia_hash") and \
            teste.get("evidencia_hash") == auditoria.get("evidencia_hash"):
        faltas.append("teste_e_auditoria_mesma_prova")
    print_front = CASA / "front" / "print-front.png"
    if caminho_print and print_front.exists() and \
            _hash_arquivo(caminho_print) == _hash_arquivo(print_front):
        faltas.append("print_emprestado_do_front")
    # Base da peca guarda o manifesto dela, copia renomeada do
    # exemplo sem manifesto da peca nao distribui direto.
    caminho_manifesto = _dentro_da_base(base, "manifesto.json")
    manifesto_base_ok = False
    if caminho_manifesto:
        try:
            dados_base = json.loads(
                caminho_manifesto.read_text(encoding="utf-8"))
            manifesto_base_ok = isinstance(dados_base, dict) and \
                dados_base.get("id") == peca_id and \
                dados_base.get("versao") == manifesto.get("versao") and \
                dados_base.get("hash_conteudo") == \
                manifesto.get("hash_conteudo")
        except Exception:
            manifesto_base_ok = False
    if not manifesto_base_ok:
        faltas.append("base_sem_manifesto_da_peca")
    # Registro do auditor fora da base: auditor nomeado nao basta,
    # precisa entrada do auditor vinculada a peca, versao e hash.
    try:
        base.resolve().relative_to(CASA.resolve())
        registros = [REGISTRO_AUDITOR]
    except ValueError:
        registros = [base.parent / "registro-auditor.jsonl"]
    registro_ok = False
    registro_revogado = False
    for registro in registros:
        if not registro.exists() or not _arquivo_seguro(registro):
            continue
        for linha in registro.read_text(
                encoding="utf-8", errors="ignore").splitlines():
            try:
                entrada = json.loads(linha)
            except Exception:
                registro_revogado = True
                continue
            if not isinstance(entrada, dict):
                registro_revogado = True
                continue
            if entrada.get("peca_id") == peca_id and \
                    entrada.get("versao") == manifesto.get("versao") and \
                    entrada.get("hash_conteudo") == \
                    manifesto.get("hash_conteudo") and \
                    any(isinstance(v, str) and re.search(
                        r"revog|reprov|negad|nao aprovad|deixou de estar aprovad|deixou de valer|validade perdida|vencid", re.sub(r"[^a-z0-9]+", " ", _norm_fechado(v)))
                        for v in _achatar_valores(entrada.values())
                        if not re.search(r"nao revogad", re.sub(
                            r"[^a-z0-9]+", " ", _norm_fechado(v)))) or \
                    entrada.get("peca_id") == peca_id and \
                    entrada.get("versao") == manifesto.get("versao") and \
                    entrada.get("hash_conteudo") == \
                    manifesto.get("hash_conteudo") and \
                    any(re.search(r"revog", _norm_fechado(str(k))) and
                        ((not _norm_fechado(str(k)).startswith("nao") and
                          v not in ("", None, False, [], {}, "nao",
                                    "false", "não", 0)) or
                         (_norm_fechado(str(k)).startswith("nao") and
                          v in (False, 0, "false", "nao", "não")))
                        for k, v in _achatar_pares(entrada)):
                registro_revogado = True
                registro_ok = False
                continue
            if entrada.get("peca_id") == peca_id and \
                    entrada.get("versao") == manifesto.get("versao") and \
                    entrada.get("hash_conteudo") == \
                    manifesto.get("hash_conteudo") and \
                    entrada.get("auditor") == auditor_id and \
                    entrada.get("resultado") == "aprovado" and \
                    isinstance(auditoria, dict) and \
                    entrada.get("evidencia_hash") == \
                    auditoria.get("evidencia_hash"):
                if not registro_revogado:
                    registro_ok = True
    if registro_revogado:
        faltas.append("registro_do_auditor_revogado")
    elif not registro_ok:
        faltas.append("sem_registro_do_auditor_vinculado")
    if "exemplo" in manifesto and not isinstance(
            manifesto.get("exemplo"), bool):
        faltas.append("exemplo_fora_do_schema")
    for campo_prova in ("teste", "auditoria"):
        prova = manifesto.get(campo_prova)
        if isinstance(prova, dict) and set(prova) - {
                "resultado", "evidencia", "evidencia_hash"}:
            faltas.append(f"{campo_prova}_subcampo_desconhecido")
    for campo_lista in ("destinos", "compativel_com"):
        lista = manifesto.get(campo_lista)
        if lista is not None and (not isinstance(lista, list) or
                any(not isinstance(x, str) or
                    x not in AGENTES_CONHECIDOS for x in lista)):
            faltas.append(f"{campo_lista}_fora_do_schema")
    if manifesto.get("risco") not in ("baixo", "medio", "alto"):
        faltas.append("risco_nao_classificado")
    risco, _classe = risco_final(manifesto)
    if risco == "alto" and aprovacao_registrada is not True:
        faltas.append("risco_alto_sem_aprovacao_registrada_no_nucleo")
    return faltas


def _versao_tuple(versao):
    try:
        return tuple(int(x) for x in str(versao).split("."))
    except ValueError:
        return (0, 0, 0)


def _escrever_atomico(destino, texto):
    """Escreve por arquivo temporario novo e troca o nome. Nunca
    escreve atraves de hardlink ou symlink pre-plantado: destino
    com mais de um nome barra antes de tocar em qualquer byte."""
    destino = Path(destino)
    if destino.is_symlink():
        return False
    if destino.exists() and destino.stat().st_nlink > 1:
        return False
    fd, temporario = tempfile.mkstemp(
        dir=str(destino.parent), prefix=".candidato-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as arq:
            arq.write(texto)
            arq.flush()
            os.fsync(arq.fileno())
        os.replace(temporario, destino)
        return True
    except Exception:
        try:
            os.unlink(temporario)
        except OSError:
            pass
        raise


class Distribuidor:
    """Banco proprio, candidato separado, ponteiro de versao e
    rollback. Promover nunca apaga a versao anterior."""

    def __init__(self, caminho_db=None, raiz_candidatos=None):
        self.db = Path(caminho_db or CASA / "estado" / "banco.db")
        self.db.parent.mkdir(parents=True, exist_ok=True)
        if not _arquivo_seguro(self.db):
            raise ValueError("banco com link inseguro recusado")
        self.raiz = Path(raiz_candidatos or CASA / "candidatos")
        self.raiz.mkdir(parents=True, exist_ok=True)
        self.con = sqlite3.connect(self.db)
        self.con.executescript("""
        CREATE TABLE IF NOT EXISTS distribuicoes (
          id INTEGER PRIMARY KEY AUTOINCREMENT, peca_id TEXT, versao TEXT,
          destino TEXT, status TEXT, motivo TEXT, hash TEXT, criado_em REAL);
        CREATE TABLE IF NOT EXISTS aprovacoes_usadas (
          aprovacao_id TEXT PRIMARY KEY, peca_id TEXT, versao TEXT,
          usado_em REAL);
        CREATE TABLE IF NOT EXISTS instalacoes (
          agente TEXT, peca_id TEXT, versao_atual TEXT,
          versao_anterior TEXT, candidato TEXT, atualizado_em REAL,
          PRIMARY KEY (agente, peca_id));
        """)
        self.con.commit()

    def _registrar(self, peca_id, versao, destino, status, motivo, hash_):
        # Registro nunca ecoa valor livre: id, versao, destino e
        # motivo so entram em formato conhecido, resto redige.
        peca_id = peca_id if SLUG.match(str(peca_id)) else "peca-invalida"
        versao = versao if VERSAO.match(str(versao)) else "0.0.0"
        destinos = [d for d in str(destino).split(",")
                    if d in AGENTES_CONHECIDOS]
        destino = ",".join(destinos) if destinos else "destino-invalido"
        motivo = str(motivo or "")
        if contem_segredo(motivo) or len(motivo) > 240:
            motivo = "motivo_redigido_pelo_guardiao"
        hash_ = hash_ if re.fullmatch(r"[0-9a-f]{64}", str(hash_)) else ""
        self.con.execute(
            "INSERT INTO distribuicoes VALUES (NULL,?,?,?,?,?,?,?)",
            (peca_id, versao, destino, status, motivo, hash_, time.time()))
        self.con.commit()

    def distribuir(self, manifesto, base, aprovacao_registrada=False,
                   aprovacao_id=""):
        if not isinstance(manifesto, dict):
            return {"status": "barrada", "peca": "peca-invalida",
                    "versao": "0.0.0",
                    "faltas_graves": ["manifesto_malformado"],
                    "wake": True, "motivo": "Guardiao barrou"}
        faltas = validar_peca(manifesto, base, aprovacao_registrada)
        peca_id_bruto = str(manifesto.get("id", "sem-id"))
        versao_bruta = str(manifesto.get("versao", "0.0.0"))
        peca_id = peca_id_bruto if SLUG.match(peca_id_bruto) and \
            not contem_segredo(peca_id_bruto) else "peca-invalida"
        versao = versao_bruta if VERSAO.match(versao_bruta) else "0.0.0"
        hash_ = str(manifesto.get("hash_conteudo", ""))
        if aprovacao_id and not re.fullmatch(
                r"[a-f0-9]{32}|[a-z0-9-]{8,64}", str(aprovacao_id)):
            faltas.append("aprovacao_id_invalido")
            aprovacao_id = ""
        if aprovacao_id and self.con.execute(
                "SELECT 1 FROM aprovacoes_usadas WHERE aprovacao_id=?",
                (aprovacao_id,)).fetchone():
            faltas.append("aprovacao_ja_usada_sem_reuso")
        if faltas:
            self._registrar(peca_id, versao, ",".join(
                d for d in (manifesto.get("destinos")
                            if isinstance(manifesto.get("destinos"), list)
                            else []) if isinstance(d, str)), "barrada",
                ";".join(faltas), hash_)
            return {"status": "barrada", "peca": peca_id, "versao": versao,
                    "faltas_graves": faltas, "wake": True,
                    "motivo": "Guardiao barrou, nada instalado"}
        resultados = []
        for destino in manifesto["destinos"]:
            atual = self.con.execute(
                "SELECT versao_atual FROM instalacoes "
                "WHERE agente=? AND peca_id=?", (destino, peca_id)).fetchone()
            mesma = self.con.execute(
                "SELECT hash FROM distribuicoes WHERE peca_id=? "
                "AND versao=? AND destino=? AND status='promovida'",
                (peca_id, versao, destino)).fetchone()
            if mesma and mesma[0] != hash_:
                self._registrar(peca_id, versao, destino, "barrada",
                                "conflito_mesma_versao_hash_diferente", hash_)
                resultados.append({"destino": destino, "status": "barrada",
                                   "motivo": "conflito_mesma_versao",
                                   "wake": True})
                continue
            if atual and _versao_tuple(versao) < _versao_tuple(atual[0]):
                self._registrar(peca_id, versao, destino, "barrada",
                                "downgrade_sem_rollback", hash_)
                resultados.append({"destino": destino, "status": "barrada",
                                   "motivo": "downgrade_sem_rollback",
                                   "wake": True})
                continue
            if atual and _versao_tuple(versao) < _versao_tuple(atual[0]):
                self._registrar(peca_id, versao, destino, "barrada",
                                "downgrade_sem_rollback", hash_)
                resultados.append({"destino": destino, "status": "barrada",
                                   "motivo": "downgrade_sem_rollback",
                                   "wake": True})
                continue
            if atual and atual[0] == versao and mesma:
                resultados.append({"destino": destino, "status": "duplicada",
                                   "wake": False,
                                   "motivo": "idempotente, silencio"})
                continue
            candidato = self.raiz / destino / peca_id / versao
            partes = [self.raiz, self.raiz / destino,
                      self.raiz / destino / peca_id, candidato]
            if any(parte.is_symlink() for parte in partes) or \
                    not _caminho_sem_link(candidato):
                self._registrar(peca_id, versao, destino, "barrada",
                                "candidato_symlink_escreve_fora", hash_)
                resultados.append({"destino": destino, "status": "barrada",
                                   "motivo": "candidato_symlink",
                                   "wake": True})
                continue
            candidato.mkdir(parents=True, exist_ok=True)
            if self.raiz.resolve() not in candidato.resolve().parents:
                resultados.append({"destino": destino, "status": "barrada",
                                   "motivo": "candidato_fora_da_raiz",
                                   "wake": True})
                continue
            if any((candidato / nome).is_symlink() or
                   ((candidato / nome).exists() and
                    (candidato / nome).stat().st_nlink > 1)
                   for nome in ("conteudo.md", "manifesto.json")):
                self._registrar(peca_id, versao, destino, "barrada",
                                "arquivo_candidato_link_inseguro", hash_)
                resultados.append({"destino": destino, "status": "barrada",
                                   "motivo": "arquivo_candidato_link_inseguro",
                                   "wake": True})
                continue
            # Manifesto persistido so com campos conhecidos, sem
            # conteudo e sem campo livre que possa guardar segredo.
            manifesto_limpo = {
                k: manifesto.get(k) for k in (
                    "id", "titulo", "versao", "destinos",
                    "compativel_com", "risco", "hash_conteudo",
                    "construtor", "auditor", "print", "print_hash",
                    "exemplo")}
            manifesto_limpo["teste"] = {
                k: (manifesto.get("teste") or {}).get(k) for k in (
                    "resultado", "evidencia", "evidencia_hash")}
            manifesto_limpo["auditoria"] = {
                k: (manifesto.get("auditoria") or {}).get(k) for k in (
                    "resultado", "evidencia", "evidencia_hash")}
            escreveu = _escrever_atomico(
                candidato / "conteudo.md", manifesto["conteudo"]) and \
                _escrever_atomico(candidato / "manifesto.json",
                                  json.dumps(manifesto_limpo,
                                             ensure_ascii=False,
                                             indent=2))
            if not escreveu:
                self._registrar(peca_id, versao, destino, "barrada",
                                "arquivo_candidato_link_inseguro", hash_)
                resultados.append({"destino": destino, "status": "barrada",
                                   "motivo": "arquivo_candidato_link_inseguro",
                                   "wake": True})
                continue
            relido = (candidato / "conteudo.md").read_text(encoding="utf-8")
            if hashlib.sha256(relido.encode()).hexdigest() != hash_:
                self._registrar(peca_id, versao, destino, "barrada",
                                "candidato_nao_releu_igual", hash_)
                resultados.append({"destino": destino, "status": "barrada",
                                   "motivo": "candidato_nao_releu_igual",
                                   "wake": True})
                continue
            anterior = atual[0] if atual else ""
            self.con.execute(
                "INSERT OR REPLACE INTO instalacoes VALUES (?,?,?,?,?,?)",
                (destino, peca_id, versao, anterior, str(candidato),
                 time.time()))
            self.con.commit()
            conferido = self.con.execute(
                "SELECT versao_atual, versao_anterior FROM instalacoes "
                "WHERE agente=? AND peca_id=?",
                (destino, peca_id)).fetchone()
            assert conferido == (versao, anterior), "ponteiro nao releu"
            try:
                self._registrar(peca_id, versao, destino, "promovida",
                                "candidato aprovado pelo Guardiao", hash_)
            except Exception:
                if anterior:
                    self.con.execute(
                        "UPDATE instalacoes SET versao_atual=?, "
                        "versao_anterior=? WHERE agente=? AND peca_id=?",
                        (anterior, "", destino, peca_id))
                else:
                    self.con.execute(
                        "DELETE FROM instalacoes WHERE agente=? "
                        "AND peca_id=?", (destino, peca_id))
                self.con.commit()
                if versao != anterior:
                    for nome in ("conteudo.md", "manifesto.json"):
                        try:
                            (candidato / nome).unlink(missing_ok=True)
                        except Exception:
                            pass
                    try:
                        candidato.rmdir()
                    except Exception:
                        pass
                resultados.append({"destino": destino,
                                   "status": "barrada",
                                   "motivo": "log_falhou_ponteiro_compensado",
                                   "wake": True})
                continue
            resultados.append({"destino": destino, "status": "promovida",
                               "versao_anterior": anterior,
                               "candidato": str(candidato), "wake": False})
        wake = any(r["wake"] for r in resultados)
        promovidas = sum(1 for r in resultados
                         if r["status"] in ("promovida", "duplicada"))
        if resultados and promovidas == len(resultados):
            status = ("promovida" if any(r["status"] == "promovida"
                                         for r in resultados)
                      else "duplicada")
        elif promovidas:
            status = "parcial"
        else:
            status = resultados[0]["status"] if resultados else "barrada"
        if aprovacao_id and status in ("promovida", "duplicada"):
            try:
                self.con.execute(
                    "INSERT OR IGNORE INTO aprovacoes_usadas "
                    "VALUES (?,?,?,?)",
                    (aprovacao_id, peca_id, versao, time.time()))
                self.con.commit()
            except Exception:
                pass
        return {"status": status, "peca": peca_id, "versao": versao,
                "resultados": resultados, "wake": wake}

    def rollback(self, agente, peca_id):
        if not isinstance(agente, (str, type(None))) or \
                not isinstance(peca_id, str):
            return {"rollback": False, "wake": True,
                    "motivo": "rollback malformado"}
        if not agente or agente == "todos":
            agentes = [r[0] for r in self.con.execute(
                "SELECT agente FROM instalacoes WHERE peca_id=?",
                (peca_id,)).fetchall()]
            for a in agentes:
                linha = self.con.execute(
                    "SELECT versao_anterior FROM instalacoes "
                    "WHERE agente=? AND peca_id=?",
                    (a, peca_id)).fetchone()
                anterior = linha[0] if linha else None
                candidato = self.raiz / a / peca_id / str(anterior) / \
                    "conteudo.md"
                registro = self.con.execute(
                    "SELECT hash FROM distribuicoes WHERE peca_id=? "
                    "AND versao=? AND destino=? AND status='promovida' "
                    "ORDER BY id DESC", (peca_id, anterior, a)).fetchone()
                if not anterior or not candidato.exists() or \
                        candidato.is_symlink() or \
                        candidato.stat().st_nlink > 1 or \
                        not _caminho_sem_link(candidato) or \
                        not registro or hashlib.sha256(
                        candidato.read_bytes()).hexdigest() != registro[0]:
                    return {"rollback": False, "wake": True,
                            "resultados": {},
                            "motivo": "rollback total recusado, "
                                      "destino sem prova, nada movido"}
            antes = self.con.execute(
                "SELECT agente, versao_atual, versao_anterior "
                "FROM instalacoes WHERE peca_id=?", (peca_id,)).fetchall()
            try:
                resultados = {a: self.rollback(a, peca_id)
                              for a in agentes}
            except Exception:
                for a, atual, anterior in antes:
                    self.con.execute(
                        "UPDATE instalacoes SET versao_atual=?, "
                        "versao_anterior=? WHERE agente=? AND peca_id=?",
                        (atual, anterior, a, peca_id))
                self.con.commit()
                for a, atual_a, _ant in antes:
                    try:
                        self._registrar(peca_id, atual_a, a,
                                        "rollback_compensado",
                                        "ponteiros restaurados", "")
                    except Exception:
                        pass
                return {"rollback": False, "wake": True,
                        "resultados": {},
                        "motivo": "rollback total falhou, ponteiros "
                                  "restaurados"}
            ok = bool(agentes) and all(
                r.get("rollback") for r in resultados.values())
            if not ok:
                for a, atual, anterior in antes:
                    self.con.execute(
                        "UPDATE instalacoes SET versao_atual=?, "
                        "versao_anterior=? WHERE agente=? AND peca_id=?",
                        (atual, anterior, a, peca_id))
                self.con.commit()
                for a, atual_a, _ant in antes:
                    try:
                        self._registrar(peca_id, atual_a, a,
                                        "rollback_compensado",
                                        "ponteiros restaurados", "")
                    except Exception:
                        pass
            return {"rollback": ok, "wake": not ok, "peca": peca_id,
                    "agente": "todos",
                    "versao_atual": resultados[agentes[0]].get(
                        "versao_atual") if agentes and ok else None,
                    "versoes_por_destino": {
                        a: r.get("versao_atual")
                        for a, r in resultados.items()},
                    "destinos_tentados": agentes,
                    "resultados": resultados,
                    "motivo": "rollback em todos os destinos"}
        linha = self.con.execute(
            "SELECT versao_atual, versao_anterior FROM instalacoes "
            "WHERE agente=? AND peca_id=?", (agente, peca_id)).fetchone()
        if not linha or not linha[1]:
            return {"rollback": False, "wake": True,
                    "motivo": "sem versao anterior guardada"}
        atual, anterior = linha
        candidato = self.raiz / agente / peca_id / anterior / "conteudo.md"
        if not _caminho_sem_link(candidato):
            return {"rollback": False, "wake": True,
                    "motivo": "candidato anterior com link inseguro"}
        registro = self.con.execute(
            "SELECT hash FROM distribuicoes WHERE peca_id=? AND versao=? "
            "AND destino=? AND status='promovida' ORDER BY id DESC",
            (peca_id, anterior, agente)).fetchone()
        if candidato.is_symlink() or (candidato.exists() and
                candidato.stat().st_nlink > 1) or \
                not candidato.exists() or not registro or hashlib.sha256(
                candidato.read_bytes()).hexdigest() != registro[0]:
            return {"rollback": False, "wake": True,
                    "motivo": "candidato anterior ausente ou hash nao "
                              "confere, rollback recusado"}
        self.con.execute(
            "UPDATE instalacoes SET versao_atual=?, versao_anterior=?, "
            "atualizado_em=? WHERE agente=? AND peca_id=?",
            (anterior, atual, time.time(), agente, peca_id))
        self.con.commit()
        conferido = self.con.execute(
            "SELECT versao_atual FROM instalacoes WHERE agente=? "
            "AND peca_id=?", (agente, peca_id)).fetchone()[0]
        try:
            self._registrar(peca_id, anterior, agente, "rollback",
                            f"voltou de {atual} para {anterior}", "")
        except Exception:
            self.con.execute(
                "UPDATE instalacoes SET versao_atual=?, "
                "versao_anterior=? WHERE agente=? AND peca_id=?",
                (atual, anterior, agente, peca_id))
            self.con.commit()
            return {"rollback": False, "agente": agente,
                    "peca": peca_id, "wake": True,
                    "motivo": "log falhou, ponteiro restaurado"}
        return {"rollback": conferido == anterior, "agente": agente,
                "peca": peca_id, "versao_atual": conferido,
                "versao_guardada": atual, "wake": False}

    def status(self):
        def conta(sql):
            return self.con.execute(sql).fetchone()[0]
        return {
            "promovidas": conta("SELECT COUNT(*) FROM distribuicoes "
                                "WHERE status='promovida'"),
            "barradas": conta("SELECT COUNT(*) FROM distribuicoes "
                              "WHERE status='barrada'"),
            "instalacoes": conta("SELECT COUNT(*) FROM instalacoes"),
            "compensados": conta("SELECT COUNT(*) FROM distribuicoes "
                                "WHERE status='rollback_compensado'"),
            "rollbacks": conta("SELECT COUNT(*) FROM distribuicoes "
                               "WHERE status='rollback'"),
        }
