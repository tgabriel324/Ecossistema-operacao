"""Camada 3, dinheiro: placar único, health, retenção e cobrança.

Itens 11 a 13 do roadmap Nyroh de 18 itens.

Regras deste módulo:
- Somente biblioteca padrão do Python, mais a fonte única do pacote.
- Dinheiro sempre em centavos inteiros, nunca em float.
- Percentuais em basis points (bps): 100 bps = 1%, 10000 bps = 100%.
- Preço de cobrança é amarrado à fonte única viva: a fonte oficial é
  resolvida a cada uso, nunca por retrato tirado na importação do módulo.
  O registro padrão é único e persistido no módulo: publicar a v2 em
  ``fonte_padrao()`` propaga para todo uso padrão seguinte, e o registro
  serializa e restaura sem rebaixar versão. Só entra o valor da oferta
  ou do downsell da fonte vigente (padrão oficial 100000 e 38000
  centavos), ou valor fora da fonte com exceção aprovada registrada,
  de uso único, com aprovador nomeado, motivo, data de aprovação não
  futura e validade. Nome de aprovador escrito numa exceção solta não
  aprova nada: a aprovação precisa nascer registrada, pela sessão do
  aprovador ou pelo registro de aprovações, e o uso único fica gravado
  nesse registro, então clone serializado da exceção não reusa.
  Volta 6, autoridade canônica: aprovador e ator de cobrança só nascem
  de sessão válida do banco canônico do núcleo. Se o núcleo expuser
  registro selado de conexão canônica, ele manda. Sem isso, o desenho
  de reserva é o caminho do banco canônico vindo da implantação, na
  variável NYROH_NUCLEO_CAMINHO, nunca de argumento de quem chama:
  banco em memória ou arquivo fabricado por quem chama não aprova
  preço nem age em cobrança. Quem controla a implantação controla
  esse caminho, essa é a fronteira de confiança declarada. Fonte
  fabricada não governa preço nem registrada em FonteRegistry local:
  registro_fonte aceito é só o canônico selado de fonte_padrao().
  Exceção de preço nomeia o cliente, sempre, e vale no máximo
  VALIDADE_MAXIMA_EXCECAO_DIAS dias. Pagamento, cancelamento, estorno
  e nota exigem ator de sessão validada, com auditoria. Placar
  atualizado guarda histórico auditável e reconcilia contra cobranças
  e extrato. Retenção anda por gatilho de pagamento e de suporte.
  Apelido de preço aninhado em qualquer nível do dict recusa. Taxa,
  imposto e reserva não são presumidos aqui, entram
  por configuração. A cobrança grava um retrato (snapshot) imutável do
  valor, da versão e do hash da fonte no momento da emissão. Mudança
  posterior de oferta não altera cobrança já emitida.
- Placar, retenção e cobrança serializam com to_dict() e restauram com
  from_dict(), em tipos simples prontos para JSON, com validação das
  chaves, dos tipos, do histórico e do hash da fonte na restauração.
- Placar é idempotente: uma linha por cliente, nicho, canal e período.
  Repetir o mesmo registro não dobra meta nem realizado.
- Nenhuma integração real com Pix, cartão, boleto, nota fiscal ou banco
  é feita aqui. Este módulo é a máquina de estados e a conta, pronta
  para receber o extrato e os pagamentos de quem integrar depois.
"""

from __future__ import annotations

import calendar
import hashlib
import os
import re
import secrets
import threading
import unicodedata
import uuid
from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from enum import Enum
from types import MappingProxyType

try:
    from .fonte_supervisor import (
        APELIDOS_FONTE,
        PRIORIDADES_SUPORTE,
        SLA_OBRIGATORIOS,
        FonteRegistry,
        FonteUnica,
    )
    from .fonte_supervisor import fonte_padrao as _fonte_padrao_nova
except ImportError:  # import direto do arquivo, fora do pacote
    from fonte_supervisor import (  # type: ignore[no-redef]
        APELIDOS_FONTE,
        PRIORIDADES_SUPORTE,
        SLA_OBRIGATORIOS,
        FonteRegistry,
        FonteUnica,
    )
    from fonte_supervisor import (  # type: ignore[no-redef]
        fonte_padrao as _fonte_padrao_nova,
    )

__all__ = [
    # Item 11, placar único
    "Periodo",
    "RegistroPlacar",
    "LinhaPlacar",
    "PlacarUnico",
    "EventoPlacar",
    "DivergenciaPlacar",
    "ResultadoReconciliacaoPlacar",
    "RegistroDuplicado",
    # Item 12, health e retenção
    "SubscoresHealth",
    "PesosHealth",
    "HealthResultado",
    "calcular_health",
    "EstadoRetencao",
    "TRANSICOES_RETENCAO",
    "TaxonomiaChurn",
    "TransicaoRetencao",
    "MaquinaRetencao",
    "GatilhoRetencao",
    "GATILHOS_RETENCAO",
    "contar_churn",
    "RegistroCoorte",
    "PontoCoorte",
    "analisar_coortes",
    # Item 13, cobrança
    "fonte_padrao",
    "registro_fonte_padrao",
    "publicar_fonte_padrao",
    "registro_fonte_padrao_para_dict",
    "restaurar_registro_fonte_padrao",
    "ExcecaoPrecoAprovada",
    "AprovadorPrecoValidado",
    "AtorCobrancaValidado",
    "abrir_banco_canonico",
    "VALIDADE_MAXIMA_EXCECAO_DIAS",
    "RegistroAprovacoesPreco",
    "SessaoAprovacaoPreco",
    "registro_aprovacoes_padrao",
    "registrar_aprovacao_preco",
    "restaurar_registro_aprovacoes_padrao",
    "PrecoNaoPermitido",
    "precos_permitidos",
    "OfertaVigente",
    "MetodoPagamento",
    "TaxaMetodo",
    "ConfigCobranca",
    "EstadoCobranca",
    "TRANSICOES_COBRANCA",
    "Pagamento",
    "HistoricoCobranca",
    "Provisoes",
    "Cobranca",
    "LancamentoExtrato",
    "Divergencia",
    "ResultadoReconciliacao",
    "reconciliar",
    "TransicaoInvalida",
    "PagamentoDuplicado",
]


class TransicaoInvalida(ValueError):
    """Transição de estado não permitida pela máquina de estados."""


class PagamentoDuplicado(ValueError):
    """Pagamento com identificador externo já registrado na cobrança."""


class RegistroDuplicado(ValueError):
    """Mesma linha do placar, ou mesmo registro_id, com conteúdo diferente.

    Repetição idêntica não levanta erro, é idempotência e devolve a linha
    já gravada. Conteúdo diferente na mesma identidade é conflito, e a
    correção entra por PlacarUnico.atualizar, nunca dobrando a linha.
    """


class PrecoNaoPermitido(ValueError):
    """Preço fora da fonte única e sem exceção aprovada explícita."""


def _bps_de(valor_centavos: int, bps: int) -> int:
    """Parte de um valor em centavos segundo basis points, com arredondamento."""
    if valor_centavos <= 0 or bps <= 0:
        return 0
    return (valor_centavos * bps + 5000) // 10000


def _exigir_texto(valor: str, campo: str) -> str:
    if not isinstance(valor, str) or not valor.strip():
        raise ValueError(f"{campo} é obrigatório e não pode ser vazio")
    return valor.strip()


def _exigir_nao_negativo(valor: int, campo: str) -> int:
    if not isinstance(valor, int) or isinstance(valor, bool) or valor < 0:
        raise ValueError(f"{campo} deve ser inteiro maior ou igual a zero, em centavos")
    return valor


def _exigir_data(valor: date, campo: str) -> date:
    if not isinstance(valor, date) or isinstance(valor, datetime):
        raise ValueError(f"{campo} deve ser uma data, sem hora")
    return valor


# Registro padrão único e persistido no módulo. A função de origem
# cria um registro novo a cada chamada, então quem publicava a v2 num
# registro descartável não propagava nada para o preço padrão. Aqui o
# registro padrão nasce uma vez, é sempre o mesmo objeto, e publicar
# nele muda todo uso padrão seguinte.
_REGISTRO_FONTE_PADRAO: FonteRegistry = _fonte_padrao_nova()
_TRAVA_FONTE_PADRAO = threading.Lock()


def fonte_padrao() -> FonteRegistry:
    """Registro padrão único da fonte oficial, sempre o mesmo objeto.

    Publicar versão nova aqui, por exemplo a v2, propaga na hora para
    ``precos_permitidos()``, ``OfertaVigente`` e ``Cobranca`` sem fonte
    explícita. Cobrança já emitida não muda, ela grava o retrato dela.
    """
    return _REGISTRO_FONTE_PADRAO


def registro_fonte_padrao() -> FonteRegistry:
    """Mesmo registro único de ``fonte_padrao()``, nome explícito."""
    return _REGISTRO_FONTE_PADRAO


def publicar_fonte_padrao(fonte: FonteUnica, *,
                          token_sessao: str | None = None,
                          nucleo_conn: object = None,
                          tenant_id: int | None = None) -> FonteUnica:
    """Publica no padrão que governa, só com sessão owner do núcleo."""
    with _TRAVA_FONTE_PADRAO:
        return _REGISTRO_FONTE_PADRAO.publicar(
            fonte, token_sessao=token_sessao,
            nucleo_conn=nucleo_conn, tenant_id=tenant_id)


def registro_fonte_padrao_para_dict() -> dict:
    """Serializa versões e assinaturas do registro padrão.

    Volta 8: a assinatura do owner de cada versão além do
    bootstrap viaja junto, para a restauração conferir a cadeia
    persistida antes de qualquer versão voltar a governar.
    """
    with _TRAVA_FONTE_PADRAO:
        versoes = []
        for versao in range(1, _REGISTRO_FONTE_PADRAO.atual().versao + 1):
            try:
                fonte = _REGISTRO_FONTE_PADRAO.obter(versao)
            except KeyError:
                continue
            versoes.append(_fonte_para_dict(fonte))
        return {"versoes": versoes,
                "assinaturas": _REGISTRO_FONTE_PADRAO.assinaturas()}


def restaurar_registro_fonte_padrao(
        dados: object, *, token_sessao: str | None = None,
        nucleo_conn: object = None,
        tenant_id: int | None = None) -> FonteRegistry:
    """Restaura o registro padrão persistido, sem rebaixar versão.

    Versão restaurada que ainda não existe entra e propaga, por
    exemplo a v2 gravada antes de reiniciar. Versão já existente com
    o mesmo hash é repetição idempotente. Mesma versão com outro
    conteúdo recusa, e restauração antiga nunca apaga versão mais
    nova já publicada no registro único.
    """
    mapa = _exigir_mapa_dict(
        dados, "registro da fonte padrão", ("versoes",),
        ("assinaturas", "atual"))
    fontes = [_fonte_de_dict(item) for item in _lista_dict(mapa, "versoes")]
    if not fontes:
        raise ValueError("registro da fonte padrão sem versão nenhuma")
    # Cadeia persistida confere assinatura antes de restaurar:
    # v2 forjada, sem assinatura do owner ou sem segredo do
    # servidor para conferir recusa aqui, mesmo com sessão owner
    # informada, porque restaurar não é publicar de novo.
    conferido = FonteRegistry.from_dict({
        "versoes": [fonte.to_dict() for fonte in fontes],
        "assinaturas": mapa.get("assinaturas") or {},
    })
    erros_cadeia = conferido._erros_cadeia()
    if erros_cadeia:
        raise ValueError(
            "registro da fonte padrão sem cadeia assinada válida: "
            + "; ".join(erros_cadeia))
    with _TRAVA_FONTE_PADRAO:
        for fonte in sorted(fontes, key=lambda f: f.versao):
            try:
                existente = _REGISTRO_FONTE_PADRAO.obter(fonte.versao)
            except KeyError:
                if fonte.versao < _REGISTRO_FONTE_PADRAO.atual().versao:
                    raise ValueError(
                        f"fonte v{fonte.versao} restaurada é buraco abaixo "
                        "da atual, histórico não se reescreve"
                    ) from None
                _REGISTRO_FONTE_PADRAO.publicar(
                    fonte, token_sessao=token_sessao,
                    nucleo_conn=nucleo_conn, tenant_id=tenant_id)
            else:
                if existente.hash() != fonte.hash():
                    raise ValueError(
                        f"fonte v{fonte.versao} restaurada diverge da "
                        "versão já publicada no registro padrão"
                    )
    return _REGISTRO_FONTE_PADRAO


def _fonte_oficial() -> FonteUnica:
    """Fonte oficial viva, resolvida a cada chamada.

    Nada de retrato na importação: se o registro padrão único publicar
    versão nova, a próxima leitura já enxerga a versão nova. Cobrança
    já emitida não muda, porque ela grava o próprio retrato imutável.
    """
    return _REGISTRO_FONTE_PADRAO.atual()


def _validar_fonte_interna(fonte: FonteUnica) -> None:
    if not isinstance(fonte, FonteUnica):
        raise ValueError("fonte deve ser FonteUnica")
    erros = fonte.validar_interna()
    if erros:
        raise ValueError("fonte única inválida: " + "; ".join(erros))


def _resolver_fonte(
    fonte: FonteUnica | None = None,
    registro_fonte: FonteRegistry | None = None,
    hash_esperado: str | None = None,
) -> FonteUnica:
    """Resolve a fonte que manda no preço, sem aceitar fonte fabricada.

    Padrão é a fonte oficial viva. Fonte igual à oficial, mesmo hash,
    passa sem registro. ``registro_fonte`` local, fabricado por quem
    chama, nunca governa preço, mesmo com a versão publicada nele:
    só o registro canônico selado, o mesmo objeto de
    ``fonte_padrao()``, entra. O ``hash_esperado`` é opcional e,
    quando informado, precisa bater com o hash da fonte resolvida.
    """
    if hash_esperado is not None:
        hash_esperado = _exigir_texto(hash_esperado, "hash_esperado").lower()
    if fonte is not None:
        _validar_fonte_interna(fonte)
    if registro_fonte is not None:
        if not isinstance(registro_fonte, FonteRegistry):
            raise ValueError("registro_fonte deve ser FonteRegistry")
        if registro_fonte is not _REGISTRO_FONTE_PADRAO:
            raise PrecoNaoPermitido(
                "registro_fonte local fabricado não governa preço, "
                "só o registro canônico selado de fonte_padrao() "
                "manda, publicar nele exige sessão owner do núcleo"
            )
        try:
            atual = registro_fonte.atual()
        except LookupError as erro:
            raise ValueError("registro_fonte vazio, sem fonte publicada") from erro
        if fonte is None:
            resolvida = atual
        else:
            try:
                registrada = registro_fonte.obter(fonte.versao)
            except KeyError as erro:
                raise PrecoNaoPermitido(
                    f"fonte v{fonte.versao} não está publicada no "
                    "registro canônico, fonte fabricada não manda "
                    "em preço"
                ) from erro
            if registrada.hash() != fonte.hash():
                raise PrecoNaoPermitido(
                    f"fonte v{fonte.versao} diverge da versão registrada, "
                    "mesma versão com outro conteúdo não entra"
                )
            if fonte.versao != atual.versao:
                raise PrecoNaoPermitido(
                    f"fonte v{fonte.versao} é versão registrada antiga, "
                    f"preço novo segue a atual v{atual.versao} do registro"
                )
            resolvida = fonte
    elif fonte is not None:
        oficial = _fonte_oficial()
        if fonte.hash() != oficial.hash():
            raise PrecoNaoPermitido(
                "fonte diferente da oficial não manda em preço, "
                "fonte fabricada solta ou em registro local recusa, "
                "preço novo só publicando no registro canônico "
                "com sessão owner do núcleo"
            )
        resolvida = fonte
    else:
        resolvida = _fonte_oficial()
    _validar_fonte_interna(resolvida)
    if hash_esperado is not None and resolvida.hash() != hash_esperado:
        raise PrecoNaoPermitido(
            "hash da fonte diverge do hash_esperado informado"
        )
    return resolvida


# Serialização: validação estrita de dict vindo de JSON ou de arquivo.
# Chave faltante, chave desconhecida e tipo errado recusam, sem chute.


def _normalizar_chave(chave: object) -> str:
    bruto = str(chave).strip()
    bruto = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", bruto)
    bruto = re.sub(r"(?<=[A-Z])(?=[A-Z][a-z])", "_", bruto)
    texto = unicodedata.normalize("NFKD", bruto.casefold())
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9.]+", "_", texto).strip("_.")


# Apelidos de preço do catálogo da fonte. Fora da chave canônica eles
# não são sinônimo aceito neste módulo, em nenhum nível do dict.
_APELIDOS_PRECO = {
    apelido: canonico
    for apelido, canonico in APELIDOS_FONTE.items()
    if canonico in ("oferta_centavos", "downsell_centavos")
}
_RAIZES_PRECO = frozenset({
    "preco", "precos", "price", "pricing", "oferta", "ofertas",
    "mensalidade", "mensalidades", "assinatura", "assinaturas",
    "ticket", "tickets", "investimento", "investimentos", "desconto",
    "promocional", "promocao", "fee", "subscription", "downsell",
})
_MODIFICADORES_PRECO = frozenset({
    "final", "total", "mensal", "cliente", "especial", "promocional",
    "desconto", "assinatura", "oferta", "plano", "servico",
    "cobrado", "cobrada", "contrato", "recorrente", "unico", "cheio",
    "liquido", "bruto", "centavos", "reais", "downsell", "preco",
    "valor", "pagamento", "cobranca",
})
# Chaves canônicas deste módulo, as únicas que podem parecer preço.
# Qualquer outra chave com raiz de preço, em qualquer profundidade,
# é apelido fora do catálogo e recusa nomeando o caminho.
_CAMPOS_CANONICOS = frozenset({
    "versao", "vigente_desde", "oferta_centavos", "downsell_centavos",
    "suporte_dias_semana", "suporte_inicio_hora", "suporte_fim_hora",
    "sla_minutos", "sla_suporte_minutos", "promessa_resultado",
    "fidelidade_meses", "versoes", "inicio", "fim", "cliente_id",
    "nicho", "canal", "periodo", "meta_centavos", "realizado_centavos",
    "gargalo", "decisao", "dono", "prazo", "registro_id", "registros",
    "chave", "gargalo_principal", "decisao_prioritaria",
    "prazo_mais_proximo", "resultado", "uso", "relacionamento",
    "pagamento", "suporte", "score", "faixa", "subscore_mais_fraco",
    "acao_recomendada", "tendencia", "delta", "de", "para", "motivo",
    "data", "motivo_churn", "gatilho", "estado_inicial", "estado",
    "historico", "entrada", "saida", "idade_meses", "retidos",
    "total", "valor_centavos", "aprovado_por", "data_aprovacao",
    "valida_ate", "aprovacao_id", "aprovador_tenant_id",
    "aprovador_usuario_id", "aprovador_papel",
    "usada_em_cobranca_id", "usada_em", "aprovacoes", "nome",
    "inicio_vigencia", "fim_vigencia", "ciclo_dias", "fonte",
    "hash_esperado", "excecao_aprovada", "bps", "fixo_centavos",
    "taxas", "aliquota_imposto_bps", "reserva_bps", "dias_para_regua",
    "dias_para_inadimplente", "emitir_nota_ao_quitar", "pix",
    "cartao", "boleto", "id_externo", "valor_bruto_centavos",
    "metodo", "taxa_centavos", "bruto_recebido_centavos",
    "taxas_centavos", "imposto_centavos", "reserva_centavos",
    "disponivel_centavos", "cobranca_id", "oferta_nome",
    "data_emissao", "vencimento", "metodo_preferido", "config",
    "fonte_versao", "fonte_hash", "preco_origem", "emitida_em",
    "pagamentos", "nota_status", "nota_numero", "campo", "esperado",
    "encontrado", "conciliados", "divergencias",
    "faltantes_no_extrato", "desconhecidos_no_extrato",
    "primeira_resposta", "resolucao", "critica", "alta", "normal",
    "baixa", "seq", "tipo", "chave_natural", "anterior", "novo",
    "ator", "registrado_em", "auditoria", "acao", "detalhe",
    # Assinatura da fonte, volta 8: chave canonica da cadeia
    # assinada, nao apelido de preco da assinatura comercial.
    "assinaturas", "assinatura", "algoritmo", "hash_fonte",
    "hash_anterior", "credencial_hash", "tenant_id", "usuario_id",
    "email", "atual",
    *SLA_OBRIGATORIOS, *PRIORIDADES_SUPORTE,
})


def _canonico_de_apelido_preco(chave: object) -> str | None:
    """Campo canônico de preço que a chave apelida, ou None."""
    if isinstance(chave, str) and chave in _CAMPOS_CANONICOS:
        return None
    normalizada = _normalizar_chave(chave)
    if normalizada in _APELIDOS_PRECO:
        return _APELIDOS_PRECO[normalizada]
    tokens = [t for t in re.split(r"[_.]", normalizada) if t]
    conjunto = set(tokens)
    if "downsell" in conjunto:
        return "downsell_centavos"
    if conjunto & _RAIZES_PRECO:
        return "oferta_centavos"
    if conjunto & {"valor", "valores", "custo", "custos", "amount",
                   "charge"} and (
            len(tokens) == 1 or conjunto & _MODIFICADORES_PRECO):
        return "oferta_centavos"
    return None


def _recusar_apelido_preco_recursivo(valor: object, nome: str,
                                     caminho: str = "") -> None:
    """Apelido de preço aninhado recusa, em mapa ou lista, fundo que for."""
    if isinstance(valor, Mapping):
        for chave, item in valor.items():
            aqui = f"{caminho}.{chave}" if caminho else str(chave)
            canonico = _canonico_de_apelido_preco(chave)
            if canonico is not None:
                raise ValueError(
                    f"{nome} com apelido de preço fora do catálogo "
                    f"em {aqui!r}: {chave!r} é apelido de "
                    f"{canonico!r}, só a chave canônica entra e "
                    "apelido de preço nunca vira campo livre, "
                    "em nenhum nível do dict"
                )
            _recusar_apelido_preco_recursivo(item, nome, aqui)
    elif isinstance(valor, (list, tuple)):
        for indice, item in enumerate(valor):
            _recusar_apelido_preco_recursivo(
                item, nome, f"{caminho}[{indice}]")


def _exigir_mapa_dict(
    dados: object,
    nome: str,
    obrigatorias: tuple[str, ...],
    opcionais: tuple[str, ...] = (),
) -> dict:
    if not isinstance(dados, Mapping):
        raise ValueError(f"{nome} deve vir como dict")
    _recusar_apelido_preco_recursivo(dados, nome)
    chaves = set(dados)
    nao_texto = [c for c in chaves if not isinstance(c, str)]
    if nao_texto:
        raise ValueError(
            f"{nome} com chave não textual: "
            f"{sorted(repr(c) for c in nao_texto)}"
        )
    faltantes = [c for c in obrigatorias if c not in chaves]
    if faltantes:
        raise ValueError(f"{nome} sem campo obrigatório: {faltantes}")
    desconhecidas = sorted(chaves - set(obrigatorias) - set(opcionais))
    if desconhecidas:
        raise ValueError(f"{nome} com campo desconhecido: {desconhecidas}")
    return dict(dados)


def _texto_dict(dados: Mapping, campo: str) -> str:
    return _exigir_texto(dados[campo], campo)


def _texto_ou_none_dict(dados: Mapping, campo: str) -> str | None:
    valor = dados.get(campo)
    if valor is None:
        return None
    return _exigir_texto(valor, campo)


def _int_ou_none_dict(dados: Mapping, campo: str) -> int | None:
    if dados.get(campo) is None:
        return None
    return _int_dict(dados, campo)


def _int_dict(dados: Mapping, campo: str) -> int:
    valor = dados[campo]
    if not isinstance(valor, int) or isinstance(valor, bool):
        raise ValueError(f"{campo} deve ser inteiro")
    return valor


def _bool_dict(dados: Mapping, campo: str) -> bool:
    valor = dados[campo]
    if not isinstance(valor, bool):
        raise ValueError(f"{campo} deve ser verdadeiro ou falso")
    return valor


def _data_dict(dados: Mapping, campo: str) -> date:
    valor = dados[campo]
    if not isinstance(valor, str) or not re.fullmatch(
        r"\d{4}-\d{2}-\d{2}", valor
    ):
        raise ValueError(
            f"{campo} deve ser data ISO canônica AAAA-MM-DD, veio {valor!r}"
        )
    try:
        return date.fromisoformat(valor)
    except ValueError as erro:
        raise ValueError(f"{campo} não é data ISO válida: {valor!r}") from erro


def _data_ou_none_dict(dados: Mapping, campo: str) -> date | None:
    if dados.get(campo) is None:
        return None
    return _data_dict(dados, campo)


def _lista_dict(dados: Mapping, campo: str) -> list:
    valor = dados[campo]
    if not isinstance(valor, list):
        raise ValueError(f"{campo} deve ser lista")
    return valor


def _enum_dict(dados: Mapping, campo: str, tipo: type[Enum]) -> Enum:
    valor = dados[campo]
    try:
        return tipo(valor)
    except (ValueError, TypeError) as erro:
        raise ValueError(f"{campo} inválido: {valor!r}") from erro


_CAMPOS_FONTE = (
    "versao", "vigente_desde", "oferta_centavos", "downsell_centavos",
    "suporte_dias_semana", "suporte_inicio_hora", "suporte_fim_hora",
    "sla_minutos", "sla_suporte_minutos", "promessa_resultado",
    "fidelidade_meses",
)


def _fonte_para_dict(fonte: FonteUnica) -> dict:
    canonico = fonte.canonico()
    canonico["sla_minutos"] = dict(canonico["sla_minutos"])
    canonico["sla_suporte_minutos"] = {
        prioridade: dict(faixa)
        for prioridade, faixa in canonico["sla_suporte_minutos"].items()
    }
    canonico["suporte_dias_semana"] = list(canonico["suporte_dias_semana"])
    return canonico


def _fonte_de_dict(dados: object) -> FonteUnica:
    mapa = _exigir_mapa_dict(dados, "fonte", _CAMPOS_FONTE)
    dias = mapa["suporte_dias_semana"]
    if not isinstance(dias, list):
        raise ValueError("suporte_dias_semana deve ser lista")
    for campo in ("sla_minutos", "sla_suporte_minutos"):
        if not isinstance(mapa[campo], Mapping):
            raise ValueError(f"{campo} deve ser dict")
    _exigir_mapa_dict(mapa["sla_minutos"], "sla_minutos da fonte",
                      tuple(SLA_OBRIGATORIOS))
    sla_suporte = _exigir_mapa_dict(
        mapa["sla_suporte_minutos"], "sla_suporte_minutos da fonte",
        tuple(PRIORIDADES_SUPORTE),
    )
    for prioridade, faixa in sla_suporte.items():
        _exigir_mapa_dict(
            faixa, f"sla_suporte_minutos.{prioridade}",
            ("primeira_resposta", "resolucao"),
        )
    fonte = FonteUnica(
        versao=_int_dict(mapa, "versao"),
        vigente_desde=_texto_dict(mapa, "vigente_desde"),
        oferta_centavos=_int_dict(mapa, "oferta_centavos"),
        downsell_centavos=_int_dict(mapa, "downsell_centavos"),
        suporte_dias_semana=tuple(dias),
        suporte_inicio_hora=_int_dict(mapa, "suporte_inicio_hora"),
        suporte_fim_hora=_int_dict(mapa, "suporte_fim_hora"),
        sla_minutos=dict(mapa["sla_minutos"]),
        sla_suporte_minutos={
            prioridade: dict(faixa) if isinstance(faixa, Mapping) else faixa
            for prioridade, faixa in mapa["sla_suporte_minutos"].items()
        },
        promessa_resultado=_bool_dict(mapa, "promessa_resultado"),
        fidelidade_meses=_int_dict(mapa, "fidelidade_meses"),
    )
    _validar_fonte_interna(fonte)
    return fonte


# ---------------------------------------------------------------------------
# Item 11. Placar único de dinheiro
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Periodo:
    """Intervalo fechado de datas do placar, por exemplo um mês."""

    inicio: date
    fim: date

    def __post_init__(self) -> None:
        if self.fim < self.inicio:
            raise ValueError("fim do período não pode ser antes do início")

    @classmethod
    def mes(cls, ano: int, mes: int) -> "Periodo":
        ultimo_dia = calendar.monthrange(ano, mes)[1]
        return cls(inicio=date(ano, mes, 1), fim=date(ano, mes, ultimo_dia))

    def contem(self, dia: date) -> bool:
        return self.inicio <= dia <= self.fim

    def sobrepoe(self, outro: "Periodo") -> bool:
        return self.inicio <= outro.fim and outro.inicio <= self.fim

    @property
    def chave(self) -> str:
        return f"{self.inicio.isoformat()}/{self.fim.isoformat()}"

    def to_dict(self) -> dict:
        return {"inicio": self.inicio.isoformat(), "fim": self.fim.isoformat()}

    como_dict = to_dict

    @classmethod
    def from_dict(cls, dados: object) -> "Periodo":
        mapa = _exigir_mapa_dict(dados, "periodo", ("inicio", "fim"))
        return cls(inicio=_data_dict(mapa, "inicio"), fim=_data_dict(mapa, "fim"))

    de_dict = from_dict


@dataclass(frozen=True)
class RegistroPlacar:
    """Uma linha de origem do placar único.

    Todo registro carrega meta, realizado, gargalo, decisão, dono e prazo.
    Sem esses seis campos a linha não entra no placar, porque número sem
    dono e sem decisão não move dinheiro.

    A identidade da linha é cliente, nicho, canal e período, a chave
    natural do placar. ``registro_id`` é a chave de idempotência de quem
    alimenta, por exemplo o id do evento ou do webhook que gerou a linha.
    """

    cliente_id: str
    nicho: str
    canal: str
    periodo: Periodo
    meta_centavos: int
    realizado_centavos: int
    gargalo: str
    decisao: str
    dono: str
    prazo: date
    registro_id: str | None = None

    def __post_init__(self) -> None:
        for campo in ("cliente_id", "nicho", "canal", "gargalo", "decisao", "dono"):
            object.__setattr__(
                self, campo, _exigir_texto(getattr(self, campo), campo)
            )
        if not isinstance(self.periodo, Periodo):
            raise ValueError("periodo deve ser Periodo")
        _exigir_data(self.prazo, "prazo")
        _exigir_nao_negativo(self.meta_centavos, "meta_centavos")
        _exigir_nao_negativo(self.realizado_centavos, "realizado_centavos")
        if self.registro_id is not None:
            object.__setattr__(
                self, "registro_id", _exigir_texto(self.registro_id, "registro_id")
            )

    def to_dict(self) -> dict:
        return {
            "cliente_id": self.cliente_id,
            "nicho": self.nicho,
            "canal": self.canal,
            "periodo": self.periodo.to_dict(),
            "meta_centavos": self.meta_centavos,
            "realizado_centavos": self.realizado_centavos,
            "gargalo": self.gargalo,
            "decisao": self.decisao,
            "dono": self.dono,
            "prazo": self.prazo.isoformat(),
            "registro_id": self.registro_id,
        }

    como_dict = to_dict

    @classmethod
    def from_dict(cls, dados: object) -> "RegistroPlacar":
        mapa = _exigir_mapa_dict(
            dados, "registro do placar",
            ("cliente_id", "nicho", "canal", "periodo", "meta_centavos",
             "realizado_centavos", "gargalo", "decisao", "dono", "prazo"),
            ("registro_id",),
        )
        return cls(
            cliente_id=_texto_dict(mapa, "cliente_id"),
            nicho=_texto_dict(mapa, "nicho"),
            canal=_texto_dict(mapa, "canal"),
            periodo=Periodo.from_dict(mapa["periodo"]),
            meta_centavos=_int_dict(mapa, "meta_centavos"),
            realizado_centavos=_int_dict(mapa, "realizado_centavos"),
            gargalo=_texto_dict(mapa, "gargalo"),
            decisao=_texto_dict(mapa, "decisao"),
            dono=_texto_dict(mapa, "dono"),
            prazo=_data_dict(mapa, "prazo"),
            registro_id=_texto_ou_none_dict(mapa, "registro_id"),
        )

    de_dict = from_dict

    @property
    def chave_natural(self) -> tuple[str, str, str, str]:
        """Identidade única da linha: cliente, nicho, canal e período."""
        return (self.cliente_id, self.nicho, self.canal, self.periodo.chave)

    @property
    def chave_idempotencia(self) -> str:
        if self.registro_id is not None:
            return f"id:{self.registro_id}"
        return "natural:" + "|".join(self.chave_natural)

    @property
    def falta_centavos(self) -> int:
        return max(self.meta_centavos - self.realizado_centavos, 0)

    @property
    def abaixo_da_meta(self) -> bool:
        return self.realizado_centavos < self.meta_centavos


@dataclass(frozen=True)
class LinhaPlacar:
    """Linha agregada do placar, por cliente, nicho, canal, período ou total."""

    chave: str
    meta_centavos: int
    realizado_centavos: int
    registros: int
    gargalo_principal: str
    decisao_prioritaria: str
    dono: str
    prazo_mais_proximo: date | None

    def to_dict(self) -> dict:
        return {
            "chave": self.chave,
            "meta_centavos": self.meta_centavos,
            "realizado_centavos": self.realizado_centavos,
            "registros": self.registros,
            "gargalo_principal": self.gargalo_principal,
            "decisao_prioritaria": self.decisao_prioritaria,
            "dono": self.dono,
            "prazo_mais_proximo": (
                self.prazo_mais_proximo.isoformat()
                if self.prazo_mais_proximo else None
            ),
        }

    como_dict = to_dict

    @classmethod
    def from_dict(cls, dados: object) -> "LinhaPlacar":
        mapa = _exigir_mapa_dict(
            dados, "linha do placar",
            ("chave", "meta_centavos", "realizado_centavos", "registros",
             "gargalo_principal", "decisao_prioritaria", "dono",
             "prazo_mais_proximo"),
        )
        return cls(
            chave=_texto_dict(mapa, "chave"),
            meta_centavos=_int_dict(mapa, "meta_centavos"),
            realizado_centavos=_int_dict(mapa, "realizado_centavos"),
            registros=_int_dict(mapa, "registros"),
            gargalo_principal=_texto_dict(mapa, "gargalo_principal"),
            decisao_prioritaria=_texto_dict(mapa, "decisao_prioritaria"),
            dono=mapa["dono"] if isinstance(mapa["dono"], str) else _texto_dict(mapa, "dono"),
            prazo_mais_proximo=_data_ou_none_dict(mapa, "prazo_mais_proximo"),
        )

    de_dict = from_dict

    @property
    def falta_centavos(self) -> int:
        return max(self.meta_centavos - self.realizado_centavos, 0)

    @property
    def excedente_centavos(self) -> int:
        return max(self.realizado_centavos - self.meta_centavos, 0)

    @property
    def atingimento_bps(self) -> int | None:
        """Atingimento em bps, ou None quando a meta é zero."""
        if self.meta_centavos == 0:
            return None
        return (self.realizado_centavos * 10000) // self.meta_centavos

    @property
    def status(self) -> str:
        bps = self.atingimento_bps
        if bps is None:
            return "sem_meta"
        if bps >= 10000:
            return "meta_atingida"
        if bps >= 8000:
            return "atencao"
        return "critico"


_DIMENSOES = ("cliente", "nicho", "canal", "periodo")


@dataclass(frozen=True)
class EventoPlacar:
    """Auditoria de uma entrada ou atualização do placar.

    Guarda anterior e novo inteiros, ator, motivo e data. Atualizar
    sem ator e motivo nomeados recusa: número de placar não muda
    sem rastro de quem mudou e por quê.
    """

    seq: int
    tipo: str
    chave_natural: tuple[str, str, str, str]
    anterior: RegistroPlacar | None
    novo: RegistroPlacar
    ator: str | None
    motivo: str | None
    registrado_em: date

    def __post_init__(self) -> None:
        if not isinstance(self.seq, int) or isinstance(self.seq, bool) \
                or self.seq <= 0:
            raise ValueError("seq do evento do placar deve ser positivo")
        if self.tipo not in ("adicionado", "atualizado"):
            raise ValueError(f"tipo de evento do placar inválido: {self.tipo!r}")
        if self.tipo == "adicionado" and self.anterior is not None:
            raise ValueError("evento adicionado não tem anterior")
        if self.tipo == "atualizado":
            if self.anterior is None:
                raise ValueError("evento atualizado exige anterior")
            _exigir_texto(self.ator, "ator da atualização do placar")
            _exigir_texto(self.motivo, "motivo da atualização do placar")
        if tuple(self.chave_natural) != self.novo.chave_natural:
            raise ValueError("chave_natural do evento diverge do registro novo")
        if self.anterior is not None and \
                self.anterior.chave_natural != self.novo.chave_natural:
            raise ValueError("anterior e novo do placar em chaves diferentes")
        _exigir_data(self.registrado_em, "registrado_em do evento do placar")

    def to_dict(self) -> dict:
        return {
            "seq": self.seq,
            "tipo": self.tipo,
            "chave_natural": list(self.chave_natural),
            "anterior": self.anterior.to_dict() if self.anterior else None,
            "novo": self.novo.to_dict(),
            "ator": self.ator,
            "motivo": self.motivo,
            "registrado_em": self.registrado_em.isoformat(),
        }

    como_dict = to_dict

    @classmethod
    def from_dict(cls, dados: object) -> "EventoPlacar":
        mapa = _exigir_mapa_dict(
            dados, "evento do placar",
            ("seq", "tipo", "chave_natural", "anterior", "novo", "ator",
             "motivo", "registrado_em"),
        )
        chave = _lista_dict(mapa, "chave_natural")
        if len(chave) != 4 or any(not isinstance(c, str) for c in chave):
            raise ValueError("chave_natural do evento deve ter 4 textos")
        return cls(
            seq=_int_dict(mapa, "seq"),
            tipo=_texto_dict(mapa, "tipo"),
            chave_natural=tuple(chave),
            anterior=(RegistroPlacar.from_dict(mapa["anterior"])
                      if mapa["anterior"] is not None else None),
            novo=RegistroPlacar.from_dict(mapa["novo"]),
            ator=_texto_ou_none_dict(mapa, "ator"),
            motivo=_texto_ou_none_dict(mapa, "motivo"),
            registrado_em=_data_dict(mapa, "registrado_em"),
        )

    de_dict = from_dict


@dataclass(frozen=True)
class DivergenciaPlacar:
    """Realizado do placar divergindo das cobranças do cliente/período."""

    cliente_id: str
    periodo: str
    esperado_centavos: int
    encontrado_centavos: int

    def __post_init__(self) -> None:
        _exigir_texto(self.cliente_id, "cliente_id")
        _exigir_texto(self.periodo, "periodo")
        _exigir_nao_negativo(self.esperado_centavos, "esperado_centavos")
        _exigir_nao_negativo(self.encontrado_centavos, "encontrado_centavos")
        if self.esperado_centavos == self.encontrado_centavos:
            raise ValueError("divergência do placar com valores iguais")

    def to_dict(self) -> dict:
        return {
            "cliente_id": self.cliente_id,
            "periodo": self.periodo,
            "esperado_centavos": self.esperado_centavos,
            "encontrado_centavos": self.encontrado_centavos,
        }

    como_dict = to_dict


@dataclass(frozen=True)
class ResultadoReconciliacaoPlacar:
    """Placar contra cobranças e, quando dado, contra o extrato.

    Esperado é a soma dos pagamentos das cobranças do cliente com
    data dentro do período da linha, estornada fora. Encontrado é o
    realizado somado das linhas daquele cliente e período.
    """

    divergencias: tuple[DivergenciaPlacar, ...]
    clientes_sem_placar: tuple[str, ...]
    total_placar_centavos: int
    total_cobrancas_centavos: int
    total_extrato_centavos: int | None = None
    resultado_extrato: object = None

    @property
    def fechou(self) -> bool:
        if self.divergencias or self.clientes_sem_placar:
            return False
        if self.resultado_extrato is not None and \
                not self.resultado_extrato.fechou:
            return False
        return True

    def to_dict(self) -> dict:
        return {
            "divergencias": [d.to_dict() for d in self.divergencias],
            "clientes_sem_placar": list(self.clientes_sem_placar),
            "total_placar_centavos": self.total_placar_centavos,
            "total_cobrancas_centavos": self.total_cobrancas_centavos,
            "total_extrato_centavos": self.total_extrato_centavos,
            "resultado_extrato": (
                self.resultado_extrato.to_dict()
                if self.resultado_extrato is not None else None
            ),
            "fechou": self.fechou,
        }

    como_dict = to_dict


class PlacarUnico:
    """Placar único de dinheiro, uma fonte só para cliente, nicho e canal.

    Idempotência: uma linha por chave natural (cliente, nicho, canal,
    período) e um uso por registro_id. Adicionar de novo o mesmo registro,
    retry ou webhook repetido, devolve a linha já gravada sem dobrar meta
    nem realizado. Mesma identidade com conteúdo diferente levanta
    RegistroDuplicado e não altera o placar. Para corrigir ou atualizar
    uma linha existente, o caminho explícito é atualizar().
    """

    def __init__(self) -> None:
        self._registros: list[RegistroPlacar] = []
        self._historico: list[EventoPlacar] = []

    @property
    def historico(self) -> tuple[EventoPlacar, ...]:
        """Auditoria completa, entradas e atualizações, em ordem."""
        return tuple(self._historico)

    def auditoria(self) -> list[dict]:
        return [e.to_dict() for e in self._historico]

    def _registrar_evento(self, tipo, anterior, novo, ator, motivo,
                          data) -> None:
        self._historico.append(EventoPlacar(
            seq=len(self._historico) + 1,
            tipo=tipo,
            chave_natural=novo.chave_natural,
            anterior=anterior,
            novo=novo,
            ator=ator.strip() if isinstance(ator, str) else ator,
            motivo=motivo.strip() if isinstance(motivo, str) else motivo,
            registrado_em=data or date.today(),
        ))

    def _por_chave_natural(
        self, registro: RegistroPlacar
    ) -> RegistroPlacar | None:
        for existente in self._registros:
            if existente.chave_natural == registro.chave_natural:
                return existente
        return None

    def _por_registro_id(
        self, registro: RegistroPlacar
    ) -> RegistroPlacar | None:
        if registro.registro_id is None:
            return None
        for existente in self._registros:
            if existente.registro_id == registro.registro_id:
                return existente
        return None

    @staticmethod
    def _mesmo_conteudo(a: RegistroPlacar, b: RegistroPlacar) -> bool:
        # Identidade de conteúdo ignora registro_id: a mesma linha vinda
        # de outro evento continua sendo a mesma linha do placar.
        campos = (
            "cliente_id", "nicho", "canal", "periodo", "meta_centavos",
            "realizado_centavos", "gargalo", "decisao", "dono", "prazo",
        )
        return all(getattr(a, campo) == getattr(b, campo) for campo in campos)

    def adicionar(self, registro: RegistroPlacar, *,
                  ator: str | None = None, motivo: str | None = None,
                  data: date | None = None) -> RegistroPlacar:
        por_id = self._por_registro_id(registro)
        if por_id is not None:
            if self._mesmo_conteudo(por_id, registro):
                return por_id
            raise RegistroDuplicado(
                f"registro_id {registro.registro_id!r} já usado com outro "
                "conteúdo, correção entra por atualizar()"
            )
        por_natural = self._por_chave_natural(registro)
        if por_natural is not None:
            if self._mesmo_conteudo(por_natural, registro):
                return por_natural
            raise RegistroDuplicado(
                "linha já existe para cliente, nicho, canal e período "
                f"{registro.chave_natural}, com conteúdo diferente, "
                "correção entra por atualizar()"
            )
        self._registros.append(registro)
        self._registrar_evento("adicionado", None, registro, ator,
                               motivo, data)
        return registro

    def atualizar(self, registro: RegistroPlacar, *,
                  ator: str | None = None, motivo: str | None = None,
                  data: date | None = None) -> RegistroPlacar:
        """Substitui a linha da mesma chave natural, ou insere se nova.

        Atualização de linha existente exige ator e motivo nomeados e
        grava evento de auditoria com anterior e novo inteiros.
        Repetição idêntica é idempotente e não gera evento. Reusar
        registro_id de outra linha é conflito e levanta
        RegistroDuplicado sem alterar o placar nem o histórico.
        """
        por_id = self._por_registro_id(registro)
        por_natural = self._por_chave_natural(registro)
        if por_id is not None and por_id is not por_natural:
            raise RegistroDuplicado(
                f"registro_id {registro.registro_id!r} pertence a outra "
                "linha do placar"
            )
        if por_natural is None:
            self._registros.append(registro)
            self._registrar_evento("adicionado", None, registro, ator,
                                   motivo, data)
            return registro
        if self._mesmo_conteudo(por_natural, registro):
            return por_natural
        _exigir_texto(ator, "ator da atualização do placar")
        _exigir_texto(motivo, "motivo da atualização do placar")
        if data is not None:
            _exigir_data(data, "data da atualização do placar")
        self._registros[self._registros.index(por_natural)] = registro
        self._registrar_evento("atualizado", por_natural, registro,
                               ator, motivo, data)
        return registro

    @property
    def registros(self) -> tuple[RegistroPlacar, ...]:
        return tuple(self._registros)

    def filtrar(
        self,
        cliente_id: str | None = None,
        nicho: str | None = None,
        canal: str | None = None,
        periodo: Periodo | None = None,
    ) -> list[RegistroPlacar]:
        """Filtra registros. Período casa por sobreposição de datas."""
        resultado = []
        for r in self._registros:
            if cliente_id is not None and r.cliente_id != cliente_id:
                continue
            if nicho is not None and r.nicho != nicho:
                continue
            if canal is not None and r.canal != canal:
                continue
            if periodo is not None and not r.periodo.sobrepoe(periodo):
                continue
            resultado.append(r)
        return resultado

    @staticmethod
    def _agregar(chave: str, registros: list[RegistroPlacar]) -> LinhaPlacar:
        abaixo = [r for r in registros if r.abaixo_da_meta]
        if abaixo:
            # O gargalo principal é o da linha que mais falta para a meta,
            # e a decisão, o dono e o prazo vêm dessa mesma linha.
            pior = max(abaixo, key=lambda r: r.falta_centavos)
            gargalo, decisao, dono = pior.gargalo, pior.decisao, pior.dono
            prazo = min(r.prazo for r in abaixo)
        elif registros:
            gargalo, decisao = "nenhum", "manter e escalar o que funcionou"
            dono = registros[0].dono
            prazo = min(r.prazo for r in registros)
        else:
            gargalo, decisao, dono, prazo = "sem registros", "alimentar o placar", "", None
        return LinhaPlacar(
            chave=chave,
            meta_centavos=sum(r.meta_centavos for r in registros),
            realizado_centavos=sum(r.realizado_centavos for r in registros),
            registros=len(registros),
            gargalo_principal=gargalo,
            decisao_prioritaria=decisao,
            dono=dono,
            prazo_mais_proximo=prazo,
        )

    def resumo(self, **filtros) -> LinhaPlacar:
        """Total do placar, respeitando os mesmos filtros de filtrar()."""
        return self._agregar("total", self.filtrar(**filtros))

    def agrupar_por(self, dimensao: str, **filtros) -> list[LinhaPlacar]:
        """Agrupa por cliente, nicho, canal ou período, pior atingimento primeiro."""
        if dimensao not in _DIMENSOES:
            raise ValueError(f"dimensão inválida: {dimensao!r}, use uma de {_DIMENSOES}")
        grupos: dict[str, list[RegistroPlacar]] = {}
        for r in self.filtrar(**filtros):
            if dimensao == "cliente":
                chave = r.cliente_id
            elif dimensao == "nicho":
                chave = r.nicho
            elif dimensao == "canal":
                chave = r.canal
            else:
                chave = r.periodo.chave
            grupos.setdefault(chave, []).append(r)
        linhas = [self._agregar(chave, regs) for chave, regs in grupos.items()]
        linhas.sort(key=lambda l: (l.atingimento_bps is None, l.atingimento_bps or 0, l.chave))
        return linhas

    def reconciliar_com_cobrancas(
        self, cobrancas, extrato=None,
    ) -> ResultadoReconciliacaoPlacar:
        """Realizado do placar contra pagamentos das cobranças/extrato.

        Por cliente e período: esperado é pagamento de cobrança do
        cliente com data no período, cobrança estornada fora, e
        encontrado é o realizado somado das linhas. Cliente com
        cobrança paga e sem linha no placar aparece nomeado. Com
        ``extrato``, a reconciliação cobrança contra extrato entra
        junto e ``fechou`` exige as duas fechadas.
        """
        esperado: dict[tuple[str, str], int] = {}
        periodos: dict[str, Periodo] = {}
        for r in self._registros:
            periodos[r.periodo.chave] = r.periodo
        total_cobrancas = 0
        clientes_cobranca: set[str] = set()
        for cobranca in cobrancas:
            if cobranca.estado.value == "estornada":
                continue
            for pagamento in cobranca.pagamentos:
                total_cobrancas += pagamento.valor_bruto_centavos
                clientes_cobranca.add(cobranca.cliente_id)
                for chave_periodo, periodo in periodos.items():
                    if periodo.contem(pagamento.data):
                        chave = (cobranca.cliente_id, chave_periodo)
                        esperado[chave] = esperado.get(chave, 0) + \
                            pagamento.valor_bruto_centavos
        encontrado: dict[tuple[str, str], int] = {}
        for r in self._registros:
            chave = (r.cliente_id, r.periodo.chave)
            encontrado[chave] = encontrado.get(chave, 0) + \
                r.realizado_centavos
        divergencias = []
        for chave in sorted(set(esperado) | set(encontrado)):
            esp = esperado.get(chave, 0)
            enc = encontrado.get(chave, 0)
            if esp != enc:
                divergencias.append(DivergenciaPlacar(
                    cliente_id=chave[0], periodo=chave[1],
                    esperado_centavos=esp, encontrado_centavos=enc))
        clientes_placar = {r.cliente_id for r in self._registros}
        resultado_extrato = None
        total_extrato = None
        if extrato is not None:
            resultado_extrato = reconciliar(list(cobrancas), list(extrato))
            total_extrato = sum(
                linha.valor_centavos for linha in extrato)
        return ResultadoReconciliacaoPlacar(
            divergencias=tuple(divergencias),
            clientes_sem_placar=tuple(sorted(
                clientes_cobranca - clientes_placar)),
            total_placar_centavos=sum(encontrado.values()),
            total_cobrancas_centavos=total_cobrancas,
            total_extrato_centavos=total_extrato,
            resultado_extrato=resultado_extrato,
        )

    reconciliar = reconciliar_com_cobrancas

    def to_dict(self) -> dict:
        return {
            "registros": [r.to_dict() for r in self._registros],
            "historico": [e.to_dict() for e in self._historico],
        }

    como_dict = to_dict

    @classmethod
    def from_dict(cls, dados: object) -> "PlacarUnico":
        """Restaura o placar relendo cada registro por adicionar().

        Idempotência e conflito valem na restauração igual ao uso vivo:
        linha repetida idêntica não dobra, conteúdo diferente na mesma
        identidade levanta RegistroDuplicado.
        """
        mapa = _exigir_mapa_dict(dados, "placar", ("registros",),
                                 ("historico",))
        placar = cls()
        for item in _lista_dict(mapa, "registros"):
            placar.adicionar(RegistroPlacar.from_dict(item))
        if "historico" in mapa:
            eventos = [EventoPlacar.from_dict(item)
                       for item in _lista_dict(mapa, "historico")]
            if [e.seq for e in eventos] != list(
                    range(1, len(eventos) + 1)):
                raise ValueError(
                    "histórico do placar com seq fora de ordem")
            ultimo: dict[tuple, RegistroPlacar] = {}
            for evento in eventos:
                anterior_gravado = ultimo.get(evento.chave_natural)
                if evento.tipo == "atualizado" and (
                        anterior_gravado is None
                        or not cls._mesmo_conteudo(
                            anterior_gravado, evento.anterior)):
                    raise ValueError(
                        "histórico do placar quebrado: anterior não "
                        "fecha com o evento anterior da mesma linha")
                ultimo[evento.chave_natural] = evento.novo
            for registro in placar.registros:
                gravado = ultimo.get(registro.chave_natural)
                if gravado is not None and not cls._mesmo_conteudo(
                        gravado, registro):
                    raise ValueError(
                        "histórico do placar diverge do registro "
                        "atual da mesma linha")
            placar._historico = eventos
        return placar

    de_dict = from_dict

    def alertas(self, hoje: date) -> list[RegistroPlacar]:
        """Linhas abaixo da meta com prazo vencido, prazo mais antigo primeiro."""
        vencidos = [r for r in self._registros if r.abaixo_da_meta and r.prazo < hoje]
        return sorted(vencidos, key=lambda r: r.prazo)


# ---------------------------------------------------------------------------
# Item 12. Health com subscores, retenção, taxonomia de churn e coorte
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class SubscoresHealth:
    """Subscores de saúde do cliente, cada um de 0 a 100."""

    resultado: int
    uso: int
    relacionamento: int
    pagamento: int
    suporte: int

    def __post_init__(self) -> None:
        for campo in ("resultado", "uso", "relacionamento", "pagamento", "suporte"):
            valor = getattr(self, campo)
            if not isinstance(valor, int) or isinstance(valor, bool) or not 0 <= valor <= 100:
                raise ValueError(f"subscore {campo} deve ser inteiro de 0 a 100")

    def como_dict(self) -> dict[str, int]:
        return {
            "resultado": self.resultado,
            "uso": self.uso,
            "relacionamento": self.relacionamento,
            "pagamento": self.pagamento,
            "suporte": self.suporte,
        }

    to_dict = como_dict

    @classmethod
    def from_dict(cls, dados: object) -> "SubscoresHealth":
        mapa = _exigir_mapa_dict(
            dados, "subscores de health",
            ("resultado", "uso", "relacionamento", "pagamento", "suporte"),
        )
        return cls(**{c: _int_dict(mapa, c) for c in mapa})

    de_dict = from_dict


_CAMPOS_HEALTH = ("resultado", "uso", "relacionamento", "pagamento", "suporte")


@dataclass(frozen=True)
class PesosHealth:
    """Pesos configuráveis dos subscores, validados na construção.

    Cada peso é inteiro de 0 a 100, sem float, sem bool e sem texto, e a
    soma precisa fechar exatamente 100. Peso zero desliga um subscore da
    conta, mas ele continua aparecendo como ponto fraco se for o menor.
    Configuração vinda de arquivo ou de tela entra por de_dict(), que
    recusa chave faltante, chave desconhecida e valor fora do formato.
    """

    resultado: int = 35
    uso: int = 20
    relacionamento: int = 20
    pagamento: int = 15
    suporte: int = 10

    def __post_init__(self) -> None:
        pesos = self.como_dict()
        for campo, peso in pesos.items():
            if not isinstance(peso, int) or isinstance(peso, bool):
                raise ValueError(
                    f"peso {campo} deve ser inteiro de 0 a 100, "
                    f"veio {type(peso).__name__}"
                )
            if not 0 <= peso <= 100:
                raise ValueError(f"peso {campo} deve ficar entre 0 e 100")
        if sum(pesos.values()) != 100:
            raise ValueError(
                f"pesos de health devem somar 100, somam {sum(pesos.values())}"
            )

    @classmethod
    def de_dict(cls, config: Mapping[str, int]) -> "PesosHealth":
        """Monta pesos de configuração externa, validando as chaves."""
        mapa = _exigir_mapa_dict(config, "pesos de health",
                                 _CAMPOS_HEALTH)
        return cls(**{campo: mapa[campo] for campo in _CAMPOS_HEALTH})

    def como_dict(self) -> dict[str, int]:
        return {
            "resultado": self.resultado,
            "uso": self.uso,
            "relacionamento": self.relacionamento,
            "pagamento": self.pagamento,
            "suporte": self.suporte,
        }

    to_dict = como_dict
    from_dict = de_dict


_ACOES_HEALTH = {
    "resultado": "mostrar resultado em dinheiro e ajustar a peça que não entrega",
    "uso": "reativar uso, treinar o cliente e simplificar o acesso",
    "relacionamento": "ligar, ouvir a objeção e registrar a decisão combinada",
    "pagamento": "regularizar cobrança e renegociar antes do vencimento",
    "suporte": "resolver o chamado aberto e confirmar com o cliente",
}


@dataclass(frozen=True)
class HealthResultado:
    score: int
    faixa: str
    subscore_mais_fraco: str
    acao_recomendada: str
    tendencia: str
    delta: int | None

    def to_dict(self) -> dict:
        return {
            "score": self.score,
            "faixa": self.faixa,
            "subscore_mais_fraco": self.subscore_mais_fraco,
            "acao_recomendada": self.acao_recomendada,
            "tendencia": self.tendencia,
            "delta": self.delta,
        }

    como_dict = to_dict

    @classmethod
    def from_dict(cls, dados: object) -> "HealthResultado":
        mapa = _exigir_mapa_dict(
            dados, "resultado de health",
            ("score", "faixa", "subscore_mais_fraco", "acao_recomendada",
             "tendencia", "delta"),
        )
        delta = mapa["delta"]
        if delta is not None and (not isinstance(delta, int) or isinstance(delta, bool)):
            raise ValueError("delta deve ser inteiro ou nulo")
        return cls(
            score=_int_dict(mapa, "score"),
            faixa=_texto_dict(mapa, "faixa"),
            subscore_mais_fraco=_texto_dict(mapa, "subscore_mais_fraco"),
            acao_recomendada=_texto_dict(mapa, "acao_recomendada"),
            tendencia=_texto_dict(mapa, "tendencia"),
            delta=delta,
        )

    de_dict = from_dict


def calcular_health(
    subscores: SubscoresHealth,
    pesos: PesosHealth | Mapping[str, int] | None = None,
    score_anterior: int | None = None,
) -> HealthResultado:
    """Score ponderado de 0 a 100, faixa, ponto mais fraco e tendência.

    Pesos entram como PesosHealth ou como mapa de configuração, sempre
    validados: inteiro de 0 a 100 por campo, soma exatamente 100.
    """
    if not isinstance(subscores, SubscoresHealth):
        raise ValueError("subscores devem ser SubscoresHealth")
    if pesos is None:
        pesos = PesosHealth()
    elif isinstance(pesos, Mapping):
        pesos = PesosHealth.de_dict(pesos)
    elif not isinstance(pesos, PesosHealth):
        raise ValueError("pesos devem ser PesosHealth ou mapa de configuração")
    if score_anterior is not None and (
        not isinstance(score_anterior, int)
        or isinstance(score_anterior, bool)
        or not 0 <= score_anterior <= 100
    ):
        raise ValueError("score_anterior deve ser inteiro de 0 a 100")
    valores = subscores.como_dict()
    score = round(sum(valores[k] * pesos.como_dict()[k] for k in valores) / 100)
    if score >= 75:
        faixa = "saudavel"
    elif score >= 50:
        faixa = "atencao"
    elif score >= 25:
        faixa = "risco"
    else:
        faixa = "critico"
    mais_fraco = min(valores, key=lambda k: valores[k])
    if score_anterior is None:
        tendencia, delta = "sem_base", None
    else:
        delta = score - score_anterior
        tendencia = "subindo" if delta >= 3 else "caindo" if delta <= -3 else "estavel"
    return HealthResultado(
        score=score,
        faixa=faixa,
        subscore_mais_fraco=mais_fraco,
        acao_recomendada=_ACOES_HEALTH[mais_fraco],
        tendencia=tendencia,
        delta=delta,
    )


class EstadoRetencao(str, Enum):
    ONBOARDING = "onboarding"
    ATIVO = "ativo"
    EM_RISCO = "em_risco"
    RECUPERACAO = "recuperacao"
    PAUSADO = "pausado"
    CHURN = "churn"
    REATIVADO = "reativado"


TRANSICOES_RETENCAO: dict[EstadoRetencao, frozenset[EstadoRetencao]] = {
    EstadoRetencao.ONBOARDING: frozenset(
        {EstadoRetencao.ATIVO, EstadoRetencao.EM_RISCO, EstadoRetencao.CHURN}
    ),
    EstadoRetencao.ATIVO: frozenset(
        {EstadoRetencao.EM_RISCO, EstadoRetencao.PAUSADO, EstadoRetencao.CHURN}
    ),
    EstadoRetencao.EM_RISCO: frozenset(
        {
            EstadoRetencao.RECUPERACAO,
            EstadoRetencao.ATIVO,
            EstadoRetencao.PAUSADO,
            EstadoRetencao.CHURN,
        }
    ),
    EstadoRetencao.RECUPERACAO: frozenset(
        {
            EstadoRetencao.ATIVO,
            EstadoRetencao.EM_RISCO,
            EstadoRetencao.PAUSADO,
            EstadoRetencao.CHURN,
        }
    ),
    EstadoRetencao.PAUSADO: frozenset(
        {EstadoRetencao.ATIVO, EstadoRetencao.EM_RISCO, EstadoRetencao.CHURN}
    ),
    EstadoRetencao.CHURN: frozenset({EstadoRetencao.REATIVADO}),
    EstadoRetencao.REATIVADO: frozenset(
        {EstadoRetencao.ATIVO, EstadoRetencao.EM_RISCO, EstadoRetencao.CHURN}
    ),
}


class TaxonomiaChurn(str, Enum):
    """Motivos fechados de churn, para contar sem texto livre solto."""

    PRECO = "preco"
    SEM_RESULTADO = "sem_resultado"
    ATENDIMENTO = "atendimento"
    CONCORRENTE = "concorrente"
    EXPECTATIVA = "expectativa"
    INADIMPLENCIA = "inadimplencia"
    SEM_VERBA = "sem_verba"
    FECHOU_EMPRESA = "fechou_empresa"
    OUTRO = "outro"

    @property
    def categoria(self) -> str:
        """evitavel, inevitavel ou indefinido, para separar culpa de contexto."""
        if self in (TaxonomiaChurn.SEM_VERBA, TaxonomiaChurn.FECHOU_EMPRESA):
            return "inevitavel"
        if self is TaxonomiaChurn.OUTRO:
            return "indefinido"
        return "evitavel"


class GatilhoRetencao(str, Enum):
    """Evento de pagamento ou suporte que move a retenção sozinho."""

    PAGAMENTO_QUITADO = "pagamento_quitado"
    PAGAMENTO_PARCIAL = "pagamento_parcial"
    PAGAMENTO_ATRASADO = "pagamento_atrasado"
    INADIMPLENCIA = "inadimplencia"
    ESTORNO = "estorno"
    CANCELAMENTO_COBRANCA = "cancelamento_cobranca"
    SUPORTE_CRITICO = "suporte_critico"
    SUPORTE_SLA_ESTOURADO = "suporte_sla_estourado"
    SUPORTE_RESOLVIDO = "suporte_resolvido"
    HEALTH_CRITICO = "health_critico"


GATILHOS_RETENCAO = frozenset(g.value for g in GatilhoRetencao)

# Gatilho para estado alvo, por estado atual. Sem entrada, o evento
# não move a máquina e aplicar_evento devolve None, sem inventar
# transição. Churn nunca nasce de gatilho automático: cancelar
# cobrança ou estornar põe em risco, churn é decisão com taxonomia.
_ALVO_GATILHO: dict[GatilhoRetencao, dict[EstadoRetencao, EstadoRetencao]] = {
    GatilhoRetencao.PAGAMENTO_QUITADO: {
        EstadoRetencao.ONBOARDING: EstadoRetencao.ATIVO,
        EstadoRetencao.EM_RISCO: EstadoRetencao.ATIVO,
        EstadoRetencao.RECUPERACAO: EstadoRetencao.ATIVO,
        EstadoRetencao.PAUSADO: EstadoRetencao.ATIVO,
        EstadoRetencao.REATIVADO: EstadoRetencao.ATIVO,
        EstadoRetencao.CHURN: EstadoRetencao.REATIVADO,
    },
    GatilhoRetencao.PAGAMENTO_PARCIAL: {
        EstadoRetencao.EM_RISCO: EstadoRetencao.RECUPERACAO,
        EstadoRetencao.ONBOARDING: EstadoRetencao.ATIVO,
    },
    GatilhoRetencao.PAGAMENTO_ATRASADO: {
        EstadoRetencao.ONBOARDING: EstadoRetencao.EM_RISCO,
        EstadoRetencao.ATIVO: EstadoRetencao.EM_RISCO,
        EstadoRetencao.RECUPERACAO: EstadoRetencao.EM_RISCO,
        EstadoRetencao.PAUSADO: EstadoRetencao.EM_RISCO,
        EstadoRetencao.REATIVADO: EstadoRetencao.EM_RISCO,
    },
    GatilhoRetencao.INADIMPLENCIA: {
        EstadoRetencao.ONBOARDING: EstadoRetencao.EM_RISCO,
        EstadoRetencao.ATIVO: EstadoRetencao.EM_RISCO,
        EstadoRetencao.RECUPERACAO: EstadoRetencao.EM_RISCO,
        EstadoRetencao.PAUSADO: EstadoRetencao.EM_RISCO,
        EstadoRetencao.REATIVADO: EstadoRetencao.EM_RISCO,
    },
    GatilhoRetencao.ESTORNO: {
        EstadoRetencao.ONBOARDING: EstadoRetencao.EM_RISCO,
        EstadoRetencao.ATIVO: EstadoRetencao.EM_RISCO,
        EstadoRetencao.RECUPERACAO: EstadoRetencao.EM_RISCO,
        EstadoRetencao.PAUSADO: EstadoRetencao.EM_RISCO,
        EstadoRetencao.REATIVADO: EstadoRetencao.EM_RISCO,
    },
    GatilhoRetencao.CANCELAMENTO_COBRANCA: {
        EstadoRetencao.ONBOARDING: EstadoRetencao.EM_RISCO,
        EstadoRetencao.ATIVO: EstadoRetencao.EM_RISCO,
        EstadoRetencao.RECUPERACAO: EstadoRetencao.EM_RISCO,
        EstadoRetencao.REATIVADO: EstadoRetencao.EM_RISCO,
    },
    GatilhoRetencao.SUPORTE_CRITICO: {
        EstadoRetencao.ONBOARDING: EstadoRetencao.EM_RISCO,
        EstadoRetencao.ATIVO: EstadoRetencao.EM_RISCO,
        EstadoRetencao.RECUPERACAO: EstadoRetencao.EM_RISCO,
        EstadoRetencao.PAUSADO: EstadoRetencao.EM_RISCO,
        EstadoRetencao.REATIVADO: EstadoRetencao.EM_RISCO,
    },
    GatilhoRetencao.SUPORTE_SLA_ESTOURADO: {
        EstadoRetencao.ONBOARDING: EstadoRetencao.EM_RISCO,
        EstadoRetencao.ATIVO: EstadoRetencao.EM_RISCO,
        EstadoRetencao.RECUPERACAO: EstadoRetencao.EM_RISCO,
        EstadoRetencao.PAUSADO: EstadoRetencao.EM_RISCO,
        EstadoRetencao.REATIVADO: EstadoRetencao.EM_RISCO,
    },
    GatilhoRetencao.SUPORTE_RESOLVIDO: {
        EstadoRetencao.EM_RISCO: EstadoRetencao.RECUPERACAO,
        EstadoRetencao.RECUPERACAO: EstadoRetencao.ATIVO,
    },
    GatilhoRetencao.HEALTH_CRITICO: {
        EstadoRetencao.ONBOARDING: EstadoRetencao.EM_RISCO,
        EstadoRetencao.ATIVO: EstadoRetencao.EM_RISCO,
        EstadoRetencao.RECUPERACAO: EstadoRetencao.EM_RISCO,
        EstadoRetencao.REATIVADO: EstadoRetencao.EM_RISCO,
    },
}


@dataclass(frozen=True)
class TransicaoRetencao:
    de: EstadoRetencao
    para: EstadoRetencao
    motivo: str
    dono: str
    data: date
    motivo_churn: TaxonomiaChurn | None = None
    gatilho: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.de, EstadoRetencao) or not isinstance(
                self.para, EstadoRetencao):
            raise ValueError("de e para devem ser EstadoRetencao")
        object.__setattr__(self, "motivo",
                           _exigir_texto(self.motivo, "motivo"))
        object.__setattr__(self, "dono", _exigir_texto(self.dono, "dono"))
        _exigir_data(self.data, "data da transição")
        if self.motivo_churn is not None and not isinstance(
                self.motivo_churn, TaxonomiaChurn):
            raise ValueError("motivo_churn deve ser TaxonomiaChurn")
        if self.para is EstadoRetencao.CHURN and self.motivo_churn is None:
            raise ValueError("churn exige motivo da taxonomia de churn")
        if self.para is not EstadoRetencao.CHURN and \
                self.motivo_churn is not None:
            raise ValueError("motivo_churn só entra em transição para churn")
        if self.gatilho is not None and self.gatilho not in GATILHOS_RETENCAO:
            raise ValueError(f"gatilho de retenção fora do catálogo: {self.gatilho!r}")
        if self.para not in TRANSICOES_RETENCAO[self.de]:
            raise TransicaoInvalida(
                f"retenção não vai de {self.de.value} para {self.para.value}"
            )

    def to_dict(self) -> dict:
        return {
            "de": self.de.value,
            "para": self.para.value,
            "motivo": self.motivo,
            "dono": self.dono,
            "data": self.data.isoformat(),
            "motivo_churn": self.motivo_churn.value if self.motivo_churn else None,
            "gatilho": self.gatilho,
        }

    como_dict = to_dict

    @classmethod
    def from_dict(cls, dados: object) -> "TransicaoRetencao":
        mapa = _exigir_mapa_dict(
            dados, "transição de retenção",
            ("de", "para", "motivo", "dono", "data"),
            ("motivo_churn", "gatilho"),
        )
        motivo_churn = mapa.get("motivo_churn")
        return cls(
            de=_enum_dict(mapa, "de", EstadoRetencao),
            para=_enum_dict(mapa, "para", EstadoRetencao),
            motivo=_texto_dict(mapa, "motivo"),
            dono=_texto_dict(mapa, "dono"),
            data=_data_dict(mapa, "data"),
            motivo_churn=(
                _enum_dict(mapa, "motivo_churn", TaxonomiaChurn)
                if motivo_churn is not None else None
            ),
            gatilho=_texto_ou_none_dict(mapa, "gatilho"),
        )

    de_dict = from_dict


class MaquinaRetencao:
    """Máquina de estados de retenção de um cliente, com histórico completo."""

    def __init__(
        self,
        cliente_id: str,
        estado_inicial: EstadoRetencao = EstadoRetencao.ONBOARDING,
    ) -> None:
        self.cliente_id = _exigir_texto(cliente_id, "cliente_id")
        if not isinstance(estado_inicial, EstadoRetencao):
            raise ValueError("estado_inicial deve ser EstadoRetencao")
        self.estado_inicial = estado_inicial
        self.estado = estado_inicial
        self.historico: list[TransicaoRetencao] = []
        self.motivo_churn: TaxonomiaChurn | None = None

    def pode_transicionar(self, novo: EstadoRetencao) -> bool:
        return novo in TRANSICOES_RETENCAO[self.estado]

    def transicionar(
        self,
        novo: EstadoRetencao,
        motivo: str,
        dono: str,
        data: date,
        motivo_churn: TaxonomiaChurn | None = None,
        gatilho: str | None = None,
    ) -> TransicaoRetencao:
        _exigir_texto(motivo, "motivo")
        _exigir_texto(dono, "dono")
        _exigir_data(data, "data da transição")
        if not isinstance(novo, EstadoRetencao):
            raise ValueError("novo estado deve ser EstadoRetencao")
        if motivo_churn is not None and not isinstance(motivo_churn, TaxonomiaChurn):
            raise ValueError("motivo_churn deve ser TaxonomiaChurn")
        if novo is EstadoRetencao.CHURN and motivo_churn is None:
            raise ValueError("churn exige motivo da taxonomia de churn")
        if novo is not EstadoRetencao.CHURN and motivo_churn is not None:
            raise ValueError("motivo_churn só entra em transição para churn")
        if not self.pode_transicionar(novo):
            raise TransicaoInvalida(
                f"retenção não vai de {self.estado.value} para {novo.value}"
            )
        if self.historico and data < self.historico[-1].data:
            raise ValueError(
                "data da transição de retenção anterior à última "
                "transição gravada, histórico não anda para trás"
            )
        transicao = TransicaoRetencao(
            de=self.estado,
            para=novo,
            motivo=motivo.strip(),
            dono=dono.strip(),
            data=data,
            motivo_churn=motivo_churn,
            gatilho=gatilho,
        )
        self.estado = novo
        self.motivo_churn = motivo_churn if novo is EstadoRetencao.CHURN else None
        self.historico.append(transicao)
        return transicao

    def aplicar_evento(
        self, gatilho, *, dono: str, data: date,
        detalhe: str | None = None,
    ) -> TransicaoRetencao | None:
        """Move a retenção pelo gatilho de pagamento ou suporte.

        Devolve a transição gravada, com o gatilho nomeado nela, ou
        None quando o evento não muda o estado atual, por exemplo
        pagamento quitado de cliente já ativo. Gatilho fora do
        catálogo recusa, texto livre não é evento.
        """
        if isinstance(gatilho, str):
            try:
                gatilho = GatilhoRetencao(gatilho)
            except ValueError as erro:
                raise ValueError(
                    f"gatilho de retenção fora do catálogo: {gatilho!r}"
                ) from erro
        if not isinstance(gatilho, GatilhoRetencao):
            raise ValueError("gatilho deve ser GatilhoRetencao")
        alvo = _ALVO_GATILHO[gatilho].get(self.estado)
        if alvo is None:
            return None
        motivo = f"gatilho {gatilho.value}"
        if detalhe:
            motivo = f"{motivo}: {_exigir_texto(detalhe, 'detalhe')}"
        return self.transicionar(
            alvo, motivo, dono, data, gatilho=gatilho.value)

    def aplicar_evento_cobranca(
        self, cobranca, *, dono: str, data: date,
    ) -> TransicaoRetencao | None:
        """Gatilho derivado do estado real da cobrança do cliente."""
        if getattr(cobranca, "cliente_id", None) != self.cliente_id:
            raise ValueError(
                "cobrança de outro cliente não move esta retenção")
        estado = cobranca.estado.value
        mapa = {
            "paga": GatilhoRetencao.PAGAMENTO_QUITADO,
            "parcialmente_paga": GatilhoRetencao.PAGAMENTO_PARCIAL,
            "vencida": GatilhoRetencao.PAGAMENTO_ATRASADO,
            "em_cobranca": GatilhoRetencao.PAGAMENTO_ATRASADO,
            "inadimplente": GatilhoRetencao.INADIMPLENCIA,
            "estornada": GatilhoRetencao.ESTORNO,
            "cancelada": GatilhoRetencao.CANCELAMENTO_COBRANCA,
        }
        gatilho = mapa.get(estado)
        if gatilho is None:
            return None
        return self.aplicar_evento(
            gatilho, dono=dono, data=data,
            detalhe=f"cobrança {cobranca.cobranca_id} em {estado}")

    def aplicar_evento_suporte(
        self, *, dono: str, data: date, prioridade: str | None = None,
        sla_estourado: bool = False, resolvido: bool = False,
        detalhe: str | None = None,
    ) -> TransicaoRetencao | None:
        """Gatilho de suporte: crítico ou SLA estourado põe em risco,
        resolvido anda para recuperação e depois ativo."""
        if resolvido:
            gatilho = GatilhoRetencao.SUPORTE_RESOLVIDO
        elif sla_estourado:
            gatilho = GatilhoRetencao.SUPORTE_SLA_ESTOURADO
        elif prioridade is not None and \
                str(prioridade).strip().casefold() in ("critica", "crítica"):
            gatilho = GatilhoRetencao.SUPORTE_CRITICO
        elif prioridade is not None and str(prioridade).strip().casefold() \
                not in ("alta", "normal", "baixa"):
            raise ValueError(
                f"prioridade de suporte fora do catálogo: {prioridade!r}")
        else:
            return None
        return self.aplicar_evento(gatilho, dono=dono, data=data,
                                   detalhe=detalhe)

    def to_dict(self) -> dict:
        return {
            "cliente_id": self.cliente_id,
            "estado_inicial": self.estado_inicial.value,
            "estado": self.estado.value,
            "motivo_churn": self.motivo_churn.value if self.motivo_churn else None,
            "historico": [t.to_dict() for t in self.historico],
        }

    como_dict = to_dict

    @classmethod
    def from_dict(cls, dados: object) -> "MaquinaRetencao":
        """Restaura conferindo a cadeia do histórico, sem inventar estado.

        Cada transição precisa sair do estado anterior, seguir o mapa
        de transições e respeitar a regra do churn. O estado final e o
        motivo de churn precisam fechar com o histórico gravado.
        """
        mapa = _exigir_mapa_dict(
            dados, "retenção",
            ("cliente_id", "estado_inicial", "estado", "motivo_churn",
             "historico"),
        )
        maquina = cls(
            cliente_id=_texto_dict(mapa, "cliente_id"),
            estado_inicial=_enum_dict(mapa, "estado_inicial", EstadoRetencao),
        )
        for item in _lista_dict(mapa, "historico"):
            transicao = TransicaoRetencao.from_dict(item)
            if transicao.de is not maquina.estado:
                raise ValueError(
                    "histórico de retenção quebrado: transição sai de "
                    f"{transicao.de.value}, estado atual é {maquina.estado.value}"
                )
            maquina.transicionar(
                transicao.para, transicao.motivo, transicao.dono,
                transicao.data, motivo_churn=transicao.motivo_churn,
                gatilho=transicao.gatilho,
            )
        estado = _enum_dict(mapa, "estado", EstadoRetencao)
        if estado is not maquina.estado:
            raise ValueError("estado da retenção diverge do histórico gravado")
        motivo_churn = mapa["motivo_churn"]
        motivo = (
            _enum_dict(mapa, "motivo_churn", TaxonomiaChurn)
            if motivo_churn is not None else None
        )
        if (
            not maquina.historico
            and maquina.estado_inicial is EstadoRetencao.CHURN
            and motivo is not None
        ):
            maquina.motivo_churn = motivo
        if motivo is not maquina.motivo_churn:
            raise ValueError("motivo_churn da retenção diverge do histórico")
        if maquina.estado is EstadoRetencao.CHURN and motivo is None:
            raise ValueError("retenção em churn exige motivo da taxonomia")
        return maquina

    de_dict = from_dict


def contar_churn(motivos: list[TaxonomiaChurn]) -> dict[str, dict[str, int]]:
    """Conta churn por motivo e por categoria evitável, inevitável, indefinido."""
    por_motivo = Counter(m.value for m in motivos)
    por_categoria = Counter(m.categoria for m in motivos)
    return {
        "por_motivo": dict(sorted(por_motivo.items())),
        "por_categoria": dict(sorted(por_categoria.items())),
        "total": {"clientes": len(motivos)},
    }


@dataclass(frozen=True)
class RegistroCoorte:
    """Entrada e saída de um cliente, para a análise de coorte mensal."""

    cliente_id: str
    entrada: date
    saida: date | None = None

    def __post_init__(self) -> None:
        _exigir_texto(self.cliente_id, "cliente_id")
        _exigir_data(self.entrada, "entrada")
        if self.saida is not None:
            _exigir_data(self.saida, "saida")
            if self.saida < self.entrada:
                raise ValueError("saída não pode ser antes da entrada")

    def to_dict(self) -> dict:
        return {
            "cliente_id": self.cliente_id,
            "entrada": self.entrada.isoformat(),
            "saida": self.saida.isoformat() if self.saida else None,
        }

    como_dict = to_dict

    @classmethod
    def from_dict(cls, dados: object) -> "RegistroCoorte":
        mapa = _exigir_mapa_dict(
            dados, "registro de coorte", ("cliente_id", "entrada"), ("saida",)
        )
        return cls(
            cliente_id=_texto_dict(mapa, "cliente_id"),
            entrada=_data_dict(mapa, "entrada"),
            saida=_data_ou_none_dict(mapa, "saida"),
        )

    de_dict = from_dict


@dataclass(frozen=True)
class PontoCoorte:
    idade_meses: int
    retidos: int
    total: int

    @property
    def taxa_retencao_bps(self) -> int:
        if self.total == 0:
            return 0
        return (self.retidos * 10000) // self.total

    @property
    def taxa_churn_bps(self) -> int:
        return 10000 - self.taxa_retencao_bps

    def to_dict(self) -> dict:
        return {
            "idade_meses": self.idade_meses,
            "retidos": self.retidos,
            "total": self.total,
        }

    como_dict = to_dict

    @classmethod
    def from_dict(cls, dados: object) -> "PontoCoorte":
        mapa = _exigir_mapa_dict(
            dados, "ponto de coorte", ("idade_meses", "retidos", "total")
        )
        return cls(
            idade_meses=_int_dict(mapa, "idade_meses"),
            retidos=_int_dict(mapa, "retidos"),
            total=_int_dict(mapa, "total"),
        )

    de_dict = from_dict


def _meses_entre(inicio: date, fim: date) -> int:
    return (fim.year - inicio.year) * 12 + (fim.month - inicio.month)


def analisar_coortes(
    registros: list[RegistroCoorte], ate: date
) -> dict[str, list[PontoCoorte]]:
    """Retenção por coorte de entrada, mês a mês de idade.

    Cliente que sai no mês X não conta como retido no mês X. A idade 0 é
    o mês de entrada. A curva vai até o mês de ``ate``.
    """
    coortes: dict[str, list[RegistroCoorte]] = {}
    for r in registros:
        chave = f"{r.entrada.year:04d}-{r.entrada.month:02d}"
        coortes.setdefault(chave, []).append(r)
    resultado: dict[str, list[PontoCoorte]] = {}
    for chave in sorted(coortes):
        membros = coortes[chave]
        entrada_ref = min(r.entrada for r in membros)
        idade_maxima = max(_meses_entre(entrada_ref, ate), 0)
        pontos = []
        for idade in range(idade_maxima + 1):
            retidos = sum(
                1
                for r in membros
                if r.saida is None or _meses_entre(r.entrada, r.saida) > idade
            )
            pontos.append(
                PontoCoorte(idade_meses=idade, retidos=retidos, total=len(membros))
            )
        resultado[chave] = pontos
    return resultado


# ---------------------------------------------------------------------------
# Item 13. Cobrança, reconciliação, taxa, nota, imposto e reserva
# ---------------------------------------------------------------------------


_APROVADORES_GENERICOS = frozenset({
    "admin", "administrador", "aprovador", "aprovado", "dono", "equipe",
    "gerente", "n/a", "na", "ninguem", "responsavel", "sistema",
    "teste", "time", "usuario",
})


def _exigir_aprovador_nomeado(valor: str) -> str:
    nome = _exigir_texto(valor, "aprovado_por")
    # Identidade da sessão do núcleo é e-mail, que pode ter dígito.
    # E-mail bem formado entra como identidade gravada, mas escrever
    # e-mail em texto livre continua sem aprovar nada.
    if "@" in nome:
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", nome):
            raise ValueError("aprovado_por com @ deve ser e-mail válido")
        return nome.lower()
    normalizado = "".join(
        c for c in nome.lower() if c.isalpha() or c.isspace()
    ).strip()
    if (
        len(nome) < 3
        or not any(c.isalpha() for c in nome)
        or any(c.isdigit() for c in nome)
        or normalizado in _APROVADORES_GENERICOS
    ):
        raise ValueError(
            "aprovado_por deve nomear a pessoa que aprovou, "
            "rótulo genérico não aprova exceção de preço"
        )
    return nome


VALIDADE_MAXIMA_EXCECAO_DIAS = 90

_SELO_SESSAO = object()
_TRAVA_SESSOES_EMITIDAS = threading.Lock()
_SESSOES_EMITIDAS: set[str] = set()
_CONNS_CANONICAS: set[int] = set()


def _importar_nucleo():
    try:
        from . import nucleo
    except ImportError:  # import direto do arquivo, fora do pacote
        import nucleo  # type: ignore[no-redef]
    return nucleo


def _caminho_banco_canonico() -> str | None:
    caminho = os.environ.get("NYROH_NUCLEO_CAMINHO") or None
    return os.path.realpath(caminho) if caminho else None


def _conn_eh_canonica(conn: object) -> bool:
    """Conexão canônica, nunca banco fabricado por quem chama.

    Primeiro manda o registro selado do núcleo, se ele expuser um.
    Sem isso, vale o desenho de reserva documentado no topo do
    módulo: o arquivo da conexão precisa ser exatamente o caminho
    canônico da implantação, NYROH_NUCLEO_CAMINHO. Banco em memória
    e arquivo em outro caminho, mesmo com tenant, owner e sessão
    válidos dentro dele, não são autoridade.
    """
    if conn is None or not hasattr(conn, "execute"):
        return False
    nucleo = _importar_nucleo()
    for nome in ("conn_canonica_registrada", "eh_conn_canonica",
                 "validar_conn_canonica", "banco_canonico_registrado"):
        verificador = getattr(nucleo, nome, None)
        if callable(verificador):
            try:
                return bool(verificador(conn))
            except Exception:
                return False
    if id(conn) in _CONNS_CANONICAS:
        return True
    canonico = _caminho_banco_canonico()
    if not canonico:
        return False
    try:
        linhas = conn.execute("PRAGMA database_list").fetchall()
    except Exception:
        return False
    for linha in linhas:
        try:
            arquivo = linha[2]
        except (TypeError, IndexError, KeyError):
            continue
        if arquivo and os.path.realpath(str(arquivo)) == canonico:
            return True
    return False


def _exigir_conn_canonica(conn: object) -> None:
    if not _conn_eh_canonica(conn):
        raise PrecoNaoPermitido(
            "autoridade exige sessão do banco canônico do núcleo, "
            "banco fabricado por quem chama, em memória ou em "
            "arquivo fora do caminho canônico da implantação "
            "(NYROH_NUCLEO_CAMINHO), não aprova preço nem age "
            "em cobrança"
        )


def abrir_banco_canonico():
    """Abre o banco canônico da implantação e registra a conexão.

    O caminho vem só de NYROH_NUCLEO_CAMINHO. Sem ele, recusa em
    vez de inventar banco: autoridade sem banco canônico declarado
    não existe.
    """
    caminho = _caminho_banco_canonico()
    if not caminho:
        raise PrecoNaoPermitido(
            "NYROH_NUCLEO_CAMINHO não declarado na implantação, "
            "sem banco canônico não há autoridade de preço"
        )
    conn = _importar_nucleo().abrir_banco(caminho)
    with _TRAVA_SESSOES_EMITIDAS:
        _CONNS_CANONICAS.add(id(conn))
    return conn


class _SessaoValidada:
    """Base selada de aprovador e ator, derivada de sessão canônica.

    Construir direto, montar dict parecido ou alegar nome e e-mail
    recusa. Só nasce de token válido no banco canônico, tenant,
    usuário, e-mail e papel derivados da sessão gravada, e cada uso
    reconfere a sessão, então expiração, revogação, desativação e
    rebaixamento de papel param o uso. Não serializa.
    """

    __slots__ = (
        "tenant_id", "usuario_id", "email", "papel",
        "_conn", "_token_hash", "_nonce_hash", "_selo",
    )
    _PERMISSAO_NASCIMENTO = "aprovar"

    def __init__(self, *, tenant_id, usuario_id, email, papel,
                 _conn=None, _token_hash="", _nonce_hash="",
                 _selo=None) -> None:
        if _selo is not _SELO_SESSAO:
            raise PrecoNaoPermitido(
                "sessão validada só nasce de token válido do banco "
                "canônico do núcleo, texto livre não é autoridade"
            )
        self.tenant_id = tenant_id
        self.usuario_id = usuario_id
        self.email = email
        self.papel = papel
        self._conn = _conn
        self._token_hash = _token_hash
        self._nonce_hash = _nonce_hash
        self._selo = _selo

    @classmethod
    def da_sessao_nucleo(cls, conn, tenant_id, token_sessao,
                         agora=None):
        _exigir_conn_canonica(conn)
        if not isinstance(tenant_id, int) or isinstance(tenant_id, bool) \
                or tenant_id <= 0:
            raise PrecoNaoPermitido("tenant do núcleo inválido")
        if not isinstance(token_sessao, str) or not token_sessao.strip():
            raise PrecoNaoPermitido(
                "autoridade exige token de sessão do núcleo")
        nucleo = _importar_nucleo()
        try:
            usuario = nucleo.validar_sessao(
                conn, tenant_id, token_sessao, agora=agora)
        except Exception as erro:
            raise PrecoNaoPermitido(
                f"sessão do núcleo inválida: {erro}") from erro
        if not nucleo.tem_permissao(
                usuario["papel"], cls._PERMISSAO_NASCIMENTO):
            raise PrecoNaoPermitido(
                f"papel {usuario['papel']} da sessão sem permissão "
                f"{cls._PERMISSAO_NASCIMENTO}")
        nonce_hash = hashlib.sha256(secrets.token_bytes(32)).hexdigest()
        with _TRAVA_SESSOES_EMITIDAS:
            _SESSOES_EMITIDAS.add(nonce_hash)
        return cls(
            tenant_id=int(usuario["tenant_id"]),
            usuario_id=int(usuario["id"]),
            email=str(usuario["email"]).strip().lower(),
            papel=str(usuario["papel"]),
            _conn=conn,
            _token_hash=nucleo.sha256_texto(token_sessao),
            _nonce_hash=nonce_hash,
            _selo=_SELO_SESSAO,
        )

    de_sessao_nucleo = da_sessao_nucleo

    @classmethod
    def da_sessao_canonica(cls, tenant_id, token_sessao, agora=None):
        """Sessão direto do banco canônico da implantação."""
        return cls.da_sessao_nucleo(
            abrir_banco_canonico(), tenant_id, token_sessao,
            agora=agora)

    def _revalidar(self, agora=None, acao=None) -> None:
        if getattr(self, "_selo", None) is not _SELO_SESSAO:
            raise PrecoNaoPermitido("sessão sem selo não é autoridade")
        with _TRAVA_SESSOES_EMITIDAS:
            emitido = self._nonce_hash in _SESSOES_EMITIDAS
        if not emitido:
            raise PrecoNaoPermitido(
                "sessão não emitida neste processo não é autoridade")
        _exigir_conn_canonica(self._conn)
        momento = agora or datetime.now(timezone.utc)
        if momento.tzinfo is None:
            momento = momento.replace(tzinfo=timezone.utc)
        nucleo = _importar_nucleo()
        try:
            linha = self._conn.execute(
                """
                SELECT u.id AS usuario_id, u.email AS email,
                       u.papel AS papel, s.criada_em AS criada_em,
                       s.expira_em AS expira_em
                FROM sessoes s
                JOIN usuarios u ON u.id = s.usuario_id
                               AND u.tenant_id = s.tenant_id
                WHERE s.tenant_id = ? AND s.token_hash = ?
                  AND s.revogada_em IS NULL AND u.ativo = 1
                """,
                (self.tenant_id, self._token_hash),
            ).fetchone()
        except Exception as erro:
            raise PrecoNaoPermitido(
                f"sessão do núcleo não conferível: {erro}") from erro
        if linha is None:
            raise PrecoNaoPermitido(
                "sessão revogada, desativada ou inexistente")
        def campo(nome, posicao):
            try:
                return linha[nome]
            except (TypeError, IndexError, KeyError):
                return linha[posicao]
        if int(campo("usuario_id", 0)) != self.usuario_id or str(
                campo("email", 1)).strip().lower() != self.email:
            raise PrecoNaoPermitido("sessão diverge do objeto validado")
        papel_atual = str(campo("papel", 2))
        permissao = acao or self._PERMISSAO_NASCIMENTO
        if not nucleo.tem_permissao(papel_atual, permissao):
            raise PrecoNaoPermitido(
                f"papel atual {papel_atual} sem permissão {permissao}")
        criada_em = datetime.fromisoformat(str(campo("criada_em", 3)))
        expira_em = datetime.fromisoformat(str(campo("expira_em", 4)))
        if criada_em.tzinfo is None:
            criada_em = criada_em.replace(tzinfo=timezone.utc)
        if expira_em.tzinfo is None:
            expira_em = expira_em.replace(tzinfo=timezone.utc)
        if criada_em > momento or expira_em <= momento:
            raise PrecoNaoPermitido("sessão expirada ou não vigente")
        object.__setattr__(self, "papel", papel_atual)

    def __repr__(self) -> str:
        return (f"{type(self).__name__}(tenant_id={self.tenant_id}, "
                f"usuario_id={self.usuario_id}, email={self.email!r}, "
                f"papel={self.papel!r})")

    def __reduce__(self):
        raise PrecoNaoPermitido(
            "sessão validada é credencial, não serializa")

    def __reduce_ex__(self, protocol):
        raise PrecoNaoPermitido(
            "sessão validada é credencial, não serializa")


class AprovadorPrecoValidado(_SessaoValidada):
    """Aprovador de exceção de preço, owner-only, volta 8.

    Permissão de nascimento e de cada uso é ``aprovar_excecao``, a
    mesma de ``nucleo.aprovar_excecao_preco``, que só o owner tem.
    Admin aprova outros atos com ``aprovar``, mas não aprova
    exceção de preço, nem nasce AprovadorPrecoValidado.
    """

    __slots__ = ()
    _PERMISSAO_NASCIMENTO = "aprovar_excecao"

    @property
    def aprovado_por(self) -> str:
        return self.email


class AtorCobrancaValidado(_SessaoValidada):
    """Ator de cobrança, permissão escrever para pagamento.

    Cancelamento, estorno e nota exigem permissão aprovar na
    reconferência do ato, então member registra pagamento mas não
    cancela, estorna nem emite nota.
    """

    __slots__ = ()
    _PERMISSAO_NASCIMENTO = "escrever"


def _exigir_aprovador_validado(aprovador=None, aprovado_por=None,
                               agora=None) -> AprovadorPrecoValidado:
    candidatos = [c for c in (aprovador, aprovado_por) if c is not None]
    validados = [c for c in candidatos
                 if isinstance(c, AprovadorPrecoValidado)]
    if len(validados) != len(candidatos) or not validados:
        raise PrecoNaoPermitido(
            "aprovar exceção de preço exige AprovadorPrecoValidado "
            "de sessão do banco canônico do núcleo, aprovado_por "
            "em texto livre, nome, e-mail ou objeto alegado não aprova"
        )
    primeiro = validados[0]
    for outro in validados[1:]:
        if (outro.tenant_id, outro.usuario_id, outro.email) != \
                (primeiro.tenant_id, primeiro.usuario_id, primeiro.email):
            raise PrecoNaoPermitido(
                "aprovadores divergentes na mesma aprovação")
    primeiro._revalidar(agora=agora)
    return primeiro


def _exigir_ator_cobranca(ator, acao: str):
    """Ator selado de sessão canônica para ato de cobrança."""
    if not isinstance(ator, (AtorCobrancaValidado,
                             AprovadorPrecoValidado)):
        raise PrecoNaoPermitido(
            "ato de cobrança exige ator de sessão validada do "
            "banco canônico do núcleo, AtorCobrancaValidado ou "
            "AprovadorPrecoValidado, nome ou texto livre não age"
        )
    ator._revalidar(acao=acao)
    return ator



@dataclass(frozen=True)
class ExcecaoPrecoAprovada:
    """Exceção de preço fora da fonte, aprovada e registrada.

    Uso único, com validade: vale só para o valor exato declarado, só
    entre ``data_aprovacao`` e ``valida_ate``, e é consumida pela
    primeira cobrança que a usa. A data de aprovação não pode ser
    futura e o aprovador precisa ser uma pessoa nomeada, nunca um
    rótulo genérico. ``cliente_id`` é obrigatório, exceção sem
    cliente nomeado não existe, e a validade tem teto de
    VALIDADE_MAXIMA_EXCECAO_DIAS dias desde a aprovação.

    Nome escrito aqui não aprova nada sozinho. A exceção só manda em
    preço quando a aprovação está registrada, com ``aprovacao_id``
    emitido por ``RegistroAprovacoesPreco`` ou pela sessão do
    aprovador, ``SessaoAprovacaoPreco``. Exceção solta, com aprovador
    inventado e sem aprovação registrada, levanta PrecoNaoPermitido
    na oferta e na cobrança. O uso único fica gravado no registro e
    no índice global do processo, então clone serializado, cópia
    profunda ou restauração da mesma aprovação não reusa, mesmo com
    a marca de uso apagada do dict.
    """

    valor_centavos: int
    aprovado_por: str
    motivo: str
    data_aprovacao: date
    valida_ate: date
    cliente_id: str | None = None
    aprovacao_id: str | None = None
    aprovador_tenant_id: int | None = None
    aprovador_usuario_id: int | None = None
    aprovador_papel: str | None = None
    usada_em_cobranca_id: str | None = field(default=None, init=False)
    usada_em: date | None = field(default=None, init=False)
    _registro: object = field(
        default=None, init=False, repr=False, compare=False
    )

    def __post_init__(self) -> None:
        if (
            not isinstance(self.valor_centavos, int)
            or isinstance(self.valor_centavos, bool)
            or self.valor_centavos <= 0
        ):
            raise ValueError(
                "valor da exceção deve ser inteiro positivo, em centavos"
            )
        object.__setattr__(
            self, "aprovado_por", _exigir_aprovador_nomeado(self.aprovado_por)
        )
        object.__setattr__(self, "motivo", _exigir_texto(self.motivo, "motivo"))
        _exigir_data(self.data_aprovacao, "data_aprovacao")
        _exigir_data(self.valida_ate, "valida_ate")
        if self.data_aprovacao > date.today():
            raise ValueError(
                "data_aprovacao da exceção não pode ser futura"
            )
        if self.valida_ate < self.data_aprovacao:
            raise ValueError(
                "valida_ate da exceção não pode ser antes da aprovação"
            )
        if (self.valida_ate - self.data_aprovacao).days > \
                VALIDADE_MAXIMA_EXCECAO_DIAS:
            raise ValueError(
                "validade da exceção de preço acima do teto de "
                f"{VALIDADE_MAXIMA_EXCECAO_DIAS} dias desde a "
                "aprovação, exceção longa demais não entra"
            )
        object.__setattr__(
            self, "cliente_id",
            _exigir_texto(self.cliente_id,
                          "cliente_id da exceção de preço"),
        )
        for campo in ("aprovador_tenant_id", "aprovador_usuario_id"):
            valor = getattr(self, campo)
            if valor is not None and (
                    not isinstance(valor, int)
                    or isinstance(valor, bool) or valor <= 0):
                raise ValueError(f"{campo} deve ser inteiro positivo")
        if self.aprovador_papel is not None:
            object.__setattr__(
                self, "aprovador_papel",
                _exigir_texto(self.aprovador_papel, "aprovador_papel"))
            if self.aprovador_papel != "owner":
                raise ValueError(
                    "aprovador_papel sem permissão aprovar_excecao, "
                    "exceção de preço é owner-only")
        identidade = (self.aprovador_tenant_id,
                      self.aprovador_usuario_id, self.aprovador_papel)
        if any(v is not None for v in identidade) and not all(
                v is not None for v in identidade):
            raise ValueError(
                "identidade do aprovador incompleta: tenant, "
                "usuário e papel da sessão entram juntos")
        if self.aprovacao_id is not None:
            object.__setattr__(
                self,
                "aprovacao_id",
                _exigir_texto(self.aprovacao_id, "aprovacao_id"),
            )

    @property
    def usada(self) -> bool:
        if self.usada_em_cobranca_id is not None:
            return True
        return (
            self.aprovacao_id is not None
            and self.aprovacao_id in _APROVACOES_USADAS
        )

    def _conteudo_canonico(self) -> tuple:
        return (
            self.valor_centavos,
            self.aprovado_por,
            self.motivo,
            self.data_aprovacao.isoformat(),
            self.valida_ate.isoformat(),
            self.cliente_id,
            self.aprovador_tenant_id,
            self.aprovador_usuario_id,
            self.aprovador_papel,
        )

    def exigir_aprovacao_registrada(self) -> None:
        """Barra exceção sem aprovação registrada, aprovador inventado.

        A aprovação registrada é conferida pelo ``aprovacao_id`` e pelo
        conteúdo inteiro. Clone com o mesmo id e valor, cliente ou
        aprovador trocado diverge do registro e recusa. Clone fiel de
        aprovação registrada passa aqui, mas o uso único continua
        valendo em ``validar_uso`` e ``consumir``.
        """
        registro = self._registro
        if isinstance(registro, RegistroAprovacoesPreco):
            registro._conferir_registrada(self)
            return
        if self.aprovacao_id is None:
            raise PrecoNaoPermitido(
                "exceção de preço sem aprovação registrada não manda em "
                "preço, aprovador nomeado em exceção solta não aprova, "
                "registre pela sessão do aprovador ou pelo registro de "
                "aprovações"
            )
        with _TRAVA_APROVACOES:
            canonico = _APROVACOES_REGISTRADAS.get(self.aprovacao_id)
        if canonico is None:
            raise PrecoNaoPermitido(
                "exceção de preço sem aprovação registrada não manda em "
                f"preço, aprovacao_id {self.aprovacao_id!r} desconhecido"
            )
        if canonico != self._conteudo_canonico():
            raise PrecoNaoPermitido(
                "exceção de preço diverge da aprovação registrada, "
                "clone adulterado não manda em preço"
            )

    def validar_uso(
        self, data_uso: date, cliente_id: str | None = None
    ) -> None:
        """Confere registro, uso único, validade e cliente, sem consumir."""
        _exigir_data(data_uso, "data de uso da exceção")
        self.exigir_aprovacao_registrada()
        if self.usada:
            usada_em = self.usada_em_cobranca_id
            if usada_em is None and self.aprovacao_id is not None:
                with _TRAVA_APROVACOES:
                    uso = _APROVACOES_USADAS.get(self.aprovacao_id)
                    usada_em = uso[0] if uso else None
            raise PrecoNaoPermitido(
                "exceção de preço é de uso único e já foi usada na "
                f"cobrança {usada_em!r}, clone serializado não reusa"
            )
        if data_uso < self.data_aprovacao:
            raise PrecoNaoPermitido(
                "exceção de preço usada antes da data de aprovação"
            )
        if data_uso > self.valida_ate:
            raise PrecoNaoPermitido(
                f"exceção de preço vencida em {self.valida_ate.isoformat()}"
            )
        if cliente_id != self.cliente_id:
            raise PrecoNaoPermitido(
                "exceção de preço aprovada para o cliente "
                f"{self.cliente_id!r}, uso sem cliente nomeado ou "
                "para outro cliente recusa"
            )

    def consumir(
        self,
        cobranca_id: str,
        data_uso: date,
        cliente_id: str | None = None,
    ) -> None:
        """Consome a exceção nesta cobrança. Só pode acontecer uma vez.

        O consumo grava no registro da aprovação e no índice global do
        processo antes de marcar este objeto, então qualquer clone,
        serializado ou não, encontra o uso já gravado e recusa.
        """
        cobranca_id = _exigir_texto(cobranca_id, "cobranca_id")
        self.validar_uso(data_uso, cliente_id=cliente_id)
        registro = self._registro
        if isinstance(registro, RegistroAprovacoesPreco):
            registro._marcar_usada(self, cobranca_id, data_uso)
        else:
            with _TRAVA_APROVACOES:
                if self.aprovacao_id in _APROVACOES_USADAS:
                    raise PrecoNaoPermitido(
                        "exceção de preço é de uso único e já foi usada, "
                        "clone serializado não reusa"
                    )
                _APROVACOES_USADAS[self.aprovacao_id] = (cobranca_id, data_uso)
        object.__setattr__(self, "usada_em_cobranca_id", cobranca_id)
        object.__setattr__(self, "usada_em", data_uso)

    def __copy__(self) -> "ExcecaoPrecoAprovada":
        clone = object.__new__(type(self))
        clone.__dict__.update(self.__dict__)
        return clone

    def __deepcopy__(self, memo: dict) -> "ExcecaoPrecoAprovada":
        # Cópia profunda não clona o registro: o clone continua amarrado
        # à mesma aprovação registrada e ao mesmo uso único.
        return self.__copy__()

    def __getstate__(self) -> dict:
        estado = dict(self.__dict__)
        estado["_registro"] = None
        return estado

    def __setstate__(self, estado: dict) -> None:
        object.__setattr__(self, "__dict__", dict(estado))

    def to_dict(self) -> dict:
        return {
            "valor_centavos": self.valor_centavos,
            "aprovado_por": self.aprovado_por,
            "motivo": self.motivo,
            "data_aprovacao": self.data_aprovacao.isoformat(),
            "valida_ate": self.valida_ate.isoformat(),
            "cliente_id": self.cliente_id,
            "aprovacao_id": self.aprovacao_id,
            "aprovador_tenant_id": self.aprovador_tenant_id,
            "aprovador_usuario_id": self.aprovador_usuario_id,
            "aprovador_papel": self.aprovador_papel,
            "usada_em_cobranca_id": self.usada_em_cobranca_id,
            "usada_em": self.usada_em.isoformat() if self.usada_em else None,
        }

    como_dict = to_dict

    @classmethod
    def from_dict(
        cls,
        dados: object,
        registro_aprovacoes: "RegistroAprovacoesPreco | None" = None,
    ) -> "ExcecaoPrecoAprovada":
        """Restaura a exceção e religa na aprovação registrada.

        Dict sem ``aprovacao_id``, ou com id desconhecido, restaura
        como exceção solta e continua barrada no uso. Dict de aprovação
        já usada restaura queimada, mesmo com a marca de uso apagada,
        porque o uso gravado no registro manda sobre o dict.
        """
        mapa = _exigir_mapa_dict(
            dados, "exceção de preço",
            ("valor_centavos", "aprovado_por", "motivo", "data_aprovacao",
             "valida_ate"),
            ("cliente_id", "aprovacao_id", "aprovador_tenant_id",
             "aprovador_usuario_id", "aprovador_papel",
             "usada_em_cobranca_id", "usada_em"),
        )
        excecao = cls(
            valor_centavos=_int_dict(mapa, "valor_centavos"),
            aprovado_por=_texto_dict(mapa, "aprovado_por"),
            motivo=_texto_dict(mapa, "motivo"),
            data_aprovacao=_data_dict(mapa, "data_aprovacao"),
            valida_ate=_data_dict(mapa, "valida_ate"),
            cliente_id=_texto_ou_none_dict(mapa, "cliente_id"),
            aprovacao_id=_texto_ou_none_dict(mapa, "aprovacao_id"),
            aprovador_tenant_id=_int_ou_none_dict(
                mapa, "aprovador_tenant_id"),
            aprovador_usuario_id=_int_ou_none_dict(
                mapa, "aprovador_usuario_id"),
            aprovador_papel=_texto_ou_none_dict(mapa, "aprovador_papel"),
        )
        usada_em_cobranca_id = _texto_ou_none_dict(
            mapa, "usada_em_cobranca_id"
        )
        usada_em = _data_ou_none_dict(mapa, "usada_em")
        if (usada_em_cobranca_id is None) != (usada_em is None):
            raise ValueError(
                "exceção usada precisa de cobrança e data do uso juntas"
            )
        if usada_em is not None:
            if not excecao.data_aprovacao <= usada_em <= excecao.valida_ate:
                raise ValueError("uso da exceção fora da validade aprovada")
            object.__setattr__(
                excecao, "usada_em_cobranca_id", usada_em_cobranca_id
            )
            object.__setattr__(excecao, "usada_em", usada_em)
        if registro_aprovacoes is not None:
            if not isinstance(registro_aprovacoes, RegistroAprovacoesPreco):
                raise ValueError(
                    "registro_aprovacoes deve ser RegistroAprovacoesPreco"
                )
            registro_aprovacoes._religar(excecao)
        elif excecao.aprovacao_id is not None:
            with _TRAVA_APROVACOES:
                uso_gravado = _APROVACOES_USADAS.get(excecao.aprovacao_id)
            if uso_gravado is not None and excecao.usada_em_cobranca_id is None:
                object.__setattr__(
                    excecao, "usada_em_cobranca_id", uso_gravado[0]
                )
                object.__setattr__(excecao, "usada_em", uso_gravado[1])
        return excecao

    de_dict = from_dict


# Índice do processo das aprovações registradas e dos usos consumidos.
# É ele que faz clone serializado, cópia e restauração enxergarem o
# mesmo uso único, mesmo vindos de registros diferentes. Persistência
# de verdade é o to_dict do registro, gravado por quem chama e
# restaurado na volta, sem ressuscitar aprovação já usada.
_TRAVA_APROVACOES = threading.Lock()
_APROVACOES_REGISTRADAS: dict[str, tuple] = {}
_APROVACOES_USADAS: dict[str, tuple[str, date | None]] = {}


def _indexar_aprovacao(excecao: ExcecaoPrecoAprovada) -> None:
    with _TRAVA_APROVACOES:
        canonico = _APROVACOES_REGISTRADAS.get(excecao.aprovacao_id)
        if canonico is not None and canonico != excecao._conteudo_canonico():
            raise ValueError(
                "aprovacao_id já registrado com outro conteúdo, "
                "aprovação não se reescreve"
            )
        _APROVACOES_REGISTRADAS[excecao.aprovacao_id] = (
            excecao._conteudo_canonico()
        )
        if excecao.usada_em_cobranca_id is not None:
            uso = _APROVACOES_USADAS.get(excecao.aprovacao_id)
            if uso is not None and uso[0] != excecao.usada_em_cobranca_id:
                raise ValueError(
                    "aprovação já usada em outra cobrança, "
                    "uso único não se transfere"
                )
            _APROVACOES_USADAS[excecao.aprovacao_id] = (
                excecao.usada_em_cobranca_id,
                excecao.usada_em,
            )


class RegistroAprovacoesPreco:
    """Registro persistível das aprovações de exceção de preço.

    Aprovação só existe quando nasce aqui, ou na sessão do aprovador
    ligada a um registro. Registrar emite o ``aprovacao_id``, grava o
    conteúdo aprovado e devolve a exceção amarrada ao registro.
    Consumir grava o uso único aqui e no índice do processo.
    ``to_dict`` e ``from_dict`` persistem aprovações e usos: restaurar
    registro antigo nunca ressuscita aprovação já usada no processo.
    """

    def __init__(self) -> None:
        self._aprovacoes: dict[str, ExcecaoPrecoAprovada] = {}
        self._trava = threading.Lock()

    def registrar(
        self,
        valor_centavos: int | ExcecaoPrecoAprovada,
        aprovado_por: object = None,
        motivo: str | None = None,
        data_aprovacao: date | None = None,
        valida_ate: date | None = None,
        cliente_id: str | None = None,
        *,
        aprovador: object = None,
        agora: datetime | None = None,
    ) -> ExcecaoPrecoAprovada:
        """Registra a aprovação e devolve a exceção pronta para uso.

        Autoridade é ``aprovador`` validado de sessão do banco
        canônico, também aceito em ``aprovado_por`` por
        compatibilidade. Texto livre recusa. Cliente nomeado é
        obrigatório e a data de aprovação é a do ato, com um dia de
        margem de fuso, aprovação retroativa não entra.
        """
        aprovador_validado = _exigir_aprovador_validado(
            aprovador, aprovado_por, agora=agora)
        data_declarada = (
            valor_centavos.data_aprovacao
            if isinstance(valor_centavos, ExcecaoPrecoAprovada)
            else data_aprovacao)
        if data_declarada is not None:
            momento = agora or datetime.now(timezone.utc)
            if momento.tzinfo is None:
                momento = momento.replace(tzinfo=timezone.utc)
            if abs((data_declarada - momento.date()).days) > 1:
                raise PrecoNaoPermitido(
                    "data_aprovacao diverge da data da sessão, "
                    "aprovação retroativa ou futura não entra")
        if isinstance(valor_centavos, ExcecaoPrecoAprovada):
            solta = valor_centavos
            if (
                solta.aprovacao_id is not None
                and solta.aprovacao_id in self._aprovacoes
            ):
                registrada = self._aprovacoes[solta.aprovacao_id]
                if registrada._conteudo_canonico() != solta._conteudo_canonico():
                    raise ValueError(
                        "aprovacao_id já registrado com outro conteúdo"
                    )
                return registrada
            if solta.usada_em_cobranca_id is not None:
                raise ValueError("exceção já usada não se registra de novo")
            if solta.aprovado_por != aprovador_validado.email or (
                    solta.aprovador_tenant_id is not None and (
                        solta.aprovador_tenant_id
                        != aprovador_validado.tenant_id
                        or solta.aprovador_usuario_id
                        != aprovador_validado.usuario_id)):
                raise PrecoNaoPermitido(
                    "exceção solta com aprovador diferente do "
                    "usuário da sessão não se registra em nome "
                    "de outra pessoa")
            campos = dict(
                valor_centavos=solta.valor_centavos,
                motivo=solta.motivo,
                data_aprovacao=solta.data_aprovacao,
                valida_ate=solta.valida_ate,
                cliente_id=solta.cliente_id,
            )
        else:
            if motivo is None or data_aprovacao is None \
                    or valida_ate is None:
                raise ValueError(
                    "registrar aprovação exige valor, aprovador "
                    "validado, motivo, data_aprovacao e valida_ate"
                )
            campos = dict(
                valor_centavos=valor_centavos,
                motivo=motivo,
                data_aprovacao=data_aprovacao,
                valida_ate=valida_ate,
                cliente_id=cliente_id,
            )
        excecao = ExcecaoPrecoAprovada(
            **campos,
            aprovado_por=aprovador_validado.email,
            aprovacao_id=uuid.uuid4().hex,
            aprovador_tenant_id=aprovador_validado.tenant_id,
            aprovador_usuario_id=aprovador_validado.usuario_id,
            aprovador_papel=aprovador_validado.papel,
        )
        object.__setattr__(excecao, "_registro", self)
        with self._trava:
            self._aprovacoes[excecao.aprovacao_id] = excecao
        _indexar_aprovacao(excecao)
        return excecao

    aprovar = registrar

    def obter(self, aprovacao_id: str) -> ExcecaoPrecoAprovada:
        """Exceção registrada pelo id, com o uso gravado refletido."""
        aprovacao_id = _exigir_texto(aprovacao_id, "aprovacao_id")
        try:
            return self._aprovacoes[aprovacao_id]
        except KeyError:
            raise LookupError(
                f"aprovação não registrada: {aprovacao_id!r}"
            ) from None

    def _conferir_registrada(self, excecao: ExcecaoPrecoAprovada) -> None:
        registrada = self._aprovacoes.get(excecao.aprovacao_id or "")
        if registrada is None:
            raise PrecoNaoPermitido(
                "exceção de preço sem aprovação registrada neste "
                "registro não manda em preço"
            )
        if registrada._conteudo_canonico() != excecao._conteudo_canonico():
            raise PrecoNaoPermitido(
                "exceção de preço diverge da aprovação registrada, "
                "clone adulterado não manda em preço"
            )

    def _marcar_usada(
        self,
        excecao: ExcecaoPrecoAprovada,
        cobranca_id: str,
        data_uso: date,
    ) -> None:
        with self._trava:
            registrada = self._aprovacoes.get(excecao.aprovacao_id or "")
            if registrada is None:
                raise PrecoNaoPermitido(
                    "exceção de preço sem aprovação registrada não "
                    "manda em preço"
                )
            with _TRAVA_APROVACOES:
                uso = _APROVACOES_USADAS.get(excecao.aprovacao_id)
                if uso is not None:
                    raise PrecoNaoPermitido(
                        "exceção de preço é de uso único e já foi usada "
                        f"na cobrança {uso[0]!r}, clone serializado não reusa"
                    )
                _APROVACOES_USADAS[excecao.aprovacao_id] = (
                    cobranca_id, data_uso
                )
            object.__setattr__(
                registrada, "usada_em_cobranca_id", cobranca_id
            )
            object.__setattr__(registrada, "usada_em", data_uso)

    def _religar(self, excecao: ExcecaoPrecoAprovada) -> None:
        """Religa clone restaurado à aprovação deste registro, se houver."""
        registrada = self._aprovacoes.get(excecao.aprovacao_id or "")
        if registrada is None:
            return
        if registrada._conteudo_canonico() != excecao._conteudo_canonico():
            raise ValueError(
                "exceção restaurada diverge da aprovação registrada"
            )
        object.__setattr__(excecao, "_registro", self)
        if registrada.usada_em_cobranca_id is not None:
            object.__setattr__(
                excecao,
                "usada_em_cobranca_id",
                registrada.usada_em_cobranca_id,
            )
            object.__setattr__(excecao, "usada_em", registrada.usada_em)

    def to_dict(self) -> dict:
        with self._trava:
            aprovacoes = list(self._aprovacoes.values())
        return {
            "aprovacoes": [excecao.to_dict() for excecao in aprovacoes],
        }

    como_dict = to_dict

    @classmethod
    def from_dict(cls, dados: object, aprovador: object = None, *,
                  aprovado_por: object = None,
                  agora: datetime | None = None,
                  ) -> "RegistroAprovacoesPreco":
        """Restaura o registro persistido, só com aprovador validado.

        Dict fabricado não é autoridade: sem sessão do banco
        canônico, nada restaura.
        """
        aprovador_validado = _exigir_aprovador_validado(
            aprovador, aprovado_por, agora=agora)
        mapa = _exigir_mapa_dict(
            dados, "registro de aprovações de preço", ("aprovacoes",)
        )
        registro = cls()
        registro._mesclar(mapa, aprovador_validado)
        return registro

    de_dict = from_dict

    def _mesclar(self, mapa: Mapping,
                 aprovador: AprovadorPrecoValidado) -> None:
        """Mescla aprovações persistidas sem ressuscitar uso consumido."""
        aprovador._revalidar()
        # Confere o retrato inteiro antes de gravar: restauração que
        # recusa no meio não deixa aprovação parcial indexada.
        excecoes = []
        for item in _lista_dict(mapa, "aprovacoes"):
            excecao = ExcecaoPrecoAprovada.from_dict(item)
            if excecao.aprovacao_id is None:
                raise ValueError(
                    "aprovação persistida sem aprovacao_id não restaura"
                )
            if excecao.aprovador_tenant_id is None:
                raise ValueError(
                    "aprovação persistida sem identidade do "
                    "aprovador da sessão não restaura"
                )
            with _TRAVA_APROVACOES:
                canonico = _APROVACOES_REGISTRADAS.get(
                    excecao.aprovacao_id)
                uso_gravado = _APROVACOES_USADAS.get(
                    excecao.aprovacao_id)
            if canonico is not None and \
                    canonico != excecao._conteudo_canonico():
                raise ValueError(
                    "aprovacao_id já registrado com outro conteúdo")
            if uso_gravado is not None and \
                    excecao.usada_em_cobranca_id is not None and \
                    uso_gravado[0] != excecao.usada_em_cobranca_id:
                raise ValueError(
                    "aprovação já usada em outra cobrança")
            excecoes.append(excecao)
        for excecao in excecoes:
            _indexar_aprovacao(excecao)
            with _TRAVA_APROVACOES:
                uso = _APROVACOES_USADAS.get(excecao.aprovacao_id)
            if uso is not None and excecao.usada_em_cobranca_id is None:
                object.__setattr__(excecao, "usada_em_cobranca_id", uso[0])
                object.__setattr__(excecao, "usada_em", uso[1])
            with self._trava:
                existente = self._aprovacoes.get(excecao.aprovacao_id)
                if existente is not None:
                    if (
                        existente._conteudo_canonico()
                        != excecao._conteudo_canonico()
                    ):
                        raise ValueError(
                            "aprovacao_id já registrado com outro conteúdo"
                        )
                    if existente.usada_em_cobranca_id is None \
                            and excecao.usada_em_cobranca_id is not None:
                        object.__setattr__(
                            existente,
                            "usada_em_cobranca_id",
                            excecao.usada_em_cobranca_id,
                        )
                        object.__setattr__(
                            existente, "usada_em", excecao.usada_em
                        )
                    continue
                object.__setattr__(excecao, "_registro", self)
                self._aprovacoes[excecao.aprovacao_id] = excecao


class SessaoAprovacaoPreco:
    """Sessão do aprovador: quem aprova, aprova registrado.

    Nasce de AprovadorPrecoValidado de sessão do banco canônico,
    ou direto em da_sessao_nucleo. Nome em texto livre não cria
    sessão. ``aprovar`` reconfere a sessão e registra na hora.
    """

    def __init__(
        self,
        aprovador: object = None,
        registro: RegistroAprovacoesPreco | None = None,
        *,
        aprovado_por: object = None,
    ) -> None:
        self.aprovador = _exigir_aprovador_validado(
            aprovador, aprovado_por)
        self.aprovado_por = self.aprovador.email
        if registro is not None and not isinstance(
            registro, RegistroAprovacoesPreco
        ):
            raise ValueError("registro deve ser RegistroAprovacoesPreco")
        self.registro = registro or registro_aprovacoes_padrao()

    def aprovar(
        self,
        valor_centavos: int,
        motivo: str,
        data_aprovacao: date,
        valida_ate: date,
        cliente_id: str | None = None,
        *,
        agora: datetime | None = None,
    ) -> ExcecaoPrecoAprovada:
        return self.registro.registrar(
            valor_centavos,
            motivo=motivo,
            data_aprovacao=data_aprovacao,
            valida_ate=valida_ate,
            cliente_id=cliente_id,
            aprovador=self.aprovador,
            agora=agora,
        )

    @classmethod
    def da_sessao_nucleo(cls, conn, tenant_id, token_sessao,
                         registro=None, agora=None):
        return cls(
            AprovadorPrecoValidado.da_sessao_nucleo(
                conn, tenant_id, token_sessao, agora=agora),
            registro=registro)

    de_sessao_nucleo = da_sessao_nucleo


_REGISTRO_APROVACOES_PADRAO = RegistroAprovacoesPreco()


def registro_aprovacoes_padrao() -> RegistroAprovacoesPreco:
    """Registro padrão único das aprovações, sempre o mesmo objeto."""
    return _REGISTRO_APROVACOES_PADRAO


def registrar_aprovacao_preco(
    valor_centavos: int | ExcecaoPrecoAprovada,
    aprovado_por: object = None,
    motivo: str | None = None,
    data_aprovacao: date | None = None,
    valida_ate: date | None = None,
    cliente_id: str | None = None,
    *,
    aprovador: object = None,
    agora: datetime | None = None,
) -> ExcecaoPrecoAprovada:
    """Registra no padrão, exigindo aprovador de sessão canônica."""
    return _REGISTRO_APROVACOES_PADRAO.registrar(
        valor_centavos,
        aprovado_por=aprovado_por,
        motivo=motivo,
        data_aprovacao=data_aprovacao,
        valida_ate=valida_ate,
        cliente_id=cliente_id,
        aprovador=aprovador,
        agora=agora,
    )


def restaurar_registro_aprovacoes_padrao(
    dados: object,
    aprovador: object = None,
    *,
    aprovado_por: object = None,
    agora: datetime | None = None,
) -> RegistroAprovacoesPreco:
    """Restaura no padrão único, só com aprovador validado.

    Mescla sem ressuscitar: aprovação já usada continua usada.
    """
    aprovador_validado = _exigir_aprovador_validado(
        aprovador, aprovado_por, agora=agora)
    mapa = _exigir_mapa_dict(
        dados, "registro de aprovações de preço", ("aprovacoes",)
    )
    _REGISTRO_APROVACOES_PADRAO._mesclar(mapa, aprovador_validado)
    return _REGISTRO_APROVACOES_PADRAO

def precos_permitidos(
    fonte: FonteUnica | None = None,
    registro_fonte: FonteRegistry | None = None,
    hash_esperado: str | None = None,
) -> frozenset[int]:
    """Preços permitidos: oferta e downsell da fonte resolvida.

    Sem argumentos, é a fonte oficial viva, lida na hora da chamada.
    Fonte diferente da oficial exige ``registro_fonte`` com a versão
    publicada. ``hash_esperado`` é opcional e confere o hash resolvido.
    """
    resolvida = _resolver_fonte(fonte, registro_fonte, hash_esperado)
    return frozenset({resolvida.oferta_centavos, resolvida.downsell_centavos})


def _exigir_nome_fora_de_apelido_preco(nome: str, origem: str) -> str:
    normalizado = _normalizar_chave(nome)
    tokens = [t for t in normalizado.split("_") if t]
    # Nome que é só apelido de preço, preco promocional, mensalidade
    # especial, recusa. Nome com marca ou serviço, assinatura nyroh,
    # é rótulo legítimo e passa.
    so_apelido = bool(tokens) and all(
        t in _RAIZES_PRECO or t in _MODIFICADORES_PRECO
        or t in ("valor", "valores", "custo", "custos")
        for t in tokens) and any(t in _RAIZES_PRECO for t in tokens)
    if so_apelido or normalizado in (
            "oferta_fonte", "downsell_fonte", "excecao_aprovada",
            "oferta_centavos", "downsell_centavos", "valor",
            "custo"):
        raise PrecoNaoPermitido(
            f"nome de oferta {nome!r} é apelido de preço fora do "
            "catálogo, preço só entra pela fonte canônica ou por "
            "exceção aprovada registrada")
    if "downsell" in normalizado.split("_") and origem == "oferta_fonte":
        raise PrecoNaoPermitido(
            f"nome de oferta {nome!r} anuncia downsell com preço "
            "da oferta cheia, rótulo e preço divergem")
    return nome


def _validar_preco(
    valor_centavos: int,
    fonte: FonteUnica,
    excecao_aprovada: ExcecaoPrecoAprovada | None,
    data_referencia: date | None = None,
    cliente_id: str | None = None,
) -> str:
    """Confere o preço contra a fonte e devolve a origem do preço.

    Origem é oferta_fonte, downsell_fonte ou excecao_aprovada. Valor
    fora da fonte sem exceção exata levanta PrecoNaoPermitido. Com
    ``data_referencia``, a exceção também é conferida em uso único,
    validade e cliente, sem ser consumida aqui. O consumo acontece na
    construção da cobrança.
    """
    if (
        not isinstance(valor_centavos, int)
        or isinstance(valor_centavos, bool)
        or valor_centavos <= 0
    ):
        raise ValueError("valor deve ser inteiro positivo, em centavos")
    _validar_fonte_interna(fonte)
    permitidos = frozenset({fonte.oferta_centavos, fonte.downsell_centavos})
    if excecao_aprovada is not None:
        if not isinstance(excecao_aprovada, ExcecaoPrecoAprovada):
            raise ValueError("excecao_aprovada deve ser ExcecaoPrecoAprovada")
        if excecao_aprovada.valor_centavos != valor_centavos:
            raise PrecoNaoPermitido(
                f"exceção aprovada é para {excecao_aprovada.valor_centavos} "
                f"centavos, não cobre {valor_centavos} centavos"
            )
    if valor_centavos == fonte.oferta_centavos:
        return "oferta_fonte"
    if valor_centavos == fonte.downsell_centavos:
        return "downsell_fonte"
    if excecao_aprovada is not None:
        # Aprovador inventado em exceção solta barra já na oferta:
        # sem aprovação registrada, exceção não é origem de preço.
        excecao_aprovada.exigir_aprovacao_registrada()
        if data_referencia is not None:
            excecao_aprovada.validar_uso(
                data_referencia, cliente_id=cliente_id
            )
        return "excecao_aprovada"
    raise PrecoNaoPermitido(
        f"preço {valor_centavos} centavos fora da fonte única v{fonte.versao}, "
        f"permitidos {sorted(permitidos)} centavos, fora disso só com "
        "exceção aprovada explícita"
    )


@dataclass(frozen=True)
class OfertaVigente:
    """Oferta vigente lida na emissão, com preço amarrado à fonte única.

    Sem ``fonte`` e sem ``registro_fonte``, a oferta segue a fonte
    oficial viva, resolvida a cada leitura, sem retrato da importação
    nem da construção. Fonte diferente da oficial só entra publicada
    em ``registro_fonte``, com ``hash_esperado`` opcional. O valor
    precisa ser a oferta ou o downsell da fonte resolvida (padrão
    oficial 100000 ou 38000 centavos), ou trazer ExcecaoPrecoAprovada
    do valor exato, ainda dentro da validade no início da vigência.
    Criar a oferta não consome a exceção, quem consome é a cobrança.
    """

    nome: str
    valor_centavos: int
    inicio_vigencia: date
    fim_vigencia: date | None = None
    ciclo_dias: int = 30
    fonte: FonteUnica | None = None
    excecao_aprovada: ExcecaoPrecoAprovada | None = None
    registro_fonte: FonteRegistry | None = field(
        default=None, repr=False, compare=False
    )
    hash_esperado: str | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "nome", _exigir_texto(self.nome, "nome da oferta"))
        _exigir_data(self.inicio_vigencia, "inicio_vigencia")
        if self.fim_vigencia is not None:
            _exigir_data(self.fim_vigencia, "fim_vigencia")
            if self.fim_vigencia < self.inicio_vigencia:
                raise ValueError("fim de vigência não pode ser antes do início")
        if (
            not isinstance(self.ciclo_dias, int)
            or isinstance(self.ciclo_dias, bool)
            or self.ciclo_dias <= 0
        ):
            raise ValueError("ciclo_dias deve ser inteiro positivo")
        origem = _validar_preco(
            self.valor_centavos, self.fonte_resolvida(), self.excecao_aprovada
        )
        _exigir_nome_fora_de_apelido_preco(self.nome, origem)
        if origem == "excecao_aprovada" and (
            self.excecao_aprovada.valida_ate < self.inicio_vigencia
        ):
            raise PrecoNaoPermitido(
                "exceção de preço vencida antes do início da vigência"
            )

    def fonte_resolvida(self) -> FonteUnica:
        """Fonte que manda agora, resolvida na hora da leitura."""
        return _resolver_fonte(
            self.fonte, self.registro_fonte, self.hash_esperado
        )

    @property
    def preco_origem(self) -> str:
        return _validar_preco(
            self.valor_centavos, self.fonte_resolvida(), self.excecao_aprovada
        )

    def vigente_em(self, dia: date) -> bool:
        _exigir_data(dia, "dia")
        if dia < self.inicio_vigencia:
            return False
        return self.fim_vigencia is None or dia <= self.fim_vigencia

    def to_dict(self) -> dict:
        # fonte nula significa fonte oficial viva na restauração.
        # Fonte explícita ou de registro grava o retrato dela e o hash,
        # e a restauração de fonte fora da oficial exige o registro.
        if self.fonte is None and self.registro_fonte is None:
            fonte_dict = None
            hash_fonte = self.hash_esperado
        else:
            resolvida = self.fonte_resolvida()
            fonte_dict = _fonte_para_dict(resolvida)
            hash_fonte = resolvida.hash()
        return {
            "nome": self.nome,
            "valor_centavos": self.valor_centavos,
            "inicio_vigencia": self.inicio_vigencia.isoformat(),
            "fim_vigencia": (
                self.fim_vigencia.isoformat() if self.fim_vigencia else None
            ),
            "ciclo_dias": self.ciclo_dias,
            "fonte": fonte_dict,
            "hash_esperado": hash_fonte,
            "excecao_aprovada": (
                self.excecao_aprovada.to_dict()
                if self.excecao_aprovada else None
            ),
        }

    como_dict = to_dict

    @classmethod
    def from_dict(
        cls,
        dados: object,
        registro_fonte: FonteRegistry | None = None,
        registro_aprovacoes: RegistroAprovacoesPreco | None = None,
    ) -> "OfertaVigente":
        mapa = _exigir_mapa_dict(
            dados, "oferta vigente",
            ("nome", "valor_centavos", "inicio_vigencia", "fim_vigencia",
             "ciclo_dias", "fonte", "hash_esperado", "excecao_aprovada"),
        )
        fonte = (
            _fonte_de_dict(mapa["fonte"]) if mapa["fonte"] is not None else None
        )
        excecao = (
            ExcecaoPrecoAprovada.from_dict(
                mapa["excecao_aprovada"],
                registro_aprovacoes=registro_aprovacoes,
            )
            if mapa["excecao_aprovada"] is not None else None
        )
        return cls(
            nome=_texto_dict(mapa, "nome"),
            valor_centavos=_int_dict(mapa, "valor_centavos"),
            inicio_vigencia=_data_dict(mapa, "inicio_vigencia"),
            fim_vigencia=_data_ou_none_dict(mapa, "fim_vigencia"),
            ciclo_dias=_int_dict(mapa, "ciclo_dias"),
            fonte=fonte,
            excecao_aprovada=excecao,
            registro_fonte=registro_fonte,
            hash_esperado=_texto_ou_none_dict(mapa, "hash_esperado"),
        )

    de_dict = from_dict


class MetodoPagamento(str, Enum):
    PIX = "pix"
    CARTAO = "cartao"
    BOLETO = "boleto"


@dataclass(frozen=True)
class TaxaMetodo:
    """Taxa de um método: percentual em bps mais fixo em centavos.

    Os valores reais dependem do provedor contratado e entram por
    configuração. O padrão é zero para nada ser inventado.
    """

    bps: int = 0
    fixo_centavos: int = 0

    def __post_init__(self) -> None:
        if (
            not isinstance(self.bps, int)
            or isinstance(self.bps, bool)
            or not 0 <= self.bps <= 10000
        ):
            raise ValueError("taxa em bps deve ser inteiro entre 0 e 10000")
        _exigir_nao_negativo(self.fixo_centavos, "fixo_centavos")

    def to_dict(self) -> dict:
        return {"bps": self.bps, "fixo_centavos": self.fixo_centavos}

    como_dict = to_dict

    @classmethod
    def from_dict(cls, dados: object) -> "TaxaMetodo":
        mapa = _exigir_mapa_dict(
            dados, "taxa do método", ("bps", "fixo_centavos")
        )
        return cls(
            bps=_int_dict(mapa, "bps"),
            fixo_centavos=_int_dict(mapa, "fixo_centavos"),
        )

    de_dict = from_dict

    def calcular(self, valor_centavos: int) -> int:
        if valor_centavos <= 0:
            return 0
        return _bps_de(valor_centavos, self.bps) + self.fixo_centavos


@dataclass(frozen=True)
class ConfigCobranca:
    """Configuração fiscal e de régua. Alíquotas reais entram por aqui."""

    taxas: dict[MetodoPagamento, TaxaMetodo] = field(default_factory=dict)
    aliquota_imposto_bps: int = 0
    reserva_bps: int = 0
    dias_para_regua: int = 3
    dias_para_inadimplente: int = 15
    emitir_nota_ao_quitar: bool = True

    def __post_init__(self) -> None:
        if not isinstance(self.taxas, Mapping):
            raise ValueError("taxas devem ser um mapa de método e TaxaMetodo")
        for metodo, taxa in self.taxas.items():
            if not isinstance(metodo, MetodoPagamento):
                raise ValueError("chave de taxas deve ser MetodoPagamento")
            if not isinstance(taxa, TaxaMetodo):
                raise ValueError("taxa deve ser TaxaMetodo")
        # Cópia congelada: mutar o dict de origem não muda a cobrança.
        object.__setattr__(self, "taxas", MappingProxyType(dict(self.taxas)))
        for campo in ("aliquota_imposto_bps", "reserva_bps"):
            valor = getattr(self, campo)
            if (
                not isinstance(valor, int)
                or isinstance(valor, bool)
                or not 0 <= valor <= 10000
            ):
                raise ValueError(f"{campo} deve ser inteiro entre 0 e 10000 bps")
        for campo in ("dias_para_regua", "dias_para_inadimplente"):
            valor = getattr(self, campo)
            if not isinstance(valor, int) or isinstance(valor, bool):
                raise ValueError(f"{campo} deve ser inteiro")
        if not isinstance(self.emitir_nota_ao_quitar, bool):
            raise ValueError("emitir_nota_ao_quitar deve ser verdadeiro ou falso")
        if self.dias_para_regua < 0 or self.dias_para_inadimplente < self.dias_para_regua:
            raise ValueError("régua inválida: inadimplente não vem antes da cobrança")

    def taxa_de(self, metodo: MetodoPagamento) -> TaxaMetodo:
        return self.taxas.get(metodo, TaxaMetodo())

    def to_dict(self) -> dict:
        return {
            "taxas": {
                metodo.value: taxa.to_dict()
                for metodo, taxa in sorted(
                    self.taxas.items(), key=lambda item: item[0].value
                )
            },
            "aliquota_imposto_bps": self.aliquota_imposto_bps,
            "reserva_bps": self.reserva_bps,
            "dias_para_regua": self.dias_para_regua,
            "dias_para_inadimplente": self.dias_para_inadimplente,
            "emitir_nota_ao_quitar": self.emitir_nota_ao_quitar,
        }

    como_dict = to_dict

    @classmethod
    def from_dict(cls, dados: object) -> "ConfigCobranca":
        mapa = _exigir_mapa_dict(
            dados, "configuração de cobrança",
            ("taxas", "aliquota_imposto_bps", "reserva_bps",
             "dias_para_regua", "dias_para_inadimplente",
             "emitir_nota_ao_quitar"),
        )
        if not isinstance(mapa["taxas"], Mapping):
            raise ValueError("taxas devem ser dict por método")
        taxas = {}
        for nome_metodo, taxa in mapa["taxas"].items():
            try:
                metodo = MetodoPagamento(nome_metodo)
            except ValueError as erro:
                raise ValueError(
                    f"método de pagamento inválido: {nome_metodo!r}"
                ) from erro
            taxas[metodo] = TaxaMetodo.from_dict(taxa)
        return cls(
            taxas=taxas,
            aliquota_imposto_bps=_int_dict(mapa, "aliquota_imposto_bps"),
            reserva_bps=_int_dict(mapa, "reserva_bps"),
            dias_para_regua=_int_dict(mapa, "dias_para_regua"),
            dias_para_inadimplente=_int_dict(mapa, "dias_para_inadimplente"),
            emitir_nota_ao_quitar=_bool_dict(mapa, "emitir_nota_ao_quitar"),
        )

    de_dict = from_dict


class EstadoCobranca(str, Enum):
    CRIADA = "criada"
    AGUARDANDO_PAGAMENTO = "aguardando_pagamento"
    PARCIALMENTE_PAGA = "parcialmente_paga"
    PAGA = "paga"
    VENCIDA = "vencida"
    EM_COBRANCA = "em_cobranca"
    INADIMPLENTE = "inadimplente"
    RENEGOCIADA = "renegociada"
    CANCELADA = "cancelada"
    ESTORNADA = "estornada"


TRANSICOES_COBRANCA: dict[EstadoCobranca, frozenset[EstadoCobranca]] = {
    # Criada e vencida anda pela régua: criada vai para vencida mesmo sem
    # emissão registrada, para cobrança esquecida não travar em criada.
    EstadoCobranca.CRIADA: frozenset(
        {
            EstadoCobranca.AGUARDANDO_PAGAMENTO,
            EstadoCobranca.VENCIDA,
            EstadoCobranca.CANCELADA,
        }
    ),
    EstadoCobranca.AGUARDANDO_PAGAMENTO: frozenset(
        {
            EstadoCobranca.PARCIALMENTE_PAGA,
            EstadoCobranca.PAGA,
            EstadoCobranca.VENCIDA,
            EstadoCobranca.CANCELADA,
        }
    ),
    EstadoCobranca.PARCIALMENTE_PAGA: frozenset(
        {
            EstadoCobranca.PAGA,
            EstadoCobranca.VENCIDA,
            EstadoCobranca.EM_COBRANCA,
            EstadoCobranca.RENEGOCIADA,
            EstadoCobranca.ESTORNADA,
        }
    ),
    # Aguardando a partir de vencida, em cobrança ou inadimplente só
    # pela emissão tardia de cobrança criada e nunca emitida. O guarda
    # fica em Cobranca.emitir, que recusa reemitir quem já foi emitida.
    EstadoCobranca.VENCIDA: frozenset(
        {
            EstadoCobranca.AGUARDANDO_PAGAMENTO,
            EstadoCobranca.PARCIALMENTE_PAGA,
            EstadoCobranca.PAGA,
            EstadoCobranca.EM_COBRANCA,
            EstadoCobranca.INADIMPLENTE,
            EstadoCobranca.RENEGOCIADA,
            EstadoCobranca.CANCELADA,
        }
    ),
    EstadoCobranca.EM_COBRANCA: frozenset(
        {
            EstadoCobranca.AGUARDANDO_PAGAMENTO,
            EstadoCobranca.PARCIALMENTE_PAGA,
            EstadoCobranca.PAGA,
            EstadoCobranca.INADIMPLENTE,
            EstadoCobranca.RENEGOCIADA,
        }
    ),
    EstadoCobranca.INADIMPLENTE: frozenset(
        {
            EstadoCobranca.AGUARDANDO_PAGAMENTO,
            EstadoCobranca.PARCIALMENTE_PAGA,
            EstadoCobranca.PAGA,
            EstadoCobranca.RENEGOCIADA,
        }
    ),
    EstadoCobranca.RENEGOCIADA: frozenset(
        {
            EstadoCobranca.AGUARDANDO_PAGAMENTO,
            EstadoCobranca.PARCIALMENTE_PAGA,
            EstadoCobranca.PAGA,
            EstadoCobranca.VENCIDA,
        }
    ),
    EstadoCobranca.PAGA: frozenset({EstadoCobranca.ESTORNADA}),
    EstadoCobranca.CANCELADA: frozenset(),
    EstadoCobranca.ESTORNADA: frozenset(),
}

_ESTADOS_QUE_RECEBEM_PAGAMENTO = frozenset(
    {
        EstadoCobranca.AGUARDANDO_PAGAMENTO,
        EstadoCobranca.PARCIALMENTE_PAGA,
        EstadoCobranca.VENCIDA,
        EstadoCobranca.EM_COBRANCA,
        EstadoCobranca.INADIMPLENTE,
        EstadoCobranca.RENEGOCIADA,
    }
)


@dataclass(frozen=True)
class Pagamento:
    id_externo: str
    valor_bruto_centavos: int
    metodo: MetodoPagamento
    data: date
    taxa_centavos: int

    def __post_init__(self) -> None:
        object.__setattr__(
            self, "id_externo", _exigir_texto(self.id_externo, "id_externo")
        )
        if (
            not isinstance(self.valor_bruto_centavos, int)
            or isinstance(self.valor_bruto_centavos, bool)
            or self.valor_bruto_centavos <= 0
        ):
            raise ValueError("valor do pagamento deve ser inteiro positivo")
        if not isinstance(self.metodo, MetodoPagamento):
            raise ValueError("metodo deve ser MetodoPagamento")
        _exigir_data(self.data, "data do pagamento")
        _exigir_nao_negativo(self.taxa_centavos, "taxa_centavos")

    @property
    def valor_liquido_centavos(self) -> int:
        return self.valor_bruto_centavos - self.taxa_centavos

    def to_dict(self) -> dict:
        return {
            "id_externo": self.id_externo,
            "valor_bruto_centavos": self.valor_bruto_centavos,
            "metodo": self.metodo.value,
            "data": self.data.isoformat(),
            "taxa_centavos": self.taxa_centavos,
        }

    como_dict = to_dict

    @classmethod
    def from_dict(cls, dados: object) -> "Pagamento":
        mapa = _exigir_mapa_dict(
            dados, "pagamento",
            ("id_externo", "valor_bruto_centavos", "metodo", "data",
             "taxa_centavos"),
        )
        return cls(
            id_externo=_texto_dict(mapa, "id_externo"),
            valor_bruto_centavos=_int_dict(mapa, "valor_bruto_centavos"),
            metodo=_enum_dict(mapa, "metodo", MetodoPagamento),
            data=_data_dict(mapa, "data"),
            taxa_centavos=_int_dict(mapa, "taxa_centavos"),
        )

    de_dict = from_dict


@dataclass(frozen=True)
class Provisoes:
    """Conta do dinheiro recebido: taxa, imposto, reserva e disponível.

    Imposto incide sobre o bruto recebido até o valor da cobrança.
    Reserva incide sobre o líquido depois de taxa e imposto.
    """

    bruto_recebido_centavos: int
    taxas_centavos: int
    imposto_centavos: int
    reserva_centavos: int
    disponivel_centavos: int

    def to_dict(self) -> dict:
        return {
            "bruto_recebido_centavos": self.bruto_recebido_centavos,
            "taxas_centavos": self.taxas_centavos,
            "imposto_centavos": self.imposto_centavos,
            "reserva_centavos": self.reserva_centavos,
            "disponivel_centavos": self.disponivel_centavos,
        }

    como_dict = to_dict

    @classmethod
    def from_dict(cls, dados: object) -> "Provisoes":
        campos = (
            "bruto_recebido_centavos", "taxas_centavos", "imposto_centavos",
            "reserva_centavos", "disponivel_centavos",
        )
        mapa = _exigir_mapa_dict(dados, "provisões", campos)
        return cls(**{c: _int_dict(mapa, c) for c in campos})

    de_dict = from_dict


@dataclass(frozen=True)
class HistoricoCobranca:
    de: EstadoCobranca
    para: EstadoCobranca
    data: date
    motivo: str

    def to_dict(self) -> dict:
        return {
            "de": self.de.value,
            "para": self.para.value,
            "data": self.data.isoformat(),
            "motivo": self.motivo,
        }

    como_dict = to_dict

    @classmethod
    def from_dict(cls, dados: object) -> "HistoricoCobranca":
        mapa = _exigir_mapa_dict(
            dados, "histórico de cobrança", ("de", "para", "data", "motivo")
        )
        return cls(
            de=_enum_dict(mapa, "de", EstadoCobranca),
            para=_enum_dict(mapa, "para", EstadoCobranca),
            data=_data_dict(mapa, "data"),
            motivo=_texto_dict(mapa, "motivo"),
        )

    de_dict = from_dict


class Cobranca:
    """Cobrança de um cliente, nascida da oferta vigente na emissão.

    Construção direta também é amarrada à fonte: sem fonte informada,
    manda a fonte oficial viva lida na construção. Fonte diferente da
    oficial só entra publicada em ``registro_fonte``, com
    ``hash_esperado`` opcional. Valor fora da oferta e do downsell só
    entra com exceção aprovada explícita, que é consumida aqui, uma
    única vez, dentro da validade.

    O retrato é imutável: valor, cliente, oferta, emissão, método,
    configuração, fonte, versão, hash, origem do preço e exceção não
    mudam depois da construção, nem por atribuição direta. Estado,
    vencimento, nota, pagamentos e histórico só mudam pelos métodos
    da máquina de estados. Mudança posterior de fonte ou de oferta não
    altera cobrança já emitida.
    """

    _NOTA_STATUS = frozenset(
        {"nao_emitida", "pendente_emissao", "emitida", "a_cancelar"}
    )

    def __setattr__(self, nome: str, valor: object) -> None:
        if getattr(self, "_inicializada", False):
            raise AttributeError(
                f"{nome} da cobrança é imutável ou controlado pela "
                "máquina de estados, use os métodos da Cobranca"
            )
        object.__setattr__(self, nome, valor)

    def __delattr__(self, nome: str) -> None:
        if getattr(self, "_inicializada", False):
            raise AttributeError(
                f"{nome} da cobrança é imutável e não pode ser apagado"
            )
        object.__delattr__(self, nome)

    def __init__(
        self,
        cobranca_id: str,
        cliente_id: str,
        oferta_nome: str,
        valor_centavos: int,
        data_emissao: date,
        vencimento: date,
        metodo_preferido: MetodoPagamento,
        config: ConfigCobranca | None = None,
        fonte: FonteUnica | None = None,
        excecao_aprovada: ExcecaoPrecoAprovada | None = None,
        registro_fonte: FonteRegistry | None = None,
        hash_esperado: str | None = None,
    ) -> None:
        self._inicializada = False
        cobranca_id = _exigir_texto(cobranca_id, "cobranca_id")
        cliente_id = _exigir_texto(cliente_id, "cliente_id")
        oferta_nome = _exigir_texto(oferta_nome, "oferta_nome")
        _exigir_data(data_emissao, "data_emissao")
        _exigir_data(vencimento, "vencimento")
        if vencimento < data_emissao:
            raise ValueError("vencimento não pode ser antes da emissão")
        if not isinstance(metodo_preferido, MetodoPagamento):
            raise ValueError("metodo_preferido deve ser MetodoPagamento")
        if config is not None and not isinstance(config, ConfigCobranca):
            raise ValueError("config deve ser ConfigCobranca")
        fonte_resolvida = _resolver_fonte(fonte, registro_fonte, hash_esperado)
        preco_origem = _validar_preco(
            valor_centavos,
            fonte_resolvida,
            excecao_aprovada,
            data_referencia=data_emissao,
            cliente_id=cliente_id,
        )
        _exigir_nome_fora_de_apelido_preco(oferta_nome, preco_origem)
        self.cobranca_id = cobranca_id
        self.cliente_id = cliente_id
        self.oferta_nome = oferta_nome
        self.valor_centavos = valor_centavos
        self.data_emissao = data_emissao
        self.vencimento = vencimento
        self.metodo_preferido = metodo_preferido
        self.config = config or ConfigCobranca()
        self.fonte = fonte_resolvida
        self.excecao_aprovada = excecao_aprovada
        self.preco_origem = preco_origem
        self.fonte_versao = fonte_resolvida.versao
        self.fonte_hash = fonte_resolvida.hash()
        self.estado = EstadoCobranca.CRIADA
        self.emitida_em: date | None = None
        self._pagamentos: list[Pagamento] = []
        self.nota_status = "nao_emitida"
        self.nota_numero: str | None = None
        self._historico: list[HistoricoCobranca] = []
        self._auditoria: list[dict] = []
        # Consumo por último, só com tudo validado: cobrança que falha
        # na construção não queima a exceção de uso único.
        if preco_origem == "excecao_aprovada":
            excecao_aprovada.consumir(
                cobranca_id, data_emissao, cliente_id=cliente_id
            )
        object.__setattr__(self, "_inicializada", True)

    @classmethod
    def criar_de_oferta(
        cls,
        cobranca_id: str,
        cliente_id: str,
        oferta: OfertaVigente,
        data_emissao: date,
        vencimento: date,
        metodo_preferido: MetodoPagamento = MetodoPagamento.PIX,
        config: ConfigCobranca | None = None,
        fonte: FonteUnica | None = None,
        excecao_aprovada: ExcecaoPrecoAprovada | None = None,
        registro_fonte: FonteRegistry | None = None,
        hash_esperado: str | None = None,
    ) -> "Cobranca":
        """Lê a oferta vigente e grava o retrato de nome, valor e fonte.

        Fonte, registro, hash e exceção vêm da oferta, salvo
        sobrescrita explícita aqui. O preço é reconferido contra a
        fonte resolvida na construção, e a exceção, quando é a origem
        do preço, é consumida nesta cobrança.
        """
        if not isinstance(oferta, OfertaVigente):
            raise ValueError("oferta deve ser OfertaVigente")
        if not oferta.vigente_em(data_emissao):
            raise ValueError(
                f"oferta {oferta.nome!r} não está vigente em {data_emissao.isoformat()}"
            )
        return cls(
            cobranca_id=cobranca_id,
            cliente_id=cliente_id,
            oferta_nome=oferta.nome,
            valor_centavos=oferta.valor_centavos,
            data_emissao=data_emissao,
            vencimento=vencimento,
            metodo_preferido=metodo_preferido,
            config=config,
            fonte=fonte if fonte is not None else oferta.fonte,
            excecao_aprovada=(
                excecao_aprovada
                if excecao_aprovada is not None
                else oferta.excecao_aprovada
            ),
            registro_fonte=(
                registro_fonte
                if registro_fonte is not None
                else oferta.registro_fonte
            ),
            hash_esperado=(
                hash_esperado
                if hash_esperado is not None
                else oferta.hash_esperado
            ),
        )

    @property
    def pagamentos(self) -> tuple[Pagamento, ...]:
        return tuple(self._pagamentos)

    @property
    def historico(self) -> tuple[HistoricoCobranca, ...]:
        return tuple(self._historico)

    @property
    def auditoria(self) -> tuple[dict, ...]:
        """Atos com ator de sessão: pagamento, cancelamento, estorno, nota."""
        return tuple(dict(e) for e in self._auditoria)

    def _auditar(self, acao: str, ator, data: date, detalhe: str) -> None:
        self._auditoria.append({
            "acao": acao,
            "ator": ator.email,
            "ator_tenant_id": ator.tenant_id,
            "ator_usuario_id": ator.usuario_id,
            "data": data.isoformat(),
            "detalhe": detalhe,
        })

    # Totais ------------------------------------------------------------
    @property
    def total_pago_bruto_centavos(self) -> int:
        return sum(p.valor_bruto_centavos for p in self._pagamentos)

    @property
    def total_taxas_centavos(self) -> int:
        return sum(p.taxa_centavos for p in self._pagamentos)

    @property
    def total_liquido_centavos(self) -> int:
        return self.total_pago_bruto_centavos - self.total_taxas_centavos

    @property
    def saldo_devedor_centavos(self) -> int:
        return max(self.valor_centavos - self.total_pago_bruto_centavos, 0)

    @property
    def excedente_centavos(self) -> int:
        """Pago acima do valor da cobrança, vira crédito do cliente."""
        return max(self.total_pago_bruto_centavos - self.valor_centavos, 0)

    @property
    def quitada(self) -> bool:
        return self.saldo_devedor_centavos == 0 and bool(self._pagamentos)

    def provisoes(self) -> Provisoes:
        bruto = min(self.total_pago_bruto_centavos, self.valor_centavos)
        imposto = _bps_de(bruto, self.config.aliquota_imposto_bps)
        liquido = bruto - self.total_taxas_centavos - imposto
        reserva = _bps_de(max(liquido, 0), self.config.reserva_bps)
        return Provisoes(
            bruto_recebido_centavos=bruto,
            taxas_centavos=self.total_taxas_centavos,
            imposto_centavos=imposto,
            reserva_centavos=reserva,
            disponivel_centavos=liquido - reserva,
        )

    # Máquina de estados --------------------------------------------------
    def _mudar_estado(self, novo: EstadoCobranca, data: date, motivo: str) -> None:
        if novo is self.estado:
            return
        if novo not in TRANSICOES_COBRANCA[self.estado]:
            raise TransicaoInvalida(
                f"cobrança não vai de {self.estado.value} para {novo.value}"
            )
        self._historico.append(
            HistoricoCobranca(de=self.estado, para=novo, data=data, motivo=motivo)
        )
        object.__setattr__(self, "estado", novo)

    def emitir(self, data: date) -> None:
        """Emite a cobrança ao cliente, mesmo criada e já vencida.

        Criada que venceu sem emissão, e já andou pela régua para
        vencida, em cobrança ou inadimplente, emite normalmente e
        passa a aguardar pagamento. A régua volta a andar na próxima
        atualização por data. Cobrança já emitida não reemite, e
        renegociada emite de novo para o novo vencimento.
        """
        _exigir_data(data, "data de emissão ao cliente")
        if data < self.data_emissao:
            raise ValueError("emissão ao cliente antes da data de emissão")
        if (
            self.emitida_em is None
            and self.estado is EstadoCobranca.PARCIALMENTE_PAGA
        ):
            object.__setattr__(self, "emitida_em", data)
            return
        nunca_emitida = self.emitida_em is None and self.estado in (
            EstadoCobranca.VENCIDA,
            EstadoCobranca.EM_COBRANCA,
            EstadoCobranca.INADIMPLENTE,
        )
        if self.estado not in (
            EstadoCobranca.CRIADA,
            EstadoCobranca.RENEGOCIADA,
        ) and not nunca_emitida:
            raise TransicaoInvalida(
                f"cobrança em {self.estado.value} não emite"
                + (" de novo, já foi emitida" if self.emitida_em else "")
            )
        self._mudar_estado(
            EstadoCobranca.AGUARDANDO_PAGAMENTO, data, "cobrança emitida ao cliente"
        )
        object.__setattr__(self, "emitida_em", data)

    def registrar_pagamento(
        self,
        id_externo: str,
        valor_centavos: int,
        metodo: MetodoPagamento,
        data: date,
        *,
        ator: object = None,
    ) -> Pagamento:
        """Registra pagamento, só com ator de sessão validada.

        Permissão escrever no banco canônico. Sem ator, com nome em
        texto livre ou sessão de banco fabricado, recusa e nada grava.
        """
        ator_validado = _exigir_ator_cobranca(ator, "escrever")
        id_externo = _exigir_texto(id_externo, "id_externo")
        if (
            not isinstance(valor_centavos, int)
            or isinstance(valor_centavos, bool)
            or valor_centavos <= 0
        ):
            raise ValueError("valor do pagamento deve ser inteiro positivo, em centavos")
        if not isinstance(metodo, MetodoPagamento):
            raise ValueError("metodo deve ser MetodoPagamento")
        _exigir_data(data, "data do pagamento")
        if data < self.data_emissao:
            raise ValueError("pagamento antes da data de emissão da cobrança")
        if any(p.id_externo == id_externo for p in self._pagamentos):
            raise PagamentoDuplicado(
                f"pagamento {id_externo!r} já registrado nesta cobrança"
            )
        if self.estado not in _ESTADOS_QUE_RECEBEM_PAGAMENTO:
            raise TransicaoInvalida(
                f"cobrança em {self.estado.value} não recebe pagamento"
            )
        pagamento = Pagamento(
            id_externo=id_externo,
            valor_bruto_centavos=valor_centavos,
            metodo=metodo,
            data=data,
            taxa_centavos=self.config.taxa_de(metodo).calcular(valor_centavos),
        )
        self._pagamentos.append(pagamento)
        if self.quitada:
            self._mudar_estado(
                EstadoCobranca.PAGA, data,
                f"pagamento quitou a cobrança, ator {ator_validado.email}")
            if self.config.emitir_nota_ao_quitar and self.nota_status == "nao_emitida":
                object.__setattr__(self, "nota_status", "pendente_emissao")
        else:
            self._mudar_estado(
                EstadoCobranca.PARCIALMENTE_PAGA, data,
                f"pagamento parcial registrado, ator {ator_validado.email}"
            )
        self._auditar("pagamento", ator_validado, data,
                      f"{id_externo} {valor_centavos} centavos")
        return pagamento

    def atualizar_por_data(self, hoje: date) -> EstadoCobranca:
        """Régua de vencimento: vencida, em cobrança, inadimplente.

        Anda de qualquer estado aberto, inclusive criada vencida sem
        emissão registrada e renegociada vencida de novo, passo a passo
        para o histórico contar a história toda. Nunca regride estado.
        """
        _exigir_data(hoje, "hoje")
        if self.estado in (EstadoCobranca.PAGA, EstadoCobranca.CANCELADA, EstadoCobranca.ESTORNADA):
            return self.estado
        dias_atraso = (hoje - self.vencimento).days
        if dias_atraso <= 0:
            return self.estado
        if dias_atraso > self.config.dias_para_inadimplente:
            alvo = EstadoCobranca.INADIMPLENTE
        elif dias_atraso > self.config.dias_para_regua:
            alvo = EstadoCobranca.EM_COBRANCA
        else:
            alvo = EstadoCobranca.VENCIDA
        # A régua anda passo a passo para o histórico contar a história toda.
        caminho = [
            EstadoCobranca.VENCIDA,
            EstadoCobranca.EM_COBRANCA,
            EstadoCobranca.INADIMPLENTE,
        ]
        for passo in caminho[: caminho.index(alvo) + 1]:
            if passo in TRANSICOES_COBRANCA[self.estado]:
                self._mudar_estado(
                    passo, hoje, f"régua de vencimento, {dias_atraso} dias"
                )
            if self.estado is alvo:
                break
        return self.estado

    def renegociar(self, novo_vencimento: date, hoje: date, motivo: str) -> None:
        _exigir_texto(motivo, "motivo")
        _exigir_data(novo_vencimento, "novo_vencimento")
        _exigir_data(hoje, "hoje")
        if novo_vencimento <= hoje:
            raise ValueError("novo vencimento da renegociação deve ser futuro")
        self._mudar_estado(EstadoCobranca.RENEGOCIADA, hoje, motivo.strip())
        object.__setattr__(self, "vencimento", novo_vencimento)

    def cancelar(self, data: date, motivo: str, *,
                 ator: object = None) -> None:
        """Cancela, só com ator de sessão validada, permissão aprovar."""
        ator_validado = _exigir_ator_cobranca(ator, "aprovar")
        _exigir_texto(motivo, "motivo")
        _exigir_data(data, "data")
        if self._pagamentos:
            raise TransicaoInvalida("cobrança com pagamento não cancela, estorna")
        self._mudar_estado(
            EstadoCobranca.CANCELADA, data,
            f"{motivo.strip()}, ator {ator_validado.email}")
        self._auditar("cancelamento", ator_validado, data, motivo.strip())

    def estornar(self, data: date, motivo: str, *,
                 ator: object = None) -> None:
        """Estorna, só com ator de sessão validada, permissão aprovar."""
        ator_validado = _exigir_ator_cobranca(ator, "aprovar")
        _exigir_texto(motivo, "motivo")
        _exigir_data(data, "data")
        self._mudar_estado(
            EstadoCobranca.ESTORNADA, data,
            f"{motivo.strip()}, ator {ator_validado.email}")
        self._auditar("estorno", ator_validado, data, motivo.strip())
        if self.nota_status == "emitida":
            object.__setattr__(self, "nota_status", "a_cancelar")
        elif self.nota_status == "pendente_emissao":
            object.__setattr__(self, "nota_status", "nao_emitida")

    def marcar_nota_emitida(self, numero: str, *,
                            ator: object = None,
                            data: date | None = None) -> None:
        """Marca nota emitida, só com ator validado, permissão aprovar."""
        ator_validado = _exigir_ator_cobranca(ator, "aprovar")
        numero = _exigir_texto(numero, "número da nota")
        if self.nota_status != "pendente_emissao":
            raise TransicaoInvalida(
                f"nota em {self.nota_status} não pode ser marcada como emitida"
            )
        object.__setattr__(self, "nota_status", "emitida")
        object.__setattr__(self, "nota_numero", numero)
        self._auditar("nota_emitida", ator_validado,
                      data or date.today(), numero)

    # Serialização --------------------------------------------------------
    def to_dict(self) -> dict:
        """Retrato completo e serializável da cobrança, pronto para JSON."""
        return {
            "cobranca_id": self.cobranca_id,
            "cliente_id": self.cliente_id,
            "oferta_nome": self.oferta_nome,
            "valor_centavos": self.valor_centavos,
            "data_emissao": self.data_emissao.isoformat(),
            "vencimento": self.vencimento.isoformat(),
            "metodo_preferido": self.metodo_preferido.value,
            "config": self.config.to_dict(),
            "fonte": _fonte_para_dict(self.fonte),
            "fonte_versao": self.fonte_versao,
            "fonte_hash": self.fonte_hash,
            "preco_origem": self.preco_origem,
            "excecao_aprovada": (
                self.excecao_aprovada.to_dict()
                if self.excecao_aprovada else None
            ),
            "estado": self.estado.value,
            "emitida_em": self.emitida_em.isoformat() if self.emitida_em else None,
            "pagamentos": [p.to_dict() for p in self._pagamentos],
            "nota_status": self.nota_status,
            "nota_numero": self.nota_numero,
            "historico": [h.to_dict() for h in self._historico],
            "auditoria": [dict(e) for e in self._auditoria],
        }

    como_dict = to_dict

    @classmethod
    def from_dict(
        cls,
        dados: object,
        registro_aprovacoes: RegistroAprovacoesPreco | None = None,
    ) -> "Cobranca":
        """Restaura a cobrança gravada, conferindo o retrato inteiro.

        Restauração não é emissão nova: não consome exceção de novo e
        não reconfere o preço contra a fonte oficial de hoje. O que
        ela confere é a prova gravada, hash da fonte batendo com a
        fonte serializada, origem do preço batendo com fonte ou
        exceção, exceção de uso único já marcada nesta cobrança,
        histórico encadeado desde criada até o estado gravado,
        pagamentos sem id repetido e nota coerente. Divergência em
        qualquer ponto recusa a restauração.
        """
        mapa = _exigir_mapa_dict(
            dados, "cobrança",
            ("cobranca_id", "cliente_id", "oferta_nome", "valor_centavos",
             "data_emissao", "vencimento", "metodo_preferido", "config",
             "fonte", "fonte_versao", "fonte_hash", "preco_origem",
             "excecao_aprovada", "estado", "emitida_em", "pagamentos",
             "nota_status", "nota_numero", "historico"),
            ("auditoria",),
        )
        cobranca_id = _texto_dict(mapa, "cobranca_id")
        cliente_id = _texto_dict(mapa, "cliente_id")
        valor_centavos = _int_dict(mapa, "valor_centavos")
        if valor_centavos <= 0:
            raise ValueError("valor da cobrança deve ser inteiro positivo")
        data_emissao = _data_dict(mapa, "data_emissao")
        vencimento = _data_dict(mapa, "vencimento")
        if vencimento < data_emissao:
            raise ValueError("vencimento não pode ser antes da emissão")
        fonte = _fonte_de_dict(mapa["fonte"])
        fonte_hash = _texto_dict(mapa, "fonte_hash")
        if fonte.hash() != fonte_hash:
            raise ValueError("hash da fonte diverge da fonte gravada")
        if _int_dict(mapa, "fonte_versao") != fonte.versao:
            raise ValueError("versão da fonte diverge da fonte gravada")
        try:
            canonica = _REGISTRO_FONTE_PADRAO.obter(fonte.versao)
        except KeyError:
            raise ValueError(
                "fonte gravada não é versão do registro canônico, "
                "cobrança fabricada com fonte local não restaura"
            ) from None
        if canonica.hash() != fonte.hash():
            raise ValueError(
                "fonte gravada diverge da versão canônica registrada")
        excecao = (
            ExcecaoPrecoAprovada.from_dict(
                mapa["excecao_aprovada"],
                registro_aprovacoes=registro_aprovacoes,
            )
            if mapa["excecao_aprovada"] is not None else None
        )
        if excecao is not None and excecao.valor_centavos != valor_centavos:
            raise ValueError("exceção gravada é para outro valor")
        if valor_centavos == fonte.oferta_centavos:
            origem_esperada = "oferta_fonte"
        elif valor_centavos == fonte.downsell_centavos:
            origem_esperada = "downsell_fonte"
        elif excecao is not None:
            origem_esperada = "excecao_aprovada"
        else:
            raise ValueError("preço gravado fora da fonte e sem exceção")
        if _texto_dict(mapa, "preco_origem") != origem_esperada:
            raise ValueError("origem do preço diverge da fonte gravada")
        if origem_esperada == "excecao_aprovada":
            if excecao.usada_em_cobranca_id != cobranca_id:
                raise ValueError(
                    "exceção de uso único sem marca de uso nesta cobrança"
                )
            if excecao.usada_em != data_emissao:
                raise ValueError("uso da exceção diverge da data de emissão")
            if excecao.cliente_id != cliente_id:
                raise ValueError(
                    "exceção gravada sem este cliente nomeado")
            if excecao.aprovador_tenant_id is None:
                raise ValueError(
                    "exceção gravada sem identidade do aprovador "
                    "da sessão canônica não restaura")
            # Cobrança restaurada é prova do uso: grava a aprovação
            # como usada no registro e no índice do processo, para
            # clone serializado da exceção não reusar depois da volta.
            # Retrato antigo sem aprovacao_id ganha id derivado da
            # cobrança, e o clone sem id continua barrado por não ter
            # aprovação registrada.
            if excecao.aprovacao_id is None:
                object.__setattr__(
                    excecao, "aprovacao_id", f"restaurada:{cobranca_id}"
                )
            _indexar_aprovacao(excecao)
            registro = registro_aprovacoes or _REGISTRO_APROVACOES_PADRAO
            with registro._trava:
                if excecao.aprovacao_id not in registro._aprovacoes:
                    object.__setattr__(excecao, "_registro", registro)
                    registro._aprovacoes[excecao.aprovacao_id] = excecao
        estado = _enum_dict(mapa, "estado", EstadoCobranca)
        emitida_em = _data_ou_none_dict(mapa, "emitida_em")
        if emitida_em is not None and emitida_em < data_emissao:
            raise ValueError("emissão ao cliente antes da data de emissão")
        if estado is EstadoCobranca.CRIADA and emitida_em is not None:
            raise ValueError("cobrança criada não tem emissão ao cliente")
        if estado is EstadoCobranca.AGUARDANDO_PAGAMENTO and emitida_em is None:
            raise ValueError("cobrança aguardando pagamento exige emissão")
        pagamentos = [
            Pagamento.from_dict(item)
            for item in _lista_dict(mapa, "pagamentos")
        ]
        ids = [p.id_externo for p in pagamentos]
        if len(ids) != len(set(ids)):
            raise PagamentoDuplicado("pagamento repetido na cobrança gravada")
        total_pago = sum(p.valor_bruto_centavos for p in pagamentos)
        if estado is EstadoCobranca.CRIADA and pagamentos:
            raise ValueError("cobrança criada não tem pagamento")
        if estado is EstadoCobranca.PAGA and total_pago < valor_centavos:
            raise ValueError("cobrança paga sem pagamento que quite o valor")
        if estado is EstadoCobranca.PARCIALMENTE_PAGA and not (
            pagamentos and total_pago < valor_centavos
        ):
            raise ValueError("cobrança parcialmente paga incoerente")
        if estado is EstadoCobranca.CANCELADA and pagamentos:
            raise ValueError("cobrança cancelada não tem pagamento")
        nota_status = _texto_dict(mapa, "nota_status")
        if nota_status not in cls._NOTA_STATUS:
            raise ValueError(f"nota_status inválido: {nota_status!r}")
        nota_numero = _texto_ou_none_dict(mapa, "nota_numero")
        if nota_status in ("emitida", "a_cancelar") and nota_numero is None:
            raise ValueError("nota emitida exige número")
        if nota_status in ("nao_emitida", "pendente_emissao") and nota_numero:
            raise ValueError("nota não emitida não tem número")
        historico = [
            HistoricoCobranca.from_dict(item)
            for item in _lista_dict(mapa, "historico")
        ]
        esperado = EstadoCobranca.CRIADA
        for passo in historico:
            if passo.de is not esperado:
                raise ValueError("histórico da cobrança quebrado")
            if passo.para not in TRANSICOES_COBRANCA[passo.de]:
                raise ValueError(
                    "histórico da cobrança com transição não permitida: "
                    f"{passo.de.value} para {passo.para.value}"
                )
            esperado = passo.para
        if esperado is not estado:
            raise ValueError("estado da cobrança diverge do histórico gravado")
        auditoria = []
        for item in _lista_dict(mapa, "auditoria") \
                if "auditoria" in mapa else []:
            entrada = _exigir_mapa_dict(
                item, "auditoria da cobrança",
                ("acao", "ator", "data", "detalhe"),
                ("ator_tenant_id", "ator_usuario_id"))
            if entrada["acao"] not in (
                    "pagamento", "cancelamento", "estorno",
                    "nota_emitida"):
                raise ValueError(
                    f"ação de auditoria fora do catálogo: {entrada['acao']!r}")
            _texto_dict(entrada, "ator")
            _data_dict(entrada, "data")
            _texto_dict(entrada, "detalhe")
            auditoria.append(dict(entrada))

        cobranca = cls.__new__(cls)
        object.__setattr__(cobranca, "_inicializada", False)
        campos = {
            "cobranca_id": cobranca_id,
            "cliente_id": cliente_id,
            "oferta_nome": _exigir_nome_fora_de_apelido_preco(
                _texto_dict(mapa, "oferta_nome"), origem_esperada),
            "valor_centavos": valor_centavos,
            "data_emissao": data_emissao,
            "vencimento": vencimento,
            "metodo_preferido": _enum_dict(
                mapa, "metodo_preferido", MetodoPagamento
            ),
            "config": ConfigCobranca.from_dict(mapa["config"]),
            "fonte": fonte,
            "excecao_aprovada": excecao,
            "preco_origem": origem_esperada,
            "fonte_versao": fonte.versao,
            "fonte_hash": fonte_hash,
            "estado": estado,
            "emitida_em": emitida_em,
            "_pagamentos": pagamentos,
            "nota_status": nota_status,
            "nota_numero": nota_numero,
            "_historico": historico,
            "_auditoria": auditoria,
        }
        for nome, valor in campos.items():
            object.__setattr__(cobranca, nome, valor)
        object.__setattr__(cobranca, "_inicializada", True)
        return cobranca

    de_dict = from_dict


@dataclass(frozen=True)
class LancamentoExtrato:
    """Linha do extrato do provedor ou do banco, para reconciliar."""

    id_externo: str
    valor_centavos: int
    metodo: MetodoPagamento
    data: date

    def to_dict(self) -> dict:
        return {
            "id_externo": self.id_externo,
            "valor_centavos": self.valor_centavos,
            "metodo": self.metodo.value,
            "data": self.data.isoformat(),
        }

    como_dict = to_dict

    @classmethod
    def from_dict(cls, dados: object) -> "LancamentoExtrato":
        mapa = _exigir_mapa_dict(
            dados, "lançamento de extrato",
            ("id_externo", "valor_centavos", "metodo", "data"),
        )
        return cls(
            id_externo=_texto_dict(mapa, "id_externo"),
            valor_centavos=_int_dict(mapa, "valor_centavos"),
            metodo=_enum_dict(mapa, "metodo", MetodoPagamento),
            data=_data_dict(mapa, "data"),
        )

    de_dict = from_dict


@dataclass(frozen=True)
class Divergencia:
    id_externo: str
    campo: str
    esperado: str
    encontrado: str

    def to_dict(self) -> dict:
        return {
            "id_externo": self.id_externo,
            "campo": self.campo,
            "esperado": self.esperado,
            "encontrado": self.encontrado,
        }

    como_dict = to_dict

    @classmethod
    def from_dict(cls, dados: object) -> "Divergencia":
        campos = ("id_externo", "campo", "esperado", "encontrado")
        mapa = _exigir_mapa_dict(dados, "divergência", campos)
        return cls(**{c: _texto_dict(mapa, c) for c in campos})

    de_dict = from_dict


@dataclass(frozen=True)
class ResultadoReconciliacao:
    conciliados: tuple[str, ...]
    divergencias: tuple[Divergencia, ...]
    faltantes_no_extrato: tuple[str, ...]
    desconhecidos_no_extrato: tuple[str, ...]

    @property
    def fechou(self) -> bool:
        return not (
            self.divergencias or self.faltantes_no_extrato or self.desconhecidos_no_extrato
        )

    def to_dict(self) -> dict:
        return {
            "conciliados": list(self.conciliados),
            "divergencias": [d.to_dict() for d in self.divergencias],
            "faltantes_no_extrato": list(self.faltantes_no_extrato),
            "desconhecidos_no_extrato": list(self.desconhecidos_no_extrato),
        }

    como_dict = to_dict

    @classmethod
    def from_dict(cls, dados: object) -> "ResultadoReconciliacao":
        mapa = _exigir_mapa_dict(
            dados, "resultado de reconciliação",
            ("conciliados", "divergencias", "faltantes_no_extrato",
             "desconhecidos_no_extrato"),
        )

        def textos(campo: str) -> tuple[str, ...]:
            valores = _lista_dict(mapa, campo)
            return tuple(_exigir_texto(v, campo) for v in valores)

        return cls(
            conciliados=textos("conciliados"),
            divergencias=tuple(
                Divergencia.from_dict(d)
                for d in _lista_dict(mapa, "divergencias")
            ),
            faltantes_no_extrato=textos("faltantes_no_extrato"),
            desconhecidos_no_extrato=textos("desconhecidos_no_extrato"),
        )

    de_dict = from_dict


def reconciliar(
    cobrancas: list[Cobranca], extrato: list[LancamentoExtrato]
) -> ResultadoReconciliacao:
    """Reconcilia pagamentos registrados contra o extrato, por id externo.

    Casa valor bruto e método. O que não casa vira divergência nomeada,
    pagamento sem extrato e extrato sem pagamento aparecem separados.
    """
    pagamentos: dict[str, Pagamento] = {}
    for cobranca in cobrancas:
        for pagamento in cobranca.pagamentos:
            if pagamento.id_externo in pagamentos:
                raise PagamentoDuplicado(
                    f"id externo {pagamento.id_externo!r} em mais de uma cobrança"
                )
            pagamentos[pagamento.id_externo] = pagamento

    ids_extrato = [linha.id_externo for linha in extrato]
    if len(ids_extrato) != len(set(ids_extrato)):
        raise ValueError("extrato com id externo duplicado, conferir a origem")

    conciliados: list[str] = []
    divergencias: list[Divergencia] = []
    desconhecidos: list[str] = []
    for linha in extrato:
        pagamento = pagamentos.get(linha.id_externo)
        if pagamento is None:
            desconhecidos.append(linha.id_externo)
            continue
        casou = True
        if linha.valor_centavos != pagamento.valor_bruto_centavos:
            divergencias.append(
                Divergencia(
                    id_externo=linha.id_externo,
                    campo="valor",
                    esperado=str(pagamento.valor_bruto_centavos),
                    encontrado=str(linha.valor_centavos),
                )
            )
            casou = False
        if linha.metodo is not pagamento.metodo:
            divergencias.append(
                Divergencia(
                    id_externo=linha.id_externo,
                    campo="metodo",
                    esperado=pagamento.metodo.value,
                    encontrado=linha.metodo.value,
                )
            )
            casou = False
        if casou:
            conciliados.append(linha.id_externo)

    faltantes = [pid for pid in pagamentos if pid not in set(ids_extrato)]
    return ResultadoReconciliacao(
        conciliados=tuple(sorted(conciliados)),
        divergencias=tuple(divergencias),
        faltantes_no_extrato=tuple(sorted(faltantes)),
        desconhecidos_no_extrato=tuple(sorted(desconhecidos)),
    )
