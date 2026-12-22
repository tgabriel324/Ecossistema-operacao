import sys
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CASA / "app"))
import regras  # noqa: E402

CUSTO_SAUDAVEL = {"valor_mensal": 1000, "horas_humanas_mes": 4,
                  "custo_hora": 60, "custo_ferramentas_mes": 80,
                  "imposto_pct": 10}


def test_margem_por_cliente_conta_certa():
    margem = regras.margem_por_cliente(CUSTO_SAUDAVEL)
    # 1000 - 240 humano - 80 ferramenta - 100 imposto = 580, 58%.
    assert margem["margem_rs"] == 580.0
    assert margem["margem_pct"] == 58.0

    resultado = regras.decidir({"tipo": "cliente.fechou",
                                "payload": CUSTO_SAUDAVEL})
    assert resultado["decisao"] == \
        "gerar_contrato_e_cobranca_para_aprovacao"
    assert resultado["acao"] == "fechar_negocio"
    assert resultado["clique_no_dinheiro"] == "Thomas"


def test_margem_negativa_e_fina_alertam_antes_de_fechar():
    prejuizo = regras.decidir({"tipo": "cliente.fechou", "payload": {
        "valor_mensal": 380, "horas_humanas_mes": 10, "custo_hora": 60,
        "custo_ferramentas_mes": 80, "imposto_pct": 10}})
    assert prejuizo["decisao"] == "alerta_prejuizo_antes_de_fechar"
    assert prejuizo["margem"]["margem_rs"] < 0
    assert prejuizo["acao"] == "fechar_negocio"
    assert prejuizo["wake"] is True

    fina = regras.decidir({"tipo": "cliente.fechou", "payload": {
        "valor_mensal": 1000, "horas_humanas_mes": 10, "custo_hora": 60,
        "custo_ferramentas_mes": 80, "imposto_pct": 10}})
    assert fina["decisao"] == "alerta_margem_fina_antes_de_fechar"


def test_sem_custo_real_margem_nao_e_inventada():
    resultado = regras.decidir({"tipo": "cliente.fechou", "payload": {}})
    assert resultado["margem"] is None
    assert resultado["acao"] == "fechar_negocio"


def test_regua_de_cobranca_por_dias_de_atraso():
    casos = [(0, "preparar_lembrete_leve_do_vencimento", False),
             (2, "preparar_lembrete_de_cobranca", False),
             (5, "preparar_cobranca_firme_e_avisar_dono", True),
             (10, "inadimplencia_risco_preparar_ligacao_do_dono", True),
             (20, "inadimplencia_grave_propor_suspensao_ao_thomas", True)]
    for dias, decisao, wake in casos:
        resultado = regras.decidir({"tipo": "pagamento.venceu",
                                    "payload": {"dias_atraso": dias}})
        assert resultado["decisao"] == decisao, dias
        assert resultado["wake"] is wake, dias
    grave = regras.decidir({"tipo": "pagamento.venceu",
                            "payload": {"dias_atraso": 20}})
    assert grave["acao"] == "fechar_negocio"


def test_falha_fechada_evento_desconhecido_e_dado_invalido():
    desconhecido = regras.decidir({"tipo": "lead.quente", "payload": {}})
    assert desconhecido["decisao"] == \
        "sem_regra_bloquear_e_acordar_dono"
    assert desconhecido["wake"] is True

    for payload in ({"dias_atraso": -1}, {"dias_atraso": "muito"},
                    {"valor_mensal": 0}):
        resultado = regras.decidir({"tipo": "pagamento.venceu",
                                    "payload": payload})
        assert resultado["decisao"] == \
            "dado_invalido_bloquear_e_acordar_dono"
        assert resultado["emite"] == []


# Escala, enxurrada de clientes. Prova pequena e honesta: lote de
# 500 decisoes de exemplo nao e prova de carga para milhares.
# Retry, dead letter, limite de lote, backup e rollback sao travas
# do nucleo e do runtime, dono coordenador, ainda nao provadas aqui.

def test_escala_dedup_idempotencia_no_nucleo():
    import tempfile
    sys.path.insert(0, str(CASA.parent.parent / "nucleo"))
    from nucleo import Nucleo
    with tempfile.TemporaryDirectory() as tmp:
        nucleo = Nucleo(Path(tmp) / "nucleo.db")
        primeiro = nucleo.publicar("exemplo.escala", "frente-c",
                                   "destino-exemplo",
                                   evento_id="exemplo-dedup-1")
        repetido = nucleo.publicar("exemplo.escala", "frente-c",
                                   "destino-exemplo",
                                   evento_id="exemplo-dedup-1")
        assert primeiro["novo"] is True
        assert repetido["novo"] is False
        assert len(nucleo.pendentes("destino-exemplo")) == 1


def test_escala_lote_exemplo_e_wake_so_no_fogo():
    calmo = regras.decidir({"tipo": "pagamento.venceu",
                            "payload": {"dias_atraso": 0}})
    fogo = regras.decidir({"tipo": "pagamento.venceu",
                           "payload": {"dias_atraso": 20}})
    assert calmo["wake"] is False
    assert fogo["wake"] is True
    decisoes = [regras.decidir({"tipo": "pagamento.venceu",
                                "payload": {"dias_atraso": 0}})
                for _ in range(500)]
    assert all(d["decisao"] for d in decisoes)
    assert sum(1 for d in decisoes if d["wake"]) == 0
