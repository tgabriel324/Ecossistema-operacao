#!/usr/bin/env python3
"""Runtime da casa: consome evento, decide pela regra de dominio,
grava no banco proprio, emite evento pelo nucleo, falha fechada."""
import json
import sqlite3
import sys
import time
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CASA.parent.parent / "nucleo"))
sys.path.insert(0, str(CASA / "app"))
from nucleo import Nucleo  # noqa: E402
import regras  # noqa: E402

AGENTE = json.loads((CASA / "agent.json").read_text(encoding="utf-8"))


def banco():
    caminho = CASA / "estado" / "banco.db"
    caminho.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(caminho)
    con.execute("CREATE TABLE IF NOT EXISTS decisoes "
                "(id INTEGER PRIMARY KEY AUTOINCREMENT, evento TEXT, "
                "decisao TEXT, detalhe TEXT, criado_em REAL)")
    return con


def processar(evento, nucleo):
    resultado = regras.decidir(evento)
    acao = resultado.get("acao", "")
    aprovacao_id = (evento.get("payload") or {}).get("aprovacao_id", "")
    if acao and not nucleo.acao_liberada(acao, aprovacao_id):
        pedido = nucleo.pedir_aprovacao(
            acao, AGENTE["id"], resultado["decisao"])
        resultado = {"decisao": "bloqueado_aguardando_aprovacao_thomas",
                     "emite": [], "wake": True, "aprovacao_id": pedido,
                     "motivo": f"acao {acao} exige sim especifico do Thomas"}
    con = banco()
    con.execute("INSERT INTO decisoes (evento, decisao, detalhe, criado_em) "
                "VALUES (?,?,?,?)",
                (evento.get("tipo", ""), resultado["decisao"],
                 json.dumps(resultado, ensure_ascii=False), time.time()))
    con.commit()
    relido = con.execute("SELECT decisao FROM decisoes ORDER BY id DESC "
                         "LIMIT 1").fetchone()[0]
    assert relido == resultado["decisao"], "dado gravado nao releu igual"
    fila = CASA / "fila" / "fila.jsonl"
    fila.parent.mkdir(parents=True, exist_ok=True)
    with fila.open("a", encoding="utf-8") as arq:
        arq.write(json.dumps({"evento": evento.get("tipo"),
                              "decisao": resultado["decisao"],
                              "wake": resultado.get("wake", False)},
                             ensure_ascii=False) + "\n")
    emitidos = []
    for tipo in resultado.get("emite", []):
        destino = regras.DESTINOS.get(tipo, "")
        emitidos.append(nucleo.publicar(
            tipo, AGENTE["id"], destino,
            cliente_id=evento.get("cliente_id", ""),
            payload={"origem_decisao": resultado["decisao"]}))
    nucleo.registrar_decisao(AGENTE["id"], resultado["decisao"],
                             resultado.get("motivo", ""), evento.get("id", ""))
    resultado["emitidos"] = emitidos
    return resultado


def status():
    con = banco()
    total = con.execute("SELECT COUNT(*) FROM decisoes").fetchone()[0]
    return {"agente": AGENTE["id"], "decisoes": total,
            "metrica": AGENTE["metrica"]}


if __name__ == "__main__":
    nucleo = Nucleo(CASA.parent.parent / "nucleo" / "estado" / "nucleo.db")
    if len(sys.argv) > 1 and sys.argv[1] == "status":
        print(json.dumps(status(), ensure_ascii=False))
    else:
        for evento in nucleo.pendentes_lote(AGENTE["id"], limite=100):
            try:
                print(json.dumps(processar(evento, nucleo),
                                 ensure_ascii=False))
                nucleo.consumir(evento["id"], AGENTE["id"])
            except Exception as erro:
                print(json.dumps(nucleo.falhar(evento["id"], erro),
                                 ensure_ascii=False))
