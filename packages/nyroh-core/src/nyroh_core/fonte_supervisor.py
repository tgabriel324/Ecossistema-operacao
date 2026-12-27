"""Camada 1 Nyroh: fonte unica, supervisor mecanico e cerebros.

Somente biblioteca padrao. Sem gasto, envio, apagar ou fechar negocio.
Regras vindas da conversa: oferta R$ 1.000, downsell R$ 380,
suporte segunda a sabado das 8h as 18h, sem promessa de resultado,
sem fidelidade, lead quente para o closer em ate 5 minutos.
"""
from __future__ import annotations

import copy
import hashlib
import hmac
import json
import os
import re
import sqlite3
import unicodedata
import uuid
from collections.abc import Mapping
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import MappingProxyType
from typing import Any

__all__ = [
    "APELIDOS_FONTE", "CAMADAS", "CHAVES_PROTEGIDAS_MAE", "Cerebros",
    "Divergencia", "EntradaCerebro", "FonteRegistry", "FonteUnica",
    "Supervisor", "fonte_padrao", "reiniciar_fonte_padrao",
    "resetar_fonte_padrao",
]

# ---------------------------------------------------------------- fonte unica

PRIORIDADES_SUPORTE = ("critica", "alta", "normal", "baixa")
SLA_OBRIGATORIOS = (
    "primeira_resposta_suporte",
    "lead_quente_para_closer",
    "onboarding_inicio",
    "checkpoint_missao",
)
LEAD_QUENTE_TETO_MINUTOS = 5
CHECKPOINT_TETO_MINUTOS = 5

CHAVES_PROTEGIDAS_MAE = frozenset({
    "versao_fonte", "hash_fonte", "vigente_desde",
    "oferta_centavos", "downsell_centavos", "suporte_dias_semana",
    "suporte_inicio_hora", "suporte_fim_hora", "suporte_horario",
    "sla_minutos", "sla_suporte_minutos", "promessa_resultado",
    "fidelidade_meses",
})

# Apelidos conhecidos apontam para o campo canonico da fonte, na mesma
# unidade (centavos). Apelido nao e campo livre: preco e oferta valem
# como oferta_centavos na divergencia e nos cerebros, hash e versao
# valem como hash_fonte e versao_fonte. Chave normalizada sem acento,
# sem caixa e com espaco ou hifen virando sublinhado.
APELIDOS_FONTE = {
    "versao": "versao_fonte",
    "versao_da_fonte": "versao_fonte",
    "hash": "hash_fonte",
    "fonte_hash": "hash_fonte",
    "hash_da_fonte": "hash_fonte",
    "preco": "oferta_centavos",
    "oferta": "oferta_centavos",
    "preco_oferta": "oferta_centavos",
    "oferta_preco": "oferta_centavos",
    "preco_centavos": "oferta_centavos",
    "valor_oferta": "oferta_centavos",
    "oferta_valor": "oferta_centavos",
    "mensalidade": "oferta_centavos",
    "mensalidade_centavos": "oferta_centavos",
    "mensalidade_preco": "oferta_centavos",
    "preco_mensal": "oferta_centavos",
    "valor_mensal": "oferta_centavos",
    "preco_assinatura": "oferta_centavos",
    "preco_da_assinatura": "oferta_centavos",
    "valor_assinatura": "oferta_centavos",
    "valor_da_assinatura": "oferta_centavos",
    "assinatura": "oferta_centavos",
    "assinatura_mensal": "oferta_centavos",
    "assinatura_centavos": "oferta_centavos",
    # Apelidos genericos de dinheiro tambem sao a oferta protegida,
    # na mesma unidade de centavos. Valor, ticket ou investimento
    # soltos nunca viram campo livre nem aviso: ou batem com a fonte,
    # ou sao divergencia bloqueante e nao viram vigente nos cerebros.
    "valor": "oferta_centavos",
    "valor_final": "oferta_centavos",
    "valor_cheio": "oferta_centavos",
    "preco_final": "oferta_centavos",
    "preco_cheio": "oferta_centavos",
    "ticket": "oferta_centavos",
    "ticket_mensal": "oferta_centavos",
    "investimento": "oferta_centavos",
    "investimento_mensal": "oferta_centavos",
    "custo": "oferta_centavos",
    "custo_mensal": "oferta_centavos",
    "downsell": "downsell_centavos",
    "preco_downsell": "downsell_centavos",
    "downsell_preco": "downsell_centavos",
    "valor_downsell": "downsell_centavos",
    "fidelidade": "fidelidade_meses",
    "promessa": "promessa_resultado",
    "promessa_de_resultado": "promessa_resultado",
    "suporte_inicio": "suporte_inicio_hora",
    "inicio_suporte": "suporte_inicio_hora",
    "suporte_fim": "suporte_fim_hora",
    "fim_suporte": "suporte_fim_hora",
    # Horario solto e o horario de suporte protegido, par
    # [inicio, fim] da fonte. Horario diferente nao vale em nicho
    # nem cliente e, alegado contra a fonte, e bloqueante.
    "horario": "suporte_horario",
    "horarios": "suporte_horario",
    "horario_suporte": "suporte_horario",
    "horario_de_suporte": "suporte_horario",
    "suporte_horario": "suporte_horario",
    "horario_atendimento": "suporte_horario",
    "horario_de_atendimento": "suporte_horario",
    "horario_funcionamento": "suporte_horario",
    "funcionamento": "suporte_horario",
    "dias_suporte": "suporte_dias_semana",
    "suporte_dias": "suporte_dias_semana",
    "sla": "sla_minutos",
    "sla_suporte": "sla_suporte_minutos",
    "vigencia": "vigente_desde",
    "vigente": "vigente_desde",
    "inicio_vigencia": "vigente_desde",
    "parcela": "oferta_centavos",
    "parcelas": "oferta_centavos",
    "parcela_mensal": "oferta_centavos",
    "quantia": "oferta_centavos",
    "quantia_total": "oferta_centavos",
    "montante": "oferta_centavos",
    "montante_total": "oferta_centavos",
    "anuidade": "oferta_centavos",
    "fatura": "oferta_centavos",
    "fatura_mensal": "oferta_centavos",
    "total_a_pagar": "oferta_centavos",
    "a_pagar": "oferta_centavos",
}


def _normalizar_chave(chave: Any) -> str:
    bruto = str(chave).strip()
    # camelCase vira snake_case: precoPromocional e preco_promocional
    # sao a mesma chave, apelido nao escapa pela caixa interna.
    bruto = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", bruto)
    bruto = re.sub(r"(?<=[A-Z])(?=[A-Z][a-z])", "_", bruto)
    texto = unicodedata.normalize("NFKD", bruto.casefold())
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    # Ponto fica, e separador de caminho sla_minutos.<chave>. Qualquer
    # outro separador, espaco, hifen, barra, dois pontos, vira _.
    return re.sub(r"[^a-z0-9.]+", "_", texto).strip("_.")


# Raizes que denunciam preco da oferta em qualquer combinacao. Apelido
# fora do catalogo APELIDOS_FONTE nao vira campo livre nos cerebros:
# preco_promocional, valor_com_desconto, mensalidade_especial,
# precoPromocional e preco.final sao a oferta protegida canonica.
_RAIZES_PRECO_FORTE = frozenset({
    "preco", "precos", "price", "pricing", "oferta", "ofertas",
    "mensalidade", "mensalidades", "assinatura", "assinaturas",
    "ticket", "tickets", "investimento", "investimentos", "desconto",
    "promocional", "promocao", "fee", "subscription", "custa",
    "downsell", "parcela", "parcelas", "quantia", "quantias",
    "montante", "montantes", "anuidade", "fatura", "faturas",
    "boleto", "debito", "debitos", "saldo", "devido", "devida",
    "pagar", "payable", "billing", "cost", "rate", "tarifa",
    "tarifas", "remuneracao", "honorario", "honorarios",
})
_RAIZES_PRECO_FRACA = frozenset({
    "valor", "valores", "custo", "custos", "pagamento", "cobranca",
    "plano", "mensal", "centavos", "reais", "amount", "charge",
    "total", "credito", "pix", "cartao", "dinheiro", "grana",
})
_MODIFICADORES_PRECO = frozenset({
    "final", "total", "mensal", "cliente", "especial", "promocional",
    "desconto", "assinatura", "oferta", "plano", "servico", "nyroh",
    "cobrado", "cobrada", "contrato", "recorrente", "unico", "cheio",
    "liquido", "bruto", "com", "sem", "preco", "valor", "pagamento",
    "cobranca", "centavos", "reais", "downsell",
})


def _canonico_protegido(normalizado: str) -> str | None:
    """Campo canonico protegido de uma chave normalizada, ou None.

    Catalogo primeiro, padrao depois: qualquer combinacao com raiz de
    preco e a oferta protegida, downsell e o downsell protegido,
    horario de atendimento e o horario de suporte, e assim por diante.
    Chave sem raiz protegida devolve None e pode ser campo livre.
    """
    if normalizado in APELIDOS_FONTE:
        return APELIDOS_FONTE[normalizado]
    if normalizado in CHAVES_PROTEGIDAS_MAE:
        return normalizado
    tokens = [t for t in re.split(r"[_.]", normalizado) if t]
    conjunto = set(tokens)
    if "downsell" in conjunto:
        return "downsell_centavos"
    if conjunto & _RAIZES_PRECO_FORTE:
        return "oferta_centavos"
    if conjunto & _RAIZES_PRECO_FRACA and (
            len(tokens) == 1 or conjunto & _MODIFICADORES_PRECO):
        return "oferta_centavos"
    if "fidelidade" in conjunto:
        return "fidelidade_meses"
    if "promessa" in conjunto:
        return "promessa_resultado"
    if "hash" in conjunto:
        return "hash_fonte"
    if "versao" in conjunto and "fonte" in conjunto:
        return "versao_fonte"
    if conjunto & {"horario", "horarios", "funcionamento"} and conjunto & {
            "suporte", "atendimento", "funcionamento", "comercial",
            "horario", "horarios"}:
        return "suporte_horario"
    if "dias" in conjunto and conjunto & {"suporte", "atendimento"}:
        return "suporte_dias_semana"
    if "sla" in conjunto:
        return "sla_suporte_minutos" if "suporte" in conjunto \
            else "sla_minutos"
    return None


def _contem_chave_protegida(valor: Any) -> str | None:
    """Primeira chave protegida aninhada em mapa ou lista, ou None."""
    if isinstance(valor, Mapping):
        for chave, item in valor.items():
            canonico = _canonico_protegido(_normalizar_chave(chave))
            if canonico is not None:
                return canonico
            achado = _contem_chave_protegida(item)
            if achado is not None:
                return achado
    elif isinstance(valor, (list, tuple)):
        for item in valor:
            achado = _contem_chave_protegida(item)
            if achado is not None:
                return achado
    return None


def _igual_estrito(esperado: Any, recebido: Any) -> bool:
    """Igualdade com tipo: float e bool nunca passam por inteiro.

    100000.0, 5.0 e True divergem de 100000, 5 e 1 mesmo com == em
    Python. Lista de dias aceita lista ou tupla de inteiros exatos.
    """
    if isinstance(esperado, bool):
        return isinstance(recebido, bool) and recebido == esperado
    if isinstance(esperado, int):
        return type(recebido) is int and recebido == esperado
    if isinstance(esperado, str):
        return isinstance(recebido, str) and recebido == esperado
    if isinstance(esperado, list):
        return (isinstance(recebido, (list, tuple))
                and len(recebido) == len(esperado)
                and all(_igual_estrito(esperado_item, item)
                        for item, esperado_item in zip(recebido, esperado)))
    if isinstance(esperado, Mapping):
        return (isinstance(recebido, Mapping)
                and set(recebido) == set(esperado)
                and all(_igual_estrito(esperado[chave], recebido[chave])
                        for chave in esperado))
    return type(recebido) is type(esperado) and recebido == esperado


def _par_horario(recebido: Any) -> list[int] | None:
    """Horario alegado como par [inicio, fim], ou None se nao e par.

    Aceita [8, 18], mapa com inicio e fim e texto no formato
    8h as 18h, 08:00-18:00 ou 8-18. Hora solta, texto livre como
    24h e float nao sao par de horario e divergem da fonte.
    """
    if isinstance(recebido, (list, tuple)):
        if len(recebido) == 2 and all(_eh_int(v) for v in recebido):
            return [recebido[0], recebido[1]]
        return None
    if isinstance(recebido, Mapping):
        normalizado = {_normalizar_chave(k): v for k, v in recebido.items()}
        inicio = next((normalizado[k] for k in (
            "inicio", "inicio_hora", "suporte_inicio_hora", "de", "abre")
            if k in normalizado), None)
        fim = next((normalizado[k] for k in (
            "fim", "fim_hora", "suporte_fim_hora", "ate", "fecha")
            if k in normalizado), None)
        if _eh_int(inicio) and _eh_int(fim):
            return [inicio, fim]
        return None
    if isinstance(recebido, str):
        texto = unicodedata.normalize(
            "NFKD", recebido.strip().casefold())
        texto = "".join(c for c in texto if not unicodedata.combining(c))
        achado = re.fullmatch(
            r"\s*(\d{1,2})(?:h|:00)?\s*(?:-|a|as|ate)\s*(\d{1,2})(?:h|:00)?\s*",
            texto)
        if achado:
            return [int(achado.group(1)), int(achado.group(2))]
    return None


def _sla_padrao() -> dict:
    return {
        "primeira_resposta_suporte": 60,
        "lead_quente_para_closer": 5,
        "onboarding_inicio": 24 * 60,
        "checkpoint_missao": 5,
    }


def _sla_suporte_padrao() -> dict:
    # Valores iniciais editaveis por nova versao da fonte, nao medidos
    # em operacao. Primeira resposta e resolucao, em minutos, por
    # prioridade. A prioridade critica repete os 60 minutos ja usados
    # para a primeira resposta do suporte.
    return {
        "critica": {"primeira_resposta": 60, "resolucao": 480},
        "alta": {"primeira_resposta": 240, "resolucao": 1440},
        "normal": {"primeira_resposta": 480, "resolucao": 4320},
        "baixa": {"primeira_resposta": 1440, "resolucao": 7200},
    }


def _eh_int(valor: Any) -> bool:
    return isinstance(valor, int) and not isinstance(valor, bool)


def _congelar_mapa(valor: Any) -> Any:
    """Copia e congela um mapa de um nivel. Valor invalido fica como
    esta para validar_interna() apontar o erro sem excecao criptica."""
    if isinstance(valor, Mapping):
        return MappingProxyType(dict(valor))
    return valor


def _congelar_mapa_aninhado(valor: Any) -> Any:
    if isinstance(valor, Mapping):
        return MappingProxyType({
            chave: _congelar_mapa(sub) for chave, sub in valor.items()
        })
    return valor


@dataclass(frozen=True)
class FonteUnica:
    versao: int
    vigente_desde: str  # ISO 8601
    oferta_centavos: int = 100_000      # R$ 1.000
    downsell_centavos: int = 38_000     # R$ 380
    suporte_dias_semana: tuple = (0, 1, 2, 3, 4, 5)  # seg=0 .. sab=5
    suporte_inicio_hora: int = 8
    suporte_fim_hora: int = 18
    sla_minutos: Mapping = field(default_factory=_sla_padrao)
    sla_suporte_minutos: Mapping = field(default_factory=_sla_suporte_padrao)
    promessa_resultado: bool = False
    fidelidade_meses: int = 0

    def __post_init__(self) -> None:
        # Frozen sozinho nao basta: dict interno continuaria mutavel e
        # mudaria o hash sem nova versao. Copia e congela os mapas,
        # inclusive o mapa aninhado de SLA de suporte, para mutacao
        # externa ou interna nao alcancar a fonte publicada.
        if isinstance(self.suporte_dias_semana, (list, tuple)):
            object.__setattr__(
                self, "suporte_dias_semana", tuple(self.suporte_dias_semana))
        object.__setattr__(self, "sla_minutos",
                           _congelar_mapa(self.sla_minutos))
        object.__setattr__(self, "sla_suporte_minutos",
                           _congelar_mapa_aninhado(self.sla_suporte_minutos))

    def validar_interna(self) -> list[str]:
        erros = []
        if not _eh_int(self.versao) or self.versao < 1:
            erros.append("versao deve ser inteiro >= 1")
        if not _eh_int(self.oferta_centavos) or self.oferta_centavos <= 0:
            erros.append("oferta deve ser positiva")
        if (not _eh_int(self.downsell_centavos)
                or not _eh_int(self.oferta_centavos)
                or not (0 < self.downsell_centavos < self.oferta_centavos)):
            erros.append("downsell deve ser positivo e menor que a oferta")
        dias = self.suporte_dias_semana
        if (not isinstance(dias, tuple) or not dias
                or any(not _eh_int(d) or d < 0 or d > 6 for d in dias)
                or len(set(dias)) != len(dias)):
            erros.append("dias de suporte invalidos")
        if (not _eh_int(self.suporte_inicio_hora)
                or not _eh_int(self.suporte_fim_hora)
                or not (0 <= self.suporte_inicio_hora
                        < self.suporte_fim_hora <= 24)):
            erros.append("horario de suporte invalido")
        erros.extend(self._validar_sla())
        erros.extend(self._validar_sla_suporte())
        if self.promessa_resultado is not False:
            erros.append("promessa de resultado proibida")
        if not _eh_int(self.fidelidade_meses) or self.fidelidade_meses != 0:
            erros.append("fidelidade proibida, oferta sem fidelidade")
        try:
            vigente = datetime.fromisoformat(self.vigente_desde)
            if vigente.tzinfo is None or vigente.utcoffset() is None:
                erros.append(
                    "vigente_desde exige fuso horario, data solta ou "
                    "sem fuso nao vigora")
        except (TypeError, ValueError):
            erros.append("vigente_desde nao e ISO 8601")
        return erros

    def vigente_em(self) -> datetime:
        """vigente_desde como datetime com fuso, ou ValueError."""
        try:
            vigente = datetime.fromisoformat(self.vigente_desde)
        except (TypeError, ValueError) as erro:
            raise ValueError("vigente_desde nao e ISO 8601") from erro
        if vigente.tzinfo is None or vigente.utcoffset() is None:
            raise ValueError("vigente_desde exige fuso horario")
        return vigente

    def _validar_sla(self) -> list[str]:
        if not isinstance(self.sla_minutos, Mapping):
            return ["sla_minutos deve ser um mapa"]
        erros = []
        for chave in SLA_OBRIGATORIOS:
            if chave not in self.sla_minutos:
                erros.append(f"sla obrigatorio ausente: {chave}")
        for chave in self.sla_minutos:
            if chave not in SLA_OBRIGATORIOS:
                erros.append(
                    f"sla desconhecido fora do catalogo fechado: {chave}")
        for chave, valor in self.sla_minutos.items():
            if not _eh_int(valor) or valor <= 0:
                erros.append(f"sla invalido: {chave}")
        lead = self.sla_minutos.get("lead_quente_para_closer")
        if _eh_int(lead) and lead > LEAD_QUENTE_TETO_MINUTOS:
            erros.append("lead quente acima do teto de 5 minutos")
        checkpoint = self.sla_minutos.get("checkpoint_missao")
        if _eh_int(checkpoint) and checkpoint > CHECKPOINT_TETO_MINUTOS:
            erros.append("checkpoint acima do teto de 5 minutos")
        return erros

    def _validar_sla_suporte(self) -> list[str]:
        if not isinstance(self.sla_suporte_minutos, Mapping):
            return ["sla_suporte_minutos deve ser um mapa por prioridade"]
        erros = []
        for prioridade in self.sla_suporte_minutos:
            if prioridade not in PRIORIDADES_SUPORTE:
                erros.append(f"prioridade de suporte desconhecida: {prioridade}")
        anterior = None
        for prioridade in PRIORIDADES_SUPORTE:
            faixa = self.sla_suporte_minutos.get(prioridade)
            if not isinstance(faixa, Mapping):
                erros.append(f"sla de suporte ausente: {prioridade}")
                continue
            for campo in faixa:
                if campo not in ("primeira_resposta", "resolucao"):
                    erros.append(
                        "sla de suporte desconhecido fora do catalogo "
                        f"fechado: {prioridade}.{campo}")
            for campo in ("primeira_resposta", "resolucao"):
                if not _eh_int(faixa.get(campo)) or faixa.get(campo, 0) <= 0:
                    erros.append(
                        f"sla de suporte invalido: {prioridade}.{campo}")
            primeira = faixa.get("primeira_resposta")
            resolucao = faixa.get("resolucao")
            if _eh_int(primeira) and _eh_int(resolucao):
                if resolucao < primeira:
                    erros.append(
                        f"resolucao menor que primeira resposta: {prioridade}")
                if anterior is not None and (
                        primeira < anterior[0] or resolucao < anterior[1]):
                    erros.append(
                        "sla de suporte deve crescer de critica para baixa")
                anterior = (primeira, resolucao)
        critica = self.sla_suporte_minutos.get("critica")
        if isinstance(critica, Mapping) and isinstance(
                self.sla_minutos, Mapping):
            if critica.get("primeira_resposta") != self.sla_minutos.get(
                    "primeira_resposta_suporte"):
                erros.append(
                    "primeira resposta critica diverge de sla_minutos")
        return erros

    def sla_suporte(self, prioridade: str) -> dict:
        """SLA da prioridade, como copia. Mutar a copia nao toca a fonte."""
        if prioridade not in PRIORIDADES_SUPORTE:
            raise ValueError(f"prioridade de suporte invalida: {prioridade}")
        return dict(self.sla_suporte_minutos[prioridade])

    def canonico(self) -> dict:
        return {
            "versao": self.versao,
            "vigente_desde": self.vigente_desde,
            "oferta_centavos": self.oferta_centavos,
            "downsell_centavos": self.downsell_centavos,
            "suporte_dias_semana": list(self.suporte_dias_semana),
            "suporte_inicio_hora": self.suporte_inicio_hora,
            "suporte_fim_hora": self.suporte_fim_hora,
            "sla_minutos": dict(self.sla_minutos),
            "sla_suporte_minutos": {
                prioridade: dict(faixa)
                for prioridade, faixa in self.sla_suporte_minutos.items()
            },
            "promessa_resultado": self.promessa_resultado,
            "fidelidade_meses": self.fidelidade_meses,
        }

    def hash(self) -> str:
        bruto = json.dumps(self.canonico(), sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(bruto.encode("utf-8")).hexdigest()

    def to_dict(self) -> dict:
        """Serializacao completa, com hash para conferir na volta."""
        return {**self.canonico(), "hash_fonte": self.hash()}

    para_dict = to_dict

    @classmethod
    def from_dict(cls, dados: Any) -> "FonteUnica":
        """Volta da serializacao com validacao estrita.

        Campo faltante, campo desconhecido, tipo trocado (float ou
        bool no lugar de inteiro) e hash que nao bate com o conteudo
        recusam. Nada e chutado nem completado em silencio.
        """
        if not isinstance(dados, Mapping):
            raise ValueError("fonte serializada deve ser um mapa")
        dados = dict(dados)
        if "versao" not in dados and "versao_fonte" in dados:
            dados["versao"] = dados.pop("versao_fonte")
        else:
            dados.pop("versao_fonte", None)
        hash_alegado = dados.pop("hash_fonte", None)
        if hash_alegado is None:
            hash_alegado = dados.pop("hash", None)
        else:
            dados.pop("hash", None)
        obrigatorios = {
            "versao", "vigente_desde", "oferta_centavos",
            "downsell_centavos", "suporte_dias_semana",
            "suporte_inicio_hora", "suporte_fim_hora", "sla_minutos",
            "sla_suporte_minutos", "promessa_resultado",
            "fidelidade_meses",
        }
        faltantes = sorted(obrigatorios - set(dados))
        desconhecidos = sorted(set(dados) - obrigatorios)
        if faltantes:
            raise ValueError(f"fonte serializada sem campo: {faltantes}")
        if desconhecidos:
            raise ValueError(
                f"fonte serializada com campo desconhecido: {desconhecidos}")
        for campo in ("versao", "oferta_centavos", "downsell_centavos",
                      "suporte_inicio_hora", "suporte_fim_hora",
                      "fidelidade_meses"):
            if not _eh_int(dados[campo]):
                raise ValueError(f"fonte serializada: {campo} deve ser inteiro")
        if not isinstance(dados["vigente_desde"], str):
            raise ValueError("fonte serializada: vigente_desde deve ser texto")
        if not isinstance(dados["promessa_resultado"], bool):
            raise ValueError(
                "fonte serializada: promessa_resultado deve ser booleano")
        dias = dados["suporte_dias_semana"]
        if (not isinstance(dias, (list, tuple))
                or any(not _eh_int(d) for d in dias)):
            raise ValueError(
                "fonte serializada: suporte_dias_semana deve ser lista "
                "de inteiros")
        sla = dados["sla_minutos"]
        if (not isinstance(sla, Mapping)
                or any(not isinstance(k, str) or not _eh_int(v)
                       for k, v in sla.items())):
            raise ValueError(
                "fonte serializada: sla_minutos deve ser mapa de inteiros")
        sla_suporte = dados["sla_suporte_minutos"]
        if not isinstance(sla_suporte, Mapping) or any(
                not isinstance(k, str) or not isinstance(v, Mapping)
                or any(not isinstance(ck, str) or not _eh_int(cv)
                       for ck, cv in v.items())
                for k, v in sla_suporte.items()):
            raise ValueError(
                "fonte serializada: sla_suporte_minutos deve ser mapa "
                "de mapas de inteiros")
        fonte = cls(
            versao=dados["versao"],
            vigente_desde=dados["vigente_desde"],
            oferta_centavos=dados["oferta_centavos"],
            downsell_centavos=dados["downsell_centavos"],
            suporte_dias_semana=tuple(dias),
            suporte_inicio_hora=dados["suporte_inicio_hora"],
            suporte_fim_hora=dados["suporte_fim_hora"],
            sla_minutos=dict(sla),
            sla_suporte_minutos={k: dict(v) for k, v in sla_suporte.items()},
            promessa_resultado=dados["promessa_resultado"],
            fidelidade_meses=dados["fidelidade_meses"],
        )
        erros = fonte.validar_interna()
        if erros:
            raise ValueError("; ".join(erros))
        if hash_alegado is not None and hash_alegado != fonte.hash():
            raise ValueError(
                "hash da fonte serializada nao bate com o conteudo")
        return fonte

    de_dict = from_dict

    def dentro_horario_suporte(self, quando: datetime) -> bool:
        return (quando.weekday() in self.suporte_dias_semana
                and self.suporte_inicio_hora <= quando.hour < self.suporte_fim_hora)


@dataclass
class Divergencia:
    campo: str
    esperado: Any
    recebido: Any
    severidade: str  # bloqueante ou aviso


def _fonte_bootstrap_canonica() -> FonteUnica:
    return FonteUnica(versao=1,
                      vigente_desde="2026-12-27T00:00:00-03:00")


# Assinatura da cadeia persistida, volta 8. Publicar versao que
# governa assina com HMAC cuja chave deriva do segredo do servidor
# (NYROH_FONTE_SEGREDO, minimo 32 caracteres, nunca gravado) amarrado
# a identidade e ao hash da credencial do owner da sessao. Carregar
# confere a assinatura de cada versao alem do bootstrap: v2 forjada,
# sem assinatura, com assinatura de outro segredo ou sem segredo no
# ambiente recusa, fail closed. Unica versao sem assinatura aceita e
# o bootstrap canonico v1 exato.
SEGREDO_FONTE_ENV = "NYROH_FONTE_SEGREDO"
_ALGORITMO_ASSINATURA = "hmac-sha256"


def _segredo_fonte() -> bytes | None:
    segredo = os.environ.get(SEGREDO_FONTE_ENV) or ""
    if len(segredo) < 32:
        return None
    return segredo.encode("utf-8")


def _payload_assinatura(assinatura: dict) -> bytes:
    campos = ("algoritmo", "versao", "hash_fonte", "hash_anterior",
              "tenant_id", "usuario_id", "email", "credencial_hash")
    return json.dumps(
        {campo: assinatura.get(campo) for campo in campos},
        sort_keys=True, ensure_ascii=False,
        separators=(",", ":")).encode("utf-8")


def _chave_assinatura(segredo: bytes, assinatura: dict) -> bytes:
    contexto = "nyroh-fonte-assinatura-v1:{tenant}:{usuario}:{email}:{cred}".format(
        tenant=assinatura.get("tenant_id"),
        usuario=assinatura.get("usuario_id"),
        email=assinatura.get("email"),
        cred=assinatura.get("credencial_hash"))
    return hmac.new(segredo, contexto.encode("utf-8"),
                    hashlib.sha256).digest()


def _assinar_fonte(fonte: "FonteUnica", hash_anterior: str | None,
                   usuario: Any) -> dict:
    segredo = _segredo_fonte()
    if segredo is None:
        raise PermissionError(
            "publicar fonte que governa exige segredo do servidor "
            f"{SEGREDO_FONTE_ENV} com minimo 32 caracteres para "
            "assinar a versao, sem segredo nao publica, fail closed")
    def campo(nome):
        try:
            return usuario[nome]
        except (TypeError, KeyError, IndexError):
            return getattr(usuario, nome)
    assinatura = {
        "algoritmo": _ALGORITMO_ASSINATURA,
        "versao": fonte.versao,
        "hash_fonte": fonte.hash(),
        "hash_anterior": hash_anterior,
        "tenant_id": int(campo("tenant_id")),
        "usuario_id": int(campo("id")),
        "email": str(campo("email")).strip().lower(),
        "credencial_hash": hashlib.sha256(
            str(campo("senha_hash")).encode("utf-8")).hexdigest(),
    }
    assinatura["assinatura"] = hmac.new(
        _chave_assinatura(segredo, assinatura),
        _payload_assinatura(assinatura), hashlib.sha256).hexdigest()
    return assinatura


def _assinatura_valida(assinatura: Any, fonte: "FonteUnica",
                       hash_anterior: str | None) -> bool:
    if not isinstance(assinatura, Mapping):
        return False
    segredo = _segredo_fonte()
    if segredo is None:
        return False
    if assinatura.get("algoritmo") != _ALGORITMO_ASSINATURA \
            or assinatura.get("versao") != fonte.versao \
            or assinatura.get("hash_fonte") != fonte.hash() \
            or assinatura.get("hash_anterior") != hash_anterior \
            or not isinstance(assinatura.get("tenant_id"), int) \
            or isinstance(assinatura.get("tenant_id"), bool) \
            or not isinstance(assinatura.get("usuario_id"), int) \
            or isinstance(assinatura.get("usuario_id"), bool) \
            or not isinstance(assinatura.get("email"), str) \
            or not assinatura.get("email") \
            or not isinstance(assinatura.get("credencial_hash"), str) \
            or len(str(assinatura.get("credencial_hash"))) != 64 \
            or not isinstance(assinatura.get("assinatura"), str):
        return False
    esperado = hmac.new(
        _chave_assinatura(segredo, dict(assinatura)),
        _payload_assinatura(dict(assinatura)),
        hashlib.sha256).hexdigest()
    return hmac.compare_digest(esperado, assinatura["assinatura"])


class FonteRegistry:
    """Historico versionado da fonte unica, com selo canonico.

    Volta 6, autoridade selada: registro local fabricado e rascunho
    e nao governa preco, SLA nem persistencia. Governa somente
    registro selado: bootstrap canonico v1 exato, versao publicada
    com sessao owner do nucleo sobre cadeia selada, ou registro
    carregado de persistencia com cadeia conferida (arquivo deste
    registro ou estado comum da integracao). ``atual``, ``obter``,
    ``contem``, divergencia e semeadura de cerebros exigem selo.
    Publicar fonte que governa e owner-only: admin, member e
    viewer nao publicam preco nem fonte. Volta 8: versao alem do
    bootstrap so governa assinada pelo owner da sessao com o segredo
    do servidor, e cadeia persistida ou serializada com v2 forjada,
    sem assinatura ou sem segredo para conferir recusa na carga.
    ``vigente_desde`` e
    imposto: fuso obrigatorio, nunca futuro ao publicar, nunca
    anterior a versao anterior, e versao futura carregada nao e a
    atual enquanto nao vigora.
    """

    def __init__(self, inicial: FonteUnica | None = None,
                 caminho: str | Path | None = None):
        self._versoes: dict[int, FonteUnica] = {}
        self._selos: dict[int, str] = {}
        self._assinaturas: dict[int, dict] = {}
        self._autoridade_conn: Any = None
        self._autoridade_tenant_id: int | None = None
        self._governa = caminho is not None
        self.caminho = None if caminho is None else str(caminho)
        self._db: sqlite3.Connection | None = None
        if self.caminho is not None:
            self._db = sqlite3.connect(self.caminho)
            self._db.execute(
                "CREATE TABLE IF NOT EXISTS fonte_unica_versoes ("
                " versao INTEGER PRIMARY KEY, dados_json TEXT NOT NULL,"
                " hash TEXT NOT NULL, assinatura_json TEXT)")
            colunas = {linha[1] for linha in self._db.execute(
                "PRAGMA table_info(fonte_unica_versoes)")}
            if "assinatura_json" not in colunas:
                self._db.execute(
                    "ALTER TABLE fonte_unica_versoes"
                    " ADD COLUMN assinatura_json TEXT")
            self._db.commit()
            for versao, dados_json, hash_gravado, assinatura_json in \
                    self._db.execute(
                        "SELECT versao, dados_json, hash,"
                        " assinatura_json FROM fonte_unica_versoes"
                        " ORDER BY versao"):
                fonte = FonteUnica.from_dict(json.loads(dados_json))
                if fonte.versao != versao or fonte.hash() != hash_gravado:
                    raise ValueError(
                        "fonte persistida divergiu do hash gravado")
                self._versoes[fonte.versao] = fonte
                if assinatura_json:
                    try:
                        assinatura = json.loads(assinatura_json)
                    except (TypeError, ValueError) as erro:
                        raise ValueError(
                            "assinatura persistida ilegivel, cadeia "
                            "recusa") from erro
                    if not isinstance(assinatura, dict):
                        raise ValueError(
                            "assinatura persistida nao e mapa, cadeia "
                            "recusa")
                    self._assinaturas[fonte.versao] = assinatura
            if self._versoes:
                erros = self._erros_cadeia()
                if erros:
                    raise ValueError(
                        "fonte persistida sem cadeia canonica selada: "
                        + "; ".join(erros))
                for versao in self._versoes:
                    self._selos[versao] = "carregado_persistido"
        if inicial is not None:
            ja = self._versoes.get(inicial.versao) \
                if isinstance(inicial, FonteUnica) else None
            if ja is not None and ja.hash() == inicial.hash():
                pass
            elif self.caminho is not None and not self._versoes and \
                    isinstance(inicial, FonteUnica) and \
                    inicial.hash() == _fonte_bootstrap_canonica().hash():
                self._publicar_local(inicial, selo="bootstrap_canonico")
            elif self.caminho is not None:
                raise PermissionError(
                    "registro persistido nao nasce com fonte fora do "
                    "bootstrap canonico sem sessao owner do nucleo")
            else:
                self.publicar(inicial)

    def _erros_cadeia(self) -> list[str]:
        if not self._versoes:
            return ["registro vazio"]
        erros = []
        versoes = sorted(self._versoes)
        if versoes[0] != 1 or self._versoes[1].hash() != \
                _fonte_bootstrap_canonica().hash():
            erros.append(
                "cadeia nao comeca no bootstrap canonico v1 exato")
        anterior = None
        hash_anterior = None
        for versao in versoes:
            fonte = self._versoes[versao]
            erros.extend(f"v{versao}: {e}"
                         for e in fonte.validar_interna())
            assinatura = self._assinaturas.get(versao)
            bootstrap_exato = versao == 1 and fonte.hash() == \
                _fonte_bootstrap_canonica().hash()
            if assinatura is None:
                if not bootstrap_exato:
                    erros.append(
                        f"v{versao}: sem assinatura do owner, versao "
                        "alem do bootstrap canonico v1 exato nao "
                        "governa nem carrega")
            elif not _assinatura_valida(assinatura, fonte,
                                        hash_anterior):
                erros.append(
                    f"v{versao}: assinatura do owner invalida ou "
                    f"segredo {SEGREDO_FONTE_ENV} ausente, cadeia "
                    "persistida forjada nao carrega")
            hash_anterior = fonte.hash()
            try:
                vigente = fonte.vigente_em()
            except ValueError:
                continue
            if anterior is not None and vigente < anterior:
                erros.append(
                    f"v{versao}: vigente_desde anterior a versao "
                    "anterior, vigencia nao volta")
            anterior = vigente
        return erros

    @property
    def selado(self) -> bool:
        return bool(self._versoes) and not self._erros_cadeia() and \
            all(v in self._selos for v in self._versoes)

    @property
    def autoridade_ligada(self) -> bool:
        return self._autoridade_conn is not None

    @property
    def governa(self) -> bool:
        return bool(self._governa or self.autoridade_ligada
                    or self.caminho is not None)

    def _exigir_selado(self) -> None:
        if not self._versoes:
            raise LookupError("fonte unica vazia")
        if not self.selado:
            raise PermissionError(
                "registro local nao selado nao governa preco, SLA "
                "nem persistencia, so bootstrap canonico, versao "
                "publicada por owner ou registro carregado selado")

    def _selar_carregado(self, origem: str) -> "FonteRegistry":
        erros = self._erros_cadeia()
        if erros:
            raise ValueError(
                "registro carregado sem cadeia canonica: "
                + "; ".join(erros))
        for versao in self._versoes:
            self._selos.setdefault(versao, origem)
        self._governa = True
        return self

    def ligar_autoridade(self, nucleo_conn: Any = None,
                         tenant_id: int | None = None,
                         descricao: str = ""):
        """Liga ao banco e tenant do nucleo. Callable/texto nao liga."""
        if nucleo_conn is None or not hasattr(nucleo_conn, "execute") \
                or not isinstance(tenant_id, int) \
                or isinstance(tenant_id, bool) or tenant_id <= 0:
            raise PermissionError(
                "autoridade da fonte so liga com banco do nucleo e "
                "tenant_id, verificador livre ou texto nao liga")
        if self._autoridade_conn is not None and (
                self._autoridade_conn is not nucleo_conn
                or self._autoridade_tenant_id != tenant_id):
            raise PermissionError(
                "registro ja ligado a outro banco ou tenant do nucleo")
        self._autoridade_conn = nucleo_conn
        self._autoridade_tenant_id = tenant_id
        self._governa = True
        _ = descricao
        return self

    def _exigir_sessao_publicar(self, token_sessao: Any,
                                nucleo_conn: Any = None,
                                tenant_id: int | None = None):
        conn = nucleo_conn if nucleo_conn is not None \
            else self._autoridade_conn
        tenant = tenant_id if tenant_id is not None \
            else self._autoridade_tenant_id
        if conn is None or tenant is None:
            raise PermissionError(
                "publicar fonte que governa exige sessao owner do "
                "nucleo, sem sessao nao publica")
        if self._autoridade_conn is not None and (
                conn is not self._autoridade_conn
                or tenant != self._autoridade_tenant_id):
            raise PermissionError(
                "sessao de outro banco ou tenant nao publica fonte")
        try:
            from . import nucleo as _nucleo
        except ImportError:
            import nucleo as _nucleo  # type: ignore
        try:
            usuario = _nucleo._exigir_sessao(
                conn, tenant, token_sessao, "publicar_fonte")
        except Exception as erro:
            raise PermissionError(
                "publicar fonte que governa exige sessao owner do "
                f"nucleo: {erro}") from erro
        if usuario["papel"] != "owner":
            raise PermissionError(
                "publicar preco e fonte e owner-only, admin nao "
                "publica fonte que governa")
        if self._autoridade_conn is None:
            self.ligar_autoridade(conn, tenant)
        return usuario

    def publicar(self, fonte: FonteUnica, token_sessao: str | None = None,
                 token: str | None = None, *,
                 nucleo_conn: Any = None,
                 tenant_id: int | None = None) -> FonteUnica:
        token_final = token_sessao if token_sessao is not None else token
        if self.governa or token_final is not None \
                or nucleo_conn is not None or tenant_id is not None:
            usuario = self._exigir_sessao_publicar(
                token_final, nucleo_conn=nucleo_conn,
                tenant_id=tenant_id)
            return self._publicar_local(
                fonte, selo=f"owner:{usuario['email']}",
                assinante=usuario)
        return self._publicar_local(fonte)

    def _publicar_local(self, fonte: FonteUnica,
                        selo: str | None = None,
                        assinante: Any = None,
                        assinatura: dict | None = None) -> FonteUnica:
        if not isinstance(fonte, FonteUnica):
            raise ValueError("publicar exige FonteUnica")
        erros = fonte.validar_interna()
        if erros:
            raise ValueError("; ".join(erros))
        if self._versoes and fonte.versao <= max(self._versoes):
            raise ValueError(
                "versao deve crescer, nunca reescrever versao antiga")
        vigente = fonte.vigente_em()
        if vigente > datetime.now(timezone.utc) + timedelta(minutes=5):
            raise ValueError(
                "vigente_desde futuro nao publica como vigente, "
                "fonte futura nao governa preco nem SLA hoje")
        if self._versoes:
            anterior = self._versoes[max(self._versoes)]
            if vigente < anterior.vigente_em():
                raise ValueError(
                    "vigente_desde anterior a versao anterior, "
                    "vigencia nao volta")
        if selo is None and fonte.hash() == \
                _fonte_bootstrap_canonica().hash():
            selo = "bootstrap_canonico"
        hash_anterior = None
        if self._versoes:
            hash_anterior = self._versoes[max(self._versoes)].hash()
        if assinante is not None:
            # Assina antes de gravar: sem segredo do servidor nada
            # publica nem persiste, fail closed.
            assinatura = _assinar_fonte(fonte, hash_anterior, assinante)
        elif assinatura is not None and not _assinatura_valida(
                assinatura, fonte, hash_anterior):
            raise ValueError(
                "assinatura da versao nao confere, cadeia forjada "
                "nao publica nem persiste")
        if self._db is not None:
            self._db.execute(
                "INSERT INTO fonte_unica_versoes"
                " (versao, dados_json, hash, assinatura_json)"
                " VALUES (?, ?, ?, ?)",
                (fonte.versao,
                 json.dumps(fonte.to_dict(), ensure_ascii=False,
                            sort_keys=True),
                 fonte.hash(),
                 json.dumps(assinatura, ensure_ascii=False,
                            sort_keys=True)
                 if assinatura is not None else None))
            self._db.commit()
        self._versoes[fonte.versao] = fonte
        if assinatura is not None:
            self._assinaturas[fonte.versao] = dict(assinatura)
        if selo is not None:
            self._selos[fonte.versao] = selo
        return fonte

    def assinaturas(self) -> dict:
        """Assinaturas por versao, copia para persistir e conferir."""
        return {str(versao): dict(assinatura)
                for versao, assinatura in sorted(
                    self._assinaturas.items())}

    def publicar_com_sessao(self, fonte: FonteUnica,
                            token_sessao: str | None = None, *,
                            nucleo_conn: Any = None,
                            tenant_id: int | None = None) -> FonteUnica:
        if not self.autoridade_ligada and nucleo_conn is None:
            raise PermissionError(
                "registro sem autoridade do nucleo ligada nao publica "
                "com sessao, ligue pela integracao antes")
        usuario = self._exigir_sessao_publicar(
            token_sessao, nucleo_conn=nucleo_conn, tenant_id=tenant_id)
        return self._publicar_local(
            fonte, selo=f"owner:{usuario['email']}",
            assinante=usuario)

    def _atual_rascunho(self) -> FonteUnica:
        if not self._versoes:
            raise LookupError("fonte unica vazia")
        return self._versoes[max(self._versoes)]

    def atual(self) -> FonteUnica:
        """Versao vigente selada. Futura carregada ainda nao vigora."""
        self._exigir_selado()
        agora = datetime.now(timezone.utc)
        vigentes = [self._versoes[v] for v in sorted(self._versoes)
                    if self._versoes[v].vigente_em() <= agora]
        if not vigentes:
            raise LookupError(
                "nenhuma versao selada vigente ainda, "
                "vigente_desde no futuro nao governa")
        return vigentes[-1]

    def obter(self, versao: int) -> FonteUnica:
        self._exigir_selado()
        return self._versoes[versao]

    def versoes(self) -> tuple[int, ...]:
        return tuple(sorted(self._versoes))

    def contem(self, fonte: Any, apenas_atual: bool = False) -> bool:
        """Fonte selada registrada aqui, mesma versao e mesmo hash."""
        if not isinstance(fonte, FonteUnica) or not self.selado:
            return False
        registrada = self._versoes.get(fonte.versao)
        if registrada is None or registrada.hash() != fonte.hash():
            return False
        if not apenas_atual:
            return True
        try:
            return fonte.versao == self.atual().versao
        except LookupError:
            return False

    def fechar(self) -> None:
        if self._db is not None:
            self._db.close()
            self._db = None

    close = fechar

    def _adotar(self, outro: "FonteRegistry") -> None:
        """Troca conteudo de rascunho local, mesma identidade.

        Registro que governa ou selado alem do bootstrap nao adota
        conteudo por chamada solta: troca governada so pelo
        reinicio do padrao com sessao owner conferida antes.
        """
        if outro is self:
            return
        if self.governa or self.selado:
            raise PermissionError(
                "registro selado que governa nao adota conteudo "
                "sem sessao owner do nucleo")
        self._adotar_governado(outro, governa=outro.governa)

    def _adotar_governado(self, outro: "FonteRegistry",
                          *, desligar_autoridade: bool = False,
                          governa: bool = True) -> None:
        if outro is self:
            return
        self.fechar()
        if desligar_autoridade:
            self._autoridade_conn = None
            self._autoridade_tenant_id = None
        elif outro._autoridade_conn is not None:
            self._autoridade_conn = outro._autoridade_conn
            self._autoridade_tenant_id = outro._autoridade_tenant_id
        self._versoes = dict(outro._versoes)
        self._selos = dict(outro._selos)
        self._assinaturas = {versao: dict(assinatura)
                             for versao, assinatura in
                             outro._assinaturas.items()}
        self.caminho = outro.caminho
        self._db = outro._db
        outro._db = None
        self._governa = governa or self.caminho is not None \
            or self.autoridade_ligada

    # serializacao e estado comum ---------------------------------------
    def to_dict(self) -> dict:
        return {
            "versoes": [self._versoes[v].to_dict() for v in self.versoes()],
            "atual": max(self._versoes) if self._versoes else None,
            "assinaturas": self.assinaturas(),
        }

    para_dict = to_dict

    @classmethod
    def from_dict(cls, dados: Any,
                  caminho: str | Path | None = None) -> "FonteRegistry":
        if not isinstance(dados, Mapping):
            raise ValueError("registro da fonte serializado deve ser um mapa")
        versoes = dados.get("versoes")
        if not isinstance(versoes, list):
            raise ValueError("registro da fonte sem lista de versoes")
        assinaturas_brutas = dados.get("assinaturas") or {}
        if not isinstance(assinaturas_brutas, Mapping) or any(
                not isinstance(chave, str)
                or not isinstance(valor, Mapping)
                for chave, valor in assinaturas_brutas.items()):
            raise ValueError(
                "assinaturas serializadas devem ser mapa de mapas")
        assinaturas = {chave: dict(valor) for chave, valor in
                       assinaturas_brutas.items()}
        registro = cls(caminho=caminho)
        vistas: set[int] = set()
        for item in versoes:
            fonte = FonteUnica.from_dict(item)
            if fonte.versao in vistas:
                raise ValueError(
                    f"versao repetida na serializacao: {fonte.versao}")
            vistas.add(fonte.versao)
            assinatura = assinaturas.get(str(fonte.versao))
            ja = registro._versoes.get(fonte.versao)
            if ja is not None:
                if ja.hash() != fonte.hash():
                    raise ValueError(
                        "versao serializada diverge da persistida")
                gravada = registro._assinaturas.get(fonte.versao)
                if assinatura is not None and assinatura != gravada:
                    raise ValueError(
                        "assinatura serializada diverge da persistida")
                continue
            bootstrap_exato = fonte.versao == 1 and fonte.hash() == \
                _fonte_bootstrap_canonica().hash()
            if caminho is not None and not bootstrap_exato \
                    and assinatura is None:
                # Persistir serializado fora do bootstrap sem
                # assinatura do owner e publicar fonte forjada:
                # sem assinatura valida nao grava nem carrega.
                raise PermissionError(
                    "fonte serializada alem do bootstrap sem "
                    "assinatura do owner nao persiste nem governa")
            registro._publicar_local(
                fonte,
                selo="carregado_assinado"
                if assinatura is not None else None,
                assinatura=assinatura)
        sobrando = set(assinaturas) - {str(v) for v in vistas}
        if sobrando:
            raise ValueError(
                f"assinatura sem versao correspondente: {sorted(sobrando)}")
        atual = dados.get("atual")
        if atual is not None and (
                not registro._versoes or atual != max(registro._versoes)):
            raise ValueError("atual serializado nao e a maior versao")
        if registro._versoes and not registro._erros_cadeia():
            # Cadeia serializada conferida, bootstrap exato mais
            # assinaturas validas: carrega selada. Cadeia com erro
            # volta rascunho nao selado e quem governa recusa.
            for versao in registro._versoes:
                registro._selos.setdefault(
                    versao, "carregado_assinado")
            registro._governa = True
        return registro

    de_dict = from_dict

    def salvar_estado(self, estado: Any, tenant_id: str,
                      cliente_id: str = "nyroh", **autorizacao: Any) -> Any:
        """Grava o registro no estado comum, frente fonte.

        Autorizacao e a da integracao, token de sessao do nucleo:
        este modulo nao inventa contexto, so repassa o que recebeu.
        """
        self._exigir_selado()
        return estado.gravar(tenant_id, cliente_id, "fonte", "registro",
                             self.to_dict(), **autorizacao)

    @classmethod
    def carregar_estado(cls, estado: Any, tenant_id: str,
                        cliente_id: str = "nyroh",
                        **autorizacao: Any) -> "FonteRegistry | None":
        registro = estado.ler(tenant_id, cliente_id, "fonte", "registro",
                              **autorizacao)
        if registro is None:
            return None
        return cls.from_dict(registro.dados)._selar_carregado(
            "carregado_estado")

    def validar_divergencia(self, alegado: dict) -> list[Divergencia]:
        """Compara valores alegados por qualquer peca contra a fonte atual.

        Campo conhecido diferente vira bloqueante, inclusive SLA,
        SLA de suporte por prioridade e fidelidade. Apelido conhecido
        tambem e bloqueante: hash e versao valem como hash_fonte e
        versao_fonte, preco, oferta, valor, ticket, investimento,
        preco_mensal e preco_assinatura valem como oferta_centavos,
        na mesma unidade, horario vale como o par de suporte da
        fonte. Comparacao e estrita de tipo, float e bool divergem
        de inteiro mesmo quando o == de Python aceitaria. Mapa
        parcial de SLA compara so as chaves alegadas. Campo ou
        subchave desconhecida e bloqueante, nao aviso: peca que
        alega campo que a fonte nao conhece nao esta conforme.
        Campo ausente nao e divergencia, e falta de dado.
        """
        if not isinstance(alegado, Mapping):
            raise ValueError("alegado deve ser um mapa de campos")
        fonte = self.atual()
        esperado: dict[str, Any] = {
            "versao_fonte": fonte.versao,
            "hash_fonte": fonte.hash(),
            "vigente_desde": fonte.vigente_desde,
            "oferta_centavos": fonte.oferta_centavos,
            "downsell_centavos": fonte.downsell_centavos,
            "suporte_inicio_hora": fonte.suporte_inicio_hora,
            "suporte_fim_hora": fonte.suporte_fim_hora,
            "suporte_horario": [fonte.suporte_inicio_hora,
                                fonte.suporte_fim_hora],
            "suporte_dias_semana": list(fonte.suporte_dias_semana),
            "promessa_resultado": fonte.promessa_resultado,
            "fidelidade_meses": fonte.fidelidade_meses,
        }
        for chave, valor in fonte.sla_minutos.items():
            esperado[f"sla_minutos.{chave}"] = valor
        for prioridade, faixa in fonte.sla_suporte_minutos.items():
            for campo, valor in faixa.items():
                esperado[f"sla_suporte_minutos.{prioridade}.{campo}"] = valor

        divergencias: list[Divergencia] = []

        def comparar(campo: str, valor_esperado: Any, recebido: Any) -> None:
            if not _igual_estrito(valor_esperado, recebido):
                divergencias.append(Divergencia(
                    campo, valor_esperado, recebido, "bloqueante"))

        for campo_bruto, recebido in alegado.items():
            campo = str(campo_bruto).strip()
            normalizado = _normalizar_chave(campo)
            if (normalizado in esperado
                    or normalizado in ("sla_minutos", "sla_suporte_minutos")
                    or normalizado.startswith(
                        ("sla_minutos.", "sla_suporte_minutos."))):
                canonico = normalizado
            else:
                # Apelido fora do catalogo com raiz de preco, horario
                # ou fidelidade e o campo protegido canonico, nunca
                # campo desconhecido livre.
                canonico = _canonico_protegido(normalizado) or campo
            if canonico == "sla_minutos":
                if not isinstance(recebido, Mapping):
                    divergencias.append(Divergencia(
                        campo, dict(fonte.sla_minutos), recebido,
                        "bloqueante"))
                    continue
                for chave, valor in recebido.items():
                    chave = _normalizar_chave(chave)
                    if chave not in fonte.sla_minutos:
                        divergencias.append(Divergencia(
                            f"{campo}.{chave}", None, valor, "bloqueante"))
                    else:
                        comparar(f"{campo}.{chave}",
                                 fonte.sla_minutos[chave], valor)
            elif canonico == "sla_suporte_minutos":
                if not isinstance(recebido, Mapping):
                    divergencias.append(Divergencia(
                        campo, fonte.canonico()["sla_suporte_minutos"],
                        recebido, "bloqueante"))
                    continue
                for prioridade, faixa in recebido.items():
                    prioridade = _normalizar_chave(prioridade)
                    if prioridade not in fonte.sla_suporte_minutos:
                        divergencias.append(Divergencia(
                            f"{campo}.{prioridade}", None,
                            faixa, "bloqueante"))
                        continue
                    if not isinstance(faixa, Mapping):
                        divergencias.append(Divergencia(
                            f"{campo}.{prioridade}",
                            dict(fonte.sla_suporte_minutos[prioridade]),
                            faixa, "bloqueante"))
                        continue
                    for chave, valor in faixa.items():
                        chave = _normalizar_chave(chave)
                        esperado_faixa = fonte.sla_suporte_minutos[prioridade]
                        if chave not in esperado_faixa:
                            divergencias.append(Divergencia(
                                f"{campo}.{prioridade}.{chave}",
                                None, valor, "bloqueante"))
                        else:
                            comparar(
                                f"{campo}.{prioridade}.{chave}",
                                esperado_faixa[chave], valor)
            elif canonico == "suporte_horario":
                if _par_horario(recebido) != esperado["suporte_horario"]:
                    divergencias.append(Divergencia(
                        campo, esperado["suporte_horario"], recebido,
                        "bloqueante"))
            elif canonico not in esperado:
                divergencias.append(Divergencia(campo, None, recebido, "bloqueante"))
            else:
                comparar(campo, esperado[canonico], recebido)
        return divergencias

    def conforme(self, alegado: dict) -> bool:
        return not any(d.severidade == "bloqueante"
                       for d in self.validar_divergencia(alegado))


_FONTE_PADRAO: FonteRegistry | None = None
_FONTE_PADRAO_CAMINHO: str | None = None


def _mesmo_conteudo(a: FonteRegistry, b: FonteRegistry) -> bool:
    return a.versoes() == b.versoes() and all(
        a._versoes[v].hash() == b._versoes[v].hash()
        for v in a.versoes())


def fonte_padrao(caminho: str | Path | None = None, *,
                 token_sessao: str | None = None,
                 nucleo_conn: Any = None,
                 tenant_id: int | None = None) -> FonteRegistry:
    """Registro canonico selado unico, mesmo objeto sempre.

    Nasce do bootstrap canonico selado ou de arquivo persistido
    com cadeia canonica. Trocar o arquivo do padrao ja existente
    por conteudo diferente e troca de fonte governada e exige
    sessao owner do nucleo. Publicar nele e owner-only.
    """
    global _FONTE_PADRAO, _FONTE_PADRAO_CAMINHO
    caminho_texto = None if caminho is None else str(caminho)
    if caminho_texto is None and _FONTE_PADRAO is None:
        caminho_texto = os.environ.get("NYROH_FONTE_CAMINHO") or None
    if _FONTE_PADRAO is not None and (
            caminho_texto is None
            or caminho_texto == _FONTE_PADRAO_CAMINHO):
        return _FONTE_PADRAO
    novo = FonteRegistry(_fonte_bootstrap_canonica(),
                         caminho=caminho_texto)
    novo._governa = True
    if _FONTE_PADRAO is None:
        _FONTE_PADRAO = novo
    else:
        if not _mesmo_conteudo(_FONTE_PADRAO, novo) or \
                _FONTE_PADRAO.autoridade_ligada:
            _FONTE_PADRAO._exigir_sessao_publicar(
                token_sessao, nucleo_conn=nucleo_conn,
                tenant_id=tenant_id)
        _FONTE_PADRAO._adotar_governado(novo, desligar_autoridade=True)
    _FONTE_PADRAO._governa = True
    _FONTE_PADRAO_CAMINHO = caminho_texto
    return _FONTE_PADRAO


def reiniciar_fonte_padrao(
        caminho: str | Path | None = None, *,
        token_sessao: str | None = None,
        nucleo_conn: Any = None,
        tenant_id: int | None = None) -> FonteRegistry:
    """Reinicia o padrao, governado quando ha o que desfazer.

    Bootstrap limpo sem autoridade reinicia sem sessao. Padrao com
    versao alem do bootstrap ou autoridade ligada so reinicia com
    sessao owner do nucleo, admin nao reinicia fonte governada.
    """
    global _FONTE_PADRAO, _FONTE_PADRAO_CAMINHO
    caminho_texto = None if caminho is None else str(caminho)
    novo = FonteRegistry(_fonte_bootstrap_canonica(),
                         caminho=caminho_texto)
    novo._governa = True
    if _FONTE_PADRAO is None:
        _FONTE_PADRAO = novo
    else:
        bootstrap = FonteRegistry(_fonte_bootstrap_canonica())
        limpo = _mesmo_conteudo(_FONTE_PADRAO, bootstrap) and \
            not _FONTE_PADRAO.autoridade_ligada
        if _mesmo_conteudo(_FONTE_PADRAO, novo):
            _FONTE_PADRAO._adotar_governado(novo)
        elif limpo and _mesmo_conteudo(novo, bootstrap):
            _FONTE_PADRAO._adotar_governado(
                novo, desligar_autoridade=True)
        else:
            _FONTE_PADRAO._exigir_sessao_publicar(
                token_sessao, nucleo_conn=nucleo_conn,
                tenant_id=tenant_id)
            _FONTE_PADRAO._adotar_governado(
                novo, desligar_autoridade=True)
    _FONTE_PADRAO._governa = True
    _FONTE_PADRAO_CAMINHO = caminho_texto
    return _FONTE_PADRAO


resetar_fonte_padrao = reiniciar_fonte_padrao


# ---------------------------------------------------------------- supervisor

ESTADOS_ATIVOS = ("pendente", "em_execucao", "aguardando_confirmacao", "bloqueada")
ESTADOS_FINAIS = ("concluida", "substituida", "cancelada")
HANDOFF_VALIDADE_MINUTOS = 30


def _agora(quando: datetime | None) -> datetime:
    return quando or datetime.now(timezone.utc)


def _iso(quando: datetime) -> str:
    return quando.isoformat()


def _parse(texto: str) -> datetime:
    dt = datetime.fromisoformat(texto)
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


_IDENTIDADES_GENERICAS = frozenset({
    "auditor", "auditora", "supervisor", "sistema", "agente", "executor",
    "executora", "dono", "dona", "responsavel", "anonimo", "desconhecido",
    "eu", "voce", "teste", "test", "nenhum", "automatico", "robo", "ia",
    "n/a", "na", "null", "none", "x", "a", "-",
})


def _identidade_nomeada(valor: Any, papel: str) -> str:
    """Identidade nomeada: texto com nome, nunca rotulo generico.

    Auditor e receptor da vigia precisam ser alguem nomeado, por
    exemplo auditora-maria ou Maria Silva. Rotulo de papel sozinho,
    numero, booleano ou texto vazio nao identifica ninguem.
    """
    if not isinstance(valor, str):
        raise ValueError(f"{papel} exige identidade nomeada em texto")
    nome = re.sub(r"\s+", " ", valor).strip()
    normalizado = _normalizar_chave(nome)
    if (len(nome) < 3 or not any(c.isalpha() for c in nome)
            or normalizado in _IDENTIDADES_GENERICAS
            or re.fullmatch(
                r"(auditor|auditora|supervisor|sistema|agente|executor)"
                r"(_?\d+)?", normalizado)):
        raise ValueError(
            f"{papel} exige identidade nomeada, rotulo generico nao vale")
    return nome


class Supervisor:
    """Supervisor mecanico em SQLite: missoes, checkpoint, handoff, vigia.

    Passagem so completa com confirmacao de quem recebe, dentro da
    validade e sem handoff mais novo no lugar. Sem confirmacao, o dono
    continua sendo quem passou. A vigia nunca orfana missao: substituir
    so acontece com novo dono confirmado, senao a missao continua ativa
    com o dono atual. Checkpoint so do dono atual. Conclusao exige
    checkpoint gravado e prova igual a do ultimo checkpoint, com
    auditor diferente do dono. Parcial nunca vira concluida.

    Volta 6, identidade de sessao: supervisor persistido ou ligado
    a autoridade do nucleo governa e toda mutacao exige token de
    sessao, com identidade derivada dela. Dono de missao e de
    checkpoint e o usuario da sessao, receptor confirma com a
    sessao dele e auditor conclui com sessao distinta de dono e
    executores. Volta 8: leitura governada tambem exige sessao,
    ``missao``, ``checkpoints``, ``painel`` e ``vigia_decisoes`` de
    supervisor que governa so com token de sessao interna do tenant,
    viewer fora, persistido sem autoridade ligada nao le. Supervisor
    em memoria sem autoridade e rascunho
    local, nao governa missao persistida. Checkpoint exige dono
    atual, prova nao vazia e data nunca futura.
    """

    def __init__(self, caminho: str = ":memory:",
                 nucleo_conn: Any = None,
                 tenant_id: int | None = None):
        self.caminho = caminho
        self._autoridade_conn = None
        self._autoridade_tenant_id = None
        self.db = sqlite3.connect(caminho)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS missoes (
            id TEXT PRIMARY KEY, titulo TEXT NOT NULL, entrada TEXT NOT NULL,
            saida_esperada TEXT NOT NULL, dono TEXT NOT NULL, prazo TEXT,
            estado TEXT NOT NULL, teto_voltas INTEGER NOT NULL,
            voltas INTEGER NOT NULL DEFAULT 0,
            criado_em TEXT NOT NULL, atualizado_em TEXT NOT NULL,
            ultima_atividade TEXT NOT NULL, acordado_em TEXT,
            prova_final TEXT, auditor TEXT
        );
        CREATE TABLE IF NOT EXISTS checkpoints (
            id INTEGER PRIMARY KEY AUTOINCREMENT, missao_id TEXT NOT NULL,
            etapa TEXT NOT NULL, prova TEXT NOT NULL, dono TEXT NOT NULL,
            criado_em TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS handoffs (
            id TEXT PRIMARY KEY, missao_id TEXT NOT NULL, de TEXT NOT NULL,
            para TEXT NOT NULL, motivo TEXT NOT NULL, estado TEXT NOT NULL,
            criado_em TEXT NOT NULL, confirmado_em TEXT, expira_em TEXT
        );
        CREATE TABLE IF NOT EXISTS confirmacoes_receptor (
            id TEXT PRIMARY KEY, missao_id TEXT NOT NULL,
            receptor TEXT NOT NULL, estado TEXT NOT NULL,
            criado_em TEXT NOT NULL, expira_em TEXT NOT NULL,
            usada_em TEXT
        );
        """)
        colunas = {linha[1] for linha in
                   self.db.execute("PRAGMA table_info(handoffs)")}
        if "expira_em" not in colunas:
            self.db.execute(
                "ALTER TABLE handoffs ADD COLUMN expira_em TEXT")
        self.db.commit()
        if nucleo_conn is not None or tenant_id is not None:
            self.ligar_autoridade(nucleo_conn, tenant_id)

    @property
    def governa(self) -> bool:
        return self.caminho != ":memory:" or \
            self._autoridade_conn is not None

    @property
    def autoridade_ligada(self) -> bool:
        return self._autoridade_conn is not None

    def ligar_autoridade(self, nucleo_conn: Any = None,
                         tenant_id: int | None = None):
        if nucleo_conn is None or not hasattr(nucleo_conn, "execute") \
                or not isinstance(tenant_id, int) \
                or isinstance(tenant_id, bool) or tenant_id <= 0:
            raise PermissionError(
                "supervisor que governa so liga com banco do "
                "nucleo e tenant_id, nome livre nao liga")
        if self._autoridade_conn is not None and (
                self._autoridade_conn is not nucleo_conn
                or self._autoridade_tenant_id != tenant_id):
            raise PermissionError(
                "supervisor ja ligado a outro banco ou tenant")
        self._autoridade_conn = nucleo_conn
        self._autoridade_tenant_id = tenant_id
        return self

    def _sessao(self, token_sessao: Any) -> str | None:
        """Email da sessao se governa, None em rascunho local."""
        if not self.governa:
            return None
        if self._autoridade_conn is None:
            raise PermissionError(
                "supervisor persistido sem autoridade do nucleo "
                "ligada nao governa, ligue antes de mutar")
        try:
            from . import nucleo as _nucleo
        except ImportError:
            import nucleo as _nucleo  # type: ignore
        try:
            usuario = _nucleo._exigir_sessao(
                self._autoridade_conn, self._autoridade_tenant_id,
                token_sessao, "escrever")
        except Exception as erro:
            raise PermissionError(
                f"supervisor que governa exige sessao do nucleo: "
                f"{erro}") from erro
        return str(usuario["email"])

    def _sessao_leitura(self, token_sessao: Any) -> str | None:
        """Sessao interna para leitura governada, viewer fora."""
        if not self.governa:
            return None
        if self._autoridade_conn is None:
            raise PermissionError(
                "supervisor persistido sem autoridade do nucleo "
                "ligada nao le missao, checkpoint nem painel, "
                "ligue antes de ler")
        try:
            from . import nucleo as _nucleo
        except ImportError:
            import nucleo as _nucleo  # type: ignore
        try:
            usuario = _nucleo._exigir_sessao(
                self._autoridade_conn, self._autoridade_tenant_id,
                token_sessao, "ler")
        except Exception as erro:
            raise PermissionError(
                "leitura de supervisor que governa exige sessao "
                f"do nucleo: {erro}") from erro
        if usuario["papel"] == "viewer":
            raise PermissionError(
                "viewer vinculado a cliente nao le missao, "
                "checkpoint nem painel do supervisor")
        return str(usuario["email"])

    @staticmethod
    def _data_nao_futura(quando: datetime | None) -> datetime:
        momento = _agora(quando)
        if momento.tzinfo is None:
            momento = momento.replace(tzinfo=timezone.utc)
        if momento > datetime.now(timezone.utc) + timedelta(minutes=5):
            raise ValueError(
                "data futura nao grava checkpoint nem conclusao, "
                "prova de amanha nao e atividade de hoje")
        return momento

    # missoes ------------------------------------------------------------
    def criar_missao(self, titulo, entrada, saida_esperada, dono, prazo=None,
                     teto_voltas=2, quando=None,
                     token_sessao=None) -> str:
        identidade = self._sessao(token_sessao)
        if identidade is not None:
            if str(dono).strip().casefold() not in (
                    identidade.casefold(),):
                raise PermissionError(
                    "dono da missao e o usuario da sessao, nome "
                    "livre nao cria missao para outro")
            dono = identidade
        for nome, valor in (("titulo", titulo), ("entrada", entrada),
                            ("saida_esperada", saida_esperada), ("dono", dono)):
            if not str(valor).strip():
                raise ValueError(f"missao sem {nome} nao nasce")
        if teto_voltas < 1:
            raise ValueError("teto_voltas deve ser >= 1")
        if isinstance(prazo, str):
            _parse(prazo)  # prazo textual fora do ISO nao entra
        agora = _iso(_agora(quando))
        mid = uuid.uuid4().hex[:16]
        self.db.execute(
            "INSERT INTO missoes VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (mid, titulo, entrada, saida_esperada, dono,
             _iso(prazo) if isinstance(prazo, datetime) else prazo,
             "em_execucao", teto_voltas, 0, agora, agora, agora, None, None, None))
        self.db.commit()
        return mid

    def _missao(self, missao_id: str) -> dict:
        linha = self.db.execute(
            "SELECT * FROM missoes WHERE id=?", (missao_id,)).fetchone()
        if linha is None:
            raise LookupError(f"missao desconhecida: {missao_id}")
        return dict(linha)

    def missao(self, missao_id: str, token_sessao=None) -> dict:
        """Missao gravada, com sessao se o supervisor governa."""
        self._sessao_leitura(token_sessao)
        return self._missao(missao_id)

    def registrar_checkpoint(self, missao_id, etapa, prova, dono=None,
                             quando=None, token_sessao=None) -> int:
        identidade = self._sessao(token_sessao)
        m = self._missao(missao_id)
        if identidade is not None and identidade != m["dono"]:
            raise PermissionError(
                "checkpoint so com sessao do dono atual da missao")
        if m["estado"] in ESTADOS_FINAIS:
            raise ValueError("missao final nao recebe checkpoint")
        if dono is not None and str(dono).strip() != m["dono"]:
            raise ValueError(
                "checkpoint so do dono atual, dono antigo ou terceiro "
                "nao grava checkpoint")
        if not str(etapa).strip() or not isinstance(prova, str) \
                or not prova.strip():
            raise ValueError("checkpoint exige etapa, dono e prova")
        momento = self._data_nao_futura(quando)
        if momento < _parse(m["criado_em"]):
            raise ValueError(
                "checkpoint anterior a criacao da missao nao grava")
        agora = _iso(momento)
        # Checkpoint retroativo nao apaga atividade mais nova ja gravada.
        ultima = agora if momento >= _parse(m["ultima_atividade"]) \
            else m["ultima_atividade"]
        # Aguardando confirmacao e bloqueada nao sao apagados pelo
        # checkpoint, o estado so avanca de pendente para em_execucao.
        estado = "em_execucao" if m["estado"] in (
            "pendente", "em_execucao") else m["estado"]
        cur = self.db.execute(
            "INSERT INTO checkpoints (missao_id, etapa, prova, dono, criado_em)"
            " VALUES (?,?,?,?,?)",
            (missao_id, etapa, prova, m["dono"], agora))
        self.db.execute(
            "UPDATE missoes SET ultima_atividade=?, atualizado_em=?,"
            " acordado_em=NULL, estado=? WHERE id=?",
            (ultima, agora, estado, missao_id))
        self.db.commit()
        return cur.lastrowid

    def _checkpoints(self, missao_id: str) -> list[dict]:
        return [dict(r) for r in self.db.execute(
            "SELECT * FROM checkpoints WHERE missao_id=? ORDER BY id",
            (missao_id,))]

    def checkpoints(self, missao_id: str,
                    token_sessao=None) -> list[dict]:
        """Checkpoints da missao, com sessao se governa."""
        self._sessao_leitura(token_sessao)
        return self._checkpoints(missao_id)

    def registrar_volta(self, missao_id: str,
                        token_sessao=None) -> int:
        self._sessao(token_sessao)
        m = self._missao(missao_id)
        if m["estado"] in ESTADOS_FINAIS:
            raise ValueError("missao final nao registra volta")
        voltas = m["voltas"] + 1
        self.db.execute("UPDATE missoes SET voltas=? WHERE id=?",
                        (voltas, missao_id))
        self.db.commit()
        return voltas

    def bloquear(self, missao_id, motivo, quando=None,
                 token_sessao=None) -> None:
        self._sessao(token_sessao)
        m = self._missao(missao_id)
        if m["estado"] in ESTADOS_FINAIS:
            raise ValueError("missao final nao bloqueia")
        if not str(motivo).strip():
            raise ValueError("bloqueio exige motivo")
        agora = _iso(_agora(quando))
        self._expirar_handoffs_pendentes(missao_id)
        self.db.execute(
            "UPDATE missoes SET estado='bloqueada', atualizado_em=? WHERE id=?",
            (agora, missao_id))
        self.db.commit()

    def concluir(self, missao_id, prova, auditor, quando=None,
                 token_sessao=None) -> dict:
        identidade = self._sessao(token_sessao)
        if identidade is not None and \
                str(auditor).strip().casefold() != identidade.casefold():
            raise PermissionError(
                "auditor e o usuario da sessao, nome livre nao "
                "audita nem conclui missao")
        self._data_nao_futura(quando)
        m = self._missao(missao_id)
        if m["estado"] in ESTADOS_FINAIS:
            raise ValueError("missao ja final")
        if not isinstance(prova, str) or not prova.strip():
            raise ValueError("conclusao exige prova no lugar real")
        # Auditor e identidade nomeada, diferente do dono atual e de
        # quem gravou checkpoint. Rotulo generico nao audita nada.
        auditor = _identidade_nomeada(auditor, "auditor")
        checkpoints = self._checkpoints(missao_id)
        executores = {_normalizar_chave(m["dono"])}
        executores.update(
            _normalizar_chave(c["dono"]) for c in checkpoints)
        if _normalizar_chave(auditor) in executores:
            raise ValueError(
                "auditor deve ser identidade nomeada diferente do dono "
                "e de quem executou")
        if not checkpoints:
            raise ValueError(
                "conclusao exige checkpoint gravado pelo dono atual")
        if prova.strip() != str(checkpoints[-1]["prova"]).strip():
            raise ValueError(
                "prova final deve ser a prova do ultimo checkpoint")
        agora = _iso(_agora(quando))
        self._expirar_handoffs_pendentes(missao_id)
        self.db.execute(
            "UPDATE confirmacoes_receptor SET estado='expirada'"
            " WHERE missao_id=? AND estado='pendente'", (missao_id,))
        self.db.execute(
            "UPDATE missoes SET estado='concluida', prova_final=?, auditor=?,"
            " atualizado_em=?, ultima_atividade=? WHERE id=?",
            (prova, auditor, agora, agora, missao_id))
        self.db.commit()
        return self._missao(missao_id)

    # handoff ------------------------------------------------------------
    def _expirar_handoffs_pendentes(self, missao_id: str) -> None:
        self.db.execute(
            "UPDATE handoffs SET estado='expirado'"
            " WHERE missao_id=? AND estado='pendente'", (missao_id,))

    def propor_handoff(self, missao_id, para, motivo, quando=None,
                       validade_minutos=HANDOFF_VALIDADE_MINUTOS,
                       token_sessao=None) -> str:
        identidade = self._sessao(token_sessao)
        m = self._missao(missao_id)
        if identidade is not None and identidade != m["dono"]:
            raise PermissionError(
                "handoff so o dono atual propoe, com a sessao dele")
        if identidade is not None:
            receptor = self._autoridade_conn.execute(
                "SELECT email FROM usuarios WHERE tenant_id = ?"
                " AND email = ? AND ativo = 1",
                (self._autoridade_tenant_id,
                 str(para).strip().casefold())).fetchone()
            if receptor is None:
                raise PermissionError(
                    "receptor do handoff precisa ser usuario ativo "
                    "do tenant, nome livre nao recebe missao")
            para = receptor[0]
        if m["estado"] in ESTADOS_FINAIS:
            raise ValueError("missao final nao passa de dono")
        if not str(para).strip() or str(para).strip() == m["dono"]:
            raise ValueError("handoff para o mesmo dono nao e passagem")
        if not str(motivo).strip():
            raise ValueError("handoff exige motivo")
        if not _eh_int(validade_minutos) or validade_minutos <= 0:
            raise ValueError("validade do handoff deve ser positiva")
        momento = _agora(quando)
        agora = _iso(momento)
        expira = _iso(momento + timedelta(minutes=validade_minutos))
        # Proposta nova aposenta a pendente anterior. Handoff velho
        # nunca confirma depois que outro tomou o lugar dele.
        self._expirar_handoffs_pendentes(missao_id)
        hid = uuid.uuid4().hex[:16]
        self.db.execute(
            "INSERT INTO handoffs (id, missao_id, de, para, motivo, estado,"
            " criado_em, confirmado_em, expira_em)"
            " VALUES (?,?,?,?,?,?,?,NULL,?)",
            (hid, missao_id, m["dono"], str(para).strip(), motivo,
             "pendente", agora, expira))
        self.db.execute(
            "UPDATE missoes SET estado='aguardando_confirmacao',"
            " atualizado_em=? WHERE id=?", (agora, missao_id))
        self.db.commit()
        return hid

    def _handoff_vigente(self, handoff_id, quem, quando) -> tuple[dict, dict]:
        linha = self.db.execute(
            "SELECT rowid AS _rowid, * FROM handoffs WHERE id=?",
            (handoff_id,)).fetchone()
        if linha is None:
            raise LookupError(f"handoff desconhecido: {handoff_id}")
        h = dict(linha)
        if h["estado"] != "pendente":
            raise ValueError(
                f"handoff velho ou ja decidido, estado {h['estado']}")
        if quem != h["para"]:
            raise ValueError("so quem recebe decide a passagem")
        m = self._missao(h["missao_id"])
        momento = _agora(quando)
        criado = _parse(h["criado_em"])
        expira = _parse(h["expira_em"]) if h.get("expira_em") else \
            criado + timedelta(minutes=HANDOFF_VALIDADE_MINUTOS)
        mais_novo = self.db.execute(
            "SELECT COUNT(*) FROM handoffs WHERE missao_id=? AND rowid>?",
            (h["missao_id"], h["_rowid"])).fetchone()[0]
        velho = (
            momento < criado
            or momento > expira
            or mais_novo > 0
            or m["estado"] in ESTADOS_FINAIS
            or m["estado"] != "aguardando_confirmacao"
            or m["dono"] != h["de"]
        )
        if velho:
            self.db.execute(
                "UPDATE handoffs SET estado='expirado' WHERE id=?",
                (handoff_id,))
            if (m["estado"] == "aguardando_confirmacao"
                    and m["dono"] == h["de"]):
                self.db.execute(
                    "UPDATE missoes SET estado='em_execucao',"
                    " atualizado_em=? WHERE id=?",
                    (_iso(momento), h["missao_id"]))
            self.db.commit()
            raise ValueError(
                "handoff velho rejeitado, dono continua quem passou")
        return h, m

    def confirmar_handoff(self, handoff_id, quem_confirma, quando=None,
                          token_sessao=None) -> dict:
        identidade = self._sessao(token_sessao)
        if identidade is not None:
            quem_confirma = identidade
        h, _m = self._handoff_vigente(handoff_id, quem_confirma, quando)
        agora = _iso(_agora(quando))
        self.db.execute(
            "UPDATE handoffs SET estado='confirmado', confirmado_em=? WHERE id=?",
            (agora, handoff_id))
        self.db.execute(
            "UPDATE missoes SET dono=?, estado='em_execucao',"
            " ultima_atividade=?, atualizado_em=?, acordado_em=NULL WHERE id=?",
            (h["para"], agora, agora, h["missao_id"]))
        self.db.commit()
        return self._missao(h["missao_id"])

    def recusar_handoff(self, handoff_id, quem_recusa, quando=None,
                        token_sessao=None) -> dict:
        identidade = self._sessao(token_sessao)
        if identidade is not None:
            quem_recusa = identidade
        h, _m = self._handoff_vigente(handoff_id, quem_recusa, quando)
        agora = _iso(_agora(quando))
        self.db.execute(
            "UPDATE handoffs SET estado='recusado', confirmado_em=? WHERE id=?",
            (agora, handoff_id))
        self.db.execute(
            "UPDATE missoes SET estado='em_execucao', atualizado_em=? WHERE id=?",
            (agora, h["missao_id"]))
        self.db.commit()
        return self._missao(h["missao_id"])  # dono continua quem passou

    # vigia --------------------------------------------------------------
    def registrar_confirmacao_receptor(
            self, missao_id, receptor, quando=None,
            validade_minutos=HANDOFF_VALIDADE_MINUTOS,
            token_sessao=None) -> str:
        identidade = self._sessao(token_sessao)
        if identidade is not None:
            if str(receptor).strip().casefold() != identidade.casefold():
                raise PermissionError(
                    "confirmacao do receptor e com a sessao dele, "
                    "ninguem confirma por outro")
            receptor = identidade
        """O receptor registra a propria confirmacao de recebimento.

        E este registro gravado, e nao alegacao de quem chama a
        vigia, que autoriza a substituicao por silencio. Receptor e
        identidade nomeada diferente do dono atual, missao ativa,
        validade positiva. Registro novo aposenta o pendente anterior
        da mesma missao. Confirmacao usada ou expirada nao transfere
        de novo.
        """
        m = self._missao(missao_id)
        if m["estado"] in ESTADOS_FINAIS:
            raise ValueError("missao final nao recebe confirmacao")
        receptor = _identidade_nomeada(receptor, "receptor")
        if _normalizar_chave(receptor) == _normalizar_chave(m["dono"]):
            raise ValueError("receptor deve ser diferente do dono atual")
        if not _eh_int(validade_minutos) or validade_minutos <= 0:
            raise ValueError("validade da confirmacao deve ser positiva")
        momento = _agora(quando)
        self.db.execute(
            "UPDATE confirmacoes_receptor SET estado='substituida'"
            " WHERE missao_id=? AND estado='pendente'", (missao_id,))
        cid = uuid.uuid4().hex[:16]
        self.db.execute(
            "INSERT INTO confirmacoes_receptor (id, missao_id, receptor,"
            " estado, criado_em, expira_em, usada_em)"
            " VALUES (?,?,?,?,?,?,NULL)",
            (cid, missao_id, receptor, "pendente", _iso(momento),
             _iso(momento + timedelta(minutes=validade_minutos))))
        self.db.commit()
        return cid

    def _confirmacao_registrada(self, missao_id, dono_atual,
                                quando) -> dict | None:
        linha = self.db.execute(
            "SELECT * FROM confirmacoes_receptor"
            " WHERE missao_id=? AND estado='pendente'"
            " ORDER BY rowid DESC LIMIT 1", (missao_id,)).fetchone()
        if linha is None:
            return None
        c = dict(linha)
        if (_normalizar_chave(c["receptor"])
                == _normalizar_chave(dono_atual)
                or quando < _parse(c["criado_em"])
                or quando > _parse(c["expira_em"])):
            return None
        return c

    def vigia_decisoes(self, quando=None, silencio_acordar_seg=300,
                       silencio_substituir_seg=600,
                       token_sessao=None) -> list[dict]:
        """Decisao mecanica por missao ativa, sem executar substituicao.

        ok: atividade recente. acordar: silencio acima do limite.
        substituir_do_checkpoint: silencio acima do segundo limite,
        sempre exigindo confirmacao do receptor registrada para
        aplicar. escalar_supervisor: teto de voltas ou prazo
        estourado. Leitura governada: sessao interna obrigatoria
        quando o supervisor governa.
        """
        self._sessao_leitura(token_sessao)
        agora = _agora(quando)
        decisoes = []
        for linha in self.db.execute(
                "SELECT * FROM missoes WHERE estado IN (%s)"
                % ",".join("?" * len(ESTADOS_ATIVOS)), ESTADOS_ATIVOS):
            m = dict(linha)
            silencio = (agora - _parse(m["ultima_atividade"])).total_seconds()
            if m["voltas"] > m["teto_voltas"]:
                acao, motivo = "escalar_supervisor", "teto de voltas estourado"
            elif m["prazo"] and agora > _parse(m["prazo"]):
                acao, motivo = "escalar_supervisor", "prazo estourado"
            elif silencio >= silencio_substituir_seg:
                acao = "substituir_do_checkpoint"
                motivo = "silencio acima do limite de substituicao"
            elif silencio >= silencio_acordar_seg:
                acao, motivo = "acordar", "silencio acima do limite"
            else:
                acao, motivo = "ok", "atividade recente"
            confirmacao = self._confirmacao_registrada(
                m["id"], m["dono"], agora)
            decisoes.append({
                "missao_id": m["id"], "titulo": m["titulo"], "dono": m["dono"],
                "estado": m["estado"], "acao": acao, "motivo": motivo,
                "silencio_segundos": int(silencio),
                "ultimo_checkpoint": (self._checkpoints(m["id"]) or [None])[-1],
                "requer_novo_dono_confirmado":
                    acao == "substituir_do_checkpoint",
                "confirmacao_receptor_registrada": confirmacao is not None,
                "receptor_confirmado": (
                    confirmacao["receptor"] if confirmacao else None),
                "aplicado": False,
                "novo_dono": None,
            })
        return decisoes

    @staticmethod
    def _substituto_indicado(valor: Any, dono_atual: str) -> str | None:
        """Nome apenas indicado por quem chama a vigia.

        Indicacao nao e confirmacao: texto, tupla (nome, True) ou
        mapa com confirmado True so nomeiam o candidato. Quem
        autoriza e a confirmacao do receptor registrada no banco.
        """
        nome = None
        indicado = False
        if isinstance(valor, str):
            nome, indicado = valor, True
        elif isinstance(valor, (tuple, list)) and len(valor) == 2:
            nome, indicado = valor[0], valor[1] is True
        elif isinstance(valor, Mapping):
            nome = valor.get("novo_dono") or valor.get("dono")
            indicado = valor.get("confirmado") is True
        if not indicado or not isinstance(nome, str):
            return None
        nome = nome.strip()
        if not nome or _normalizar_chave(nome) == _normalizar_chave(dono_atual):
            return None
        return nome

    def aplicar_vigia(self, quando=None, substitutos_confirmados=None,
                      token_sessao=None, **limites) -> list[dict]:
        self._sessao(token_sessao)
        """Aplica a vigia sem orfanar missao nenhuma.

        acordar registra o despertar. substituir_do_checkpoint so
        transfere a missao, do ultimo checkpoint e com historico
        gravado, quando existe confirmacao do receptor registrada
        por registrar_confirmacao_receptor, valida e ainda nao
        usada, para aquela missao. Alegacao de quem chama, mesmo
        com confirmado True, nao transfere. Indicacao em
        substitutos_confirmados, quando presente, precisa bater com
        o receptor registrado, divergencia nao transfere. Sem
        confirmacao registrada, nada muda de dono nem de estado
        final: a missao continua ativa com o dono atual, que e
        acordado de novo, e a decisao volta com aplicado falso.
        """
        agora = _agora(quando)
        decisoes = self.vigia_decisoes(
            quando=agora, token_sessao=token_sessao, **limites)
        for d in decisoes:
            if d["acao"] == "acordar":
                self.db.execute(
                    "UPDATE missoes SET acordado_em=? WHERE id=?",
                    (_iso(agora), d["missao_id"]))
                d["aplicado"] = True
            elif d["acao"] == "substituir_do_checkpoint":
                bruto = None
                if isinstance(substitutos_confirmados, Mapping):
                    bruto = substitutos_confirmados.get(d["missao_id"])
                elif isinstance(substitutos_confirmados, str):
                    bruto = substitutos_confirmados
                indicado = self._substituto_indicado(bruto, d["dono"])
                confirmacao = self._confirmacao_registrada(
                    d["missao_id"], d["dono"], agora)
                if confirmacao is None:
                    self.db.execute(
                        "UPDATE missoes SET acordado_em=? WHERE id=?",
                        (_iso(agora), d["missao_id"]))
                    d["motivo"] += (
                        ", sem confirmacao do receptor registrada a"
                        " missao nao orfana e o dono atual continua,"
                        " alegacao de quem chama nao basta")
                    continue
                novo_dono = confirmacao["receptor"]
                if (indicado is not None
                        and _normalizar_chave(indicado)
                        != _normalizar_chave(novo_dono)):
                    self.db.execute(
                        "UPDATE missoes SET acordado_em=? WHERE id=?",
                        (_iso(agora), d["missao_id"]))
                    d["motivo"] += (
                        ", indicado diverge do receptor registrado,"
                        " nada transfere")
                    continue
                self._expirar_handoffs_pendentes(d["missao_id"])
                self.db.execute(
                    "UPDATE confirmacoes_receptor"
                    " SET estado='usada', usada_em=? WHERE id=?",
                    (_iso(agora), confirmacao["id"]))
                self.db.execute(
                    "INSERT INTO handoffs (id, missao_id, de, para, motivo,"
                    " estado, criado_em, confirmado_em, expira_em)"
                    " VALUES (?,?,?,?,?,?,?,?,?)",
                    (uuid.uuid4().hex[:16], d["missao_id"], d["dono"],
                     novo_dono,
                     "substituicao por silencio do checkpoint com"
                     f" confirmacao do receptor registrada"
                     f" {confirmacao['id']}",
                     "confirmado", _iso(agora), _iso(agora), _iso(agora)))
                self.db.execute(
                    "UPDATE missoes SET dono=?, estado='em_execucao',"
                    " ultima_atividade=?, atualizado_em=?,"
                    " acordado_em=NULL WHERE id=?",
                    (novo_dono, _iso(agora), _iso(agora), d["missao_id"]))
                d["aplicado"] = True
                d["novo_dono"] = novo_dono
        self.db.commit()
        return decisoes

    # painel -------------------------------------------------------------
    def painel(self, quando=None, token_sessao=None) -> dict:
        """Painel vivo, com sessao interna se o supervisor governa."""
        self._sessao_leitura(token_sessao)
        agora = _agora(quando)
        missoes = []
        contagem: dict[str, int] = {}
        for linha in self.db.execute("SELECT * FROM missoes ORDER BY criado_em"):
            m = dict(linha)
            contagem[m["estado"]] = contagem.get(m["estado"], 0) + 1
            pendentes = self.db.execute(
                "SELECT COUNT(*) FROM handoffs"
                " WHERE missao_id=? AND estado='pendente'",
                (m["id"],)).fetchone()[0]
            missoes.append({
                "id": m["id"], "titulo": m["titulo"], "dono": m["dono"],
                "estado": m["estado"], "prazo": m["prazo"],
                "voltas": m["voltas"], "teto_voltas": m["teto_voltas"],
                "ultima_atividade": m["ultima_atividade"],
                "silencio_segundos": int(
                    (agora - _parse(m["ultima_atividade"])).total_seconds()),
                "travada": m["estado"] == "bloqueada",
                "esperando_confirmacao": m["estado"] == "aguardando_confirmacao",
                "handoffs_pendentes": pendentes,
                "checkpoints": len(self._checkpoints(m["id"])),
            })
        return {"contagem_por_estado": contagem, "missoes": missoes}


# ---------------------------------------------------------------- cerebros

CAMADAS = ("mae", "nicho", "cliente")  # precedencia crescente


@dataclass
class EntradaCerebro:
    camada: str
    chave: str
    valor: Any
    versao: int
    fonte: str
    nicho_id: str | None = None
    cliente_id: str | None = None
    ator: str | None = None
    selada: bool = False


class Cerebros:
    """Mae, nicho e cliente versionados, isolados e com conflito.

    Isolamento: mae e global, nicho exige nicho_id, cliente exige
    cliente_id e pode amarrar o nicho_id dele. Resolver sem o id da
    camada nao enxerga a camada, e cliente de um nicho nao vaza para
    resolucao de outro nicho. Precedencia normal dentro do escopo:
    cliente vence nicho, nicho vence mae.

    Chave protegida so vale vinda da mae, e na mae so entra pela
    fonte unica, sempre: escrita manual de chave protegida na mae e
    rejeitada antes da semeadura, depois dela e mesmo com o valor
    igual ao vigente. Apelido de preco ou oferta e a mesma chave
    protegida canonica, com ou sem acento e caixa. Tentativa em
    nicho ou cliente vira conflito bloqueante e nunca vira valor
    vigente, mesmo sem a mae semeada: sem mae, a resolucao volta
    nao encontrada, nunca o valor tentado.

    Volta 6: definir que governa exige sessao do nucleo e fonte
    estruturada, nunca texto livre. Mae so owner ou admin, nicho e
    cliente member para cima, viewer nao define. Entrada sem
    sessao e rascunho local nao selado e nao persiste no estado
    comum. Apelido de preco, parcela, quantia, montante e afins,
    e a chave protegida canonica em qualquer camada ou aninhado.
    """

    def __init__(self, nucleo_conn: Any = None,
                 tenant_id: int | None = None):
        self._historico: list[EntradaCerebro] = []
        self._vigentes: dict[tuple, EntradaCerebro] = {}
        self._semeadas_da_fonte: set[str] = set()
        self._registro_fonte: FonteRegistry | None = None
        self._versao_semeada: int | None = None
        self._hash_semeada: str | None = None
        self._autoridade_conn = None
        self._autoridade_tenant_id = None
        if nucleo_conn is not None or tenant_id is not None:
            self.ligar_autoridade(nucleo_conn, tenant_id)

    def ligar_autoridade(self, nucleo_conn: Any = None,
                         tenant_id: int | None = None):
        if nucleo_conn is None or not hasattr(nucleo_conn, "execute") \
                or not isinstance(tenant_id, int) \
                or isinstance(tenant_id, bool) or tenant_id <= 0:
            raise PermissionError(
                "cerebros que governam so ligam com banco do "
                "nucleo e tenant_id")
        if self._autoridade_conn is not None and (
                self._autoridade_conn is not nucleo_conn
                or self._autoridade_tenant_id != tenant_id):
            raise PermissionError(
                "cerebros ja ligados a outro banco ou tenant")
        self._autoridade_conn = nucleo_conn
        self._autoridade_tenant_id = tenant_id
        return self

    @staticmethod
    def _fonte_estruturada(fonte: Any) -> str:
        """Fonte de proveniencia estruturada, nunca texto livre.

        Aceita mapa {tipo, referencia} ou texto tipo:referencia,
        por exemplo onboarding:cliente-a ou fonte_unica:v1:abc123.
        Texto solto como mae v1 ou tentativa nao e fonte.
        """
        if isinstance(fonte, Mapping):
            tipo = fonte.get("tipo")
            referencia = fonte.get("referencia")
            if set(fonte) - {"tipo", "referencia"} or \
                    not isinstance(tipo, str) or \
                    not isinstance(referencia, str):
                raise ValueError(
                    "fonte estruturada exige tipo e referencia")
            fonte = f"{tipo.strip()}:{referencia.strip()}"
        if not isinstance(fonte, str) or not re.fullmatch(
                r"[a-z][a-z0-9_]{2,}:[^\s:][^\s]*", fonte.strip()):
            raise ValueError(
                "fonte nao e texto livre, use tipo:referencia "
                "estruturada, por exemplo onboarding:cliente-a")
        return fonte.strip()

    def _sessao_definir(self, camada, token_sessao, nucleo_conn,
                        tenant_id):
        conn = nucleo_conn if nucleo_conn is not None \
            else self._autoridade_conn
        tenant = tenant_id if tenant_id is not None \
            else self._autoridade_tenant_id
        if conn is None or tenant is None:
            raise PermissionError(
                "definir cerebro que governa exige banco, tenant "
                "e token de sessao do nucleo")
        if self._autoridade_conn is not None and (
                conn is not self._autoridade_conn
                or tenant != self._autoridade_tenant_id):
            raise PermissionError(
                "sessao de outro banco ou tenant nao define cerebro")
        try:
            from . import nucleo as _nucleo
        except ImportError:
            import nucleo as _nucleo  # type: ignore
        try:
            usuario = _nucleo._exigir_sessao(
                conn, tenant, token_sessao, "escrever")
        except Exception as erro:
            raise PermissionError(
                f"definir cerebro exige sessao do nucleo: {erro}"
            ) from erro
        if camada == "mae" and usuario["papel"] not in (
                "owner", "admin"):
            raise PermissionError(
                "mae so owner ou admin define, member nao define mae")
        if self._autoridade_conn is None:
            self.ligar_autoridade(conn, tenant)
        return str(usuario["email"])

    @staticmethod
    def _id_limpo(valor: Any, nome: str) -> str | None:
        if valor is None:
            return None
        texto = str(valor).strip()
        if not texto:
            raise ValueError(f"{nome} vazio nao isola nada")
        return texto

    @staticmethod
    def _chave_canonica(chave: Any) -> str:
        if not isinstance(chave, str) or not chave.strip():
            raise ValueError("entrada exige chave em texto")
        normalizada = _normalizar_chave(chave)
        # Catalogo e padrao: apelido de preco fora do catalogo, como
        # preco_promocional ou valor_com_desconto, e a oferta
        # protegida, nunca campo livre de nicho ou cliente.
        canonica = _canonico_protegido(normalizada)
        if canonica in CHAVES_PROTEGIDAS_MAE:
            return canonica
        return chave.strip()

    @staticmethod
    def _chave_escopo(camada, chave, nicho_id, cliente_id) -> tuple:
        if camada == "mae":
            return ("mae", None, None, chave)
        if camada == "nicho":
            return ("nicho", nicho_id, None, chave)
        return ("cliente", None, cliente_id, chave)

    def definir(self, camada, chave, valor, versao, fonte,
                nicho_id=None, cliente_id=None,
                token_sessao=None, nucleo_conn=None,
                tenant_id=None) -> EntradaCerebro:
        if token_sessao is not None or nucleo_conn is not None \
                or tenant_id is not None \
                or self._autoridade_conn is not None:
            ator = self._sessao_definir(
                camada, token_sessao, nucleo_conn, tenant_id)
            fonte = self._fonte_estruturada(fonte)
            return self._definir(
                camada, chave, valor, versao, fonte,
                nicho_id=nicho_id, cliente_id=cliente_id,
                da_fonte=False, ator=ator, selada=True)
        return self._definir(camada, chave, valor, versao, fonte,
                             nicho_id=nicho_id, cliente_id=cliente_id,
                             da_fonte=False)

    def _definir(self, camada, chave, valor, versao, fonte,
                 nicho_id=None, cliente_id=None,
                 da_fonte=False, forcar=False, ator=None,
                 selada=False) -> EntradaCerebro:
        if camada not in CAMADAS:
            raise ValueError(f"camada invalida: {camada}")
        chave = self._chave_canonica(chave)
        if not isinstance(fonte, str) or not fonte.strip():
            raise ValueError("entrada exige chave e fonte")
        if not _eh_int(versao) or versao < 1:
            raise ValueError("versao deve ser inteiro >= 1")
        nicho_id = self._id_limpo(nicho_id, "nicho_id")
        cliente_id = self._id_limpo(cliente_id, "cliente_id")
        if camada == "mae" and (nicho_id is not None
                                or cliente_id is not None):
            raise ValueError("mae e global, sem nicho_id nem cliente_id")
        if camada == "nicho":
            if nicho_id is None:
                raise ValueError("nicho exige nicho_id para nao vazar")
            if cliente_id is not None:
                raise ValueError("nicho nao recebe cliente_id")
        if camada == "cliente" and cliente_id is None:
            raise ValueError("cliente exige cliente_id para nao vazar")

        if camada == "mae" and not da_fonte \
                and chave in CHAVES_PROTEGIDAS_MAE:
            raise ValueError(
                "chave protegida na mae so entra pela fonte unica, "
                "sempre, escrita manual rejeitada")
        if not da_fonte:
            # Preco, horario ou fidelidade aninhados em mapa livre,
            # condicoes com preco_promocional dentro, tambem nao
            # viram campo livre: chave protegida so na mae semeada.
            aninhada = _contem_chave_protegida(valor)
            if aninhada is not None:
                raise ValueError(
                    f"chave protegida aninhada nao e campo livre: "
                    f"{aninhada}, preco e horario so vem da fonte unica")
        escopo = self._chave_escopo(camada, chave, nicho_id, cliente_id)
        atual = self._vigentes.get(escopo)
        if atual is not None and not (forcar and da_fonte):
            if versao < atual.versao:
                raise ValueError("versao antiga nao sobrescreve vigente")
            if versao == atual.versao:
                if valor != atual.valor or nicho_id != atual.nicho_id:
                    raise ValueError(
                        "conflito duro: mesma camada, mesma versao, "
                        "valor ou escopo diferente")
                return atual
        if atual is not None and forcar and da_fonte \
                and versao == atual.versao and valor == atual.valor:
            return atual
        entrada = EntradaCerebro(
            camada, chave, copy.deepcopy(valor), versao, fonte,
            nicho_id=nicho_id, cliente_id=cliente_id,
            ator=ator or ("fonte_unica" if da_fonte else None),
            selada=bool(selada or da_fonte))
        self._vigentes[escopo] = entrada
        self._historico.append(entrada)
        return entrada

    def resolver(self, chave: str, nicho_id=None, cliente_id=None) -> dict:
        self._sincronizar_fonte()
        chave_solicitada = chave
        chave = self._chave_canonica(chave)
        nicho_id = self._id_limpo(nicho_id, "nicho_id")
        cliente_id = self._id_limpo(cliente_id, "cliente_id")
        presentes: dict[str, EntradaCerebro] = {}
        conflitos: list[dict] = []

        mae = self._vigentes.get(self._chave_escopo("mae", chave, None, None))
        if mae is not None:
            presentes["mae"] = mae
        if nicho_id is not None:
            nicho = self._vigentes.get(
                self._chave_escopo("nicho", chave, nicho_id, None))
            if nicho is not None:
                presentes["nicho"] = nicho
        if cliente_id is not None:
            cliente = self._vigentes.get(
                self._chave_escopo("cliente", chave, None, cliente_id))
            if cliente is not None:
                if (cliente.nicho_id is not None
                        and nicho_id is not None
                        and cliente.nicho_id != nicho_id):
                    # Nao expoe nem o valor tentado, isolamento e
                    # nao vazar dado de outro escopo na resolucao.
                    conflitos.append({
                        "tipo": "isolamento", "camada": "cliente",
                        "motivo": "cliente pertence a outro nicho_id",
                    })
                else:
                    presentes["cliente"] = cliente

        base = {"chave": chave, "chave_solicitada": chave_solicitada,
                "nicho_id": nicho_id,
                "cliente_id": cliente_id,
                "protegida": chave in CHAVES_PROTEGIDAS_MAE}
        if chave in CHAVES_PROTEGIDAS_MAE:
            if "mae" not in presentes:
                for camada in ("nicho", "cliente"):
                    if camada in presentes:
                        conflitos.append({
                            "tipo": "bloqueante", "camada": camada,
                            "valor_tentado": copy.deepcopy(
                                presentes[camada].valor),
                            "valor_vigente": None,
                            "motivo": "chave protegida sem mae semeada, "
                                      "valor de nicho ou cliente nao vale",
                        })
                return {**base, "valor": None, "camada": None,
                        "versao": None, "fonte": None,
                        "conflitos": conflitos, "encontrado": False}
            vencedora = presentes["mae"]
            for camada in ("nicho", "cliente"):
                if camada in presentes and not _igual_estrito(
                        vencedora.valor, presentes[camada].valor):
                    conflitos.append({
                        "tipo": "bloqueante", "camada": camada,
                        "valor_tentado": copy.deepcopy(
                            presentes[camada].valor),
                        "valor_vigente": copy.deepcopy(vencedora.valor),
                        "motivo": "chave protegida da mae, fonte unica manda",
                    })
        else:
            if not presentes:
                return {**base, "valor": None, "camada": None,
                        "versao": None, "fonte": None,
                        "conflitos": conflitos, "encontrado": False}
            vencedora = next(presentes[c] for c in reversed(CAMADAS)
                             if c in presentes)
            for camada, entrada in presentes.items():
                if camada != vencedora.camada and \
                        entrada.valor != vencedora.valor:
                    conflitos.append({
                        "tipo": "sobrescrita_por_precedencia",
                        "camada": camada,
                        "valor_tentado": copy.deepcopy(entrada.valor),
                        "valor_vigente": copy.deepcopy(vencedora.valor),
                        "motivo": f"{vencedora.camada} vence {camada}",
                    })
        return {**base, "valor": copy.deepcopy(vencedora.valor),
                "camada": vencedora.camada, "versao": vencedora.versao,
                "fonte": vencedora.fonte, "conflitos": conflitos,
                "encontrado": True}

    def historico(self, chave: str | None = None, nicho_id=None,
                  cliente_id=None, camada: str | None = None,
                  escopo: Any = None) -> list[dict]:
        """Historico somente dentro de um escopo nomeado.

        Escopo e obrigatorio: ``camada="mae"``, ``nicho_id`` ou
        ``cliente_id`` (ou ``escopo`` com um desses). Sem escopo nao
        ha historico, porque historico aberto vazaria nicho e
        cliente alheios. Com nicho, voltam mae global e aquele
        nicho, nunca cliente nem outro nicho. Com cliente, voltam
        mae global e aquele cliente, nunca outro cliente, e nicho
        so entra se tambem nomeado e compativel com o cliente.
        """
        self._sincronizar_fonte()
        if isinstance(escopo, Mapping):
            nicho_id = nicho_id if nicho_id is not None \
                else escopo.get("nicho_id")
            cliente_id = cliente_id if cliente_id is not None \
                else escopo.get("cliente_id")
            camada = camada if camada is not None else escopo.get("camada")
        elif isinstance(escopo, str):
            camada = camada if camada is not None else escopo
        elif escopo is not None:
            raise ValueError("escopo do historico invalido")
        nicho_id = self._id_limpo(nicho_id, "nicho_id")
        cliente_id = self._id_limpo(cliente_id, "cliente_id")
        if camada is not None:
            if camada not in CAMADAS:
                raise ValueError(f"camada invalida: {camada}")
            if camada == "mae" and (nicho_id is not None
                                    or cliente_id is not None):
                raise ValueError("historico da mae nao recebe id de escopo")
            if camada == "nicho" and nicho_id is None:
                raise ValueError("historico de nicho exige nicho_id")
            if camada == "nicho" and cliente_id is not None:
                raise ValueError("historico de nicho nao recebe cliente_id")
            if camada == "cliente" and cliente_id is None:
                raise ValueError("historico de cliente exige cliente_id")
        if camada is None and nicho_id is None and cliente_id is None:
            raise ValueError(
                "historico exige escopo: camada mae, nicho_id ou "
                "cliente_id, historico aberto vaza outro escopo")
        if chave is not None:
            chave = self._chave_canonica(chave)

        def dentro(e: EntradaCerebro) -> bool:
            if chave is not None and e.chave != chave:
                return False
            if camada == "mae":
                return e.camada == "mae"
            if camada == "nicho":
                return e.camada == "mae" or (
                    e.camada == "nicho" and e.nicho_id == nicho_id)
            if camada == "cliente":
                if e.camada == "mae":
                    return True
                if e.camada == "cliente":
                    return e.cliente_id == cliente_id and (
                        nicho_id is None or e.nicho_id is None
                        or e.nicho_id == nicho_id)
                return nicho_id is not None and e.nicho_id == nicho_id
            # Sem camada nomeada, o escopo e o id informado.
            if e.camada == "mae":
                return True
            if e.camada == "nicho":
                return nicho_id is not None and e.nicho_id == nicho_id
            return cliente_id is not None and e.cliente_id == cliente_id \
                and (nicho_id is None or e.nicho_id is None
                     or e.nicho_id == nicho_id)

        return [copy.deepcopy(asdict(e)) for e in self._historico
                if dentro(e)]

    def _sincronizar_fonte(self) -> None:
        """Mudanca no registro semeado propaga para a mae, ida e volta.

        Quem semeou do registro padrao, ou de registro informado,
        nao fica com preco velho: resolver, historico e serializar
        ressemeiam da versao atual antes de responder, com a nova
        semeadura gravada no historico.
        """
        registro = self._registro_fonte
        if registro is None or self._versao_semeada is None:
            return
        try:
            atual = registro.atual()
        except LookupError:
            return
        # Versao nova, volta de versao e mesma versao com outro hash
        # propagam igual: cerebro semeado nunca fica velho quando a
        # fonte anda para frente, para tras ou troca de conteudo.
        if atual.versao != self._versao_semeada \
                or atual.hash() != self._hash_semeada:
            self.semear_da_fonte(registro)

    def semear_da_fonte(self, fonte: Any = None,
                        registro: FonteRegistry | None = None,
                        registro_fonte: FonteRegistry | None = None
                        ) -> FonteUnica:
        """Semeia a mae somente de fonte registrada e atual.

        Fonte fabricada solta, fonte de versao antiga do registro e
        fonte com mesma versao e outro conteudo nao semeiam. Sem
        registro informado, o registro que manda e o padrao unico,
        ``fonte_padrao()``. Com registro informado, ou passando o
        proprio registro, a fonte precisa ser a atual dele. O
        registro fica amarrado: versao nova publicada nele propaga
        para a mae na proxima resolucao.
        """
        if registro is None:
            registro = registro_fonte
        if isinstance(fonte, FonteRegistry):
            if registro is not None and registro is not fonte:
                raise ValueError("registro informado diverge do semeado")
            registro = fonte
            fonte = registro.atual()
        if registro is not None and not isinstance(registro, FonteRegistry):
            raise ValueError("registro da fonte deve ser FonteRegistry")
        if fonte is None:
            if registro is None:
                registro = fonte_padrao()
            fonte = registro.atual()
        if not isinstance(fonte, FonteUnica):
            raise ValueError("semear exige FonteUnica registrada")
        erros = fonte.validar_interna()
        if erros:
            raise ValueError("; ".join(erros))
        if registro is None:
            registro = fonte_padrao()
        if not registro.selado or \
                not registro.contem(fonte, apenas_atual=True):
            raise ValueError(
                "semear so fonte selada, registrada e atual, "
                "registro local fabricado, fonte antiga ou "
                "divergente nao semeia nem governa preco ou SLA")
        fonte = registro.atual()
        base = self._base_da_fonte(fonte)
        for chave, valor in base.items():
            self._definir("mae", chave, valor, fonte.versao,
                          f"fonte_unica v{fonte.versao} {fonte.hash()[:12]}",
                          da_fonte=True, forcar=True)
            self._semeadas_da_fonte.add(chave)
        self._registro_fonte = registro
        self._versao_semeada = fonte.versao
        self._hash_semeada = fonte.hash()
        return fonte

    @staticmethod
    def _base_da_fonte(fonte: FonteUnica) -> dict:
        return {
            "versao_fonte": fonte.versao,
            "hash_fonte": fonte.hash(),
            "vigente_desde": fonte.vigente_desde,
            "vigente_desde": fonte.vigente_desde,
            "oferta_centavos": fonte.oferta_centavos,
            "downsell_centavos": fonte.downsell_centavos,
            "suporte_dias_semana": list(fonte.suporte_dias_semana),
            "suporte_inicio_hora": fonte.suporte_inicio_hora,
            "suporte_fim_hora": fonte.suporte_fim_hora,
            "suporte_horario": [fonte.suporte_inicio_hora,
                                fonte.suporte_fim_hora],
            "sla_minutos": dict(fonte.sla_minutos),
            "sla_suporte_minutos": {
                prioridade: dict(faixa)
                for prioridade, faixa in fonte.sla_suporte_minutos.items()
            },
            "promessa_resultado": fonte.promessa_resultado,
            "fidelidade_meses": fonte.fidelidade_meses,
        }

    # serializacao e estado comum ---------------------------------------
    def to_dict(self) -> dict:
        self._sincronizar_fonte()
        entradas = [copy.deepcopy(asdict(e)) for e in self._historico]
        try:
            json.dumps(entradas, ensure_ascii=False, allow_nan=False)
        except (TypeError, ValueError) as erro:
            raise ValueError(
                "cerebros com valor nao serializavel em JSON") from erro
        return {
            "entradas": entradas,
            "semeadas_da_fonte": sorted(self._semeadas_da_fonte),
            "versao_fonte_semeada": self._versao_semeada,
            "hash_fonte_semeada": self._hash_semeada,
        }

    para_dict = to_dict

    @classmethod
    def from_dict(cls, dados: Any,
                  registro_fonte: FonteRegistry | None = None,
                  _carregado: bool = False) -> "Cerebros":
        """Volta da serializacao sem aceitar mae protegida fabricada.

        Entrada protegida da mae serializada nao entra como esta:
        a mae e ressemeada da fonte registrada atual, padrao ou
        informada, e valor serializado divergente dessa fonte
        recusa a carga inteira. Nicho e cliente voltam como
        tentativas registradas, sem virar vigente protegido.
        """
        if not isinstance(dados, Mapping):
            raise ValueError("cerebros serializados devem ser um mapa")
        entradas = dados.get("entradas", dados.get("historico"))
        if not isinstance(entradas, list):
            raise ValueError("cerebros serializados sem lista de entradas")
        cerebros = cls()
        protegidas_mae: list[dict] = []
        registro = registro_fonte or fonte_padrao()
        for item in entradas:
            if not isinstance(item, Mapping):
                raise ValueError("entrada de cerebro serializada invalida")
            item = dict(item)
            desconhecidos = sorted(set(item) - {
                "camada", "chave", "valor", "versao", "fonte",
                "nicho_id", "cliente_id", "ator", "selada"})
            if desconhecidos:
                raise ValueError(
                    f"entrada de cerebro com campo desconhecido: "
                    f"{desconhecidos}")
            for campo in ("camada", "chave", "valor", "versao", "fonte"):
                if campo not in item:
                    raise ValueError(
                        f"entrada de cerebro sem campo: {campo}")
            chave_canonica = cls._chave_canonica(item["chave"])
            if item["camada"] == "mae" \
                    and chave_canonica in CHAVES_PROTEGIDAS_MAE:
                if not protegidas_mae:
                    # Ressemeia da fonte registrada no lugar da
                    # semeadura serializada, sem aceitar o valor dela.
                    cerebros.semear_da_fonte(registro)
                protegidas_mae.append({**item, "chave": chave_canonica})
                continue
            ator = item.get("ator")
            if _carregado:
                # Persistido so volta com proveniencia estruturada
                # e ator de sessao gravados, texto livre nao volta
                # como cerebro que governa.
                cls._fonte_estruturada(item["fonte"])
                if not isinstance(ator, str) or "@" not in ator:
                    raise ValueError(
                        "cerebro persistido sem ator de sessao, "
                        "carga recusada")
            cerebros._definir(
                item["camada"], item["chave"], copy.deepcopy(item["valor"]),
                item["versao"], item["fonte"],
                nicho_id=item.get("nicho_id"),
                cliente_id=item.get("cliente_id"),
                ator=ator, selada=bool(_carregado))
        if protegidas_mae:
            # Mae serializada so e historico conferivel: cada entrada
            # precisa bater com a versao dela no registro, atual ou
            # antiga conhecida. A vigente e sempre a ressemeada da
            # fonte atual, inclusive quando a fonte voltou de versao
            # depois da serializacao. Valor fabricado, versao que o
            # registro nao conhece ou divergente recusa a carga.
            bases: dict[int, dict] = {}
            for item in protegidas_mae:
                versao = item["versao"]
                if not _eh_int(versao) or versao not in registro.versoes():
                    raise ValueError(
                        "mae protegida serializada de versao que o "
                        "registro nao conhece, carga recusada")
                if versao not in bases:
                    bases[versao] = cls._base_da_fonte(
                        registro.obter(versao))
                esperado = bases[versao].get(item["chave"])
                if esperado is None or not _igual_estrito(
                        esperado, item["valor"]):
                    raise ValueError(
                        "mae protegida serializada diverge da fonte "
                        "registrada, carga recusada")
        return cerebros

    de_dict = from_dict

    def salvar_estado(self, estado: Any, tenant_id: str,
                      cliente_id: str = "nyroh", **autorizacao: Any) -> Any:
        """Grava os cerebros no estado comum, frente cerebros.

        Entrada nao selada, definida sem sessao ou com fonte em
        texto livre, e rascunho local e nao persiste governando.
        """
        nao_seladas = [e.chave for e in self._historico
                       if not e.selada]
        if nao_seladas:
            raise PermissionError(
                "cerebro nao selado nao persiste: definir com "
                f"sessao do nucleo antes, chaves {nao_seladas}")
        return estado.salvar_cerebros(
            self, tenant_id, cliente_id, **autorizacao)

    @classmethod
    def carregar_estado(cls, estado: Any, tenant_id: str,
                        cliente_id: str = "nyroh",
                        registro_fonte: FonteRegistry | None = None,
                        **autorizacao: Any) -> "Cerebros | None":
        registro = estado.ler(tenant_id, cliente_id, "cerebros",
                              "cerebros", **autorizacao)
        if registro is None:
            return None
        return cls.from_dict(registro.dados,
                             registro_fonte=registro_fonte,
                             _carregado=True)
