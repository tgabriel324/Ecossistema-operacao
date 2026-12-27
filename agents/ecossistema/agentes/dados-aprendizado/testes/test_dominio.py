import sys
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CASA / "app"))
import regras  # noqa: E402


def _evento(tipo, payload):
    return {"id": "t", "tipo": tipo, "payload": payload}


def test_lead_completo_registra_chave_sem_concluir():
    r = regras.decidir(_evento("lead.quente", {
        "nicho": "pelicula", "cidade": "Belo Horizonte",
        "oferta": "assinatura-1000", "origem": "google",
        "objecao": "preco"}))
    assert r["decisao"] == "registrar_origem_e_qualidade_do_lead"
    assert r["chave_correlacao"]["nicho"] == "pelicula"
    assert r["qualidade"] == "nao_informada" and r["wake"] is False


def test_lead_incompleto_nao_correlaciona():
    r = regras.decidir(_evento("lead.quente", {"nicho": "pelicula"}))
    assert r["decisao"] == "registrar_lead_incompleto_sem_correlacionar"
    assert set(r["faltas"]) == {"oferta", "origem"}


def test_prova_com_amostra_promove_com_taxa_e_intervalo():
    r = regras.decidir(_evento("prova.nova", {
        "fonte": "crm exemplo marcado", "nicho": "refrigeracao",
        "oferta": "assinatura-1000", "amostra": 100, "fechamentos": 12}))
    assert r["decisao"] == "promover_prova_para_biblioteca"
    assert r["taxa_fechamento"] == 0.12 and r["amostra"] == 100
    baixo, alto = r["intervalo_95"]
    assert baixo < 0.12 < alto


def test_amostra_pequena_e_sem_fonte_nao_promovem():
    r = regras.decidir(_evento("prova.nova", {
        "fonte": "crm", "amostra": 3, "fechamentos": 3}))
    assert r["decisao"] == "guardar_como_sinal_fraco_sem_promover"
    assert r["emite"] == [] and r["faltam_para_minimo"] == 27
    r = regras.decidir(_evento("prova.nova", {
        "amostra": 100, "fechamentos": 50}))
    assert r["decisao"] == "reprovar_prova_sem_fonte" and r["wake"]


def test_risco_correlaciona_so_celula_com_amostra():
    celulas = [
        {"nicho": "pelicula", "oferta": "assinatura-1000",
         "objecao": "preco", "total": 100, "eventos": 40},
        {"nicho": "refrigeracao", "oferta": "assinatura-1000",
         "objecao": "preco", "total": 100, "eventos": 10},
        {"nicho": "pelicula", "oferta": "downsell-380",
         "objecao": "tempo", "total": 5, "eventos": 5},
    ]
    r = regras.decidir(_evento("risco.cancelamento",
                               {"celulas": celulas}))
    assert r["emite"] == ["mercado.sinal"]
    assert r["celula_critica"]["nicho"] == "pelicula"
    pequena = [c for c in r["analise"]["celulas"]
               if c["amostra"] == 5][0]
    assert pequena["taxa"] is None
    assert pequena["amostra_suficiente"] is False


def test_risco_sem_separacao_nao_inventa_sinal():
    celulas = [
        {"nicho": "a", "oferta": "o", "objecao": "x",
         "total": 100, "eventos": 10},
        {"nicho": "b", "oferta": "o", "objecao": "x",
         "total": 100, "eventos": 11},
    ]
    r = regras.decidir(_evento("risco.cancelamento",
                               {"celulas": celulas}))
    assert r["emite"] == []
    assert r["decisao"] == "registrar_risco_sem_sinal_confiavel_ainda"


def test_venda_e_perda_registram_motivo_sem_concluir():
    for tipo, nome in (("venda.registrada", "venda"),
                       ("perda.registrada", "perda")):
        r = regras.decidir(_evento(tipo, {"motivo": "Preco"}))
        assert r["decisao"] == f"registrar_motivo_da_{nome}"
        assert r["amostra"] == 1 and r["emite"] == []
        vazio = regras.decidir(_evento(tipo, {}))
        assert vazio["decisao"] == f"registrar_{nome}_sem_motivo_e_cobrar"


def test_falha_fechada_numero_impossivel_e_acao_sensivel():
    r = regras.decidir(_evento("prova.nova", {
        "fonte": "crm", "amostra": 10, "fechamentos": 11}))
    assert r["decisao"] == "bloquear_e_acordar_dono" and r["emite"] == []
    r = regras.decidir({"tipo": "x.y", "payload": {}})
    assert r["decisao"] == "sem_regra_bloquear_e_acordar_dono"
    assert regras.decidir([])["wake"] is True
    r = regras.decidir(_evento("lead.quente",
                               {"acao_solicitada": "fechar_negocio"}))
    assert r["acao"] == "fechar_negocio" and r["emite"] == []


def test_escala_registros_grandes_agregam_sem_inventar():
    # 60 mil registros exemplo marcado agregados por celula,
    # taxa so sai da celula com amostra minima.
    registros = ([{"nicho": "pelicula", "oferta": "assinatura-1000",
                   "objecao": "preco", "cancelou": n % 2 == 0}
                  for n in range(40_000)]
                 + [{"nicho": "refrigeracao",
                     "oferta": "assinatura-1000", "objecao": "preco",
                     "cancelou": n % 10 == 0}
                    for n in range(20_000)])
    r = regras.decidir(_evento("risco.cancelamento",
                               {"registros": registros}))
    assert r["analise"]["amostra_total"] == 60_000
    assert r["celula_critica"]["taxa"] == 0.5
    assert r["emite"] == ["mercado.sinal"] and r["wake"] is False
