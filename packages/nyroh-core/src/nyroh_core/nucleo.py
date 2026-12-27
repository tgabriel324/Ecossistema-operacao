"""Nyroh core, camada 4, itens 14 a 18 do roadmap.

Nucleo base minimo, somente biblioteca padrao do Python, sem agente.
Agentes entram depois como modulos, nunca como base.

Item 14: banco e auth. SQLite com migrations versionadas e checksum,
         senha em hash, sessao, papeis com autorizacao aplicada, tenant
         com isolamento, backup e restore testaveis. Acao sensivel exige
         token de sessao valido do tenant, com a permissao da acao, e o
         ator e derivado da sessao, nunca de nome ou id solto. Criar
         tenant e listar usuarios tambem exigem sessao. Sessao tem teto
         de validade de 24 horas, na emissao e na conferencia. Bootstrap
         e a unica excecao declarada, uma vez, sob trava de transacao
         imediata, e fecha assim que o primeiro tenant ou usuario nasce.
Item 15: CI. Teste automatico local e workflow equivalente, com
         manifesto de arquivos reais por hash, sem autodeclarar itens,
         conferencia de SLA nos documentos, relatorio de testes e
         cobertura por modulo e sondas executaveis do nucleo. O
         mecanismo vive em scripts/ci_local.py e no workflow.
Item 16: autocriacao com registro, teste com evidencia estruturada,
         auditor diferente, promocao autorizada, revogacao e aprovacao
         de uso unico com validade e hash, em catalogo fechado de
         escopos. Autoaprovacao e proibida. Peca so executa na
         sandbox bubblewrap provada por sonda, sem rede, raiz minima
         somente leitura, escrita so no tmpfs e limites de recurso;
         sem bwrap ou sem prova nada executa, fail closed.
Item 17: poda de indice vigente e superado, incluindo indice legado de
         arquivos conferido por manifesto em arquivo, sem apagar nada.
         Publicar e podar exigem token de sessao valido.
Item 18: nucleo base minimo sem agente, design tokens, manifesto
         derivado dos arquivos reais de todos os modulos, incluindo o
         documento real da integracao, e PWA com icones nao vazios.

Regra transversal: nenhum registro e apagado por este modulo. Revogar,
superar e consumir aprovacao mudam estado e gravam motivo e data.
"""

from __future__ import annotations

import ast
import base64
import hashlib
import hmac
import json
import os
import re
import resource
import secrets
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unicodedata
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote

VERSAO_NUCLEO = "0.1.0"


class NucleoError(Exception):
    """Erro base do nucleo."""


class MigrationError(NucleoError):
    """Migration invalida, fora de ordem ou com checksum divergente."""


class AuthError(NucleoError):
    """Credencial, sessao ou permissao invalida."""


class TenantError(NucleoError):
    """Tenant inexistente ou acesso cruzado entre tenants."""


class AutocriacaoError(NucleoError):
    """Transicao invalida no ciclo de autocriacao."""


class AprovacaoError(NucleoError):
    """Aprovacao invalida, expirada ou ja usada."""


class IndiceError(NucleoError):
    """Operacao invalida no indice vigente e superado."""


def agora_utc() -> datetime:
    return datetime.now(timezone.utc)


def _iso(momento: datetime) -> str:
    if momento.tzinfo is None:
        momento = momento.replace(tzinfo=timezone.utc)
    return momento.astimezone(timezone.utc).isoformat()


def _parse_iso(texto: str) -> datetime:
    return datetime.fromisoformat(texto)


def sha256_texto(texto: str) -> str:
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def sha256_arquivo(caminho: str | Path) -> str:
    digest = hashlib.sha256()
    with open(caminho, "rb") as arquivo:
        for bloco in iter(lambda: arquivo.read(65536), b""):
            digest.update(bloco)
    return digest.hexdigest()


# ---------------------------------------------------------------------------
# Item 14: banco e auth, migrations versionadas
# ---------------------------------------------------------------------------

MIGRATIONS: tuple[tuple[int, str, str], ...] = (
    (
        1,
        "tenants_e_usuarios",
        """
        CREATE TABLE tenants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            slug TEXT NOT NULL UNIQUE,
            criado_em TEXT NOT NULL
        );
        CREATE TABLE usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tenant_id INTEGER NOT NULL REFERENCES tenants(id),
            email TEXT NOT NULL,
            senha_hash TEXT NOT NULL,
            papel TEXT NOT NULL CHECK (papel IN ('owner','admin','member','viewer')),
            ativo INTEGER NOT NULL DEFAULT 1,
            criado_em TEXT NOT NULL,
            UNIQUE (tenant_id, email)
        );
        CREATE INDEX idx_usuarios_tenant ON usuarios(tenant_id);
        """,
    ),
    (
        2,
        "sessoes_e_aprovacoes",
        """
        CREATE TABLE sessoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tenant_id INTEGER NOT NULL REFERENCES tenants(id),
            usuario_id INTEGER NOT NULL REFERENCES usuarios(id),
            token_hash TEXT NOT NULL UNIQUE,
            criada_em TEXT NOT NULL,
            expira_em TEXT NOT NULL,
            revogada_em TEXT
        );
        CREATE INDEX idx_sessoes_tenant_usuario ON sessoes(tenant_id, usuario_id);
        CREATE TABLE aprovacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tenant_id INTEGER NOT NULL REFERENCES tenants(id),
            escopo TEXT NOT NULL,
            recurso_id INTEGER NOT NULL,
            token_hash TEXT NOT NULL UNIQUE,
            emitida_por TEXT NOT NULL,
            criada_em TEXT NOT NULL,
            expira_em TEXT NOT NULL,
            usada_em TEXT
        );
        CREATE INDEX idx_aprovacoes_recurso ON aprovacoes(tenant_id, escopo, recurso_id);
        """,
    ),
    (
        3,
        "autocriacao",
        """
        CREATE TABLE autocriacao_registros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tenant_id INTEGER NOT NULL REFERENCES tenants(id),
            nome TEXT NOT NULL,
            tipo TEXT NOT NULL,
            autor TEXT NOT NULL,
            conteudo TEXT NOT NULL,
            hash_conteudo TEXT NOT NULL,
            estado TEXT NOT NULL CHECK (estado IN
                ('registrado','testado','auditado','promovido','revogado','rejeitado')),
            teste_passou INTEGER,
            teste_executor TEXT,
            teste_evidencia TEXT,
            auditoria_aprovada INTEGER,
            auditor TEXT,
            auditoria_evidencia TEXT,
            criado_em TEXT NOT NULL,
            promovido_em TEXT,
            revogado_em TEXT,
            motivo_revogacao TEXT,
            UNIQUE (tenant_id, hash_conteudo)
        );
        CREATE TABLE autocriacao_eventos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tenant_id INTEGER NOT NULL REFERENCES tenants(id),
            registro_id INTEGER NOT NULL REFERENCES autocriacao_registros(id),
            evento TEXT NOT NULL,
            ator TEXT NOT NULL,
            detalhe TEXT NOT NULL,
            criado_em TEXT NOT NULL
        );
        """,
    ),
    (
        4,
        "indice_vigente_superado",
        """
        CREATE TABLE indice_conhecimento (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tenant_id INTEGER NOT NULL REFERENCES tenants(id),
            chave TEXT NOT NULL,
            conteudo TEXT NOT NULL,
            hash_conteudo TEXT NOT NULL,
            estado TEXT NOT NULL CHECK (estado IN ('vigente','superado')),
            substitui_id INTEGER REFERENCES indice_conhecimento(id),
            motivo TEXT,
            criado_em TEXT NOT NULL,
            superado_em TEXT
        );
        CREATE INDEX idx_indice_tenant_chave_estado
            ON indice_conhecimento(tenant_id, chave, estado);
        """,
    ),
    (
        5,
        "clientes_vinculos_e_excecoes_preco",
        """
        CREATE UNIQUE INDEX idx_tenants_nome_unico
            ON tenants(lower(trim(nome)));
        CREATE TABLE clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tenant_id INTEGER NOT NULL REFERENCES tenants(id),
            slug TEXT NOT NULL,
            nome TEXT NOT NULL,
            nome_normalizado TEXT NOT NULL,
            estado TEXT NOT NULL DEFAULT 'ativo'
                CHECK (estado IN ('ativo','inativo')),
            criado_em TEXT NOT NULL,
            UNIQUE (tenant_id, slug),
            UNIQUE (tenant_id, nome_normalizado)
        );
        CREATE TABLE usuario_clientes (
            tenant_id INTEGER NOT NULL REFERENCES tenants(id),
            usuario_id INTEGER NOT NULL REFERENCES usuarios(id),
            cliente_id INTEGER NOT NULL REFERENCES clientes(id),
            estado TEXT NOT NULL DEFAULT 'ativo'
                CHECK (estado IN ('ativo','revogado')),
            criado_em TEXT NOT NULL,
            revogado_em TEXT,
            PRIMARY KEY (tenant_id, usuario_id, cliente_id)
        );
        CREATE TABLE excecoes_preco (
            id TEXT PRIMARY KEY,
            tenant_id INTEGER NOT NULL REFERENCES tenants(id),
            cliente_slug TEXT NOT NULL,
            valor_centavos INTEGER NOT NULL CHECK (valor_centavos > 0),
            motivo TEXT NOT NULL,
            aprovado_por TEXT NOT NULL,
            criada_em TEXT NOT NULL,
            valida_ate TEXT NOT NULL,
            usada_em TEXT,
            usada_por TEXT
        );
        CREATE INDEX idx_excecoes_tenant_cliente
            ON excecoes_preco(tenant_id, cliente_slug);
        """,
    ),
    (
        6,
        "volta6_auth_poda_autocriacao",
        """
        CREATE TABLE tentativas_login (
            tenant_id INTEGER NOT NULL REFERENCES tenants(id),
            email TEXT NOT NULL,
            falhas INTEGER NOT NULL DEFAULT 0,
            bloqueado_ate TEXT,
            ultima_falha TEXT,
            PRIMARY KEY (tenant_id, email)
        );
        UPDATE indice_conhecimento SET estado = 'superado',
            superado_em = COALESCE(superado_em, criado_em),
            motivo = COALESCE(motivo, 'duplicado vigente podado na migration 6')
        WHERE estado = 'vigente' AND id NOT IN (
            SELECT MAX(id) FROM indice_conhecimento
            WHERE estado = 'vigente' GROUP BY tenant_id, chave);
        CREATE UNIQUE INDEX idx_indice_vigente_unico
            ON indice_conhecimento(tenant_id, chave)
            WHERE estado = 'vigente';
        CREATE TABLE pecas_instaladas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tenant_id INTEGER NOT NULL REFERENCES tenants(id),
            registro_id INTEGER NOT NULL
                REFERENCES autocriacao_registros(id),
            nome TEXT NOT NULL,
            tipo TEXT NOT NULL,
            hash_conteudo TEXT NOT NULL,
            conteudo TEXT NOT NULL,
            estado TEXT NOT NULL DEFAULT 'vigente'
                CHECK (estado IN ('vigente','superada','revogada')),
            instalado_por TEXT NOT NULL,
            instalado_em TEXT NOT NULL,
            sandbox_evidencia TEXT NOT NULL,
            UNIQUE (tenant_id, registro_id)
        );
        CREATE UNIQUE INDEX idx_peca_instalada_vigente
            ON pecas_instaladas(tenant_id, nome)
            WHERE estado = 'vigente';
        """,
    ),
)

VERSAO_SCHEMA = MIGRATIONS[-1][0]


def _checksum_migration(sql: str) -> str:
    return sha256_texto(" ".join(sql.split()))


def conectar(caminho: str | Path = ":memory:") -> sqlite3.Connection:
    """Abre conexao SQLite com chaves estrangeiras ligadas."""
    conn = sqlite3.connect(str(caminho), timeout=5.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 5000")
    if str(caminho) != ":memory:":
        conn.execute("PRAGMA journal_mode = WAL")
    return conn


def versao_atual(conn: sqlite3.Connection) -> int:
    existe = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='schema_migrations'"
    ).fetchone()
    if existe is None:
        return 0
    linha = conn.execute("SELECT COALESCE(MAX(versao), 0) AS v FROM schema_migrations").fetchone()
    return int(linha["v"])


def aplicar_migrations(conn: sqlite3.Connection, ate: int | None = None) -> list[int]:
    """Aplica migrations pendentes em ordem, uma transacao por versao.

    Idempotente: rodar de novo nao reaplica nada. Checksum gravado e
    conferido a cada execucao, entao editar migration ja aplicada quebra
    alto em vez de divergir em silencio. Retorna versoes aplicadas agora.
    """
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS schema_migrations (
            versao INTEGER PRIMARY KEY,
            nome TEXT NOT NULL,
            checksum TEXT NOT NULL,
            aplicada_em TEXT NOT NULL
        )
        """
    )
    conn.commit()
    aplicadas = {
        int(linha["versao"]): linha["checksum"]
        for linha in conn.execute("SELECT versao, checksum FROM schema_migrations")
    }
    alvo = VERSAO_SCHEMA if ate is None else ate
    if alvo < 0 or alvo > VERSAO_SCHEMA:
        raise MigrationError(f"versao alvo invalida: {alvo}")
    novas: list[int] = []
    for versao, nome, sql in MIGRATIONS:
        if versao > alvo:
            break
        checksum = _checksum_migration(sql)
        if versao in aplicadas:
            if aplicadas[versao] != checksum:
                raise MigrationError(
                    f"checksum divergente na migration {versao} ({nome}), "
                    "migration aplicada nao pode ser editada"
                )
            continue
        if versao != (max(aplicadas) + 1 if aplicadas else 1):
            raise MigrationError(f"migration fora de ordem: {versao}")
        try:
            conn.executescript("BEGIN;\n" + sql)
            conn.execute(
                "INSERT INTO schema_migrations (versao, nome, checksum, aplicada_em) "
                "VALUES (?, ?, ?, ?)",
                (versao, nome, checksum, _iso(agora_utc())),
            )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        aplicadas[versao] = checksum
        novas.append(versao)
    return novas


def abrir_banco(caminho: str | Path = ":memory:") -> sqlite3.Connection:
    """Conecta e aplica todas as migrations. Ponto de entrada padrao."""
    conn = conectar(caminho)
    aplicar_migrations(conn)
    return conn


# ---------------------------------------------------------------------------
# Item 14: banco e auth, papeis, tenant, backup e restore
# Item 15 e o CI, em scripts/ci_local.py e .github/workflows/ci.yml
# ---------------------------------------------------------------------------

PAPEIS = ("owner", "admin", "member", "viewer")

PERMISSOES: dict[str, frozenset[str]] = {
    "owner": frozenset({
        "ler", "escrever", "gerenciar_usuarios", "criar_owner",
        "criar_tenant", "listar_usuarios",
        "aprovar", "promover", "revogar", "publicar", "podar",
        "backup", "restaurar", "gerenciar_clientes", "publicar_fonte",
        "aprovar_excecao", "executar_sandbox",
    }),
    "admin": frozenset({
        "ler", "escrever", "gerenciar_usuarios", "listar_usuarios",
        "aprovar", "promover", "revogar", "publicar", "podar",
        "gerenciar_clientes", "executar_sandbox",
    }),
    "member": frozenset({"ler", "escrever", "executar_sandbox"}),
    "viewer": frozenset({"ler"}),
}

# Acoes sensiveis. Cada uma exige token de sessao valido do tenant e a
# permissao nomeada aqui, aplicada na funcao correspondente. As unicas
# excecoes sao os bootstraps declarados abaixo, uma vez cada, sob trava.
ACOES_SENSIVEIS: dict[str, str] = {
    "criar_tenant": "criar_tenant",
    "listar_usuarios": "listar_usuarios",
    "criar_usuario": "gerenciar_usuarios",
    "aprovar": "aprovar",
    "promover": "promover",
    "revogar": "revogar",
    "publicar": "publicar",
    "podar": "podar",
    "backup": "backup",
    "restore": "restaurar",
    "publicar_fonte": "publicar_fonte",
    "aprovar_excecao": "aprovar_excecao",
    "executar_sandbox": "executar_sandbox",
}

_ITERACOES_PADRAO = 120_000

# Teto de validade de sessao, volta 3. Padrao de 8 horas, maximo de 24
# horas. Validade acima do teto nao emite sessao, e sessao gravada com
# janela maior que o teto, por caminho antigo ou manual, nao valida.
VALIDADE_SESSAO_PADRAO_SEGUNDOS = 8 * 3600
VALIDADE_SESSAO_MAXIMA_SEGUNDOS = 24 * 3600

# Trava de bootstrap declarada, volta 3. Bootstrap so existe enquanto
# nao ha tenant nenhum, para o primeiro tenant, e enquanto o tenant nao
# tem usuario nenhum, para o primeiro usuario owner ou admin. A
# conferencia e a insercao rodam na mesma transacao imediata do SQLite,
# que serializa escritores concorrentes: quem perde a corrida relê o
# estado ja gravado e cai na regra normal, sessao valida obrigatoria.
# Token informado no bootstrap e barrado, para bootstrap nao virar
# caminho alternativo com sessao de outro tenant.
BOOTSTRAP_TRAVA = {
    "mecanismo": "transacao imediata do SQLite, BEGIN IMMEDIATE",
    "escopo": "primeiro tenant do banco e primeiro usuario do tenant",
    "fecha_quando": "primeiro tenant ou primeiro usuario gravado",
    "depois": "sessao valida obrigatoria, sem excecao",
}


@contextmanager
def _trava_bootstrap(conn: sqlite3.Connection):
    """Transacao imediata que serializa a conferencia e a insercao.

    Se a conexao ja esta em transacao do chamador, a trava e a dele e
    nada e confirmado aqui. Fora disso, BEGIN IMMEDIATE segura a escrita
    ate o fim, com busy_timeout da conexao esperando a vez.
    """
    if conn.in_transaction:
        yield
        return
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield
    except Exception:
        conn.rollback()
        raise
    conn.commit()


def tem_permissao(papel: str, acao: str) -> bool:
    return acao in PERMISSOES.get(papel, frozenset())


def exigir_permissao(papel: str, acao: str) -> None:
    if not tem_permissao(papel, acao):
        raise AuthError(f"papel {papel} sem permissao para {acao}")


def hash_senha(senha: str, iteracoes: int = _ITERACOES_PADRAO) -> str:
    if not senha:
        raise AuthError("senha vazia nao e aceita")
    salt = secrets.token_bytes(16)
    derivado = hashlib.pbkdf2_hmac("sha256", senha.encode("utf-8"), salt, iteracoes)
    return "pbkdf2_sha256${}${}${}".format(
        iteracoes,
        base64.b64encode(salt).decode("ascii"),
        base64.b64encode(derivado).decode("ascii"),
    )


def verificar_senha(senha: str, senha_hash: str) -> bool:
    try:
        algoritmo, iteracoes, salt_b64, hash_b64 = senha_hash.split("$")
        if algoritmo != "pbkdf2_sha256":
            return False
        salt = base64.b64decode(salt_b64)
        esperado = base64.b64decode(hash_b64)
        derivado = hashlib.pbkdf2_hmac(
            "sha256", senha.encode("utf-8"), salt, int(iteracoes)
        )
    except (ValueError, TypeError):
        return False
    return hmac.compare_digest(derivado, esperado)



_SENHAS_COMUNS = frozenset({
    "password1234", "senha123456", "123456789012", "qwerty123456",
    "admin123456", "nyroh123456", "letmein12345", "changeme123",
})
_EMAIL_RE = re.compile(
    r"^[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+"
    r"(?:\.[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+)*"
    r"@[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
    r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$")
LOGIN_MAX_FALHAS = 5
LOGIN_BLOQUEIO_SEGUNDOS = 15 * 60
_HASH_DUMMY = None


def _email_valido(email: object) -> str:
    """Email canonico validado, ou AuthError. Sem espaco nem chute."""
    if not isinstance(email, str):
        raise AuthError(f"email invalido: {email!r}")
    norm = email.strip().casefold()
    if len(norm) > 254 or not _EMAIL_RE.fullmatch(norm) or \
            ".." in norm or norm.split("@")[0].startswith(".") or \
            norm.split("@")[0].endswith(".") or \
            norm.rsplit(".", 1)[-1].isdigit():
        raise AuthError(f"email invalido: {email}")
    return norm


def _validar_senha(senha: object, email: str = "") -> None:
    """Politica de senha: 12+, letra, digito ou simbolo, nao comum."""
    if not isinstance(senha, str) or len(senha) < 12 or \
            len(senha) > 128 or senha != senha.strip() or \
            any(c.isspace() for c in senha) or \
            not any(c.isalpha() for c in senha) or \
            not any(c.isdigit() or not c.isalnum() for c in senha) or \
            senha.casefold() in _SENHAS_COMUNS or \
            (email and senha.casefold() in (
                email.split("@")[0], email)):
        raise AuthError(
            "senha fora da politica: minimo 12 caracteres, letra "
            "e digito ou simbolo, sem espaco, nao comum nem igual "
            "ao email")


def _hash_dummy() -> str:
    global _HASH_DUMMY
    if _HASH_DUMMY is None:
        _HASH_DUMMY = hash_senha("dummy-volta6-nao-e-senha-real-1")
    return _HASH_DUMMY


def _garantir_tabelas_volta6(conn: sqlite3.Connection) -> None:
    """Tabelas volta 6 em banco antigo ainda sem migration 6."""
    conn.execute(
        "CREATE TABLE IF NOT EXISTS tentativas_login ("
        " tenant_id INTEGER NOT NULL, email TEXT NOT NULL,"
        " falhas INTEGER NOT NULL DEFAULT 0, bloqueado_ate TEXT,"
        " ultima_falha TEXT, PRIMARY KEY (tenant_id, email))")
    conn.execute(
        "CREATE TABLE IF NOT EXISTS pecas_instaladas ("
        " id INTEGER PRIMARY KEY AUTOINCREMENT,"
        " tenant_id INTEGER NOT NULL, registro_id INTEGER NOT NULL,"
        " nome TEXT NOT NULL, tipo TEXT NOT NULL,"
        " hash_conteudo TEXT NOT NULL, conteudo TEXT NOT NULL,"
        " estado TEXT NOT NULL DEFAULT 'vigente',"
        " instalado_por TEXT NOT NULL, instalado_em TEXT NOT NULL,"
        " sandbox_evidencia TEXT NOT NULL,"
        " UNIQUE (tenant_id, registro_id))")


def _normalizar_nome(texto: object) -> str:
    """Nome comparavel: sem acento, sem caixa, espaco colapsado."""
    bruto = unicodedata.normalize("NFKD", str(texto or "").strip().casefold())
    bruto = "".join(c for c in bruto if not unicodedata.combining(c))
    return " ".join(
        "".join(c if c.isalnum() else " " for c in bruto).split())


def _slug_limpo(texto: object, campo: str = "slug") -> str:
    slug = _normalizar_nome(texto).replace(" ", "-")
    if not slug:
        raise TenantError(f"{campo} vazio nao identifica nada")
    return slug


def criar_tenant(
    conn: sqlite3.Connection,
    nome: str,
    slug: str,
    *,
    token_sessao: str | None = None,
    tenant_origem_id: int | None = None,
    agora: datetime | None = None,
) -> int:
    """Cria tenant com token de sessao valido de owner.

    Bootstrap declarado: o primeiro tenant do banco nasce sem sessao,
    porque ainda nao existe usuario para autenticar, uma unica vez e
    sob a trava de transacao imediata de BOOTSTRAP_TRAVA. Token
    informado no bootstrap e barrado. Existindo tenant, criar outro
    exige sessao valida de owner do tenant de origem informado, com
    permissao criar_tenant. Sem sessao, com sessao invalida, expirada,
    revogada ou sem a permissao, nada e criado. Quem perde a corrida
    do bootstrap relê o banco ja com tenant e cai nesta regra.
    """
    if not isinstance(nome, str) or not nome.strip():
        raise TenantError("tenant exige nome e slug")
    if not isinstance(slug, str) or not slug.strip():
        raise TenantError("tenant exige nome e slug")
    nome_limpo = " ".join(nome.split())
    slug_limpo = _slug_limpo(slug, "slug do tenant")
    with _trava_bootstrap(conn):
        total = conn.execute("SELECT COUNT(*) AS n FROM tenants").fetchone()["n"]
        if total == 0:
            if token_sessao:
                raise AuthError("bootstrap do banco nao aceita token de sessao")
            if tenant_origem_id is not None:
                raise AuthError("bootstrap do banco nao aceita tenant de origem")
        else:
            if tenant_origem_id is None:
                raise AuthError(
                    "criar tenant exige tenant de origem e token de sessao "
                    "valido de owner, bootstrap ja fechou"
                )
            _exigir_tenant(conn, tenant_origem_id)
            _exigir_sessao(
                conn, tenant_origem_id, token_sessao, "criar_tenant", agora=agora
            )
        # Nome de tenant e unico no banco inteiro, sem acento nem
        # caixa: Nyroh, NYROH e Nyroh com espaco a mais sao o mesmo
        # tenant e o segundo nao nasce com outro slug.
        nome_norm = _normalizar_nome(nome_limpo)
        for linha in conn.execute("SELECT nome, slug FROM tenants"):
            if _normalizar_nome(linha["nome"]) == nome_norm:
                raise TenantError(f"nome de tenant ja existe: {nome_limpo}")
            if linha["slug"] == slug_limpo:
                raise TenantError(f"slug ja existe: {slug_limpo}")
        try:
            cursor = conn.execute(
                "INSERT INTO tenants (nome, slug, criado_em) VALUES (?, ?, ?)",
                (nome_limpo, slug_limpo, _iso(agora or agora_utc())),
            )
        except sqlite3.IntegrityError as erro:
            raise TenantError(
                f"nome ou slug de tenant ja existe: {nome_limpo}") from erro
        return int(cursor.lastrowid)


def _exigir_tenant(conn: sqlite3.Connection, tenant_id: int) -> None:
    linha = conn.execute("SELECT id FROM tenants WHERE id = ?", (tenant_id,)).fetchone()
    if linha is None:
        raise TenantError(f"tenant inexistente: {tenant_id}")


def _resolver_ator(
    conn: sqlite3.Connection, tenant_id: int, ator: int | str | None
) -> sqlite3.Row:
    """Resolve ator real do tenant, por id ou email. Nome solto nao vale.

    Autorizacao aplicada exige usuario gravado, ativo e do mesmo tenant.
    Texto livre como "thomas" sem usuario correspondente e barrado.
    """
    if ator is None or (isinstance(ator, str) and not ator.strip()):
        raise AuthError("operacao exige ator identificado do tenant")
    if isinstance(ator, int):
        linha = conn.execute(
            "SELECT * FROM usuarios WHERE tenant_id = ? AND id = ? AND ativo = 1",
            (tenant_id, ator),
        ).fetchone()
    else:
        linha = conn.execute(
            "SELECT * FROM usuarios WHERE tenant_id = ? AND email = ? AND ativo = 1",
            (tenant_id, str(ator).strip().lower()),
        ).fetchone()
    if linha is None:
        raise AuthError("ator nao encontrado ou inativo neste tenant")
    return linha


def _exigir_ator_com_permissao(
    conn: sqlite3.Connection, tenant_id: int, ator: int | str | None, acao: str
) -> sqlite3.Row:
    linha = _resolver_ator(conn, tenant_id, ator)
    exigir_permissao(linha["papel"], acao)
    return linha


def _identidades_do_ator(linha: sqlite3.Row) -> set[str]:
    return {str(linha["id"]), linha["email"].strip().lower()}


def _mesma_identidade(ator: sqlite3.Row, identidade: str | None) -> bool:
    if not identidade:
        return False
    return identidade.strip().lower() in _identidades_do_ator(ator)


def criar_usuario(
    conn: sqlite3.Connection,
    tenant_id: int,
    email: str,
    senha: str,
    papel: str = "member",
    ator_id: int | str | None = None,
    token_sessao: str | None = None,
    agora: datetime | None = None,
) -> int:
    """Cria usuario com token de sessao valido e autorizacao aplicada.

    Bootstrap declarado: o primeiro usuario do tenant nasce sem
    sessao, porque ainda nao existe usuario para autenticar, e precisa
    ser owner ou admin, para o tenant nao nascer sem quem gerencie. E
    a unica excecao, uma vez, sob a trava de transacao imediata de
    BOOTSTRAP_TRAVA, e token informado no bootstrap e barrado. Quem
    perde a corrida do bootstrap relê o tenant ja com usuario e cai na
    regra normal. Depois do
    bootstrap, criar usuario exige token de sessao valido do tenant,
    com permissao gerenciar_usuarios. O ator e o usuario da sessao,
    ator_id informado precisa ser esse mesmo usuario. Criar owner ou
    admin exige sessao de owner, com a permissao criar_owner. Admin
    cria member e viewer, nunca owner.
    """
    if papel not in PAPEIS:
        raise AuthError(f"papel invalido: {papel}")
    email_norm = _email_valido(email)
    _validar_senha(senha, email_norm)
    senha_hash = hash_senha(senha)
    with _trava_bootstrap(conn):
        _exigir_tenant(conn, tenant_id)
        total = conn.execute(
            "SELECT COUNT(*) AS n FROM usuarios WHERE tenant_id = ?", (tenant_id,)
        ).fetchone()["n"]
        if total == 0:
            if token_sessao:
                raise AuthError("bootstrap do tenant nao aceita token de sessao")
            if papel not in ("owner", "admin"):
                raise AuthError(
                    "primeiro usuario do tenant precisa ser owner ou admin"
                )
        else:
            ator = _exigir_sessao(
                conn, tenant_id, token_sessao, "gerenciar_usuarios",
                agora=agora, ator=ator_id,
            )
            if papel in ("owner", "admin"):
                exigir_permissao(ator["papel"], "criar_owner")
        try:
            cursor = conn.execute(
                "INSERT INTO usuarios (tenant_id, email, senha_hash, papel, criado_em) "
                "VALUES (?, ?, ?, ?, ?)",
                (tenant_id, email_norm, senha_hash, papel, _iso(agora_utc())),
            )
        except sqlite3.IntegrityError as erro:
            raise AuthError(
                f"email ja existe neste tenant: {email_norm}"
            ) from erro
        return int(cursor.lastrowid)


def _usuario_publico(linha: sqlite3.Row) -> dict:
    return {
        "id": int(linha["id"]),
        "tenant_id": int(linha["tenant_id"]),
        "email": linha["email"],
        "papel": linha["papel"],
        "ativo": bool(linha["ativo"]),
    }


def buscar_usuario(
    conn: sqlite3.Connection,
    tenant_id: int,
    usuario_id: int,
    *,
    token_sessao: str | None = None,
    agora: datetime | None = None,
) -> dict | None:
    """Busca dentro do tenant, com token de sessao valido do tenant.

    Quem tem listar_usuarios, owner ou admin, busca qualquer usuario do
    tenant. Os demais so buscam a si mesmos. Sem sessao valida nao ha
    busca, e usuario de outro tenant continua nao existindo aqui.
    """
    _exigir_tenant(conn, tenant_id)
    ator = _exigir_sessao(conn, tenant_id, token_sessao, "ler", agora=agora)
    if int(ator["id"]) != usuario_id:
        exigir_permissao(ator["papel"], "listar_usuarios")
    linha = conn.execute(
        "SELECT * FROM usuarios WHERE tenant_id = ? AND id = ?",
        (tenant_id, usuario_id),
    ).fetchone()
    return _usuario_publico(linha) if linha else None


def listar_usuarios(
    conn: sqlite3.Connection,
    tenant_id: int,
    *,
    token_sessao: str | None = None,
    agora: datetime | None = None,
) -> list[dict]:
    """Lista usuarios com token de sessao valido e listar_usuarios.

    Owner e admin listam o proprio tenant. Member, viewer, sessao
    ausente, invalida, expirada, revogada ou de outro tenant barram
    sem revelar email, papel nem quantidade de usuarios.
    """
    _exigir_tenant(conn, tenant_id)
    _exigir_sessao(conn, tenant_id, token_sessao, "listar_usuarios", agora=agora)
    linhas = conn.execute(
        "SELECT * FROM usuarios WHERE tenant_id = ? ORDER BY id", (tenant_id,)
    ).fetchall()
    return [_usuario_publico(linha) for linha in linhas]


# ---------------------------------------------------------------------------
# Modelo tenant e cliente: nome unico, particao e vinculo de viewer
# ---------------------------------------------------------------------------

def _cliente_publico(linha: sqlite3.Row) -> dict:
    return {
        "id": int(linha["id"]),
        "tenant_id": int(linha["tenant_id"]),
        "slug": linha["slug"],
        "nome": linha["nome"],
        "estado": linha["estado"],
    }


def _buscar_cliente(conn: sqlite3.Connection, tenant_id: int,
                    slug: str) -> sqlite3.Row | None:
    try:
        return conn.execute(
            "SELECT * FROM clientes WHERE tenant_id = ? AND slug = ?",
            (tenant_id, slug),
        ).fetchone()
    except sqlite3.Error:
        return None


def criar_cliente(
    conn: sqlite3.Connection,
    tenant_id: int,
    nome: str,
    slug: str | None = None,
    *,
    token_sessao: str | None = None,
    agora: datetime | None = None,
) -> int:
    """Cria cliente do tenant com sessao owner ou admin.

    Nome e unico dentro do tenant sem acento nem caixa, slug e unico
    dentro do tenant e e a chave da particao de estado. Cliente com
    nome repetido e outro slug nao nasce, nem slug repetido com
    outro nome. Member e viewer nao criam cliente pelo modelo, a
    particao legada que a integracao registra sozinha nasce com
    nome igual ao slug e pode ser renomeada aqui pelo slug.
    """
    _exigir_tenant(conn, tenant_id)
    _exigir_sessao(conn, tenant_id, token_sessao, "gerenciar_clientes",
                   agora=agora)
    if not isinstance(nome, str) or not nome.strip():
        raise TenantError("cliente exige nome")
    nome_limpo = " ".join(nome.split())
    slug_limpo = _slug_limpo(slug if slug is not None else nome_limpo,
                             "slug do cliente")
    existente = _buscar_cliente(conn, tenant_id, slug_limpo)
    if existente is not None:
        if existente["nome"] == existente["slug"] and \
                _normalizar_nome(existente["nome"]) != _normalizar_nome(
                    nome_limpo):
            # Particao legada auto-registrada, nome igual ao slug:
            # o modelo adota o nome real sem trocar a particao.
            dono_nome = conn.execute(
                "SELECT id FROM clientes WHERE tenant_id = ?"
                " AND nome_normalizado = ? AND id != ?",
                (tenant_id, _normalizar_nome(nome_limpo),
                 int(existente["id"])),
            ).fetchone()
            if dono_nome is not None:
                raise TenantError(
                    f"nome de cliente ja existe neste tenant: {nome_limpo}")
            conn.execute(
                "UPDATE clientes SET nome = ?, nome_normalizado = ?"
                " WHERE id = ?",
                (nome_limpo, _normalizar_nome(nome_limpo),
                 int(existente["id"])),
            )
            conn.commit()
            return int(existente["id"])
        raise TenantError(f"slug de cliente ja existe: {slug_limpo}")
    try:
        cursor = conn.execute(
            "INSERT INTO clientes"
            " (tenant_id, slug, nome, nome_normalizado, criado_em)"
            " VALUES (?, ?, ?, ?, ?)",
            (tenant_id, slug_limpo, nome_limpo,
             _normalizar_nome(nome_limpo), _iso(agora or agora_utc())),
        )
    except sqlite3.IntegrityError as erro:
        raise TenantError(
            f"nome ou slug de cliente ja existe neste tenant: "
            f"{nome_limpo}") from erro
    conn.commit()
    return int(cursor.lastrowid)


def _registrar_cliente_particao(conn: sqlite3.Connection, tenant_id: int,
                                slug: str) -> dict | None:
    """Registra a particao cliente_id no modelo, se ainda nao existe.

    Porta interna da integracao depois de escrita autorizada: a
    particao deixa de ser texto livre e vira cliente do tenant com
    slug unico. Nome nasce igual ao slug, criar_cliente adota o
    nome real depois. Banco sem a migration 5 devolve None.
    """
    slug_limpo = _slug_limpo(slug, "cliente_id")
    if slug_limpo != slug:
        raise TenantError(f"cliente_id fora do slug canonico: {slug}")
    existente = _buscar_cliente(conn, tenant_id, slug_limpo)
    if existente is not None:
        return _cliente_publico(existente)
    try:
        cursor = conn.execute(
            "INSERT INTO clientes"
            " (tenant_id, slug, nome, nome_normalizado, criado_em)"
            " VALUES (?, ?, ?, ?, ?)",
            (tenant_id, slug_limpo, slug_limpo,
             _normalizar_nome(slug_limpo), _iso(agora_utc())),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        existente = _buscar_cliente(conn, tenant_id, slug_limpo)
        return _cliente_publico(existente) if existente else None
    except sqlite3.Error:
        return None
    linha = conn.execute(
        "SELECT * FROM clientes WHERE id = ?", (cursor.lastrowid,)
    ).fetchone()
    return _cliente_publico(linha)


def listar_clientes(
    conn: sqlite3.Connection,
    tenant_id: int,
    *,
    token_sessao: str | None = None,
    agora: datetime | None = None,
) -> list[dict]:
    """Clientes do tenant com sessao valida.

    Viewer so lista os clientes vinculados a ele. Viewer sem
    vinculo nao lista cliente nenhum: viewer e leitura vinculada,
    nunca leitura interna do tenant inteiro. Owner, admin e member
    listam o tenant inteiro.
    """
    _exigir_tenant(conn, tenant_id)
    ator = _exigir_sessao(conn, tenant_id, token_sessao, "ler", agora=agora)
    linhas = conn.execute(
        "SELECT * FROM clientes WHERE tenant_id = ? ORDER BY id",
        (tenant_id,),
    ).fetchall()
    if ator["papel"] == "viewer":
        vinculados = clientes_vinculados_usuario(
            conn, tenant_id, int(ator["id"]),
            token_sessao=token_sessao, agora=agora)
        linhas = [linha for linha in linhas
                  if linha["slug"] in vinculados]
    return [_cliente_publico(linha) for linha in linhas]


def vincular_usuario_cliente(
    conn: sqlite3.Connection,
    tenant_id: int,
    usuario: int | str,
    cliente_slug: str,
    *,
    token_sessao: str | None = None,
    agora: datetime | None = None,
) -> None:
    """Vincula usuario a cliente do tenant, sessao owner ou admin.

    Viewer vinculado so le as particoes dos clientes vinculados a
    ele na integracao. Usuario e cliente precisam ser deste tenant,
    cliente precisa existir no modelo, texto livre nao vincula.
    """
    _exigir_tenant(conn, tenant_id)
    _exigir_sessao(conn, tenant_id, token_sessao, "gerenciar_clientes",
                   agora=agora)
    alvo = _resolver_ator(conn, tenant_id, usuario)
    slug_limpo = _slug_limpo(cliente_slug, "cliente_slug")
    cliente = _buscar_cliente(conn, tenant_id, slug_limpo)
    if cliente is None:
        raise TenantError(
            f"cliente nao registrado neste tenant: {slug_limpo}")
    conn.execute(
        "INSERT INTO usuario_clientes"
        " (tenant_id, usuario_id, cliente_id, estado, criado_em)"
        " VALUES (?, ?, ?, 'ativo', ?)"
        " ON CONFLICT(tenant_id, usuario_id, cliente_id) DO UPDATE SET"
        " estado = 'ativo', revogado_em = NULL",
        (tenant_id, int(alvo["id"]), int(cliente["id"]),
         _iso(agora or agora_utc())),
    )
    conn.commit()


def revogar_vinculo_usuario_cliente(
    conn: sqlite3.Connection,
    tenant_id: int,
    usuario: int | str,
    cliente_slug: str,
    *,
    token_sessao: str | None = None,
    agora: datetime | None = None,
) -> None:
    """Revoga vinculo sem apagar o registro, sessao owner ou admin."""
    _exigir_tenant(conn, tenant_id)
    _exigir_sessao(conn, tenant_id, token_sessao, "gerenciar_clientes",
                   agora=agora)
    alvo = _resolver_ator(conn, tenant_id, usuario)
    cliente = _buscar_cliente(
        conn, tenant_id, _slug_limpo(cliente_slug, "cliente_slug"))
    if cliente is None:
        raise TenantError("cliente nao registrado neste tenant")
    cursor = conn.execute(
        "UPDATE usuario_clientes SET estado = 'revogado', revogado_em = ?"
        " WHERE tenant_id = ? AND usuario_id = ? AND cliente_id = ?"
        " AND estado = 'ativo'",
        (_iso(agora or agora_utc()), tenant_id, int(alvo["id"]),
         int(cliente["id"])),
    )
    conn.commit()
    if cursor.rowcount == 0:
        raise TenantError("vinculo ativo nao encontrado para revogar")


def clientes_vinculados_usuario(
    conn: sqlite3.Connection, tenant_id: int, usuario_id: int,
    *, token_sessao: str | None = None,
    agora: datetime | None = None,
) -> set[str]:
    """Slugs vinculados, so com sessao do proprio usuario ou admin.

    Sem token nao ha leitura de vinculo de tenant. Viewer consulta
    o proprio vinculo, owner e admin consultam qualquer um, member
    so o proprio.
    """
    ator = _exigir_sessao(conn, tenant_id, token_sessao, "ler",
                          agora=agora)
    if int(ator["id"]) != int(usuario_id) and ator["papel"] not in (
            "owner", "admin"):
        raise AuthError(
            "vinculo de outro usuario so owner ou admin consulta")
    try:
        return {
            linha["slug"] for linha in conn.execute(
                "SELECT c.slug AS slug FROM usuario_clientes v"
                " JOIN clientes c ON c.id = v.cliente_id"
                " AND c.tenant_id = v.tenant_id"
                " WHERE v.tenant_id = ? AND v.usuario_id = ?"
                " AND v.estado = 'ativo' AND c.estado = 'ativo'",
                (tenant_id, usuario_id),
            )
        }
    except sqlite3.Error:
        return set()


# ---------------------------------------------------------------------------
# Excecao de preco aprovada com sessao do nucleo
# ---------------------------------------------------------------------------

def aprovar_excecao_preco(
    conn: sqlite3.Connection,
    tenant_id: int,
    cliente_slug: str,
    valor_centavos: int,
    motivo: str,
    valida_ate: str | datetime,
    *,
    token_sessao: str | None = None,
    aprovado_por: int | str | None = None,
    agora: datetime | None = None,
) -> dict:
    """Aprova excecao de preco com sessao owner do tenant, owner-only.

    Aprovador e o usuario da sessao, nome livre nao aprova e
    aprovado_por informado precisa ser esse usuario. Cliente precisa
    existir no modelo do tenant, valor e centavos inteiros positivos
    e validade precisa estar no futuro. A excecao nasce com id unico,
    vale uma vez para aquele cliente e aquele valor, e e conferida
    pela integracao antes de preco fora da fonte gravar.
    """
    _exigir_tenant(conn, tenant_id)
    aprovador = _exigir_sessao(
        conn, tenant_id, token_sessao, "aprovar_excecao",
        agora=agora, ator=aprovado_por)
    if not isinstance(valor_centavos, int) \
            or isinstance(valor_centavos, bool) or valor_centavos <= 0:
        raise AprovacaoError("valor da excecao deve ser centavos positivos")
    if not isinstance(motivo, str) or not motivo.strip():
        raise AprovacaoError("excecao de preco exige motivo")
    slug_limpo = _slug_limpo(cliente_slug, "cliente_slug")
    if _buscar_cliente(conn, tenant_id, slug_limpo) is None:
        raise TenantError(
            f"cliente nao registrado neste tenant: {slug_limpo}")
    momento = agora or agora_utc()
    if isinstance(valida_ate, datetime):
        validade = valida_ate
    else:
        try:
            validade = _parse_iso(str(valida_ate))
        except (TypeError, ValueError) as erro:
            raise AprovacaoError("valida_ate deve ser ISO 8601") from erro
    if validade.tzinfo is None:
        validade = validade.replace(tzinfo=timezone.utc)
    if validade <= momento:
        raise AprovacaoError("excecao de preco ja nasce expirada")
    excecao_id = uuid.uuid4().hex
    conn.execute(
        "INSERT INTO excecoes_preco"
        " (id, tenant_id, cliente_slug, valor_centavos, motivo,"
        " aprovado_por, criada_em, valida_ate)"
        " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (excecao_id, tenant_id, slug_limpo, valor_centavos,
         motivo.strip(), aprovador["email"], _iso(momento),
         _iso(validade)),
    )
    conn.commit()
    return {
        "id": excecao_id,
        "aprovacao_id": excecao_id,
        "tenant_id": tenant_id,
        "cliente_slug": slug_limpo,
        "cliente_id": slug_limpo,
        "valor_centavos": valor_centavos,
        "motivo": motivo.strip(),
        "aprovado_por": aprovador["email"],
        "criada_em": _iso(momento),
        "valida_ate": _iso(validade),
        "usada_em": None,
    }


def conferir_excecao_preco(
    conn: sqlite3.Connection,
    tenant_id: int,
    cliente_slug: str,
    valor_centavos: int,
    excecao_id: object,
    agora: datetime | None = None,
    token_sessao: str | None = None,
) -> dict | None:
    """Excecao valida para tenant, cliente e valor, ou None.

    Conferir exige sessao de escrita do tenant: sem token nao ha
    oraculo de excecao de preco. Id inventado, de outro tenant,
    outro cliente, outro valor, expirada ou ja usada nao confere.
    Nao consome.
    """
    _exigir_sessao(conn, tenant_id, token_sessao, "escrever",
                   agora=agora)
    if not isinstance(excecao_id, str) or not excecao_id.strip():
        return None
    try:
        linha = conn.execute(
            "SELECT * FROM excecoes_preco WHERE id = ? AND tenant_id = ?",
            (excecao_id.strip(), tenant_id),
        ).fetchone()
    except sqlite3.Error:
        return None
    if linha is None:
        return None
    momento = agora or agora_utc()
    if linha["cliente_slug"] != cliente_slug \
            or int(linha["valor_centavos"]) != valor_centavos \
            or linha["usada_em"] is not None \
            or _parse_iso(linha["valida_ate"]) <= momento:
        return None
    return dict(linha)


def consumir_excecao_preco(
    conn: sqlite3.Connection,
    tenant_id: int,
    cliente_slug: str,
    valor_centavos: int,
    excecao_id: str,
    *,
    token_sessao: str | None = None,
    agora: datetime | None = None,
) -> dict:
    """Consome a excecao uma unica vez, com sessao de escrita."""
    usuario = _exigir_sessao(
        conn, tenant_id, token_sessao, "escrever", agora=agora)
    excecao = conferir_excecao_preco(
        conn, tenant_id, cliente_slug, valor_centavos, excecao_id,
        agora=agora, token_sessao=token_sessao)
    if excecao is None:
        raise AprovacaoError(
            "excecao de preco invalida, expirada, usada ou de outro "
            "cliente, valor ou tenant")
    cursor = conn.execute(
        "UPDATE excecoes_preco SET usada_em = ?, usada_por = ?"
        " WHERE id = ? AND usada_em IS NULL",
        (_iso(agora or agora_utc()), usuario["email"], excecao_id.strip()),
    )
    conn.commit()
    if cursor.rowcount == 0:
        raise AprovacaoError("excecao de preco ja usada, uso e unico")
    excecao["usada_em"] = _iso(agora or agora_utc())
    excecao["usada_por"] = usuario["email"]
    return excecao


def autenticar(
    conn: sqlite3.Connection,
    tenant_id: int,
    email: str,
    senha: str,
    validade_segundos: int = VALIDADE_SESSAO_PADRAO_SEGUNDOS,
    agora: datetime | None = None,
) -> str:
    """Confere senha e devolve token de sessao em claro uma unica vez.

    Volta 6: email validado, rate limit com lockout persistido por
    tenant e email apos LOGIN_MAX_FALHAS falhas, e verificacao
    dummy com o mesmo custo PBKDF2 quando usuario nao existe, esta
    inativo ou o email e invalido, para tempo nao revelar cadastro.
    Bloqueado nao autentica nem com senha certa ate o bloqueio
    vencer. Sucesso zera as falhas. No banco fica so o hash do
    token. Validade respeita o teto de 24 horas.
    """
    if (
        not isinstance(validade_segundos, int)
        or isinstance(validade_segundos, bool)
        or validade_segundos <= 0
        or validade_segundos > VALIDADE_SESSAO_MAXIMA_SEGUNDOS
    ):
        raise AuthError(
            "validade de sessao fora do teto de "
            f"{VALIDADE_SESSAO_MAXIMA_SEGUNDOS} segundos: {validade_segundos!r}"
        )
    momento = agora or agora_utc()
    if momento.tzinfo is None:
        momento = momento.replace(tzinfo=timezone.utc)
    try:
        email_norm = _email_valido(email)
    except AuthError:
        verificar_senha(str(senha or ""), _hash_dummy())
        raise AuthError("credencial invalida") from None
    _garantir_tabelas_volta6(conn)
    tentativa = conn.execute(
        "SELECT * FROM tentativas_login"
        " WHERE tenant_id = ? AND email = ?",
        (tenant_id, email_norm)).fetchone()
    bloqueado_ate = None
    if tentativa is not None and tentativa["bloqueado_ate"]:
        bloqueado_ate = _parse_iso(tentativa["bloqueado_ate"])
        if bloqueado_ate.tzinfo is None:
            bloqueado_ate = bloqueado_ate.replace(
                tzinfo=timezone.utc)
    linha = conn.execute(
        "SELECT * FROM usuarios WHERE tenant_id = ? AND email = ?"
        " AND ativo = 1",
        (tenant_id, email_norm),
    ).fetchone()
    # Dummy verify sempre que nao ha hash real para conferir, e
    # tambem bloqueado, para custo nao virar oraculo.
    hash_conferir = linha["senha_hash"] if linha is not None \
        else _hash_dummy()
    senha_ok = isinstance(senha, str) and \
        verificar_senha(senha, hash_conferir) and linha is not None
    if bloqueado_ate is not None and bloqueado_ate > momento:
        raise AuthError(
            "credencial invalida, login temporariamente bloqueado "
            "por excesso de falhas")
    if not senha_ok:
        falhas = (int(tentativa["falhas"]) if tentativa else 0) + 1
        novo_bloqueio = None
        if falhas >= LOGIN_MAX_FALHAS:
            novo_bloqueio = _iso(momento + timedelta(
                seconds=LOGIN_BLOQUEIO_SEGUNDOS))
            falhas = 0
        conn.execute(
            "INSERT INTO tentativas_login"
            " (tenant_id, email, falhas, bloqueado_ate, ultima_falha)"
            " VALUES (?, ?, ?, ?, ?)"
            " ON CONFLICT(tenant_id, email) DO UPDATE SET"
            " falhas = excluded.falhas,"
            " bloqueado_ate = excluded.bloqueado_ate,"
            " ultima_falha = excluded.ultima_falha",
            (tenant_id, email_norm, falhas, novo_bloqueio,
             _iso(momento)))
        conn.commit()
        raise AuthError("credencial invalida")
    conn.execute(
        "UPDATE tentativas_login SET falhas = 0, bloqueado_ate = NULL"
        " WHERE tenant_id = ? AND email = ?",
        (tenant_id, email_norm))
    token = secrets.token_urlsafe(32)
    conn.execute(
        "INSERT INTO sessoes (tenant_id, usuario_id, token_hash,"
        " criada_em, expira_em) VALUES (?, ?, ?, ?, ?)",
        (tenant_id, int(linha["id"]), sha256_texto(token),
         _iso(momento),
         _iso(momento + timedelta(seconds=validade_segundos))),
    )
    conn.commit()
    return token


def _linha_sessao(
    conn: sqlite3.Connection,
    tenant_id: int,
    token: str | None,
    agora: datetime | None = None,
) -> sqlite3.Row:
    """Usuario da sessao, se o token for valido neste tenant agora.

    Token ausente, vazio, desconhecido, revogado, expirado, de usuario
    inativo ou de outro tenant barra com AuthError. Sessao gravada com
    janela maior que o teto de 24 horas tambem barra, mesmo sem ter
    expirado, para sessao antiga ou manual nao furar o teto. E esta
    conferencia que toda acao sensivel usa, sem caminho alternativo
    por ator solto.
    """
    if not isinstance(token, str) or not token.strip():
        raise AuthError("acao sensivel exige token de sessao valido")
    momento = agora or agora_utc()
    linha = conn.execute(
        """
        SELECT u.*, s.criada_em AS sessao_criada_em,
               s.expira_em AS sessao_expira_em FROM sessoes s
        JOIN usuarios u ON u.id = s.usuario_id AND u.tenant_id = s.tenant_id
        WHERE s.tenant_id = ? AND s.token_hash = ? AND s.revogada_em IS NULL
          AND u.ativo = 1
        """,
        (tenant_id, sha256_texto(token)),
    ).fetchone()
    if linha is None:
        raise AuthError("sessao invalida")
    criada_em = _parse_iso(linha["sessao_criada_em"])
    expira_em = _parse_iso(linha["sessao_expira_em"])
    if expira_em - criada_em > timedelta(
        seconds=VALIDADE_SESSAO_MAXIMA_SEGUNDOS
    ):
        raise AuthError("sessao acima do teto de validade, nao valida")
    if criada_em > momento:
        raise AuthError("sessao ainda nao vigente")
    if expira_em <= momento:
        raise AuthError("sessao expirada")
    return linha


def validar_sessao(
    conn: sqlite3.Connection,
    tenant_id: int,
    token: str,
    agora: datetime | None = None,
) -> dict:
    """Valida sessao dentro do tenant. Token de outro tenant nao vale."""
    return _usuario_publico(_linha_sessao(conn, tenant_id, token, agora=agora))


def _exigir_sessao(
    conn: sqlite3.Connection,
    tenant_id: int,
    token_sessao: str | None,
    acao: str | None = None,
    agora: datetime | None = None,
    ator: int | str | None = None,
) -> sqlite3.Row:
    """Exige sessao valida e, se pedida, a permissao da acao sensivel.

    O ator da acao e o usuario da sessao. Ator informado por
    compatibilidade precisa ser esse mesmo usuario, por id ou email,
    senao a acao barra em vez de trocar de identidade em silencio.
    """
    linha = _linha_sessao(conn, tenant_id, token_sessao, agora=agora)
    if acao is not None:
        exigir_permissao(linha["papel"], acao)
    if ator is not None and not _mesma_identidade(linha, str(ator)):
        raise AuthError("ator informado nao corresponde ao usuario da sessao")
    return linha


def revogar_sessao(
    conn: sqlite3.Connection,
    tenant_id: int,
    token: str,
    agora: datetime | None = None,
) -> None:
    momento = agora or agora_utc()
    cursor = conn.execute(
        "UPDATE sessoes SET revogada_em = ? "
        "WHERE tenant_id = ? AND token_hash = ? AND revogada_em IS NULL",
        (_iso(momento), tenant_id, sha256_texto(token)),
    )
    conn.commit()
    if cursor.rowcount == 0:
        raise AuthError("sessao nao encontrada para revogar")


def _mesmo_arquivo(a: Path, b: Path) -> bool:
    try:
        if a.resolve() == b.resolve():
            return True
    except OSError:
        pass
    try:
        return a.exists() and b.exists() and \
            a.stat().st_ino == b.stat().st_ino and \
            a.stat().st_dev == b.stat().st_dev
    except OSError:
        return False


def _proteger_arquivo(caminho: Path) -> None:
    try:
        os.chmod(caminho, 0o600)
    except OSError:
        pass


def _copiar_banco(origem: Path, destino: Path, sobrescrever: bool) -> dict:
    """Copia consistente atomica, sem destruir destino em falha.

    Volta 6: origem igual ao destino, mesmo caminho resolvido ou
    mesmo inode por hardlink, barra antes de tocar em nada.
    Copia vai para temporario no mesmo diretorio, com permissao
    0600, e so troca pelo destino com os.replace ao final.
    Sobrescrever preserva copia anterior do destino ao lado,
    sufixo .pre-restore, para restore nunca destruir o que havia.
    """
    if _mesmo_arquivo(origem, destino):
        raise NucleoError(
            "origem e destino sao o mesmo arquivo, backup ou "
            "restore sobre si mesmo nao destroi o banco")
    if destino.exists() and not sobrescrever:
        raise NucleoError(f"destino ja existe: {destino}")
    destino.parent.mkdir(parents=True, exist_ok=True)
    fd, temporario_texto = tempfile.mkstemp(
        prefix=destino.name + ".tmp-", dir=str(destino.parent))
    os.close(fd)
    temporario = Path(temporario_texto)
    preservado = None
    try:
        temporario.unlink()
        fonte = conectar(origem)
        try:
            alvo = sqlite3.connect(str(temporario))
            try:
                fonte.backup(alvo)
            finally:
                alvo.close()
        finally:
            fonte.close()
        _proteger_arquivo(temporario)
        if destino.exists() and sobrescrever:
            preservado = destino.with_name(
                destino.name + ".pre-restore-"
                + datetime.now(timezone.utc).strftime(
                    "%Y%m%d%H%M%S%f") + ".bak")
            os.replace(destino, preservado)
            _proteger_arquivo(preservado)
        try:
            os.replace(temporario, destino)
        except BaseException:
            if preservado is not None and not destino.exists():
                os.replace(preservado, destino)
                preservado = None
            raise
        _proteger_arquivo(destino)
    finally:
        if temporario.exists():
            temporario.unlink()
    info = {
        "arquivo": str(destino),
        "sha256": sha256_arquivo(destino),
        "bytes": destino.stat().st_size,
        "permissoes": "0600",
    }
    if preservado is not None:
        info["destino_anterior_preservado"] = str(preservado)
    return info


# Arquivo de backup protegido e criptografado, executavel so com
# biblioteca padrao: PBKDF2-HMAC-SHA256 deriva chaves de cifra e
# MAC, fluxo HMAC em modo contador cifra, encrypt-then-MAC confere
# antes de decifrar. Formato NYROH-BKP1, cabecalho JSON com salt,
# nonce e iteracoes, ciphertext e MAC final de 32 bytes.
_MAGIC_BACKUP = b"NYROH-BKP1\n"


def _chaves_backup(senha: str, salt: bytes, iteracoes: int):
    material = hashlib.pbkdf2_hmac(
        "sha256", senha.encode("utf-8"), salt, iteracoes, dklen=64)
    return material[:32], material[32:]


def _fluxo_backup(chave: bytes, nonce: bytes, tamanho: int) -> bytes:
    saida = bytearray()
    contador = 0
    while len(saida) < tamanho:
        saida.extend(hmac.new(
            chave, nonce + contador.to_bytes(8, "big"),
            hashlib.sha256).digest())
        contador += 1
    return bytes(saida[:tamanho])


def _criptografar_backup(dados: bytes, senha: str) -> bytes:
    _validar_senha(senha)
    salt = secrets.token_bytes(16)
    nonce = secrets.token_bytes(16)
    iteracoes = 200_000
    chave_cifra, chave_mac = _chaves_backup(senha, salt, iteracoes)
    fluxo = _fluxo_backup(chave_cifra, nonce, len(dados))
    cifrado = bytes(a ^ b for a, b in zip(dados, fluxo))
    cabecalho = json.dumps({
        "salt": base64.b64encode(salt).decode("ascii"),
        "nonce": base64.b64encode(nonce).decode("ascii"),
        "iteracoes": iteracoes,
        "algoritmo": "pbkdf2-hmac-sha256+hmac-stream+encrypt-then-mac",
    }, sort_keys=True).encode("utf-8")
    corpo = _MAGIC_BACKUP + len(cabecalho).to_bytes(4, "big") + \
        cabecalho + cifrado
    mac = hmac.new(chave_mac, corpo, hashlib.sha256).digest()
    return corpo + mac


def _descriptografar_backup(bruto: bytes, senha: str | None) -> bytes:
    if not bruto.startswith(_MAGIC_BACKUP):
        raise NucleoError("arquivo nao e backup criptografado Nyroh")
    if not senha:
        raise AuthError(
            "backup criptografado exige senha_backup do owner")
    resto = bruto[len(_MAGIC_BACKUP):]
    if len(resto) < 4 + 32:
        raise NucleoError("backup criptografado truncado")
    tamanho = int.from_bytes(resto[:4], "big")
    cabecalho = resto[4:4 + tamanho]
    cifrado_e_mac = resto[4 + tamanho:]
    if len(cabecalho) != tamanho or len(cifrado_e_mac) < 32:
        raise NucleoError("backup criptografado truncado")
    cifrado, mac = cifrado_e_mac[:-32], cifrado_e_mac[-32:]
    try:
        meta = json.loads(cabecalho.decode("utf-8"))
        salt = base64.b64decode(meta["salt"])
        nonce = base64.b64decode(meta["nonce"])
        iteracoes = int(meta["iteracoes"])
    except (ValueError, KeyError, TypeError) as erro:
        raise NucleoError("cabecalho de backup invalido") from erro
    if not (10_000 <= iteracoes <= 2_000_000):
        raise NucleoError("iteracoes de backup fora do teto")
    chave_cifra, chave_mac = _chaves_backup(senha, salt, iteracoes)
    corpo = bruto[:-32]
    esperado = hmac.new(chave_mac, corpo, hashlib.sha256).digest()
    if not hmac.compare_digest(mac, esperado):
        raise AuthError(
            "senha de backup errada ou arquivo adulterado, MAC "
            "nao confere e nada e restaurado")
    fluxo = _fluxo_backup(chave_cifra, nonce, len(cifrado))
    return bytes(a ^ b for a, b in zip(cifrado, fluxo))


def _exigir_sessao_no_arquivo(
    caminho_db: Path,
    tenant_id: int | None,
    token_sessao: str | None,
    acao: str,
    agora: datetime | None = None,
) -> dict:
    if tenant_id is None:
        raise AuthError(
            f"acao sensivel {acao} exige tenant e token de sessao valido")
    if not caminho_db.is_file():
        raise NucleoError(f"banco nao existe: {caminho_db}")
    conn = conectar(caminho_db)
    try:
        linha = _exigir_sessao(conn, tenant_id, token_sessao, acao,
                               agora=agora)
        if linha["papel"] != "owner":
            raise AuthError(
                f"{acao} de banco e owner-only, admin nao {acao}")
        return _usuario_publico(linha)
    except sqlite3.Error as erro:
        raise AuthError(
            f"sessao nao conferivel neste banco: {erro}") from erro
    finally:
        conn.close()


def _recuperacao_owner_no_arquivo(
        caminho_db: Path, tenant_id: int | None,
        email: str | None, senha: str | None) -> dict:
    """Recuperacao de backup antigo: credencial owner do backup.

    Sessao gravada em backup velho expira, e isso nao pode trancar
    o owner fora do proprio banco. Quem prova email e senha de
    usuario owner ativo gravado no backup recupera, sem sessao
    vigente. Senha errada, usuario nao owner ou de outro tenant
    barra, com verificacao dummy quando nao ha usuario.
    """
    if tenant_id is None or not email or not senha:
        raise AuthError(
            "recuperacao exige tenant, email e senha do owner "
            "gravado no backup")
    try:
        email_norm = _email_valido(email)
    except AuthError:
        verificar_senha(senha, _hash_dummy())
        raise AuthError("credencial de recuperacao invalida") from None
    conn = conectar(caminho_db)
    try:
        linha = conn.execute(
            "SELECT * FROM usuarios WHERE tenant_id = ? AND email = ?"
            " AND ativo = 1", (tenant_id, email_norm)).fetchone()
        hash_conferir = linha["senha_hash"] if linha else _hash_dummy()
        ok = verificar_senha(senha, hash_conferir)
        if linha is None or not ok or linha["papel"] != "owner":
            raise AuthError("credencial de recuperacao invalida")
        return _usuario_publico(linha)
    except sqlite3.Error as erro:
        raise AuthError(
            f"recuperacao nao conferivel neste backup: {erro}"
        ) from erro
    finally:
        conn.close()


def backup_banco(
    origem: str | Path,
    destino: str | Path,
    sobrescrever: bool = False,
    *,
    tenant_id: int | None = None,
    token_sessao: str | None = None,
    agora: datetime | None = None,
    senha_backup: str | None = None,
) -> dict:
    """Backup owner-only, mesmo caminho barrado, arquivo 0600.

    Com ``senha_backup``, destino e arquivo criptografado
    NYROH-BKP1 com MAC, nao SQLite legivel. Sem senha, copia
    SQLite consistente protegida por permissao 0600.
    """
    origem_path = Path(origem)
    destino_path = Path(destino)
    if not origem_path.is_file():
        raise NucleoError(f"banco de origem nao existe: {origem_path}")
    if _mesmo_arquivo(origem_path, destino_path):
        raise NucleoError(
            "origem e destino sao o mesmo arquivo, backup sobre "
            "si mesmo nao destroi o banco")
    _exigir_sessao_no_arquivo(
        origem_path, tenant_id, token_sessao, "backup", agora=agora)
    if senha_backup is None:
        return _copiar_banco(origem_path, destino_path, sobrescrever)
    if destino_path.exists() and not sobrescrever:
        raise NucleoError(f"destino ja existe: {destino_path}")
    destino_path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporario_texto = tempfile.mkstemp(
        prefix=destino_path.name + ".tmp-",
        dir=str(destino_path.parent))
    os.close(fd)
    temporario = Path(temporario_texto)
    try:
        info = _copiar_banco(origem_path, temporario, True)
        bruto = temporario.read_bytes()
        cifrado = _criptografar_backup(bruto, senha_backup)
        temporario.write_bytes(cifrado)
        _proteger_arquivo(temporario)
        preservado = None
        if destino_path.exists() and sobrescrever:
            preservado = destino_path.with_name(
                destino_path.name + ".pre-restore-"
                + datetime.now(timezone.utc).strftime(
                    "%Y%m%d%H%M%S%f") + ".bak")
            os.replace(destino_path, preservado)
            _proteger_arquivo(preservado)
        os.replace(temporario, destino_path)
        _proteger_arquivo(destino_path)
    finally:
        if temporario.exists():
            temporario.unlink()
    resultado = {
        "arquivo": str(destino_path),
        "sha256": sha256_arquivo(destino_path),
        "bytes": destino_path.stat().st_size,
        "criptografado": True,
        "permissoes": "0600",
    }
    if preservado is not None:
        resultado["destino_anterior_preservado"] = str(preservado)
    return resultado


def restaurar_banco(
    backup: str | Path,
    destino: str | Path,
    sobrescrever: bool = False,
    *,
    tenant_id: int | None = None,
    token_sessao: str | None = None,
    agora: datetime | None = None,
    senha_backup: str | None = None,
    recuperacao_owner_email: str | None = None,
    recuperacao_owner_senha: str | None = None,
) -> dict:
    """Restore owner-only sem destruir destino nem backup.

    Mesmo caminho barra. Backup criptografado exige
    ``senha_backup`` e MAC confere antes de qualquer escrita.
    Sessao owner gravada no backup autoriza; backup antigo com
    sessao expirada recupera pela credencial owner gravada nele,
    ``recuperacao_owner_email`` e ``recuperacao_owner_senha``.
    Sobrescrever preserva o destino anterior ao lado.
    """
    backup_path = Path(backup)
    destino_path = Path(destino)
    if not backup_path.is_file():
        raise NucleoError(f"backup nao existe: {backup_path}")
    if _mesmo_arquivo(backup_path, destino_path):
        raise NucleoError(
            "backup e destino sao o mesmo arquivo, restore sobre "
            "si mesmo nao destroi o banco")
    bruto = backup_path.read_bytes()
    temporario = None
    caminho_sqlite = backup_path
    try:
        if bruto.startswith(_MAGIC_BACKUP):
            dados = _descriptografar_backup(bruto, senha_backup)
            fd, temporario_texto = tempfile.mkstemp(
                prefix="nyroh-restore-", suffix=".db")
            os.close(fd)
            temporario = Path(temporario_texto)
            temporario.write_bytes(dados)
            _proteger_arquivo(temporario)
            caminho_sqlite = temporario
        conferencia = conectar(caminho_sqlite)
        try:
            resultado = conferencia.execute(
                "PRAGMA integrity_check").fetchone()[0]
            if resultado != "ok":
                raise NucleoError(
                    f"backup corrompido, integrity_check: {resultado}")
            versao = versao_atual(conferencia)
        finally:
            conferencia.close()
        try:
            _exigir_sessao_no_arquivo(
                caminho_sqlite, tenant_id, token_sessao, "restaurar",
                agora=agora)
        except AuthError:
            if recuperacao_owner_email is None and \
                    recuperacao_owner_senha is None:
                raise
            _recuperacao_owner_no_arquivo(
                caminho_sqlite, tenant_id, recuperacao_owner_email,
                recuperacao_owner_senha)
        info = _copiar_banco(caminho_sqlite, destino_path, sobrescrever)
        info["versao_schema"] = versao
        info["criptografado"] = bruto.startswith(_MAGIC_BACKUP)
        return info
    finally:
        if temporario is not None and temporario.exists():
            temporario.unlink()


# ---------------------------------------------------------------------------
# Item 16: aprovacao de uso unico e autocriacao governada
# ---------------------------------------------------------------------------

ESCOPO_PROMOVER = "promover_autocriacao"
VALIDADE_APROVACAO_MAXIMA_SEGUNDOS = 3600

# Catalogo fechado de escopos de aprovacao. Escopo fora daqui nao emite
# nem consome aprovacao. Escopo novo so entra editando este catalogo,
# com recurso e permissao nomeados, nunca por texto livre do chamador.
CATALOGO_ESCOPOS_APROVACAO: dict[str, dict[str, str]] = {
    ESCOPO_PROMOVER: {
        "permissao": "aprovar",
        "recurso": "autocriacao_registros",
        "descricao": "promover peca autocriada testada e auditada",
    },
}

ESCOPOS_APROVACAO = tuple(CATALOGO_ESCOPOS_APROVACAO)


def _exigir_escopo_aprovacao(escopo: str) -> dict[str, str]:
    entrada = CATALOGO_ESCOPOS_APROVACAO.get(escopo)
    if entrada is None:
        raise AprovacaoError(
            f"escopo de aprovacao fora do catalogo fechado: {escopo!r}, "
            f"escopos aceitos: {', '.join(ESCOPOS_APROVACAO)}"
        )
    return entrada


def _barrar_autoaprovacao(
    conn: sqlite3.Connection, tenant_id: int, registro_id: int, ator: sqlite3.Row
) -> sqlite3.Row:
    """Autoaprovacao proibida: aprovador nao e autor, executor nem auditor."""
    linha = _buscar_autocriacao(conn, tenant_id, registro_id)
    papeis_na_peca = (
        ("autor", linha["autor"]),
        ("executor do teste", linha["teste_executor"]),
        ("auditor", linha["auditor"]),
    )
    for papel_na_peca, identidade in papeis_na_peca:
        if _mesma_identidade(ator, identidade):
            raise AprovacaoError(
                f"autoaprovacao proibida: aprovador e o {papel_na_peca} da peca"
            )
    return linha


def emitir_aprovacao(
    conn: sqlite3.Connection,
    tenant_id: int,
    escopo: str,
    recurso_id: int,
    emitida_por: int | str,
    validade_segundos: int = 900,
    agora: datetime | None = None,
    token_sessao: str | None = None,
) -> str:
    """Emite aprovacao de uso unico com token de sessao valido.

    Escopo precisa estar no catalogo fechado. Quem emite e o usuario da
    sessao, com permissao aprovar, e emitida_por precisa ser esse mesmo
    usuario. Nome solto, id de outro ou sessao invalida nao emitem. No
    escopo de promocao de autocriacao, o registro precisa existir e o
    aprovador nao pode ser autor, executor do teste nem auditor da
    peca. Token em claro sai uma vez, no banco fica so o hash e o
    email de quem aprovou.
    """
    _exigir_tenant(conn, tenant_id)
    entrada = _exigir_escopo_aprovacao(escopo)
    if not isinstance(validade_segundos, int) or \
            isinstance(validade_segundos, bool) or \
            validade_segundos <= 0 or \
            validade_segundos > VALIDADE_APROVACAO_MAXIMA_SEGUNDOS:
        raise AprovacaoError(
            "validade da aprovacao fora do teto de "
            f"{VALIDADE_APROVACAO_MAXIMA_SEGUNDOS} segundos")
    if not isinstance(recurso_id, int) or isinstance(recurso_id, bool) or recurso_id <= 0:
        raise AprovacaoError(f"recurso de aprovacao invalido: {recurso_id!r}")
    aprovador = _exigir_sessao(
        conn, tenant_id, token_sessao, entrada["permissao"],
        agora=agora, ator=emitida_por,
    )
    if escopo == ESCOPO_PROMOVER:
        _barrar_autoaprovacao(conn, tenant_id, recurso_id, aprovador)
    momento = agora or agora_utc()
    token = secrets.token_urlsafe(32)
    conn.execute(
        "INSERT INTO aprovacoes "
        "(tenant_id, escopo, recurso_id, token_hash, emitida_por, criada_em, expira_em) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (
            tenant_id,
            escopo,
            recurso_id,
            sha256_texto(token),
            aprovador["email"],
            _iso(momento),
            _iso(momento + timedelta(seconds=validade_segundos)),
        ),
    )
    conn.commit()
    return token


def _buscar_aprovacao(
    conn: sqlite3.Connection, tenant_id: int, escopo: str, recurso_id: int, token: str
) -> sqlite3.Row:
    linha = conn.execute(
        "SELECT * FROM aprovacoes WHERE tenant_id = ? AND token_hash = ?",
        (tenant_id, sha256_texto(token)),
    ).fetchone()
    if linha is None:
        raise AprovacaoError("aprovacao nao encontrada")
    if linha["escopo"] != escopo or int(linha["recurso_id"]) != recurso_id:
        raise AprovacaoError("aprovacao emitida para outro escopo ou recurso")
    return linha


def consumir_aprovacao(
    conn: sqlite3.Connection,
    tenant_id: int,
    escopo: str,
    recurso_id: int,
    token: str,
    agora: datetime | None = None,
    token_sessao: str | None = None,
) -> None:
    """Consome aprovacao uma unica vez, com token de sessao valido.

    Escopo fora do catalogo fechado barra sem consumir. Sessao invalida
    ou sem permissao aprovar tambem barra sem consumir, para ninguem
    queimar aprovacao alheia sem sessao.
    """
    entrada = _exigir_escopo_aprovacao(escopo)
    _exigir_sessao(
        conn, tenant_id, token_sessao, entrada["permissao"], agora=agora
    )
    momento = agora or agora_utc()
    linha = _buscar_aprovacao(conn, tenant_id, escopo, recurso_id, token)
    if linha["usada_em"] is not None:
        raise AprovacaoError("aprovacao ja usada, uso e unico")
    criada = _parse_iso(linha["criada_em"])
    expira = _parse_iso(linha["expira_em"])
    if criada.tzinfo is None:
        criada = criada.replace(tzinfo=timezone.utc)
    if expira.tzinfo is None:
        expira = expira.replace(tzinfo=timezone.utc)
    if criada > momento or expira - criada > timedelta(
            seconds=VALIDADE_APROVACAO_MAXIMA_SEGUNDOS):
        raise AprovacaoError(
            "aprovacao fora do teto de validade, nao consome")
    if expira <= momento:
        raise AprovacaoError("aprovacao expirada")
    cursor = conn.execute(
        "UPDATE aprovacoes SET usada_em = ? WHERE id = ? AND usada_em IS NULL",
        (_iso(momento), int(linha["id"])),
    )
    conn.commit()
    if cursor.rowcount == 0:
        raise AprovacaoError("aprovacao ja usada, uso e unico")


def _json_canonico(valor: dict) -> str:
    return json.dumps(valor, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _validar_evidencia(evidencia: dict, etapa: str, resultado_esperado: str) -> dict:
    """Evidencia estruturada obrigatoria, texto livre nao entra.

    Schema minimo: tipo, referencia e resultado, todos texto nao vazio.
    Teste exige tambem comando. Auditoria exige tambem criterio. O campo
    resultado precisa bater com o desfecho declarado da etapa. Detalhes
    extras entram em "detalhes", como dicionario serializavel em JSON.
    """
    if not isinstance(evidencia, dict):
        raise AutocriacaoError(
            f"evidencia de {etapa} precisa ser estruturada, dicionario com "
            "tipo, referencia e resultado"
        )
    obrigatorios = ["tipo", "referencia", "resultado"]
    obrigatorios.append("comando" if etapa == "teste" else "criterio")
    for campo in obrigatorios:
        valor = evidencia.get(campo)
        if not isinstance(valor, str) or not valor.strip():
            raise AutocriacaoError(f"evidencia de {etapa} sem campo obrigatorio: {campo}")
    if evidencia["resultado"].strip().lower() != resultado_esperado:
        raise AutocriacaoError(
            f"evidencia de {etapa} com resultado divergente do desfecho: "
            f"esperado {resultado_esperado}"
        )
    detalhes = evidencia.get("detalhes", {})
    if not isinstance(detalhes, dict):
        raise AutocriacaoError(f"evidencia de {etapa}: detalhes precisa ser dicionario")
    limpa = {
        campo: evidencia[campo].strip() for campo in obrigatorios
    }
    limpa["resultado"] = resultado_esperado
    limpa["detalhes"] = detalhes
    try:
        _json_canonico(limpa)
    except (TypeError, ValueError) as erro:
        raise AutocriacaoError(f"evidencia de {etapa} nao serializavel em JSON") from erro
    return limpa


def _evidencia_gravada(texto: str | None) -> dict | None:
    if not texto:
        return None
    try:
        valor = json.loads(texto)
    except ValueError:
        return {"tipo": "legado_texto_livre", "referencia": texto, "resultado": "indefinido"}
    return valor if isinstance(valor, dict) else None


def _evento_autocriacao(
    conn: sqlite3.Connection, tenant_id: int, registro_id: int,
    evento: str, ator: str, detalhe: dict,
) -> None:
    conn.execute(
        "INSERT INTO autocriacao_eventos "
        "(tenant_id, registro_id, evento, ator, detalhe, criado_em) VALUES (?, ?, ?, ?, ?, ?)",
        (tenant_id, registro_id, evento, ator, _json_canonico(detalhe), _iso(agora_utc())),
    )


def registrar_autocriacao(
    conn: sqlite3.Connection,
    tenant_id: int,
    nome: str,
    tipo: str,
    autor: str,
    conteudo: str,
    *,
    token_sessao: str | None = None,
    agora: datetime | None = None,
) -> int:
    """Registra peca autocriada com hash do conteudo. Duplicado nao entra.

    Token de sessao e obrigatorio, volta 5: o autor e o usuario da
    sessao, com permissao de escrita, e autor informado precisa ser
    esse usuario. Nome livre, sem token ou com token de viewer nao
    registra nada neste tenant.
    """
    _exigir_tenant(conn, tenant_id)
    usuario = _exigir_sessao(
        conn, tenant_id, token_sessao, "escrever",
        agora=agora, ator=autor)
    autor = usuario["email"]
    autoridade = "sessao_nucleo"
    if not conteudo.strip():
        raise AutocriacaoError("conteudo vazio nao entra no registro")
    digest = sha256_texto(conteudo)
    try:
        cursor = conn.execute(
            "INSERT INTO autocriacao_registros "
            "(tenant_id, nome, tipo, autor, conteudo, hash_conteudo, estado, criado_em) "
            "VALUES (?, ?, ?, ?, ?, ?, 'registrado', ?)",
            (tenant_id, nome, tipo, autor, conteudo, digest, _iso(agora_utc())),
        )
        registro_id = int(cursor.lastrowid)
        _evento_autocriacao(
            conn, tenant_id, registro_id, "registrado", autor,
            {"hash_conteudo": digest, "nome": nome, "tipo": tipo,
             "autoridade": autoridade},
        )
        conn.commit()
    except sqlite3.IntegrityError as erro:
        conn.rollback()
        raise AutocriacaoError("conteudo ja registrado neste tenant, hash duplicado") from erro
    return registro_id


def registrar_autocriacao_com_sessao(
    conn: sqlite3.Connection,
    tenant_id: int,
    nome: str,
    tipo: str,
    conteudo: str,
    *,
    token_sessao: str | None = None,
    agora: datetime | None = None,
) -> int:
    """Registra autocriacao exigindo sessao do nucleo.

    Autor derivado da sessao, nunca texto livre de quem chama.
    Member, admin e owner escrevem, viewer nao registra.
    """
    _exigir_tenant(conn, tenant_id)
    usuario = _exigir_sessao(
        conn, tenant_id, token_sessao, "escrever", agora=agora)
    return registrar_autocriacao(
        conn, tenant_id, nome, tipo, usuario["email"], conteudo,
        token_sessao=token_sessao, agora=agora)


def _buscar_autocriacao(conn: sqlite3.Connection, tenant_id: int, registro_id: int) -> sqlite3.Row:
    linha = conn.execute(
        "SELECT * FROM autocriacao_registros WHERE tenant_id = ? AND id = ?",
        (tenant_id, registro_id),
    ).fetchone()
    if linha is None:
        raise AutocriacaoError(f"registro nao encontrado neste tenant: {registro_id}")
    return linha


def _exigir_leitura_interna(conn, tenant_id, token_sessao, agora):
    """Leitura interna do tenant: sessao valida, viewer fora.

    Viewer e leitura vinculada a cliente, nao le autocriacao nem
    indice interno do tenant.
    """
    ator = _exigir_sessao(conn, tenant_id, token_sessao, "ler",
                          agora=agora)
    if ator["papel"] == "viewer":
        raise AuthError(
            "viewer vinculado a cliente nao le registro interno "
            "do tenant")
    return ator


def estado_autocriacao(conn: sqlite3.Connection, tenant_id: int,
                       registro_id: int, *,
                       token_sessao: str | None = None,
                       agora: datetime | None = None) -> dict:
    _exigir_leitura_interna(conn, tenant_id, token_sessao, agora)
    linha = _buscar_autocriacao(conn, tenant_id, registro_id)
    return {
        "id": int(linha["id"]),
        "tenant_id": int(linha["tenant_id"]),
        "nome": linha["nome"],
        "tipo": linha["tipo"],
        "autor": linha["autor"],
        "hash_conteudo": linha["hash_conteudo"],
        "estado": linha["estado"],
        "teste_passou": None if linha["teste_passou"] is None else bool(linha["teste_passou"]),
        "teste_executor": linha["teste_executor"],
        "teste_evidencia": _evidencia_gravada(linha["teste_evidencia"]),
        "auditoria_aprovada": (
            None if linha["auditoria_aprovada"] is None else bool(linha["auditoria_aprovada"])
        ),
        "auditor": linha["auditor"],
        "auditoria_evidencia": _evidencia_gravada(linha["auditoria_evidencia"]),
        "promovido_em": linha["promovido_em"],
        "revogado_em": linha["revogado_em"],
        "motivo_revogacao": linha["motivo_revogacao"],
    }


def registrar_teste_autocriacao(
    conn: sqlite3.Connection,
    tenant_id: int,
    registro_id: int,
    executor: str,
    passou: bool,
    evidencia: dict,
    *,
    token_sessao: str | None = None,
    agora: datetime | None = None,
) -> None:
    """Teste com evidencia estruturada: tipo, comando, referencia, resultado.

    Token de sessao e obrigatorio: executor e o usuario da sessao
    e executor informado precisa ser ele. Sem token nao registra
    teste, texto livre nao testa.
    """
    usuario = _exigir_sessao(
        conn, tenant_id, token_sessao, "escrever",
        agora=agora, ator=executor)
    executor = usuario["email"]
    autoridade = "sessao_nucleo"
    linha = _buscar_autocriacao(conn, tenant_id, registro_id)
    if linha["estado"] not in ("registrado", "testado"):
        raise AutocriacaoError(f"teste nao aceito no estado {linha['estado']}")
    evidencia_limpa = _validar_evidencia(
        evidencia, "teste", "passou" if passou else "falhou"
    )
    conn.execute(
        "UPDATE autocriacao_registros SET estado = 'testado', teste_passou = ?, "
        "teste_executor = ?, teste_evidencia = ? WHERE tenant_id = ? AND id = ?",
        (1 if passou else 0, executor, _json_canonico(evidencia_limpa), tenant_id, registro_id),
    )
    _evento_autocriacao(
        conn, tenant_id, registro_id, "teste", executor,
        {"passou": passou, "evidencia": evidencia_limpa,
         "autoridade": autoridade},
    )
    conn.commit()


def registrar_auditoria_autocriacao(
    conn: sqlite3.Connection,
    tenant_id: int,
    registro_id: int,
    auditor: str,
    aprovada: bool,
    evidencia: dict,
    *,
    token_sessao: str | None = None,
    agora: datetime | None = None,
) -> None:
    """Auditor diferente do autor e de quem testou, evidencia estruturada.

    Token de sessao e obrigatorio: auditor e o usuario da sessao e
    auditor informado precisa ser ele. Sem token nao audita.
    Evidencia de auditoria: tipo, criterio, referencia e resultado, com
    resultado aprovada ou reprovada batendo com o desfecho declarado.
    """
    usuario = _exigir_sessao(
        conn, tenant_id, token_sessao, "escrever",
        agora=agora, ator=auditor)
    auditor = usuario["email"]
    autoridade = "sessao_nucleo"
    linha = _buscar_autocriacao(conn, tenant_id, registro_id)
    if linha["estado"] != "testado":
        raise AutocriacaoError("auditoria exige teste registrado antes")
    if auditor.strip().lower() in (
        linha["autor"].strip().lower(),
        (linha["teste_executor"] or "").strip().lower(),
    ):
        raise AutocriacaoError("auditor precisa ser diferente de autor e executor do teste")
    evidencia_limpa = _validar_evidencia(
        evidencia, "auditoria", "aprovada" if aprovada else "reprovada"
    )
    novo_estado = "auditado" if aprovada else "rejeitado"
    conn.execute(
        "UPDATE autocriacao_registros SET estado = ?, auditoria_aprovada = ?, "
        "auditor = ?, auditoria_evidencia = ? WHERE tenant_id = ? AND id = ?",
        (
            novo_estado, 1 if aprovada else 0, auditor,
            _json_canonico(evidencia_limpa), tenant_id, registro_id,
        ),
    )
    _evento_autocriacao(
        conn, tenant_id, registro_id, "auditoria", auditor,
        {"aprovada": aprovada, "evidencia": evidencia_limpa,
         "autoridade": autoridade},
    )
    conn.commit()


def registrar_teste_autocriacao_com_sessao(
    conn: sqlite3.Connection,
    tenant_id: int,
    registro_id: int,
    passou: bool,
    evidencia: dict,
    *,
    token_sessao: str | None = None,
    agora: datetime | None = None,
) -> None:
    """Registra teste exigindo sessao, executor derivado dela."""
    usuario = _exigir_sessao(
        conn, tenant_id, token_sessao, "escrever", agora=agora)
    registrar_teste_autocriacao(
        conn, tenant_id, registro_id, usuario["email"], passou, evidencia,
        token_sessao=token_sessao, agora=agora)


def registrar_auditoria_autocriacao_com_sessao(
    conn: sqlite3.Connection,
    tenant_id: int,
    registro_id: int,
    aprovada: bool,
    evidencia: dict,
    *,
    token_sessao: str | None = None,
    agora: datetime | None = None,
) -> None:
    """Registra auditoria exigindo sessao, auditor derivado dela.

    Auditor continua precisando ser diferente de autor e executor,
    agora comparados pelo email da sessao, nao por nome livre.
    """
    usuario = _exigir_sessao(
        conn, tenant_id, token_sessao, "escrever", agora=agora)
    registrar_auditoria_autocriacao(
        conn, tenant_id, registro_id, usuario["email"], aprovada,
        evidencia, token_sessao=token_sessao, agora=agora)


# Sandbox real da autocriacao, volta 8, item 16. Peca so executa
# dentro do bubblewrap provado por sonda na mesma configuracao: sem
# rede, sistema de arquivos minimo somente leitura, escrita so no
# /tmp em tmpfs com tamanho fechado, uid/gid 65534, ambiente limpo,
# limites de CPU, memoria, arquivo, descritores e tempo de parede.
# Sem bwrap, com bwrap que nao prova o isolamento ou com sonda
# divergente, nada executa, fail closed, para qualquer papel,
# member incluido. Nao existe caminho de subprocesso comum.
SANDBOX_BWRAP_ENV = "NYROH_BWRAP_CAMINHO"
_SANDBOX_TIMEOUT_SEGUNDOS = 5
_SANDBOX_LIMITES = {
    "cpu_segundos": 4,
    "memoria_bytes": 256 * 1024 * 1024,
    "arquivo_bytes": 8 * 1024 * 1024,
    "descritores": 64,
    "tmpfs_bytes": 16 * 1024 * 1024,
    "timeout_segundos": _SANDBOX_TIMEOUT_SEGUNDOS,
}
_SANDBOX_SONDA = """
import json, os, socket
def tenta(fn):
    try:
        fn(); return True
    except Exception:
        return False
def rede():
    s = socket.socket(); s.settimeout(2)
    try:
        s.connect(("1.1.1.1", 53))
    finally:
        s.close()
print(json.dumps({
    "uid": os.getuid(),
    "gid": os.getgid(),
    "sem_etc_passwd": not os.path.exists("/etc/passwd"),
    "sem_home": not os.path.exists("/home"),
    "raiz_somente_leitura": not tenta(
        lambda: open("/usr/nyroh-sonda", "w")),
    "tmp_gravavel": tenta(
        lambda: open("/tmp/nyroh-sonda", "w").write("ok")),
    "rede_morta": not tenta(rede),
    "ambiente_limpo": not any(
        chave.startswith("NYROH_") for chave in os.environ),
}, sort_keys=True))
"""


class SandboxIndisponivelError(AutocriacaoError):
    """Bubblewrap ausente ou isolamento nao provado, nada executa."""


def _caminho_bwrap() -> str:
    declarado = os.environ.get(SANDBOX_BWRAP_ENV)
    if declarado:
        caminho = Path(declarado)
        if caminho.is_file() and os.access(caminho, os.X_OK):
            return str(caminho)
        raise SandboxIndisponivelError(
            f"bubblewrap declarado em {SANDBOX_BWRAP_ENV} nao "
            "existe ou nao executa, sandbox nao provada e nada "
            "executa, fail closed")
    encontrado = shutil.which("bwrap") or (
        "/usr/bin/bwrap" if Path("/usr/bin/bwrap").is_file() else None)
    if not encontrado:
        raise SandboxIndisponivelError(
            "bubblewrap (bwrap) indisponivel neste host, sandbox "
            "nao provada e nada executa, fail closed")
    return encontrado


def _versao_bwrap(caminho: str) -> str:
    try:
        processo = subprocess.run(
            [caminho, "--version"], capture_output=True, text=True,
            timeout=5, env={"PATH": "/usr/bin:/bin"})
    except (OSError, subprocess.TimeoutExpired) as erro:
        raise SandboxIndisponivelError(
            "bubblewrap nao responde a versao, sandbox nao "
            "provada e nada executa") from erro
    versao = (processo.stdout or processo.stderr or "").strip()
    if processo.returncode != 0 or "bubblewrap" not in versao:
        raise SandboxIndisponivelError(
            "bubblewrap nao se identifica, sandbox nao provada "
            "e nada executa")
    return versao


def _comando_bwrap(bwrap: str, arquivo_peca: Path) -> list[str]:
    executavel = Path(sys.executable).resolve()
    comando = [
        bwrap,
        "--unshare-all",
        "--uid", "65534", "--gid", "65534",
        "--die-with-parent", "--new-session",
        "--cap-drop", "ALL", "--hostname", "sandbox",
        "--clearenv",
        "--setenv", "PATH", "/usr/bin:/bin",
        "--setenv", "HOME", "/tmp",
        "--setenv", "LANG", "C.UTF-8",
        "--setenv", "PYTHONDONTWRITEBYTECODE", "1",
        "--ro-bind", "/usr", "/usr",
    ]
    for nome in ("bin", "lib", "lib64", "sbin"):
        alvo = Path("/") / nome
        if alvo.is_symlink():
            destino = os.readlink(alvo)
            if destino.startswith("usr/"):
                comando += ["--symlink", destino, f"/{nome}"]
    prefixo = Path(sys.prefix).resolve()
    for raiz in (prefixo, executavel.parent):
        texto = str(raiz)
        if texto != "/usr" and not texto.startswith("/usr/") \
                and raiz.is_dir():
            comando += ["--ro-bind", texto, texto]
    comando += [
        "--dev", "/dev",
        "--size", str(_SANDBOX_LIMITES["tmpfs_bytes"]),
        "--tmpfs", "/tmp",
        "--ro-bind", str(arquivo_peca), "/peca.py",
        "--chdir", "/tmp",
        str(executavel), "-I", "/peca.py",
    ]
    return comando


def _limites_sandbox() -> None:
    resource.setrlimit(
        resource.RLIMIT_CPU,
        (_SANDBOX_LIMITES["cpu_segundos"],
         _SANDBOX_LIMITES["cpu_segundos"] + 1))
    resource.setrlimit(
        resource.RLIMIT_AS,
        (_SANDBOX_LIMITES["memoria_bytes"],) * 2)
    resource.setrlimit(
        resource.RLIMIT_FSIZE,
        (_SANDBOX_LIMITES["arquivo_bytes"],) * 2)
    resource.setrlimit(
        resource.RLIMIT_NOFILE,
        (_SANDBOX_LIMITES["descritores"],) * 2)
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))


def _rodar_bwrap(bwrap: str, conteudo: str,
                 pasta: Path) -> tuple[int, str]:
    arquivo_peca = pasta / "peca.py"
    arquivo_peca.write_text(conteudo, encoding="utf-8")
    arquivo_saida = pasta / "saida.txt"
    try:
        with open(arquivo_saida, "wb") as saida:
            processo = subprocess.run(
                _comando_bwrap(bwrap, arquivo_peca),
                cwd=pasta, env={"PATH": "/usr/bin:/bin"},
                stdin=subprocess.DEVNULL, stdout=saida,
                stderr=subprocess.STDOUT,
                timeout=_SANDBOX_TIMEOUT_SEGUNDOS,
                preexec_fn=_limites_sandbox)
        exit_code = processo.returncode
    except subprocess.TimeoutExpired as erro:
        raise AutocriacaoError(
            "sandbox bubblewrap estourou o timeout de "
            f"{_SANDBOX_TIMEOUT_SEGUNDOS} segundos, peca nao "
            "promove") from erro
    except OSError as erro:
        raise SandboxIndisponivelError(
            "bubblewrap nao executou, sandbox nao provada e "
            f"nada promove: {erro}") from erro
    saida_texto = arquivo_saida.read_bytes()[:65536].decode(
        "utf-8", errors="replace")
    return exit_code, saida_texto


def _provar_sandbox(bwrap: str, pasta: Path) -> dict:
    """Sonda na mesma configuracao, antes de a peca executar."""
    exit_code, saida = _rodar_bwrap(bwrap, _SANDBOX_SONDA, pasta)
    try:
        sonda = json.loads(saida.strip().splitlines()[-1])
    except (ValueError, IndexError) as erro:
        raise SandboxIndisponivelError(
            "sonda da sandbox bubblewrap nao provou isolamento, "
            "nada executa, fail closed") from erro
    esperado = {
        "uid": 65534, "gid": 65534, "sem_etc_passwd": True,
        "sem_home": True, "raiz_somente_leitura": True,
        "tmp_gravavel": True, "rede_morta": True,
        "ambiente_limpo": True,
    }
    if exit_code != 0 or sonda != esperado:
        raise SandboxIndisponivelError(
            "sonda da sandbox bubblewrap divergiu do isolamento "
            f"exigido, nada executa: {sonda!r}")
    return sonda


def _executar_sandbox(conteudo: str, hash_esperado: str) -> dict:
    """Executa a peca so na sandbox bubblewrap provada.

    Sonda primeiro, na mesma configuracao, sem rede, raiz minima
    somente leitura, escrita so no tmpfs, uid 65534 e ambiente
    limpo. Depois a peca, com limites de recurso e timeout.
    Evidencia diz somente o que foi executado e provado: versao
    do bwrap, sonda, limites, exit code e hashes. Bubblewrap
    ausente ou sonda divergente levanta SandboxIndisponivelError
    e a peca nem comeca. Peca que falha ou estoura o tempo nao
    promove nem instala.
    """
    if sha256_texto(conteudo) != hash_esperado:
        raise AutocriacaoError(
            "hash do conteudo diverge, sandbox nao executa outra peca")
    bwrap = _caminho_bwrap()
    versao = _versao_bwrap(bwrap)
    with tempfile.TemporaryDirectory(prefix="nyroh-sandbox-") as nome:
        pasta = Path(nome)
        sonda = _provar_sandbox(bwrap, pasta)
        exit_code, saida = _rodar_bwrap(bwrap, conteudo, pasta)
    evidencia = {
        "tipo": "sandbox_bubblewrap",
        "comando": (
            "bwrap --unshare-all --uid 65534 --gid 65534 "
            "--cap-drop ALL --clearenv --ro-bind /usr /usr "
            "--dev /dev --tmpfs /tmp --ro-bind <peca> /peca.py "
            "--chdir /tmp python3 -I /peca.py"),
        "referencia": f"sha256:{hash_esperado}",
        "resultado": "passou" if exit_code == 0 else "falhou",
        "detalhes": {
            "sandbox": "bubblewrap",
            "bwrap_versao": versao,
            "sonda": sonda,
            "rede": "sem rede, namespace proprio",
            "sistema_arquivos": (
                "minimo somente leitura, escrita so no /tmp tmpfs"),
            "limites": dict(_SANDBOX_LIMITES),
            "exit_code": exit_code,
            "hash_conteudo": hash_esperado,
            "hash_saida": sha256_texto(saida),
        },
    }
    if exit_code != 0:
        erro = AutocriacaoError(
            f"sandbox bubblewrap falhou com exit {exit_code}, "
            "peca nao promove nem instala")
        erro.evidencia = evidencia  # type: ignore[attr-defined]
        raise erro
    return evidencia


def executar_teste_sandbox_autocriacao(
        conn: sqlite3.Connection, tenant_id: int, registro_id: int,
        *, token_sessao: str | None = None,
        agora: datetime | None = None) -> dict:
    """Testa executando a peca na sandbox provada e grava a evidencia.

    Executor e o usuario da sessao com permissao executar_sandbox,
    owner, admin ou member. Member so executa dentro da sandbox
    bubblewrap provada pela sonda: sem bwrap ou sem prova, levanta
    SandboxIndisponivelError e nenhum teste e registrado, nem como
    falha da peca. Evidencia nasce da execucao real do conteudo
    gravado, nunca de alegacao de quem chama.
    """
    usuario = _exigir_sessao(
        conn, tenant_id, token_sessao, "executar_sandbox",
        agora=agora)
    linha = _buscar_autocriacao(conn, tenant_id, registro_id)
    try:
        evidencia = _executar_sandbox(
            linha["conteudo"], linha["hash_conteudo"])
        passou = True
    except SandboxIndisponivelError:
        raise
    except AutocriacaoError as erro:
        evidencia = getattr(erro, "evidencia", None) or {
            "tipo": "sandbox_bubblewrap",
            "comando": "bwrap <peca nao executada>",
            "referencia": f"sha256:{linha['hash_conteudo']}",
            "resultado": "falhou",
            "detalhes": {
                "sandbox": "bubblewrap",
                "hash_conteudo": linha["hash_conteudo"],
                "erro": str(erro),
            },
        }
        passou = False
    registrar_teste_autocriacao(
        conn, tenant_id, registro_id, usuario["email"], passou,
        evidencia, token_sessao=token_sessao, agora=agora)
    return evidencia


def pecas_instaladas(conn: sqlite3.Connection, tenant_id: int, *,
                     token_sessao: str | None = None,
                     agora: datetime | None = None) -> list[dict]:
    """Registro de pecas instaladas vigentes, sessao interna."""
    _exigir_leitura_interna(conn, tenant_id, token_sessao, agora)
    _garantir_tabelas_volta6(conn)
    return [dict(linha) for linha in conn.execute(
        "SELECT id, tenant_id, registro_id, nome, tipo,"
        " hash_conteudo, estado, instalado_por, instalado_em"
        " FROM pecas_instaladas WHERE tenant_id = ?"
        " AND estado = 'vigente' ORDER BY id", (tenant_id,))]


def promover_autocriacao(
    conn: sqlite3.Connection,
    tenant_id: int,
    registro_id: int,
    token_aprovacao: str,
    agora: datetime | None = None,
    ator_id: int | str | None = None,
    token_sessao: str | None = None,
) -> None:
    """Promove com token de sessao valido e autoaprovacao proibida.

    Exige sessao valida do tenant com permissao promover, promotor fora
    dos papeis da peca, teste aprovado com evidencia estruturada,
    auditoria aprovada com evidencia estruturada, hash conferindo e
    aprovacao de uso unico dentro da validade, emitida por aprovador
    autorizado e diferente de autor, executor e auditor. Tentativa
    barrada nao consome a aprovacao.
    """
    promotor = _exigir_sessao(
        conn, tenant_id, token_sessao, "promover", agora=agora, ator=ator_id
    )
    linha = _buscar_autocriacao(conn, tenant_id, registro_id)
    for papel_na_peca, identidade in (
        ("autor", linha["autor"]),
        ("executor do teste", linha["teste_executor"]),
        ("auditor", linha["auditor"]),
    ):
        if _mesma_identidade(promotor, identidade):
            raise AuthError(f"promotor nao pode ser o {papel_na_peca} da peca")
    if linha["estado"] != "auditado":
        raise AutocriacaoError(f"promocao exige estado auditado, atual: {linha['estado']}")
    if not linha["teste_passou"]:
        raise AutocriacaoError("promocao exige teste aprovado")
    if not linha["auditoria_aprovada"]:
        raise AutocriacaoError("promocao exige auditoria aprovada")
    evidencia_teste = _evidencia_gravada(linha["teste_evidencia"]) or {}
    if evidencia_teste.get("resultado") != "passou" or not evidencia_teste.get("comando"):
        raise AutocriacaoError("promocao exige evidencia estruturada de teste aprovado")
    evidencia_auditoria = _evidencia_gravada(linha["auditoria_evidencia"]) or {}
    if evidencia_auditoria.get("resultado") != "aprovada" or not evidencia_auditoria.get("criterio"):
        raise AutocriacaoError("promocao exige evidencia estruturada de auditoria aprovada")
    if sha256_texto(linha["conteudo"]) != linha["hash_conteudo"]:
        raise AutocriacaoError("hash do conteudo diverge do registro, promocao barrada")
    # Evidencia alegada nao basta: a peca executa na sandbox aqui,
    # antes de consumir a aprovacao. Falhou, nada consome nem instala.
    evidencia_sandbox = _executar_sandbox(
        linha["conteudo"], linha["hash_conteudo"])
    aprovacao = _buscar_aprovacao(conn, tenant_id, ESCOPO_PROMOVER, registro_id, token_aprovacao)
    aprovador = _exigir_ator_com_permissao(
        conn, tenant_id, aprovacao["emitida_por"], "aprovar"
    )
    _barrar_autoaprovacao(conn, tenant_id, registro_id, aprovador)
    consumir_aprovacao(
        conn, tenant_id, ESCOPO_PROMOVER, registro_id, token_aprovacao,
        agora=agora, token_sessao=token_sessao,
    )
    momento = agora or agora_utc()
    _garantir_tabelas_volta6(conn)
    conn.execute(
        "UPDATE pecas_instaladas SET estado = 'superada'"
        " WHERE tenant_id = ? AND nome = ? AND estado = 'vigente'",
        (tenant_id, linha["nome"]))
    conn.execute(
        "INSERT INTO pecas_instaladas"
        " (tenant_id, registro_id, nome, tipo, hash_conteudo,"
        " conteudo, estado, instalado_por, instalado_em,"
        " sandbox_evidencia) VALUES (?, ?, ?, ?, ?, ?, 'vigente',"
        " ?, ?, ?)"
        " ON CONFLICT(tenant_id, registro_id) DO UPDATE SET"
        " estado = 'vigente', instalado_por = excluded.instalado_por,"
        " instalado_em = excluded.instalado_em,"
        " sandbox_evidencia = excluded.sandbox_evidencia",
        (tenant_id, registro_id, linha["nome"], linha["tipo"],
         linha["hash_conteudo"], linha["conteudo"],
         promotor["email"], _iso(momento),
         _json_canonico(evidencia_sandbox)))
    conn.execute(
        "UPDATE autocriacao_registros SET estado = 'promovido', promovido_em = ? "
        "WHERE tenant_id = ? AND id = ?",
        (_iso(momento), tenant_id, registro_id),
    )
    _evento_autocriacao(
        conn, tenant_id, registro_id, "promovido", promotor["email"],
        {
            "aprovacao_consumida": True,
            "aprovador": aprovador["email"],
            "promotor": promotor["email"],
            "hash_conteudo": linha["hash_conteudo"],
            "sandbox": evidencia_sandbox["detalhes"],
            "instalada_no_registro": True,
        },
    )
    conn.commit()


def revogar_autocriacao(
    conn: sqlite3.Connection,
    tenant_id: int,
    registro_id: int,
    ator: int | str,
    motivo: str,
    agora: datetime | None = None,
    token_sessao: str | None = None,
) -> None:
    """Revoga com token de sessao valido, sem apagar nada.

    Exige sessao do tenant com permissao revogar e ator igual ao
    usuario da sessao. Registro, hash e eventos continuam consultaveis,
    e o evento grava o email da sessao, nao texto livre.
    """
    revogador = _exigir_sessao(
        conn, tenant_id, token_sessao, "revogar", agora=agora, ator=ator
    )
    linha = _buscar_autocriacao(conn, tenant_id, registro_id)
    if linha["estado"] == "revogado":
        raise AutocriacaoError("registro ja revogado")
    if not motivo.strip():
        raise AutocriacaoError("revogacao exige motivo")
    momento = agora or agora_utc()
    _garantir_tabelas_volta6(conn)
    conn.execute(
        "UPDATE pecas_instaladas SET estado = 'revogada'"
        " WHERE tenant_id = ? AND registro_id = ?"
        " AND estado = 'vigente'", (tenant_id, registro_id))
    conn.execute(
        "UPDATE autocriacao_registros SET estado = 'revogado', revogado_em = ?, "
        "motivo_revogacao = ? WHERE tenant_id = ? AND id = ?",
        (_iso(momento), motivo, tenant_id, registro_id),
    )
    _evento_autocriacao(
        conn, tenant_id, registro_id, "revogado", revogador["email"],
        {"motivo": motivo},
    )
    conn.commit()


def eventos_autocriacao(conn: sqlite3.Connection, tenant_id: int,
                        registro_id: int, *,
                        token_sessao: str | None = None,
                        agora: datetime | None = None) -> list[dict]:
    """Eventos com detalhe estruturado, sessao interna obrigatoria."""
    _exigir_leitura_interna(conn, tenant_id, token_sessao, agora)
    _buscar_autocriacao(conn, tenant_id, registro_id)
    linhas = conn.execute(
        "SELECT evento, ator, detalhe, criado_em FROM autocriacao_eventos "
        "WHERE tenant_id = ? AND registro_id = ? ORDER BY id",
        (tenant_id, registro_id),
    ).fetchall()
    eventos = []
    for linha in linhas:
        evento = dict(linha)
        evento["detalhe"] = _evidencia_gravada(linha["detalhe"]) or {}
        eventos.append(evento)
    return eventos


# ---------------------------------------------------------------------------
# Item 17: poda de indice vigente e superado, sem apagar
# ---------------------------------------------------------------------------

def publicar_indice(
    conn: sqlite3.Connection,
    tenant_id: int,
    chave: str,
    conteudo: str,
    motivo: str = "",
    agora: datetime | None = None,
    token_sessao: str | None = None,
) -> int:
    """Publica nova versao vigente da chave, com token de sessao valido.

    Exige sessao do tenant com permissao publicar, owner ou
    admin, member e viewer nao publicam nem podam por publicacao. A versao vigente anterior vira
    superada, com data e motivo, e continua no banco. Nada e apagado.
    Conteudo identico ao vigente nao gera versao.
    """
    _exigir_tenant(conn, tenant_id)
    _exigir_sessao(conn, tenant_id, token_sessao, "publicar", agora=agora)
    if not chave.strip() or not conteudo.strip():
        raise IndiceError("indice exige chave e conteudo")
    momento = agora or agora_utc()
    digest = sha256_texto(conteudo)
    # Publicar supera o vigente: owner ou admin, transacao imediata
    # e indice unico parcial garantem um unico vigente mesmo com
    # escritores concorrentes em conexoes diferentes.
    with _trava_bootstrap(conn):
        return _publicar_indice_trava(
            conn, tenant_id, chave, conteudo, motivo, momento, digest)


def _publicar_indice_trava(conn, tenant_id, chave, conteudo, motivo,
                           momento, digest) -> int:
    atual = conn.execute(
        "SELECT * FROM indice_conhecimento "
        "WHERE tenant_id = ? AND chave = ? AND estado = 'vigente'",
        (tenant_id, chave),
    ).fetchone()
    if atual is not None and atual["hash_conteudo"] == digest:
        return int(atual["id"])
    substitui_id = None
    if atual is not None:
        substitui_id = int(atual["id"])
        conn.execute(
            "UPDATE indice_conhecimento SET estado = 'superado', superado_em = ?, "
            "motivo = ? WHERE id = ?",
            (_iso(momento), motivo or "substituido por nova versao", substitui_id),
        )
    cursor = conn.execute(
        "INSERT INTO indice_conhecimento "
        "(tenant_id, chave, conteudo, hash_conteudo, estado, substitui_id, motivo, criado_em) "
        "VALUES (?, ?, ?, ?, 'vigente', ?, ?, ?)",
        (tenant_id, chave, conteudo, digest, substitui_id, motivo or None, _iso(momento)),
    )
    return int(cursor.lastrowid)


def buscar_indice_vigente(conn: sqlite3.Connection, tenant_id: int,
                          chave: str, *,
                          token_sessao: str | None = None,
                          agora: datetime | None = None) -> dict | None:
    _exigir_leitura_interna(conn, tenant_id, token_sessao, agora)
    linha = conn.execute(
        "SELECT * FROM indice_conhecimento "
        "WHERE tenant_id = ? AND chave = ? AND estado = 'vigente'",
        (tenant_id, chave),
    ).fetchone()
    return dict(linha) if linha else None


def historico_indice(conn: sqlite3.Connection, tenant_id: int,
                     chave: str, *,
                     token_sessao: str | None = None,
                     agora: datetime | None = None) -> list[dict]:
    """Historico completo, sessao interna obrigatoria, sem viewer."""
    _exigir_leitura_interna(conn, tenant_id, token_sessao, agora)
    linhas = conn.execute(
        "SELECT * FROM indice_conhecimento WHERE tenant_id = ? AND chave = ? ORDER BY id",
        (tenant_id, chave),
    ).fetchall()
    return [dict(linha) for linha in linhas]


def podar_indice(
    conn: sqlite3.Connection,
    tenant_id: int,
    chave: str,
    motivo: str,
    agora: datetime | None = None,
    token_sessao: str | None = None,
) -> int:
    """Poda manual com token de sessao valido e permissao podar.

    Vigente vira superado com motivo, sem apagar e sem publicar
    substituto. Owner e admin podam, member e viewer nao. Retorna
    quantos registros foram podados.
    """
    _exigir_sessao(conn, tenant_id, token_sessao, "podar", agora=agora)
    if not motivo.strip():
        raise IndiceError("poda exige motivo")
    momento = agora or agora_utc()
    with _trava_bootstrap(conn):
        cursor = conn.execute(
            "UPDATE indice_conhecimento SET estado = 'superado',"
            " superado_em = ?, motivo = ?"
            " WHERE tenant_id = ? AND chave = ? AND estado = 'vigente'",
            (_iso(momento), motivo, tenant_id, chave),
        )
        return int(cursor.rowcount)


PREFIXO_INDICE_ARQUIVO = "arquivo:"


def _normalizar_caminho_relativo(caminho: str) -> str:
    if not isinstance(caminho, str) or not caminho.strip():
        raise IndiceError("caminho de arquivo vazio no indice ou manifesto")
    texto = caminho.strip().replace("\\", "/")
    partes = [parte for parte in texto.split("/") if parte not in ("", ".")]
    if texto.startswith("/") or not partes or any(parte == ".." for parte in partes):
        raise IndiceError(f"caminho de arquivo invalido: {caminho}")
    return "/".join(partes)


def _validar_sha256(valor: object, contexto: str) -> str:
    if not isinstance(valor, str):
        raise IndiceError(f"sha256 ausente em {contexto}")
    texto = valor.strip().lower()
    if len(texto) != 64 or any(c not in "0123456789abcdef" for c in texto):
        raise IndiceError(f"sha256 invalido em {contexto}")
    return texto


def publicar_indice_arquivo(
    conn: sqlite3.Connection,
    tenant_id: int,
    caminho_relativo: str,
    sha256: str,
    motivo: str = "",
    agora: datetime | None = None,
    token_sessao: str | None = None,
) -> int:
    """Publica entrada de indice legado de arquivo, com sessao valida.

    Chave arquivo:<caminho>, conteudo JSON estruturado com caminho e
    sha256 do arquivo real indexado. E essa entrada que a poda por
    manifesto confere depois. A exigencia de token de sessao e a de
    publicar_indice, aplicada na delegacao.
    """
    caminho = _normalizar_caminho_relativo(caminho_relativo)
    digest = _validar_sha256(sha256, caminho)
    conteudo = _json_canonico({"caminho": caminho, "sha256": digest})
    return publicar_indice(
        conn, tenant_id, PREFIXO_INDICE_ARQUIVO + caminho, conteudo,
        motivo=motivo, agora=agora, token_sessao=token_sessao,
    )


def _ler_manifesto_arquivos(
    caminho_manifesto: str | Path, raiz: str | Path | None = None
) -> tuple[dict[str, dict], str]:
    """Le manifesto em arquivo e confere estrutura antes de qualquer poda.

    Formato aceito: o manifesto do CI, {"arquivos": {caminho: {"sha256":
    ..., "bytes": ...}}}, ou mapa direto caminho para hash ou objeto com
    sha256. Manifesto ausente, vazio ou invalido barra a poda inteira,
    para manifesto quebrado nunca podar o indice todo. Com raiz, cada
    arquivo do manifesto e conferido no disco, hash e tamanho, antes.
    """
    manifesto_path = Path(caminho_manifesto)
    if not manifesto_path.is_file():
        raise IndiceError(f"manifesto de arquivos nao existe: {manifesto_path}")
    bruto = manifesto_path.read_bytes()
    manifesto_hash = hashlib.sha256(bruto).hexdigest()
    try:
        dados = json.loads(bruto.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as erro:
        raise IndiceError(f"manifesto de arquivos nao e JSON valido: {manifesto_path}") from erro
    if not isinstance(dados, dict):
        raise IndiceError("manifesto de arquivos precisa ser objeto JSON")
    arquivos_brutos = dados.get("arquivos", dados)
    if not isinstance(arquivos_brutos, dict) or not arquivos_brutos:
        raise IndiceError("manifesto de arquivos vazio, poda barrada")
    arquivos: dict[str, dict] = {}
    for caminho_bruto, valor in arquivos_brutos.items():
        caminho = _normalizar_caminho_relativo(caminho_bruto)
        if caminho in arquivos:
            raise IndiceError(f"caminho duplicado no manifesto: {caminho}")
        if isinstance(valor, str):
            entrada = {"sha256": _validar_sha256(valor, caminho), "bytes": None}
        elif isinstance(valor, dict):
            tamanho = valor.get("bytes")
            if tamanho is not None and (
                not isinstance(tamanho, int) or isinstance(tamanho, bool) or tamanho < 0
            ):
                raise IndiceError(f"bytes invalido no manifesto: {caminho}")
            entrada = {"sha256": _validar_sha256(valor.get("sha256"), caminho), "bytes": tamanho}
        else:
            raise IndiceError(f"entrada invalida no manifesto: {caminho}")
        arquivos[caminho] = entrada
    if raiz is not None:
        raiz_path = Path(raiz).resolve()
        for caminho, entrada in arquivos.items():
            arquivo_real = (raiz_path / caminho).resolve()
            if raiz_path not in arquivo_real.parents and arquivo_real != raiz_path:
                raise IndiceError(f"arquivo do manifesto fora da raiz: {caminho}")
            if not arquivo_real.is_file():
                raise IndiceError(f"arquivo do manifesto nao existe no disco: {caminho}")
            if sha256_arquivo(arquivo_real) != entrada["sha256"]:
                raise IndiceError(f"hash do arquivo real diverge do manifesto: {caminho}")
            if entrada["bytes"] is not None and arquivo_real.stat().st_size != entrada["bytes"]:
                raise IndiceError(f"tamanho do arquivo real diverge do manifesto: {caminho}")
    return arquivos, manifesto_hash


def _hash_da_entrada_indice(conteudo: str) -> str | None:
    try:
        dados = json.loads(conteudo)
    except ValueError:
        dados = None
    if isinstance(dados, dict) and isinstance(dados.get("sha256"), str):
        candidato = dados["sha256"].strip().lower()
    else:
        candidato = conteudo.strip().lower()
    try:
        return _validar_sha256(candidato, "entrada do indice")
    except IndiceError:
        return None


def podar_indice_legado_por_manifesto(
    conn: sqlite3.Connection,
    tenant_id: int,
    caminho_manifesto: str | Path,
    motivo: str,
    raiz: str | Path | None = None,
    agora: datetime | None = None,
    token_sessao: str | None = None,
) -> dict:
    """Poda indice legado por manifesto, com token de sessao valido.

    Exige sessao do tenant com permissao podar antes de ler o
    manifesto, entao sessao invalida nao poda nem revela relatorio.

    Confere cada entrada vigente com chave arquivo:<caminho> contra o
    manifesto. Entrada ausente do manifesto, com hash divergente ou com
    chave invalida vira superada, com motivo, data e hash do manifesto
    gravados. Entrada que bate com o manifesto continua vigente. Chave
    que nao e de arquivo nao e tocada. Nada e apagado: registro superado
    continua no historico e arquivo no disco nao e tocado. Manifesto
    invalido barra tudo antes de qualquer mudanca. Retorna relatorio
    estruturado da poda.
    """
    _exigir_tenant(conn, tenant_id)
    _exigir_sessao(conn, tenant_id, token_sessao, "podar", agora=agora)
    if not motivo.strip():
        raise IndiceError("poda de legado exige motivo")
    arquivos, manifesto_hash = _ler_manifesto_arquivos(caminho_manifesto, raiz=raiz)
    momento = agora or agora_utc()
    vigentes = [
        linha for linha in conn.execute(
            "SELECT * FROM indice_conhecimento "
            "WHERE tenant_id = ? AND estado = 'vigente' ORDER BY id",
            (tenant_id,),
        ).fetchall()
        if linha["chave"].startswith(PREFIXO_INDICE_ARQUIVO)
    ]
    mantidos: list[str] = []
    podados: list[str] = []
    ausentes: list[str] = []
    divergentes: list[str] = []
    invalidas: list[str] = []
    try:
        for linha in vigentes:
            bruto = linha["chave"][len(PREFIXO_INDICE_ARQUIVO):]
            try:
                caminho = _normalizar_caminho_relativo(bruto)
            except IndiceError:
                caminho = bruto
                razao = "chave de arquivo invalida"
                invalidas.append(caminho)
            else:
                if caminho not in arquivos:
                    razao = "ausente do manifesto vigente"
                    ausentes.append(caminho)
                elif _hash_da_entrada_indice(linha["conteudo"]) != arquivos[caminho]["sha256"]:
                    razao = "hash divergente do manifesto vigente"
                    divergentes.append(caminho)
                else:
                    mantidos.append(caminho)
                    continue
            conn.execute(
                "UPDATE indice_conhecimento SET estado = 'superado', "
                "superado_em = ?, motivo = ? WHERE tenant_id = ? AND id = ? "
                "AND estado = 'vigente'",
                (
                    _iso(momento),
                    f"{motivo.strip()} | {razao} | manifesto sha256 {manifesto_hash}",
                    tenant_id,
                    int(linha["id"]),
                ),
            )
            podados.append(caminho)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    restantes = sum(
        1 for linha in conn.execute(
            "SELECT chave FROM indice_conhecimento "
            "WHERE tenant_id = ? AND estado = 'vigente'",
            (tenant_id,),
        ).fetchall()
        if linha["chave"].startswith(PREFIXO_INDICE_ARQUIVO)
    )
    indexados = {linha["chave"][len(PREFIXO_INDICE_ARQUIVO):] for linha in vigentes}
    return {
        "manifesto": str(caminho_manifesto),
        "manifesto_sha256": manifesto_hash,
        "total_no_manifesto": len(arquivos),
        "vigentes_antes": len(vigentes),
        "vigentes_depois": restantes,
        "mantidos": sorted(mantidos),
        "podados": sorted(podados),
        "ausentes_no_manifesto": sorted(ausentes),
        "hash_divergente": sorted(divergentes),
        "chaves_invalidas": sorted(invalidas),
        "no_manifesto_sem_indice": sorted(set(arquivos) - indexados),
        "apagados": 0,
    }


# ---------------------------------------------------------------------------
# Item 18: nucleo base minimo sem agente e design tokens
# ---------------------------------------------------------------------------

DESIGN_TOKENS: dict = {
    "cor": {
        "primaria": "#F97316",
        "primaria_forte": "#EA580C",
        "tinta": "#111111",
        "fundo": "#FAF7F2",
        "superficie": "#FFFFFF",
        "bege": "#F3E9D8",
        "texto": "#1C1917",
        "texto_suave": "#57534E",
        "borda": "#E7E0D4",
        "sucesso": "#15803D",
        "alerta": "#B45309",
        "erro": "#B91C1C",
    },
    "fonte": {
        "familia": "Inter, system-ui, -apple-system, 'Segoe UI', sans-serif",
        "numero_grande": "3rem",
        "titulo": "1.5rem",
        "corpo": "1rem",
        "pequeno": "0.875rem",
    },
    "espaco": {"xs": "0.25rem", "sm": "0.5rem", "md": "1rem", "lg": "1.5rem", "xl": "2.5rem"},
    "raio": {"sm": "0.5rem", "md": "0.875rem", "lg": "1.25rem", "total": "999px"},
    "sombra": {"cartao": "0 1px 3px rgba(17, 17, 17, 0.08)"},
    "breakpoint": {"mobile": "0px", "tablet": "768px", "desktop": "1024px"},
    "acao": {"principal_altura_minima": "3rem", "alvo_toque_minimo": "2.75rem"},
}


def gerar_css_variables(tokens: dict | None = None) -> str:
    """Variaveis CSS a partir dos tokens, mobile first por construcao."""
    origem = tokens or DESIGN_TOKENS
    linhas = [":root {"]
    for grupo, valores in origem.items():
        for nome, valor in valores.items():
            linhas.append(f"  --nyroh-{grupo}-{nome.replace('_', '-')}: {valor};")
    linhas.append("}")
    return "\n".join(linhas) + "\n"


def _icone_pwa_padrao() -> dict:
    """Icone SVG real embutido, seta para cima na cor primaria dos tokens.

    Sem arquivo externo, o manifesto PWA nasce com icons nao vazio. A
    camada de front pode trocar por arquivos de marca depois, passando
    icones proprios para gerar_manifesto_pwa.
    """
    primaria = DESIGN_TOKENS["cor"]["primaria"]
    svg = (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 512 512'>"
        f"<rect width='512' height='512' rx='112' fill='{primaria}'/>"
        "<path d='M256 104 L392 272 H312 V408 H200 V272 H120 Z' fill='#FFFFFF'/>"
        "</svg>"
    )
    return {
        "src": "data:image/svg+xml," + quote(svg, safe=""),
        "sizes": "any",
        "type": "image/svg+xml",
        "purpose": "any maskable",
    }


def gerar_manifesto_pwa(
    nome: str = "Nyroh", nome_curto: str = "Nyroh", icones: list[dict] | None = None
) -> dict:
    """Manifesto PWA a partir dos tokens, com icons sempre nao vazio.

    Icone informado precisa ter src, sizes e type nao vazios. Lista vazia
    e barrada em vez de gerar manifesto parcial em silencio.
    """
    if icones is None:
        icones_finais = [_icone_pwa_padrao()]
    else:
        if not icones:
            raise NucleoError("manifesto PWA parcial: icons nao pode ser vazio")
        icones_finais = []
        for icone in icones:
            if not isinstance(icone, dict) or any(
                not isinstance(icone.get(campo), str) or not icone[campo].strip()
                for campo in ("src", "sizes", "type")
            ):
                raise NucleoError("icone PWA exige src, sizes e type nao vazios")
            icones_finais.append(dict(icone))
    return {
        "name": nome,
        "short_name": nome_curto,
        "display": "standalone",
        "start_url": "/",
        "background_color": DESIGN_TOKENS["cor"]["fundo"],
        "theme_color": DESIGN_TOKENS["cor"]["primaria"],
        "icons": icones_finais,
    }


# Todos os modulos do projeto entram no manifesto base, com teste e
# documento de cada um, nao so o nucleo. Arquivo novo de modulo sem
# entrar aqui aparece na varredura de detalhe_modulos do disco e a
# verificacao da base acusa a divergencia.
MODULOS_PROJETO = (
    "fonte_supervisor",
    "entrega",
    "dinheiro",
    "integracao",
    "nucleo",
)

_DOCUMENTO_POR_MODULO: dict[str, str | None] = {
    "fonte_supervisor": "docs/camada1.md",
    "entrega": "docs/camada2-entrega.md",
    "dinheiro": "docs/camada3-dinheiro.md",
    # Integracao e documentada na camada 1, secao Integracao volta 2,
    # com codigo, testes e regras de acesso. Documento real e
    # compartilhado, nao nulo: manifesto aponta para ele com hash.
    "integracao": "docs/camada1.md",
    "nucleo": "docs/camada4-nucleo.md",
}

ARQUIVOS_BASE = (
    "src/nyroh_core/__init__.py",
    "src/nyroh_core/fonte_supervisor.py",
    "src/nyroh_core/entrega.py",
    "src/nyroh_core/dinheiro.py",
    "src/nyroh_core/integracao.py",
    "src/nyroh_core/nucleo.py",
    "tests/test_fonte_supervisor.py",
    "tests/test_entrega.py",
    "tests/test_dinheiro.py",
    "tests/test_integracao.py",
    "tests/test_nucleo.py",
    "docs/camada1.md",
    "docs/camada2-entrega.md",
    "docs/camada3-dinheiro.md",
    "docs/camada4-nucleo.md",
    "scripts/ci_local.py",
    ".github/workflows/ci.yml",
)

_CAPACIDADES_BASE: dict[str, tuple[str, ...]] = {
    "migrations_sqlite": ("aplicar_migrations", "versao_atual"),
    "auth_sessao_papeis": ("criar_usuario", "autenticar", "validar_sessao"),
    "tenant_isolamento": ("criar_tenant", "buscar_usuario", "listar_usuarios"),
    "backup_restore": ("backup_banco", "restaurar_banco"),
    "aprovacao_uso_unico": ("emitir_aprovacao", "consumir_aprovacao"),
    "autocriacao_governada": ("registrar_autocriacao", "promover_autocriacao"),
    "indice_vigente_superado": ("publicar_indice", "podar_indice"),
    "poda_legado_manifesto": ("podar_indice_legado_por_manifesto",),
    "design_tokens": ("gerar_css_variables", "gerar_manifesto_pwa"),
}

MODULOS_BASE = MODULOS_PROJETO


def _raiz_padrao() -> Path:
    return Path(__file__).resolve().parents[2]


def _imports_do_arquivo(caminho: Path) -> list[str]:
    arvore = ast.parse(caminho.read_text(encoding="utf-8"), filename=str(caminho))
    imports: set[str] = set()
    for no in ast.walk(arvore):
        if isinstance(no, ast.Import):
            for alias in no.names:
                imports.add(alias.name.split(".")[0])
        elif isinstance(no, ast.ImportFrom) and no.level == 0 and no.module:
            imports.add(no.module.split(".")[0])
    return sorted(imports)


def _dependencias_externas(imports: list[str]) -> list[str]:
    """Import fora da stdlib e fora dos modulos do proprio projeto."""
    internos = set(MODULOS_PROJETO) | {"nyroh_core", "__future__"}
    return sorted(
        nome for nome in imports
        if nome not in internos and nome not in sys.stdlib_module_names
    )


def _info_arquivo(raiz_path: Path, relativo: str | None) -> dict | None:
    if relativo is None:
        return None
    caminho = raiz_path / relativo
    if caminho.is_file():
        return {
            "arquivo": relativo,
            "existe": True,
            "bytes": caminho.stat().st_size,
            "sha256": sha256_arquivo(caminho),
        }
    return {"arquivo": relativo, "existe": False, "bytes": 0, "sha256": None}


def manifesto_base(raiz: str | Path | None = None) -> dict:
    """Manifesto de todos os modulos, derivado do disco, sem autodeclarar.

    Arquivos, hash, tamanho, imports e dependencias vem dos arquivos
    reais de cada modulo em src/nyroh_core, com teste e documento de
    cada um, integracao incluida, documentada em docs/camada1.md.
    Modulos no disco fora do catalogo aparecem em
    modulos_no_disco e modulos_fora_do_catalogo. Capacidades do nucleo
    vem de simbolos reais presentes neste modulo. Agentes vem de
    varredura de nomes de arquivo da base. Nada aqui declara item de
    roadmap como pronto.
    """
    raiz_path = Path(raiz).resolve() if raiz is not None else _raiz_padrao()
    arquivos: dict[str, dict] = {}
    for relativo in ARQUIVOS_BASE:
        info = _info_arquivo(raiz_path, relativo)
        arquivos[relativo] = {
            "existe": info["existe"],
            "bytes": info["bytes"],
            "sha256": info["sha256"],
        }
    pasta_base = raiz_path / "src" / "nyroh_core"
    modulos_no_disco = sorted(
        caminho.stem for caminho in pasta_base.glob("*.py")
        if caminho.stem != "__init__"
    ) if pasta_base.is_dir() else []
    detalhe_modulos: dict[str, dict] = {}
    dependencias_todas: set[str] = set()
    for nome in MODULOS_PROJETO:
        relativo = f"src/nyroh_core/{nome}.py"
        caminho = raiz_path / relativo
        imports_modulo = _imports_do_arquivo(caminho) if caminho.is_file() else []
        dependencias_modulo = _dependencias_externas(imports_modulo)
        dependencias_todas.update(dependencias_modulo)
        info = _info_arquivo(raiz_path, relativo)
        detalhe_modulos[nome] = {
            "arquivo": relativo,
            "existe": info["existe"],
            "bytes": info["bytes"],
            "sha256": info["sha256"],
            "imports": imports_modulo,
            "dependencias_externas": dependencias_modulo,
            "somente_stdlib": bool(imports_modulo) and not dependencias_modulo,
            "teste": _info_arquivo(raiz_path, f"tests/test_{nome}.py"),
            "documento": _info_arquivo(raiz_path, _DOCUMENTO_POR_MODULO[nome]),
        }
    fonte_nucleo = raiz_path / "src" / "nyroh_core" / "nucleo.py"
    imports = _imports_do_arquivo(fonte_nucleo) if fonte_nucleo.is_file() else []
    agentes = sorted(
        caminho.name for caminho in pasta_base.glob("*.py")
        if "agente" in caminho.stem.lower()
    ) if pasta_base.is_dir() else []
    capacidades = [
        nome for nome, simbolos in _CAPACIDADES_BASE.items()
        if all(callable(globals().get(simbolo)) for simbolo in simbolos)
    ]
    return {
        "nome": "nyroh-core",
        "versao": VERSAO_NUCLEO,
        "versao_schema": VERSAO_SCHEMA,
        "raiz": str(raiz_path),
        "arquivos": arquivos,
        "imports": imports,
        "dependencias_externas": sorted(dependencias_todas),
        "somente_stdlib": bool(imports) and not dependencias_todas,
        "agentes": agentes,
        "modulos": [
            nome for nome in MODULOS_PROJETO if detalhe_modulos[nome]["existe"]
        ],
        "modulos_no_disco": modulos_no_disco,
        "modulos_fora_do_catalogo": sorted(
            set(modulos_no_disco) - set(MODULOS_PROJETO)
        ),
        "detalhe_modulos": detalhe_modulos,
        "capacidades": capacidades,
        "escopos_aprovacao": list(ESCOPOS_APROVACAO),
        "acoes_sensiveis": dict(ACOES_SENSIVEIS),
        "validade_sessao_padrao_segundos": VALIDADE_SESSAO_PADRAO_SEGUNDOS,
        "validade_sessao_maxima_segundos": VALIDADE_SESSAO_MAXIMA_SEGUNDOS,
        "bootstrap_trava": dict(BOOTSTRAP_TRAVA),
        "documentos_por_modulo": dict(_DOCUMENTO_POR_MODULO),
        "tokens_hash": sha256_texto(json.dumps(DESIGN_TOKENS, sort_keys=True)),
        "pwa_icons": len(gerar_manifesto_pwa()["icons"]),
    }


def verificar_base_minima(raiz: str | Path | None = None) -> list[str]:
    """Confere a base nos arquivos reais. Lista vazia e base integra.

    Arquivo ausente ou vazio, modulo fora do catalogo ou sem teste,
    import fora da stdlib em qualquer modulo, agente na base, numeracao
    errada no documento, manifesto do CI autodeclarando itens, CI sem
    conferencia de SLA e cobertura, workflow sem chamar o CI local e
    PWA sem icons entram como problema nomeado, parcial declarado em
    vez de pronto fingido.
    """
    raiz_path = Path(raiz).resolve() if raiz is not None else _raiz_padrao()
    problemas: list[str] = []
    manifesto = manifesto_base(raiz_path)
    for relativo, info in manifesto["arquivos"].items():
        if not info["existe"]:
            problemas.append(f"arquivo da base ausente: {relativo}")
        elif info["bytes"] == 0:
            problemas.append(f"arquivo da base vazio: {relativo}")
    if manifesto["agentes"]:
        problemas.append(f"base nao pode conter agente: {manifesto['agentes']}")
    if manifesto["dependencias_externas"]:
        problemas.append(
            f"base com dependencia externa: {manifesto['dependencias_externas']}"
        )
    if manifesto["arquivos"]["src/nyroh_core/nucleo.py"]["existe"] and not manifesto["somente_stdlib"]:
        problemas.append("nucleo nao e somente stdlib pelos imports reais")
    if manifesto["modulos_fora_do_catalogo"]:
        problemas.append(
            "modulo no disco fora do manifesto base: "
            f"{manifesto['modulos_fora_do_catalogo']}"
        )
    for nome, detalhe in manifesto["detalhe_modulos"].items():
        if detalhe["existe"] and not detalhe["somente_stdlib"]:
            problemas.append(f"modulo nao e somente stdlib: {nome}")
        teste = detalhe["teste"]
        if teste is None or not teste["existe"] or teste["bytes"] == 0:
            problemas.append(f"modulo sem teste real: {nome}")
        documento_modulo = detalhe["documento"]
        if (
            documento_modulo is None
            or not documento_modulo["existe"]
            or documento_modulo["bytes"] == 0
        ):
            problemas.append(f"modulo sem documento real: {nome}")
    for grupo in ("cor", "fonte", "espaco", "raio", "breakpoint"):
        if grupo not in DESIGN_TOKENS:
            problemas.append(f"grupo de tokens ausente: {grupo}")
    versoes = [versao for versao, _, _ in MIGRATIONS]
    if versoes != list(range(1, len(versoes) + 1)):
        problemas.append("migrations fora de sequencia")
    if os.environ.get("NYROH_CORE_AGENTE_NA_BASE"):
        problemas.append("variavel de agente na base detectada")
    icons = gerar_manifesto_pwa()["icons"]
    if not icons or any(
        not icone.get("src") or not icone.get("sizes") or not icone.get("type")
        for icone in icons
    ):
        problemas.append("PWA parcial: icons vazio ou invalido")
    documento = raiz_path / "docs" / "camada4-nucleo.md"
    if documento.is_file():
        texto = documento.read_text(encoding="utf-8").lower()
        for trecho in (
            "item 14, banco e auth",
            "item 15, ci",
            "item 16, autocriacao",
            "item 17, poda",
            "item 18, nucleo",
        ):
            if trecho not in texto:
                problemas.append(f"numeracao ausente no documento da camada: {trecho}")
    ci_local = raiz_path / "scripts" / "ci_local.py"
    if ci_local.is_file():
        fonte_ci = ci_local.read_text(encoding="utf-8")
        if '"itens"' in fonte_ci or "'itens'" in fonte_ci:
            problemas.append("manifesto do CI autodeclara itens")
        fonte_ci_minuscula = fonte_ci.lower()
        if "conferir_documentos_sla" not in fonte_ci_minuscula:
            problemas.append("CI sem conferencia de SLA nos documentos")
        if "cobertura" not in fonte_ci_minuscula:
            problemas.append("CI sem relatorio de cobertura por modulo")
        if "sondas_nucleo" not in fonte_ci_minuscula:
            problemas.append("CI sem sondas executaveis do nucleo")
    workflow = raiz_path / ".github" / "workflows" / "ci.yml"
    if workflow.is_file():
        texto_workflow = workflow.read_text(encoding="utf-8")
        if "scripts/ci_local.py" not in texto_workflow:
            problemas.append("workflow de CI nao chama scripts/ci_local.py")
        if "--sondas" not in texto_workflow:
            problemas.append("workflow de CI nao roda as sondas do nucleo")
    fonte_nucleo = raiz_path / "src" / "nyroh_core" / "nucleo.py"
    if fonte_nucleo.is_file():
        fonte = fonte_nucleo.read_text(encoding="utf-8").upper()
        if "DELETE" + " FROM" in fonte or "DROP" + " TABLE" in fonte:
            problemas.append("nucleo contem comando de apagar registro ou tabela")
    return problemas
