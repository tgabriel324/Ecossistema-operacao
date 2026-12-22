import sys
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CASA / "app"))
import regras  # noqa: E402


def test_cliente_saudavel_checkin_e_renovacao_pronta():
    saudavel = regras.decidir({"tipo": "pagamento.confirmado",
                               "payload": {"nota_satisfacao": 9}})
    assert saudavel["decisao"] == "agendar_checkin_de_resultado"
    assert saudavel["faixa"] == "baixo"
    assert saudavel["wake"] is False

    renovacao = regras.decidir({"tipo": "pagamento.confirmado",
                                "payload": {"nota_satisfacao": 10,
                                            "renovacao_em_dias": 10}})
    assert renovacao["decisao"] == "renovacao_pronta_para_o_dono"
    assert renovacao["emite"] == ["renovacao.pronta"]


def test_score_sobe_com_sinais_e_recuperacao_tem_dono_e_prazo():
    critico = regras.decidir({"tipo": "cliente.insatisfeito", "payload": {
        "pediu_cancelamento": True, "nota_satisfacao": 3,
        "reclamacoes": 2, "pagamento_atrasado_dias": 9}})
    assert critico["score_risco"] == 100
    assert critico["faixa"] == "critico"
    assert critico["dono"] == "thomas"
    assert critico["prazo_horas"] == 24
    assert critico["emite"] == ["risco.cancelamento"]
    assert critico["wake"] is True

    medio = regras.decidir({"tipo": "cliente.insatisfeito",
                            "payload": {"dias_sem_resposta": 3}})
    assert medio["faixa"] == "medio"
    assert medio["dono"] == "suporte-sucesso"
    assert medio["prazo_horas"] == 168
    assert medio["wake"] is False


def test_insatisfacao_declarada_nunca_e_risco_baixo():
    resultado = regras.decidir({"tipo": "cliente.insatisfeito",
                                "payload": {}})
    assert resultado["score_risco"] == 25
    assert resultado["decisao"] == "abrir_recuperacao_com_dono_e_prazo"


def test_falha_fechada_evento_desconhecido_e_dado_invalido():
    desconhecido = regras.decidir({"tipo": "lead.quente", "payload": {}})
    assert desconhecido["decisao"] == \
        "sem_regra_bloquear_e_acordar_dono"
    assert desconhecido["wake"] is True

    for payload in ({"nota_satisfacao": 11},
                    {"pagamento_atrasado_dias": -2},
                    {"reclamacoes": "muitas"}):
        resultado = regras.decidir({"tipo": "pagamento.confirmado",
                                    "payload": payload})
        assert resultado["decisao"] == \
            "dado_invalido_bloquear_e_acordar_dono"
        assert resultado["emite"] == []
        assert "score_risco" not in resultado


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
    calmo = regras.decidir({"tipo": "pagamento.confirmado",
                            "payload": {"nota_satisfacao": 9}})
    fogo = regras.decidir({"tipo": "cliente.insatisfeito", "payload": {
        "pediu_cancelamento": True, "nota_satisfacao": 2}})
    assert calmo["wake"] is False
    assert fogo["wake"] is True
    decisoes = [regras.decidir({"tipo": "pagamento.confirmado",
                                "payload": {"nota_satisfacao": 9}})
                for _ in range(500)]
    assert all(d["decisao"] for d in decisoes)
    assert sum(1 for d in decisoes if d["wake"]) == 0
