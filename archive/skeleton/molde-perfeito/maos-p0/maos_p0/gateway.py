"""Mao 6: tool gateway com catalogo aprovado e idempotencia.

Execucao apenas simulada e registrada localmente em SQLite, sem efeito
externo real. Ferramenta fora do catalogo e negada. Mesma chave de
idempotencia com mesmos argumentos nao duplica o efeito registrado.
Mesma chave com argumentos diferentes e conflito e nega.

Registro de ferramenta e restrito: so com autorizado_por declarado
(Thomas ou Kael), e nome ja no catalogo nao e sobrescrito. O catalogo
inicial entra na construcao, pelo codigo local que cria o gateway.
Superficie local sem autenticacao: quem ja roda codigo no processo ou
tem o banco local esta dentro da fronteira, permissao aqui e declarada
e conferida contra o catalogo, nao e identidade provada. Por isso o
gateway segue so simulado, sem efeito externo nenhum.
"""
import json
import sqlite3
import time

from .comum import hash_canonico, numero_valido, texto_valido

TIPOS_SCHEMA = {"texto": str, "numero": (int, float), "inteiro": int,
                "booleano": bool, "lista": list, "objeto": dict}
from .adaptadores import AUTORIZADOS_REGISTRO_PADRAO

AUTORIZADOS_REGISTRO = AUTORIZADOS_REGISTRO_PADRAO


class Gateway:
    def __init__(self, caminho_db, catalogo=None, autorizados_registro=None):
        self.autorizados_registro = set(AUTORIZADOS_REGISTRO if autorizados_registro is None else autorizados_registro)
        self.conn = sqlite3.connect(str(caminho_db))
        self.conn.row_factory = sqlite3.Row
        self.conn.execute(
            """CREATE TABLE IF NOT EXISTS efeitos (
                chave_idempotencia TEXT PRIMARY KEY,
                ferramenta TEXT NOT NULL,
                versao TEXT NOT NULL,
                args_hash TEXT NOT NULL,
                args TEXT NOT NULL,
                custo REAL NOT NULL DEFAULT 0,
                status TEXT NOT NULL DEFAULT 'simulado',
                criado_em REAL NOT NULL
            )"""
        )
        self.conn.commit()
        self.catalogo = {}
        for ferramenta in (CATALOGO_PADRAO if catalogo is None else catalogo):
            self._registrar_inicial(ferramenta)

    def fechar(self):
        self.conn.close()

    def _validar_ferramenta(self, ferramenta):
        if not isinstance(ferramenta, dict):
            raise ValueError("ferramenta malformada, esperado objeto")
        for campo in ("nome", "versao", "permissao", "efeito_colateral", "custo", "schema"):
            if campo not in ferramenta:
                raise ValueError(f"ferramenta sem {campo} no catalogo")
        for campo in ("nome", "versao", "permissao", "efeito_colateral"):
            if not texto_valido(ferramenta[campo]):
                raise ValueError(f"ferramenta com {campo} malformado, esperado texto")
        if not numero_valido(ferramenta["custo"]) or ferramenta["custo"] < 0:
            raise ValueError("ferramenta com custo negativo ou malformado")
        if not isinstance(ferramenta["schema"], dict):
            raise ValueError("ferramenta com schema malformado, esperado objeto")
        for campo, regra in ferramenta["schema"].items():
            if not isinstance(regra, dict) or regra.get("tipo", "texto") not in TIPOS_SCHEMA:
                raise ValueError(f"schema malformado no argumento {campo}")
        if ferramenta["nome"] in self.catalogo:
            raise ValueError(
                f"ferramenta ja esta no catalogo e nao e sobrescrita: {ferramenta['nome']}"
            )
        return ferramenta

    def _registrar_inicial(self, ferramenta):
        self.catalogo[self._validar_ferramenta(ferramenta)["nome"]] = ferramenta
        return ferramenta

    def registrar(self, ferramenta, autorizado_por=None):
        """Registra ferramenta nova, so com autorizacao declarada.

        Sem autorizado_por configurado, recusa. Padrao do adaptador atual: Thomas ou Kael. Nome existente nao
        e sobrescrito. Mesmo registrada, a execucao segue so simulada.
        """
        if autorizado_por not in self.autorizados_registro:
            raise ValueError(
                "registro de ferramenta restrito: exige autorizado_por "
                "autorizado configurado declarado"
            )
        return self._registrar_inicial(ferramenta)

    def listar_catalogo(self):
        return [self.catalogo[nome] for nome in sorted(self.catalogo)]

    def executar(self, nome, args, chave_idempotencia, permissao_concedida, agora=None):
        agora = time.time() if agora is None else agora
        if not numero_valido(agora):
            return {"status": "negado", "motivo": "agora malformado, esperado numero"}
        if not texto_valido(nome):
            return {"status": "negado", "motivo": "nome de ferramenta malformado"}
        ferramenta = self.catalogo.get(nome)
        if ferramenta is None:
            return {"status": "negado", "motivo": f"ferramenta fora do catalogo aprovado: {nome}"}
        if permissao_concedida != ferramenta["permissao"]:
            return {
                "status": "negado",
                "motivo": f"permissao insuficiente: exige {ferramenta['permissao']}",
            }
        if args is None:
            args = {}
        if not isinstance(args, dict):
            return {"status": "negado", "motivo": "argumentos malformados, esperado objeto"}
        erro_schema = self._validar_schema(ferramenta["schema"], args)
        if erro_schema:
            return {"status": "negado", "motivo": erro_schema}
        if not texto_valido(chave_idempotencia):
            return {"status": "negado", "motivo": "sem chave de idempotencia valida"}

        try:
            args_hash = hash_canonico({"ferramenta": nome, "args": args})
            args_json = json.dumps(args, ensure_ascii=False, allow_nan=False)
        except (TypeError, ValueError):
            return {"status": "negado", "motivo": "argumentos nao serializaveis em JSON valido"}
        existente = self.conn.execute(
            "SELECT * FROM efeitos WHERE chave_idempotencia = ?", (chave_idempotencia,)
        ).fetchone()
        if existente is not None:
            if existente["args_hash"] != args_hash:
                return {
                    "status": "negado",
                    "motivo": "chave de idempotencia reusada com argumentos diferentes",
                }
            return {
                "status": "simulado",
                "duplicado": True,
                "efeito_real": False,
                "ferramenta": nome,
                "versao": existente["versao"],
                "custo": existente["custo"],
                "chave_idempotencia": chave_idempotencia,
            }
        self.conn.execute(
            "INSERT INTO efeitos (chave_idempotencia, ferramenta, versao, args_hash,"
            " args, custo, criado_em) VALUES (?,?,?,?,?,?,?)",
            (chave_idempotencia, nome, ferramenta["versao"], args_hash,
             args_json, ferramenta["custo"], agora),
        )
        self.conn.commit()
        return {
            "status": "simulado",
            "duplicado": False,
            "efeito_real": False,
            "ferramenta": nome,
            "versao": ferramenta["versao"],
            "custo": ferramenta["custo"],
            "chave_idempotencia": chave_idempotencia,
        }

    def contar_efeitos(self):
        return self.conn.execute("SELECT COUNT(*) FROM efeitos").fetchone()[0]

    @staticmethod
    def _validar_schema(schema, args):
        for campo, regra in schema.items():
            if regra.get("obrigatorio") and campo not in args:
                return f"argumento obrigatorio faltando: {campo}"
            if campo in args:
                tipo_nome = regra.get("tipo", "texto")
                tipo = TIPOS_SCHEMA.get(tipo_nome)
                valor = args[campo]
                if tipo_nome in ("inteiro", "numero") and isinstance(valor, bool):
                    return f"argumento {campo} nao e {tipo_nome}"
                if tipo_nome == "numero" and not numero_valido(valor):
                    return f"argumento {campo} fora do tipo numero"
                if tipo and not isinstance(valor, tipo):
                    return f"argumento {campo} fora do tipo {tipo_nome}"
                if regra.get("obrigatorio") and tipo_nome == "texto" and not valor.strip():
                    return f"argumento obrigatorio vazio: {campo}"
        extras = set(args) - set(schema)
        if extras:
            return f"argumento fora do schema: {sorted(extras)}"
        return None


CATALOGO_PADRAO = [
    {
        "nome": "ler_arquivo_local",
        "versao": "1.0.0",
        "permissao": "leitura",
        "efeito_colateral": "nenhum",
        "custo": 0.0,
        "schema": {"caminho": {"tipo": "texto", "obrigatorio": True}},
    },
    {
        "nome": "gravar_rascunho_local",
        "versao": "1.0.0",
        "permissao": "rascunho",
        "efeito_colateral": "arquivo local de rascunho, reversivel",
        "custo": 0.0,
        "schema": {
            "caminho": {"tipo": "texto", "obrigatorio": True},
            "conteudo": {"tipo": "texto", "obrigatorio": True},
        },
    },
    {
        "nome": "registrar_proposta_envio",
        "versao": "1.0.0",
        "permissao": "proposta",
        "efeito_colateral": "nenhum externo, so registra proposta para aprovacao",
        "custo": 0.0,
        "schema": {
            "destino": {"tipo": "texto", "obrigatorio": True},
            "texto_exato": {"tipo": "texto", "obrigatorio": True},
        },
    },
]
