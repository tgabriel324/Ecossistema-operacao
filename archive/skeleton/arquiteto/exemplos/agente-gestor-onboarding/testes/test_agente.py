import json, subprocess, sys, unittest
from pathlib import Path
RAIZ = Path(__file__).resolve().parent.parent
class TestAgente(unittest.TestCase):
    def test_especializacao_completa(self):
        d = json.loads((RAIZ / "especializacao.json").read_text())
        for campo in ["nome","funcao","pecas_proprias","pecas_compartilhadas",
                      "front","banco","wake","criterio_pronto","piloto"]:
            self.assertTrue(d.get(campo), campo)
        self.assertIn("Guardiao de Qualidade Maxima", d["pecas_compartilhadas"])
    def test_front_e_banco_existem(self):
        self.assertTrue((RAIZ / "front/index.html").is_file())
        self.assertIn("CREATE TABLE", (RAIZ / "banco/schema.sql").read_text())
    def test_vigia_silencioso_sem_grave(self):
        r = subprocess.run([sys.executable, str(RAIZ / "scripts/vigia.py")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout.strip(), "")
if __name__ == "__main__":
    unittest.main()
