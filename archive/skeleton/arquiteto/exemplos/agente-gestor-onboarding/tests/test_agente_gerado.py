import json, unittest
from pathlib import Path
class AgenteGeradoTest(unittest.TestCase):
    def test_estrutura(self):
        raiz = Path(__file__).resolve().parents[1]
        manifesto = json.loads((raiz / "manifesto.json").read_text(encoding="utf-8"))
        self.assertEqual(manifesto["identidade"]["nome"], 'Gestor de Onboarding')
        self.assertTrue((raiz / "cerebro/CEREBRO.md").exists())
        self.assertEqual(len(list((raiz / "cortex").glob("*.md"))), 8)
        self.assertTrue((raiz / "scripts/vigia_wake.py").exists())
        self.assertTrue((raiz / "estado/fila.json").exists())
if __name__ == "__main__":
    unittest.main()
