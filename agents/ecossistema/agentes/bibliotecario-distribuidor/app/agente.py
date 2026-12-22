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
import distribuidor  # noqa: E402

AGENTE = json.loads((CASA / "agent.json").read_text(encoding="utf-8"))


def banco(casa=None):
    caminho = Path(casa or CASA) / "estado" / "banco.db"
    caminho.parent.mkdir(parents=True, exist_ok=True)
    if not distribuidor._arquivo_seguro(caminho):
        raise ValueError("banco com link inseguro recusado")
    con = sqlite3.connect(caminho)
    con.execute("CREATE TABLE IF NOT EXISTS decisoes "
                "(id INTEGER PRIMARY KEY AUTOINCREMENT, evento TEXT, "
                "decisao TEXT, detalhe TEXT, criado_em REAL)")
    return con


def _aprovacao_registrada(nucleo, aprovacao_id, manifesto):
    """Sim so vale registrado no nucleo, decidido pelo Thomas e
    vinculado a esta peca, versao e hash na descricao. Campo
    auto-declarado e aprovacao generica antiga nao aprovam nada."""
    if not aprovacao_id or not isinstance(aprovacao_id, (str, int)):
        return False
    linha = nucleo.con.execute(
        "SELECT status, decidido_por, descricao, acao, agente "
        "FROM aprovacoes WHERE id=?", (aprovacao_id,)).fetchone()
    if not linha or linha[0] != "aprovada" or linha[1] != "thomas":
        return False
    if linha[3] not in ("distribuir_risco_alto", "gastar") or \
            linha[4] != AGENTE["id"]:
        return False
    esperado = (f"{manifesto.get('id')}@{manifesto.get('versao')} "
                f"{str(manifesto.get('hash_conteudo', ''))[:16]}")
    esperado_completo = (
        f"{manifesto.get('id')}@{manifesto.get('versao')} "
        f"{manifesto.get('hash_conteudo', '')}")
    return linha[2] in (esperado, esperado_completo) and \
        linha[3] in ("distribuir_risco_alto", "gastar")


def processar(evento, nucleo, casa=None):
    casa = Path(casa or CASA)
    resultado = regras.decidir(evento)
    if resultado.get("decisao") == "barrar_risco_alto_sem_sim_do_thomas":
        manifesto_r = (evento.get("payload") or {}).get("manifesto") or {}
        descricao = (f"{manifesto_r.get('id')}@{manifesto_r.get('versao')} "
                     f"{str(manifesto_r.get('hash_conteudo',''))[:16]}")
        existente = nucleo.con.execute(
            "SELECT id FROM aprovacoes WHERE status='pendente' "
            "AND descricao=?", (descricao,)).fetchone()
        resultado["aprovacao_id"] = existente[0] if existente else \
            nucleo.pedir_aprovacao("distribuir_risco_alto",
                                   AGENTE["id"], descricao)
    # Evento de peca distribui de verdade ou barra. Nunca emite
    # peca.distribuida sem Guardiao validar e candidato instalar.
    if evento.get("tipo") in ("peca.nova", "boilerplate.atualizado") \
            and resultado["decisao"] == \
            "distribuir_para_candidato_com_guardiao":
        payload = evento.get("payload") or {}
        manifesto = payload.get("manifesto") or {}
        # Base presa a peca, sem fallback: pecas/<id>/ ou barra.
        # Exemplo marcado usa pecas/<id>/ tambem, prova da peca.
        peca_id = str(manifesto.get("id", ""))
        base = casa / "pecas" / peca_id if \
            distribuidor.SLUG.match(peca_id) else casa / "pecas" / "__invalida__"
        dist = distribuidor.Distribuidor(
            casa / "estado" / "banco.db", casa / "candidatos")
        prova = dist.distribuir(
            manifesto, base,
            aprovacao_registrada=_aprovacao_registrada(
                nucleo, payload.get("aprovacao_id", ""), manifesto),
            aprovacao_id=payload.get("aprovacao_id", ""))
        payload_evento = {
            "peca": prova.get("peca"), "versao": prova.get("versao"),
            "status": prova["status"],
            "destinos": [d for d in (manifesto.get("destinos") or [])
                         if d in distribuidor.AGENTES_CONHECIDOS],
            "exemplo": manifesto.get("exemplo") is True,
            "faltas_graves": prova.get("faltas_graves", []),
            "resultados": prova.get("resultados", [])}
        if prova["status"] in ("promovida", "duplicada"):
            resultado = {"decisao": "peca_exemplo_distribuida_com_guardiao"
                         if manifesto.get("exemplo") is True else
                         "peca_distribuida_com_guardiao",
                         "emite": ["peca.exemplo_distribuida"]
                         if manifesto.get("exemplo") is True else
                         ["peca.distribuida"],
                         "wake": prova["wake"], "distribuicao": prova,
                         "payload_evento": payload_evento,
                         "motivo": "candidato instalado e ponteiro "
                                   "promovido com prova relida"}
        elif prova["status"] == "parcial":
            resultado = {"decisao": "peca_parcial_destino_barrado",
                         "emite": ["peca.distribuida", "peca.barrada"],
                         "wake": True, "distribuicao": prova,
                         "payload_evento": payload_evento,
                         "motivo": "um destino promoveu e outro barrou, "
                                   "parcial nunca vira pronto"}
        else:
            pedido = None
            if any("risco_alto" in f for f in
                   prova.get("faltas_graves", [])):
                pedido = nucleo.pedir_aprovacao(
                    "distribuir_risco_alto", AGENTE["id"],
                    f"{manifesto.get('id')}@{manifesto.get('versao')} "
                    f"{str(manifesto.get('hash_conteudo',''))[:16]}")
            resultado = {"decisao": "peca_barrada_pelo_guardiao",
                         "aprovacao_id": pedido,
                         "emite": ["peca.barrada"], "wake": True,
                         "distribuicao": prova,
                         "payload_evento": payload_evento,
                         "motivo": "Guardiao barrou, nada promovido "
                                   "como pronto"}
    # Rollback por evento executa de verdade ou barra. Nunca emite
    # distribuida sem voltar o ponteiro com prova.
    if evento.get("tipo") == "distribuicao.rollback" \
            and resultado["decisao"] == \
            "voltar_versao_anterior_guardada":
        payload = evento.get("payload") or {}
        volta = distribuidor.Distribuidor(
            casa / "estado" / "banco.db",
            casa / "candidatos").rollback(
            payload.get("agente", ""), payload.get("peca_id", ""))
        if volta.get("rollback"):
            resultado = {"decisao": "rollback_executado_com_prova",
                         "emite": ["peca.distribuida"], "wake": False,
                         "rollback": volta,
                         "payload_evento": {
                             "peca": volta.get("peca"),
                             "versao": volta.get("versao_atual"),
                             "versoes_por_destino": volta.get(
                                 "versoes_por_destino", {}),
                             "status": "rollback",
                             "destinos": list(
                                 volta.get("resultados", {}).keys())
                             or [volta.get("agente")]},
                         "motivo": "ponteiro voltou com candidato e "
                                   "hash conferidos"}
        else:
            resultado = {"decisao": "rollback_barrado_sem_prova",
                         "emite": ["peca.barrada"], "wake": True,
                         "rollback": volta,
                         "payload_evento": {
                             "peca": payload.get("peca_id")
                             if distribuidor.SLUG.match(
                                 str(payload.get("peca_id", "")))
                             else "peca-invalida",
                             "status": "rollback_barrado",
                             "destinos": list(
                                 volta.get("resultados", {}).keys())
                             or [payload.get("agente")
                                 if payload.get("agente") in
                                 distribuidor.AGENTES_CONHECIDOS
                                 else "bibliotecario-distribuidor"],
                             "faltas_graves": [volta.get("motivo", "")]},
                         "motivo": volta.get("motivo", "rollback barrado")}
    acao = resultado.get("acao", "")
    aprovacao_id = (evento.get("payload") or {}).get("aprovacao_id", "")
    if not isinstance(aprovacao_id, (str, int)):
        aprovacao_id = ""
    if acao and not nucleo.acao_liberada(acao, aprovacao_id):
        pedido = nucleo.pedir_aprovacao(
            acao, AGENTE["id"], resultado["decisao"])
        resultado = {"decisao": "bloqueado_aguardando_aprovacao_thomas",
                     "emite": [], "wake": True, "aprovacao_id": pedido,
                     "motivo": f"acao {acao} exige sim especifico do Thomas"}
    con = banco(casa)
    detalhe = json.dumps(resultado, ensure_ascii=False)
    if distribuidor.contem_segredo(detalhe):
        detalhe = json.dumps({"decisao": resultado["decisao"],
                              "detalhe": "redigido_pelo_guardiao"},
                             ensure_ascii=False)
    tipo_evento = str(evento.get("tipo", ""))
    if distribuidor.contem_segredo(tipo_evento) or len(tipo_evento) > 80:
        tipo_evento = "evento-invalido"
    con.execute("INSERT INTO decisoes (evento, decisao, detalhe, criado_em) "
                "VALUES (?,?,?,?)",
                (tipo_evento, resultado["decisao"], detalhe, time.time()))
    con.commit()
    relido = con.execute("SELECT decisao FROM decisoes ORDER BY id DESC "
                         "LIMIT 1").fetchone()[0]
    assert relido == resultado["decisao"], "dado gravado nao releu igual"
    fila = casa / "fila" / "fila.jsonl"
    fila.parent.mkdir(parents=True, exist_ok=True)
    if distribuidor._arquivo_seguro(fila):
        with fila.open("a", encoding="utf-8") as arq:
            arq.write(json.dumps({"evento": tipo_evento,
                                  "decisao": resultado["decisao"],
                                  "wake": resultado.get("wake", False)},
                                 ensure_ascii=False) + "\n")
    else:
        resultado["wake"] = True
        resultado["fila_barrada_link_inseguro"] = True
    emitidos = []
    for tipo in resultado.get("emite", []):
        destino = regras.DESTINOS.get(tipo, "")
        emitidos.append(nucleo.publicar(
            tipo, AGENTE["id"], destino,
            cliente_id=evento.get("cliente_id", "")
            if distribuidor.SLUG.match(
                str(evento.get("cliente_id", ""))) and
            not distribuidor.contem_segredo(
                str(evento.get("cliente_id", "")))
            else "cliente-invalido",
            payload={"origem_decisao": resultado["decisao"],
                             **resultado.get("payload_evento", {})}))
    motivo = str(resultado.get("motivo", ""))
    if distribuidor.contem_segredo(motivo):
        motivo = "motivo_redigido_pelo_guardiao"
    nucleo.registrar_decisao(AGENTE["id"], resultado["decisao"],
                             motivo, evento.get("id", "")
                             if distribuidor.SLUG.match(
                                 str(evento.get("id", ""))) and
                             not distribuidor.contem_segredo(
                                 str(evento.get("id", "")))
                             else "evento-invalido")
    resultado["emitidos"] = emitidos
    return resultado


def status(casa=None):
    con = banco(casa)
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
