# testa scripts/vigia.py via Loja.vigia
import os,sys,tempfile,unittest
sys.path.insert(0,os.path.join(os.path.dirname(__file__),"..","app"))
from onboarding import Loja
class TesteVigia(unittest.TestCase):
    def test_silencio(self):
        with tempfile.TemporaryDirectory() as t:
            self.assertEqual(Loja(os.path.join(t,"t.sqlite3")).vigia(),[])
if __name__=="__main__": unittest.main()
