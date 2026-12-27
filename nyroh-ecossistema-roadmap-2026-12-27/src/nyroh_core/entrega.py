"""Camada 2, entrega Nyroh, itens 4 a 10 do roadmap.

Somente biblioteca padrao. Mecanismos puros e deterministicos:
validacao, classificacao, decisao e registro. Nenhuma funcao envia
mensagem, gasta verba, apaga dado ou fecha negocio. Rascunho e decisao
sao propostas para aprovacao humana quando o risco pede.

Regras da auditoria aplicadas aqui:
- onboarding so aprova com bloqueantes reais presentes e validos e
  prontidao minima atingida, nunca com dado fingido ou parcial solto;
- dinheiro sempre em centavos inteiros, float de dinheiro e rejeitado;
- prova social coletada uma unica vez por cliente, com deduplicacao;
- nota de avaliacao no schema exige fonte e reviewCount valido;
- tempo de resposta de trafego de ate 5 minutos e regra do contrato,
  nao aviso;
- CRM deduplica por cliente, chave igual de outro cliente nao apaga
  evento legitimo;
- WhatsApp entende negacao com escopo de clausula e a janela de
  24 horas, fora dela ou com timestamp futuro so template
  aprovado, advogado nao e so orcamento, preco reprovado com
  pedido menor e lead com objecao e urgencia contraditoria vale
  pelo ultimo sinal explicito, sinalizada;
- fonte falsa nao manda, igual ao dinheiro: dict, mapa solto ou
  FonteUnica fabricada fora de registro e barrada em toda leitura,
  so entra a fonte oficial viva, a igual a oficial ou a publicada
  em FonteRegistry na versao atual, lida na hora da chamada;
- painel GEO exige cliente, tipo estrito, motor normalizado e
  data nao futura, divergencia no mesmo dia e conflito nomeado
  sem sobrescrever, e serializa em dict com volta por de_dict
  sem duplicar no retorno, igual timeline e coleta de provas;
- ticket de suporte sem dono nao nasce.
- volta 6: registro local fabricado nao governa preco nem SLA, so
  o registro canonico padrao, o registro ligado a autoridade real
  do nucleo pela integracao ou o objeto selado deles, e o padrao
  sem argumento e sempre o canonico. Motor GEO desconhecido nao
  vira balde novo, rejeita ou vai para quarentena nomeada. SLA de
  suporte corre em horario comercial da fonte. Opt-out barra o
  rascunho comercial mesmo com classificacao forjada.
"""
from __future__ import annotations

import hashlib
import re
import sqlite3
import unicodedata
from collections.abc import Mapping
from dataclasses import dataclass, field, asdict, replace
from datetime import datetime, timedelta, timezone
from enum import Enum
from pathlib import Path
from typing import Any, Iterable, Optional
from urllib.parse import unquote, urlsplit

try:  # pacote nyroh_core, caminho normal
    from .fonte_supervisor import FonteRegistry, FonteUnica, fonte_padrao
except ImportError:  # execucao solta do arquivo, sem pacote
    from fonte_supervisor import FonteRegistry, FonteUnica, fonte_padrao  # type: ignore


# ---------------------------------------------------------------- base
@dataclass
class ResultadoValidacao:
    ok: bool
    erros: list[str] = field(default_factory=list)
    avisos: list[str] = field(default_factory=list)
    pendencias: list[str] = field(default_factory=list)
    prontidao_pct: float = 0.0
    bloqueantes: list[str] = field(default_factory=list)

    def como_dict(self) -> dict:
        return asdict(self)


def _sem_acento(texto: str) -> str:
    n = unicodedata.normalize("NFKD", (texto or "").lower())
    return "".join(c for c in n if not unicodedata.combining(c))


def _digitos(texto: Any) -> str:
    return re.sub(r"\D", "", str(texto or ""))


def _eh_int(valor: Any) -> bool:
    """Inteiro de verdade, bool nao conta como numero aqui."""
    return type(valor) is int


def _centavos_validos(valor: Any, minimo: int = 0) -> bool:
    return _eh_int(valor) and valor >= minimo


def _normalizar_momento(quando: datetime) -> datetime:
    if not isinstance(quando, datetime):
        raise ValueError("momento deve ser datetime")
    return quando if quando.tzinfo else quando.replace(tzinfo=timezone.utc)


def _momento_de_valor(valor: Any) -> Optional[datetime]:
    """datetime ou texto ISO 8601 vira datetime com fuso, resto None."""
    if isinstance(valor, datetime):
        return _normalizar_momento(valor)
    if isinstance(valor, str) and valor.strip():
        try:
            return _normalizar_momento(
                datetime.fromisoformat(valor.strip().replace("Z", "+00:00")))
        except ValueError:
            return None
    return None


# ------------------------------------------- verdade e ator, volta 6
# Placeholder nao e dado: nome, dono, ator, servico ou cliente
# fingidos reprovam nomeados em vez de inflar prontidao ou fila.
_PLACEHOLDERS = {
    "teste", "test", "exemplo", "fulano", "fulana", "ciclano",
    "beltrano", "xxx", "xx", "x", "n/a", "na", "n.a.", "tbd",
    "a definir", "definir", "desconhecido", "desconhecida",
    "sem nome", "sem dono", "ninguem", "alguem", "qualquer",
    "placeholder", "lorem", "lorem ipsum", "foo", "bar", "asdf",
    "123", "000", "-", "--", ".", "?", "indefinido", "pendente",
    "a confirmar", "confirmar depois", "depois", "tanto faz",
}
_PAPEIS_GENERICOS = {
    "cliente", "dono", "responsavel", "usuario", "admin",
    "administrador", "sistema", "bot", "ia", "atendente",
    "suporte", "vendedor", "closer", "operador", "equipe",
    "empresa", "loja", "gerente", "proprietario",
}


def _texto_limpo(valor: Any) -> str:
    return re.sub(r"\s+", " ", valor).strip() if type(valor) is str else ""


def _eh_placeholder(valor: Any) -> bool:
    texto = _texto_limpo(valor)
    if not texto:
        return True
    chave = _sem_acento(texto).strip(" .,;:!?-_/")
    if chave in _PLACEHOLDERS:
        return True
    if re.fullmatch(r"(.)\1{2,}", chave.replace(" ", "")):
        return True
    if not re.search(r"[a-z]", chave):
        return True
    return False


def validar_ator(ator: Any, papel: str = "ator",
                 exigir_nome_proprio: bool = False) -> ResultadoValidacao:
    """Ator nomeado de verdade, nao placeholder nem papel solto.

    Sem exigir_nome_proprio, papel generico como cliente ou
    sistema passa como ator de registro, mas teste, fulano, a
    definir, numero solto e vazio reprovam. Com
    exigir_nome_proprio, papel generico sozinho tambem reprova:
    dono de ticket e quem responde lead precisam de nome.
    """
    erros: list[str] = []
    if type(ator) is not str:
        erros.append(f"{papel} deve ser texto nomeado")
    elif _eh_placeholder(ator):
        erros.append(f"{papel} placeholder nao e identidade: {ator!r}")
    elif len(_texto_limpo(ator)) < 2:
        erros.append(f"{papel} curto demais para ser identidade")
    elif exigir_nome_proprio and _sem_acento(_texto_limpo(ator)) in _PAPEIS_GENERICOS:
        erros.append(
            f"{papel} generico nao e nome proprio: {ator!r}, "
            "nomear a pessoa responsavel")
    return ResultadoValidacao(ok=not erros, erros=erros,
                              prontidao_pct=100.0 if not erros else 0.0)


def _ator_valido(ator: Any, exigir_nome_proprio: bool = False) -> bool:
    return validar_ator(ator, exigir_nome_proprio=exigir_nome_proprio).ok


def _id_valido(valor: Any) -> bool:
    """Id de cliente: slug curto nomeado, placeholder nao entra."""
    texto = _texto_limpo(valor)
    return bool(texto) and not _eh_placeholder(texto) and bool(
        re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.@-]{0,127}", texto))


# Parafrase deterministica: sinonimo, stopword, plural e ordem nao
# criam fato novo. Impressao e tupla ordenada de radicais, usada no
# dedup de CRM, prompt GEO e pauta. Numero nunca some da impressao.
_SINONIMOS_PARAFRASE = {
    "telefonou": "ligou", "chamou": "ligou", "ligacao": "ligou",
    "solicitou": "pediu", "requisitou": "pediu",
    "mandou": "enviou", "encaminhou": "enviou", "remeteu": "enviou",
    "recebeu": "recebido", "chegou": "recebido",
    "confirmado": "confirmou", "aprovado": "aprovou",
    "valor": "preco", "custo": "preco", "custa": "preco",
    "cotacao": "orcamento", "proposta": "orcamento",
    "insulfilm": "pelicula", "insul": "pelicula",
    "automovel": "carro", "veiculo": "carro",
    "residencia": "casa", "imovel": "casa",
    "hoje": "hoje", "agora": "agora",
    "empresa": "loja", "comercio": "loja",
    "melhores": "melhor", "boa": "bom", "boas": "bom", "bons": "bom",
    "perto": "proximo", "proxima": "proximo",
    "fazer": "faz", "fazem": "faz", "fez": "faz",
    "quero": "quer", "queria": "quer", "preciso": "precisa",
    "necessito": "precisa", "procuro": "busca", "busco": "busca",
    "onde": "onde", "qual": "qual", "quais": "qual",
    "comprar": "comprar", "adquirir": "comprar",
    "instalar": "instalacao", "instalou": "instalacao",
    "consertar": "conserto", "reparar": "conserto",
    "arrumar": "conserto", "manutencao": "conserto",
}
_STOPWORDS_PARAFRASE = {
    "a", "o", "as", "os", "um", "uma", "uns", "umas", "de", "do",
    "da", "dos", "das", "em", "no", "na", "nos", "nas", "para",
    "pra", "por", "pelo", "pela", "com", "sem", "e", "ou", "que",
    "se", "ao", "aos", "me", "te", "lhe", "eu", "voce", "ele",
    "ela", "nos", "meu", "minha", "seu", "sua", "isso", "isto",
    "ja", "foi", "ser", "esta", "estao", "era", "sao", "tem",
    "sobre", "como", "mais", "muito", "bem", "ai", "la", "aqui",
    "favor", "obrigado", "obrigada", "oi", "ola", "bom", "dia",
    "boa", "tarde", "noite", "entao", "assim", "tambem", "ainda",
}


def _radical_parafrase(palavra: str) -> str:
    palavra = _SINONIMOS_PARAFRASE.get(palavra, palavra)
    if len(palavra) > 4 and palavra.endswith("coes"):
        palavra = palavra[:-4] + "cao"
    elif len(palavra) > 3 and palavra.endswith("s"):
        palavra = palavra[:-1]
    for sufixo in ("ando", "endo", "indo", "ado", "ada", "ido", "ida"):
        if len(palavra) > len(sufixo) + 3 and palavra.endswith(sufixo):
            palavra = palavra[: -len(sufixo)]
            break
    return _SINONIMOS_PARAFRASE.get(palavra, palavra)


def impressao_parafrase(texto: Any) -> tuple[str, ...]:
    """Impressao deterministica de parafrase, sem modelo nem rede.

    Ligou hoje, hoje telefonou e ligacao hoje tem a mesma
    impressao. Pediu orcamento e solicitou cotacao tambem.
    Numero e palavra de conteudo ficam, ordem e stopword saem.
    """
    bruto = _sem_acento(str(texto or ""))
    tokens = re.findall(r"[a-z]+|\d+(?:[.,]\d+)?", bruto)
    radicais = []
    for token in tokens:
        if token in _STOPWORDS_PARAFRASE:
            continue
        radicais.append(token if token[0].isdigit()
                        else _radical_parafrase(token))
    return tuple(sorted(radicais))


def sao_parafrases(a: Any, b: Any) -> bool:
    ia, ib = impressao_parafrase(a), impressao_parafrase(b)
    return bool(ia) and ia == ib


# ------------------------------------------------- leitura viva da fonte
def _validar_fonte_interna(fonte: Any) -> None:
    if type(fonte) is not FonteUnica:
        raise ValueError(
            "fonte falsa barrada: fonte deve ser FonteUnica oficial ou "
            "selada canonica, dict, mapa solto ou subclasse nao manda")
    erros = fonte.validar_interna()
    if erros:
        raise ValueError("fonte unica invalida: " + "; ".join(erros))


def _autoridade_real_do_nucleo(registro: Any) -> bool:
    """Autoridade ligada de verdade, nao ligacao declarada.

    A integracao liga o registro ao banco sqlite do nucleo e ao
    tenant da sessao. Ligar objeto falso com execute, texto ou
    tenant inventado nao sela nada: o banco precisa ser sqlite,
    ter as tabelas do nucleo e o tenant precisa existir nele.
    Quem cria banco proprio e tenant proprio e dono daquele
    banco, limite honesto de processo, nao leitura externa.
    """
    conn = getattr(registro, "_autoridade_conn", None)
    tenant = getattr(registro, "_autoridade_tenant_id", None)
    if type(conn) is not sqlite3.Connection:
        return False
    if not _eh_int(tenant) or tenant <= 0:
        return False
    try:
        tabelas = {linha[0] for linha in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'")}
        if not {"tenants", "usuarios", "sessoes"} <= tabelas:
            return False
        linha = conn.execute(
            "SELECT id FROM tenants WHERE id = ?", (tenant,)).fetchone()
    except sqlite3.Error:
        return False
    return linha is not None


def _registro_selado(registro: Any) -> bool:
    """Registro que pode governar preco e SLA na entrega.

    Selado e o registro canonico padrao unico de
    fonte_supervisor, mesmo objeto de fonte_padrao(), ou o
    registro que a integracao ligou a autoridade real do nucleo
    depois de salvar ou carregar com sessao. Registro local
    fabricado, em memoria, de dict, de arquivo solto ou ligado a
    autoridade declarada nao governa, mesmo com conteudo igual
    ou com governa ligado na mao.
    """
    # Selo e do fonte_supervisor: bootstrap canonico exato,
    # versao publicada por owner sobre a cadeia selada ou
    # registro carregado selado pela integracao. Ligar
    # autoridade declarada nao sela cadeia fabricada.
    return type(registro) is FonteRegistry and registro.selado is True


_SELO_FONTE = object()


class FonteCanonicaSelada:
    """Objeto selado da fonte canonica vigente, para passar adiante.

    So nasce de selar_fonte_canonica(), a partir do registro
    padrao ou de registro selado da integracao. Construir direto,
    montar de dict ou selar registro local fabricado barra. O
    selo guarda versao e hash e e reconferido a cada leitura:
    versao nova publicada depois torna o selo velho e ele para
    de mandar em vez de governar preco ou SLA vencido.
    """

    __slots__ = ("_registro", "_versao", "_hash")

    def __init__(self, registro: Any = None, versao: Any = None,
                 hash_fonte: Any = None, _selo: Any = None) -> None:
        if _selo is not _SELO_FONTE:
            raise ValueError(
                "fonte selada so nasce de selar_fonte_canonica(), "
                "construir direto nao sela fonte fabricada")
        self._registro = registro
        self._versao = versao
        self._hash = hash_fonte

    @property
    def versao(self) -> int:
        return self._versao

    @property
    def hash_fonte(self) -> str:
        return self._hash

    def __repr__(self) -> str:
        return f"FonteCanonicaSelada(versao={self._versao})"


def selar_fonte_canonica(registro_fonte: Any = None) -> FonteCanonicaSelada:
    """Sela a fonte vigente do registro canonico ou selado.

    Sem argumento sela o padrao canonico. Registro local
    fabricado nao sela, dict nao sela, registro vazio nao sela.
    """
    registro = fonte_padrao() if registro_fonte is None else registro_fonte
    if isinstance(registro, FonteCanonicaSelada):
        atual = _resolver_fonte(registro)
        return FonteCanonicaSelada(registro._registro, atual.versao,
                                   atual.hash(), _selo=_SELO_FONTE)
    if not _registro_selado(registro):
        raise ValueError(
            "fonte falsa barrada: registro local fabricado nao sela "
            "nem governa preco ou SLA, so o registro canonico padrao "
            "ou o ligado a autoridade real do nucleo pela integracao")
    try:
        atual = registro.atual()
    except LookupError as erro:
        raise ValueError("registro selado vazio, sem fonte publicada") from erro
    _validar_fonte_interna(atual)
    return FonteCanonicaSelada(registro, atual.versao, atual.hash(),
                               _selo=_SELO_FONTE)


def _fonte_do_selo(selada: FonteCanonicaSelada) -> FonteUnica:
    registro = selada._registro
    if not _registro_selado(registro):
        raise ValueError(
            "fonte falsa barrada: selo sem registro canonico ou "
            "selado por tras nao manda")
    try:
        atual = registro.atual()
    except LookupError as erro:
        raise ValueError("registro selado vazio, sem fonte publicada") from erro
    _validar_fonte_interna(atual)
    if atual.versao != selada._versao or atual.hash() != selada._hash:
        raise ValueError(
            f"fonte selada v{selada._versao} vencida, registro ja "
            f"esta na v{atual.versao}, selar de novo antes de usar")
    return atual


def _resolver_fonte(fonte: Any = None, registro_fonte: Any = None,
                    hash_esperado: Any = None) -> FonteUnica:
    """Resolve a fonte que manda, sem aceitar fonte fabricada.

    Padrao, sem argumento, e a fonte canonica viva de
    fonte_padrao(), lida na chamada. FonteUnica solta so passa
    igual a canonica vigente, mesmo hash. Registro so governa
    selado: o canonico padrao ou o ligado a autoridade real do
    nucleo pela integracao. Registro local fabricado, mesmo
    publicado na mao, de dict, de arquivo solto ou com
    autoridade declarada, nao governa preco nem SLA e barra
    nomeado. Objeto FonteCanonicaSelada vale reconferido contra
    o registro dele a cada leitura. Dict, mapa, texto, subclasse
    ou objeto solto e fonte falsa.
    """
    if isinstance(fonte, FonteCanonicaSelada):
        if registro_fonte is not None:
            raise ValueError("fonte selada e registro_fonte divergem, passar um so")
        resolvida = _fonte_do_selo(fonte)
        fonte = None
        registro_fonte = None
        if hash_esperado is not None:
            if not isinstance(hash_esperado, str) or not hash_esperado.strip():
                raise ValueError("hash_esperado deve ser texto nao vazio")
            if resolvida.hash() != hash_esperado.strip().lower():
                raise ValueError("hash da fonte diverge do hash_esperado informado")
        return resolvida
    if isinstance(registro_fonte, FonteCanonicaSelada):
        if fonte is not None:
            raise ValueError("fonte e registro selado divergem, passar um so")
        return _resolver_fonte(registro_fonte, hash_esperado=hash_esperado)
    if type(fonte) is FonteRegistry:
        if registro_fonte is not None and registro_fonte is not fonte:
            raise ValueError("fonte e registro_fonte divergem, passar um so")
        registro_fonte, fonte = fonte, None
    if hash_esperado is not None:
        if not isinstance(hash_esperado, str) or not hash_esperado.strip():
            raise ValueError("hash_esperado deve ser texto nao vazio")
        hash_esperado = hash_esperado.strip().lower()
    if fonte is not None:
        _validar_fonte_interna(fonte)
    if registro_fonte is not None:
        if type(registro_fonte) is not FonteRegistry:
            raise ValueError(
                "fonte falsa barrada: registro_fonte deve ser o "
                "registro canonico selado, dict ou mapa solto nao manda")
        if not _registro_selado(registro_fonte):
            raise ValueError(
                "fonte falsa barrada: registro local fabricado nao "
                "governa preco nem SLA, so o registro canonico "
                "padrao ou o ligado a autoridade real do nucleo "
                "pela integracao, sem registro vale o padrao canonico")
        try:
            atual = registro_fonte.atual()
        except LookupError as erro:
            raise ValueError(
                "registro_fonte vazio, sem fonte publicada") from erro
        _validar_fonte_interna(atual)
        if fonte is None:
            resolvida = atual
        else:
            if fonte.versao != atual.versao or fonte.hash() != atual.hash():
                raise ValueError(
                    "fonte falsa barrada: fonte diverge da atual do "
                    "registro selado, versao antiga ou outro conteudo "
                    "nao manda em preco nem SLA novo")
            resolvida = fonte
    elif fonte is not None:
        oficial = fonte_padrao().atual()
        if fonte.hash() != oficial.hash():
            raise ValueError(
                "fonte falsa barrada: fonte diferente da canonica "
                "nao manda solta, registro local fabricado tambem "
                "nao, so o registro canonico selado ou o da "
                "integracao com autoridade real")
        resolvida = fonte
    else:
        resolvida = fonte_padrao().atual()
    _validar_fonte_interna(resolvida)
    if hash_esperado is not None and resolvida.hash() != hash_esperado:
        raise ValueError("hash da fonte diverge do hash_esperado informado")
    return resolvida


def _sla_minutos_fonte(resolvida: FonteUnica, chave: str) -> Optional[int]:
    """SLA em minutos da fonte ja resolvida, None se ausente."""
    sla = resolvida.sla_minutos
    if isinstance(sla, Mapping):
        valor = sla.get(chave)
        if _eh_int(valor) and valor > 0:
            return valor
    return None


def _ofertas_fonte(resolvida: FonteUnica) -> dict[str, Optional[int]]:
    ofertas: dict[str, Optional[int]] = {}
    for nome in ("oferta_centavos", "downsell_centavos"):
        valor = getattr(resolvida, nome)
        ofertas[nome] = valor if _eh_int(valor) and valor > 0 else None
    return ofertas


def telefone_br_valido(telefone: Any) -> bool:
    """Aceita fixo ou movel BR com DDD, com ou sem codigo 55."""
    d = _digitos(telefone)
    if d.startswith("55") and len(d) in (12, 13):
        d = d[2:]
    if len(d) not in (10, 11):
        return False
    ddd = int(d[:2])
    if ddd < 11 or ddd > 99:
        return False
    if len(d) == 11 and d[2] != "9":
        return False
    return True


def email_valido(email: Any) -> bool:
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]{2,}", str(email or "").strip()))


def documento_valido(documento: Any) -> bool:
    """CPF ou CNPJ com digito verificador, nao so tamanho."""
    d = _digitos(documento)
    if len(d) not in (11, 14) or len(set(d)) == 1:
        return False
    if len(d) == 11:
        for pos, peso_inicial in ((9, 10), (10, 11)):
            soma = sum(int(d[i]) * (peso_inicial - i) for i in range(pos))
            resto = (soma * 10) % 11
            if (0 if resto == 10 else resto) != int(d[pos]):
                return False
        return True
    for pos in (12, 13):
        pesos = list(range(pos - 7, 1, -1)) + list(range(9, 1, -1))
        soma = sum(int(d[i]) * pesos[i] for i in range(pos))
        resto = soma % 11
        if (0 if resto < 2 else 11 - resto) != int(d[pos]):
            return False
    return True


class Nicho(str, Enum):
    PELICULA = "pelicula"
    REFRIGERACAO = "refrigeracao"
    OUTRO = "outro"


# ------------------------------------------------- item 4, onboarding
# Prontidao minima para liberar producao. Bloqueante real ausente ou
# invalido reprova sozinho, e mesmo com todos os bloqueantes o ok so
# sai quando a prontidao total atinge este piso.
PRONTIDAO_MINIMA_ONBOARDING_PCT = 75.0


@dataclass
class OnboardingComercial:
    empresa: str = ""
    responsavel: str = ""
    whatsapp: str = ""
    email: str = ""
    nicho: str = ""
    servicos: list[str] = field(default_factory=list)
    regioes: list[str] = field(default_factory=list)
    oferta: str = ""
    ticket_medio_centavos: Optional[int] = None
    logo_recebida: bool = False
    fotos_reais_recebidas: bool = False
    acessos: dict[str, bool] = field(default_factory=dict)  # instagram, google, meta
    horario_atendimento: str = ""
    endereco: str = ""
    cnpj_ou_cpf: str = ""
    forma_pagamento: str = ""
    # Oferta contratada amarrada a fonte, em centavos, e marcos do
    # SLA de inicio: contratacao e inicio efetivo do onboarding.
    oferta_centavos: Optional[int] = None
    contratado_em: Optional[datetime] = None
    inicio_onboarding_em: Optional[datetime] = None

    def como_dict(self) -> dict:
        dados = asdict(self)
        for campo in ("contratado_em", "inicio_onboarding_em"):
            valor = dados.get(campo)
            dados[campo] = valor.isoformat() if isinstance(valor, datetime) else valor
        return dados

    to_dict = como_dict

    @classmethod
    def de_dict(cls, dados: dict) -> "OnboardingComercial":
        dados = dict(dados or {})
        # Compatibilidade de leitura: ticket_medio antigo vinha em reais.
        # Converte uma unica vez na entrada, o campo vigente e centavos.
        if "ticket_medio_centavos" not in dados and "ticket_medio" in dados:
            legado = dados.pop("ticket_medio")
            if legado is None:
                dados["ticket_medio_centavos"] = None
            elif _eh_int(legado) or isinstance(legado, float):
                dados["ticket_medio_centavos"] = int(round(legado * 100))
            else:
                dados["ticket_medio_centavos"] = legado  # validacao reprova
        for campo in ("contratado_em", "inicio_onboarding_em"):
            if campo in dados and dados[campo] is not None:
                # Texto ISO vira datetime, texto invalido fica como
                # esta para a validacao reprovar nomeando o campo.
                dados[campo] = _momento_de_valor(dados[campo]) or dados[campo]
        campos = {f for f in cls.__dataclass_fields__}  # type: ignore[attr-defined]
        return cls(**{k: v for k, v in dados.items() if k in campos})

    from_dict = de_dict


# campo, rotulo, bloqueante real de producao
_CHECKLIST_ONBOARDING = [
    ("empresa", "nome da empresa", True),
    ("responsavel", "responsavel pela decisao", True),
    ("whatsapp", "WhatsApp comercial", True),
    ("nicho", "nicho", True),
    ("servicos", "servicos confirmados", True),
    ("regioes", "regioes atendidas", True),
    ("oferta", "oferta principal", True),
    ("logo_recebida", "logo real", True),
    ("fotos_reais_recebidas", "fotos reais", True),
    ("horario_atendimento", "horario de atendimento", False),
    ("endereco", "endereco para NAP", False),
    ("cnpj_ou_cpf", "cnpj ou cpf", False),
    ("forma_pagamento", "forma de pagamento", False),
]
_ACESSOS_ONBOARDING = ("instagram", "google", "meta")


def _campo_onboarding_valido(campo: str, valor: Any) -> bool:
    if campo in ("servicos", "regioes"):
        return (type(valor) is list and bool(valor)
                and all(type(v) is str and not _eh_placeholder(v)
                        for v in valor))
    if campo in ("empresa", "responsavel", "oferta",
                 "horario_atendimento", "endereco", "forma_pagamento"):
        return type(valor) is str and not _eh_placeholder(valor)
    if campo in ("logo_recebida", "fotos_reais_recebidas"):
        return valor is True
    if campo == "whatsapp":
        return telefone_br_valido(valor)
    if campo == "nicho":
        return _sem_acento(str(valor or "")) in {n.value for n in Nicho}
    if campo == "cnpj_ou_cpf":
        return documento_valido(valor)
    return bool(str(valor or "").strip())


def prazo_inicio_onboarding(contratado_em: datetime | str,
                            fonte: Any = None,
                            registro_fonte: Any = None,
                            hash_esperado: Any = None) -> datetime:
    """Prazo de inicio do onboarding pelo SLA da fonte viva.

    Le sla_minutos.onboarding_inicio da fonte resolvida na chamada,
    com a mesma barra do dinheiro contra fonte falsa. Fonte sem
    esse SLA levanta erro nomeado, prazo nao se inventa.
    """
    contratado = _momento_de_valor(contratado_em)
    if contratado is None:
        raise ValueError("contratado_em deve ser datetime ou texto ISO 8601")
    resolvida = _resolver_fonte(fonte, registro_fonte, hash_esperado)
    sla = _sla_minutos_fonte(resolvida, "onboarding_inicio")
    if sla is None:
        raise ValueError("fonte sem sla_minutos.onboarding_inicio valido")
    return contratado + timedelta(minutes=sla)


def status_sla_inicio_onboarding(dados: OnboardingComercial | dict,
                                 fonte: Any = None,
                                 agora: Optional[datetime] = None,
                                 registro_fonte: Any = None,
                                 hash_esperado: Any = None) -> dict:
    """Estado do SLA de inicio: prazo, violacao e minutos restantes.

    Fonte falsa levanta erro nomeado, igual ao dinheiro.
    """
    ob = dados if isinstance(dados, OnboardingComercial) else OnboardingComercial.de_dict(dados)
    contratado = _momento_de_valor(ob.contratado_em)
    inicio = _momento_de_valor(ob.inicio_onboarding_em)
    resolvida = _resolver_fonte(fonte, registro_fonte, hash_esperado)
    sla = _sla_minutos_fonte(resolvida, "onboarding_inicio")
    if contratado is None or sla is None:
        return {"sla_minutos": sla, "contratado_em": None,
                "prazo_inicio": None, "inicio_em": None,
                "iniciado": inicio is not None, "violado": None,
                "minutos_restantes": None}
    prazo = contratado + timedelta(minutes=sla)
    referencia = inicio or (_normalizar_momento(agora) if agora
                            else datetime.now(timezone.utc))
    return {"sla_minutos": sla, "contratado_em": contratado.isoformat(),
            "prazo_inicio": prazo.isoformat(),
            "inicio_em": inicio.isoformat() if inicio else None,
            "iniciado": inicio is not None,
            "violado": referencia > prazo,
            "minutos_restantes": int((prazo - referencia).total_seconds() // 60)}


def validar_onboarding(dados: OnboardingComercial | dict,
                       fonte: Any = None,
                       agora: Optional[datetime] = None,
                       registro_fonte: Any = None,
                       hash_esperado: Any = None,
                       ator: Any = "") -> ResultadoValidacao:
    """Valida onboarding estruturado, amarrado a fonte viva.

    Ok somente com todos os bloqueantes reais presentes e validos e
    prontidao total igual ou acima do piso minimo. A oferta
    contratada em centavos tem que ser a oferta ou o downsell da
    fonte lida na chamada, valor fora da fonte reprova nomeado. O
    inicio do onboarding tem que caber no SLA onboarding_inicio da
    mesma fonte, contado da contratacao. Valor presente mas
    invalido nao conta como cumprido e nao infla a prontidao. O que
    falta vira pendencia nomeada, nunca dado inventado. Fonte
    falsa, dict ou fabricada fora de registro, reprova como
    bloqueante nomeado, igual a barra do dinheiro.
    """
    try:
        resolvida = _resolver_fonte(fonte, registro_fonte, hash_esperado)
        erro_fonte = ""
    except ValueError as erro:
        resolvida = None
        erro_fonte = str(erro)
    ob = dados if isinstance(dados, OnboardingComercial) else OnboardingComercial.de_dict(dados)
    erros: list[str] = []
    avisos: list[str] = []
    pendencias: list[str] = []
    bloqueantes: list[str] = []
    cumpridos = 0
    # checklist + email + ticket + acessos + oferta da fonte +
    # contratacao + inicio dentro do SLA
    total = len(_CHECKLIST_ONBOARDING) + 2 + len(_ACESSOS_ONBOARDING) + 3
    if erro_fonte:
        pendencias.append("fonte unica valida, sem fonte falsa")
        bloqueantes.append("fonte unica valida, sem fonte falsa")
        erros.append(erro_fonte)
    if ator != "":
        verdade_ator = validar_ator(ator, "ator do onboarding")
        if not verdade_ator.ok:
            erros.extend(verdade_ator.erros)
            pendencias.append("ator do onboarding nomeado")
            bloqueantes.append("ator do onboarding nomeado")

    for campo, rotulo, bloqueante in _CHECKLIST_ONBOARDING:
        valor = getattr(ob, campo)
        if _campo_onboarding_valido(campo, valor):
            cumpridos += 1
            continue
        pendencias.append(rotulo)
        presente_bruto = bool(valor) and str(valor).strip() not in ("", "[]")
        if bloqueante:
            bloqueantes.append(rotulo)
            erros.append(f"bloqueante ausente ou invalido: {rotulo}")
        elif presente_bruto:
            erros.append(f"{rotulo} invalido")
        else:
            avisos.append(f"pendente nao bloqueante: {rotulo}")

    if ob.email and email_valido(ob.email):
        cumpridos += 1
    elif ob.email:
        erros.append("email invalido")
        pendencias.append("email valido")
    else:
        avisos.append("email nao informado")
        pendencias.append("email")

    if ob.ticket_medio_centavos is None:
        avisos.append("ticket medio nao confirmado, nao usar preco inventado")
        pendencias.append("ticket medio confirmado")
    elif _centavos_validos(ob.ticket_medio_centavos, minimo=1):
        cumpridos += 1
    else:
        erros.append("ticket medio deve ser centavos inteiros maiores que zero")
        pendencias.append("ticket medio confirmado em centavos")

    acessos = ob.acessos if isinstance(ob.acessos, dict) else {}
    if not isinstance(ob.acessos, dict):
        erros.append("acessos devem ser mapa de instagram, google e meta")
    else:
        extras = sorted(set(acessos) - set(_ACESSOS_ONBOARDING))
        if extras:
            erros.append("acesso fora do catalogo: " + ", ".join(map(str, extras)))
        if any(type(v) is not bool for v in acessos.values()):
            erros.append("acesso deve ser bool de verdade, nao texto nem numero")
    for acesso in _ACESSOS_ONBOARDING:
        if acessos.get(acesso) is True:
            cumpridos += 1
        else:
            rotulo = f"acesso {acesso}"
            pendencias.append(rotulo)
            bloqueantes.append(rotulo)
            erros.append(f"bloqueante ausente ou invalido: {rotulo}")

    # Oferta amarrada a fonte viva: oferta ou downsell, em centavos.
    ofertas = (_ofertas_fonte(resolvida) if resolvida is not None
               else {"oferta_centavos": None, "downsell_centavos": None})
    valores_fonte = {v for v in ofertas.values() if v is not None}
    rotulo_oferta = "oferta contratada amarrada a fonte"
    if ob.oferta_centavos is None:
        pendencias.append(rotulo_oferta)
        bloqueantes.append(rotulo_oferta)
        erros.append(f"bloqueante ausente ou invalido: {rotulo_oferta}")
    elif not _centavos_validos(ob.oferta_centavos, minimo=1):
        pendencias.append(rotulo_oferta)
        bloqueantes.append(rotulo_oferta)
        erros.append("oferta contratada deve ser centavos inteiros maiores que zero")
    elif not valores_fonte:
        pendencias.append(rotulo_oferta)
        bloqueantes.append(rotulo_oferta)
        if not erro_fonte:
            erros.append("fonte sem oferta_centavos valido para amarrar o onboarding")
    elif ob.oferta_centavos not in valores_fonte:
        pendencias.append(rotulo_oferta)
        bloqueantes.append(rotulo_oferta)
        erros.append(
            f"oferta contratada {ob.oferta_centavos} centavos diverge da "
            f"fonte, oferta {ofertas['oferta_centavos']} e downsell "
            f"{ofertas['downsell_centavos']} centavos")
    else:
        cumpridos += 1

    # Contratacao e inicio dentro do SLA onboarding_inicio da fonte.
    contratado = _momento_de_valor(ob.contratado_em)
    if contratado is None:
        rotulo = "data de contratacao para o SLA de inicio"
        pendencias.append(rotulo)
        bloqueantes.append(rotulo)
        erros.append(f"bloqueante ausente ou invalido: {rotulo}")
    else:
        cumpridos += 1
    sla_inicio = (_sla_minutos_fonte(resolvida, "onboarding_inicio")
                  if resolvida is not None else None)
    inicio = _momento_de_valor(ob.inicio_onboarding_em)
    if sla_inicio is None:
        rotulo = "SLA de inicio na fonte"
        pendencias.append(rotulo)
        bloqueantes.append(rotulo)
        # erro da fonte falsa ja nomeado na oferta, nao duplicar
        if not erro_fonte:
            erros.append("fonte sem sla_minutos.onboarding_inicio valido")
    elif contratado is None:
        pendencias.append("inicio do onboarding dentro do SLA")
    else:
        prazo = contratado + timedelta(minutes=sla_inicio)
        if inicio is not None:
            if inicio < contratado:
                pendencias.append("inicio do onboarding dentro do SLA")
                bloqueantes.append("inicio do onboarding dentro do SLA")
                erros.append("inicio do onboarding antes da contratacao")
            elif inicio > prazo:
                pendencias.append("inicio do onboarding dentro do SLA")
                bloqueantes.append("inicio do onboarding dentro do SLA")
                erros.append(
                    f"inicio do onboarding fora do SLA de {sla_inicio} "
                    f"minutos da fonte, prazo {prazo.isoformat()}")
            else:
                cumpridos += 1
        else:
            momento = _normalizar_momento(agora) if agora else datetime.now(timezone.utc)
            pendencias.append(
                f"inicio do onboarding ate {prazo.isoformat()} "
                f"(SLA de {sla_inicio} minutos da fonte)")
            if momento > prazo:
                bloqueantes.append("inicio do onboarding dentro do SLA")
                erros.append(
                    f"onboarding nao iniciado e SLA de {sla_inicio} "
                    f"minutos da fonte vencido em {prazo.isoformat()}")
            else:
                avisos.append("onboarding ainda nao iniciado, dentro do SLA da fonte")

    prontidao = round(100.0 * cumpridos / total, 1) if total else 0.0
    if not erros and prontidao < PRONTIDAO_MINIMA_ONBOARDING_PCT:
        erros.append(
            f"prontidao {prontidao}% abaixo da minima de "
            f"{PRONTIDAO_MINIMA_ONBOARDING_PCT}% para liberar producao")
    ok = not erros and prontidao >= PRONTIDAO_MINIMA_ONBOARDING_PCT
    return ResultadoValidacao(ok=ok, erros=erros, avisos=avisos,
                              pendencias=pendencias, prontidao_pct=prontidao,
                              bloqueantes=bloqueantes)


def validar_verdade_onboarding(dados: OnboardingComercial | dict,
                               ator: Any = "",
                               fonte: Any = None,
                               agora: Optional[datetime] = None,
                               registro_fonte: Any = None,
                               hash_esperado: Any = None) -> ResultadoValidacao:
    """Verdade do onboarding: placeholder nao conta como dado.

    Empresa teste, responsavel fulano, servico a definir, acesso
    em texto e ator placeholder reprovam nomeados, alem de toda a
    validacao normal amarrada a fonte selada.
    """
    return validar_onboarding(dados, fonte=fonte, agora=agora,
                              registro_fonte=registro_fonte,
                              hash_esperado=hash_esperado, ator=ator)


def proxima_acao_onboarding(dados: OnboardingComercial | dict,
                            fonte: Any = None,
                            agora: Optional[datetime] = None,
                            registro_fonte: Any = None,
                            hash_esperado: Any = None) -> str:
    r = validar_onboarding(dados, fonte=fonte, agora=agora,
                           registro_fonte=registro_fonte,
                           hash_esperado=hash_esperado)
    if r.ok and not r.pendencias:
        return "onboarding completo, liberar producao"
    erro_fonte = [e for e in r.erros if "fonte falsa" in e
                  or "fonte unica invalida" in e or "hash da fonte" in e]
    if erro_fonte:
        return "corrigir fonte antes de produzir: " + erro_fonte[0]
    if r.bloqueantes:
        return "pedir ao cliente: " + r.bloqueantes[0]
    if not r.ok and r.pendencias:
        return "completar prontidao minima, pedir ao cliente: " + r.pendencias[0]
    if r.erros:
        return "corrigir antes de produzir: " + r.erros[0]
    return "produzir com o confirmado e cobrar pendencia: " + r.pendencias[0]


# ------------------------------------------------- item 5, social
PILARES: dict[str, list[str]] = {
    Nicho.PELICULA.value: ["antes e depois real", "conforto termico e privacidade",
                           "protecao e seguranca", "bastidor da instalacao",
                           "duvida frequente respondida", "prova social autorizada"],
    Nicho.REFRIGERACAO.value: ["antes e depois real", "manutencao preventiva",
                               "economia e eficiencia", "bastidor do servico",
                               "duvida frequente respondida", "prova social autorizada"],
    Nicho.OUTRO.value: ["antes e depois real", "bastidor do servico",
                        "duvida frequente respondida", "prova social autorizada"],
}
_FORMATOS = ["reels curto", "carrossel", "foto com legenda util", "stories com enquete"]


@dataclass
class Pauta:
    nicho: str
    pilar: str
    formato: str
    gancho: str
    cta: str
    prova_necessaria: str
    semana: int = 1
    dia: int = 1

    def como_dict(self) -> dict:
        return asdict(self)

    to_dict = como_dict

    @classmethod
    def de_dict(cls, dados: dict) -> "Pauta":
        dados = dict(dados or {})
        campos = {f for f in cls.__dataclass_fields__}  # type: ignore[attr-defined]
        return cls(**{k: v for k, v in dados.items() if k in campos})

    from_dict = de_dict


def gerar_pautas(nicho: str, semanas: int = 4, por_semana: int = 3) -> list[Pauta]:
    """Calendario editorial deterministico, sem promessa de resultado."""
    chave = _sem_acento(nicho)
    if chave not in PILARES:
        raise ValueError("nicho fora do catalogo: pelicula, refrigeracao ou outro")
    if semanas < 1 or por_semana < 1 or por_semana > 7:
        raise ValueError("semanas >= 1 e por_semana entre 1 e 7")
    pilares = PILARES[chave]
    pautas: list[Pauta] = []
    i = 0
    for semana in range(1, semanas + 1):
        for dia in range(1, por_semana + 1):
            pilar = pilares[i % len(pilares)]
            pautas.append(Pauta(
                nicho=chave, pilar=pilar, formato=_FORMATOS[i % len(_FORMATOS)],
                gancho=f"{pilar}: mostrar o caso real, sem encenacao",
                cta="chamar no WhatsApp para orcamento com medida e bairro",
                prova_necessaria="foto ou video real autorizado do cliente",
                semana=semana, dia=dia))
            i += 1
    return pautas


def _divisao_centavos(total_centavos: int, quantidade: int) -> Optional[int]:
    if quantidade <= 0:
        return None
    return (total_centavos + quantidade // 2) // quantidade


@dataclass
class MetricaSocial:
    """Metrica de social ligada a dinheiro, nao so a alcance.

    Funil: alcance, clique, conversa, orcamento, fechamento, receita.
    Receita e custo em centavos inteiros.
    """
    alcance: int = 0
    salvamentos: int = 0
    compartilhamentos: int = 0
    cliques_whatsapp: int = 0
    conversas_iniciadas: int = 0
    orcamentos: int = 0
    fechamentos: int = 0
    receita_centavos: int = 0
    custo_centavos: int = 0

    def __post_init__(self) -> None:
        for campo in ("alcance", "salvamentos", "compartilhamentos",
                      "cliques_whatsapp", "conversas_iniciadas",
                      "orcamentos", "fechamentos",
                      "receita_centavos", "custo_centavos"):
            valor = getattr(self, campo)
            if not _eh_int(valor) or valor < 0:
                raise ValueError(f"{campo} deve ser inteiro maior ou igual a zero")

    def como_dict(self) -> dict:
        return asdict(self)

    to_dict = como_dict

    @classmethod
    def de_dict(cls, dados: dict) -> "MetricaSocial":
        dados = dict(dados or {})
        campos = {f for f in cls.__dataclass_fields__}  # type: ignore[attr-defined]
        return cls(**{k: v for k, v in dados.items() if k in campos})

    from_dict = de_dict

    def taxa_conversa_pct(self) -> float:
        return round(100.0 * self.conversas_iniciadas / self.alcance, 2) if self.alcance else 0.0

    def taxa_fechamento_pct(self) -> float:
        if not self.conversas_iniciadas:
            return 0.0
        return round(100.0 * self.fechamentos / self.conversas_iniciadas, 2)

    def custo_por_conversa_centavos(self) -> Optional[int]:
        return _divisao_centavos(self.custo_centavos, self.conversas_iniciadas)

    def custo_por_fechamento_centavos(self) -> Optional[int]:
        return _divisao_centavos(self.custo_centavos, self.fechamentos)

    def receita_por_conversa_centavos(self) -> Optional[int]:
        return _divisao_centavos(self.receita_centavos, self.conversas_iniciadas)

    def resultado_centavos(self) -> int:
        return self.receita_centavos - self.custo_centavos

    def retorno_sobre_custo_pct(self) -> Optional[float]:
        if not self.custo_centavos:
            return None
        return round(100.0 * self.receita_centavos / self.custo_centavos, 1)

    def roi_pct(self) -> Optional[float]:
        if not self.custo_centavos:
            return None
        return round(100.0 * self.resultado_centavos() / self.custo_centavos, 1)

    def validar_funil(self) -> ResultadoValidacao:
        erros, avisos = [], []
        if self.orcamentos > self.conversas_iniciadas:
            erros.append("orcamentos acima das conversas iniciadas, funil inconsistente")
        if self.fechamentos > self.orcamentos:
            erros.append("fechamentos acima dos orcamentos, funil inconsistente")
        if self.receita_centavos > 0 and self.fechamentos == 0:
            erros.append("receita sem fechamento registrado, funil inconsistente")
        if self.fechamentos > 0 and self.receita_centavos == 0:
            avisos.append("fechamento sem receita confirmada em centavos")
        if self.conversas_iniciadas > self.cliques_whatsapp and self.cliques_whatsapp:
            avisos.append("conversas acima dos cliques, conferir origem direta")
        if self.cliques_whatsapp > self.alcance and self.alcance:
            erros.append("cliques acima do alcance, funil inconsistente")
        if self.salvamentos + self.compartilhamentos > self.alcance and self.alcance:
            avisos.append("salvamentos e compartilhamentos acima do alcance, conferir origem")
        return ResultadoValidacao(ok=not erros, erros=erros, avisos=avisos,
                                  prontidao_pct=100.0 if not erros else 0.0)

    def avaliar(self) -> str:
        funil = self.validar_funil()
        if not funil.ok:
            return "metrica inconsistente, corrigir registro antes de concluir: " + funil.erros[0]
        if self.fechamentos > 0 and self.receita_centavos > self.custo_centavos:
            return "gerou dinheiro, repetir pilar e formato e escalar com teto"
        if self.fechamentos > 0:
            return ("gerou fechamento sem retorno sobre custo confirmado, "
                    "revisar custo e ticket antes de escalar")
        if self.conversas_iniciadas > 0:
            return ("gerou conversa sem fechamento registrado, acompanhar "
                    "o funil ate orcamento e fechamento")
        if self.alcance == 0:
            return "sem alcance registrado, nao concluir"
        if self.salvamentos + self.compartilhamentos > 0:
            return "gerou interesse sem conversa, reforcar CTA"
        return "sem sinal, trocar gancho na proxima pauta"


def validar_pauta(pauta: Any, ator: Any = "") -> ResultadoValidacao:
    """Pauta de verdade: pilar do nicho, formato e prova nomeados."""
    erros: list[str] = []
    if not isinstance(pauta, Pauta):
        return ResultadoValidacao(ok=False, erros=["pauta deve ser Pauta"])
    nicho = _sem_acento(_texto_limpo(pauta.nicho))
    if nicho not in PILARES:
        erros.append("pauta com nicho fora do catalogo")
    elif _texto_limpo(pauta.pilar) not in PILARES[nicho]:
        erros.append("pilar fora do catalogo do nicho")
    if _texto_limpo(pauta.formato) not in _FORMATOS:
        erros.append("formato fora do catalogo")
    for campo in ("gancho", "cta", "prova_necessaria"):
        if _eh_placeholder(getattr(pauta, campo)):
            erros.append(f"pauta sem {campo} de verdade")
    if not _eh_int(pauta.semana) or pauta.semana < 1:
        erros.append("semana da pauta deve ser inteiro >= 1")
    if not _eh_int(pauta.dia) or not (1 <= pauta.dia <= 7):
        erros.append("dia da pauta deve ser inteiro de 1 a 7")
    if ator != "":
        erros.extend(validar_ator(ator, "ator do social").erros)
    return ResultadoValidacao(ok=not erros, erros=erros,
                              prontidao_pct=100.0 if not erros else 0.0)


def deduplicar_pautas(pautas: Iterable[Pauta]) -> list[Pauta]:
    """Pauta parafraseada nao entra de novo no calendario."""
    vistas: set[tuple] = set()
    unicas: list[Pauta] = []
    for pauta in pautas:
        chave = (_sem_acento(_texto_limpo(pauta.nicho)),
                 impressao_parafrase(pauta.pilar),
                 impressao_parafrase(pauta.gancho))
        if chave in vistas:
            continue
        vistas.add(chave)
        unicas.append(pauta)
    return unicas


def validar_verdade_social(metrica: Any = None, prova: Any = None,
                           ator: Any = "") -> ResultadoValidacao:
    """Verdade do social: funil consistente, prova autorizada e ator."""
    erros: list[str] = []
    avisos: list[str] = []
    if metrica is not None:
        if not isinstance(metrica, MetricaSocial):
            erros.append("metrica social deve ser MetricaSocial")
        else:
            funil = metrica.validar_funil()
            erros.extend(funil.erros)
            avisos.extend(funil.avisos)
    if prova is not None:
        resultado = validar_prova(prova)
        erros.extend(resultado.erros)
        avisos.extend(resultado.avisos)
    if ator != "":
        erros.extend(validar_ator(ator, "ator do social").erros)
    if metrica is None and prova is None and ator == "":
        erros.append("nada para validar no social")
    return ResultadoValidacao(ok=not erros, erros=erros, avisos=avisos,
                              prontidao_pct=100.0 if not erros else 0.0)


@dataclass
class ProvaColetada:
    tipo: str  # antes_depois, depoimento, bastidor, avaliacao_google
    autorizada: bool = False
    arquivo_ou_link: str = ""
    servico: str = ""
    data: str = ""
    cliente_id: str = ""
    hash_conteudo: str = ""

    def como_dict(self) -> dict:
        return asdict(self)

    to_dict = como_dict

    @classmethod
    def de_dict(cls, dados: dict) -> "ProvaColetada":
        dados = dict(dados or {})
        campos = {f for f in cls.__dataclass_fields__}  # type: ignore[attr-defined]
        return cls(**{k: v for k, v in dados.items() if k in campos})

    from_dict = de_dict


def hash_conteudo_prova(conteudo: Any) -> str:
    """SHA-256 do conteudo real da prova, bytes ou texto utf-8."""
    if type(conteudo) is str:
        dados = conteudo.encode("utf-8")
    elif isinstance(conteudo, (bytes, bytearray, memoryview)):
        dados = bytes(conteudo)
    else:
        raise ValueError("conteudo da prova deve ser bytes ou texto")
    if not dados:
        raise ValueError("conteudo da prova vazio nao tem hash de verdade")
    return hashlib.sha256(dados).hexdigest()


_ASSINATURAS_PROVA = {
    ".jpg": (b"\xff\xd8\xff",), ".jpeg": (b"\xff\xd8\xff",),
    ".png": (b"\x89PNG\r\n\x1a\n",), ".gif": (b"GIF87a", b"GIF89a"),
    ".pdf": (b"%PDF-",), ".mp4": (b"ftyp",),
    ".webp": (b"RIFF",),
}


def _extensao_prova(arquivo: str) -> str:
    caminho = urlsplit(arquivo).path if "://" in arquivo else arquivo
    nome = caminho.rstrip("/").rsplit("/", 1)[-1].lower()
    return "." + nome.rsplit(".", 1)[-1] if "." in nome else ""


def verificar_prova_conteudo(prova: ProvaColetada,
                             conteudo: Any = None,
                             caminho: Any = None,
                             hash_esperado: Any = None,
                             ator: Any = "") -> ResultadoValidacao:
    """Confere arquivo e hash da prova contra o conteudo real.

    Com conteudo em bytes ou texto, ou caminho local para ler,
    calcula o SHA-256 e compara com hash_conteudo da prova e com
    hash_esperado quando dado. Extensao conhecida tem que bater
    com a assinatura do arquivo, jpg que e texto reprova. Sem
    conteudo nem caminho nao ha conferencia, reprova nomeado em
    vez de fingir que o link prova o arquivo. Leitura local so
    do caminho que quem chama passou, com teto de tamanho.
    """
    erros: list[str] = []
    avisos: list[str] = []
    base = validar_prova(prova)
    erros.extend(base.erros)
    avisos.extend(base.avisos)
    if ator != "":
        erros.extend(validar_ator(ator, "ator da prova").erros)
    dados: Optional[bytes] = None
    if conteudo is not None and caminho is not None:
        erros.append("passar conteudo ou caminho, nao os dois")
    elif caminho is not None:
        try:
            arquivo = Path(caminho)
            if not arquivo.is_file():
                erros.append("arquivo da prova nao existe no caminho dado")
            elif arquivo.stat().st_size == 0:
                erros.append("arquivo da prova vazio")
            elif arquivo.stat().st_size > 64 * 1024 * 1024:
                erros.append("arquivo da prova acima de 64 MB, conferir fora")
            else:
                dados = arquivo.read_bytes()
        except (OSError, TypeError, ValueError) as erro:
            erros.append(f"arquivo da prova ilegivel: {erro}")
    elif conteudo is not None:
        if type(conteudo) is str:
            dados = conteudo.encode("utf-8")
        elif isinstance(conteudo, (bytes, bytearray, memoryview)):
            dados = bytes(conteudo)
        else:
            erros.append("conteudo da prova deve ser bytes ou texto")
    else:
        erros.append(
            "sem conteudo nem caminho nao da para conferir hash da "
            "prova, link sozinho nao prova arquivo")
    declarado = _texto_limpo(getattr(prova, "hash_conteudo", "")).lower()
    esperado = _texto_limpo(hash_esperado).lower() if hash_esperado else ""
    for rotulo, valor in (("hash_conteudo da prova", declarado),
                          ("hash_esperado", esperado)):
        if valor and not re.fullmatch(r"[0-9a-f]{64}", valor):
            erros.append(f"{rotulo} deve ser SHA-256 de 64 hexadecimais")
    if dados is not None:
        if not dados:
            erros.append("conteudo da prova vazio")
        else:
            calculado = hashlib.sha256(dados).hexdigest()
            if declarado and calculado != declarado:
                erros.append("hash do conteudo diverge do hash_conteudo da prova")
            if esperado and calculado != esperado:
                erros.append("hash do conteudo diverge do hash_esperado")
            if not declarado and not esperado:
                avisos.append(
                    f"hash calculado {calculado}, gravar na prova "
                    "para a proxima conferencia")
            extensao = _extensao_prova(_texto_limpo(prova.arquivo_ou_link))
            assinaturas = _ASSINATURAS_PROVA.get(extensao)
            if assinaturas:
                if extensao == ".mp4":
                    confere = dados[4:8] == b"ftyp"
                elif extensao == ".webp":
                    confere = dados[:4] == b"RIFF" and dados[8:12] == b"WEBP"
                else:
                    confere = any(dados.startswith(a) for a in assinaturas)
                if not confere:
                    erros.append(
                        f"conteudo nao bate com a extensao {extensao} "
                        "da prova, arquivo trocado ou fingido")
    return ResultadoValidacao(ok=not erros, erros=erros, avisos=avisos,
                              prontidao_pct=100.0 if not erros else 0.0)


def validar_prova(prova: ProvaColetada, ator: Any = "",
                  agora: Optional[datetime] = None,
                  conteudo: Any = None) -> ResultadoValidacao:
    erros, avisos = [], []
    if not isinstance(prova, ProvaColetada):
        return ResultadoValidacao(ok=False, erros=["prova deve ser ProvaColetada"])
    if prova.tipo not in {"antes_depois", "depoimento", "bastidor", "avaliacao_google"}:
        erros.append("tipo de prova fora do catalogo")
    if not _id_valido(prova.cliente_id):
        erros.append("prova sem cliente_id valido, coleta unica exige dono do dado")
    if prova.autorizada is not True:
        erros.append("prova sem autorizacao do cliente, nao publicar")
    arquivo = _texto_limpo(prova.arquivo_ou_link)
    if not arquivo or _eh_placeholder(arquivo):
        erros.append("prova sem arquivo ou link de verdade")
    elif "://" in arquivo and not arquivo.lower().startswith("https://"):
        erros.append("link da prova deve ser https")
    if prova.data:
        momento = _momento_de_valor(prova.data)
        if momento is None or type(prova.data) is not str:
            erros.append("data da prova fora do ISO 8601")
        else:
            referencia = (_normalizar_momento(agora) if agora
                          else datetime.now(timezone.utc))
            if momento.date() > referencia.date():
                erros.append("data da prova no futuro, prova ainda nao existe")
    declarado = _texto_limpo(prova.hash_conteudo).lower()
    if declarado and not re.fullmatch(r"[0-9a-f]{64}", declarado):
        avisos.append(
            "hash_conteudo fora do SHA-256 de 64 hexadecimais, "
            "conferir com verificar_prova_conteudo")
    if not _texto_limpo(prova.servico) or _eh_placeholder(prova.servico):
        avisos.append("servico da prova nao identificado")
    if ator != "":
        erros.extend(validar_ator(ator, "ator da prova").erros)
    if conteudo is not None:
        conferencia = verificar_prova_conteudo(prova, conteudo=conteudo)
        # validar_prova ja nomeou os erros dela, so soma conferencia
        for erro in conferencia.erros:
            if erro not in erros and "sem conteudo" not in erro:
                erros.append(erro)
    return ResultadoValidacao(ok=not erros, erros=erros, avisos=avisos,
                              prontidao_pct=100.0 if not erros else 0.0)


def _normalizar_arquivo_prova(valor: str) -> str:
    """Mesmo arquivo com roupa diferente e a mesma prova.

    Esquema, www, porta padrao, caixa, barra repetida, indice,
    fragmento e parametro de rastreio nao criam prova nova.
    """
    texto = unquote(str(valor or "").strip())
    if "://" in texto:
        partes = urlsplit(texto)
        host = (partes.hostname or "").lower()
        if host.startswith("www."):
            host = host[4:]
        porta = partes.port
        if porta in (80, 443):
            porta = None
        caminho = re.sub(r"/+", "/", partes.path or "/").lower()
        caminho = re.sub(r"/index\.(?:html?|php)$", "", caminho)
        parametros = []
        for par in partes.query.split("&"):
            if not par:
                continue
            chave = par.split("=", 1)[0].lower()
            if chave.startswith("utm_") or chave in {
                    "fbclid", "gclid", "igshid", "ref", "source"}:
                continue
            parametros.append(par.lower())
        base = host + (f":{porta}" if porta else "") + caminho.rstrip("/")
        return base + (("?" + "&".join(sorted(parametros)))
                       if parametros else "")
    texto = texto.split("#", 1)[0].lower()
    if "?" in texto:
        base, query = texto.split("?", 1)
        parametros = [q for q in query.split("&")
                      if q and not q.startswith("utm_")]
        texto = base + (("?" + "&".join(sorted(parametros)))
                        if parametros else "")
    return re.sub(r"/+", "/", texto).rstrip("/")


class ColetaUnicaProvas:
    """Coleta unica de prova, deduplicada por cliente.

    A mesma prova do mesmo cliente entra uma vez so, seja pelo arquivo
    ou link normalizado, seja pelo hash do conteudo. Arquivo igual de
    outro cliente e prova de outro dono e entra normalmente.
    """

    def __init__(self) -> None:
        self._provas: list[ProvaColetada] = []
        self._chaves: set[tuple[str, str, str]] = set()

    def _chaves_da_prova(self, prova: ProvaColetada) -> list[tuple[str, str, str]]:
        cliente = str(prova.cliente_id).strip()
        chaves = [(cliente, "arquivo", _normalizar_arquivo_prova(prova.arquivo_ou_link))]
        if str(prova.hash_conteudo or "").strip():
            chaves.append((cliente, "hash", str(prova.hash_conteudo).strip().lower()))
        return chaves

    def registrar(self, prova: ProvaColetada,
                  conteudo: Any = None) -> bool:
        """Retorna False quando a prova ja foi coletada para o cliente.

        Com conteudo, hash e assinatura conferem antes de coletar.
        """
        validacao = validar_prova(prova, conteudo=conteudo)
        if not validacao.ok:
            raise ValueError("; ".join(validacao.erros))
        chaves = self._chaves_da_prova(prova)
        if any(chave in self._chaves for chave in chaves):
            return False
        self._chaves.update(chaves)
        self._provas.append(prova)
        return True

    def registrar_lote(self, provas: Iterable[ProvaColetada]) -> dict:
        aceitas = duplicadas = 0
        for prova in provas:
            if self.registrar(prova):
                aceitas += 1
            else:
                duplicadas += 1
        return {"aceitas": aceitas, "duplicadas": duplicadas}

    def listar(self, cliente_id: str = "") -> list[ProvaColetada]:
        if not cliente_id:
            return list(self._provas)
        return [p for p in self._provas if p.cliente_id == cliente_id]

    def resumo(self, cliente_id: str = "") -> dict:
        itens = self.listar(cliente_id)
        por_tipo: dict[str, int] = {}
        for prova in itens:
            por_tipo[prova.tipo] = por_tipo.get(prova.tipo, 0) + 1
        return {"cliente_id": cliente_id or None, "total": len(itens),
                "por_tipo": por_tipo,
                "autorizadas": sum(1 for p in itens if p.autorizada)}

    def como_dict(self) -> dict:
        return {"provas": [p.como_dict() for p in self._provas]}

    to_dict = como_dict

    @classmethod
    def de_dict(cls, dados: dict) -> "ColetaUnicaProvas":
        """Volta do dict registrando de novo, dedup vale no retorno."""
        coleta = cls()
        for item in (dados or {}).get("provas", []):
            coleta.registrar(ProvaColetada.de_dict(item))
        return coleta

    from_dict = de_dict


# ------------------------------------------------- item 6, SEO e GEO
def _normalizar_nap(valor: str) -> str:
    return re.sub(r"\s+", " ", _sem_acento(valor)).strip(" .,;-")


def validar_nap(fontes: dict[str, dict]) -> ResultadoValidacao:
    """NAP consistente entre fontes, ex.: site, google, instagram."""
    erros, avisos = [], []
    if len(fontes) < 2:
        return ResultadoValidacao(ok=False, erros=["NAP exige pelo menos 2 fontes para comparar"])
    for campo in ("nome", "endereco", "telefone"):
        valores = {}
        for fonte, dados in fontes.items():
            bruto = str((dados or {}).get(campo, "")).strip()
            if not bruto:
                avisos.append(f"{campo} ausente em {fonte}")
                continue
            valores[fonte] = _digitos(bruto)[-11:] if campo == "telefone" else _normalizar_nap(bruto)
        distintos = set(valores.values())
        if len(distintos) > 1:
            erros.append(f"NAP divergente em {campo}: " + ", ".join(f"{f}={v}" for f, v in valores.items()))
    return ResultadoValidacao(ok=not erros, erros=erros, avisos=avisos,
                              prontidao_pct=100.0 if not erros else 0.0)


def _numero_schema(valor: Any) -> Optional[float]:
    if isinstance(valor, bool):
        return None
    if isinstance(valor, (int, float)):
        return float(valor)
    if isinstance(valor, str) and re.fullmatch(r"\d+(?:[.,]\d+)?", valor.strip()):
        return float(valor.strip().replace(",", "."))
    return None


def _review_count_valido(valor: Any) -> bool:
    if _eh_int(valor):
        return valor > 0
    if isinstance(valor, str) and re.fullmatch(r"\d+", valor.strip()):
        return int(valor.strip()) > 0
    return False


def _fonte_da_nota(dados: dict, nota: dict) -> str:
    for candidato in (nota.get("fonte"), nota.get("source"),
                      dados.get("fonte_nota"), dados.get("fonteNota")):
        if isinstance(candidato, str) and candidato.strip():
            return candidato.strip()
    same_as = dados.get("sameAs") or []
    if isinstance(same_as, str):
        same_as = [same_as]
    for link in same_as if isinstance(same_as, list) else []:
        if isinstance(link, str) and ("google." in link or "maps." in link):
            return link.strip()
    return ""


def validar_schema(dados: dict) -> ResultadoValidacao:
    """Schema LocalBusiness minimo, sem dado fingido.

    Nota de avaliacao so entra com ratingValue dentro da escala,
    reviewCount inteiro positivo e fonte nomeada da nota. Nota sem
    fonte ou sem contagem valida reprova como risco de nota fingida.
    """
    dados = dados or {}
    erros, avisos = [], []
    tipo = str(dados.get("@type", ""))
    if "LocalBusiness" not in tipo and tipo not in {"HomeAndConstructionBusiness", "ProfessionalService"}:
        erros.append("@type deve ser LocalBusiness ou subtipo")
    for campo in ("name", "telephone", "address", "url"):
        if not dados.get(campo):
            erros.append(f"schema sem {campo}")
    tel = str(dados.get("telephone", ""))
    if tel and not telefone_br_valido(tel):
        erros.append("telephone do schema invalido")
    url = str(dados.get("url", ""))
    if url and not url.startswith("https://"):
        erros.append("url do schema sem https")
    if not dados.get("areaServed"):
        avisos.append("schema sem areaServed")
    if not dados.get("openingHours"):
        avisos.append("schema sem openingHours")

    nota = dados.get("aggregateRating")
    if nota is not None:
        if not isinstance(nota, dict):
            erros.append("aggregateRating deve ser objeto com ratingValue, reviewCount e fonte")
        else:
            valor = _numero_schema(nota.get("ratingValue"))
            melhor = _numero_schema(nota.get("bestRating", 5))
            pior = _numero_schema(nota.get("worstRating", 1))
            if valor is None:
                erros.append("aggregateRating sem ratingValue numerico")
            elif melhor is None or pior is None or not (pior <= valor <= melhor) or valor <= 0:
                erros.append("ratingValue fora da escala declarada")
            if not _review_count_valido(nota.get("reviewCount")):
                erros.append("aggregateRating exige reviewCount inteiro positivo")
            fonte = _fonte_da_nota(dados, nota)
            if not fonte:
                erros.append("aggregateRating exige fonte da nota, risco de nota fingida")
            elif "://" in fonte and not fonte.startswith("https://"):
                erros.append("fonte da nota deve ser https ou nome da fonte")
    return ResultadoValidacao(ok=not erros, erros=erros, avisos=avisos,
                              prontidao_pct=100.0 if not erros else 0.0)


def validar_robots(texto: str, sitemap_esperado: str = "") -> ResultadoValidacao:
    erros, avisos = [], []
    linhas = [l.strip() for l in (texto or "").splitlines() if l.strip() and not l.strip().startswith("#")]
    if not linhas:
        return ResultadoValidacao(ok=False, erros=["robots.txt vazio ou ausente"])
    bloqueia_tudo = any(re.fullmatch(r"(?i)disallow:\s*/", l) for l in linhas)
    if bloqueia_tudo:
        erros.append("robots bloqueia o site inteiro com Disallow: /")
    sitemaps = [l.split(":", 1)[1].strip() for l in linhas if l.lower().startswith("sitemap:")]
    if not sitemaps:
        avisos.append("robots sem linha Sitemap")
    if sitemap_esperado and sitemap_esperado not in sitemaps:
        erros.append("sitemap esperado nao declarado no robots")
    return ResultadoValidacao(ok=not erros, erros=erros, avisos=avisos,
                              prontidao_pct=100.0 if not erros else 0.0)


def validar_canonical(html_ou_url: str, url_esperada: str) -> ResultadoValidacao:
    texto = html_ou_url or ""
    m = re.search(r'(?i)<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)["\']', texto)
    if not m:
        m = re.search(r'(?i)<link[^>]+href=["\']([^"\']+)["\'][^>]+rel=["\']canonical["\']', texto)
    canonical = m.group(1).strip() if m else texto.strip()
    erros = []
    if not canonical.startswith("https://"):
        erros.append("canonical ausente ou sem https")
    elif canonical.rstrip("/") != url_esperada.rstrip("/"):
        erros.append(f"canonical diverge do esperado: {canonical}")
    return ResultadoValidacao(ok=not erros, erros=erros,
                              prontidao_pct=100.0 if not erros else 0.0)


@dataclass
class RodadaGEO:
    prompt: str
    motor: str  # ex.: chatgpt, gemini, perplexity, google_ai
    citado: bool
    posicao: Optional[int] = None
    concorrentes_citados: list[str] = field(default_factory=list)
    data: str = ""
    cliente_id: str = ""

    def como_dict(self) -> dict:
        return asdict(self)

    to_dict = como_dict

    @classmethod
    def de_dict(cls, dados: dict,
                agora: Optional[datetime] = None) -> "RodadaGEO":
        """Volta estrita do dict: campo desconhecido ou ausente,
        tipo errado, cliente vazio e data futura reprovam nomeados.
        Devolve a rodada ja normalizada, motor canonico incluido.
        """
        if not isinstance(dados, dict):
            raise ValueError("rodada GEO deve ser objeto dict")
        campos = {f for f in cls.__dataclass_fields__}  # type: ignore[attr-defined]
        desconhecidos = sorted(set(dados) - campos)
        if desconhecidos:
            raise ValueError(
                "rodada GEO com campo desconhecido: "
                + ", ".join(desconhecidos))
        obrigatorios = ("prompt", "motor", "citado", "cliente_id")
        ausentes = [c for c in obrigatorios if c not in dados]
        if ausentes:
            raise ValueError(
                "rodada GEO sem campo obrigatorio: " + ", ".join(ausentes))
        return _validar_e_normalizar_rodada_geo(cls(**dados), agora)

    from_dict = de_dict


_MOTORES_GEO_ALIAS = {
    "chat_gpt": "chatgpt",
    "googleai": "google_ai",
    "ai_overview": "google_ai",
    "ai_overviews": "google_ai",
    "google_ai_overview": "google_ai",
    "google_ai_overviews": "google_ai",
    "perplexity_ai": "perplexity",
    "gemini_ai": "gemini",
    "claude_ai": "claude",
    "microsoft_copilot": "copilot",
    "bing_copilot": "copilot",
    "chatgpt_search": "chatgpt",
    "openai": "chatgpt",
    "open_ai": "chatgpt",
    "google_ai_mode": "google_ai",
    "modo_ia_google": "google_ai",
    "meta_ai": "meta_ai",
    "grok_ai": "grok",
    "deepseek_ai": "deepseek",
}

# Catalogo fechado de motores GEO. Motor fora daqui nao vira balde
# novo no painel nem infla denominador: rejeita nomeado ou vai
# para a quarentena nomeada, fora de por_motor e da taxa.
MOTORES_GEO_CONHECIDOS = frozenset({
    "chatgpt", "gemini", "perplexity", "google_ai", "claude",
    "copilot", "meta_ai", "grok", "deepseek",
})


def normalizar_motor_geo(motor: Any) -> str:
    """Motor canonico: caixa, acento, espaco, hifen e sublinhado
    nao criam motor novo. Chat GPT, chat-gpt e CHATGPT sao o
    mesmo motor chatgpt, Google AI e google_ai sao google_ai.
    """
    if type(motor) is not str:
        raise ValueError("motor da rodada GEO deve ser texto")
    canonico = re.sub(r"[^a-z0-9]+", "_", _sem_acento(motor)).strip("_")
    if not canonico:
        raise ValueError("motor da rodada GEO e obrigatorio")
    canonico = _MOTORES_GEO_ALIAS.get(canonico, canonico)
    if canonico not in MOTORES_GEO_CONHECIDOS:
        raise ValueError(
            f"motor GEO desconhecido: {motor!r}, fora do catalogo "
            f"{sorted(MOTORES_GEO_CONHECIDOS)}, nao vira balde novo, "
            "rejeitar ou quarentenar nomeado")
    return canonico


_SUFIXOS_EMPRESA = {
    "ltda", "me", "epp", "eireli", "sa", "s", "a", "cia", "inc",
    "comercio", "servicos", "solucoes",
}
_GRAFIAS_CONCORRENTE = {
    "peliculas": "pelicula", "insulfilm": "pelicula",
    "insul": "pelicula", "film": "pelicula",
    "sta": "santa", "sto": "santo", "jr": "junior",
    "condicionado": "condicionado", "climatizacao": "refrigeracao",
    "refrigeracoes": "refrigeracao",
}


def normalizar_concorrente_geo(nome: Any) -> str:
    """Chave canonica do concorrente, grafia nao cria concorrente.

    Acento, caixa, pontuacao, sufixo juridico, plural, ph e y e
    grafia conhecida de nicho caem na mesma chave: Peliculas BH
    LTDA, pelicula bh e Insulfilm BH sao o mesmo concorrente.
    """
    texto = _sem_acento(_texto_limpo(nome))
    texto = texto.replace("&", " e ")
    texto = re.sub(r"[^a-z0-9]+", " ", texto)
    palavras = []
    for palavra in texto.split():
        palavra = palavra.replace("ph", "f").replace("y", "i")
        palavra = _GRAFIAS_CONCORRENTE.get(palavra, palavra)
        if palavra in _SUFIXOS_EMPRESA:
            continue
        if len(palavra) > 3 and palavra.endswith("s"):
            palavra = palavra[:-1]
            palavra = _GRAFIAS_CONCORRENTE.get(palavra, palavra)
        palavras.append(palavra)
    # insul film vira pelicula pelicula, colapsa repeticao seguida
    colapsadas: list[str] = []
    for palavra in palavras:
        if not colapsadas or colapsadas[-1] != palavra:
            colapsadas.append(palavra)
    return " ".join(colapsadas)


def validar_verdade_geo(rodada: Any, ator: Any = "",
                        agora: Optional[datetime] = None) -> ResultadoValidacao:
    """Verdade da rodada GEO sem registrar: motor, cliente e ator."""
    erros: list[str] = []
    try:
        _validar_e_normalizar_rodada_geo(rodada, agora)
    except (ValueError, TypeError, AttributeError) as erro:
        erros.append(str(erro))
    if ator != "":
        erros.extend(validar_ator(ator, "ator do GEO").erros)
    return ResultadoValidacao(ok=not erros, erros=erros,
                              prontidao_pct=100.0 if not erros else 0.0)


def _texto_geo(valor: Any, campo: str) -> str:
    if type(valor) is not str:
        raise ValueError(f"{campo} da rodada GEO deve ser texto")
    texto = re.sub(r"\s+", " ", valor).strip()
    if not texto:
        raise ValueError(f"{campo} da rodada GEO e obrigatorio")
    return texto


def _data_geo(valor: Any, agora: Optional[datetime]) -> str:
    """Data ISO estrita, nunca futura, normalizada para o dia."""
    if type(valor) is not str:
        raise ValueError("data da rodada GEO deve ser texto ISO 8601")
    texto = valor.strip()
    if not texto:
        return ""
    if not re.fullmatch(
            r"\d{4}-\d{2}-\d{2}"
            r"(?:[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?"
            r"(?:Z|[+-]\d{2}:?\d{2})?)?", texto):
        raise ValueError("data da rodada GEO fora do ISO 8601")
    momento = _momento_de_valor(texto)
    if momento is None:
        raise ValueError("data da rodada GEO fora do ISO 8601")
    referencia = (_normalizar_momento(agora) if agora is not None
                  else datetime.now(timezone.utc))
    if "T" in texto or " " in texto:
        if momento > referencia:
            raise ValueError(
                f"data da rodada GEO no futuro: {texto}, "
                "medicao futura nao entra")
    elif momento.date() > referencia.date():
        raise ValueError(
            f"data da rodada GEO no futuro: {texto}, "
            "medicao futura nao entra")
    return momento.date().isoformat()


def _validar_e_normalizar_rodada_geo(
        rodada: RodadaGEO,
        agora: Optional[datetime] = None) -> RodadaGEO:
    """Tipo estrito e normalizacao, sem coerces silenciosos.

    Cliente e obrigatorio. Citado so bool de verdade, 1 e texto
    reprovam. Posicao so inteiro de verdade ou None, e so com
    citado. Concorrentes so lista de textos nao vazios. Data
    futura reprova. Motor sai canonico.
    """
    if not isinstance(rodada, RodadaGEO):
        raise ValueError("rodada GEO deve ser RodadaGEO")
    prompt = _texto_geo(rodada.prompt, "prompt")
    motor = normalizar_motor_geo(rodada.motor)
    cliente_id = _texto_geo(rodada.cliente_id, "cliente_id")
    if not _id_valido(cliente_id):
        raise ValueError("cliente_id da rodada GEO invalido ou placeholder")
    if type(rodada.citado) is not bool:
        raise ValueError("citado da rodada GEO deve ser bool, tipo estrito")
    if rodada.posicao is not None and not _eh_int(rodada.posicao):
        raise ValueError(
            "posicao da rodada GEO deve ser inteiro ou None, tipo estrito")
    if rodada.citado and rodada.posicao is not None and rodada.posicao < 1:
        raise ValueError("posicao da rodada GEO deve ser >= 1")
    if not rodada.citado and rodada.posicao is not None:
        raise ValueError(
            "posicao sem citado e conflito na rodada GEO, "
            "quem nao foi citado nao tem posicao")
    if type(rodada.concorrentes_citados) is not list:
        raise ValueError(
            "concorrentes_citados da rodada GEO deve ser lista de textos")
    concorrentes: list[str] = []
    vistos: set[str] = set()
    for concorrente in rodada.concorrentes_citados:
        nome = _texto_geo(concorrente, "concorrente citado")
        if _eh_placeholder(nome):
            raise ValueError("concorrente citado placeholder nao e medicao")
        chave = normalizar_concorrente_geo(nome)
        if not chave:
            raise ValueError("concorrente citado sem nome de verdade")
        if chave not in vistos:
            vistos.add(chave)
            concorrentes.append(nome)
    return RodadaGEO(
        prompt=prompt, motor=motor, citado=rodada.citado,
        posicao=rodada.posicao, concorrentes_citados=concorrentes,
        data=_data_geo(rodada.data, agora), cliente_id=cliente_id)


def _conteudo_rodada_geo(rodada: RodadaGEO) -> tuple:
    return (rodada.citado, rodada.posicao, tuple(sorted(
        normalizar_concorrente_geo(c)
        for c in rodada.concorrentes_citados)))


def _chave_rodada_geo(rodada: RodadaGEO) -> tuple:
    """Identidade da rodada normalizada para dedup e conflito.

    Com data, a rodada e cliente, prompt, motor e dia. Sem data,
    so conteudo identico normalizado e a mesma rodada. Dia
    diferente ou outro cliente e rodada nova de verdade.
    """
    impressao = impressao_parafrase(rodada.prompt)
    base = (rodada.cliente_id,
            impressao or (re.sub(
                r"\s+", " ", _sem_acento(rodada.prompt)).strip(),),
            rodada.motor)
    if rodada.data:
        return base + ("data", rodada.data)
    return base + ("conteudo",) + _conteudo_rodada_geo(rodada)


class PainelPromptsGEO:
    """Registro de rodadas de prompts, sem promessa de citacao em IA.

    Rodada identica nao entra de novo nem infla a taxa de citacao,
    registrar devolve a ja registrada. Mesmo cliente, prompt, motor
    e dia com citado, posicao ou concorrentes divergentes e
    conflito nomeado: levanta erro, nao sobrescreve a medicao
    registrada nem aceita a divergente em silencio.
    """

    def __init__(self) -> None:
        self.rodadas: list[RodadaGEO] = []
        self._chaves: dict[tuple, RodadaGEO] = {}
        self.quarentena: list[dict] = []

    def registrar_com_quarentena(
            self, rodada: RodadaGEO,
            agora: Optional[datetime] = None) -> dict:
        """Motor desconhecido vai para quarentena, nao para balde.

        Devolve status registrado ou quarentena com motivo. A
        rodada quarentenada nao entra em rodadas, por_motor nem
        na taxa de citacao, e fica nomeada para revisao humana
        decidir se o motor entra no catalogo.
        """
        try:
            registrada = self.registrar(rodada, agora=agora)
        except ValueError as erro:
            if "motor GEO desconhecido" not in str(erro):
                raise
            item = {"motor_bruto": getattr(rodada, "motor", None),
                    "prompt": getattr(rodada, "prompt", None),
                    "cliente_id": getattr(rodada, "cliente_id", None),
                    "motivo": str(erro), "status": "quarentena"}
            if item not in self.quarentena:
                self.quarentena.append(item)
            return item
        return {"status": "registrado", "rodada": registrada}

    def registrar(self, rodada: RodadaGEO,
                  agora: Optional[datetime] = None) -> RodadaGEO:
        normalizada = _validar_e_normalizar_rodada_geo(rodada, agora)
        chave = _chave_rodada_geo(normalizada)
        existente = self._chaves.get(chave)
        if existente is not None:
            if _conteudo_rodada_geo(existente) != _conteudo_rodada_geo(normalizada):
                campos = []
                if existente.citado != normalizada.citado:
                    campos.append(
                        f"citado {existente.citado} contra {normalizada.citado}")
                if existente.posicao != normalizada.posicao:
                    campos.append(
                        f"posicao {existente.posicao} contra {normalizada.posicao}")
                if (sorted(normalizar_concorrente_geo(c)
                           for c in existente.concorrentes_citados)
                        != sorted(normalizar_concorrente_geo(c)
                                  for c in normalizada.concorrentes_citados)):
                    campos.append("concorrentes_citados divergentes")
                raise ValueError(
                    "conflito GEO no mesmo dia: cliente "
                    f"{normalizada.cliente_id}, prompt {normalizada.prompt!r}, "
                    f"motor {normalizada.motor}, data {normalizada.data}, "
                    + "; ".join(campos)
                    + ", corrigir a medicao na fonte, rodada registrada "
                    "nao foi sobrescrita")
            return existente
        self._chaves[chave] = normalizada
        self.rodadas.append(normalizada)
        return normalizada

    def registrar_lote(self, rodadas: Iterable[RodadaGEO],
                       agora: Optional[datetime] = None) -> dict:
        """Lote atomico: conflito ou tipo errado no lote nao deixa
        rodada parcial registrada."""
        itens = list(rodadas)
        rodadas_antes = list(self.rodadas)
        chaves_antes = dict(self._chaves)
        try:
            for rodada in itens:
                self.registrar(rodada, agora=agora)
        except ValueError:
            self.rodadas = rodadas_antes
            self._chaves = chaves_antes
            raise
        aceitas = len(self.rodadas) - len(rodadas_antes)
        return {"aceitas": aceitas, "duplicadas": len(itens) - aceitas}

    def como_dict(self) -> dict:
        return {"rodadas": [r.como_dict() for r in self.rodadas]}

    to_dict = como_dict

    @classmethod
    def de_dict(cls, dados: dict,
                agora: Optional[datetime] = None) -> "PainelPromptsGEO":
        """Volta registrando de novo, dedup, conflito, tipo estrito,
        cliente obrigatorio e data futura valem no retorno."""
        if not isinstance(dados, dict):
            raise ValueError("painel GEO deve ser objeto dict")
        desconhecidos = sorted(set(dados) - {"rodadas"})
        if desconhecidos:
            raise ValueError(
                "painel GEO com campo desconhecido: "
                + ", ".join(desconhecidos))
        itens = dados.get("rodadas", [])
        if type(itens) is not list:
            raise ValueError("rodadas do painel GEO devem ser lista")
        painel = cls()
        painel.registrar_lote(
            [RodadaGEO.de_dict(item, agora=agora) for item in itens],
            agora=agora)
        return painel

    from_dict = de_dict

    def resumo(self) -> dict:
        total = len(self.rodadas)
        citados = sum(1 for r in self.rodadas if r.citado)
        por_motor: dict[str, dict] = {}
        for r in self.rodadas:
            m = por_motor.setdefault(r.motor, {"total": 0, "citados": 0})
            m["total"] += 1
            m["citados"] += int(r.citado)
        for m in por_motor.values():
            m["taxa_citacao_pct"] = round(100.0 * m["citados"] / m["total"], 1) if m["total"] else 0.0
        concorrentes: dict[str, list] = {}
        for r in self.rodadas:
            for c in r.concorrentes_citados:
                entrada = concorrentes.setdefault(
                    normalizar_concorrente_geo(c), [c, 0])
                entrada[1] += 1
        return {"total_rodadas": total, "citados": citados,
                "taxa_citacao_pct": round(100.0 * citados / total, 1) if total else 0.0,
                "por_motor": por_motor,
                "concorrentes_mais_citados": sorted(
                    ((nome, qtd) for nome, qtd in concorrentes.values()),
                    key=lambda x: (-x[1], _sem_acento(x[0]))),
                "quarentena": len(self.quarentena),
                "motores_quarentena": sorted({
                    str(q.get("motor_bruto")) for q in self.quarentena})}


# ------------------------------------------------- item 7, trafego
# Referencia do valor vigente na fonte padrao. O teto que vale na
# validacao e o lead_quente_para_closer lido da fonte viva passada.
TEMPO_RESPOSTA_MAXIMO_MIN = 5


def tempo_resposta_maximo_min(fonte: Any = None,
                              registro_fonte: Any = None,
                              hash_esperado: Any = None) -> int:
    """Teto de resposta ao lead quente, lido da fonte viva.

    Le sla_minutos.lead_quente_para_closer na hora da chamada.
    Fonte sem esse SLA levanta erro nomeado, teto nao se inventa
    nem cai para numero fixo em silencio. Fonte falsa levanta erro.
    """
    resolvida = _resolver_fonte(fonte, registro_fonte, hash_esperado)
    teto = _sla_minutos_fonte(resolvida, "lead_quente_para_closer")
    if teto is None:
        raise ValueError("fonte sem sla_minutos.lead_quente_para_closer valido")
    return teto


@dataclass
class ContratoCampanha:
    canal: str  # meta ou google
    objetivo: str = ""  # conversas_whatsapp, ligacoes, leads
    verba_diaria_centavos: int = 0
    publico: str = ""
    regiao: str = ""
    criativos: list[str] = field(default_factory=list)
    destino: str = ""  # whatsapp ou url https
    utm: str = ""
    cpl_maximo_centavos: int = 0
    quem_responde: str = ""
    tempo_resposta_min: Optional[int] = None

    def como_dict(self) -> dict:
        return asdict(self)

    to_dict = como_dict

    @classmethod
    def de_dict(cls, dados: dict) -> "ContratoCampanha":
        dados = dict(dados or {})
        campos = {f for f in cls.__dataclass_fields__}  # type: ignore[attr-defined]
        return cls(**{k: v for k, v in dados.items() if k in campos})

    from_dict = de_dict


def validar_contrato_campanha(c: ContratoCampanha,
                              fonte: Any = None,
                              registro_fonte: Any = None,
                              hash_esperado: Any = None) -> ResultadoValidacao:
    """Contrato unico de campanha.

    Verba e CPL em centavos inteiros, float reprova. Tempo de
    resposta definido e dentro do teto lead_quente_para_closer lido
    da fonte viva passada e regra do contrato, nao aviso, porque
    lead pago sem resposta rapida queima verba. Fonte com teto
    menor reprova contrato que o numero fixo antigo aprovaria.
    Fonte falsa, dict ou fabricada fora de registro, reprova o
    contrato nomeando a barra, igual ao dinheiro.
    """
    try:
        resolvida = _resolver_fonte(fonte, registro_fonte, hash_esperado)
        erro_fonte = ""
    except ValueError as erro:
        resolvida = None
        erro_fonte = str(erro)
    erros, avisos = [], []
    if not isinstance(c, ContratoCampanha):
        return ResultadoValidacao(ok=False, erros=["contrato deve ser ContratoCampanha"])
    if c.canal not in {"meta", "google"}:
        erros.append("canal deve ser meta ou google")
    if c.objetivo and c.objetivo not in {"conversas_whatsapp", "ligacoes", "leads"}:
        erros.append("objetivo fora do catalogo: conversas_whatsapp, ligacoes ou leads")
    for campo, rotulo in [("objetivo", "objetivo"), ("publico", "publico"),
                          ("regiao", "regiao"), ("destino", "destino"),
                          ("quem_responde", "quem responde o lead")]:
        valor = getattr(c, campo)
        if type(valor) is not str or _eh_placeholder(valor):
            erros.append(f"contrato sem {rotulo} de verdade")
    if type(c.quem_responde) is str and c.quem_responde.strip():
        erros.extend(validar_ator(
            c.quem_responde, "quem responde o lead").erros)
    if not _centavos_validos(c.verba_diaria_centavos, minimo=1):
        erros.append("verba diaria deve ser centavos inteiros maiores que zero")
    if not _centavos_validos(c.cpl_maximo_centavos, minimo=1):
        erros.append("cpl maximo deve ser centavos inteiros definido antes de gastar")
    if (type(c.criativos) is not list or not c.criativos
            or any(type(x) is not str or _eh_placeholder(x)
                   for x in c.criativos)):
        erros.append("campanha sem criativo de verdade nomeado")
    destino = _texto_limpo(c.destino)
    if destino and destino != "whatsapp":
        partes = urlsplit(destino)
        if partes.scheme != "https" or not partes.hostname or "." not in partes.hostname:
            erros.append("destino deve ser whatsapp ou url https com host")
    if type(c.utm) is not str or "utm_source=" not in c.utm:
        avisos.append("sem UTM completa, atribuicao fica fraca")
    teto = (_sla_minutos_fonte(resolvida, "lead_quente_para_closer")
            if resolvida is not None else None)
    if teto is None:
        erros.append(erro_fonte or
                     "fonte sem sla_minutos.lead_quente_para_closer valido, "
                     "teto de resposta nao confirmado")
    elif (not _eh_int(c.tempo_resposta_min)
            or not (0 <= c.tempo_resposta_min <= teto)):
        erros.append(f"tempo de resposta deve ser definido e de ate {teto} "
                     "minutos, teto lead_quente_para_closer da fonte")
    return ResultadoValidacao(ok=not erros, erros=erros, avisos=avisos,
                              prontidao_pct=100.0 if not erros else 0.0)


class DecisaoTrafego(str, Enum):
    MATAR = "matar"
    MANTER = "manter"
    ESCALAR = "escalar"
    AGUARDAR_DADO = "aguardar_dado"


@dataclass
class MetricasCampanha:
    gasto_centavos: int = 0
    impressoes: int = 0
    cliques: int = 0
    conversas: int = 0
    qualificados: int = 0
    fechamentos: int = 0
    receita_centavos: int = 0

    def como_dict(self) -> dict:
        return asdict(self)

    to_dict = como_dict

    @classmethod
    def de_dict(cls, dados: dict) -> "MetricasCampanha":
        dados = dict(dados or {})
        campos = {f for f in cls.__dataclass_fields__}  # type: ignore[attr-defined]
        return cls(**{k: v for k, v in dados.items() if k in campos})

    from_dict = de_dict


@dataclass
class Decisao:
    acao: DecisaoTrafego
    motivo: str
    cpl_centavos: Optional[int] = None
    ajuste_verba_pct: float = 0.0

    def como_dict(self) -> dict:
        dados = asdict(self)
        dados["acao"] = (self.acao.value
                         if isinstance(self.acao, DecisaoTrafego)
                         else self.acao)
        return dados

    to_dict = como_dict

    @classmethod
    def de_dict(cls, dados: dict) -> "Decisao":
        dados = dict(dados or {})
        if isinstance(dados.get("acao"), str):
            dados["acao"] = DecisaoTrafego(dados["acao"])
        campos = {f for f in cls.__dataclass_fields__}  # type: ignore[attr-defined]
        return cls(**{k: v for k, v in dados.items() if k in campos})

    from_dict = de_dict


def motor_decisao_trafego(m: MetricasCampanha, cpl_maximo_centavos: int,
                          gasto_minimo_teste_centavos: int = 0) -> Decisao:
    """Motor unico matar, manter ou escalar. Nao executa, so decide.

    Gasto, receita e CPL em centavos inteiros. Comparacao de CPL usa
    multiplicacao exata em centavos, sem float no caminho do dinheiro.
    """
    for campo in ("gasto_centavos", "impressoes", "cliques", "conversas",
                  "qualificados", "fechamentos", "receita_centavos"):
        valor = getattr(m, campo)
        if not _eh_int(valor) or valor < 0:
            raise ValueError(f"{campo} deve ser inteiro maior ou igual a zero")
    if not _centavos_validos(cpl_maximo_centavos, minimo=1):
        raise ValueError("cpl_maximo_centavos deve ser centavos inteiros maiores que zero")
    if not _centavos_validos(gasto_minimo_teste_centavos, minimo=0):
        raise ValueError("gasto_minimo_teste_centavos deve ser centavos inteiros")
    if m.fechamentos > m.qualificados:
        raise ValueError("fechamentos acima dos qualificados, metrica inconsistente")
    if m.impressoes and m.cliques > m.impressoes:
        raise ValueError("cliques acima das impressoes, metrica inconsistente")
    if m.cliques and m.conversas > m.cliques:
        raise ValueError("conversas acima dos cliques, metrica inconsistente")
    if m.conversas and m.qualificados > m.conversas:
        raise ValueError("qualificados acima das conversas, metrica inconsistente")
    if m.receita_centavos > 0 and m.fechamentos == 0:
        raise ValueError("receita sem fechamento, metrica inconsistente")
    minimo = gasto_minimo_teste_centavos or cpl_maximo_centavos
    cpl = _divisao_centavos(m.gasto_centavos, m.qualificados)
    if m.gasto_centavos < minimo and m.qualificados == 0:
        return Decisao(DecisaoTrafego.AGUARDAR_DADO,
                       "gasto abaixo do minimo de teste, sem conclusao", cpl)
    if m.qualificados == 0 and m.gasto_centavos >= cpl_maximo_centavos:
        return Decisao(DecisaoTrafego.MATAR,
                       "gastou o CPL maximo sem conversa qualificada", cpl)
    if m.qualificados and m.gasto_centavos > cpl_maximo_centavos * m.qualificados:
        return Decisao(DecisaoTrafego.MATAR,
                       f"CPL {cpl} centavos acima do maximo {cpl_maximo_centavos} centavos", cpl)
    if m.fechamentos > 0 and m.gasto_centavos * 10 <= cpl_maximo_centavos * m.qualificados * 7:
        return Decisao(DecisaoTrafego.ESCALAR,
                       "fechamento com CPL folgado, escalar com teto", cpl, 20.0)
    if m.qualificados:
        return Decisao(DecisaoTrafego.MANTER, "CPL dentro do teto, manter e coletar", cpl)
    return Decisao(DecisaoTrafego.AGUARDAR_DADO, "dado insuficiente", cpl)


def validar_verdade_trafego(contrato: Any = None,
                            metricas: Any = None,
                            ator: Any = "",
                            fonte: Any = None,
                            registro_fonte: Any = None,
                            hash_esperado: Any = None) -> ResultadoValidacao:
    """Verdade do trafego: contrato, funil e ator nomeados.

    Quem responde placeholder, criativo fingido, funil impossivel
    e receita sem fechamento reprovam antes de qualquer decisao
    de matar, manter ou escalar.
    """
    erros: list[str] = []
    avisos: list[str] = []
    if contrato is not None:
        resultado = validar_contrato_campanha(
            contrato, fonte=fonte, registro_fonte=registro_fonte,
            hash_esperado=hash_esperado)
        erros.extend(resultado.erros)
        avisos.extend(resultado.avisos)
    if metricas is not None:
        if not isinstance(metricas, MetricasCampanha):
            erros.append("metricas devem ser MetricasCampanha")
        else:
            for campo in ("gasto_centavos", "impressoes", "cliques",
                          "conversas", "qualificados", "fechamentos",
                          "receita_centavos"):
                valor = getattr(metricas, campo)
                if not _eh_int(valor) or valor < 0:
                    erros.append(f"{campo} deve ser inteiro >= 0")
            if not erros:
                try:
                    motor_decisao_trafego(metricas, 1)
                except ValueError as erro:
                    if "inconsistente" in str(erro):
                        erros.append(str(erro))
    if ator != "":
        erros.extend(validar_ator(ator, "ator do trafego").erros)
    if contrato is None and metricas is None and ator == "":
        erros.append("nada para validar no trafego")
    return ResultadoValidacao(ok=not erros, erros=erros, avisos=avisos,
                              prontidao_pct=100.0 if not erros else 0.0)


def atribuir_lead(toques: list[dict], modelo: str = "ultimo") -> dict:
    """Atribuicao por toque: cada toque tem canal, campanha e utm."""
    if modelo not in {"primeiro", "ultimo"}:
        raise ValueError("modelo deve ser primeiro ou ultimo")
    if type(toques) is not list or any(type(t) is not dict for t in toques):
        raise ValueError("toques devem ser lista de mapas canal e campanha")
    if not toques:
        return {"canal": "desconhecido", "campanha": "", "modelo": modelo}
    escolhido = toques[0] if modelo == "primeiro" else toques[-1]
    if _eh_placeholder(escolhido.get("canal")):
        raise ValueError("toque escolhido sem canal de verdade")
    return {"canal": escolhido.get("canal", "desconhecido"),
            "campanha": escolhido.get("campanha", ""),
            "utm": escolhido.get("utm", ""), "modelo": modelo,
            "toques": len(toques)}


# ------------------------------------------------- item 8, CRM timeline
TIPOS_EVENTO = {"lead_criado", "mensagem_recebida", "mensagem_enviada", "ligacao",
                "orcamento_enviado", "visita_agendada", "fechamento", "pagamento",
                "suporte", "nota", "mudanca_etapa"}


@dataclass
class EventoCRM:
    cliente_id: str
    tipo: str
    descricao: str
    quando: datetime
    canal: str = ""
    ator: str = ""
    chave_idempotencia: str = ""

    def como_dict(self) -> dict:
        dados = asdict(self)
        quando = _momento_de_valor(self.quando)
        dados["quando"] = quando.isoformat() if quando else str(self.quando)
        return dados

    to_dict = como_dict

    @classmethod
    def de_dict(cls, dados: dict) -> "EventoCRM":
        dados = dict(dados or {})
        quando = _momento_de_valor(dados.get("quando"))
        if quando is None:
            raise ValueError("evento sem quando em ISO 8601")
        dados["quando"] = quando
        campos = {f for f in cls.__dataclass_fields__}  # type: ignore[attr-defined]
        return cls(**{k: v for k, v in dados.items() if k in campos})

    from_dict = de_dict


def validar_evento_crm(evento: Any, ator: Any = "",
                       agora: Optional[datetime] = None) -> ResultadoValidacao:
    """Verdade do evento CRM: cliente, tipo, descricao e ator.

    Descricao placeholder, cliente fingido, ator placeholder e
    evento no futuro alem de 5 minutos reprovam nomeados. Sem
    agora informado, futuro nao e julgado aqui, porque timeline
    tambem guarda compromisso agendado.
    """
    erros: list[str] = []
    if not isinstance(evento, EventoCRM):
        return ResultadoValidacao(ok=False, erros=["evento deve ser EventoCRM"])
    if not _id_valido(evento.cliente_id):
        erros.append("cliente_id do evento invalido ou placeholder")
    if evento.tipo not in TIPOS_EVENTO:
        erros.append(f"tipo de evento fora do catalogo: {evento.tipo}")
    descricao = _texto_limpo(evento.descricao)
    if not descricao or (_eh_placeholder(descricao) and len(descricao) > 2):
        erros.append("descricao do evento placeholder nao e fato")
    if _texto_limpo(evento.ator):
        erros.extend(validar_ator(evento.ator, "ator do evento").erros)
    if _texto_limpo(evento.canal) and _eh_placeholder(evento.canal):
        erros.append("canal do evento placeholder")
    try:
        quando = _normalizar_momento(evento.quando)
    except (ValueError, TypeError):
        erros.append("quando do evento deve ser datetime")
    else:
        if agora is not None and quando > _normalizar_momento(agora) + timedelta(minutes=5):
            erros.append("evento CRM no futuro, fato ainda nao aconteceu")
    if ator != "":
        erros.extend(validar_ator(ator, "ator do CRM").erros)
    return ResultadoValidacao(ok=not erros, erros=erros,
                              prontidao_pct=100.0 if not erros else 0.0)


def validar_verdade_crm(evento: Any = None, ator: Any = "",
                        agora: Optional[datetime] = None) -> ResultadoValidacao:
    return validar_evento_crm(evento, ator=ator, agora=agora)


class TimelineUnica:
    """Uma timeline por cliente, deduplicada por cliente e ordenada.

    A chave de idempotencia vale dentro do cliente: chave igual de
    outro cliente e evento legitimo de outro dono e entra. Sem chave,
    evento com mesmo cliente, tipo, descricao, momento, canal e ator
    e duplicado e nao entra de novo.
    """

    def __init__(self) -> None:
        self._eventos: list[EventoCRM] = []
        self._chaves: set[tuple[str, str]] = set()
        self._conteudos: set[tuple] = set()

    def adicionar(self, evento: EventoCRM) -> bool:
        """Retorna False quando duplicado para aquele cliente."""
        verdade = validar_evento_crm(evento)
        if not verdade.ok:
            raise ValueError("; ".join(verdade.erros))
        cliente_id = str(evento.cliente_id or "").strip()
        quando = _normalizar_momento(evento.quando)
        chave = str(evento.chave_idempotencia or "").strip()
        if chave and (cliente_id, chave) in self._chaves:
            return False
        impressao = impressao_parafrase(evento.descricao)
        conteudo = (cliente_id, evento.tipo,
                    impressao or (re.sub(
                        r"\s+", " ", _sem_acento(evento.descricao)).strip(),),
                    quando.isoformat(),
                    _sem_acento(str(evento.canal or "")).strip(),
                    _sem_acento(str(evento.ator or "")).strip())
        if conteudo in self._conteudos:
            return False
        # Parafrase no mesmo momento, canal ou ator vazio de um
        # lado nao cria fato novo: ligou hoje e hoje telefonou,
        # um com canal e outro sem, e o mesmo evento.
        if impressao:
            for existente in self._eventos:
                if (existente.cliente_id != cliente_id
                        or existente.tipo != evento.tipo
                        or existente.quando != quando
                        or impressao_parafrase(existente.descricao) != impressao):
                    continue
                canal_a = _sem_acento(_texto_limpo(existente.canal))
                canal_b = _sem_acento(_texto_limpo(evento.canal))
                ator_a = _sem_acento(_texto_limpo(existente.ator))
                ator_b = _sem_acento(_texto_limpo(evento.ator))
                if (not canal_a or not canal_b or canal_a == canal_b) and \
                        (not ator_a or not ator_b or ator_a == ator_b):
                    return False
        if chave:
            self._chaves.add((cliente_id, chave))
        self._conteudos.add(conteudo)
        self._eventos.append(replace(evento, cliente_id=cliente_id, quando=quando))
        return True

    def do_cliente(self, cliente_id: str, tipo: str = "") -> list[EventoCRM]:
        itens = [e for e in self._eventos if e.cliente_id == cliente_id
                 and (not tipo or e.tipo == tipo)]
        return sorted(itens, key=lambda e: e.quando)

    def resumo(self, cliente_id: str) -> dict:
        itens = self.do_cliente(cliente_id)
        por_tipo: dict[str, int] = {}
        for e in itens:
            por_tipo[e.tipo] = por_tipo.get(e.tipo, 0) + 1
        return {"cliente_id": cliente_id, "total_eventos": len(itens),
                "por_tipo": por_tipo,
                "ultimo_evento": itens[-1].tipo if itens else None,
                "ultimo_contato": itens[-1].quando.isoformat() if itens else None,
                "tem_fechamento": any(e.tipo == "fechamento" for e in itens)}

    def como_dict(self) -> dict:
        ordenados = sorted(self._eventos, key=lambda e: e.quando)
        return {"eventos": [e.como_dict() for e in ordenados]}

    to_dict = como_dict

    @classmethod
    def de_dict(cls, dados: dict) -> "TimelineUnica":
        """Volta do dict adicionando de novo, dedup vale no retorno."""
        timeline = cls()
        for item in (dados or {}).get("eventos", []):
            timeline.adicionar(EventoCRM.de_dict(item))
        return timeline

    from_dict = de_dict


# ------------------------------------------------- item 9, WhatsApp
JANELA_WHATSAPP_HORAS = 24


@dataclass
class ClassificacaoWhatsApp:
    intencao: str
    urgencia: str  # alta, media, baixa
    objecao: str = ""
    risco: str = "baixo"  # baixo, medio, alto
    sentimento: str = "neutro"
    requer_aprovacao_humana: bool = False
    sinais: list[str] = field(default_factory=list)
    janela_24h_aberta: Optional[bool] = None
    exige_template_aprovado: bool = False
    opt_out: bool = False

    def como_dict(self) -> dict:
        return asdict(self)

    to_dict = como_dict

    @classmethod
    def de_dict(cls, dados: dict) -> "ClassificacaoWhatsApp":
        dados = dict(dados or {})
        campos = {f for f in cls.__dataclass_fields__}  # type: ignore[attr-defined]
        return cls(**{k: v for k, v in dados.items() if k in campos})

    from_dict = de_dict


_NEGACOES = {"nao", "sem", "nunca", "jamais", "nem", "nenhum", "nenhuma"}


def _ocorrencias(texto: str, frase: str) -> list[int]:
    padrao = r"(?<!\w)" + re.escape(frase) + r"(?!\w)"
    return [m.start() for m in re.finditer(padrao, texto)]


_NEGACAO_ENFATICA = ("de jeito nenhum", "de forma alguma",
                     "de maneira nenhuma", "de modo algum", "nem pensar")


def _trecho_antes(texto: str, inicio: int) -> str:
    """Trecho que pode negar o termo, escopo longo de clausula.

    Frase nova e adversativa cortam o escopo. Virgula seguida de
    verbo de pedido positivo tambem corta, nao quero cancelar,
    quero orcamento nao nega o orcamento. Virgula de inciso,
    nao quero, de forma alguma, em hipotese nenhuma, cancelar,
    nao corta: a negacao alcanca o verbo longe dela.
    """
    trecho = texto[:inicio]
    corte = 0
    for m in re.finditer(r"[.;!?\n]", trecho):
        corte = m.end()
    trecho = trecho[corte:]
    # Virgula colada no termo, seguida de pedido ou pergunta,
    # corta mesmo com a palavra seguinte fora do trecho.
    if re.search(r"[,;]\s*$", trecho) and re.match(
            r"(?:eu\s+|so\s+|apenas\s+)?(?:quero|preciso|vou|prefiro|"
            r"gostaria|manda|tem|temos|passa|pode|consigo|fecho|aceito|"
            r"quanto|como|qual|quais|onde|quando|me|tenho interesse)\b",
            texto[inicio:]):
        return ""
    for padrao in (
            r"\b(?:mas|porem|contudo|entretanto|todavia)\b",
            r"[,;]\s*(?=(?:eu\s+|so\s+|apenas\s+)?(?:quero|preciso|"
            r"vou|prefiro|tem|temos|gostaria|manda|passa|pode|consigo|"
            r"fecho|aceito|quanto|como|qual|quais|onde|quando|me|"
            r"tenho interesse)\b)"):
        for m in re.finditer(padrao, trecho):
            trecho = trecho[m.end():]
    return trecho


def _negada(texto: str, inicio: int) -> bool:
    """Negacao com escopo longo, dupla negacao nao nega.

    Vale negacao nas ultimas 30 palavras do trecho, inciso entre
    virgulas incluido. Nao e que eu nao queira e dupla negacao
    e nao nega o termo. Nao tenho nenhum interesse e intensificador,
    nenhum nao cancela o nao. Nem em cadeia continua negando.
    """
    trecho = _trecho_antes(texto, inicio)
    palavras = re.findall(r"[a-z]+", trecho)[-30:]
    if not palavras:
        return False
    cauda = " ".join(palavras)
    if any(frase in cauda for frase in _NEGACAO_ENFATICA):
        # Enfatica com nao antes e negacao longa, sem nao e so inciso
        if any(p in {"nao", "nunca", "jamais"} for p in palavras):
            return True
    primarias = [p for p in palavras if p in {"nao", "nunca", "jamais"}]
    if len(primarias) >= 2 and re.search(
            r"\b(?:nao|nunca|jamais)\b[^.;]{0,40}\bque\b[^.;]{0,20}"
            r"\b(?:nao|nunca|jamais)\b", cauda):
        return False
    if primarias:
        return True
    if any(p in _NEGACOES for p in palavras[-6:]):
        return True
    return False


# Dupla negacao coloquial vira afirmacao antes de classificar:
# nao e que eu nao queira orcamento, quero sim, e pedido, nao
# falta de interesse. Nao e que eu nao queira cancelar, quero
# cancelar, e cancelamento, nao o contrario.
_DUPLA_NEGACAO = [
    (re.compile(
        r"\bnao\s+(?:e|era)\s+que\s+(?:eu\s+)?nao\s+"
        r"(queira|quero|tenha|tenho|precise|preciso|goste|gosto)\b"),
     r"quero"),
    (re.compile(
        r"\bnao\s+(?:digo|disse|falei|significa|quer dizer)\s+que\s+"
        r"(?:eu\s+)?nao\s+(queira|quero|tenha|tenho|precise|preciso)\b"),
     r"quero"),
    (re.compile(
        r"\b(?:nunca|jamais)\s+(?:disse|falei)\s+que\s+(?:eu\s+)?nao\s+"
        r"(queria|quero|queira|tenha|tenho)\b"),
     r"quero"),
    (re.compile(
        r"\bnao\s+e\s+verdade\s+que\s+(?:eu\s+)?nao\s+"
        r"(queira|quero|tenha|tenho)\b"),
     r"quero"),
    (re.compile(r"\bnao\s+quero\s+nao\s+(cancelar|desistir|sair)\b"),
     r"quero \1"),
]


def _resolver_dupla_negacao(texto: str) -> tuple[str, bool]:
    resolvido = texto
    mudou = False
    for padrao, troca in _DUPLA_NEGACAO:
        resolvido, n = padrao.subn(troca, resolvido)
        mudou = mudou or bool(n)
    return resolvido, mudou


_OPT_OUT = [
    "para de mandar", "parar de mandar", "pare de mandar",
    "pare de enviar", "para de enviar", "nao me mande mais",
    "nao manda mais", "nao quero receber", "nao quero mais receber",
    "descadastrar", "descadastra", "remover meu numero",
    "remove meu numero", "remova meu numero", "tira meu numero",
    "tirar meu numero", "me tira da lista", "sair da lista",
    "nao quero propaganda", "sem propaganda", "stop",
    "pare", "parar de receber", "cancelar inscricao",
    "nao autorizo mensagens", "bloquear voces",
]


def detectar_opt_out(texto: Any) -> bool:
    """Opt-out explicito, negado nao conta.

    Para de mandar, nao quero receber, descadastrar, remover meu
    numero e stop sao opt-out. Nao quero sair e nao quero
    descadastrar sao o contrario e nao sao opt-out.
    """
    if type(texto) is not str:
        return False
    t, _ = _resolver_dupla_negacao(_sem_acento(texto))
    for frase in _OPT_OUT:
        for inicio in _ocorrencias(t, frase):
            if frase.startswith("nao "):
                return True
            if not _negada(t, inicio):
                return True
    if re.fullmatch(r"\s*(sair|stop|pare|cancelar)\s*[.!]?\s*", t):
        return True
    return False


def validar_verdade_whatsapp(texto: Any, ator: Any = "",
                             cliente_id: Any = "") -> ResultadoValidacao:
    """Verdade da mensagem: texto de verdade, ator e cliente."""
    erros: list[str] = []
    if type(texto) is not str or not texto.strip():
        erros.append("mensagem WhatsApp vazia ou nao textual")
    elif len(texto) > 10000:
        erros.append("mensagem WhatsApp acima de 10000 caracteres")
    if ator != "":
        erros.extend(validar_ator(ator, "ator do WhatsApp").erros)
    if cliente_id != "" and not _id_valido(cliente_id):
        erros.append("cliente_id do WhatsApp invalido ou placeholder")
    return ResultadoValidacao(ok=not erros, erros=erros,
                              prontidao_pct=100.0 if not erros else 0.0)


def _contem(texto: str, frase: str) -> bool:
    """Termo presente e nao negado. Frase que ja nasce negada, como
    nao funcionou ou sem dinheiro, vale pelo proprio sentido."""
    ocorrencias = _ocorrencias(texto, frase)
    if not ocorrencias:
        return False
    primeira = frase.split()[0]
    if primeira in _NEGACOES:
        return True
    return any(not _negada(texto, inicio) for inicio in ocorrencias)


def _algum(texto: str, frases: Iterable[str]) -> list[str]:
    return [frase for frase in frases if _contem(texto, frase)]


# Interesse negado com complemento de cancelamento nega o
# cancelamento, nao o servico: quero orcamento, nao tenho interesse
# em cancelar, e pedido de orcamento com recusa de cancelar.
_ESCOPO_CANCELAMENTO = re.compile(
    r"^\s+(?:em|de|para|pra)\s+"
    r"(?:cancelar|desistir|parar|encerrar|sair|fechar a conta)\b")


def _contem_fora_do_escopo_cancelamento(texto: str, frase: str) -> bool:
    """Frase de sem interesse que vale para o servico inteiro.

    Ocorrencia seguida de em cancelar, de desistir e afins tem o
    escopo preso ao cancelamento e nao conta como falta de
    interesse no servico. Ocorrencia sem esse complemento conta.
    """
    for inicio in _ocorrencias(texto, frase):
        resto = texto[inicio + len(frase):]
        resto = re.split(r"[,.;:!?]", resto, maxsplit=1)[0]
        if not _ESCOPO_CANCELAMENTO.match(resto):
            return True
    return False


_REGRAS_INTENCAO = [
    ("cancelamento", ["cancelar", "desistir", "nao quero mais", "para de mandar",
                      "parar de mandar", "descadastrar", "remover meu numero",
                      "nao me mande mais"]),
    ("sem_interesse", ["nao tenho nenhum interesse", "nao tenho interesse nenhum",
                       "nao tenho interesse", "sem nenhum interesse",
                       "sem interesse", "nenhum interesse", "nao interesse",
                       "nao me interessa", "nao estou interessado",
                       "nao estou interessada", "nao quero orcamento",
                       "nao preciso", "nao vou fechar",
                       "nao vou querer", "dispenso"]),
    ("reclamacao", ["reclamacao", "nao funcionou", "quebrou", "defeito",
                    "insatisfeito", "pessimo", "nao gostei", "parou de funcionar"]),
    ("agendamento", ["agendar", "marcar horario", "visita", "amanha", "hoje pode"]),
    ("orcamento", ["orcamento", "quanto custa", "preco", "valor", "cotacao", "quanto fica"]),
    ("objecao_preco", ["caro", "desconto", "concorrente", "mais barato",
                       "sem dinheiro", "pensar"]),
    ("duvida", ["como funciona", "duvida", "garantia", "prazo", "atende", "fazem"]),
    ("saudacao", ["oi", "ola", "bom dia", "boa tarde", "boa noite"]),
]
_RISCO_ALTO = ["advogado", "advogada", "procon", "reclame aqui", "denuncia",
               "vou expor", "vou processar", "processo judicial",
               "abrir processo", "entrar com processo", "pequenas causas",
               "juizado", "notificacao extrajudicial", "acionar a justica"]
_URGENCIA_ALTA = ["urgente", "urgencia", "agora", "hoje", "parou", "sem ar",
                  "quebrou", "emergencia", "imediato", "o quanto antes"]
_URGENCIA_NEGADA = ["nao e urgente", "sem urgencia", "sem pressa", "pode esperar",
                    "nao tenho pressa", "sem correria", "nao tenho urgencia",
                    "nao precisa ser hoje", "nao e para hoje", "nao e pra hoje",
                    "nao e agora", "pode ser depois"]


def _posicoes_nao_negadas(texto: str, frases: Iterable[str]) -> list[int]:
    posicoes: list[int] = []
    for frase in frases:
        posicoes.extend(inicio for inicio in _ocorrencias(texto, frase)
                        if not _negada(texto, inicio))
    return posicoes


def _risco_alto_achado(texto: str) -> list[str]:
    """Risco juridico ou de reputacao, sem confundir profissao.

    Sou advogado querendo orcamento e profissao, nao ameaca.
    Chamar, acionar ou falar com advogado, procon e processo
    judicial sao risco alto mesmo junto de pedido de orcamento.
    """
    achadas = _algum(texto, _RISCO_ALTO)
    if achadas and set(achadas) <= {"advogado", "advogada"}:
        profissao = re.search(
            r"(?<!\w)(?:sou|trabalho como)\s+(?:um\s+|uma\s+)?advogad[oa](?!\w)",
            texto)
        ameaca = re.search(
            r"(?<!\w)(?:chamar|acionar|falar com|procurar|contratar)"
            r"\b[^,.;]{0,30}advogad[oa](?!\w)", texto)
        if profissao and not ameaca:
            return []
    return achadas


# Preco reprovado com pedido de opcao menor e lead com objecao de
# preco, nao reclamacao de servico: nao gostei do preco, quero um
# orcamento menor, continua na fila de venda.
_PRECO_REPROVADO = re.compile(
    r"nao gostei\b[^,.;]{0,25}\b(?:preco|valor|orcamento|cotacao)\b"
    r"|\b(?:preco|valor|orcamento|cotacao)\b[^,.;]{0,20}"
    r"\b(?:caro|alto|salgado)\b"
    r"|\bachei\b[^,.;]{0,20}\b(?:caro|salgado)\b")
_PEDIDO_MENOR = re.compile(
    r"\b(?:quero|preciso|pode|consegue|faz|manda|passa|tem)\b"
    r"[^,.;]{0,45}\b(?:orcamento menor|menor|mais barato|desconto|"
    r"preco menor|valor menor|opcao mais barata)\b")
_RECLAMACAO_SERVICO = re.compile(
    r"nao gostei\b[^,.;]{0,25}\b(?:servico|atendimento|instalacao|"
    r"trabalho|resultado)\b"
    r"|\b(?:quebrou|defeito|nao funcionou|parou de funcionar|pessimo)\b")


def _match_nao_negado(padrao: re.Pattern, texto: str) -> bool:
    for m in padrao.finditer(texto):
        if _negada(texto, m.start()):
            continue
        trecho = m.group(0)
        # preco nao esta caro nega por dentro, nao gostei do preco
        # ja nasce negado e e a propria objecao.
        if " nao " in f" {trecho} " and not trecho.startswith("nao gostei"):
            continue
        return True
    return False


def _lead_objecao_preco(texto: str) -> tuple[bool, bool]:
    """(objecao de preco, pedido explicito de opcao menor).

    Nao achei caro e nao quero orcamento menor sao negacoes e nao
    viram objecao nem pedido.
    """
    pedido_menor = _match_nao_negado(_PEDIDO_MENOR, texto)
    objecao = _match_nao_negado(_PRECO_REPROVADO, texto) or pedido_menor
    return objecao, pedido_menor


def status_janela_24h(ultima_mensagem_cliente: datetime,
                      agora: Optional[datetime] = None) -> dict:
    """Janela de atendimento do WhatsApp a partir da ultima mensagem
    do cliente. Dentro de 24 horas vale texto livre supervisionado.
    Com 24 horas completas ou mais, so template aprovado.
    Timestamp da ultima mensagem no futuro e dado inconsistente e
    janela fechada: nao abre texto livre nem inventa minutos
    restantes, exige template aprovado e conferindo o relogio.
    """
    ultima = _normalizar_momento(ultima_mensagem_cliente)
    momento = _normalizar_momento(agora) if agora else datetime.now(timezone.utc)
    timestamp_futuro = ultima > momento
    expira_em = ultima + timedelta(hours=JANELA_WHATSAPP_HORAS)
    dentro = not timestamp_futuro and momento < expira_em
    minutos_restantes = max(int((expira_em - momento).total_seconds() // 60), 0)
    return {"dentro_janela": dentro,
            "exige_template_aprovado": not dentro,
            "expira_em": (momento if timestamp_futuro else expira_em).isoformat(),
            "minutos_restantes": minutos_restantes if dentro else 0,
            "timestamp_futuro": timestamp_futuro,
            "erro": ("timestamp da ultima mensagem no futuro, "
                     "janela tratada como fechada"
                     if timestamp_futuro else None)}


def pode_enviar_texto_livre(ultima_mensagem_cliente: datetime,
                            agora: Optional[datetime] = None) -> bool:
    return status_janela_24h(ultima_mensagem_cliente, agora)["dentro_janela"]


def classificar_whatsapp(texto: str,
                         ultima_mensagem_cliente: Optional[datetime] = None,
                         agora: Optional[datetime] = None) -> ClassificacaoWhatsApp:
    """Classifica com leitura de negacao.

    Nao quero orcamento e sem interesse, nao orcamento. Quero
    orcamento e orcamento, e nao tenho interesse em cancelar junto
    continua orcamento, porque o interesse negado tem escopo preso
    ao cancelar. Cancelar sozinho e cancelamento, nao quero
    cancelar e o contrario e nunca vira cancelamento. Nao achei
    caro nao e objecao de preco. Nao vou chamar advogado nao e
    risco alto, mas advogado, procon ou processo junto de pedido
    de orcamento nao e so orcamento: vira reclamacao de risco
    alto com aprovacao humana. Nao gostei do preco com quero um
    orcamento menor e lead com objecao de preco, nao reclamacao
    de servico. Urgencia contraditoria, sem pressa mas urgente ou
    urgente mas sem pressa, vale o ultimo sinal explicito e fica
    sinalizada. Com a janela de 24 horas fechada, inclusive
    timestamp futuro, a resposta exige template aprovado e
    aprovacao humana.
    """
    if type(texto) is not str:
        raise ValueError("mensagem WhatsApp deve ser texto")
    t, dupla_negacao = _resolver_dupla_negacao(_sem_acento(texto))
    sinais: list[str] = []
    if dupla_negacao:
        sinais.append("dupla_negacao")
    opt_out = detectar_opt_out(texto)
    objecao_preco_lead, pedido_menor = _lead_objecao_preco(t)
    reclamacao_servico = bool(_RECLAMACAO_SERVICO.search(t))
    intencao = "outro"
    for nome, chaves in _REGRAS_INTENCAO:
        if (nome == "reclamacao" and objecao_preco_lead
                and not reclamacao_servico):
            intencao = "orcamento" if pedido_menor else "objecao_preco"
            sinais.append("objecao_preco_lead")
            break
        if nome == "sem_interesse":
            achadas = [frase for frase in chaves
                       if _contem(t, frase)
                       and _contem_fora_do_escopo_cancelamento(t, frase)]
        else:
            achadas = _algum(t, chaves)
        if achadas:
            intencao = nome
            sinais.extend(achadas)
            break
    # Nao quero solto, sem ser nao quero cancelar, e falta de
    # interesse. Com pedido positivo depois, nao quero orcamento
    # menor, quero o completo, a negacao tem escopo no objeto
    # negado e nao vira falta de interesse no servico.
    nao_quero = re.search(
        r"(?<!\w)nao quero(?!\s+(cancelar|desistir|parar|mais)\b)", t)
    pedido_depois = bool(nao_quero and re.search(
        r"[,;]\s*(?:eu\s+)?(?:quero|preciso|prefiro)\b",
        t[nao_quero.end():]))
    if intencao == "outro" and nao_quero and not pedido_depois:
        intencao = "sem_interesse"
        sinais.append("nao quero")

    if opt_out:
        intencao = "cancelamento"
        if "opt_out" not in sinais:
            sinais.append("opt_out")

    # Urgencia: sinal alto e negado juntos e contradicao, vale o
    # ultimo sinal explicito da frase, que e a correcao do cliente.
    posicoes_altas = _posicoes_nao_negadas(t, _URGENCIA_ALTA)
    posicoes_negadas = [inicio for frase in _URGENCIA_NEGADA
                        for inicio in _ocorrencias(t, frase)]
    for frase in ("urgente", "urgencia", "hoje", "agora"):
        posicoes_negadas.extend(
            inicio for inicio in _ocorrencias(t, frase)
            if _negada(t, inicio))
    urgencia = "baixa"
    if posicoes_altas and posicoes_negadas:
        sinais.append("urgencia_contraditoria")
        sinais.append("urgencia_negada")
        urgencia = "alta" if max(posicoes_altas) > max(posicoes_negadas) else "baixa"
    elif posicoes_altas:
        urgencia = "alta"
    elif posicoes_negadas:
        sinais.append("urgencia_negada")
    elif intencao in {"orcamento", "agendamento", "reclamacao"}:
        urgencia = "media"

    objecao = ""
    if objecao_preco_lead or _algum(
            t, ["caro", "mais barato", "concorrente", "desconto"]):
        objecao = "preco"
    elif _algum(t, ["pensar", "depois"]) or (
            "sem pressa" in sinais or _contem(t, "sem pressa")) and urgencia == "baixa":
        objecao = "tempo_para_decidir"
    elif _algum(t, ["confianca", "golpe"]):
        objecao = "confianca"
    if intencao == "sem_interesse":
        objecao = objecao or "sem_interesse"

    risco = "baixo"
    if _risco_alto_achado(t):
        risco = "alto"
        sinais.append("risco_juridico_ou_reputacao")
        if intencao not in {"reclamacao", "cancelamento", "sem_interesse"}:
            # Advogado nao e so orcamento, nem so duvida ou saudacao.
            sinais.append("risco_nao_e_so_orcamento")
            intencao = "reclamacao"
            if urgencia == "media":
                urgencia = "alta"
    elif intencao in {"reclamacao", "cancelamento"}:
        risco = "medio"

    sentimento = "negativo" if intencao in {"reclamacao", "cancelamento"} or risco == "alto" else "neutro"
    if objecao_preco_lead and _match_nao_negado(_PRECO_REPROVADO, t):
        sentimento = "negativo"
    if (risco != "alto" and intencao not in {"reclamacao", "cancelamento"}
            and not (objecao_preco_lead and _match_nao_negado(_PRECO_REPROVADO, t))
            and _algum(t, ["obrigado", "perfeito", "gostei", "fechado", "otimo"])):
        sentimento = "positivo"

    janela_aberta: Optional[bool] = None
    exige_template = False
    if ultima_mensagem_cliente is not None:
        status = status_janela_24h(ultima_mensagem_cliente, agora)
        janela_aberta = status["dentro_janela"]
        exige_template = status["exige_template_aprovado"]
        if status["timestamp_futuro"]:
            sinais.append("timestamp_futuro")
        if exige_template:
            sinais.append("janela_24h_fechada")

    return ClassificacaoWhatsApp(
        intencao=intencao, urgencia=urgencia, objecao=objecao, risco=risco,
        sentimento=sentimento,
        requer_aprovacao_humana=risco == "alto" or exige_template or opt_out,
        sinais=sinais, janela_24h_aberta=janela_aberta,
        exige_template_aprovado=exige_template, opt_out=opt_out)


def gerar_rascunho_whatsapp(c: ClassificacaoWhatsApp, nome: str = "",
                            ultima_mensagem_cliente: Optional[datetime] = None,
                            agora: Optional[datetime] = None,
                            opt_out: bool = False,
                            texto_original: str = "") -> str:
    """Rascunho para aprovacao. Sem preco, prazo ou resultado inventado.

    Fora da janela de 24 horas o rascunho sai marcado como template
    aprovado necessario, nunca como texto livre enviavel.
    """
    # Opt-out manda no rascunho mesmo com classificacao forjada
    # de orcamento: sinal gravado, parametro ou texto original
    # com opt-out barram pitch, preco e insistencia.
    if (opt_out or getattr(c, "opt_out", False)
            or "opt_out" in (c.sinais or [])
            or (texto_original and detectar_opt_out(texto_original))):
        return ("[opt-out registrado, nao enviar marketing] "
                "Entendido, registrado aqui. Nao vou mais mandar "
                "mensagens. Se precisar, voce chama.")
    nome_limpo = _texto_limpo(nome)
    if nome_limpo and _eh_placeholder(nome_limpo):
        nome_limpo = ""
    saudacao = f"Oi, {nome_limpo}. " if nome_limpo else "Oi. "
    if c.intencao == "orcamento" and c.objecao == "preco" and c.risco != "alto":
        # Lead com objecao de preco: acolhe, pede medida e bairro
        # para ver opcao mais enxuta, sem prometer desconto.
        base = (saudacao + "Entendo o preco. Para eu ver a opcao mais "
                "enxuta certinha, sem cortar o que importa, me manda o "
                "tipo de servico, a medida ou o modelo, e o bairro?")
    elif c.risco == "alto":
        base = (saudacao + "Recebi sua mensagem e vou passar agora para o responsavel "
                "tratar pessoalmente. Me confirma o melhor telefone para retorno?")
    else:
        modelos = {
            "orcamento": "Consigo te passar o orcamento certinho. Me manda o tipo de servico, a medida ou o modelo, e o bairro?",
            "agendamento": "Consigo agendar. Qual dia e periodo funcionam melhor para voce?",
            "reclamacao": "Sinto muito pelo transtorno. Me conta o que aconteceu e quando foi o servico, que eu priorizo a solucao.",
            "cancelamento": "Entendido, vou registrar aqui. Posso saber o motivo para melhorar nosso atendimento?",
            "sem_interesse": "Entendido, obrigado pelo retorno. Nao vou insistir. Se precisar depois, e so chamar.",
            "objecao_preco": "Entendo. Para comparar justo, me manda o que esta incluso na outra proposta que eu confiro item a item com voce.",
            "duvida": "Boa pergunta. Me detalha um pouco mais que eu respondo direto, sem enrolacao.",
            "saudacao": "Tudo bem? Me conta o que voce precisa que eu ja te ajudo.",
        }
        base = saudacao + modelos.get(c.intencao, "Recebi. Me detalha o que voce precisa que eu ja te ajudo.")

    exige_template = c.exige_template_aprovado
    timestamp_futuro = "timestamp_futuro" in c.sinais
    if ultima_mensagem_cliente is not None:
        status = status_janela_24h(ultima_mensagem_cliente, agora)
        exige_template = status["exige_template_aprovado"]
        timestamp_futuro = status["timestamp_futuro"]
    if exige_template and timestamp_futuro:
        return ("[template aprovado necessario, timestamp futuro, "
                "janela de 24h fechada] " + base)
    if exige_template:
        return "[template aprovado necessario, janela de 24h fechada] " + base
    return base


# ------------------------------------------------- item 10, suporte
# A fonte resolvida manda no SLA, com a mesma barra do dinheiro
# contra fonte falsa: dict ou FonteUnica fabricada fora de registro
# nao entra. Tabela da fonte publicada vale mesmo diferente da
# referencia abaixo, e versao nova no registro vale na leitura
# seguinte. A referencia e o retrato da fonte oficial padrao.
# Divergencia interna, primeira_resposta_suporte diferente da
# critica da tabela, ja reprova na validacao interna da fonte.
SLA_SUPORTE_MINUTOS_PADRAO = {  # prioridade: (primeira_resposta_min, resolucao_min)
    "critica": (60, 480),
    "alta": (240, 1440),
    "media": (480, 4320),
    "baixa": (1440, 7200),
}
SLA_HORAS = {prioridade: (resposta // 60, resolucao // 60)
             for prioridade, (resposta, resolucao) in SLA_SUPORTE_MINUTOS_PADRAO.items()}
PRIORIDADES_SUPORTE = tuple(SLA_SUPORTE_MINUTOS_PADRAO)


def _validar_ordem_sla(tabela: dict[str, tuple[int, int]]) -> None:
    ordem = [tabela[p] for p in PRIORIDADES_SUPORTE]
    if any(ordem[i][0] > ordem[i + 1][0] or ordem[i][1] > ordem[i + 1][1]
           for i in range(len(ordem) - 1)):
        raise ValueError("tabela de SLA fora de ordem por prioridade")


def _tabela_da_fonte_resolvida(
        resolvida: FonteUnica) -> dict[str, tuple[int, int]]:
    """Tabela canonica sla_suporte_minutos da fonte ja resolvida.

    A prioridade normal da fonte e a media da entrega. Prazo fora
    de inteiro positivo, resposta apos resolucao ou ordem quebrada
    levanta erro nomeado, tabela nao se inventa nem se conserta.
    """
    tabela = resolvida.sla_suporte_minutos
    if not isinstance(tabela, Mapping) or not tabela:
        raise ValueError("fonte sem sla_suporte_minutos valido")
    lida: dict[str, tuple[int, int]] = {}
    for prioridade in PRIORIDADES_SUPORTE:
        chave = prioridade
        if chave not in tabela and prioridade == "media" and "normal" in tabela:
            chave = "normal"
        faixa = tabela.get(chave)
        if not isinstance(faixa, Mapping):
            raise ValueError(f"tabela de SLA da fonte sem prioridade {prioridade}")
        par = (faixa.get("primeira_resposta"), faixa.get("resolucao"))
        if not all(_eh_int(v) and v > 0 for v in par):
            raise ValueError("tabela de SLA da fonte com prazo invalido")
        if par[0] >= par[1]:
            raise ValueError(
                "tabela de SLA da fonte com resposta apos a resolucao")
        lida[prioridade] = par  # type: ignore[assignment]
    _validar_ordem_sla(lida)
    return lida


def divergencias_sla_fonte(fonte: Any = None,
                           registro_fonte: Any = None,
                           hash_esperado: Any = None) -> list[str]:
    """Divergencia interna da fonte resolvida, nunca contra a referencia.

    Tabela publicada diferente da referencia nao e divergencia, e o
    SLA vigente. Fonte falsa ou internamente divergente nao chega
    aqui como lista, levanta o erro nomeado da barra, igual ao
    dinheiro, entao fonte valida devolve lista vazia.
    """
    resolvida = _resolver_fonte(fonte, registro_fonte, hash_esperado)
    lida = _tabela_da_fonte_resolvida(resolvida)
    primeira = _sla_minutos_fonte(resolvida, "primeira_resposta_suporte")
    if primeira is not None and primeira != lida["critica"][0]:
        return [f"primeira_resposta_suporte na fonte {primeira} minutos, "
                f"critica da tabela da fonte {lida['critica'][0]} minutos"]
    return []


def tabela_sla_suporte_minutos(fonte: Any = None,
                               exigir_alinhamento: bool = False,
                               registro_fonte: Any = None,
                               hash_esperado: Any = None) -> dict[str, tuple[int, int]]:
    """Tabela de SLA vigente, da fonte resolvida na chamada.

    So oficial, igual a oficial ou publicada em registro. Dict e
    fabricada solta sao barrados. Registro com versao nova vale na
    leitura seguinte, sem copia guardada. Com exigir_alinhamento,
    divergencia interna reprova em vez de entregar a tabela.
    """
    resolvida = _resolver_fonte(fonte, registro_fonte, hash_esperado)
    lida = _tabela_da_fonte_resolvida(resolvida)
    primeira = _sla_minutos_fonte(resolvida, "primeira_resposta_suporte")
    if exigir_alinhamento and primeira is not None and primeira != lida["critica"][0]:
        raise ValueError(
            "fonte com SLA interno divergente: "
            f"primeira_resposta_suporte na fonte {primeira} minutos, "
            f"critica da tabela da fonte {lida['critica'][0]} minutos")
    return lida


def tabela_sla_suporte_horas(fonte: Any = None,
                             registro_fonte: Any = None,
                             hash_esperado: Any = None) -> dict[str, tuple[float, float]]:
    return {prioridade: (resposta / 60, resolucao / 60)
            for prioridade, (resposta, resolucao)
            in tabela_sla_suporte_minutos(
                fonte, registro_fonte=registro_fonte,
                hash_esperado=hash_esperado).items()}


def _janela_suporte_fonte(resolvida: FonteUnica) -> tuple[set[int], int, int]:
    dias = resolvida.suporte_dias_semana
    inicio = resolvida.suporte_inicio_hora
    fim = resolvida.suporte_fim_hora
    if (not isinstance(dias, tuple) or not dias
            or any(not _eh_int(d) or not (0 <= d <= 6) for d in dias)
            or not _eh_int(inicio) or not _eh_int(fim)
            or not (0 <= inicio < fim <= 24)):
        raise ValueError("fonte sem horario comercial de suporte valido")
    return set(dias), inicio, fim


def _proxima_abertura_suporte(momento: datetime, dias: set[int],
                              inicio_hora: int) -> datetime:
    candidato = momento.replace(hour=inicio_hora, minute=0, second=0,
                                microsecond=0)
    if momento <= candidato and momento.weekday() in dias:
        return candidato
    candidato += timedelta(days=1)
    while candidato.weekday() not in dias:
        candidato += timedelta(days=1)
    return candidato


def somar_minutos_uteis_suporte(inicio: datetime, minutos: int,
                                fonte: Any = None,
                                registro_fonte: Any = None,
                                hash_esperado: Any = None) -> datetime:
    """Soma minutos de SLA so dentro do horario comercial da fonte.

    Dias e horas vem da fonte selada, seg a sab 8h as 18h no
    padrao canonico. Ticket aberto domingo ou a noite comeca a
    contar na proxima abertura, prazo que cai no fechamento vale
    no fechamento, e o resto continua no dia util seguinte. O
    fuso do ticket e o fuso do suporte, sem conversao inventada.
    """
    if not _eh_int(minutos) or minutos < 0:
        raise ValueError("minutos de SLA devem ser inteiro >= 0")
    resolvida = _resolver_fonte(fonte, registro_fonte, hash_esperado)
    dias, inicio_hora, fim_hora = _janela_suporte_fonte(resolvida)
    momento = _normalizar_momento(inicio)
    restante = timedelta(minutes=minutos)
    while True:
        abertura = momento.replace(hour=inicio_hora, minute=0,
                                   second=0, microsecond=0)
        fechamento = momento.replace(hour=fim_hora, minute=0,
                                     second=0, microsecond=0)
        if momento.weekday() not in dias or momento >= fechamento:
            momento = _proxima_abertura_suporte(momento, dias, inicio_hora)
            continue
        if momento < abertura:
            momento = abertura
            continue
        disponivel = fechamento - momento
        if restante <= disponivel:
            return momento + restante
        restante -= disponivel
        momento = _proxima_abertura_suporte(fechamento, dias, inicio_hora)


def minutos_uteis_entre_suporte(inicio: datetime, fim: datetime,
                                fonte: Any = None,
                                registro_fonte: Any = None,
                                hash_esperado: Any = None) -> int:
    """Minutos comerciais entre dois momentos, sinal incluido."""
    resolvida = _resolver_fonte(fonte, registro_fonte, hash_esperado)
    dias, inicio_hora, fim_hora = _janela_suporte_fonte(resolvida)
    a = _normalizar_momento(inicio)
    b = _normalizar_momento(fim)
    if b < a:
        return -minutos_uteis_entre_suporte(
            b, a, fonte=resolvida)
    total = 0.0
    dia = a.replace(hour=0, minute=0, second=0, microsecond=0)
    ultimo = b.replace(hour=0, minute=0, second=0, microsecond=0)
    while dia <= ultimo:
        if dia.weekday() in dias:
            abertura = dia.replace(hour=inicio_hora)
            fechamento = dia.replace(hour=fim_hora)
            comeco = max(a, abertura)
            termino = min(b, fechamento)
            if termino > comeco:
                total += (termino - comeco).total_seconds() / 60
        dia += timedelta(days=1)
    return int(total)


def validar_ticket_suporte(ticket: Any, ator: Any = "") -> ResultadoValidacao:
    """Verdade do ticket: dono nomeado, cliente e tempos coerentes.

    Dono placeholder, papel generico solto, cliente fingido e
    tempo trocado reprovam, inclusive dono mutado depois da
    criacao do ticket.
    """
    erros: list[str] = []
    if not isinstance(ticket, TicketSuporte):
        return ResultadoValidacao(ok=False, erros=["ticket deve ser TicketSuporte"])
    if not _id_valido(ticket.cliente_id):
        erros.append("cliente_id do ticket invalido ou placeholder")
    assunto = _texto_limpo(ticket.assunto)
    if not assunto or (_eh_placeholder(assunto) and len(assunto) > 2):
        erros.append("assunto do ticket placeholder nao e fato")
    erros.extend(validar_ator(
        ticket.dono, "dono do ticket", exigir_nome_proprio=True).erros)
    if ticket.prioridade not in SLA_SUPORTE_MINUTOS_PADRAO:
        erros.append("prioridade do ticket fora do catalogo")
    try:
        aberto = _normalizar_momento(ticket.aberto_em)
        for campo in ("primeira_resposta_em", "resolvido_em"):
            valor = getattr(ticket, campo)
            if valor is not None and _normalizar_momento(valor) < aberto:
                erros.append(f"{campo} antes da abertura do ticket")
        if (ticket.primeira_resposta_em and ticket.resolvido_em
                and _normalizar_momento(ticket.resolvido_em)
                < _normalizar_momento(ticket.primeira_resposta_em)):
            erros.append("resolucao antes da primeira resposta")
    except (ValueError, TypeError):
        erros.append("tempos do ticket devem ser datetime")
    if ator != "":
        erros.extend(validar_ator(ator, "ator do suporte").erros)
    return ResultadoValidacao(ok=not erros, erros=erros,
                              prontidao_pct=100.0 if not erros else 0.0)


def validar_verdade_suporte(ticket: Any = None, ator: Any = "",
                            dono: Any = "") -> ResultadoValidacao:
    erros: list[str] = []
    if ticket is not None:
        erros.extend(validar_ticket_suporte(ticket).erros)
    if dono != "":
        erros.extend(validar_ator(
            dono, "dono do ticket", exigir_nome_proprio=True).erros)
    if ator != "":
        erros.extend(validar_ator(ator, "ator do suporte").erros)
    if ticket is None and ator == "" and dono == "":
        erros.append("nada para validar no suporte")
    return ResultadoValidacao(ok=not erros, erros=erros,
                              prontidao_pct=100.0 if not erros else 0.0)


def definir_prioridade(impacto: str, urgencia: str) -> str:
    """Impacto e urgencia: alto, medio ou baixo."""
    tabela = {("alto", "alto"): "critica", ("alto", "medio"): "alta",
              ("alto", "baixo"): "alta", ("medio", "alto"): "alta",
              ("medio", "medio"): "media", ("medio", "baixo"): "media",
              ("baixo", "alto"): "media", ("baixo", "medio"): "baixa",
              ("baixo", "baixo"): "baixa"}
    chave = (_sem_acento(impacto), _sem_acento(urgencia))
    sinonimo = {"alta": "alto", "baixa": "baixo", "media": "medio"}
    chave = (sinonimo.get(chave[0], chave[0]), sinonimo.get(chave[1], chave[1]))
    if chave not in tabela:
        raise ValueError("impacto e urgencia devem ser alto, medio ou baixo")
    return tabela[chave]


@dataclass
class TicketSuporte:
    """Ticket com dono obrigatorio, sem dono nao nasce nem entra na fila."""
    cliente_id: str
    assunto: str
    prioridade: str
    aberto_em: datetime
    primeira_resposta_em: Optional[datetime] = None
    resolvido_em: Optional[datetime] = None
    dono: str = ""

    def __post_init__(self) -> None:
        self.cliente_id = str(self.cliente_id or "").strip()
        self.assunto = str(self.assunto or "").strip()
        self.dono = str(self.dono or "").strip()
        self.prioridade = _sem_acento(str(self.prioridade or "")).strip()
        if self.prioridade == "normal":  # nome da media na fonte
            self.prioridade = "media"
        if not _id_valido(self.cliente_id) or not self.assunto:
            raise ValueError("ticket exige cliente_id valido e assunto")
        if _eh_placeholder(self.assunto) and len(self.assunto) > 2:
            raise ValueError("assunto do ticket placeholder nao e fato")
        verdade_dono = validar_ator(
            self.dono, "dono do ticket", exigir_nome_proprio=True)
        if not verdade_dono.ok:
            raise ValueError(
                "ticket sem dono de verdade nao nasce: "
                + "; ".join(verdade_dono.erros))
        if self.prioridade not in SLA_SUPORTE_MINUTOS_PADRAO:
            raise ValueError("prioridade deve ser critica, alta, media ou baixa")
        self.aberto_em = _normalizar_momento(self.aberto_em)
        if self.primeira_resposta_em is not None:
            self.primeira_resposta_em = _normalizar_momento(self.primeira_resposta_em)
            if self.primeira_resposta_em < self.aberto_em:
                raise ValueError("primeira resposta antes da abertura do ticket")
        if self.resolvido_em is not None:
            self.resolvido_em = _normalizar_momento(self.resolvido_em)
            if self.resolvido_em < self.aberto_em:
                raise ValueError("resolucao antes da abertura do ticket")
            if self.primeira_resposta_em and self.resolvido_em < self.primeira_resposta_em:
                raise ValueError("resolucao antes da primeira resposta")


    def como_dict(self) -> dict:
        dados = asdict(self)
        for campo in ("aberto_em", "primeira_resposta_em", "resolvido_em"):
            valor = dados.get(campo)
            dados[campo] = (valor.isoformat()
                            if isinstance(valor, datetime) else valor)
        return dados

    to_dict = como_dict

    @classmethod
    def de_dict(cls, dados: dict) -> "TicketSuporte":
        dados = dict(dados or {})
        for campo in ("aberto_em", "primeira_resposta_em", "resolvido_em"):
            if campo in dados and dados[campo] is not None:
                dados[campo] = _momento_de_valor(dados[campo]) or dados[campo]
        campos = {f for f in cls.__dataclass_fields__}  # type: ignore[attr-defined]
        return cls(**{k: v for k, v in dados.items() if k in campos})

    from_dict = de_dict

    def transferir_para(self, novo_dono: str) -> dict:
        novo = _texto_limpo(novo_dono)
        verdade = validar_ator(
            novo, "novo dono do ticket", exigir_nome_proprio=True)
        if not verdade.ok:
            raise ValueError(
                "transferencia exige novo dono nomeado: "
                + "; ".join(verdade.erros))
        anterior = self.dono
        self.dono = novo
        return {"dono_anterior": anterior, "dono_atual": novo}

    def prazos(self, fonte: Any = None, registro_fonte: Any = None,
               hash_esperado: Any = None,
               horario_comercial: bool = True) -> dict:
        """Prazos do SLA, relogio comercial da fonte por padrao.

        horario_comercial=False e o relogio corrido antigo, so
        para comparacao nomeada, nao e o SLA que governa.
        """
        verdade = validar_ticket_suporte(self)
        if not verdade.ok:
            raise ValueError("; ".join(verdade.erros))
        resolvida = _resolver_fonte(fonte, registro_fonte, hash_esperado)
        resposta_min, resolucao_min = _tabela_da_fonte_resolvida(
            resolvida)[self.prioridade]
        if not horario_comercial:
            return {"resposta_ate": self.aberto_em + timedelta(minutes=resposta_min),
                    "resolucao_ate": self.aberto_em + timedelta(minutes=resolucao_min),
                    "relogio_sla": "corrido"}
        return {
            "resposta_ate": somar_minutos_uteis_suporte(
                self.aberto_em, resposta_min, fonte=resolvida),
            "resolucao_ate": somar_minutos_uteis_suporte(
                self.aberto_em, resolucao_min, fonte=resolvida),
            "relogio_sla": "horario_comercial"}

    def status_sla(self, agora: datetime, fonte: Any = None,
                   registro_fonte: Any = None,
                   hash_esperado: Any = None,
                   horario_comercial: bool = True) -> dict:
        momento = _normalizar_momento(agora)
        resolvida = _resolver_fonte(fonte, registro_fonte, hash_esperado)
        p = self.prazos(resolvida, horario_comercial=horario_comercial)
        resp = self.primeira_resposta_em or momento
        resol = self.resolvido_em or momento
        if horario_comercial:
            minutos_resp = minutos_uteis_entre_suporte(
                resp, p["resposta_ate"], fonte=resolvida)
            minutos_resol = minutos_uteis_entre_suporte(
                resol, p["resolucao_ate"], fonte=resolvida)
        else:
            minutos_resp = int((p["resposta_ate"] - resp).total_seconds() // 60)
            minutos_resol = int((p["resolucao_ate"] - resol).total_seconds() // 60)
        return {"cliente_id": self.cliente_id, "dono": self.dono,
                "prioridade": self.prioridade,
                "resposta_ate": p["resposta_ate"].isoformat(),
                "resolucao_ate": p["resolucao_ate"].isoformat(),
                "resposta_violada": resp > p["resposta_ate"],
                "resolucao_violada": resol > p["resolucao_ate"],
                "minutos_para_resposta": minutos_resp,
                "minutos_para_resolucao": minutos_resol,
                "relogio_sla": p["relogio_sla"],
                "resolvido": self.resolvido_em is not None}


def fila_suporte(tickets: Iterable[TicketSuporte], fonte: Any = None,
                 registro_fonte: Any = None,
                 hash_esperado: Any = None,
                 horario_comercial: bool = True) -> list[TicketSuporte]:
    """Fila unica ordenada por prazo de resolucao, resolvidos fora.

    Fonte resolvida uma vez para a fila inteira, fonte falsa barra
    mesmo com fila vazia, para nao passar em silencio.
    """
    resolvida = _resolver_fonte(fonte, registro_fonte, hash_esperado)
    tabela = _tabela_da_fonte_resolvida(resolvida)

    def prazos(ticket: TicketSuporte) -> tuple[datetime, datetime]:
        verdade = validar_ticket_suporte(ticket)
        if not verdade.ok:
            raise ValueError("; ".join(verdade.erros))
        resposta_min, resolucao_min = tabela[ticket.prioridade]
        if not horario_comercial:
            return (ticket.aberto_em + timedelta(minutes=resolucao_min),
                    ticket.aberto_em + timedelta(minutes=resposta_min))
        return (somar_minutos_uteis_suporte(
                    ticket.aberto_em, resolucao_min, fonte=resolvida),
                somar_minutos_uteis_suporte(
                    ticket.aberto_em, resposta_min, fonte=resolvida))

    abertos = [t for t in tickets if t.resolvido_em is None]
    return sorted(abertos, key=lambda t: (*prazos(t), t.aberto_em))


def avaliar_qualidade_suporte(checklist: dict[str, bool],
                              dono: Any = "") -> dict:
    """Qualidade por checklist unico, nota de 0 a 100."""
    itens = ["respondeu_no_prazo", "resolveu_sem_retrabalho", "tom_respeitoso",
             "registrou_na_timeline", "cliente_confirmou", "dono_responsavel"]
    if not checklist:
        return {"nota": 0.0, "aprovado": False, "faltaram": itens}
    if type(checklist) is not dict:
        raise ValueError("checklist de qualidade deve ser mapa de bool")
    desconhecidos = sorted(set(checklist) - set(itens))
    if desconhecidos:
        raise ValueError(
            "checklist com item desconhecido: " + ", ".join(desconhecidos))
    if any(type(v) is not bool for v in checklist.values()):
        raise ValueError("checklist de qualidade so aceita bool de verdade")
    faltaram = [i for i in itens if checklist.get(i) is not True]
    if dono != "" and not _ator_valido(dono, exigir_nome_proprio=True):
        if "dono_responsavel" not in faltaram:
            faltaram.append("dono_responsavel")
    nota = round(100.0 * (len(itens) - len(faltaram)) / len(itens), 1)
    return {"nota": nota, "aprovado": nota >= 80.0, "faltaram": faltaram}


__all__ = [
    "ResultadoValidacao", "telefone_br_valido", "email_valido",
    "documento_valido", "Nicho", "PRONTIDAO_MINIMA_ONBOARDING_PCT",
    "OnboardingComercial", "validar_onboarding", "proxima_acao_onboarding",
    "prazo_inicio_onboarding", "status_sla_inicio_onboarding",
    "PILARES", "Pauta", "gerar_pautas", "MetricaSocial", "ProvaColetada",
    "validar_prova", "ColetaUnicaProvas", "validar_nap", "validar_schema",
    "validar_robots", "validar_canonical", "RodadaGEO", "PainelPromptsGEO",
    "normalizar_motor_geo",
    "TEMPO_RESPOSTA_MAXIMO_MIN", "tempo_resposta_maximo_min", "ContratoCampanha",
    "validar_contrato_campanha", "DecisaoTrafego", "MetricasCampanha",
    "Decisao", "motor_decisao_trafego", "atribuir_lead", "TIPOS_EVENTO",
    "EventoCRM", "TimelineUnica", "JANELA_WHATSAPP_HORAS",
    "ClassificacaoWhatsApp", "status_janela_24h", "pode_enviar_texto_livre",
    "classificar_whatsapp", "gerar_rascunho_whatsapp",
    "SLA_SUPORTE_MINUTOS_PADRAO", "SLA_HORAS", "PRIORIDADES_SUPORTE",
    "tabela_sla_suporte_minutos", "tabela_sla_suporte_horas",
    "divergencias_sla_fonte",
    "definir_prioridade", "TicketSuporte", "fila_suporte",
    "avaliar_qualidade_suporte", "FonteUnica", "FonteRegistry",
]
