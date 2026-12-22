import json, subprocess, sys, tempfile, unittest
from pathlib import Path
RAIZ = Path(__file__).resolve().parent.parent
def rodar(*args):
    return subprocess.run([sys.executable, str(RAIZ / "arquiteto.py"), *args],
                          capture_output=True, text=True)
class TestArquiteto(unittest.TestCase):
    def test_exemplo_gerado_completo(self):
        ex = RAIZ / "exemplos/agente-gestor-onboarding"
        esp = json.loads((ex / "especializacao.json").read_text())
        self.assertTrue(esp["pecas_proprias"])
        self.assertIn("autocriacao governada", esp["pecas_compartilhadas"])
        self.assertTrue((ex / "print-front.png").is_file())
        self.assertTrue((ex / "manifesto.json").is_file())  # base do esqueleto mae
    def test_autocriacao_promovida_com_prova(self):
        reg = json.loads((RAIZ / "autocriacao/registro.json").read_text())
        self.assertTrue(any(r["prova"]["caso_ruim_reprovado"] for r in reg))
    def test_auditor_igual_construtor_reprova(self):
        with tempfile.TemporaryDirectory() as t:
            ruim, bom = Path(t)/"r.txt", Path(t)/"b.txt"
            ruim.write_text("x_capa"); bom.write_text("limpo")
            r = rodar("aprender-erro", "--erro", "teste igual", "--padrao", "_capa",
                      "--caso-ruim", str(ruim), "--caso-bom", str(bom),
                      "--construtor", "Kael", "--auditor", "Kael")
            self.assertEqual(r.returncode, 1)
    def test_destino_ocupado_reprova(self):
        r = rodar("criar", "--nome", "X", "--funcao", "y", "--pecas", "a",
                  "--destino", str(RAIZ / "exemplos/agente-gestor-onboarding"))
        self.assertEqual(r.returncode, 1)
if __name__ == "__main__":
    unittest.main()
