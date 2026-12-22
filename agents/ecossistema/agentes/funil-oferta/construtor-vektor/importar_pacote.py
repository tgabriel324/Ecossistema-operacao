#!/usr/bin/env python3
"""Importa pacote macro, fases e filhos no Vektor por API. Uso: importar_pacote.py BASE_URL [TOKEN]
Cria filhos, fases ligando canais, macro ligando fases, relê tudo e grava prova JSON.
Também confere MCP tools/list quando disponível e grava na prova."""
import json, sys, urllib.request, os
base=sys.argv[1].rstrip("/"); token=sys.argv[2] if len(sys.argv)>2 else os.environ.get("VEKTOR_TOKEN","")
pacote=json.load(open(os.path.join(os.path.dirname(__file__),"redesenho-aquisicao/pacote-aquisicao-macro-filhos.json")))
def req(method,path,body=None):
    r=urllib.request.Request(base+path,method=method,data=json.dumps(body).encode() if body is not None else None,
        headers={"Content-Type":"application/json","Origin":base,"Sec-Fetch-Site":"same-origin",**( {"Authorization":f"Bearer {token}"} if token else {})})
    with urllib.request.urlopen(r,timeout=60) as resp:
        return resp.status,json.load(resp)
def limpar(f):
    f=json.loads(json.dumps(f))
    for n in f.get("nodes",[]):
        for k in list(n):
            if k.startswith("_"): del n[k]
    return {k:v for k,v in f.items() if not k.startswith("_")}
def criar(f):
    status,created=req("POST","/api/v1/funnels/import-json",limpar(f))
    return status,created.get("id") or created.get("funnel",{}).get("id")
filhos=[]
for f in pacote["filhos"]:
    status,fid=criar(f);filhos.append({"prioridade":f["_prioridade"],"nome":f["name"],"id":fid,"status":status})
    print(status,f["name"],fid)
por_prioridade={f["prioridade"]:f["id"] for f in filhos}
fases=[]
for fase in pacote["fases"]:
    payload=limpar(fase)
    for node,orig in zip(payload["nodes"],fase["nodes"]):
        node["childFunnelId"]=por_prioridade[orig["_prioridade"]]
    status,fid=criar(payload);fases.append({"nome":fase["name"],"id":fid,"status":status,"canais":len(payload["nodes"])})
    print(status,fase["name"],fid)
macro=limpar(pacote["macro"])
for node,fase in zip(macro["nodes"],fases): node["childFunnelId"]=fase["id"]
status,macro_id=criar(macro);print(status,"macro",macro_id)
def reler(fid):
    _,lido=req("GET",f"/api/v1/funnels/{fid}");return lido.get("funnel",lido)
mf=reler(macro_id)
prova={"base":base,"macroId":macro_id,"macroStatus":status,"macroNos":len(mf.get("nodes",[])),
 "portaisComFilho":sum(1 for n in mf.get("nodes",[]) if n.get("childFunnelId")),"fases":[],"filhos":[]}
for fase in fases:
    ff=reler(fase["id"])
    prova["fases"].append({**fase,"nosLidos":len(ff.get("nodes",[])),
      "portaisComFilho":sum(1 for n in ff.get("nodes",[]) if n.get("childFunnelId")),"nomeLido":ff.get("name")})
for filho in filhos:
    ff=reler(filho["id"])
    prova["filhos"].append({**filho,"nos":len(ff.get("nodes",[])),"arestas":len(ff.get("edges",[])),"nomeLido":ff.get("name")})
try:
    _,mcp=req("POST","/api/mcp",{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}})
    tools=mcp.get("result",{}).get("tools",[])
    prova["mcpTools"]=[t.get("name") for t in tools]
except Exception as e:
    prova["mcpErro"]=str(e)
out=os.path.join(os.path.dirname(__file__),"prova/prova-importacao.json")
os.makedirs(os.path.dirname(out),exist_ok=True)
json.dump(prova,open(out,"w"),ensure_ascii=False,indent=2)
print(json.dumps(prova,ensure_ascii=False,indent=2))
