import copy
import sys
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CASA / "app"))
import regras  # noqa: E402

ENTREGA_BOA = {
    "construtor": "frente-c", "auditor": "frente-a",
    "print": {"presente": True, "comparado_com_referencia": True},
    "exige_imagem": True,
    "imagens": [{"nome": "foto real", "carregou": True, "real": True}],
    "textos_visiveis": ["Site da empresa, ligue agora"],
    "exemplo_marcado": True, "preco_visivel_no_site_do_cliente": False,
    "dado_gravado_e_relido": True, "prova_no_lugar_real": True,
    "declarou_pronto": True,
    "matriz": [
        {"item": "front", "status": "sim", "evidencia": "print aberto"},
        {"item": "piloto real", "status": "decisao_externa",
         "dono": "Thomas"},
    ],
}


def _auditar(entrega):
    return regras.decidir({"id": "t", "tipo": "entrega.para_auditar",
                           "payload": {"entrega": entrega}})


def test_entrega_boa_aprova_sem_acordar():
    r = _auditar(copy.deepcopy(ENTREGA_BOA))
    assert r["decisao"] == "aprovar_entrega_com_prova"
    assert r["emite"] == ["entrega.aprovada"] and r["wake"] is False
    assert r["pontos"] == 100
    assert r["decisoes_externas_com_dono"][0]["dono"] == "Thomas"


def test_imagem_quebrada_e_arquivo_vazando_reprovam():
    entrega = copy.deepcopy(ENTREGA_BOA)
    entrega["imagens"] = [{"carregou": False, "real": True}]
    entrega["textos_visiveis"] = ["capa-final.png"]
    r = _auditar(entrega)
    assert r["emite"] == ["entrega.reprovada"] and r["wake"] is True
    assert "imagem_quebrada_ou_nao_conferida" in r["faltas_graves"]
    assert "nome_de_arquivo_vazando_na_tela" in r["faltas_graves"]


def test_parcial_como_pronto_e_sem_print_reprovam():
    entrega = copy.deepcopy(ENTREGA_BOA)
    entrega["print"] = {"presente": False}
    entrega["matriz"].append({"item": "seo", "status": "parcial",
                              "evidencia": "metade"})
    r = _auditar(entrega)
    assert "sem_print_aberto_da_entrega" in r["faltas_graves"]
    assert "parcial_ou_nao_vendido_como_pronto" in r["faltas_graves"]
    assert r["matriz"]["parcial"] == 1


def test_auditor_igual_e_externa_sem_dono_reprovam():
    entrega = copy.deepcopy(ENTREGA_BOA)
    entrega["auditor"] = entrega["construtor"]
    entrega["matriz"][1] = {"item": "piloto", "status": "decisao_externa"}
    r = _auditar(entrega)
    assert "auditor_igual_ao_construtor" in r["faltas_graves"]
    assert "decisao_externa_sem_dono" in r["faltas_graves"]


def test_payload_vazio_reprova_nunca_aprova():
    r = regras.decidir({"tipo": "entrega.para_auditar", "payload": {}})
    assert r["emite"] == ["entrega.reprovada"] and r["pontos"] < 100


def test_falha_fechada_desconhecido_malformado_e_acao_sensivel():
    r = regras.decidir({"tipo": "x.y", "payload": {}})
    assert r["decisao"] == "sem_regra_bloquear_e_acordar_dono"
    assert regras.decidir(None)["wake"] is True
    r = regras.decidir({"tipo": "entrega.para_auditar",
                        "payload": {"acao_solicitada": "enviar_externo"}})
    assert r["acao"] == "enviar_externo" and r["emite"] == []


def test_escala_lote_deterministico_wake_so_na_reprovacao():
    # Lote grande de entregas iguais decide igual e so acorda na
    # reprovacao, script barato pode filtrar sem wake em massa.
    aprovadas = [_auditar(copy.deepcopy(ENTREGA_BOA))
                 for _ in range(1000)]
    assert all(r == aprovadas[0] and r["wake"] is False
               for r in aprovadas)
    ruim = copy.deepcopy(ENTREGA_BOA)
    ruim["dado_gravado_e_relido"] = False
    assert _auditar(ruim)["wake"] is True
    assert regras.DESTINOS["entrega.reprovada"] == "operacao-fila"
