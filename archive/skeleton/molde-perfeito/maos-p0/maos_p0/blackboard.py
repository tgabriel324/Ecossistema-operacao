"""Mao 2: blackboard tipado persistente em SQLite.

Estado da missao fora do prompt e fora do chat livre. Hipotese nao vira
fato sem verificacao aprovada da mesma missao apontando para ela. Fato
exige fonte. Tipo de item e imutavel: promover hipotese cria fato novo
ligado a ela. Status promovida so nasce da promocao validada: mudar
status na mao para promovida e recusado, e item nao nasce promovido.
Resumo continua mostrando hipotese como nao verificada ate existir fato
ligado a ela na mesma missao, mesmo se um registro antigo disser
promovida sem fato.
"""
import json
import sqlite3
import time

from .comum import numero_valido, texto_valido

TIPOS = {
    "objetivo",
    "lista_mestra",
    "fato",
    "evidencia",
    "hipotese",
    "decisao",
    "bloqueio",
    "risco",
    "resultado",
    "verificacao",
    "efeito",
}
STATUS = {"aberto", "em_andamento", "concluido", "aprovado", "reprovado", "promovida", "cancelado"}


def _id_valido(item_id):
    return isinstance(item_id, int) and not isinstance(item_id, bool)


class Blackboard:
    def __init__(self, caminho_db):
        self.conn = sqlite3.connect(str(caminho_db))
        self.conn.row_factory = sqlite3.Row
        self.conn.execute(
            """CREATE TABLE IF NOT EXISTS itens (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                missao TEXT NOT NULL,
                tipo TEXT NOT NULL,
                titulo TEXT NOT NULL,
                conteudo TEXT NOT NULL DEFAULT '{}',
                status TEXT NOT NULL DEFAULT 'aberto',
                fonte TEXT,
                autor TEXT,
                ligado_a INTEGER,
                criado_em REAL NOT NULL,
                atualizado_em REAL NOT NULL
            )"""
        )
        self.conn.commit()

    def fechar(self):
        self.conn.close()

    def adicionar(self, missao, tipo, titulo, conteudo=None, status="aberto",
                  fonte=None, autor=None, ligado_a=None, agora=None):
        if not texto_valido(missao):
            raise ValueError("item sem missao valida, esperado texto nao vazio")
        if tipo not in TIPOS:
            raise ValueError(f"tipo fora do blackboard tipado: {tipo}")
        if status not in STATUS:
            raise ValueError(f"status invalido: {status}")
        if status == "promovida":
            raise ValueError(
                "item nao nasce promovido: promovida so via promover_hipotese "
                "com verificacao aprovada da mesma missao"
            )
        if not texto_valido(titulo):
            raise ValueError("item sem titulo valido, esperado texto nao vazio")
        if conteudo is not None and not isinstance(conteudo, dict):
            raise ValueError("conteudo malformado, esperado objeto")
        for campo, valor in (("fonte", fonte), ("autor", autor)):
            if valor is not None and not isinstance(valor, str):
                raise ValueError(f"{campo} malformado, esperado texto")
        if ligado_a is not None and not _id_valido(ligado_a):
            raise ValueError("ligado_a malformado, esperado id inteiro")
        if tipo == "fato" and not texto_valido(fonte):
            raise ValueError("fato sem fonte nao entra no blackboard")
        agora = time.time() if agora is None else agora
        if not numero_valido(agora):
            raise ValueError("agora malformado, esperado numero")
        try:
            conteudo_json = json.dumps(conteudo or {}, ensure_ascii=False, allow_nan=False)
        except (TypeError, ValueError):
            raise ValueError("conteudo malformado, nao serializavel em JSON valido")
        cur = self.conn.execute(
            "INSERT INTO itens (missao, tipo, titulo, conteudo, status, fonte, autor,"
            " ligado_a, criado_em, atualizado_em) VALUES (?,?,?,?,?,?,?,?,?,?)",
            (missao, tipo, titulo, conteudo_json,
             status, fonte, autor, ligado_a, agora, agora),
        )
        self.conn.commit()
        return self.ler(cur.lastrowid)

    def ler(self, item_id):
        if not _id_valido(item_id):
            return None
        row = self.conn.execute("SELECT * FROM itens WHERE id = ?", (item_id,)).fetchone()
        return self._dict(row) if row else None

    def listar(self, missao, tipo=None, status=None):
        sql = "SELECT * FROM itens WHERE missao = ?"
        args = [missao]
        if tipo:
            sql += " AND tipo = ?"
            args.append(tipo)
        if status:
            sql += " AND status = ?"
            args.append(status)
        sql += " ORDER BY id"
        return [self._dict(r) for r in self.conn.execute(sql, args)]

    def _atualizar_status(self, item_id, status, agora):
        self.conn.execute(
            "UPDATE itens SET status = ?, atualizado_em = ? WHERE id = ?",
            (status, agora, item_id),
        )
        self.conn.commit()
        return self.ler(item_id)

    def mudar_status(self, item_id, status, agora=None):
        if status not in STATUS:
            raise ValueError(f"status invalido: {status}")
        if status == "promovida":
            raise ValueError(
                "promovida so via promover_hipotese com verificacao aprovada "
                "da mesma missao, nunca por mudar_status"
            )
        item = self.ler(item_id)
        if item is None:
            raise ValueError(f"item inexistente: {item_id}")
        agora = time.time() if agora is None else agora
        if not numero_valido(agora):
            raise ValueError("agora malformado, esperado numero")
        return self._atualizar_status(item_id, status, agora)

    def promover_hipotese(self, hipotese_id, verificacao_id, fonte, autor=None, agora=None):
        """Hipotese so vira fato com verificacao aprovada da mesma missao."""
        hipotese = self.ler(hipotese_id)
        if hipotese is None or hipotese["tipo"] != "hipotese":
            raise ValueError("item nao e hipotese")
        if hipotese["status"] == "promovida":
            raise ValueError("hipotese ja promovida, promocao nao duplica fato")
        verificacao = self.ler(verificacao_id)
        if verificacao is None or verificacao["tipo"] != "verificacao":
            raise ValueError("sem verificacao registrada, hipotese nao vira fato")
        if verificacao["missao"] != hipotese["missao"]:
            raise ValueError(
                "verificacao de outra missao nao promove hipotese desta missao"
            )
        if verificacao["status"] not in ("aprovado", "concluido"):
            raise ValueError("verificacao nao aprovada, hipotese nao vira fato")
        conteudo = verificacao["conteudo"]
        alvo = conteudo.get("alvo_id") if isinstance(conteudo, dict) else None
        if alvo is None:
            alvo = verificacao.get("ligado_a")
        if alvo != hipotese_id:
            raise ValueError("verificacao nao aponta para esta hipotese")
        if not texto_valido(fonte):
            raise ValueError("promocao sem fonte nao vira fato")
        agora = time.time() if agora is None else agora
        if not numero_valido(agora):
            raise ValueError("agora malformado, esperado numero")
        fato = self.adicionar(
            hipotese["missao"], "fato", hipotese["titulo"], hipotese["conteudo"],
            status="concluido", fonte=fonte, autor=autor, ligado_a=hipotese_id,
            agora=agora,
        )
        self._atualizar_status(hipotese_id, "promovida", agora)
        return fato

    def resumo(self, missao):
        itens = self.listar(missao)
        por_tipo = {}
        por_status = {}
        for item in itens:
            por_tipo[item["tipo"]] = por_tipo.get(item["tipo"], 0) + 1
            por_status[item["status"]] = por_status.get(item["status"], 0) + 1
        # Hipotese verificada de verdade tem fato ligado a ela nesta missao.
        # Status promovida sem fato ligado continua nao verificada no resumo.
        com_fato = {
            i["ligado_a"] for i in itens
            if i["tipo"] == "fato" and i["ligado_a"] is not None
        }
        return {
            "missao": missao,
            "total": len(itens),
            "por_tipo": por_tipo,
            "por_status": por_status,
            "bloqueios_abertos": [
                i["titulo"] for i in itens
                if i["tipo"] == "bloqueio" and i["status"] in ("aberto", "em_andamento")
            ],
            "hipoteses_nao_verificadas": [
                i["titulo"] for i in itens
                if i["tipo"] == "hipotese"
                and not (i["status"] == "promovida" and i["id"] in com_fato)
            ],
        }

    @staticmethod
    def _dict(row):
        item = dict(row)
        try:
            item["conteudo"] = json.loads(item["conteudo"] or "{}")
        except (TypeError, ValueError):
            item["conteudo"] = {}
        return item
