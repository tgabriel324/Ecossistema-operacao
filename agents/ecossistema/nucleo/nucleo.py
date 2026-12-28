#!/usr/bin/env python3
"""Nucleo comum leve do ecossistema Nyroh.

Liga as casas dos agentes sem virar sistema gigante:
cliente, empresa, marca, usuario, permissao, contrato, plano,
evento importante, aprovacao, log de decisao e link entre agentes.

Falha fechada: gastar, enviar externo, apagar e fechar negocio
exigem aprovacao registrada. Sem aprovacao, bloqueia.
"""
import hashlib
import json
import sqlite3
import time
import uuid
from pathlib import Path

import rotas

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


def _valor_centavos(payload):
    """Valor do pedido. Casas falam em reais, o pedido guarda centavos."""
    exato = payload.get("valor_centavos")
    if isinstance(exato, int) and not isinstance(exato, bool) and exato > 0:
        return exato
    for campo in ("teto_teste", "verba_diaria", "valor_mensal"):
        valor = payload.get(campo)
        if isinstance(valor, (int, float)) and not isinstance(valor, bool) \
                and valor > 0:
            return round(valor * 100)
    return None


class Nucleo:
    def __init__(self, caminho_db):
        self.db = Path(caminho_db)
        self.db.parent.mkdir(parents=True, exist_ok=True)
        self.con = sqlite3.connect(self.db)
        self.con.executescript(SCHEMA)
        self.con.commit()
        self._migrar()

    def fechar(self):
        self.con.close()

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

    def publicar(self, tipo, origem, destino, cliente_id="", payload=None, evento_id=None, raiz=""):
        """Publica evento idempotente. Mesmo id nao duplica."""
        evento_id = evento_id or uuid.uuid4().hex
        cur = self.con.execute(
            "INSERT OR IGNORE INTO eventos (id, tipo, origem, destino, cliente_id, payload, criado_em, consumido_por, raiz) VALUES (?,?,?,?,?,?,?, '', ?)",
            (evento_id, tipo, origem, destino, cliente_id,
             json.dumps(payload or {}, ensure_ascii=False), time.time(),
             raiz or evento_id),
        )
        self.con.commit()
        return {"id": evento_id, "novo": cur.rowcount == 1, "tipo": tipo,
                "origem": origem, "destino": destino}

    def publicar_para_todos(self, tipo, origem, cliente_id="", payload=None,
                            evento_id=None, raiz=""):
        """Um evento acorda todas as casas que o consomem."""
        evento_id = evento_id or uuid.uuid4().hex
        return [self.publicar(tipo, origem, destino, cliente_id, payload,
                              f"{evento_id}:{destino}", raiz or evento_id)
                for destino in rotas.destinos(tipo)]

    def emitir(self, resultado, agente, evento):
        """O que a casa emitiu segue com os dados do evento de origem."""
        payload = evento.get("payload")
        base = dict(payload) if isinstance(payload, dict) else {}
        base.pop("aprovacao_id", None)
        base.pop("acao_solicitada", None)
        base["origem_decisao"] = resultado["decisao"]
        saida = []
        for tipo in resultado.get("emite", []):
            # Id vindo do evento: reprocessar nao publica duas vezes.
            origem_id = evento.get("id") or uuid.uuid4().hex
            saida += self.publicar_para_todos(
                tipo, agente, evento.get("cliente_id", ""), base,
                f"{origem_id}>{agente}>{tipo}", evento.get("raiz", ""))
        return saida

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

    @staticmethod
    def digital(acao, agente, evento):
        """Marca do pedido: acao, casa, cliente, evento e dados exatos."""
        payload = {k: v for k, v in (evento.get("payload") or {}).items()
                   if k != "aprovacao_id"}
        corpo = json.dumps(
            [acao, agente, evento.get("cliente_id", ""),
             evento.get("tipo", ""), payload],
            ensure_ascii=False, sort_keys=True, default=str)
        return hashlib.sha256(corpo.encode()).hexdigest()

    def pedir_aprovacao(self, acao, agente, descricao, evento=None,
                        valor_centavos=None):
        """Pedido igual ainda pendente nao vira outro."""
        marca = self.digital(acao, agente, evento) if evento else \
            hashlib.sha256(f"{acao}|{agente}|{descricao}".encode()).hexdigest()
        igual = self.con.execute(
            "SELECT id FROM aprovacoes WHERE hash=? AND status='pendente'",
            (marca,)).fetchone()
        if igual:
            return igual[0]
        aprovacao_id = uuid.uuid4().hex
        self.con.execute(
            "INSERT INTO aprovacoes (id, acao, agente, descricao, status, "
            "decidido_por, criado_em, hash, cliente_id, valor_centavos, "
            "evento_json, raiz) VALUES (?,?,?,?,'pendente','',?,?,?,?,?,?)",
            (aprovacao_id, acao, agente, descricao, time.time(), marca,
             (evento or {}).get("cliente_id", ""), valor_centavos,
             json.dumps(evento, ensure_ascii=False) if evento else None,
             (evento or {}).get("raiz", "")))
        self.con.commit()
        return aprovacao_id

    def exigir_aprovacao(self, resultado, agente, evento):
        """Acao que muda o mundo so passa com o sim do Thomas para este
        cliente, estes dados e este valor. O sim vale uma vez."""
        acao = resultado.get("acao", "")
        if not acao or acao not in ACOES_QUE_EXIGEM_APROVACAO:
            return resultado
        payload = evento.get("payload")
        payload = payload if isinstance(payload, dict) else {}
        if self.usar_aprovacao(payload.get("aprovacao_id"), acao, agente,
                               evento):
            return resultado
        valor = _valor_centavos(payload)
        if acao == "gastar" and valor is None:
            return {"decisao": "gasto_sem_valor_bloqueado", "emite": [],
                    "wake": True, "motivo": "gasto precisa de valor exato "
                    "antes de pedir o sim do Thomas"}
        pedido = self.pedir_aprovacao(acao, agente, resultado["decisao"],
                                      evento, valor)
        return {"decisao": "bloqueado_aguardando_aprovacao_thomas",
                "emite": [], "wake": True, "aprovacao_id": pedido,
                "motivo": f"acao {acao} exige sim especifico do Thomas"}

    def usar_aprovacao(self, aprovacao_id, acao, agente, evento):
        if not isinstance(aprovacao_id, str) or not aprovacao_id:
            return False
        cur = self.con.execute(
            "UPDATE aprovacoes SET consumida_em=? WHERE id=? AND acao=? "
            "AND agente=? AND hash=? AND status='aprovada' "
            "AND decidido_por='thomas' AND consumida_em IS NULL",
            (time.time(), aprovacao_id, acao, agente,
             self.digital(acao, agente, evento)))
        self.con.commit()
        return cur.rowcount == 1

    def decidir_aprovacao(self, aprovacao_id, aprovado, decidido_por):
        if decidido_por != "thomas":
            raise PermissionError("so Thomas aprova o que muda o mundo")
        novo = "aprovada" if aprovado else "recusada"
        cur = self.con.execute(
            "UPDATE aprovacoes SET status=?, decidido_por=? "
            "WHERE id=? AND status='pendente'",
            (novo, decidido_por, aprovacao_id))
        self.con.commit()
        linha = self.con.execute(
            "SELECT status, agente, evento_json FROM aprovacoes WHERE id=?",
            (aprovacao_id,)).fetchone()
        if not linha:
            raise KeyError(aprovacao_id)
        if cur.rowcount != 1 and linha[0] != novo:
            raise ValueError("aprovacao ja decidida, decisao nao muda")
        return {"status": linha[0], "agente": linha[1],
                "evento": json.loads(linha[2]) if linha[2] else None}

    def acao_liberada(self, acao, aprovacao_id=""):
        """Falha fechada: na duvida, bloqueia."""
        if acao not in ACOES_QUE_EXIGEM_APROVACAO:
            return True
        if not aprovacao_id:
            return False
        linha = self.con.execute(
            "SELECT status, acao FROM aprovacoes "
            "WHERE id=? AND consumida_em IS NULL", (aprovacao_id,)
        ).fetchone()
        return bool(linha and linha[0] == "aprovada" and linha[1] == acao)

    def registrar_decisao(self, agente, decisao, motivo, evento_id="",
                          evento=None, detalhe=None):
        evento = evento or {}
        self.con.execute(
            "INSERT INTO log_decisoes (agente, decisao, motivo, evento_id, "
            "criado_em, raiz, tipo, cliente_id, detalhe) "
            "VALUES (?,?,?,?,?,?,?,?,?)",
            (agente, decisao, motivo, evento_id, time.time(),
             evento.get("raiz", ""), evento.get("tipo", ""),
             evento.get("cliente_id", ""),
             json.dumps(detalhe, ensure_ascii=False, default=str)
             if detalhe else None),
        )
        self.con.commit()

    def resultado_de(self, raizes):
        """Tudo que saiu de um evento: decisoes, pedidos e avisos."""
        marcas = ",".join("?" * len(raizes))

        def linhas(sql):
            cur = self.con.execute(sql.format(marcas), tuple(raizes))
            nomes = [c[0] for c in cur.description]
            return [dict(zip(nomes, linha)) for linha in cur]

        decisoes = linhas(
            "SELECT id, agente, decisao, motivo, evento_id, tipo, cliente_id, "
            "detalhe FROM log_decisoes WHERE raiz IN ({}) ORDER BY id")
        for d in decisoes:
            d["detalhe"] = json.loads(d["detalhe"]) if d["detalhe"] else {}
        return {
            "decisoes": decisoes,
            "pedidos": linhas(
                "SELECT id, acao, agente, descricao, cliente_id, "
                "valor_centavos, evento_json FROM aprovacoes "
                "WHERE raiz IN ({}) AND status='pendente'"),
            "avisos": linhas(
                "SELECT id, tipo, origem, cliente_id FROM eventos WHERE "
                "raiz IN ({}) AND destino='" + rotas.PAINEL + "'")}

    def parados(self, limite=50):
        cur = self.con.execute(
            "SELECT evento_id, tipo, destino, erro, tentativas FROM "
            "dead_letter ORDER BY criado_em DESC LIMIT ?", (limite,))
        nomes = [c[0] for c in cur.description]
        return [dict(zip(nomes, linha)) for linha in cur]

    def _migrar(self):
        novas = {
            "eventos": {"tentativas": "INTEGER DEFAULT 0",
                        "proxima_tentativa": "REAL DEFAULT 0",
                        "raiz": "TEXT DEFAULT ''"},
            "aprovacoes": {"cliente_id": "TEXT DEFAULT ''",
                           "valor_centavos": "INTEGER",
                           "evento_json": "TEXT", "raiz": "TEXT DEFAULT ''",
                           "consumida_em": "REAL"},
            "log_decisoes": {"raiz": "TEXT DEFAULT ''", "tipo": "TEXT",
                             "cliente_id": "TEXT", "detalhe": "TEXT"},
        }
        for tabela, colunas in novas.items():
            atuais = {l[1] for l in self.con.execute(
                f"PRAGMA table_info({tabela})")}
            for nome, tipo in colunas.items():
                if nome not in atuais:
                    self.con.execute(
                        f"ALTER TABLE {tabela} ADD COLUMN {nome} {tipo}")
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
            "SELECT id, tipo, origem, cliente_id, payload, raiz FROM eventos "
            "WHERE destino=? AND consumido_por='' AND "
            "COALESCE(proxima_tentativa,0)<=? ORDER BY criado_em LIMIT ?",
            (destino, time.time(), limite)).fetchall()
        return [{"id": i, "tipo": t, "origem": o, "cliente_id": c,
                 "payload": json.loads(p), "raiz": r}
                for i, t, o, c, p, r in linhas]

    def falhar(self, evento_id, erro, max_tentativas=3):
        """Retry com espera crescente. Estourou teto, dead letter."""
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
        # Copia pelo proprio SQLite: consistente mesmo com escrita no meio.
        copia = sqlite3.connect(destino)
        try:
            self.con.backup(copia)
            integro = copia.execute("PRAGMA integrity_check").fetchone()[0]
        finally:
            copia.close()
        if integro != "ok":
            raise ValueError("backup nao passou na conferencia")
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
        fonte = sqlite3.connect(origem)
        try:
            fonte.backup(self.con)
        finally:
            fonte.close()
        self._migrar()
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
