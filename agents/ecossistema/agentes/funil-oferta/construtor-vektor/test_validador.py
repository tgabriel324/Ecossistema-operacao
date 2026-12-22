import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from validador_clareza import validar_pacote
base=os.path.dirname(__file__)
v2=json.load(open(os.path.expanduser("~/workspace/vektor-deploy-2026-12-21/canal-aquisicao-nyroh-v2.json")))
assert not validar_pacote(v2)["aprovado"], "v2 emaranhada tem que reprovar"
pacote=json.load(open(os.path.join(base,"redesenho-aquisicao/pacote-aquisicao-macro-filhos.json")))
r=validar_pacote(pacote)
assert r["aprovado"], r
assert len(pacote["filhos"])==21 and len(pacote["macro"]["nodes"])==3 and [len(f["nodes"]) for f in pacote["fases"]]==[4,6,11]
print("testes validador ok, v2 reprova, redesenho aprova")
