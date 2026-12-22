import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from maos_p0 import falhas, qa, saude
from maos_p0.blackboard import Blackboard
from maos_p0.comum import TRAVESSAO_GIGANTE
from maos_p0.fila import Fila
from maos_p0.trace import Trace

AGORA = 1_800_000_000.0

FRONT_BOM = """<!DOCTYPE html><html><head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="limite-visual" content="qa estrutural sem browser">
</head><body>
<main data-testid="painel" data-estado="pronto"><h1 id="titulo">Painel</h1>
<button id="acao-principal">Agir</button></main>
</body></html>"""


class TestQA(unittest.TestCase):
    def test_identidade_bom_e_ruim(self):
        bom = qa.qa_identidade(
            {"logo": {"valor": "logo azul", "fonte": "Google"}},
            ["logo"], {"logo": "logo azul"})
        self.assertTrue(bom["aprovado"])
        sem_fonte = qa.qa_identidade({"logo": {"valor": "logo azul", "fonte": ""}}, ["logo"])
        self.assertFalse(sem_fonte["aprovado"])
        divergente = qa.qa_identidade(
            {"logo": {"valor": "logo preto", "fonte": "Instagram"}},
            ["logo"], {"logo": "logo azul"})
        self.assertFalse(divergente["aprovado"])

    def test_texto_bom_e_ruins(self):
        self.assertTrue(qa.qa_texto("Segue a proposta combinada.")["aprovado"])
        ruins = [
            f"Texto {TRAVESSAO_GIGANTE} com travessao",
            "Ola {{nome}}, segue proposta",
            "Primeiro lugar garantido no Google",
        ]
        for texto in ruins:
            self.assertFalse(qa.qa_texto(texto)["aprovado"], texto)
        self.assertFalse(qa.qa_texto("Por R$ 380.", preco_proibido=True)["aprovado"])
        self.assertTrue(qa.qa_texto("Por R$ 380.", preco_proibido=False)["aprovado"])

    def test_texto_link_local_quebrado(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "existe.md").write_text("oi", encoding="utf-8")
            self.assertTrue(qa.qa_texto("[a](existe.md)", base_dir=tmp)["aprovado"])
            self.assertFalse(qa.qa_texto("[a](sumiu.md)", base_dir=tmp)["aprovado"])

    def test_front_bom_e_ruim_com_limite_declarado(self):
        with tempfile.TemporaryDirectory() as tmp:
            bom = Path(tmp, "index.html")
            bom.write_text(FRONT_BOM, encoding="utf-8")
            resultado = qa.qa_front(bom, ["acao-principal", "titulo"])
            self.assertTrue(resultado["aprovado"])
            self.assertIn("sem browser", resultado["limite"])
            ruim = Path(tmp, "ruim.html")
            ruim.write_text("<html><body>oi</body></html>", encoding="utf-8")
            resultado_ruim = qa.qa_front(ruim, ["acao-principal"])
            self.assertFalse(resultado_ruim["aprovado"])
            self.assertGreaterEqual(len(resultado_ruim["erros"]), 3)
            self.assertFalse(qa.qa_front(Path(tmp, "nada.html"))["aprovado"])

    def test_servidor_gravado_relido_duplicidade(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp, "srv.db")
            conn = sqlite3.connect(db)
            conn.execute("CREATE TABLE leads (telefone TEXT, etapa TEXT)")
            conn.execute("INSERT INTO leads VALUES ('3199', 'proposta')")
            conn.commit(); conn.close()
            bom = qa.qa_servidor_sqlite(db, "leads", "telefone", "3199", {"etapa": "proposta"})
            self.assertTrue(bom["aprovado"])
            self.assertFalse(qa.qa_servidor_sqlite(db, "leads", "telefone", "0000")["aprovado"])
            self.assertFalse(
                qa.qa_servidor_sqlite(db, "leads", "telefone", "3199", {"etapa": "fechado"})["aprovado"])
            conn = sqlite3.connect(db)
            conn.execute("INSERT INTO leads VALUES ('3199', 'proposta')")
            conn.commit(); conn.close()
            duplicado = qa.qa_servidor_sqlite(db, "leads", "telefone", "3199")
            self.assertFalse(duplicado["aprovado"])
            self.assertTrue(any("duplicidade" in e for e in duplicado["erros"]))

    def test_matriz_parcial_nao_e_pronto(self):
        itens = [{"nome": "a", "status": "sim"}, {"nome": "b", "status": "parcial"}]
        self.assertFalse(qa.qa_matriz(itens, declarado_pronto=True)["aprovado"])
        self.assertTrue(qa.qa_matriz([{"nome": "a", "status": "sim"}], True)["aprovado"])


class TestFalhas(unittest.TestCase):
    def test_dataset_completo_todas_travas_pegam(self):
        relatorio = falhas.rodar_dataset()
        self.assertEqual(relatorio["total"], 18)
        self.assertEqual(relatorio["contagem"], {"sim": 18, "parcial": 0, "nao": 0})
        ids = {c["id"] for c in relatorio["casos"]}
        for obrigatorio in ("logo-errada", "foto-errada", "lead-duplicado",
                            "janela-vencida", "mensagem-fora-de-padrao",
                            "vigia-parado-em-silencio", "parcial-vendido-como-pronto",
                            "travessao-gigante", "preco-em-site-de-cliente",
                            "identidade-sem-fonte"):
            self.assertIn(obrigatorio, ids)


class TestTraceSaude(unittest.TestCase):
    def test_custo_por_sucesso_e_nao_informado_sem_sucesso(self):
        with tempfile.TemporaryDirectory() as tmp:
            trace = Trace(Path(tmp, "trace.db"))
            trace.registrar({"missao": "m", "agente": "a", "modelo": "declarado",
                             "skill": "qa", "ferramenta": "qa_texto", "custo": 10,
                             "tipo": "site", "risco": "medio", "dono": "Kael",
                             "sucesso_verificado": True, "prova": "qa aprovado"})
            trace.registrar({"missao": "m", "custo": 10, "tipo": "site",
                             "risco": "medio", "erro": "retrabalho"})
            # sucesso declarado sem prova nao conta
            trace.registrar({"missao": "m", "custo": 0, "tipo": "site",
                             "risco": "medio", "sucesso_verificado": True})
            custo = trace.custo_por_sucesso(tipo="site", risco="medio")
            self.assertEqual(custo["sucessos_verificados"], 1)
            self.assertEqual(custo["custo_por_sucesso"], 20.0)
            sem = trace.custo_por_sucesso(tipo="inexistente")
            self.assertIsNone(sem["custo_por_sucesso"])
            self.assertIn("nao informado", sem["rotulo"])
            trace.fechar()

    def test_saude_vigia_e_fontes_ausentes_honestas(self):
        self.assertIn("desconhecido", saude.estado_vigia(None, AGORA))
        self.assertIn("vivo", saude.estado_vigia(AGORA - 60, AGORA))
        self.assertIn("parado", saude.estado_vigia(AGORA - 99999, AGORA))
        rel = saude.relatorio(agora=AGORA)
        self.assertIn("desconhecido", rel["vigia"])
        self.assertIn("nao informado", rel["fila"])

    def test_saude_com_fila_blackboard_trace(self):
        with tempfile.TemporaryDirectory() as tmp:
            fila_db, board_db, trace_db = (Path(tmp, n) for n in ("f.db", "b.db", "t.db"))
            fila = Fila(fila_db)
            fila.enfileirar("lead:vencido", "follow", prazo=AGORA - 10, agora=AGORA)
            fila.fechar()
            board = Blackboard(board_db)
            board.adicionar("m1", "bloqueio", "Sem foto provada")
            board.adicionar("m1", "verificacao", "QA", status="aprovado")
            board.fechar()
            trace = Trace(trace_db)
            for _ in range(3):
                trace.registrar({"missao": "m1", "custo": 1, "erro": "timeout"})
            trace.fechar()
            rel = saude.relatorio(fila_db, board_db, trace_db, missao="m1",
                                  heartbeat_vigia=AGORA - 30, agora=AGORA)
            self.assertIn("vivo", rel["vigia"])
            self.assertEqual(rel["fila"]["janelas_vencidas"], ["lead:vencido"])
            self.assertEqual(rel["blackboard"]["bloqueios_abertos"], ["Sem foto provada"])
            self.assertEqual(rel["qualidade"]["verificacoes_aprovadas"], 1)
            self.assertEqual(rel["erros_repetidos"][0]["vezes"], 3)
            self.assertEqual(rel["loop_trace"][0]["erro"], "timeout")
            self.assertIn("Saude do squad", saude.texto_relatorio(rel))


if __name__ == "__main__":
    unittest.main()
