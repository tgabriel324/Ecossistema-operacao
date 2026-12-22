import sys
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CASA / "app"))
import regras  # noqa: E402

ENTREGA_BOA = {"secoes": 14, "fotos_reais": 18, "fonte_foto": "cliente",
               "logo_real": True, "preco_no_site": False,
               "seo_completo": True, "geo_completo": True,
               "texto": "Site da empresa, sem preco e sem travessao."}


def _evento(payload):
    return {"tipo": "cliente.onboarding_concluido", "payload": payload}


def test_abertura_sem_entrega_traz_plano_do_gate():
    resultado = regras.decidir(_evento({}))
    assert resultado["decisao"] == \
        "produzir_site_seo_social_com_identidade_real"
    assert resultado["plano_gate"]["secoes_minimas"] == 12
    assert resultado["wake"] is False


def test_gate_aprova_entrega_boa_e_manda_para_auditor():
    resultado = regras.decidir(_evento({"entrega": ENTREGA_BOA}))
    assert resultado["decisao"] == \
        "entrega_aprovada_no_gate_enviar_para_auditor"
    assert resultado["emite"] == ["entrega.para_auditar"]
    assert resultado["faltas"] == []


def test_gate_reprova_poucas_secoes_sem_foto_sem_logo_e_com_preco():
    ruim = {"secoes": 5, "fotos_reais": 0, "logo_real": False,
            "preco_no_site": True}
    resultado = regras.decidir(_evento({"entrega": ruim}))
    assert resultado["decisao"] == \
        "entrega_reprovada_no_gate_voltar_para_producao"
    assert resultado["emite"] == []
    assert resultado["wake"] is True
    assert any(f.startswith("secoes_insuficientes")
               for f in resultado["faltas"])
    assert "sem_foto_real_e_sem_zero_foto_provado" in resultado["faltas"]
    assert "sem_logo_real_do_cliente" in resultado["faltas"]
    assert "preco_no_site_do_cliente_proibido" in resultado["faltas"]


def test_gate_reprova_print_e_travessao_e_aceita_zero_foto_provado():
    com_print = dict(ENTREGA_BOA, fonte_foto="print",
                     texto="antes — depois")
    resultado = regras.decidir(_evento({"entrega": com_print}))
    assert "foto_de_fonte_proibida_print" in resultado["faltas"]
    assert "travessao_gigante_no_texto" in resultado["faltas"]

    sem_foto_provado = dict(ENTREGA_BOA, fotos_reais=0,
                            zero_foto_provado=True)
    resultado = regras.decidir(_evento({"entrega": sem_foto_provado}))
    assert resultado["faltas"] == []


def test_falha_fechada_evento_desconhecido_e_dado_invalido():
    desconhecido = regras.decidir({"tipo": "site.publicado",
                                   "payload": {}})
    assert desconhecido["decisao"] == \
        "sem_regra_bloquear_e_acordar_dono"
    assert desconhecido["wake"] is True

    invalido = regras.decidir(_evento({"entrega": "pronto confia"}))
    assert invalido["emite"] == []
    assert invalido["wake"] is True
    assert "entrega_nao_e_objeto" in invalido["faltas"]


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
    calmo = regras.decidir(_evento({"entrega": ENTREGA_BOA}))
    fogo = regras.decidir(_evento({"entrega": {"secoes": 2}}))
    assert calmo["wake"] is False
    assert fogo["wake"] is True
    decisoes = [regras.decidir(_evento({"entrega": ENTREGA_BOA}))
                for _ in range(500)]
    assert all(d["decisao"] for d in decisoes)
    assert sum(1 for d in decisoes if d["wake"]) == 0
