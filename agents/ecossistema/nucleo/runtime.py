"""Runtime comum das casas: consome evento, decide pela regra de dominio,
grava no banco da casa, emite pela rota unica e falha fechada.

Antes este codigo era copiado igual em 12 casas.
"""
import json
import os
import sqlite3
import sys
import time
from pathlib import Path

from nucleo import Nucleo


class Runtime:
    def __init__(self, casa, regras):
        self.casa = Path(casa)
        self.regras = regras
        self.agente = json.loads(
            (self.casa / "agent.json").read_text(encoding="utf-8"))

    def pasta(self):
        """Dado de operacao pode morar fora do codigo."""
        base = os.environ.get("NYROH_DADOS_AGENTES")
        return Path(base) / self.agente["id"] if base else self.casa

    def banco(self):
        caminho = self.pasta() / "estado" / "banco.db"
        caminho.parent.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(caminho)
        con.execute("CREATE TABLE IF NOT EXISTS decisoes "
                    "(id INTEGER PRIMARY KEY AUTOINCREMENT, evento TEXT, "
                    "decisao TEXT, detalhe TEXT, criado_em REAL)")
        return con

    def processar(self, evento, nucleo):
        resultado = nucleo.exigir_aprovacao(
            self.regras.decidir(evento), self.agente["id"], evento)
        self._gravar(evento, resultado)
        resultado["emitidos"] = nucleo.emitir(
            resultado, self.agente["id"], evento)
        nucleo.registrar_decisao(
            self.agente["id"], resultado["decisao"],
            resultado.get("motivo", ""), evento.get("id", ""),
            evento=evento, detalhe=resultado)
        return resultado

    def _gravar(self, evento, resultado):
        con = self.banco()
        try:
            cur = con.execute(
                "INSERT INTO decisoes (evento, decisao, detalhe, criado_em) "
                "VALUES (?,?,?,?)",
                (evento.get("tipo", ""), resultado["decisao"],
                 json.dumps(resultado, ensure_ascii=False), time.time()))
            con.commit()
            relido = con.execute("SELECT decisao FROM decisoes WHERE id=?",
                                 (cur.lastrowid,)).fetchone()[0]
        finally:
            con.close()
        if relido != resultado["decisao"]:
            raise RuntimeError("dado gravado nao releu igual")

    def status(self):
        con = self.banco()
        try:
            total = con.execute("SELECT COUNT(*) FROM decisoes").fetchone()[0]
        finally:
            con.close()
        return {"agente": self.agente["id"], "decisoes": total,
                "metrica": self.agente["metrica"]}

    def principal(self):
        if len(sys.argv) > 1 and sys.argv[1] == "status":
            print(json.dumps(self.status(), ensure_ascii=False))
            return
        nucleo = Nucleo(Path(__file__).resolve().parent / "estado" /
                        "nucleo.db")
        for evento in nucleo.pendentes_lote(self.agente["id"], limite=100):
            try:
                print(json.dumps(self.processar(evento, nucleo),
                                 ensure_ascii=False))
                nucleo.consumir(evento["id"], self.agente["id"])
            except Exception as erro:  # vira nova tentativa registrada
                print(json.dumps(nucleo.falhar(evento["id"], erro),
                                 ensure_ascii=False))
        nucleo.fechar()
