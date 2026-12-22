"""Testes de dominio do Gestor de trafego, regra boa, caso ruim,
falha fechada e escala da decisao pura.

Escala aqui prova so a decisao: deterministica, idempotente,
sem efeito colateral e barata em lote. Fila duravel, dedup,
retry, dead letter, backup e carga de centenas de milhares sao
do nucleo e do runtime, com prova do coordenador. Sem essa
prova, ninguem chama isto de pronto para milhares.
"""
import copy
import sys
import time
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CASA / "app"))
import regras  # noqa: E402

BASE = {"tracking_ok": True, "evento_otimizacao": "contato_qualificado",
        "teto_teste": 300, "custo_maximo_contato_qualificado": 50}


def ev(tipo, **payload):
    return {"id": "t1", "tipo": tipo, "cliente_id": "exemplo",
            "payload": payload}


def test_campanha_nasce_pausada_e_gastar_exige_aprovacao():
    r = regras.decidir(ev("cliente.onboarding_concluido",
                          canal="google_search_local", **BASE))
    assert r["decisao"] == "preparar_campanha_pausada_para_aprovacao"
    assert r["acao"] == "gastar"
    assert r["exige_aprovacao_thomas"] is True


def test_sem_tracking_nao_testa_nem_gasta():
    r = regras.decidir(ev("criativo.aprovado", teto_teste=300,
                          custo_maximo_contato_qualificado=50))
    assert r["decisao"] == "bloquear_teste_sem_tracking_ou_matematica"
    assert "acao" not in r and r["emite"] == []


def test_gasto_sem_tracking_pausa_e_alerta():
    r = regras.decidir(ev("criativo.aprovado", gasto=120,
                          contatos_qualificados=0, **{
                              k: v for k, v in BASE.items()
                              if k != "tracking_ok"}))
    assert r["decisao"] == "pausar_e_corrigir_tracking"
    assert r["emite"] == ["gasto.sem_conversao"] and r["wake"] is True


def test_mata_no_teto_sem_contato_qualificado():
    r = regras.decidir(ev("criativo.aprovado", gasto=300,
                          contatos_qualificados=0, **BASE))
    assert r["decisao"] == "matar_criativo_sem_contato_qualificado"
    assert r["calculo"]["custo_por_contato_qualificado"] is None


def test_mata_custo_acima_de_um_e_meio_com_amostra():
    r = regras.decidir(ev("criativo.aprovado", gasto=400,
                          contatos_qualificados=4, **BASE))
    assert r["decisao"] == "matar_criativo_custo_acima_do_limite"
    assert r["calculo"]["custo_por_contato_qualificado"] == 100.0


def test_escala_so_com_crm_confirmando_e_aprovacao():
    sem_crm = regras.decidir(ev("criativo.aprovado", gasto=120,
                                contatos_qualificados=4, **BASE))
    assert sem_crm["decisao"] == "segurar_escala_sem_confirmacao_crm"
    com_crm = regras.decidir(ev("criativo.aprovado", gasto=120,
                                contatos_qualificados=4,
                                crm_confirmado=True, **BASE))
    assert com_crm["decisao"] == "escalar_com_aprovacao_thomas"
    assert com_crm["acao"] == "gastar"
    assert com_crm["calculo"]["custo_por_contato_qualificado"] == 30.0


def test_mantem_dentro_do_teto_sem_matar_por_ansiedade():
    r = regras.decidir(ev("criativo.aprovado", gasto=90,
                          contatos_qualificados=0, **BASE))
    assert r["decisao"] == "manter_teste_ate_o_teto"
    assert r["wake"] is False


def test_fadiga_pede_conceito_novo():
    r = regras.decidir(ev("criativo.aprovado", gasto=150,
                          contatos_qualificados=3, frequencia=4.2,
                          ctr_variacao_pct=-45, **BASE))
    assert r["decisao"] == "trocar_conceito_por_fadiga"


def test_native_recusado_para_local_pequeno():
    r = regras.decidir(ev("cliente.onboarding_concluido",
                          canal="taboola", nicho_local=True, **BASE))
    assert r["decisao"] == "recusar_native_para_servico_local_pequeno"


def test_falha_fechada_desconhecido_malformado_e_negativo():
    for evento in (ev("desconhecido.total"), {"tipo": 1},
                   {"tipo": "criativo.aprovado", "payload": "x"},
                   None, "texto"):
        r = regras.decidir(evento)
        assert r["decisao"] == "sem_regra_bloquear_e_acordar_dono"
        assert r["wake"] is True and r["emite"] == []
    r = regras.decidir(ev("criativo.aprovado", gasto=-10,
                          contatos_qualificados=1, **BASE))
    assert r["decisao"] == "dado_invalido_bloquear_e_acordar_dono"


def test_destinos_cobrem_o_que_emite():
    for tipo in ("lead.qualificado", "gasto.sem_conversao"):
        assert regras.DESTINOS[tipo]


def test_escala_decisao_idempotente_sem_efeito_e_barata_em_lote():
    evento = ev("criativo.aprovado", gasto=120,
                contatos_qualificados=4, crm_confirmado=True, **BASE)
    original = copy.deepcopy(evento)
    primeira = regras.decidir(evento)
    for _ in range(50):
        assert regras.decidir(evento) == primeira
    assert evento == original, "decidir nao pode mutar o evento"
    lote = [ev("criativo.aprovado", gasto=10 * i,
               contatos_qualificados=i % 5, crm_confirmado=True,
               **BASE) for i in range(2000)]
    lote[999] = {"tipo": "criativo.aprovado", "payload": "quebrado"}
    inicio = time.time()
    decisoes = [regras.decidir(e) for e in lote]
    assert time.time() - inicio < 5
    assert len(decisoes) == 2000
    # Item quebrado vira candidato a dead letter sem travar o lote.
    assert decisoes[999]["decisao"] == \
        "sem_regra_bloquear_e_acordar_dono"
    assert decisoes[1000]["decisao"] != \
        "sem_regra_bloquear_e_acordar_dono"
    # Wake so no fogo: manter teste nao acorda ninguem.
    calmo = regras.decidir(ev("criativo.aprovado", gasto=90,
                              contatos_qualificados=0, **BASE))
    assert calmo["wake"] is False
