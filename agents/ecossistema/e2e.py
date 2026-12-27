#!/usr/bin/env python3
"""Prova local ponta a ponta do ecossistema, dados marcados exemplo.

Aqui so entram os fatos que o app publica. Quem acorda quem sai da rota
unica: nenhum passo entre casas e feito a mao. Nada real e gasto,
enviado, apagado ou fechado.
"""
import json
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ.parents[1] / "services" / "nucleo"))
from servidor import Servico  # noqa: E402

CLIENTE = "cliente-exemplo"
ATIVOS = ("dominio", "google", "bm_meta", "pagina_instagram", "whatsapp",
          "conta_anuncio", "pixel_tag")


def rodar():
    with tempfile.TemporaryDirectory(prefix="nyroh-e2e-",
                                     ignore_cleanup_errors=True) as tmp:
        servico = Servico(tmp)
        try:
            return _historia(servico)
        finally:
            servico.nucleo.fechar()


def _historia(servico):
    trilha = []

    def fato(tipo, payload):
        r = servico.eventos({"eventos": [{
            "id": f"e2e-{len(trilha)}", "tipo": tipo, "cliente_id": CLIENTE,
            "payload": {**payload, "exemplo": True}}]})
        trilha.append({"fato": tipo, "casas": [
            [d["agente"], d["tipo"], d["decisao"]] for d in r["decisoes"]]})
        return r

    def casas(r):
        return {d["agente"] for d in r["decisoes"]}

    def sim(r):
        return servico.decidir_aprovacao({
            "aprovacao_id": r["pedidos"][0]["id"], "aprovado": True,
            "papel": "thomas"})

    # Lead chega e a casa de dados fica sabendo sozinha.
    r = fato("lead.qualificado", {
        "nome": "Exemplo", "empresa": "Pelicula Exemplo", "nicho": "pelicula",
        "oferta": "mensal", "origem": "google"})
    assert casas(r) == {"gestor-cliente", "dados-aprendizado"}, r

    # Venda acorda financeiro e onboarding. Contrato espera o Thomas.
    r = fato("cliente.fechou", {"valor_mensal": 1000.0})
    assert casas(r) == {"financeiro-cobranca", "gestor-onboarding"}, r
    assert len(r["pedidos"]) == 1
    assert sim(r)["decisoes"][0]["decisao"].startswith("gerar_contrato")

    # Todos os acessos conferidos: producao e trafego comecam sozinhos.
    r = fato("acesso.atualizado", {
        "acessos": {a: {"status": "recebido", "evidencia": True,
                        "metodo": "parceiro_oficial", "dono": "cliente"}
                    for a in ATIVOS}})
    assert casas(r) == {"gestor-onboarding", "producao-premium",
                        "gestor-trafego"}, r
    assert not r["pedidos"], "acesso novo nao pede contrato outra vez"

    # Gasto para no Thomas, com o valor exato.
    r = fato("criativo.aprovado", {
        "tracking_ok": True, "evento_otimizacao": "contato_qualificado",
        "teto_teste": 300, "custo_maximo_contato_qualificado": 50})
    assert r["pedidos"][0]["valor_centavos"] == 30000, r

    assert "suporte-sucesso" in casas(fato("pagamento.confirmado", {}))
    assert "operacao-fila" not in casas(fato("pagamento.venceu",
                                             {"dias_atraso": 5}))
    assert casas(fato("site.publicado", {})) == {"reputacao"}
    assert {"suporte-sucesso", "dados-aprendizado"} <= casas(
        fato("cliente.insatisfeito", {"motivo": "demora"}))

    parados = servico.nucleo.parados()
    assert not parados, parados
    saida = {"exemplo": True, "trilha": trilha,
             "nucleo": servico.nucleo.status()}
    print(json.dumps(saida, ensure_ascii=False, indent=2))
    return saida


if __name__ == "__main__":
    rodar()
