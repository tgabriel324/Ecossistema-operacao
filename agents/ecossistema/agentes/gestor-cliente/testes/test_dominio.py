"""Testes de dominio do Gestor de cliente, regra boa, caso ruim,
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


def test_lead_qualificado_rascunho_personalizado_sem_enviar():
    r = regras.decidir(ev("lead.qualificado", nome="Maria",
                          empresa="Casa Modesto",
                          sinal="perfil sem site vinculado",
                          consentimento=True, hora_atual=10))
    assert r["decisao"] == "preparar_primeira_resposta_rascunho"
    assert r["emite"] == ["lead.quente"]
    assert "Maria" in r["rascunho"] and "Casa Modesto" in r["rascunho"]
    assert r["enviar"] is False
    assert r["exige_aprovacao_para_enviar"] is True
    assert "acao" not in r


def test_preco_e_caro_viram_audio_thomas_call_10min():
    for texto in ("Quanto custa?", "Achei muito caro"):
        r = regras.decidir(ev("cliente.respondeu", texto=texto,
                              nome="Joao", empresa="Oficina X"))
        assert r["decisao"] == "quente_de_preco_audio_thomas_call_10min"
        assert r["sinal"] in ("preco", "caro")
        assert r["wake"] is True and r["enviar"] is False


def test_vou_pensar_followup_leve_sem_wake():
    r = regras.decidir(ev("cliente.respondeu",
                          texto="Vou pensar e te falo",
                          nome="Ana", hora_atual=14))
    assert r["sinal"] == "vou_pensar"
    assert r["decisao"] == "followup_leve_com_respiro_sem_cobranca"
    assert r["wake"] is False


def test_aceite_nao_fecha_sozinho():
    r = regras.decidir(ev("cliente.respondeu",
                          texto="Fechou, manda a proposta"))
    assert r["decisao"] == "preparar_fechamento_para_thomas"
    assert "cliente.fechou" not in r["emite"]
    assert r["exige_aprovacao_thomas"] is True


def test_desconto_so_com_thomas():
    r = regras.decidir(ev("cliente.respondeu",
                          texto="Faz um desconto pra mim?"))
    assert r["decisao"] == "desconto_so_com_thomas"
    assert r["enviar"] is False


def test_humano_responde_verdade_gestor_digital():
    r = regras.decidir(ev("cliente.respondeu",
                          texto="Voce e robo ou e humano?"))
    assert r["decisao"] == "responder_verdade_gestor_digital"
    assert "gestor digital" in r["rascunho"]


def test_sem_interesse_encerra_e_respeita():
    r = regras.decidir(ev("cliente.respondeu",
                          texto="Nao quero, para de mandar"))
    assert r["decisao"] == "encerrar_respeitando_sem_interesse"
    assert r["wake"] is False and r["emite"] == []


def test_sem_consentimento_nao_aborda():
    r = regras.decidir(ev("lead.qualificado", nome="X",
                          consentimento=False))
    assert r["decisao"] == "nao_abordar_sem_consentimento"
    assert "rascunho" not in r


def test_janela_fechada_vira_ligacao_e_noite_agenda():
    r = regras.decidir(ev("cliente.respondeu", texto="Quanto custa?",
                          horas_desde_ultima_mensagem=30))
    assert r["decisao"] == "janela_fechada_lista_de_ligacao_thomas"
    noite = regras.decidir(ev("lead.qualificado", nome="Maria",
                              empresa="Loja", consentimento=True,
                              hora_atual=22))
    assert noite["decisao"] == "rascunho_pronto_agendar_proximo_dia_util"


def test_objecao_repetida_emite_para_funil():
    r = regras.decidir(ev("cliente.respondeu",
                          texto="Ja tenho quem faz isso",
                          repeticoes_objecao=3))
    assert r["sinal"] == "objecao"
    assert r["emite"] == ["objecao.repetida"]


def test_falha_fechada_desconhecido_malformado_e_sem_texto():
    for evento in (ev("desconhecido.total"),
                   {"tipo": "cliente.respondeu", "payload": []},
                   None, 42):
        r = regras.decidir(evento)
        assert r["decisao"] == "sem_regra_bloquear_e_acordar_dono"
        assert r["enviar"] is False and r["wake"] is True
    r = regras.decidir(ev("cliente.respondeu", texto=""))
    assert r["decisao"] == "sem_texto_pedir_contexto_sem_inventar"


def test_rascunho_sem_travessao_gigante():
    textos = ["Quanto custa?", "Vou pensar", "Como funciona?",
              "Ja tenho agencia", "Fechou"]
    for texto in textos:
        r = regras.decidir(ev("cliente.respondeu", texto=texto,
                              nome="Maria", empresa="Loja"))
        assert "\u2014" not in r.get("rascunho", "")


def test_escala_decisao_idempotente_sem_efeito_e_barata_em_lote():
    evento = ev("cliente.respondeu", texto="Quanto custa?",
                nome="Maria", empresa="Loja")
    original = copy.deepcopy(evento)
    primeira = regras.decidir(evento)
    for _ in range(50):
        assert regras.decidir(evento) == primeira
    assert evento == original
    sinais = ["Quanto custa?", "Vou pensar", "Nao quero",
              "Como funciona?", "Fechou, manda a proposta"]
    lote = [ev("cliente.respondeu", texto=sinais[i % len(sinais)],
               nome="Exemplo", empresa="Empresa Exemplo")
            for i in range(2000)]
    lote[999] = {"tipo": "cliente.respondeu", "payload": "quebrado"}
    inicio = time.time()
    decisoes = [regras.decidir(e) for e in lote]
    assert time.time() - inicio < 5
    assert len(decisoes) == 2000
    assert decisoes[999]["decisao"] == \
        "sem_regra_bloquear_e_acordar_dono"
    assert decisoes[1000]["decisao"] != \
        "sem_regra_bloquear_e_acordar_dono"
    # Nenhuma decisao do lote autoriza envio sozinha.
    assert all(d["enviar"] is False for d in decisoes)
