import copy
import sys
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CASA / "app"))
import regras  # noqa: E402

SPEC_BOA = {
    "id": "gestor-exemplo", "nome": "Gestor exemplo",
    "missao": "Cuidar de uma frente nomeada da operacao de assinatura",
    "dono": "frente-a", "construtor": "frente-a", "auditor": "frente-c",
    "metrica": "entregas aprovadas de primeira",
    "limite": {"teto_voltas": 3, "gasto_maximo": 0, "wake": "so_fogo"},
    "consome": ["cliente.fechou"], "emite": ["entrega.para_auditar"],
    "falha_fechada": True, "pecas_existentes": ["~/workspace/exemplo/"],
    "acao_front": "Ver frente", "teste_previsto": "test_dominio.py",
    "agentes_existentes": ["arquiteto", "auditor-guardiao"],
}


def _evento(tipo, payload):
    return {"id": "t", "tipo": tipo, "cliente_id": "exemplo",
            "payload": payload}


def test_especificacao_boa_gera_casa():
    r = regras.decidir(_evento("agente.solicitado",
                               {"especificacao": SPEC_BOA}))
    assert r["decisao"] == "gerar_casa_do_esqueleto"
    assert r["emite"] == ["agente.criado"] and r["pontos"] == 100


def test_sem_dono_limite_metrica_reprova_sem_criar():
    spec = dict(SPEC_BOA, dono="", metrica="")
    del spec["limite"]
    r = regras.decidir(_evento("agente.solicitado",
                               {"especificacao": spec}))
    assert r["decisao"] == "reprovar_especificacao_sem_criar_agente"
    assert r["emite"] == [] and r["wake"] is True
    assert "sem_dono_unico" in r["faltas_graves"]
    assert "sem_limite" in r["faltas_graves"]
    assert "sem_metrica" in r["faltas_graves"]


def test_teto_acima_de_3_e_auditor_igual_reprovam():
    spec = copy.deepcopy(SPEC_BOA)
    spec["limite"]["teto_voltas"] = 9
    spec["auditor"] = spec["construtor"]
    r = regras.decidir(_evento("agente.solicitado",
                               {"especificacao": spec}))
    assert "teto_voltas_ausente_ou_acima_de_3" in r["faltas_graves"]
    assert "auditor_igual_ao_construtor" in r["faltas_graves"]


def test_payload_vazio_nao_cria_agente():
    r = regras.decidir(_evento("agente.solicitado", {}))
    assert r["emite"] == [] and r["wake"] is True


def test_erro_repetido_promove_so_com_prova_e_auditor_diferente():
    bom = {"ocorrencias": 5, "erro": "arquivo vazando",
           "padrao": r"\.png\b", "caso_ruim": "foto.png na tela",
           "caso_bom": "foto do cliente na tela",
           "construtor": "frente-a", "auditor": "frente-c"}
    r = regras.decidir(_evento("erro.repetido", bom))
    assert r["decisao"] == "transformar_erro_em_script_barato"
    assert r["wake"] is False
    r2 = regras.decidir(_evento("erro.repetido",
                                dict(bom, auditor="frente-a")))
    assert r2["decisao"] == "reprovar_promocao_de_script"
    r3 = regras.decidir(_evento("erro.repetido",
                                dict(bom, ocorrencias=1)))
    assert r3["decisao"] == "registrar_e_aguardar_repeticao_provada"
    assert r3["wake"] is False


def test_falha_fechada_desconhecido_malformado_e_acao_sensivel():
    r = regras.decidir(_evento("desconhecido.total", {}))
    assert r["decisao"] == "sem_regra_bloquear_e_acordar_dono"
    assert regras.decidir("nao e objeto")["wake"] is True
    assert regras.decidir(_evento("agente.solicitado", "texto"))["emite"] == []
    r = regras.decidir(_evento("agente.solicitado",
                               {"acao_solicitada": "gastar"}))
    assert r["acao"] == "gastar" and r["emite"] == [] and r["wake"]


def test_escala_decisao_idempotente_e_sem_estado():
    # Mesma entrada, mesma saida, mil vezes: dedup do nucleo pode
    # descartar repetido sem a regra mudar de ideia no caminho.
    evento = _evento("agente.solicitado", {"especificacao": SPEC_BOA})
    primeira = regras.decidir(copy.deepcopy(evento))
    for _ in range(1000):
        assert regras.decidir(copy.deepcopy(evento)) == primeira
    assert regras.DESTINOS["agente.criado"] == "operacao-fila"
    assert all(regras.DESTINOS[t] for t in primeira["emite"])
