"""Testes de dominio de Funil e oferta, regra boa, caso ruim,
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


def ev(tipo, **payload):
    return {"id": "t1", "tipo": tipo, "cliente_id": "exemplo",
            "payload": payload}


def concorrente(nome="Concorrente Exemplo", **extra):
    base = {"nome": nome, "capa_real": True,
            "capa_url": "https://exemplo.com/capas/anuncio-real.jpg",
            "camadas": {"anuncio": "print real",
                        "pagina": "pagina real",
                        "oferta": "oferta destrinchada",
                        "prova": "prova real"}}
    base.update(extra)
    return base


def test_objecao_repetida_vira_copy_e_script():
    r = regras.decidir(ev("objecao.repetida",
                          objecao="Achei muito caro",
                          repeticoes=5, nicho="refrigeracao",
                          etapa_funil="proposta",
                          prova_disponivel=True))
    assert r["decisao"] == "atualizar_copy_e_script_da_objecao"
    assert r["emite"] == ["oferta.atualizada"]
    assert r["classe_objecao"] == "preco"
    assert r["exige_aprovacao_thomas_para_preco"] is True
    assert r["wake"] is False


def test_objecao_isolada_nao_muda_oferta():
    r = regras.decidir(ev("objecao.repetida", objecao="Muito caro",
                          repeticoes=1))
    assert r["decisao"] == "registrar_objecao_e_observar"
    assert r["emite"] == []


def test_sem_prova_declara_lacuna_sem_inventar():
    r = regras.decidir(ev("objecao.repetida",
                          objecao="Nao confio, ja paguei e nao veio",
                          repeticoes=4, prova_disponivel=False))
    assert r["classe_objecao"] == "confianca"
    assert "prova_real_para_esta_objecao" in r["lacunas"]
    assert "nao inventar" in r["prova"]


def test_benchmarking_completo_com_capa_real_aprova_criativo():
    r = regras.decidir(ev("mercado.sinal", nicho="pelicula",
                          concorrentes=[concorrente()],
                          angulo="prova local com numero na mesa"))
    assert r["decisao"] == "montar_benchmarking_em_camadas"
    assert r["emite"] == ["criativo.aprovado"]
    assert r["camadas"] == ["anuncio", "pagina", "oferta", "prova"]


def test_sem_capa_real_ou_camada_nao_aprova():
    sem_capa = regras.decidir(ev(
        "mercado.sinal", angulo="x",
        concorrentes=[concorrente(capa_real=False)]))
    assert sem_capa["decisao"] == \
        "benchmarking_incompleto_sem_capa_ou_camada"
    assert sem_capa["emite"] == []
    arquivo_vazando = regras.decidir(ev(
        "mercado.sinal", angulo="x",
        concorrentes=[concorrente(capa_url="capa.png")]))
    assert arquivo_vazando["emite"] == []
    sem_camada = concorrente()
    sem_camada["camadas"] = {"anuncio": "print"}
    r = regras.decidir(ev("mercado.sinal", angulo="x",
                          concorrentes=[sem_camada]))
    assert r["emite"] == []
    assert "pagina" in r["concorrentes"][0]["camadas_faltando"]


def test_benchmarking_sem_angulo_nao_copia_concorrente():
    r = regras.decidir(ev("mercado.sinal",
                          concorrentes=[concorrente()]))
    assert r["decisao"] == "benchmarking_pronto_falta_angulo"
    assert r["emite"] == []


def test_claim_garantido_reprova():
    r = regras.decidir(ev(
        "mercado.sinal", concorrentes=[concorrente()],
        angulo="x",
        copy_proposta="Primeiro lugar garantido no Google"))
    assert r["decisao"] == "reprovar_copy_com_claim_garantido"
    assert r["emite"] == [] and r["wake"] is True


def test_falha_fechada_desconhecido_malformado_e_sem_texto():
    for evento in (ev("desconhecido.total"),
                   {"tipo": "mercado.sinal", "payload": 3},
                   None, "x"):
        r = regras.decidir(evento)
        assert r["decisao"] == "sem_regra_bloquear_e_acordar_dono"
        assert r["wake"] is True and r["emite"] == []
    r = regras.decidir(ev("objecao.repetida", objecao="",
                          repeticoes=9))
    assert r["decisao"] == "objecao_sem_texto_bloquear_sem_inventar"
    r = regras.decidir(ev("mercado.sinal", concorrentes=[]))
    assert r["decisao"] == "benchmarking_sem_concorrente_nao_aprova"


def test_script_sem_travessao_gigante():
    for objecao in ("Muito caro", "Sem tempo", "Ja tenho agencia",
                    "Vou pensar"):
        r = regras.decidir(ev("objecao.repetida", objecao=objecao,
                              repeticoes=3, prova_disponivel=True))
        assert "\u2014" not in r["script_resposta"]


def test_destinos_cobrem_o_que_emite():
    assert regras.DESTINOS["criativo.aprovado"] == "gestor-trafego"
    assert regras.DESTINOS["oferta.atualizada"]


def test_escala_decisao_idempotente_sem_efeito_e_barata_em_lote():
    evento = ev("objecao.repetida", objecao="Muito caro",
                repeticoes=5, prova_disponivel=True)
    original = copy.deepcopy(evento)
    primeira = regras.decidir(evento)
    for _ in range(50):
        assert regras.decidir(evento) == primeira
    assert evento == original
    lote = [ev("objecao.repetida", objecao="Muito caro",
               repeticoes=i % 7, prova_disponivel=True)
            for i in range(2000)]
    lote[999] = {"tipo": "objecao.repetida", "payload": "quebrado"}
    inicio = time.time()
    decisoes = [regras.decidir(e) for e in lote]
    assert time.time() - inicio < 5
    assert len(decisoes) == 2000
    assert decisoes[999]["decisao"] == \
        "sem_regra_bloquear_e_acordar_dono"
    assert decisoes[1000]["decisao"] != \
        "sem_regra_bloquear_e_acordar_dono"
    # Wake so no fogo: objecao comum nao acorda ninguem.
    assert all(d["wake"] is False for d in decisoes
               if d["decisao"] != "sem_regra_bloquear_e_acordar_dono")
