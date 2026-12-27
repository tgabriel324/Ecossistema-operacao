import sys
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CASA / "app"))
import regras  # noqa: E402


def test_conta_de_cinco_estrelas_para_subir_nota():
    # Nota 4,0 em 10 avaliacoes, alvo 4,5: (40 + 5x) / (10 + x) >= 4,5
    # pede x >= 10. Com 9 a media fica 85/19 = 4,47, nao chega.
    assert regras.quantas_cinco_estrelas(4.0, 10, 4.5) == 10
    assert regras.quantas_cinco_estrelas(4.9, 40, 4.8) == 0
    assert regras.quantas_cinco_estrelas(4.9, 40, 5.0) is None

    resultado = regras.decidir({
        "tipo": "site.publicado",
        "payload": {"nota_atual": 4.0, "total_avaliacoes": 10,
                    "nota_alvo": 4.5}})
    assert resultado["plano"]["faltam_avaliacoes_5_estrelas"] == 10
    assert resultado["emite"] == []
    assert "sem filtro" in resultado["plano"]["pedido"]


def test_avaliacao_boa_vira_prova_e_ruim_acorda_dono():
    boa = regras.decidir({"tipo": "avaliacao.nova",
                          "payload": {"estrelas": 5}})
    assert boa["emite"] == ["prova.nova"]
    assert boa["wake"] is False

    ruim = regras.decidir({"tipo": "avaliacao.nova",
                           "payload": {"estrelas": 2}})
    assert ruim["decisao"] == "responder_avaliacao_baixa_com_cuidado"
    assert ruim["emite"] == ["reputacao.alerta"]
    assert ruim["wake"] is True


def test_review_gating_e_avaliacao_falsa_sao_bloqueados():
    for pratica in ("review_gating", "filtrar_insatisfeitos",
                    "segurar_nota_menor_que_4", "incentivo_por_nota",
                    "avaliacao_comprada", "avaliacao_falsa"):
        resultado = regras.decidir({
            "tipo": "site.publicado", "payload": {pratica: True}})
        assert resultado["decisao"] == \
            "bloquear_pratica_proibida_de_reputacao", pratica
        assert resultado["wake"] is True
        assert "prova.nova" not in resultado["emite"]


def test_falha_fechada_evento_desconhecido_e_dado_invalido():
    desconhecido = regras.decidir({"tipo": "lead.quente", "payload": {}})
    assert desconhecido["decisao"] == \
        "sem_regra_bloquear_e_acordar_dono"
    assert desconhecido["wake"] is True

    for payload in ({"estrelas": 7}, {"estrelas": 0},
                    {"estrelas": "cinco"}):
        resultado = regras.decidir({"tipo": "avaliacao.nova",
                                    "payload": payload})
        assert resultado["decisao"] == \
            "dado_invalido_bloquear_e_acordar_dono"
        assert resultado["emite"] == []

    nota_ruim = regras.decidir({
        "tipo": "site.publicado",
        "payload": {"nota_atual": 9, "total_avaliacoes": 3}})
    assert nota_ruim["decisao"] == "dado_invalido_bloquear_e_acordar_dono"


# Escala, enxurrada de clientes. Prova pequena e honesta: lote de
# 500 decisoes de exemplo nao e prova de carga para milhares.
# Retry, dead letter, limite de lote, backup e rollback sao travas
# do nucleo e do runtime, dono coordenador, ainda nao provadas aqui.

def test_venda_prepara_pedido_igual_e_respeita_quem_parou():
    r = regras.decidir({"tipo": "venda.registrada", "payload": {}})
    assert r["decisao"] == "preparar_pedido_de_avaliacao_apos_entrega"
    assert "sem filtro" in r["plano"]["pedido"]
    parou = regras.decidir({"tipo": "venda.registrada",
                            "payload": {"opt_out": True}})
    assert parou["decisao"].startswith("nao_pedir_avaliacao")
    barrado = regras.decidir({"tipo": "venda.registrada",
                              "payload": {"incentivo_por_nota": True}})
    assert barrado["wake"] is True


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
    calmo = regras.decidir({"tipo": "avaliacao.nova",
                            "payload": {"estrelas": 5}})
    fogo = regras.decidir({"tipo": "avaliacao.nova",
                           "payload": {"estrelas": 1}})
    assert calmo["wake"] is False
    assert fogo["wake"] is True
    decisoes = [regras.decidir({"tipo": "avaliacao.nova",
                                "payload": {"estrelas": 5}})
                for _ in range(500)]
    assert all(d["decisao"] for d in decisoes)
    assert sum(1 for d in decisoes if d["wake"]) == 0
