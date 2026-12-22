#!/usr/bin/env python3
"""Nucleo comum leve do ecossistema Nyroh.

Liga as casas dos agentes sem virar sistema gigante:
cliente, empresa, marca, usuario, permissao, contrato, plano,
evento importante, aprovacao, log de decisao e link entre agentes.

Falha fechada: gastar, enviar externo, apagar e fechar negocio
exigem aprovacao registrada. Sem aprovacao, bloqueia.
"""
import hashlib
import shutil
import json
import sqlite3
import time
import uuid
from pathlib import Path

ACOES_QUE_EXIGEM_APROVACAO = {"gastar", "enviar_externo", "apagar", "fechar_negocio"}

SCHEMA = """
CREATE TABLE IF NOT EXISTS clientes (id TEXT PRIMARY KEY, nome TEXT, dados TEXT);
CREATE TABLE IF NOT EXISTS empresas (id TEXT PRIMARY KEY, cliente_id TEXT, nome TEXT, dados TEXT);
CREATE TABLE IF NOT EXISTS marcas (id TEXT PRIMARY KEY, empresa_id TEXT, nome TEXT, dados TEXT);
CREATE TABLE IF NOT EXISTS usuarios (id TEXT PRIMARY KEY, nome TEXT, papel TEXT);
CREATE TABLE IF NOT EXISTS permissoes (usuario_id TEXT, recurso TEXT, nivel TEXT);
CREATE TABLE IF NOT EXISTS contratos (id TEXT PRIMARY KEY, cliente_id TEXT, plano TEXT, valor REAL, status TEXT);
CREATE TABLE IF NOT EXISTS eventos (
  id TEXT PRIMARY KEY, tipo TEXT, origem TEXT, destino TEXT,
  cliente_id TEXT, payload TEXT, criado_em REAL, consumido_por TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS aprovacoes (
  id TEXT PRIMARY KEY, acao TEXT, agente TEXT, descricao TEXT,
  status TEXT, decidido_por TEXT, criado_em REAL, hash TEXT
);
CREATE TABLE IF NOT EXISTS dead_letter (
  evento_id TEXT PRIMARY KEY, tipo TEXT, destino TEXT, erro TEXT,
  tentativas INTEGER, criado_em REAL
);
CREATE INDEX IF NOT EXISTS idx_eventos_destino_pendente
  ON eventos(destino, consumido_por, criado_em);
CREATE TABLE IF NOT EXISTS log_decisoes (
  id INTEGER PRIMARY KEY AUTOINCREMENT, agente TEXT, decisao TEXT,
  motivo TEXT, evento_id TEXT, criado_em REAL
);
"""


class Nucleo:
    def __init__(self, caminho_db):
        self.db = Path(caminho_db)
        self.db.parent.mkdir(parents=True, exist_ok=True)
        self.con = sqlite3.connect(self.db)
        self.con.executescript(SCHEMA)
        self.con.commit()
        self._migrar()

    def registrar_cliente(self, cliente_id, nome, dados=None):
        self.con.execute(
            "INSERT OR REPLACE INTO clientes VALUES (?,?,?)",
            (cliente_id, nome, json.dumps(dados or {}, ensure_ascii=False)),
        )
        self.con.commit()

    def registrar_contrato(self, contrato_id, cliente_id, plano, valor, status="ativo"):
        self.con.execute(
            "INSERT OR REPLACE INTO contratos VALUES (?,?,?,?,?)",
            (contrato_id, cliente_id, plano, valor, status),
        )
        self.con.commit()

    def publicar(self, tipo, origem, destino, cliente_id="", payload=None, evento_id=None):
        """Publica evento idempotente. Mesmo id nao duplica."""
        evento_id = evento_id or uuid.uuid4().hex
        cur = self.con.execute(
            "INSERT OR IGNORE INTO eventos (id, tipo, origem, destino, cliente_id, payload, criado_em, consumido_por) VALUES (?,?,?,?,?,?,?, '')",
            (evento_id, tipo, origem, destino, cliente_id,
             json.dumps(payload or {}, ensure_ascii=False), time.time()),
        )
        self.con.commit()
        return {"id": evento_id, "novo": cur.rowcount == 1, "tipo": tipo,
                "origem": origem, "destino": destino}

    def pendentes(self, destino):
        linhas = self.con.execute(
            "SELECT id, tipo, origem, cliente_id, payload FROM eventos "
            "WHERE destino=? AND consumido_por='' ORDER BY criado_em",
            (destino,),
        ).fetchall()
        return [{"id": i, "tipo": t, "origem": o, "cliente_id": c,
                 "payload": json.loads(p)} for i, t, o, c, p in linhas]

    def consumir(self, evento_id, agente):
        self.con.execute("UPDATE eventos SET consumido_por=? WHERE id=?",
                         (agente, evento_id))
        self.con.commit()

    def consumir_lote(self, evento_ids, agente):
        self.con.executemany(
            "UPDATE eventos SET consumido_por=? WHERE id=?",
            [(agente, i) for i in evento_ids])
        self.con.commit()
        return len(evento_ids)

    def pedir_aprovacao(self, acao, agente, descricao):
        aprovacao_id = uuid.uuid4().hex
        corpo = f"{acao}|{agente}|{descricao}"
        self.con.execute(
            "INSERT INTO aprovacoes VALUES (?,?,?,?,?,?,?,?)",
            (aprovacao_id, acao, agente, descricao, "pendente", "",
             time.time(), hashlib.sha256(corpo.encode()).hexdigest()),
        )
        self.con.commit()
        return aprovacao_id

    def decidir_aprovacao(self, aprovacao_id, aprovado, decidido_por):
        if decidido_por != "thomas":
            raise PermissionError("so Thomas aprova o que muda o mundo")
        self.con.execute(
            "UPDATE aprovacoes SET status=?, decidido_por=? WHERE id=?",
            ("aprovada" if aprovado else "recusada", decidido_por, aprovacao_id),
        )
        self.con.commit()

    def acao_liberada(self, acao, aprovacao_id=""):
        """Falha fechada: na duvida, bloqueia."""
        if acao not in ACOES_QUE_EXIGEM_APROVACAO:
            return True
        if not aprovacao_id:
            return False
        linha = self.con.execute(
            "SELECT status, acao FROM aprovacoes WHERE id=?", (aprovacao_id,)
        ).fetchone()
        return bool(linha and linha[0] == "aprovada" and linha[1] == acao)

    def registrar_decisao(self, agente, decisao, motivo, evento_id=""):
        self.con.execute(
            "INSERT INTO log_decisoes (agente, decisao, motivo, evento_id, criado_em) "
            "VALUES (?,?,?,?,?)",
            (agente, decisao, motivo, evento_id, time.time()),
        )
        self.con.commit()

    def _migrar(self):
        colunas = [l[1] for l in self.con.execute("PRAGMA table_info(eventos)")]
        if "tentativas" not in colunas:
            self.con.execute("ALTER TABLE eventos ADD COLUMN tentativas INTEGER DEFAULT 0")
        if "proxima_tentativa" not in colunas:
            self.con.execute("ALTER TABLE eventos ADD COLUMN proxima_tentativa REAL DEFAULT 0")
        self.con.commit()

    def publicar_lote(self, eventos):
        """Lote duravel com dedup por id. Retorna novos e duplicados."""
        antes = self.con.execute("SELECT COUNT(*) FROM eventos").fetchone()[0]
        self.con.executemany(
            "INSERT OR IGNORE INTO eventos (id, tipo, origem, destino, "
            "cliente_id, payload, criado_em, consumido_por) "
            "VALUES (?,?,?,?,?,?,?,'')",
            [(e.get("id") or uuid.uuid4().hex, e["tipo"], e.get("origem", ""),
              e.get("destino", ""), e.get("cliente_id", ""),
              json.dumps(e.get("payload") or {}, ensure_ascii=False),
              time.time()) for e in eventos])
        self.con.commit()
        depois = self.con.execute("SELECT COUNT(*) FROM eventos").fetchone()[0]
        return {"novos": depois - antes,
                "duplicados": len(eventos) - (depois - antes)}

    def pendentes_lote(self, destino, limite=100):
        """Limite de lote: enxurrada nao acorda agente com tudo de uma vez."""
        limite = max(1, min(int(limite), 1000))
        linhas = self.con.execute(
            "SELECT id, tipo, origem, cliente_id, payload FROM eventos "
            "WHERE destino=? AND consumido_por='' AND "
            "COALESCE(proxima_tentativa,0)<=? ORDER BY criado_em LIMIT ?",
            (destino, time.time(), limite)).fetchall()
        return [{"id": i, "tipo": t, "origem": o, "cliente_id": c,
                 "payload": json.loads(p)} for i, t, o, c, p in linhas]

    def falhar(self, evento_id, erro, max_tentativas=3):
        """Retry com espera crescente. Estourou teto, dead letter."""
        self._migrar()
        linha = self.con.execute(
            "SELECT tipo, destino, COALESCE(tentativas,0) FROM eventos "
            "WHERE id=?", (evento_id,)).fetchone()
        if not linha:
            return {"dead_letter": False, "motivo": "evento nao existe"}
        tentativas = linha[2] + 1
        if tentativas >= max_tentativas:
            self.con.execute(
                "INSERT OR REPLACE INTO dead_letter VALUES (?,?,?,?,?,?)",
                (evento_id, linha[0], linha[1], str(erro)[:500],
                 tentativas, time.time()))
            self.con.execute(
                "UPDATE eventos SET consumido_por='dead_letter', "
                "tentativas=? WHERE id=?", (tentativas, evento_id))
            self.con.commit()
            return {"dead_letter": True, "tentativas": tentativas}
        espera = min(2 ** tentativas, 60)
        self.con.execute(
            "UPDATE eventos SET tentativas=?, proxima_tentativa=? WHERE id=?",
            (tentativas, time.time() + espera, evento_id))
        self.con.commit()
        return {"dead_letter": False, "tentativas": tentativas,
                "espera_segundos": espera}

    def backup(self, destino):
        self.con.commit()
        destino = Path(destino)
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(self.db, destino)
        digest = hashlib.sha256(destino.read_bytes()).hexdigest()
        destino.with_suffix(".sha256").write_text(digest, encoding="utf-8")
        return {"backup": str(destino), "sha256": digest}

    def rollback(self, origem):
        origem = Path(origem)
        esperado = origem.with_suffix(".sha256").read_text(
            encoding="utf-8").strip()
        atual = hashlib.sha256(origem.read_bytes()).hexdigest()
        if atual != esperado:
            raise ValueError("backup corrompido, rollback recusado")
        self.con.close()
        shutil.copyfile(origem, self.db)
        self.con = sqlite3.connect(self.db)
        return {"rollback": True, "status": self.status()}

    def status(self):
        def conta(sql):
            return self.con.execute(sql).fetchone()[0]
        return {
            "clientes": conta("SELECT COUNT(*) FROM clientes"),
            "contratos": conta("SELECT COUNT(*) FROM contratos"),
            "eventos": conta("SELECT COUNT(*) FROM eventos"),
            "eventos_pendentes": conta(
                "SELECT COUNT(*) FROM eventos WHERE consumido_por=''"),
            "aprovacoes_pendentes": conta(
                "SELECT COUNT(*) FROM aprovacoes WHERE status='pendente'"),
            "decisoes": conta("SELECT COUNT(*) FROM log_decisoes"),
            "dead_letter": conta("SELECT COUNT(*) FROM dead_letter"),
        }
