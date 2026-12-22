"""Mao 10: painel de saude do squad, relatorio a partir de fila,
blackboard e trace. Sem heartbeat, vigia e parado ou desconhecido,
nunca inventado vivo. Heartbeat no futuro ou malformado e desconhecido
invalido, nunca vivo. Fonte ausente vira nao informado.
"""
import time
from collections import Counter
from pathlib import Path

from .blackboard import Blackboard
from .comum import numero_valido
from .fila import Fila
from .trace import Trace


def estado_vigia(heartbeat_em, agora, limite_segundos=900):
    if heartbeat_em is None:
        return "desconhecido, sem heartbeat registrado"
    if not numero_valido(heartbeat_em) or not numero_valido(agora):
        return "desconhecido, heartbeat invalido, esperado numero"
    if not numero_valido(limite_segundos) or limite_segundos < 0:
        return "desconhecido, limite de heartbeat invalido"
    if heartbeat_em > agora:
        return "desconhecido, heartbeat no futuro, invalido"
    if agora - heartbeat_em <= limite_segundos:
        return "vivo, heartbeat dentro do limite"
    return "parado, heartbeat vencido"


def relatorio(fila_db=None, blackboard_db=None, trace_db=None, missao=None,
              heartbeat_vigia=None, agora=None, limite_heartbeat=900):
    agora = time.time() if agora is None else agora
    if not numero_valido(agora):
        raise ValueError("agora malformado, esperado numero")
    rel = {"gerado_em": agora, "vigia": estado_vigia(heartbeat_vigia, agora, limite_heartbeat)}

    if fila_db and Path(fila_db).is_file():
        fila = Fila(fila_db)
        jobs = fila.listar()
        fila.fechar()
        ativos = [j for j in jobs if j["status"] in ("pendente", "rodando")]
        entidades = Counter(j["entidade"] for j in ativos)
        rel["fila"] = {
            "por_status": dict(Counter(j["status"] for j in jobs)),
            "donos_ativos": sorted({j["dono"] for j in ativos if j["dono"]}),
            "janelas_vencidas": [
                j["entidade"] for j in ativos if j["prazo"] and j["prazo"] < agora
            ],
            "duplicidades_ativas": [e for e, n in entidades.items() if n > 1],
            "dead_letter": [j["entidade"] for j in jobs if j["status"] == "dead"],
            "loop_suspeito": [
                j["entidade"] for j in jobs if j["tentativas"] >= 3 and j["status"] != "concluido"
            ],
        }
    else:
        rel["fila"] = "nao informado, sem banco de fila"

    if blackboard_db and Path(blackboard_db).is_file() and missao:
        board = Blackboard(blackboard_db)
        resumo = board.resumo(missao)
        verificacoes = board.listar(missao, tipo="verificacao")
        board.fechar()
        rel["blackboard"] = resumo
        rel["qualidade"] = {
            "verificacoes_aprovadas": sum(
                1 for v in verificacoes if v["status"] in ("aprovado", "concluido")
            ),
            "verificacoes_reprovadas": sum(
                1 for v in verificacoes if v["status"] == "reprovado"
            ),
        }
    else:
        rel["blackboard"] = "nao informado, sem blackboard ou sem missao"
        rel["qualidade"] = "nao informado"

    if trace_db and Path(trace_db).is_file():
        trace = Trace(trace_db)
        eventos = trace.listar()
        custo = trace.custo_por_sucesso()
        trace.fechar()
        erros = Counter(e["erro"] for e in eventos if e["erro"])
        rel["custo"] = custo
        rel["erros_repetidos"] = [
            {"erro": erro, "vezes": vezes} for erro, vezes in erros.most_common() if vezes >= 2
        ]
        rel["loop_trace"] = [
            {"erro": erro, "vezes": vezes} for erro, vezes in erros.items() if vezes >= 3
        ]
    else:
        rel["custo"] = "nao informado, sem trace"
        rel["erros_repetidos"] = "nao informado"
        rel["loop_trace"] = "nao informado"
    return rel


def texto_relatorio(rel):
    linhas = ["Saude do squad", f"Vigia: {rel['vigia']}"]
    for chave in ("fila", "blackboard", "qualidade", "custo", "erros_repetidos", "loop_trace"):
        linhas.append(f"{chave}: {rel.get(chave)}")
    return "\n".join(linhas)
