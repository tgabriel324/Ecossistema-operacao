import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from maos_p0 import fabrica

# Contrato substituido na volta 4: declaracao e email nao provam
# pessoa diferente, so id em registro local verificavel. Aprovacao
# expressa registrada sempre na autocriacao.
_REGISTRO_PESSOAS = {"fonte": "crm datastorm",
                     "ids": ["p-maria", "p-joao"]}
MARIA_REG = {"nome": "Maria Souza", "id_registrado": "p-maria",
             "fonte_registro": "crm datastorm",
             "registro": _REGISTRO_PESSOAS}
JOAO_REG = {"nome": "Joao Lima", "id_registrado": "p-joao",
            "fonte_registro": "crm datastorm",
            "registro": _REGISTRO_PESSOAS}
# Contrato substituido na volta 5: aprovacao True solto e aprovador
# em texto livre nao promovem, aprovador precisa identidade
# registrada distinta de criador e auditor.
ANA_REG = {"nome": "Ana Reis", "id_registrado": "p-ana",
           "fonte_registro": "crm datastorm",
           "registro": {"fonte": "crm datastorm",
                        "ids": ["p-maria", "p-joao", "p-ana"]}}
APROVACAO = {"aprovado": True, "registro": "ata de aprovacao",
             "aprovador": ANA_REG}


class FabricaTest(unittest.TestCase):
    def test_gerador_cria_agente_completo_e_qa_aprova(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "agente-funil"
            resultado = fabrica.gerar_agente(destino, "Especialista em Funil", "funil")
            self.assertTrue((destino / "cerebro/CEREBRO.md").exists())
            self.assertEqual(len(list((destino / "cortex").glob("*.md"))), 8)
            self.assertTrue((destino / "scripts/vigia_wake.py").exists())
            self.assertTrue((destino / "estado/fila.json").exists())
            self.assertEqual(resultado["prova"]["estado"], "gerado_local_sem_operacao_real")
            qa = subprocess.run([sys.executable, str(Path(__file__).resolve().parents[2] / "qa_gate_molde.py"),
                                 "--manifesto", str(destino / "manifesto.json")],
                                capture_output=True, text=True)
            self.assertEqual(qa.returncode, 0, qa.stdout + qa.stderr)
            testes = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(destino / "tests")],
                                    capture_output=True, text=True)
            self.assertEqual(testes.returncode, 0, testes.stdout + testes.stderr)

    def test_wake_deduplica_limita_silencia_e_conta_custo(self):
        wake = fabrica.Wake(limite_lote=2, custo_por_wake=0.5)
        eventos = [{"id": "1", "tipo": "rotina"}, {"id": "2", "tipo": "cliente_quente"},
                   {"id": "2", "tipo": "cliente_quente"}, {"id": "3", "tipo": "dinheiro"},
                   {"id": "4", "tipo": "risco"}]
        saida = wake.processar(eventos)
        self.assertTrue(saida["acorda_agente"])
        self.assertEqual(len(saida["lote"]), 2)
        self.assertEqual(saida["duplicados"], 1)
        self.assertEqual(saida["ignorados"], 1)
        self.assertEqual(saida["excedentes_para_proximo_lote"], 1)
        self.assertEqual(saida["custo_total"], 0.5)
        wake.processar([])
        silencio = wake.processar([{"id": "5", "tipo": "rotina"}])
        self.assertTrue(silencio["silencio"])
        self.assertEqual(silencio["custo_deste_wake"], 0)

    def test_autocriacao_exige_teste_auditor_diferente_e_aprovacao_sensivel(self):
        auto = fabrica.Autocriacao(limite_repeticao=3)
        peca = None
        for _ in range(3):
            peca = auto.registrar_problema("tracking-quebrado", "evento some", impacto="dinheiro")["peca_criada"]
        self.assertIsNotNone(peca)
        self.assertFalse(auto.promover(peca["id"], teste_ok=True, auditor="criador",
                                       criador=JOAO_REG, depois={"erros": 0}, aprovacao=APROVACAO)["promovida"])
        self.assertFalse(auto.promover(peca["id"], teste_ok=True, auditor=MARIA_REG,
                                       criador=JOAO_REG, depois={"erros": 0})["promovida"])
        promovida = auto.promover(peca["id"], teste_ok=True, auditor=MARIA_REG, criador=JOAO_REG,
                                  depois={"erros": 0}, aprovacao=APROVACAO)
        self.assertTrue(promovida["promovida"])
        self.assertEqual(promovida["peca"]["antes"]["ocorrencias"], 3)

    def test_adaptador_fixture_nao_finge_conta_real(self):
        catalogo = fabrica.catalogo_adaptadores("trafego")
        self.assertIn("google_ads", [a["nome"] for a in catalogo["adaptadores"]])
        adaptador = fabrica.AdaptadorFixture("google_ads", [{"campanha": "teste", "gasto": 10, "conversoes": 1}])
        leitura = adaptador.ler()
        self.assertFalse(leitura["conta_real_ligada"])
        escrita = adaptador.escrever_simulado({"campanha": "rascunho", "gasto": 0, "conversoes": 0})
        self.assertFalse(escrita["efeito_externo"])

    def test_piloto_qualidade_contorno_identidade_e_plantao(self):
        piloto = fabrica.avaliar_piloto({"abordados": 1000, "respostas": 20, "vendas": 3, "erros": 1,
                                         "custo_wake": 6, "tempo_humano_economizado_min": 300,
                                         "qualidade": 9, "dano_evitado": 2})
        self.assertEqual(piloto["decisao"], "escalar")
        self.assertEqual(piloto["custo_wake_por_venda"], 2)
        qualidade = fabrica.gate_qualidade({"visual": True, "utilidade": 9, "clareza": 9, "confianca": 9,
                                            "desejo": 6, "visual_nota": 9, "primeira_impressao": 9,
                                            "prova": "print"})
        self.assertFalse(qualidade["aprovado"])
        self.assertIn("desejo", qualidade["falhas"])
        contorno = fabrica.plano_contorno("canal_bloqueado")
        self.assertIn("outro canal", contorno["caminho_alternativo"])
        identidade = fabrica.conferir_identidade([
            {"nome": "Empresa A", "identificador": "1", "fonte": "google"},
            {"nome": "Empresa B", "identificador": "1", "fonte": "site"}])
        self.assertFalse(identidade["aprovado"])
        with tempfile.TemporaryDirectory() as tmp:
            registro = Path(tmp) / "plantao.jsonl"
            plantao = fabrica.Plantao(MARIA_REG, JOAO_REG, "08h as 21h", "fila, quente e risco")
            saida = plantao.acionar("gasto fora do teto", caminho_registro=registro)
            self.assertEqual(saida["prova_relida"]["responsavel"], "Maria Souza")
            self.assertTrue(registro.exists())

    def test_migracao_em_copia_preserva_cerebro_e_tem_rollback(self):
        with tempfile.TemporaryDirectory() as tmp:
            origem = Path(tmp) / "agente"
            fabrica.gerar_agente(origem, "Agente Teste", "cliente")
            copia = Path(tmp) / "agente-migrado"
            resultado = fabrica.aplicar_migracao_em_copia(origem, copia)
            self.assertTrue(resultado["cerebro_preservado"])
            self.assertTrue(Path(resultado["backup"]).exists())
            manifesto = json.loads((copia / "manifesto.json").read_text(encoding="utf-8"))
            self.assertEqual(manifesto["versao_esqueleto"], fabrica.VERSAO_ESQUELETO)

    def test_compatibilidade_trafego_somente_leitura(self):
        resultado = fabrica.compatibilidade_trafego()
        self.assertIn("arquivos_presentes", resultado)
        self.assertIn("leitura somente", resultado["observacao"])


if __name__ == "__main__":
    unittest.main()


class RegressaoAuditorTest(unittest.TestCase):
    def test_wake_excedente_nao_perde_e_persiste(self):
        with tempfile.TemporaryDirectory() as tmp:
            estado = Path(tmp) / "wake.json"
            wake = fabrica.Wake(limite_lote=1, caminho_estado=estado)
            wake.processar([{"id": "a", "tipo": "dinheiro"}, {"id": "b", "tipo": "dinheiro"}])
            segunda = wake.processar([{"id": "b", "tipo": "dinheiro"}])
            self.assertTrue(segunda["acorda_agente"])
            wake2 = fabrica.Wake(limite_lote=1, caminho_estado=estado)
            self.assertTrue(wake2.processar([{"id": "b", "tipo": "dinheiro"}])["silencio"])

    def test_bypass_autocriacao_qualidade_piloto_identidade(self):
        auto = fabrica.Autocriacao()
        peca = None
        for _ in range(3):
            peca = auto.registrar_problema("x", "erro", impacto="Dinheiro")["peca_criada"]
        self.assertFalse(auto.promover(peca["id"], teste_ok="sim", auditor="Auditor ",
                                       criador="auditor", depois={"erros": 0}, aprovacao=APROVACAO)["promovida"])
        self.assertFalse(fabrica.gate_qualidade({"utilidade": float("nan"), "clareza": 9,
                                                 "confianca": 9, "desejo": 9, "prova": "print"})["aprovado"])
        piloto = fabrica.avaliar_piloto({"abordados": 1000, "respostas": 100, "vendas": 3,
                                         "erros": 50, "custo_wake": 1000000, "qualidade": 9})
        self.assertEqual(piloto["decisao"], "matar_ou_corrigir_antes_de_escalar")
        self.assertFalse(fabrica.conferir_identidade([{}])["aprovado"])
        self.assertTrue(fabrica.conferir_identidade([
            {"nome": "Sao Paulo", "identificador": "+55 00 90000-0000", "fonte": "google.com"},
            {"nome": "São Paulo", "identificador": "31999990000", "fonte": "registro na receita federal"}])["aprovado"])

    def test_contorno_sensivel_plantao_e_migracao_sem_manifesto(self):
        self.assertTrue(fabrica.plano_contorno("gastar_dinheiro")["aprovacao_necessaria"])
        self.assertEqual(fabrica.plano_contorno("gastar_dinheiro")["risco"], "alto")
        plantao = fabrica.Plantao(MARIA_REG, JOAO_REG, "08h as 21h", "bastao")
        self.assertEqual(plantao.acionar("alerta", gravidade="GRAVE")["responsavel"], "Maria Souza")
        with tempfile.TemporaryDirectory() as tmp:
            origem = Path(tmp) / "gestor-trafego-agente"
            (origem / "cerebro").mkdir(parents=True)
            (origem / "cerebro/CEREBRO.md").write_text("cerebro especifico", encoding="utf-8")
            copia = Path(tmp) / "copia"
            resultado = fabrica.aplicar_migracao_em_copia(origem, copia)
            manifesto = json.loads((copia / "manifesto.json").read_text(encoding="utf-8"))
            self.assertIn("identidade", manifesto)
            self.assertTrue(resultado["cerebro_preservado"])
            self.assertTrue(fabrica.rollback_migracao(copia, resultado["backup"])["restaurado"])
