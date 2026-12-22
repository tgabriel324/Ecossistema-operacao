"""Mao 3: fila duravel SQLite.

Claim atomico, lease com expiracao, heartbeat, prioridade, prazo,
cancelamento, dead letter e dono unico por entidade. Item travado nao
trava a fila: lease vencido volta para claim de outro dono.

Lease vencido nao ressuscita: concluir, falhar e heartbeat exigem dono
igual e lease ainda valido no instante da chamada, mesmo sem reclaim de
outro dono. Cancelar job rodando exige o dono do job ou papel
autorizado configurado, padrao do adaptador atual Thomas, Kael ou coordenador. Qualquer chamador
nao cancela job rodando de outro. Job pendente, ainda sem dono, pode
ser cancelado sem dono declarado.
"""
import json
import sqlite3
import time

from .comum import numero_valido, texto_valido

STATUS_ATIVOS = ("pendente", "rodando")
from .adaptadores import PAPEIS_CANCELAMENTO_PADRAO

PAPEIS_CANCELAMENTO = PAPEIS_CANCELAMENTO_PADRAO


class DuplicidadeError(Exception):
    pass


def _id_valido(job_id):
    return isinstance(job_id, int) and not isinstance(job_id, bool)


def _agora_valido(agora):
    agora = time.time() if agora is None else agora
    if not numero_valido(agora):
        raise ValueError("agora malformado, esperado numero")
    return agora


def _lease_valido(lease_segundos):
    if not numero_valido(lease_segundos) or lease_segundos <= 0:
        raise ValueError("lease_segundos malformado, esperado numero positivo")
    return lease_segundos


class Fila:
    def __init__(self, caminho_db, papeis_cancelamento=None):
        self.papeis_cancelamento = set(PAPEIS_CANCELAMENTO if papeis_cancelamento is None else papeis_cancelamento)
        self.conn = sqlite3.connect(str(caminho_db), timeout=10)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute(
            """CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                entidade TEXT NOT NULL,
                tipo TEXT NOT NULL,
                payload TEXT NOT NULL DEFAULT '{}',
                prioridade INTEGER NOT NULL DEFAULT 0,
                status TEXT NOT NULL DEFAULT 'pendente',
                dono TEXT,
                lease_expira REAL,
                heartbeat REAL,
                tentativas INTEGER NOT NULL DEFAULT 0,
                max_tentativas INTEGER NOT NULL DEFAULT 3,
                prazo REAL,
                erro TEXT,
                resultado TEXT,
                criado_em REAL NOT NULL,
                atualizado_em REAL NOT NULL
            )"""
        )
        self.conn.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_entidade_ativa ON jobs(entidade)"
            " WHERE status IN ('pendente', 'rodando')"
        )
        self.conn.commit()

    def fechar(self):
        self.conn.close()

    def enfileirar(self, entidade, tipo, payload=None, prioridade=0, prazo=None,
                   max_tentativas=3, agora=None):
        if not texto_valido(entidade):
            raise ValueError("entidade malformada, esperado texto nao vazio")
        if not texto_valido(tipo):
            raise ValueError("tipo malformado, esperado texto nao vazio")
        if payload is not None and not isinstance(payload, dict):
            raise ValueError("payload malformado, esperado objeto")
        if not isinstance(prioridade, int) or isinstance(prioridade, bool):
            raise ValueError("prioridade malformada, esperado inteiro")
        if prazo is not None and not numero_valido(prazo):
            raise ValueError("prazo malformado, esperado numero")
        if (
            not isinstance(max_tentativas, int)
            or isinstance(max_tentativas, bool)
            or max_tentativas < 1
        ):
            raise ValueError("max_tentativas malformado, esperado inteiro positivo")
        agora = _agora_valido(agora)
        try:
            payload_json = json.dumps(payload or {}, ensure_ascii=False, allow_nan=False)
        except (TypeError, ValueError):
            raise ValueError("payload malformado, nao serializavel em JSON valido")
        try:
            cur = self.conn.execute(
                "INSERT INTO jobs (entidade, tipo, payload, prioridade, prazo,"
                " max_tentativas, criado_em, atualizado_em) VALUES (?,?,?,?,?,?,?,?)",
                (entidade, tipo, payload_json,
                 prioridade, prazo, max_tentativas, agora, agora),
            )
            self.conn.commit()
        except sqlite3.IntegrityError:
            self.conn.rollback()
            raise DuplicidadeError(
                f"entidade ja tem job ativo, dono unico violado: {entidade}"
            )
        return self.ler(cur.lastrowid)

    def ler(self, job_id):
        if not _id_valido(job_id):
            return None
        row = self.conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
        return self._dict(row) if row else None

    def listar(self, status=None):
        if status:
            rows = self.conn.execute(
                "SELECT * FROM jobs WHERE status = ? ORDER BY prioridade DESC, id", (status,)
            )
        else:
            rows = self.conn.execute("SELECT * FROM jobs ORDER BY prioridade DESC, id")
        return [self._dict(r) for r in rows]

    def claim(self, dono, lease_segundos=300, agora=None):
        """Pega o proximo job pendente ou com lease vencido, atomicamente."""
        if not texto_valido(dono):
            raise ValueError("dono malformado, esperado texto nao vazio")
        lease_segundos = _lease_valido(lease_segundos)
        agora = _agora_valido(agora)
        self.conn.execute("BEGIN IMMEDIATE")
        try:
            row = self.conn.execute(
                """SELECT * FROM jobs
                   WHERE status = 'pendente'
                      OR (status = 'rodando' AND lease_expira IS NOT NULL AND lease_expira < ?)
                   ORDER BY prioridade DESC,
                            CASE WHEN prazo IS NULL THEN 1 ELSE 0 END, prazo ASC, id ASC
                   LIMIT 1""",
                (agora,),
            ).fetchone()
            if row is None:
                self.conn.execute("COMMIT")
                return None
            self.conn.execute(
                "UPDATE jobs SET status = 'rodando', dono = ?, lease_expira = ?,"
                " heartbeat = ?, atualizado_em = ? WHERE id = ?",
                (dono, agora + lease_segundos, agora, agora, row["id"]),
            )
            self.conn.execute("COMMIT")
        except Exception:
            self.conn.execute("ROLLBACK")
            raise
        return self.ler(row["id"])

    def heartbeat(self, job_id, dono, lease_segundos=300, agora=None):
        lease_segundos = _lease_valido(lease_segundos)
        agora = _agora_valido(agora)
        if not _id_valido(job_id) or not texto_valido(dono):
            raise ValueError("heartbeat recusado: job ou dono malformado")
        cur = self.conn.execute(
            "UPDATE jobs SET heartbeat = ?, lease_expira = ?, atualizado_em = ?"
            " WHERE id = ? AND dono = ? AND status = 'rodando'"
            " AND lease_expira IS NOT NULL AND lease_expira >= ?",
            (agora, agora + lease_segundos, agora, job_id, dono, agora),
        )
        self.conn.commit()
        if cur.rowcount == 0:
            raise ValueError(
                "heartbeat recusado: job nao esta rodando com este dono "
                "e lease valido, lease vencido nao ressuscita"
            )
        return self.ler(job_id)

    def concluir(self, job_id, dono, resultado=None, agora=None):
        agora = _agora_valido(agora)
        if not _id_valido(job_id) or not texto_valido(dono):
            raise ValueError("concluir recusado: job ou dono malformado")
        try:
            resultado_json = json.dumps(resultado or {}, ensure_ascii=False, allow_nan=False)
        except (TypeError, ValueError):
            raise ValueError("resultado malformado, nao serializavel em JSON valido")
        cur = self.conn.execute(
            "UPDATE jobs SET status = 'concluido', resultado = ?, lease_expira = NULL,"
            " atualizado_em = ? WHERE id = ? AND dono = ? AND status = 'rodando'"
            " AND lease_expira IS NOT NULL AND lease_expira >= ?",
            (resultado_json, agora, job_id, dono, agora),
        )
        self.conn.commit()
        if cur.rowcount == 0:
            raise ValueError(
                "concluir recusado: job nao esta rodando com este dono "
                "e lease valido"
            )
        return self.ler(job_id)

    def falhar(self, job_id, dono, erro, agora=None):
        """Falha conta tentativa. Estourou max_tentativas, vai para dead letter."""
        agora = _agora_valido(agora)
        if not _id_valido(job_id) or not texto_valido(dono):
            raise ValueError("falhar recusado: job ou dono malformado")
        job = self.ler(job_id)
        if (
            job is None
            or job["dono"] != dono
            or job["status"] != "rodando"
            or job["lease_expira"] is None
            or job["lease_expira"] < agora
        ):
            raise ValueError(
                "falhar recusado: job nao esta rodando com este dono e lease valido"
            )
        tentativas = job["tentativas"] + 1
        status = "dead" if tentativas >= job["max_tentativas"] else "pendente"
        cur = self.conn.execute(
            "UPDATE jobs SET status = ?, tentativas = ?, erro = ?, dono = NULL,"
            " lease_expira = NULL, atualizado_em = ?"
            " WHERE id = ? AND dono = ? AND status = 'rodando'"
            " AND lease_expira IS NOT NULL AND lease_expira >= ?",
            (status, tentativas, str(erro), agora, job_id, dono, agora),
        )
        self.conn.commit()
        if cur.rowcount == 0:
            raise ValueError(
                "falhar recusado: job nao esta rodando com este dono e lease valido"
            )
        return self.ler(job_id)

    def cancelar(self, job_id, motivo=None, agora=None, dono=None, papel=None):
        """Cancela job ativo. Rodando exige dono do job ou papel autorizado."""
        agora = _agora_valido(agora)
        if not _id_valido(job_id):
            raise ValueError("cancelar recusado: job malformado")
        if motivo is not None and not isinstance(motivo, str):
            raise ValueError("motivo malformado, esperado texto")
        job = self.ler(job_id)
        if job is None or job["status"] not in STATUS_ATIVOS:
            raise ValueError("cancelar recusado: job nao esta ativo")
        if job["status"] == "rodando":
            autorizado = (
                (texto_valido(dono) and dono == job["dono"])
                or papel in self.papeis_cancelamento
            )
            if not autorizado:
                raise ValueError(
                    "cancelar recusado: job rodando de outro dono exige o dono "
                    "ou papel autorizado configurado, padrao do adaptador atual Thomas, Kael ou coordenador"
                )
        cur = self.conn.execute(
            "UPDATE jobs SET status = 'cancelado', erro = ?, dono = NULL,"
            " lease_expira = NULL, atualizado_em = ?"
            " WHERE id = ? AND status IN ('pendente', 'rodando')",
            (motivo, agora, job_id),
        )
        self.conn.commit()
        if cur.rowcount == 0:
            raise ValueError("cancelar recusado: job nao esta ativo")
        return self.ler(job_id)

    @staticmethod
    def _dict(row):
        job = dict(row)
        try:
            job["payload"] = json.loads(job["payload"] or "{}")
        except (TypeError, ValueError):
            job["payload"] = {}
        if job.get("resultado"):
            try:
                job["resultado"] = json.loads(job["resultado"])
            except (TypeError, ValueError):
                job["resultado"] = None
        return job
