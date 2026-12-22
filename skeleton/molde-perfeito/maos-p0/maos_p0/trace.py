"""Mao 9: trace completo e custo por sucesso verificado.

Sem sucesso verificado, custo por sucesso e nao informado, nunca zero
enganoso e nunca negativo. Sucesso verificado exige prova em texto nao
vazio depois de tirar espacos: prova so com espacos nao conta. Custo
negativo ou malformado e recusado na gravacao, nao entra no trace.
"""
import json
import sqlite3
import time

from .comum import numero_valido, texto_valido

CAMPOS = [
    "missao", "agente", "modelo", "skill", "ferramenta", "custo", "tempo_seg",
    "erro", "decisao", "prova", "dono", "tipo", "risco", "sucesso_verificado",
]
_CAMPOS_TEXTO = [
    "missao", "agente", "modelo", "skill", "ferramenta",
    "erro", "decisao", "prova", "dono", "tipo", "risco",
]


class Trace:
    def __init__(self, caminho_db):
        self.conn = sqlite3.connect(str(caminho_db))
        self.conn.row_factory = sqlite3.Row
        self.conn.execute(
            """CREATE TABLE IF NOT EXISTS eventos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                missao TEXT, agente TEXT, modelo TEXT, skill TEXT, ferramenta TEXT,
                custo REAL NOT NULL DEFAULT 0, tempo_seg REAL,
                erro TEXT, decisao TEXT, prova TEXT, dono TEXT,
                tipo TEXT, risco TEXT,
                sucesso_verificado INTEGER NOT NULL DEFAULT 0,
                extra TEXT NOT NULL DEFAULT '{}',
                criado_em REAL NOT NULL
            )"""
        )
        self.conn.commit()

    def fechar(self):
        self.conn.close()

    def registrar(self, evento, agora=None):
        if not isinstance(evento, dict):
            raise ValueError("evento malformado, esperado objeto")
        agora = time.time() if agora is None else agora
        if not numero_valido(agora):
            raise ValueError("agora malformado, esperado numero")
        custo = evento.get("custo")
        if custo is None:
            custo = 0
        if not numero_valido(custo) or custo < 0:
            raise ValueError("custo negativo ou malformado recusado, nao entra no trace")
        tempo_seg = evento.get("tempo_seg")
        if tempo_seg is not None and (not numero_valido(tempo_seg) or tempo_seg < 0):
            raise ValueError("tempo_seg negativo ou malformado recusado")
        for campo in _CAMPOS_TEXTO:
            valor = evento.get(campo)
            if valor is not None and not isinstance(valor, str):
                raise ValueError(f"{campo} malformado, esperado texto")
        declarado = evento.get("sucesso_verificado")
        sucesso = 1 if (
            (declarado is True or (isinstance(declarado, int)
                                   and not isinstance(declarado, bool)
                                   and declarado == 1))
            and texto_valido(evento.get("prova"))
        ) else 0
        extra = {k: v for k, v in evento.items() if k not in CAMPOS}
        try:
            extra_json = json.dumps(extra, ensure_ascii=False, allow_nan=False)
        except (TypeError, ValueError):
            raise ValueError("evento malformado, nao serializavel em JSON valido")
        cur = self.conn.execute(
            "INSERT INTO eventos (missao, agente, modelo, skill, ferramenta, custo,"
            " tempo_seg, erro, decisao, prova, dono, tipo, risco, sucesso_verificado,"
            " extra, criado_em) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                evento.get("missao"), evento.get("agente"), evento.get("modelo"),
                evento.get("skill"), evento.get("ferramenta"),
                float(custo), tempo_seg,
                evento.get("erro"), evento.get("decisao"), evento.get("prova"),
                evento.get("dono"), evento.get("tipo"), evento.get("risco"),
                sucesso, extra_json, agora,
            ),
        )
        self.conn.commit()
        return cur.lastrowid

    def listar(self, missao=None):
        if missao:
            rows = self.conn.execute(
                "SELECT * FROM eventos WHERE missao = ? ORDER BY id", (missao,)
            )
        else:
            rows = self.conn.execute("SELECT * FROM eventos ORDER BY id")
        eventos = []
        for row in rows:
            evento = dict(row)
            try:
                evento["extra"] = json.loads(evento["extra"] or "{}")
            except (TypeError, ValueError):
                evento["extra"] = {}
            evento["sucesso_verificado"] = bool(evento["sucesso_verificado"])
            eventos.append(evento)
        return eventos

    def custo_por_sucesso(self, tipo=None, risco=None):
        sql = "SELECT COALESCE(SUM(custo),0) AS total, COALESCE(SUM(sucesso_verificado),0) AS sucessos FROM eventos WHERE 1=1"
        args = []
        if tipo:
            sql += " AND tipo = ?"
            args.append(tipo)
        if risco:
            sql += " AND risco = ?"
            args.append(risco)
        row = self.conn.execute(sql, args).fetchone()
        total, sucessos = float(row["total"]), int(row["sucessos"])
        if total < 0:
            # Registro antigo ou gravado por fora com custo negativo nunca
            # vira custo por sucesso negativo: vira erro declarado.
            return {
                "tipo": tipo, "risco": risco, "custo_total": total,
                "sucessos_verificados": sucessos, "custo_por_sucesso": None,
                "rotulo": "erro declarado, custo total negativo no trace, "
                          "custo por sucesso nao informado",
            }
        if sucessos == 0:
            return {
                "tipo": tipo, "risco": risco, "custo_total": total,
                "sucessos_verificados": 0, "custo_por_sucesso": None,
                "rotulo": "nao informado, sem sucesso verificado",
            }
        return {
            "tipo": tipo, "risco": risco, "custo_total": total,
            "sucessos_verificados": sucessos,
            "custo_por_sucesso": total / sucessos,
            "rotulo": "custo total dividido por sucessos verificados com prova",
        }

    def custo_por_sucesso_agrupado(self):
        grupos = self.conn.execute(
            "SELECT DISTINCT tipo, risco FROM eventos ORDER BY tipo, risco"
        ).fetchall()
        return [self.custo_por_sucesso(g["tipo"], g["risco"]) for g in grupos]
