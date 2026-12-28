"""Testes do servidor do nucleo, pela porta HTTP de verdade."""
import http.client
import json
import sys
import tempfile
import threading
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import servidor  # noqa: E402

CHAVE = "chave-somente-de-teste-0123456789abcdef"


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        pronto = threading.Event()

        def rodar():
            # SQLite pertence a thread que abriu: servico nasce aqui.
            cls.servico = servidor.Servico(cls.tmp.name)
            cls.http = servidor.criar_servidor(cls.servico, CHAVE)
            pronto.set()
            cls.http.serve_forever()
            cls.servico.nucleo.fechar()

        cls.fio = threading.Thread(target=rodar, daemon=True)
        cls.fio.start()
        if not pronto.wait(20):
            raise RuntimeError("servidor nao subiu")

    @classmethod
    def tearDownClass(cls):
        cls.http.shutdown()
        cls.fio.join(5)
        cls.http.server_close()
        cls.tmp.cleanup()

    def pede(self, metodo, caminho, corpo=None, chave=CHAVE):
        con = http.client.HTTPConnection("127.0.0.1", self.http.server_port,
                                         timeout=20)
        con.request(metodo, caminho,
                    json.dumps(corpo) if corpo is not None else None,
                    {"x-nyroh-chave": chave})
        r = con.getresponse()
        saida = r.status, json.loads(r.read())
        con.close()
        return saida

    def evento(self, ident, tipo, payload, cliente="cli"):
        status, r = self.pede("POST", "/eventos", {"eventos": [
            {"id": ident, "tipo": tipo, "cliente_id": cliente,
             "payload": payload}]})
        self.assertEqual(status, 200, r)
        return r

    def test_sem_chave_nao_entra(self):
        self.assertEqual(self.pede("GET", "/saude", chave="")[0], 401)
        self.assertEqual(self.pede("GET", "/fonte", chave="outra")[0], 401)

    def test_preco_sai_da_fonte(self):
        _, f = self.pede("GET", "/fonte")
        self.assertEqual(f["mensal_centavos"], 100000)
        self.assertEqual(f["unico_centavos"], 38000)
        self.assertEqual(f["sla_minutos"], 5)

    def test_treze_casas(self):
        self.assertEqual(len(self.pede("GET", "/saude")[1]["agentes"]), 13)

    def test_fechamento_acorda_financeiro_e_onboarding(self):
        r = self.evento("f1", "cliente.fechou", {"valor_mensal": 1000})
        self.assertEqual({d["agente"] for d in r["decisoes"]},
                         {"financeiro-cobranca", "gestor-onboarding"})
        self.assertEqual(len(r["pedidos"]), 1)
        self.assertEqual(r["pedidos"][0]["valor_centavos"], 100000)

    def test_evento_repetido_nao_decide_de_novo(self):
        a = self.evento("r1", "cliente.respondeu", {"texto": "quanto custa?"})
        b = self.evento("r1", "cliente.respondeu", {"texto": "quanto custa?"})
        self.assertEqual(len(a["decisoes"]), len(b["decisoes"]))

    def test_sim_do_thomas_vale_uma_vez_e_so_para_aquele_pedido(self):
        r = self.evento("s1", "cliente.fechou", {"valor_mensal": 1000}, "s")
        ident = r["pedidos"][0]["id"]
        corpo = {"aprovacao_id": ident, "aprovado": True}
        self.assertEqual(self.pede("POST", "/aprovacoes/decidir",
                                   {**corpo, "papel": "kael"})[0], 403)
        status, d = self.pede("POST", "/aprovacoes/decidir",
                              {**corpo, "papel": "thomas"})
        self.assertEqual(status, 200)
        self.assertEqual([x["decisao"] for x in d["decisoes"]],
                         ["gerar_contrato_e_cobranca_para_aprovacao"])
        # repetir o mesmo sim devolve o mesmo resultado, sem executar outra vez
        _, d2 = self.pede("POST", "/aprovacoes/decidir",
                          {**corpo, "papel": "thomas"})
        self.assertEqual(len(d2["decisoes"]), 1)
        # mudar de ideia depois nao vale
        self.assertEqual(self.pede("POST", "/aprovacoes/decidir", {
            "aprovacao_id": ident, "aprovado": False,
            "papel": "thomas"})[0], 409)

    def test_ninguem_injeta_aprovacao_no_evento(self):
        status, _ = self.pede("POST", "/eventos", {"eventos": [{
            "id": "x", "tipo": "cliente.fechou",
            "payload": {"aprovacao_id": "falsa"}}]})
        self.assertEqual(status, 400)

    def test_gasto_sem_valor_nem_vira_pedido(self):
        nucleo_ev = {"id": "g", "tipo": "criativo.aprovado", "payload": {}}
        import nucleo as mod
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            n = mod.Nucleo(Path(t) / "n.db")
            r = n.exigir_aprovacao({"acao": "gastar", "decisao": "x"},
                                   "gestor-trafego", nucleo_ev)
            self.assertEqual(r["decisao"], "gasto_sem_valor_bloqueado")
            n.fechar()

    def test_cadeia_segue_com_os_dados_do_evento(self):
        r = self.evento("c1", "lead.qualificado", {
            "nome": "Ana", "empresa": "Exemplo", "nicho": "pelicula",
            "oferta": "mensal", "origem": "google"})
        dados = [d for d in r["decisoes"] if d["agente"] == "dados-aprendizado"]
        self.assertEqual(dados[0]["decisao"],
                         "registrar_origem_e_qualidade_do_lead")

    def test_evento_desconhecido_recusa(self):
        self.assertEqual(self.pede("POST", "/eventos", {"eventos": [
            {"id": "z", "tipo": "inventado.agora"}]})[0], 400)

    def test_classifica_e_ve_pedido_de_parada(self):
        agora = datetime.now(timezone.utc).isoformat()
        s, r = self.pede("POST", "/whatsapp/classificar", {
            "texto": "nao quero mais receber mensagem, me tira da lista",
            "ultima_mensagem_em": agora})
        self.assertEqual(s, 200, r)
        self.assertTrue(r["opt_out"])

    def test_cerebro_respeita_camadas_e_protege_preco(self):
        s, r = self.pede("POST", "/cerebro/resolver", {
            "nicho_id": "pelicula", "cliente_id": "cli",
            "mae": {"tom": "direto"}, "cliente": {"oferta_centavos": 1}})
        self.assertEqual(s, 200, r)
        self.assertEqual(r["valores"]["tom"]["camada"], "mae")
        self.assertEqual(r["valores"]["oferta_centavos"]["valor"], 100000)
        self.assertTrue(r["conflitos"], "preco no cliente precisa acusar")

    def test_backup_abre_e_confere(self):
        import sqlite3
        s, r = self.pede("POST", "/backup", {})
        self.assertEqual(s, 200, r)
        copias = list((Path(self.tmp.name) / "backups").glob("*.db"))
        con = sqlite3.connect(copias[0])
        self.assertEqual(con.execute("PRAGMA integrity_check").fetchone()[0],
                         "ok")
        con.close()


if __name__ == "__main__":
    unittest.main()
