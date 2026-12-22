import sys
import time
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CASA / "app"))
import regras  # noqa: E402

AGORA = 1_800_000_000


def _evento(tipo, payload):
    return {"id": "t", "tipo": tipo, "payload": payload}


def _item(id_, dono, prazo, **extra):
    base = {"id": id_, "dono": dono, "prazo_em": prazo,
            "status": "aberto", "prioridade": "normal"}
    base.update(extra)
    return base


def test_agente_criado_com_dono_nao_acorda():
    r = regras.decidir(_evento("agente.criado",
                               {"agente_id": "x", "dono": "frente-a"}))
    assert r["decisao"] == "registrar_agente_na_fila_e_plantao"
    assert r["wake"] is False and r["emite"] == ["tarefa.atribuida"]


def test_agente_sem_dono_vai_ao_plantao_e_acorda():
    r = regras.decidir(_evento("agente.criado", {"agente_id": "x"}))
    assert r["dono"] == "plantao" and r["wake"] is True
    assert r["sla_horas"] == 4


def test_fila_calcula_sla_gargalo_e_fogo():
    itens = [_item(f"i{n}", "dono-unico", AGORA + 3600)
             for n in range(6)]
    itens.append(_item("vencido-cliente", "outro", AGORA - 7200,
                       cliente_esperando=True))
    itens.append(_item("feito", "outro", AGORA - 99999,
                       status="concluido"))
    r = regras.decidir(_evento("agente.criado",
                               {"dono": "frente-a", "agora": AGORA,
                                "itens": itens}))
    analise = r["analise_fila"]
    assert analise["itens_abertos"] == 7
    assert analise["vencidos"] == ["vencido-cliente"]
    assert analise["fogo"] == ["vencido-cliente"]
    assert analise["sla_cumprido_pct"] == round(100 * 6 / 7, 1)
    assert analise["gargalo"]["dono"] == "dono-unico"
    assert r["decisao"] == "fogo_na_fila_acordar_dono_e_substituto"
    assert r["wake"] is True and "fogo.alerta" in r["emite"]


def test_fila_saudavel_nao_acorda():
    itens = [_item("a", "dono-1", AGORA + 3600),
             _item("b", "dono-2", AGORA + 7200)]
    r = regras.decidir(_evento("agente.criado",
                               {"dono": "frente-a", "agora": AGORA,
                                "itens": itens}))
    assert r["wake"] is False
    assert r["analise_fila"]["sla_cumprido_pct"] == 100.0


def test_entrega_reprovada_volta_ao_construtor_com_sla_curto():
    r = regras.decidir(_evento("entrega.reprovada",
                               {"construtor": "frente-c",
                                "furos_graves": 2}))
    assert r["dono"] == "frente-c" and r["sla_horas"] == 4
    assert r["wake"] is True


def test_gasto_sem_conversao_no_teto_e_fogo_sem_pausar_sozinho():
    r = regras.decidir(_evento("gasto.sem_conversao",
                               {"valor_gasto": 500, "teto_gasto": 500,
                                "conversoes": 0}))
    assert r["emite"] == ["fogo.alerta"] and r["wake"] is True
    assert "aprovacao" in r["decisao"]
    abaixo = regras.decidir(_evento("gasto.sem_conversao",
                                    {"valor_gasto": 10,
                                     "teto_gasto": 500, "conversoes": 0}))
    assert abaixo["wake"] is False
    assert abaixo["restante_ate_teto"] == 490
    com = regras.decidir(_evento("gasto.sem_conversao",
                                 {"valor_gasto": 500, "conversoes": 5}))
    assert com["custo_por_conversao"] == 100.0 and com["wake"] is False


def test_falha_fechada_sem_numero_malformado_e_acao_sensivel():
    r = regras.decidir(_evento("gasto.sem_conversao", {}))
    assert r["decisao"] == "bloquear_e_acordar_dono" and r["emite"] == []
    r = regras.decidir(_evento("agente.criado",
                               {"dono": "a", "itens": [{"id": "x"}]}))
    assert r["decisao"] == "bloquear_e_acordar_dono"
    r = regras.decidir({"tipo": "x.y", "payload": {}})
    assert r["decisao"] == "sem_regra_bloquear_e_acordar_dono"
    r = regras.decidir(_evento("agente.criado",
                               {"acao_solicitada": "apagar"}))
    assert r["acao"] == "apagar" and r["emite"] == []


def test_escala_fila_grande_analisa_rapido_e_acha_o_fogo():
    # 50 mil itens exemplo marcado: analise em memoria linear,
    # um unico fogo no meio nao some e nao acorda a fila inteira.
    itens = [_item(f"i{n}", f"dono-{n % 50}", AGORA + 3600)
             for n in range(50_000)]
    itens[25_000] = _item("o-fogo", "dono-1", AGORA - 3600,
                          cliente_esperando=True)
    inicio = time.perf_counter()
    analise = regras.analisar_fila(itens, AGORA)
    duracao = time.perf_counter() - inicio
    assert analise["fogo"] == ["o-fogo"]
    assert analise["itens_abertos"] == 50_000
    assert duracao < 5, f"analise lenta demais: {duracao:.2f}s"
