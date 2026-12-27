"""Integração e persistência comum do ecossistema Nyroh.

Guarda estado estruturado por tenant, cliente e frente em SQLite, com
idempotência, versão esperada e leitura posterior. Não chama provedor
externo.

Autorização, volta 3: nenhuma operação aceita contexto solto como
prova. Toda operação exige token de sessão válido do núcleo, e
tenant, ator e papel são derivados da sessão gravada no banco do
núcleo, nunca do que quem chama alega. ``ContextoAcesso`` continua
existindo como retrato derivado e como alegação opcional a conferir:
contexto que diverge da sessão, em tenant, ator, papel ou cliente,
é contexto forjado e barra com ``PermissionError``. Sem token, com
token inválido, expirado, revogado ou de outro tenant, nada lê nem
grava.
"""
from __future__ import annotations

import hashlib
import json
import re
import math
import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

try:  # pacote nyroh_core
    from . import dinheiro, entrega, nucleo
    from .fonte_supervisor import (
        Cerebros, FonteRegistry, _canonico_protegido,
        _normalizar_chave, fonte_padrao)
except ImportError:  # módulo solto, fora do pacote
    import dinheiro  # type: ignore
    import entrega  # type: ignore
    import nucleo  # type: ignore
    from fonte_supervisor import (  # type: ignore
        Cerebros, FonteRegistry, _canonico_protegido,
        _normalizar_chave, fonte_padrao)

__all__ = [
    "FRENTES",
    "PAPEIS",
    "MAPA_PAPEIS_NUCLEO",
    "ContextoAcesso",
    "RegistroEstado",
    "EstadoEcossistema",
    "ConflitoVersao",
    "ConflitoIdempotencia",
    "salvar_fonte",
    "carregar_fonte",
    "salvar_cerebros",
    "carregar_cerebros",
    "CAMPOS_POR_FRENTE",
    "TIPOS_EVENTO_POR_FRENTE",
    "VALIDADORES_FRENTE",
    "CHAVES_NOMEADAS_FRENTE",
    "registrar_validador_frente",
    "ADAPTADORES_DOMINIO",
]

FRENTES = {
    "fonte", "cerebros", "onboarding", "social", "seo_geo", "trafego",
    "crm", "whatsapp", "suporte", "placar", "retencao", "cobranca",
}

# Papel do nucleo vira papel da integracao. Owner e admin administram,
# member opera, viewer so le. Nao existe papel cliente derivado da
# sessao: cliente_id e particao dentro do tenant, nao identidade.
MAPA_PAPEIS_NUCLEO = {
    "owner": "admin",
    "admin": "admin",
    "member": "operador",
    "viewer": "leitura",
}
PAPEIS = {"admin", "operador", "leitura"}
_PAPEIS_ESCRITA = {"admin", "operador"}


class ConflitoVersao(ValueError):
    """Versao esperada nao bate com a versao gravada."""


class ConflitoIdempotencia(ValueError):
    """Chave de idempotencia repetida com tipo ou payload diferente."""


@dataclass(frozen=True)
class ContextoAcesso:
    """Retrato derivado da sessao do nucleo, nao credencial.

    Construir este objeto nao autoriza nada. Quem autoriza e o
    token de sessao conferido no banco do nucleo, do qual tenant,
    ator e papel sao derivados. Contexto informado junto do token
    precisa bater com o derivado, divergencia e forja e barra.
    """

    tenant_id: str
    ator_id: str
    papel: str
    cliente_id: str | None = None
    tenant_nucleo_id: int | None = None
    usuario_id: int | None = None
    papel_nucleo: str | None = None


@dataclass(frozen=True)
class RegistroEstado:
    tenant_id: str
    cliente_id: str
    frente: str
    chave: str
    versao: int
    dados: dict[str, Any]
    hash: str
    atualizado_em: str
    ator_id: str = ""
    papel: str = ""


def _texto(valor: Any, nome: str) -> str:
    if not isinstance(valor, str) or not valor.strip():
        raise ValueError(f"{nome} deve ser texto nao vazio")
    return valor.strip()


def _frente(valor: Any) -> str:
    frente = _texto(valor, "frente")
    if frente not in FRENTES:
        raise ValueError(f"frente inválida: {frente}")
    return frente


def _validar_dados(dados: Any) -> dict[str, Any]:
    if not isinstance(dados, dict):
        raise ValueError("dados deve ser um dict")

    def conferir(valor: Any, caminho: str) -> None:
        if valor is None or isinstance(valor, (bool, str)):
            return
        if isinstance(valor, int):
            return
        if isinstance(valor, float):
            if not math.isfinite(valor):
                raise ValueError(f"dados com numero nao finito: {caminho}")
            return
        if isinstance(valor, list):
            for indice, item in enumerate(valor):
                conferir(item, f"{caminho}[{indice}]")
            return
        if isinstance(valor, dict):
            for chave, item in valor.items():
                if not isinstance(chave, str) or not chave:
                    raise ValueError(
                        f"dados com chave nao textual: {caminho}")
                conferir(item, f"{caminho}.{chave}")
            return
        raise ValueError(f"dados com tipo nao suportado: {caminho}")

    conferir(dados, "dados")
    # Copia canonica: mutacao externa depois nao alcanca o gravado.
    return json.loads(json.dumps(
        dados, ensure_ascii=False, sort_keys=True, allow_nan=False))


def _canonico(dados: dict[str, Any]) -> str:
    return json.dumps(dados, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), allow_nan=False)


# ---------------------------------------------------------------------------
# Validadores tipados por frente, itens 4 a 13 e fonte e cerebros
# ---------------------------------------------------------------------------
# Registro fechado: cada frente tem catalogo de campos com tipo e
# catalogo de tipos de evento. Campo fora do catalogo, tipo errado,
# status fora do conjunto, particao divergente nos dados e preco fora
# da fonte sem excecao aprovada com sessao recusam a escrita inteira,
# nada grava pela metade. Extensao legitima entra em detalhes ou
# extra, mapa livre sem chave protegida nem particao divergente, ou
# registrando validador novo em codigo com registrar_validador_frente.
# Quem chama com dados nao registra validador nem inventa campo.

_CAMPOS_COMUNS = {
    "v": "qualquer", "schema_versao": "inteiro_positivo",
    "tipo": "texto", "status": "status", "tenant_id": "texto",
    "cliente_id": "texto", "criado_em": "data_iso",
    "atualizado_em": "data_iso", "fonte": "texto", "hash": "texto",
    "nome": "texto", "titulo": "texto", "descricao": "texto",
    "observacoes": "texto", "detalhes": "mapa", "extra": "mapa",
    "nicho_id": "texto", "canal": "texto", "origem": "texto",
    "responsavel": "texto", "email": "email", "telefone": "texto",
    "whatsapp": "texto", "data": "data_iso", "prazo": "data_iso",
    "versao": "inteiro_positivo", "id": "texto",
    "dominio": "texto", "objeto": "mapa",
}

_STATUS_CONHECIDOS = frozenset({
    "ativo", "inativo", "pendente", "em_execucao", "aguardando",
    "aguardando_confirmacao", "bloqueado", "bloqueada", "concluido",
    "concluida", "cancelado", "cancelada", "aprovado", "aprovada",
    "reprovado", "reprovada", "rascunho", "publicado", "publicada",
    "agendado", "agendada", "enviado", "enviada", "recebido",
    "recebida", "lido", "lida", "respondido", "respondida", "quente",
    "frio", "morno", "qualificado", "desqualificado", "novo", "nova",
    "em_andamento", "fechado", "fechada", "aberto", "aberta",
    "vencido", "vencida", "pago", "paga", "inadimplente", "trial",
    "pausado", "pausada", "erro", "falhou", "passou", "vigente",
    "superado", "superada", "revogado", "revogada", "registrado",
    "testado", "auditado", "promovido", "rejeitado", "sincronizado",
    "confirmado", "confirmada", "recusado", "recusada", "expirado",
    "expirada", "substituida", "substituido",
})


def _campos(**especificos: str) -> dict[str, str]:
    return {**_CAMPOS_COMUNS, **especificos}


CAMPOS_POR_FRENTE: dict[str, dict[str, str]] = {
    "fonte": {"versoes": "lista", "atual": "inteiro_positivo",
              "assinaturas": "mapa"},
    "cerebros": {
        "entradas": "lista", "semeadas_da_fonte": "lista_texto",
        "versao_fonte_semeada": "inteiro_ou_nulo",
        "hash_fonte_semeada": "texto_ou_nulo",
    },
    "onboarding": _campos(
        etapa="texto", etapas="lista", checklist="lista",
        servicos="lista_texto", regioes="lista_texto", logo="texto",
        fotos="lista_texto", instagram="texto", google="texto",
        meta="texto", oferta="texto", preco_centavos="centavos",
        valor_centavos="centavos", excecao_aprovacao_id="texto",
        aprovacao_id="texto", inicio_em="data_iso",
        concluido_em="data_iso", progresso="inteiro"),
    "social": _campos(
        rede="texto", formato="texto", legenda="texto", midia="texto",
        midias="lista_texto", publicado_em="data_iso",
        agendado_para="data_iso", alcance="inteiro",
        engajamento="inteiro", link="texto", post_id="texto"),
    "seo_geo": _campos(
        url="texto", urls="lista_texto", palavra_chave="texto",
        palavras_chave="lista_texto", posicao="inteiro",
        impressoes="inteiro", cliques="inteiro", citacoes="inteiro",
        motores="lista_texto", pagina="texto", paginas="lista",
        indexado="booleano", nota="numero", avaliacoes="inteiro"),
    "trafego": _campos(
        campanha="texto", campanhas="lista", conjunto="texto",
        anuncio="texto", criativo="texto", criativos="lista",
        publico="texto", publicos="lista", verba_centavos="centavos",
        gasto_centavos="centavos", impressoes="inteiro",
        cliques="inteiro", conversas="inteiro", leads="inteiro",
        cpl_centavos="centavos", plataforma="texto"),
    "crm": _campos(
        eventos="inteiro", timeline="lista", lead_id="texto",
        etapa_funil="texto", temperatura="texto", proxima_acao="texto",
        ultimo_contato_em="data_iso", reunioes="lista",
        proposta="mapa", notas="lista_texto"),
    "whatsapp": _campos(
        conversa_id="texto", mensagem="texto", mensagens="lista",
        template="texto", janela_24h="booleano",
        ultimo_contato_em="data_iso", intencao="texto",
        opt_in="booleano", numero="texto"),
    "suporte": _campos(
        chamado_id="texto", prioridade="texto", sla_minutos="inteiro",
        primeira_resposta_em="data_iso", resolvido_em="data_iso",
        mensagens="lista", satisfacao="inteiro"),
    "placar": _campos(
        valor="centavos", valor_centavos="centavos",
        receita_centavos="centavos", realizado_centavos="centavos",
        meta_centavos="centavos", vendas="inteiro", clientes="inteiro",
        periodo="texto", inicio="data_iso", fim="data_iso",
        cac_centavos="centavos", ticket_medio_centavos="centavos"),
    "retencao": _campos(
        meses="inteiro", churn="numero", renovacao_em="data_iso",
        ultimo_acesso_em="data_iso", saude="texto", risco="texto",
        acoes="lista", valor_centavos="centavos",
        preco_centavos="centavos", excecao_aprovacao_id="texto",
        aprovacao_id="texto"),
    "cobranca": _campos(
        valor="centavos", valor_centavos="centavos",
        preco_centavos="centavos", oferta_centavos="centavos",
        downsell_centavos="centavos", vencimento="data_iso",
        pago_em="data_iso", metodo="texto", cobranca_id="texto",
        excecao_aprovacao_id="texto", aprovacao_id="texto",
        excecao_aprovada="mapa", ciclo_dias="inteiro",
        tentativas="inteiro", link_pagamento="texto"),
}

TIPOS_EVENTO_POR_FRENTE: dict[str, frozenset[str]] = {
    "fonte": frozenset({
        "publicacao_fonte", "fonte_publicada", "fonte_salva"}),
    "cerebros": frozenset({
        "cerebros_salvos", "entrada_definida", "semeadura_fonte"}),
    "onboarding": frozenset({
        "onboarding_iniciado", "etapa_concluida", "onboarding_concluido",
        "dados_recebidos", "acesso_concedido", "checklist_atualizado"}),
    "social": frozenset({
        "post_publicado", "post_agendado", "story_publicado",
        "reel_publicado", "carrossel_publicado", "comentario_recebido"}),
    "seo_geo": frozenset({
        "pagina_publicada", "indexacao_solicitada", "posicao_medida",
        "citacao_medida", "avaliacao_recebida", "ficha_atualizada"}),
    "trafego": frozenset({
        "campanha_criada", "campanha_pausada", "campanha_ativada",
        "criativo_testado", "verba_ajustada", "lead_gerado",
        "conversa_iniciada"}),
    "crm": frozenset({
        "lead_criado", "lead_qualificado", "etapa_alterada",
        "reuniao_marcada", "reuniao_realizada", "proposta_enviada",
        "nota_registrada", "timeline_registrada"}),
    "whatsapp": frozenset({
        "mensagem_enviada", "mensagem_recebida", "template_enviado",
        "conversa_iniciada", "lead_quente", "opt_in_registrado",
        "opt_out_registrado"}),
    "suporte": frozenset({
        "chamado_aberto", "primeira_resposta", "chamado_resolvido",
        "chamado_reaberto", "sla_estourado", "satisfacao_registrada"}),
    "placar": frozenset({
        "venda", "estorno", "receita_registrada", "meta_definida",
        "placar_atualizado", "cliente_fechado"}),
    "retencao": frozenset({
        "renovacao", "cancelamento", "risco_detectado",
        "acao_retencao", "cliente_reativado", "checkin_realizado"}),
    "cobranca": frozenset({
        "cobranca_emitida", "cobranca_paga", "cobranca_vencida",
        "cobranca_cancelada", "tentativa_cobranca", "excecao_aplicada"}),
}

# Frentes em que preco fora da fonte exige excecao aprovada com sessao.
_FRENTES_PRECO = frozenset({"onboarding", "retencao", "cobranca"})
_CAMPOS_PRECO = frozenset({
    "valor", "valor_centavos", "preco_centavos", "oferta_centavos",
    "downsell_centavos",
})


def _tipo_confere(tipo: str, valor: Any) -> bool:
    if tipo == "qualquer":
        return True
    if tipo == "texto":
        return isinstance(valor, str) and bool(valor.strip())
    if tipo == "texto_ou_nulo":
        return valor is None or isinstance(valor, str)
    if tipo == "email":
        return isinstance(valor, str) and "@" in valor.strip()
    if tipo == "status":
        return isinstance(valor, str) and valor.strip().casefold() \
            in _STATUS_CONHECIDOS
    if tipo == "inteiro":
        return type(valor) is int
    if tipo == "inteiro_positivo":
        return type(valor) is int and valor > 0
    if tipo == "inteiro_ou_nulo":
        return valor is None or type(valor) is int
    if tipo == "centavos":
        return type(valor) is int and valor >= 0
    if tipo == "numero":
        return type(valor) in (int, float)
    if tipo == "booleano":
        return isinstance(valor, bool)
    if tipo == "lista":
        return isinstance(valor, list)
    if tipo == "lista_texto":
        return isinstance(valor, list) and all(
            isinstance(item, str) for item in valor)
    if tipo == "mapa":
        return isinstance(valor, dict)
    if tipo == "data_iso":
        if not isinstance(valor, str):
            return False
        try:
            datetime.fromisoformat(valor.replace("Z", "+00:00"))
        except ValueError:
            return False
        return True
    return False


# Chaves nomeadas de cada frente sao registros com catalogo fechado:
# campo desconhecido nelas nao grava. Chave propria e documento de
# extensao da frente, campos conhecidos continuam tipados e particao,
# preco e status continuam conferidos em qualquer chave.
CHAVES_NOMEADAS_FRENTE = {
    frente: frozenset({frente, "principal", "atual", "estado",
                       "resumo", "registro", "timeline", "checklist"})
    for frente in FRENTES
}


def _validar_campos_frente(frente: str, dados: dict[str, Any],
                           estrito: bool = True) -> None:
    catalogo = CAMPOS_POR_FRENTE[frente]
    desconhecidos = sorted(set(dados) - set(catalogo)) if estrito else []
    if desconhecidos:
        raise ValueError(
            f"campo desconhecido na frente {frente}: {desconhecidos}, "
            "campo fora do catalogo tipado nao grava")
    for campo, valor in dados.items():
        if campo not in catalogo:
            continue
        if not _tipo_confere(catalogo[campo], valor):
            raise ValueError(
                f"campo invalido na frente {frente}: {campo} deve ser "
                f"{catalogo[campo]}")


# Registro de validadores por frente. None e o validador tipado do
# catalogo acima. Codigo pode registrar validador proprio para uma
# frente dos itens 4 a 13, ele roda junto da conferencia de particao
# e preco. Fonte e cerebros nao aceitam validador substituto, a
# forma fechada deles e a que manda.
VALIDADORES_FRENTE: dict[str, Any] = {frente: None for frente in FRENTES}


def registrar_validador_frente(frente: str, validador: Any) -> None:
    """Registra validador tipado de uma frente, em codigo.

    Validador recebe os dados e levanta ValueError para recusar.
    Frente desconhecida e fonte ou cerebros recusam registro.
    """
    frente = _frente(frente)
    if frente in ("fonte", "cerebros"):
        raise ValueError(
            f"frente {frente} tem validador fechado, nao substituivel")
    if not callable(validador):
        raise ValueError("validador de frente deve ser chamavel")
    VALIDADORES_FRENTE[frente] = validador

# Adaptadores de dominio itens 4 a 13, volta 5. Objeto de dominio
# persiste em envelope fechado {"dominio": Classe, "objeto": dict}
# e a escrita e a leitura passam pelo from_dict e to_dict da classe
# dona em entrega ou dinheiro, nunca so pelo catalogo generico de
# campos. Classe fora da frente, campo desconhecido, tipo corrompido,
# forma nao canonica e cliente_id de outra particao recusam.
ADAPTADORES_DOMINIO: dict[str, tuple[type, ...]] = {
    "onboarding": (entrega.OnboardingComercial,),
    "social": (entrega.Pauta, entrega.MetricaSocial),
    "seo_geo": (entrega.ProvaColetada, entrega.ColetaUnicaProvas,
                entrega.RodadaGEO, entrega.PainelPromptsGEO),
    "trafego": (entrega.ContratoCampanha, entrega.MetricasCampanha,
                entrega.Decisao),
    "crm": (entrega.EventoCRM, entrega.TimelineUnica),
    "whatsapp": (entrega.ClassificacaoWhatsApp,),
    "suporte": (entrega.TicketSuporte,),
    "placar": (dinheiro.PlacarUnico, dinheiro.RegistroPlacar,
               dinheiro.LinhaPlacar),
    "retencao": (dinheiro.MaquinaRetencao, dinheiro.HealthResultado,
                 dinheiro.RegistroCoorte, dinheiro.PontoCoorte,
                 dinheiro.TransicaoRetencao),
    "cobranca": (dinheiro.Cobranca, dinheiro.OfertaVigente,
                 dinheiro.ConfigCobranca,
                 dinheiro.ResultadoReconciliacao,
                 dinheiro.LancamentoExtrato),
}


def _classe_dominio(frente: str, nome: Any) -> type:
    for classe in ADAPTADORES_DOMINIO.get(frente, ()):
        if classe.__name__ == nome:
            return classe
    raise ValueError(
        f"dominio {nome!r} nao e adaptador da frente {frente}, "
        "objeto de outra frente nao grava aqui")


def _validar_envelope_dominio(frente: str, dados: dict[str, Any],
                              cliente_id: str) -> Any:
    """Valida envelope pelo from_dict da classe e devolve o objeto.

    Envelope e fechado: so dominio, objeto e particao declarada.
    O objeto precisa voltar do from_dict e serializar de volta
    identico ao gravado, forma canonica, para dict fabricado ou
    normalizado em silencio nao persistir como se fosse dominio.
    """
    extras = sorted(set(dados) - {"dominio", "objeto", "tenant_id",
                                   "cliente_id"})
    if extras:
        raise ValueError(
            f"envelope de dominio da frente {frente} com campo fora "
            f"do envelope fechado: {extras}")
    if "dominio" not in dados or "objeto" not in dados:
        raise ValueError(
            f"envelope de dominio da frente {frente} exige dominio "
            "e objeto juntos")
    classe = _classe_dominio(frente, dados["dominio"])
    objeto_dict = dados["objeto"]
    if not isinstance(objeto_dict, dict):
        raise ValueError(f"objeto de {classe.__name__} deve ser mapa")
    objeto = classe.from_dict(
        json.loads(json.dumps(objeto_dict, ensure_ascii=False)))
    canonico = objeto.to_dict()
    if _canonico(canonico) != _canonico(objeto_dict):
        raise ValueError(
            f"objeto de {classe.__name__} fora da forma canonica "
            "do to_dict, grave o to_dict do objeto validado")
    dono = getattr(objeto, "cliente_id", None)
    if dono is not None and str(dono) != cliente_id:
        raise ValueError(
            f"objeto de {classe.__name__} do cliente {dono} nao "
            f"grava na particao {cliente_id}")
    return objeto



class EstadoEcossistema:
    """Estado comum persistido, autorizado por sessao do nucleo.

    ``caminho`` e o SQLite do estado. O banco do nucleo, onde vivem
    tenants, usuarios e sessoes, liga de tres formas: mesmo arquivo
    do estado, quando ele ja tem as tabelas do nucleo,
    ``nucleo_conn`` com a conexao aberta do nucleo, ou
    ``nucleo_caminho`` com o arquivo do nucleo. Sem banco do nucleo
    ligado nenhuma operacao autoriza, porque nao ha sessao para
    conferir e contexto solto nao vale.
    """

    def __init__(self, caminho: str | Path | sqlite3.Connection = ":memory:",
                 nucleo_conn: sqlite3.Connection | None = None,
                 nucleo_caminho: str | Path | None = None,
                 **ligacoes: Any):
        for apelido in ("conn_nucleo", "conexao_nucleo", "nucleo"):
            if apelido in ligacoes and nucleo_conn is None \
                    and nucleo_caminho is None:
                valor = ligacoes.pop(apelido)
                if isinstance(valor, sqlite3.Connection):
                    nucleo_conn = valor
                else:
                    nucleo_caminho = valor
        for apelido in ("caminho_nucleo", "banco_nucleo"):
            if apelido in ligacoes and nucleo_caminho is None:
                nucleo_caminho = ligacoes.pop(apelido)
        if ligacoes:
            raise TypeError(
                f"argumento desconhecido: {sorted(ligacoes)}")
        if isinstance(caminho, sqlite3.Connection):
            self.conn = caminho
            if nucleo_conn is None and nucleo_caminho is None:
                nucleo_conn = caminho
        else:
            self.conn = sqlite3.connect(str(caminho))
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS estado_ecossistema (
                tenant_id TEXT NOT NULL,
                cliente_id TEXT NOT NULL,
                frente TEXT NOT NULL,
                chave TEXT NOT NULL,
                versao INTEGER NOT NULL,
                dados_json TEXT NOT NULL,
                hash TEXT NOT NULL,
                atualizado_em TEXT NOT NULL,
                ator_id TEXT NOT NULL DEFAULT '',
                papel TEXT NOT NULL DEFAULT '',
                PRIMARY KEY (tenant_id, cliente_id, frente, chave)
            );
            CREATE TABLE IF NOT EXISTS eventos_ecossistema (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tenant_id TEXT NOT NULL,
                cliente_id TEXT NOT NULL,
                frente TEXT NOT NULL,
                tipo TEXT NOT NULL,
                chave_idempotencia TEXT NOT NULL,
                dados_json TEXT NOT NULL,
                criado_em TEXT NOT NULL,
                ator_id TEXT NOT NULL DEFAULT '',
                papel TEXT NOT NULL DEFAULT '',
                UNIQUE (tenant_id, cliente_id, frente, chave_idempotencia)
            );
            """
        )
        for tabela in ("estado_ecossistema", "eventos_ecossistema"):
            colunas = {linha[1] for linha in
                       self.conn.execute(f"PRAGMA table_info({tabela})")}
            for coluna in ("ator_id", "papel"):
                if coluna not in colunas:
                    self.conn.execute(
                        f"ALTER TABLE {tabela} ADD COLUMN {coluna}"
                        " TEXT NOT NULL DEFAULT ''")
        self.conn.commit()
        self._nucleo_conn: sqlite3.Connection | None = None
        self._gravacao_selada: str | None = None
        if nucleo_conn is not None:
            self.ligar_nucleo(nucleo_conn)
        elif nucleo_caminho is not None:
            self.ligar_nucleo(nucleo_caminho)
        elif self._tem_tabelas_nucleo(self.conn):
            self._nucleo_conn = self.conn
            nucleo.aplicar_migrations(self._nucleo_conn)

    @classmethod
    def com_nucleo(cls, caminho: str | Path,
                   nucleo_conn: sqlite3.Connection) -> "EstadoEcossistema":
        return cls(caminho, nucleo_conn=nucleo_conn)

    @staticmethod
    def _tem_tabelas_nucleo(conn: sqlite3.Connection) -> bool:
        try:
            nomes = {linha[0] for linha in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
                " AND name IN ('tenants', 'usuarios', 'sessoes')")}
        except sqlite3.Error:
            return False
        return nomes == {"tenants", "usuarios", "sessoes"}

    def ligar_nucleo(self, conn_ou_caminho: Any) -> None:
        """Liga o banco do nucleo que confere as sessoes.

        Banco do nucleo antigo, com tenants, usuarios e sessoes, e
        migrado ate a versao atual ao ligar: modelo de cliente,
        vinculo e excecao de preco passam a existir sem passo manual.
        """
        if isinstance(conn_ou_caminho, sqlite3.Connection):
            self._nucleo_conn = conn_ou_caminho
        else:
            self._nucleo_conn = nucleo.conectar(conn_ou_caminho)
        self._nucleo_conn.row_factory = sqlite3.Row
        if self._tem_tabelas_nucleo(self._nucleo_conn):
            nucleo.aplicar_migrations(self._nucleo_conn)

    @staticmethod
    def _hash(dados: dict[str, Any]) -> str:
        return hashlib.sha256(_canonico(dados).encode("utf-8")).hexdigest()

    @contextmanager
    def _transacao(self) -> Iterator[None]:
        self.conn.execute("BEGIN IMMEDIATE")
        try:
            yield
        except BaseException:
            self.conn.rollback()
            raise
        else:
            self.conn.commit()

    # autorizacao por sessao do nucleo -----------------------------------
    def _derivar_sessao(self, token_sessao: Any,
                        agora: datetime | None = None) -> dict[str, Any]:
        if not isinstance(token_sessao, str) or not token_sessao.strip():
            raise PermissionError(
                "operacao exige token de sessao do nucleo, contexto "
                "solto nao autoriza")
        if self._nucleo_conn is None:
            raise PermissionError(
                "estado sem banco do nucleo ligado, nao ha sessao "
                "para conferir")
        token = token_sessao.strip()
        try:
            linha = self._nucleo_conn.execute(
                """
                SELECT s.tenant_id AS tenant_nucleo_id,
                       u.id AS usuario_id, u.email AS email,
                       u.papel AS papel_nucleo, t.slug AS tenant_slug
                FROM sessoes s
                JOIN usuarios u ON u.id = s.usuario_id
                               AND u.tenant_id = s.tenant_id
                JOIN tenants t ON t.id = s.tenant_id
                WHERE s.token_hash = ?
                """,
                (nucleo.sha256_texto(token),),
            ).fetchone()
        except sqlite3.Error as erro:
            raise PermissionError(
                "banco do nucleo sem tabelas de sessao") from erro
        if linha is None:
            raise PermissionError("sessao invalida")
        # O nucleo decide validade, expiracao, revogacao e usuario
        # ativo, dentro do tenant da propria sessao.
        try:
            usuario = nucleo.validar_sessao(
                self._nucleo_conn, int(linha["tenant_nucleo_id"]), token,
                agora=agora)
        except Exception as erro:
            raise PermissionError(f"sessao invalida: {erro}") from erro
        papel_nucleo = str(usuario["papel"])
        papel = MAPA_PAPEIS_NUCLEO.get(papel_nucleo)
        if papel is None:
            raise PermissionError(
                f"papel do nucleo sem mapa na integracao: {papel_nucleo}")
        return {
            "tenant_id": str(linha["tenant_slug"]),
            "tenant_nucleo_id": int(linha["tenant_nucleo_id"]),
            "usuario_id": int(usuario["id"]),
            "ator_id": str(usuario["email"]),
            "papel": papel,
            "papel_nucleo": papel_nucleo,
        }

    def contexto_da_sessao(self, token_sessao: str | None = None, *,
                           token: str | None = None,
                           agora: datetime | None = None) -> ContextoAcesso:
        """Contexto derivado da sessao, tenant, ator e papel reais."""
        derivado = self._derivar_sessao(
            self._token_resolvido(token_sessao, token, None), agora=agora)
        return ContextoAcesso(
            tenant_id=derivado["tenant_id"],
            ator_id=derivado["ator_id"],
            papel=derivado["papel"],
            tenant_nucleo_id=derivado["tenant_nucleo_id"],
            usuario_id=derivado["usuario_id"],
            papel_nucleo=derivado["papel_nucleo"],
        )

    @staticmethod
    def _token_resolvido(token_sessao: Any, token: Any,
                         contexto: Any) -> Any:
        if isinstance(contexto, str) and token_sessao is None \
                and token is None:
            return contexto
        if token_sessao is not None and token is not None \
                and token_sessao != token:
            raise PermissionError("token de sessao divergente")
        return token_sessao if token_sessao is not None else token

    def _autorizar(self, contexto: Any, token_sessao: Any, token: Any,
                   tenant_id: str, escrita: bool,
                   agora: datetime | None = None,
                   cliente_id: str | None = None,
                   frente: str | None = None
                   ) -> tuple[ContextoAcesso, str]:
        """Deriva da sessao e barra alegacao forjada.

        Devolve o contexto derivado e o tenant canonico, slug do
        tenant da sessao. Tenant da operacao precisa ser esse slug
        ou o id numerico do tenant no nucleo, outro tenant barra.
        Contexto alegado precisa bater em tenant, ator e papel com
        o derivado, cliente_id alegado barra porque nao vem da
        sessao.
        """
        derivado = self._derivar_sessao(
            self._token_resolvido(token_sessao, token, contexto),
            agora=agora)
        if tenant_id not in (derivado["tenant_id"],
                             str(derivado["tenant_nucleo_id"])):
            raise PermissionError(
                "sessao de outro tenant nao alcanca esta operacao")
        if escrita and derivado["papel"] not in _PAPEIS_ESCRITA:
            raise PermissionError(
                f"papel {derivado['papel']} derivado da sessao "
                "nao escreve")
        if escrita and frente == "fonte" \
                and derivado["papel_nucleo"] != "owner":
            raise PermissionError(
                "fonte e preco persistidos sao owner-only, admin "
                "e member nao salvam fonte que manda")
        if escrita and frente == "cerebros" \
                and derivado["papel_nucleo"] not in ("owner", "admin"):
            raise PermissionError(
                "cerebros persistidos so owner ou admin gravam, "
                "member define com sessao mas nao persiste a mae")
        if escrita and cliente_id is not None:
            # Cliente pre-existente sempre: escrever nao registra
            # particao nem contorna gerenciar_clientes. Admin ou
            # owner cria o cliente antes, member so escreve em
            # cliente vinculado a ele e fora de fonte e cerebros.
            cliente = None
            if self._nucleo_conn is not None:
                cliente = nucleo._buscar_cliente(
                    self._nucleo_conn, derivado["tenant_nucleo_id"],
                    cliente_id)
            if cliente is None or cliente["estado"] != "ativo":
                raise PermissionError(
                    f"cliente {cliente_id} nao pre-existe ativo "
                    "neste tenant, escrita nao auto-registra "
                    "particao nem contorna gerenciar_clientes")
            if derivado["papel_nucleo"] == "member":
                vinculados = nucleo.clientes_vinculados_usuario(
                    self._nucleo_conn, derivado["tenant_nucleo_id"],
                    derivado["usuario_id"],
                    token_sessao=self._token_resolvido(
                        token_sessao, token, contexto), agora=agora)
                if cliente_id not in vinculados:
                    raise PermissionError(
                        "member so escreve em cliente vinculado a "
                        "ele, escopo de escrita por cliente")
        if not escrita and derivado["papel_nucleo"] == "viewer":
            # Viewer so le particao vinculada a ele, volta 5. Sem
            # vinculo nao le particao nenhuma do tenant, nem a
            # global nyroh de fonte e cerebros: essa tambem so com
            # vinculo explicito ao cliente nyroh.
            if cliente_id is None or self._nucleo_conn is None:
                raise PermissionError(
                    "viewer sem particao vinculada nao le o tenant")
            vinculados = nucleo.clientes_vinculados_usuario(
                self._nucleo_conn, derivado["tenant_nucleo_id"],
                derivado["usuario_id"],
                token_sessao=self._token_resolvido(
                    token_sessao, token, contexto), agora=agora)
            if cliente_id not in vinculados:
                raise PermissionError(
                    "viewer so le particao vinculada a ele, "
                    "viewer sem vinculo nao le o tenant")
        if contexto is not None and not isinstance(contexto, str):
            if not isinstance(contexto, ContextoAcesso):
                raise PermissionError(
                    "contexto alegado invalido, sessao do nucleo manda")
            tenant_alegado = _texto(
                contexto.tenant_id, "tenant_id do contexto")
            ator_alegado = _texto(contexto.ator_id, "ator_id do contexto")
            papel_alegado = _texto(contexto.papel, "papel do contexto")
            if tenant_alegado not in (derivado["tenant_id"],
                                      str(derivado["tenant_nucleo_id"])):
                raise PermissionError(
                    "contexto forjado: tenant alegado diverge da sessao")
            if ator_alegado not in (derivado["ator_id"],
                                    str(derivado["usuario_id"])):
                raise PermissionError(
                    "contexto forjado: ator alegado diverge da sessao")
            if papel_alegado not in (derivado["papel"],
                                     derivado["papel_nucleo"]):
                raise PermissionError(
                    "contexto forjado: papel alegado diverge da sessao")
            if contexto.cliente_id is not None:
                raise PermissionError(
                    "contexto forjado: cliente_id nao vem da sessao "
                    "do nucleo")
        contexto_derivado = ContextoAcesso(
            tenant_id=derivado["tenant_id"],
            ator_id=derivado["ator_id"],
            papel=derivado["papel"],
            tenant_nucleo_id=derivado["tenant_nucleo_id"],
            usuario_id=derivado["usuario_id"],
            papel_nucleo=derivado["papel_nucleo"],
        )
        return contexto_derivado, derivado["tenant_id"]

    # validacao de dominio por frente ------------------------------------
    def _precos_permitidos(self, tenant_canonico: str) -> frozenset[int]:
        """Oferta e downsell da fonte persistida do tenant, ou padrao."""
        registro = self._registro_fonte_persistido(tenant_canonico)
        if registro is not None:
            atual = registro.atual()
            return frozenset({atual.oferta_centavos,
                              atual.downsell_centavos})
        atual = fonte_padrao().atual()
        return frozenset({atual.oferta_centavos, atual.downsell_centavos})

    def _registro_fonte_persistido(
            self, tenant_canonico: str) -> FonteRegistry | None:
        linha = self._ler_linha(tenant_canonico, "nyroh", "fonte",
                                "registro")
        if linha is None:
            return None
        return FonteRegistry.from_dict(
            linha.dados)._selar_carregado("carregado_estado")

    def _validar_particao_nos_dados(self, valor: Any, tenant_canonico: str,
                                    tenant_nucleo_id: int,
                                    cliente_id: str,
                                    caminho: str = "dados") -> None:
        """tenant_id e cliente_id dentro dos dados batem com a particao."""
        if isinstance(valor, dict):
            for chave, item in valor.items():
                if chave == "tenant_id" and str(item) not in (
                        tenant_canonico, str(tenant_nucleo_id)):
                    raise ValueError(
                        f"particao divergente em {caminho}.tenant_id: "
                        "dados de outro tenant nao gravam aqui")
                if chave == "cliente_id" and str(item) != cliente_id:
                    raise ValueError(
                        f"particao divergente em {caminho}.cliente_id: "
                        "dados de outro cliente nao gravam aqui")
                self._validar_particao_nos_dados(
                    item, tenant_canonico, tenant_nucleo_id, cliente_id,
                    f"{caminho}.{chave}")
        elif isinstance(valor, list):
            for indice, item in enumerate(valor):
                self._validar_particao_nos_dados(
                    item, tenant_canonico, tenant_nucleo_id, cliente_id,
                    f"{caminho}[{indice}]")

    def _validar_sem_preco_livre_aninhado(
            self, frente: str, dados: dict[str, Any]) -> None:
        """Preco aninhado recursivo nao escapa do catalogo estrito.

        Qualquer chave aninhada, em mapa ou lista em qualquer
        profundidade, que seja sinonimo de preco, parcela, quantia,
        montante e afins, recusa. Campo de preco canonico so vale
        no topo, no catalogo da frente, conferido contra a fonte.
        """
        catalogo = CAMPOS_POR_FRENTE[frente]

        def andar(valor: Any, caminho: str, topo: bool = False) -> None:
            if isinstance(valor, dict):
                for chave, item in valor.items():
                    if not (topo and chave in catalogo) and \
                            _canonico_protegido(
                                _normalizar_chave(chave)) in (
                                "oferta_centavos",
                                "downsell_centavos"):
                        raise ValueError(
                            f"preco aninhado em {caminho}.{chave} "
                            "nao e campo livre, preco so da fonte "
                            "selada ou excecao owner aprovada")
                    andar(item, f"{caminho}.{chave}")
            elif isinstance(valor, list):
                for indice, item in enumerate(valor):
                    andar(item, f"{caminho}[{indice}]")

        andar(dados, "dados", topo=True)

    def _validar_dominio(self, frente: str, chave: str,
                         dados: dict[str, Any], tenant_canonico: str,
                         cliente_id: str, derivado: ContextoAcesso,
                         tipo_evento: str | None = None,
                         token_sessao: Any = None,
                         agora: datetime | None = None,
                         leitura: bool = False
                         ) -> tuple[str, int] | None:
        """Valida dominio da frente. Devolve excecao a consumir, se houver.

        Fonte e cerebros tem forma fechada e particao global nyroh.
        Itens 4 a 13 tem catalogo tipado de campos e de tipos de
        evento, particao conferida dentro dos dados e preco fora da
        fonte so com excecao aprovada com sessao owner,
        conferida no nucleo para tenant, cliente e valor.
        """
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}", chave):
            raise ValueError(f"chave fora do formato canonico: {chave}")
        if not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,127}", cliente_id):
            raise ValueError(
                f"cliente_id fora do slug canonico: {cliente_id}")
        if tipo_evento is not None and tipo_evento not in \
                TIPOS_EVENTO_POR_FRENTE[frente]:
            raise ValueError(
                f"tipo de evento desconhecido na frente {frente}: "
                f"{tipo_evento}")
        if frente == "fonte":
            if cliente_id != "nyroh" or chave != "registro":
                raise ValueError(
                    "fonte que manda vive na particao global nyroh, "
                    "chave registro, nao em particao de cliente")
            _validar_campos_frente(frente, dados)
            registro = FonteRegistry.from_dict(dados)
            if not registro.versoes():
                raise ValueError("fonte persistida sem versao nao manda")
            erros_cadeia = registro._erros_cadeia()
            if erros_cadeia:
                raise ValueError(
                    "fonte persistida sem cadeia canonica selada: "
                    + "; ".join(erros_cadeia))
            return None
        if frente == "cerebros":
            if cliente_id != "nyroh" or chave != "cerebros":
                raise ValueError(
                    "cerebros vivem na particao global nyroh, "
                    "chave cerebros")
            _validar_campos_frente(frente, dados)
            registro_fonte = self._registro_fonte_persistido(
                tenant_canonico) or fonte_padrao()
            # Mae fabricada ou velha contra a fonte selada recusa:
            # entrada mae protegida vigente precisa ser a versao
            # atual da fonte que manda, com o valor dela.
            atual_fonte = registro_fonte.atual()
            esperados = {
                "oferta_centavos": atual_fonte.oferta_centavos,
                "downsell_centavos": atual_fonte.downsell_centavos,
            }
            ultimas = {}
            for entrada in dados.get("entradas", []):
                if isinstance(entrada, dict) and \
                        entrada.get("camada") == "mae" and \
                        entrada.get("chave") in esperados:
                    ultimas[entrada["chave"]] = entrada
            for chave_protegida, valor_esperado in esperados.items():
                entrada = ultimas.get(chave_protegida)
                if entrada is None or \
                        entrada.get("versao") != atual_fonte.versao or \
                        entrada.get("valor") != valor_esperado:
                    raise ValueError(
                        "mae velha ou fabricada contra a fonte "
                        f"selada em {chave_protegida}, cerebros nao "
                        "persistem nem releem governando")
            Cerebros.from_dict(dados, registro_fonte=registro_fonte,
                               _carregado=True)
            return None
        self._validar_particao_nos_dados(
            dados, tenant_canonico, derivado.tenant_nucleo_id or 0,
            cliente_id)
        if "dominio" in dados or "objeto" in dados:
            # Objeto de dominio itens 4 a 13: from_dict e to_dict
            # da classe dona mandam, catalogo generico nao basta.
            _validar_envelope_dominio(frente, dados, cliente_id)
            validador_envelope = VALIDADORES_FRENTE.get(frente)
            if validador_envelope is not None:
                validador_envelope(dados)
            return None
        # Catalogo generico estrito sempre, qualquer chave: campo
        # fora do catalogo tipado nao grava nem rele como valido.
        _validar_campos_frente(frente, dados, estrito=True)
        for campo in dados:
            if campo in CAMPOS_POR_FRENTE[frente]:
                continue
            if _canonico_protegido(_normalizar_chave(campo)) in (
                    "oferta_centavos", "downsell_centavos"):
                raise ValueError(
                    f"apelido de preco fora do catalogo em "
                    f"{frente}.{campo} nao e campo livre, preco so da "
                    "fonte ou excecao aprovada")
        validador = VALIDADORES_FRENTE.get(frente)
        if validador is not None:
            validador(dados)
        self._validar_sem_preco_livre_aninhado(frente, dados)
        if frente in _FRENTES_PRECO:
            permitidos = self._precos_permitidos(tenant_canonico)
            for campo in sorted(_CAMPOS_PRECO & set(dados)):
                valor = dados[campo]
                if valor in permitidos:
                    continue
                excecao_id = dados.get("excecao_aprovacao_id") \
                    or dados.get("aprovacao_id")
                if excecao_id is None and isinstance(
                        dados.get("excecao_aprovada"), dict):
                    excecao = dados["excecao_aprovada"]
                    excecao_id = excecao.get("aprovacao_id") \
                        or excecao.get("id")
                conferida = None
                if leitura and excecao_id and \
                        self._nucleo_conn is not None:
                    linha_exc = self._nucleo_conn.execute(
                        "SELECT id FROM excecoes_preco WHERE id = ?"
                        " AND tenant_id = ? AND cliente_slug = ?"
                        " AND valor_centavos = ?",
                        (str(excecao_id),
                         derivado.tenant_nucleo_id, cliente_id,
                         valor)).fetchone()
                    conferida = linha_exc
                elif self._nucleo_conn is not None and \
                        derivado.tenant_nucleo_id is not None:
                    conferida = nucleo.conferir_excecao_preco(
                        self._nucleo_conn, derivado.tenant_nucleo_id,
                        cliente_id, valor, excecao_id,
                        agora=agora, token_sessao=token_sessao)
                if conferida is None:
                    raise ValueError(
                        f"preco fora da fonte em {frente}.{campo}: "
                        f"{valor} nao e oferta nem downsell e nao tem "
                        "excecao aprovada com sessao para este cliente")
                return None if leitura else (str(excecao_id), valor)
        return None

    def _consumir_excecao(self, derivado: ContextoAcesso,
                          cliente_id: str,
                          excecao: tuple[str, int] | None,
                          token_sessao: Any) -> None:
        if excecao is None:
            return
        nucleo.consumir_excecao_preco(
            self._nucleo_conn, derivado.tenant_nucleo_id, cliente_id,
            excecao[1], excecao[0], token_sessao=token_sessao)

    def _registrar_particao(self, derivado: ContextoAcesso,
                            cliente_id: str) -> None:
        """Sem auto-registro: cliente pre-existe ou escrita barra."""
        return None

    # estado --------------------------------------------------------------
    def gravar(self, tenant_id: str, cliente_id: str, frente: str,
               chave: str, dados: dict[str, Any], *,
               contexto: ContextoAcesso | str | None = None,
               token_sessao: str | None = None,
               token: str | None = None,
               agora: datetime | None = None,
               versao_esperada: int | None = None) -> RegistroEstado:
        """Grava com sessao do nucleo e, se pedida, versao esperada.

        versao_esperada 0 exige registro inexistente, criar somente.
        Versao esperada diferente da gravada e ConflitoVersao e nada
        grava. Mesmo conteudo do vigente nao sobe versao nem muda
        atualizado_em, devolve o registro atual. Ator e papel
        gravados sao os derivados da sessao.
        """
        tenant_id = _texto(tenant_id, "tenant_id")
        cliente_id = _texto(cliente_id, "cliente_id")
        frente = _frente(frente)
        chave = _texto(chave, "chave")
        dados = _validar_dados(dados)
        if versao_esperada is not None and (
                type(versao_esperada) is not int or versao_esperada < 0):
            raise ValueError(
                "versao_esperada deve ser inteiro >= 0 ou None")
        derivado, tenant_canonico = self._autorizar(
            contexto, token_sessao, token, tenant_id, escrita=True,
            agora=agora, cliente_id=cliente_id, frente=frente)
        if frente in ("fonte", "cerebros") and \
                self._gravacao_selada != frente:
            atual_direto = self._ler_linha(
                tenant_canonico, cliente_id, frente, chave)
            if atual_direto is None or \
                    atual_direto.hash != self._hash(dados):
                raise ValueError(
                    f"{frente} persistido so grava pelo objeto "
                    "selado, salvar_fonte ou salvar_cerebros com "
                    "sessao, dict direto novo nao governa")
        # Dominio depois da autorizacao: quem nao pode escrever ouve
        # PermissionError, quem pode e manda dado invalido ouve o
        # erro de dominio, e nada grava nos dois casos.
        excecao = self._validar_dominio(
            frente, chave, dados, tenant_canonico, cliente_id, derivado,
            token_sessao=self._token_resolvido(
                token_sessao, token, contexto), agora=agora)
        digest = self._hash(dados)
        with self._transacao():
            atual = self._ler_linha(tenant_canonico, cliente_id, frente,
                                    chave)
            versao_atual = 0 if atual is None else atual.versao
            if (versao_esperada is not None
                    and versao_esperada != versao_atual):
                raise ConflitoVersao(
                    f"versao esperada {versao_esperada}, "
                    f"gravada {versao_atual}, nada gravado")
            if atual is not None and atual.hash == digest:
                self._registrar_particao(derivado, cliente_id)
                return atual
            if frente == "fonte" and atual is not None:
                # Fonte persistida so anda para frente: versao antiga,
                # mesma versao com outro conteudo, historico apagado
                # ou reescrito nao substituem a fonte que manda.
                antiga = FonteRegistry.from_dict(atual.dados)
                nova = FonteRegistry.from_dict(dados)
                for versao_antiga in antiga.versoes():
                    if versao_antiga not in nova.versoes() or \
                            nova._versoes[versao_antiga].hash() != \
                            antiga._versoes[versao_antiga].hash():
                        raise ValueError(
                            "fonte persistida nao volta nem reescreve "
                            f"versao {versao_antiga}")
                if max(nova.versoes()) < max(antiga.versoes()):
                    raise ValueError(
                        "fonte persistida nao volta de versao")
            if frente == "cerebros" and atual is not None:
                # Cerebros persistidos so crescem: historico apagado,
                # reordenado ou reescrito nao substitui o vigente.
                entradas_antigas = atual.dados.get("entradas", [])
                entradas_novas = dados.get("entradas", [])
                if entradas_novas[:len(entradas_antigas)] != \
                        entradas_antigas:
                    raise ValueError(
                        "cerebros persistidos nao apagam nem reescrevem "
                        "historico")
            if excecao is not None:
                self._consumir_excecao(
                    derivado, cliente_id, excecao,
                    self._token_resolvido(token_sessao, token, contexto))
            versao = versao_atual + 1
            momento = datetime.now(timezone.utc).isoformat()
            self.conn.execute(
                """
                INSERT INTO estado_ecossistema VALUES
                  (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(tenant_id, cliente_id, frente, chave) DO UPDATE SET
                  versao=excluded.versao, dados_json=excluded.dados_json,
                  hash=excluded.hash, atualizado_em=excluded.atualizado_em,
                  ator_id=excluded.ator_id, papel=excluded.papel
                """,
                (tenant_canonico, cliente_id, frente, chave, versao,
                 json.dumps(dados, ensure_ascii=False, sort_keys=True),
                 digest, momento, derivado.ator_id, derivado.papel),
            )
            registro = self._ler_linha(tenant_canonico, cliente_id, frente,
                                       chave)
            assert registro is not None
            self._registrar_particao(derivado, cliente_id)
            return registro

    def _ler_linha(self, tenant_id: str, cliente_id: str, frente: str,
                   chave: str) -> RegistroEstado | None:
        row = self.conn.execute(
            """SELECT * FROM estado_ecossistema
               WHERE tenant_id=? AND cliente_id=? AND frente=? AND chave=?""",
            (tenant_id, cliente_id, frente, chave),
        ).fetchone()
        if row is None:
            return None
        dados = json.loads(row["dados_json"])
        if not isinstance(dados, dict) or self._hash(dados) != row["hash"]:
            raise ValueError("hash do estado divergiu")
        chaves = row.keys()
        return RegistroEstado(
            row["tenant_id"], row["cliente_id"], row["frente"],
            row["chave"], row["versao"], dados, row["hash"],
            row["atualizado_em"],
            row["ator_id"] if "ator_id" in chaves else "",
            row["papel"] if "papel" in chaves else "")

    def ler(self, tenant_id: str, cliente_id: str, frente: str,
            chave: str, *,
            contexto: ContextoAcesso | str | None = None,
            token_sessao: str | None = None,
            token: str | None = None,
            agora: datetime | None = None) -> RegistroEstado | None:
        tenant_id = _texto(tenant_id, "tenant_id")
        cliente_id = _texto(cliente_id, "cliente_id")
        frente = _frente(frente)
        chave = _texto(chave, "chave")
        derivado, tenant_canonico = self._autorizar(
            contexto, token_sessao, token, tenant_id, escrita=False,
            agora=agora, cliente_id=cliente_id, frente=frente)
        registro = self._ler_linha(
            tenant_canonico, cliente_id, frente, chave)
        if registro is not None:
            # Ler revalida dominio gravado, nao so hash: dado
            # adulterado com hash recalculado, preco fora da fonte,
            # campo fora do catalogo ou mae velha nao rele valido.
            self._validar_dominio(
                frente, chave, registro.dados, tenant_canonico,
                cliente_id, derivado,
                token_sessao=self._token_resolvido(
                    token_sessao, token, contexto), agora=agora,
                leitura=True)
        return registro

    def registrar_evento(self, tenant_id: str, cliente_id: str,
                         frente: str, tipo: str,
                         chave_idempotencia: str,
                         dados: dict[str, Any], *,
                         contexto: ContextoAcesso | str | None = None,
                         token_sessao: str | None = None,
                         token: str | None = None,
                         agora: datetime | None = None) -> bool:
        """Evento idempotente por tenant, cliente, frente e chave.

        Repeticao identica de tipo e payload devolve False. Mesma
        chave com tipo ou payload diferente e ConflitoIdempotencia,
        nunca descarte silencioso. Ator e papel do evento sao os
        derivados da sessao.
        """
        tenant_id = _texto(tenant_id, "tenant_id")
        cliente_id = _texto(cliente_id, "cliente_id")
        frente = _frente(frente)
        tipo = _texto(tipo, "tipo")
        chave_idempotencia = _texto(
            chave_idempotencia, "chave_idempotencia")
        dados = _validar_dados(dados)
        derivado, tenant_canonico = self._autorizar(
            contexto, token_sessao, token, tenant_id, escrita=True,
            agora=agora, cliente_id=cliente_id, frente=frente)
        canonico = _canonico(dados)
        with self._transacao():
            existente = self.conn.execute(
                """SELECT tipo, dados_json FROM eventos_ecossistema
                   WHERE tenant_id=? AND cliente_id=? AND frente=?
                     AND chave_idempotencia=?""",
                (tenant_canonico, cliente_id, frente, chave_idempotencia),
            ).fetchone()
            if existente is not None:
                gravado = _canonico(json.loads(existente["dados_json"]))
                if existente["tipo"] != tipo or gravado != canonico:
                    raise ConflitoIdempotencia(
                        "chave de idempotencia repetida com tipo ou "
                        "payload diferente")
                return False
            # Dominio so para evento novo: repeticao divergente e
            # ConflitoIdempotencia mesmo se o payload novo tambem e
            # invalido, a chave repetida e o erro que manda.
            excecao = self._validar_dominio(
                frente, chave_idempotencia, dados, tenant_canonico,
                cliente_id, derivado, tipo_evento=tipo,
                token_sessao=self._token_resolvido(
                    token_sessao, token, contexto), agora=agora)
            if excecao is not None:
                self._consumir_excecao(
                    derivado, cliente_id, excecao,
                    self._token_resolvido(token_sessao, token, contexto))
            self.conn.execute(
                """INSERT INTO eventos_ecossistema
                   (tenant_id, cliente_id, frente, tipo,
                    chave_idempotencia, dados_json, criado_em,
                    ator_id, papel)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (tenant_canonico, cliente_id, frente, tipo,
                 chave_idempotencia,
                 json.dumps(dados, ensure_ascii=False, sort_keys=True),
                 datetime.now(timezone.utc).isoformat(),
                 derivado.ator_id, derivado.papel),
            )
            self._registrar_particao(derivado, cliente_id)
            return True

    def eventos(self, tenant_id: str, cliente_id: str,
                frente: str | None = None, *,
                contexto: ContextoAcesso | str | None = None,
                token_sessao: str | None = None,
                token: str | None = None,
                agora: datetime | None = None) -> list[dict[str, Any]]:
        tenant_id = _texto(tenant_id, "tenant_id")
        cliente_id = _texto(cliente_id, "cliente_id")
        if frente is not None:
            frente = _frente(frente)
        derivado, tenant_canonico = self._autorizar(
            contexto, token_sessao, token, tenant_id, escrita=False,
            agora=agora, cliente_id=cliente_id, frente=frente)
        sql = """SELECT frente, tipo, chave_idempotencia, dados_json,
                        criado_em, ator_id, papel
                 FROM eventos_ecossistema WHERE tenant_id=? AND cliente_id=?"""
        params: list[Any] = [tenant_canonico, cliente_id]
        if frente:
            sql += " AND frente=?"
            params.append(frente)
        sql += " ORDER BY id"
        saida = []
        for r in self.conn.execute(sql, params):
            dados_evento = json.loads(r["dados_json"])
            if not isinstance(dados_evento, dict):
                raise ValueError("evento gravado nao e mapa")
            self._validar_dominio(
                r["frente"], r["chave_idempotencia"], dados_evento,
                tenant_canonico, cliente_id, derivado,
                tipo_evento=r["tipo"],
                token_sessao=self._token_resolvido(
                    token_sessao, token, contexto), agora=agora,
                leitura=True)
            saida.append({
                "frente": r["frente"], "tipo": r["tipo"],
                "chave_idempotencia": r["chave_idempotencia"],
                "dados": dados_evento, "criado_em": r["criado_em"],
                "ator_id": r["ator_id"], "papel": r["papel"]})
        return saida

    # dominio itens 4 a 13 no estado comum ------------------------------
    def salvar_dominio(self, tenant_id: str, cliente_id: str,
                       frente: str, chave: str, objeto: Any,
                       **autorizacao: Any) -> RegistroEstado:
        """Grava objeto de dominio pelo adaptador da frente.

        Objeto precisa ser de classe adaptadora da frente, com
        to_dict e from_dict em entrega ou dinheiro. Grava envelope
        fechado e a escrita valida particao tenant e cliente,
        sessao e dominio antes de persistir.
        """
        frente = _frente(frente)
        classe = _classe_dominio(frente, type(objeto).__name__)
        if not isinstance(objeto, classe):
            raise ValueError(
                f"objeto nao e {classe.__name__} da frente {frente}")
        dados = {"dominio": classe.__name__,
                 "objeto": objeto.to_dict(),
                 "cliente_id": cliente_id}
        return self.gravar(tenant_id, cliente_id, frente, chave,
                           dados, **autorizacao)

    def carregar_dominio(self, tenant_id: str, cliente_id: str,
                         frente: str, chave: str,
                         **autorizacao: Any) -> Any:
        """Rele objeto de dominio validado pelo from_dict da classe.

        Viewer so le particao vinculada, pela mesma autorizacao de
        ler. Registro ausente devolve None, registro que nao e
        envelope de dominio da frente recusa, nao vira objeto.
        """
        frente = _frente(frente)
        registro = self.ler(tenant_id, cliente_id, frente, chave,
                            **autorizacao)
        if registro is None:
            return None
        if "dominio" not in registro.dados:
            raise ValueError(
                f"registro {frente}/{chave} nao e envelope de "
                "dominio, leitura generica nao vira objeto")
        return _validar_envelope_dominio(
            frente, registro.dados, cliente_id)

    def registrar_evento_dominio(self, tenant_id: str,
                                 cliente_id: str, frente: str,
                                 tipo: str, chave_idempotencia: str,
                                 objeto: Any,
                                 **autorizacao: Any) -> bool:
        """Evento idempotente com objeto de dominio validado."""
        frente = _frente(frente)
        classe = _classe_dominio(frente, type(objeto).__name__)
        if not isinstance(objeto, classe):
            raise ValueError(
                f"objeto nao e {classe.__name__} da frente {frente}")
        dados = {"dominio": classe.__name__,
                 "objeto": objeto.to_dict(),
                 "cliente_id": cliente_id}
        return self.registrar_evento(
            tenant_id, cliente_id, frente, tipo, chave_idempotencia,
            dados, **autorizacao)

    # fonte e cerebros no estado comum -----------------------------------
    def _ligar_autoridade_fonte(self, registro: FonteRegistry,
                                tenant_nucleo_id: int) -> FonteRegistry:
        """Amarra o registro a sessao owner deste tenant.

        Depois de salvar ou carregar, publicar neste registro exige
        token de sessao do nucleo com publicar_fonte. Member, viewer,
        sessao de outro tenant e texto livre nao publicam.
        """
        if self._nucleo_conn is None:
            raise PermissionError(
                "estado sem banco do nucleo ligado, fonte nao publica")
        registro.ligar_autoridade(self._nucleo_conn, tenant_nucleo_id)
        return registro

    def salvar_fonte(self, registro: FonteRegistry, tenant_id: str,
                     cliente_id: str = "nyroh",
                     **autorizacao: Any) -> RegistroEstado:
        """Salva a fonte que manda, owner-only e selada.

        Registro local nao selado nao persiste governando preco ou
        SLA. Depois de salvar, registro fica ligado a autoridade.
        """
        if not registro.selado:
            raise PermissionError(
                "registro local nao selado nao persiste governando, "
                "so bootstrap canonico, carregado selado ou versao "
                "publicada por owner")
        self._gravacao_selada = "fonte"
        try:
            resultado = self.gravar(
                tenant_id, cliente_id, "fonte", "registro",
                registro.to_dict(), **autorizacao)
        finally:
            self._gravacao_selada = None
        contexto = self.contexto_da_sessao(
            self._token_resolvido(
                autorizacao.get("token_sessao"), autorizacao.get("token"),
                autorizacao.get("contexto")),
            agora=autorizacao.get("agora"))
        if contexto.tenant_nucleo_id is not None:
            self._ligar_autoridade_fonte(
                registro, contexto.tenant_nucleo_id)
        return resultado

    def carregar_fonte(self, tenant_id: str, cliente_id: str = "nyroh",
                       **autorizacao: Any) -> FonteRegistry | None:
        registro = FonteRegistry.carregar_estado(
            self, tenant_id, cliente_id, **autorizacao)
        if registro is None:
            return None
        contexto = self.contexto_da_sessao(
            self._token_resolvido(
                autorizacao.get("token_sessao"), autorizacao.get("token"),
                autorizacao.get("contexto")),
            agora=autorizacao.get("agora"))
        if contexto.tenant_nucleo_id is not None:
            self._ligar_autoridade_fonte(
                registro, contexto.tenant_nucleo_id)
        return registro

    def publicar_fonte(self, registro: FonteRegistry, fonte: Any,
                       tenant_id: str, cliente_id: str = "nyroh",
                       **autorizacao: Any) -> RegistroEstado:
        """Publica versao nova e persiste, so sessao owner.

        E a porta governada de publicar fonte: sessao conferida no
        nucleo antes de publicar, registro ligado a autoridade do
        tenant, persistencia monotona no estado comum. Se persistir
        recusar, a versao nao fica publicada nem em memoria.
        """
        token = self._token_resolvido(
            autorizacao.get("token_sessao"), autorizacao.get("token"),
            autorizacao.get("contexto"))
        contexto = self.contexto_da_sessao(
            token, agora=autorizacao.get("agora"))
        if tenant_id not in (contexto.tenant_id,
                             str(contexto.tenant_nucleo_id)):
            raise PermissionError(
                "sessao de outro tenant nao publica esta fonte")
        if contexto.papel_nucleo != "owner":
            raise PermissionError(
                "publicar fonte e preco e owner-only, admin nao "
                "publica")
        if contexto.tenant_nucleo_id is not None:
            self._ligar_autoridade_fonte(
                registro, contexto.tenant_nucleo_id)
        versoes_antes = dict(registro._versoes)
        selos_antes = dict(registro._selos)
        assinaturas_antes = {v: dict(a) for v, a in
                             registro._assinaturas.items()}
        registro.publicar(fonte, token_sessao=token)
        try:
            return self.salvar_fonte(
                registro, tenant_id, cliente_id, **autorizacao)
        except BaseException:
            registro._versoes = versoes_antes
            registro._selos = selos_antes
            registro._assinaturas = assinaturas_antes
            raise

    def salvar_cerebros(self, cerebros: Cerebros, tenant_id: str,
                        cliente_id: str = "nyroh",
                        **autorizacao: Any) -> RegistroEstado:
        nao_seladas = [e.chave for e in cerebros._historico
                       if not e.selada]
        if nao_seladas:
            raise PermissionError(
                "cerebro nao selado nao persiste: definir com "
                f"sessao do nucleo antes, chaves {nao_seladas}")
        self._gravacao_selada = "cerebros"
        try:
            return self.gravar(
                tenant_id, cliente_id, "cerebros", "cerebros",
                cerebros.to_dict(), **autorizacao)
        finally:
            self._gravacao_selada = None

    def carregar_cerebros(self, tenant_id: str,
                          cliente_id: str = "nyroh",
                          registro_fonte: FonteRegistry | None = None,
                          **autorizacao: Any) -> Cerebros | None:
        if registro_fonte is None:
            # Mae confere contra a fonte persistida do tenant, nao
            # contra retrato solto: cerebro velho ou fabricado contra
            # a fonte que manda recusa na carga.
            contexto = self.contexto_da_sessao(
                self._token_resolvido(
                    autorizacao.get("token_sessao"),
                    autorizacao.get("token"),
                    autorizacao.get("contexto")),
                agora=autorizacao.get("agora"))
            if tenant_id in (contexto.tenant_id,
                             str(contexto.tenant_nucleo_id)):
                registro_fonte = self._registro_fonte_persistido(
                    contexto.tenant_id)
        return Cerebros.carregar_estado(
            self, tenant_id, cliente_id, registro_fonte=registro_fonte,
            **autorizacao)

    # modelo de cliente e excecao, delegados ao nucleo -------------------
    def registrar_cliente(self, tenant_id: str, nome: str,
                          slug: str | None = None,
                          **autorizacao: Any) -> int:
        """Cria cliente no modelo do tenant, sessao owner ou admin."""
        contexto = self.contexto_da_sessao(
            self._token_resolvido(
                autorizacao.get("token_sessao"), autorizacao.get("token"),
                autorizacao.get("contexto")),
            agora=autorizacao.get("agora"))
        if tenant_id not in (contexto.tenant_id,
                             str(contexto.tenant_nucleo_id)):
            raise PermissionError("sessao de outro tenant nao cria cliente")
        return nucleo.criar_cliente(
            self._nucleo_conn, contexto.tenant_nucleo_id, nome, slug,
            token_sessao=self._token_resolvido(
                autorizacao.get("token_sessao"), autorizacao.get("token"),
                autorizacao.get("contexto")),
            agora=autorizacao.get("agora"))

    def vincular_usuario_cliente(self, tenant_id: str, usuario: Any,
                                 cliente_slug: str,
                                 **autorizacao: Any) -> None:
        """Vincula viewer a cliente, sessao owner ou admin."""
        contexto = self.contexto_da_sessao(
            self._token_resolvido(
                autorizacao.get("token_sessao"), autorizacao.get("token"),
                autorizacao.get("contexto")),
            agora=autorizacao.get("agora"))
        if tenant_id not in (contexto.tenant_id,
                             str(contexto.tenant_nucleo_id)):
            raise PermissionError("sessao de outro tenant nao vincula")
        nucleo.vincular_usuario_cliente(
            self._nucleo_conn, contexto.tenant_nucleo_id, usuario,
            cliente_slug,
            token_sessao=self._token_resolvido(
                autorizacao.get("token_sessao"), autorizacao.get("token"),
                autorizacao.get("contexto")),
            agora=autorizacao.get("agora"))

    def aprovar_excecao_preco(self, tenant_id: str, cliente_slug: str,
                              valor_centavos: int, motivo: str,
                              valida_ate: Any,
                              **autorizacao: Any) -> dict:
        """Aprova excecao de preco, sessao owner do tenant, owner-only."""
        contexto = self.contexto_da_sessao(
            self._token_resolvido(
                autorizacao.get("token_sessao"), autorizacao.get("token"),
                autorizacao.get("contexto")),
            agora=autorizacao.get("agora"))
        if tenant_id not in (contexto.tenant_id,
                             str(contexto.tenant_nucleo_id)):
            raise PermissionError(
                "sessao de outro tenant nao aprova excecao")
        return nucleo.aprovar_excecao_preco(
            self._nucleo_conn, contexto.tenant_nucleo_id, cliente_slug,
            valor_centavos, motivo, valida_ate,
            token_sessao=self._token_resolvido(
                autorizacao.get("token_sessao"), autorizacao.get("token"),
                autorizacao.get("contexto")),
            agora=autorizacao.get("agora"))

def salvar_fonte(estado: EstadoEcossistema, registro: FonteRegistry,
                 tenant_id: str, cliente_id: str = "nyroh",
                 **autorizacao: Any) -> RegistroEstado:
    """Grava o registro da fonte no estado comum, frente fonte."""
    return estado.salvar_fonte(registro, tenant_id, cliente_id,
                               **autorizacao)


def carregar_fonte(estado: EstadoEcossistema, tenant_id: str,
                   cliente_id: str = "nyroh",
                   **autorizacao: Any) -> FonteRegistry | None:
    """Rele o registro da fonte do estado comum, hash conferido."""
    return estado.carregar_fonte(tenant_id, cliente_id, **autorizacao)


def salvar_cerebros(estado: EstadoEcossistema, cerebros: Cerebros,
                    tenant_id: str, cliente_id: str = "nyroh",
                    **autorizacao: Any) -> RegistroEstado:
    """Grava os cerebros no estado comum, frente cerebros."""
    return estado.salvar_cerebros(cerebros, tenant_id, cliente_id,
                                  **autorizacao)


def carregar_cerebros(estado: EstadoEcossistema, tenant_id: str,
                      cliente_id: str = "nyroh",
                      registro_fonte: FonteRegistry | None = None,
                      **autorizacao: Any) -> Cerebros | None:
    """Rele os cerebros do estado comum, mae ressemeada da fonte."""
    return estado.carregar_cerebros(
        tenant_id, cliente_id, registro_fonte=registro_fonte,
        **autorizacao)
