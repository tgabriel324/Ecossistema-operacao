#!/usr/bin/env python3
"""Validador de clareza de funil Vektor. Reprova emaranhado, fake e filho idêntico."""
import json, sys
from collections import Counter
LIMITES=dict(max_nos_camada=28,max_altura=2600,max_largura=2400,max_rotulo_repetido=3,max_raizes_paralelas=4)
# Tipos cujo template inventa oferta, número ou link. Portal e entrada neutra nunca usam.
FAKE={"meta_ads","google_search","seo_organic","ig_feed_post","direct_social","youtube_ads","qr_offline",
"referral_program","affiliate","customer_winback","meta_retargeting","email_blast","cold_email","linkedin_outreach",
"marketplace_channel","comarketing_partner","offline_event","whatsapp_blast","sdr_call","lead_magnet_download"}
def validar(f,nome="funil"):
    erros=[];avisos=[];nodes=f.get("nodes",[]);edges=f.get("edges",[])
    if not nodes: erros.append("sem nós")
    if len(nodes)>LIMITES["max_nos_camada"]:
        erros.append(f"{len(nodes)} nós numa camada, limite {LIMITES['max_nos_camada']}. Quebrar em macro, fase, filho e subfunil.")
    xs=[n.get("x",0) for n in nodes];ys=[n.get("y",0) for n in nodes]
    so_portais=all(str(n.get("id","")).startswith("portal-") for n in nodes)
    limite_largura=6200 if so_portais else LIMITES["max_largura"]
    if xs and max(xs)-min(xs)>limite_largura: erros.append(f"largura {max(xs)-min(xs)} acima de {limite_largura}")
    if ys and max(ys)-min(ys)>LIMITES["max_altura"]: erros.append(f"altura {max(ys)-min(ys)} acima de {LIMITES['max_altura']}, sem exceção de portal. Grade ou camada nova.")
    # sobreposição aproximada, card 360 por 260
    for i,a in enumerate(nodes):
        for b in nodes[i+1:]:
            if abs(a.get("x",0)-b.get("x",0))<360 and abs(a.get("y",0)-b.get("y",0))<260:
                erros.append(f"sobreposição provável: {a.get('label')} e {b.get('label')}")
    labels=Counter(n.get("label","") for n in nodes)
    for lab,c in labels.items():
        if c>LIMITES["max_rotulo_repetido"]:
            erros.append(f"rótulo '{lab}' repetido {c} vezes na mesma camada.")
    ids={n["id"] for n in nodes};indeg=Counter()
    for e in edges:
        if e.get("source") not in ids or e.get("target") not in ids: erros.append(f"aresta órfã {e.get('id')}")
        indeg[e.get("target")]+=1
        if not e.get("label"): avisos.append(f"aresta sem nome {e.get('id')}")
    raizes=[n for n in nodes if indeg[n["id"]]==0]
    portais=[n for n in raizes if str(n.get("id","")).startswith("portal-")]
    for p in portais:
        tc=p.get("trafficConfig") or {}
        if p.get("type") in FAKE and not (tc.get("ctr")==0 and tc.get("cpc")==0 and tc.get("utmCampaign")):
            erros.append(f"portal {p.get('label')} usa type {p.get('type')} sem trava anti fake de tráfego zerado e utm.")
    raizes_fluxo=[n for n in raizes if n not in portais]
    # grade de portais é lista de prioridade, não fluxo. Raiz de fluxo paralela emaranha.
    if len(raizes_fluxo)>LIMITES["max_raizes_paralelas"]:
        erros.append(f"{len(raizes_fluxo)} raízes paralelas de fluxo. Dashboard ordena por x e lê como sequência falsa.")
    por_x=Counter(n.get("x",0) for n in nodes)
    if [1 for x,c in por_x.items() if c>8] and len(nodes)>28:
        erros.append("colunas paralelas densas. Dashboard buildWaterfallSteps ordena por x e transforma linhas paralelas em etapas.")
    texto_funil=json.dumps(f,ensure_ascii=False)
    for fake in ["50% OFF","R$ 50 p/ ambos","bio.link","seusite","qr.evento","Sem dono","Garantia 7d"]:
        if fake in texto_funil: erros.append(f"fake de template no funil: {fake}")
    for n in nodes:
        if str(n.get("id","")).startswith("acq-") and n.get("type") in FAKE:
            tc=n.get("trafficConfig") or {}; sp=n.get("nodeSpec") or {}
            seguro=(tc.get("ctr")==0 and tc.get("cpc")==0 and tc.get("utmCampaign")
                    and sp.get("nichoPrimario")=="pelicula" and sp.get("nichoSecundario")=="refrigeracao")
            if not seguro:
                erros.append(f"entrada {n.get('label')} usa type próprio {n.get('type')} sem trava anti fake: exige trafficConfig ctr e cpc zero, utm do canal e nicho estruturado em nodeSpec.")
        sp=n.get("nodeSpec") or {}
        if sp.get("nichoPrimario")!="pelicula" or sp.get("nichoSecundario")!="refrigeracao":
            erros.append(f"nicho não estruturado em nodeSpec: {n.get('label')}")
        if "mensagem exata aprovada" in json.dumps(f,ensure_ascii=False):
            erros.append("documento chama rascunho de mensagem aprovada")
        if "Peça aprovada no Cérebro" in json.dumps(n,ensure_ascii=False):
            erros.append(f"exactMessage placeholder em {n.get('label')}")
        if "incentive" in (n.get("nodeSpec") or {}):
            erros.append(f"incentive vazando em {n.get('label')}")
        if n.get("type") in ("downsell","cs_welcome_kickoff","sdr_call","customer_winback","lead_magnet_download"):
            erros.append(f"type com template fake renderizado: {n.get('label')} {n.get('type')}")
        if (n.get("nodeSpec") or {}).get("cidade") in (None,"etiqueta",""):
            erros.append(f"cidade placeholder em {n.get('label')}")
        if len(n.get("subtitle") or "")>72:
            erros.append(f"subtítulo longo corta na tela: {n.get('label')}")
        wc=n.get("whatsappConfig") or {}
        if n.get("type") in ("whatsapp_blast","whatsapp_flow") and not wc.get("exactMessage"):
            erros.append(f"WhatsApp sem mensagem peça definida: {n.get('label')}")
        if not n.get("subtitle"): avisos.append(f"nó sem subtítulo dono ou próximo passo: {n.get('label')}")
        m=n.get("metrics",{})
        if m.get("visitors",0)==0 and m.get("conversionRate",0) not in (0,None):
            erros.append(f"conversão sem volume em {n.get('label')}, zero honesto violado")
        if m.get("revenue",0) and not m.get("conversions",0):
            erros.append(f"receita sem conversão em {n.get('label')}, dinheiro fake")
    return {"funil":nome,"nos":len(nodes),"arestas":len(edges),"raizes":len(raizes),"portais":len(portais),
      "altura":(max(ys)-min(ys) if ys else 0),"largura":(max(xs)-min(xs) if xs else 0),
      "aprovado":not erros,"erros":erros,"avisos":avisos}
def validar_pacote(p):
    resultados=[]
    if "macro" in p:
        resultados.append(validar(p["macro"],"macro"))
        if len(p["macro"].get("nodes",[]))>6:
            resultados.append({"funil":"macro","aprovado":False,"erros":["macro com mais de 6 nós, dashboard lê como sequência. Macro é fase e prioridade, canal mora na fase."],"avisos":[]})
        for f in p.get("fases",[]): resultados.append(validar(f,f.get("name","fase")))
        filhos=p.get("filhos",[])
        for f in filhos: resultados.append(validar(f,f.get("name","filho")))
        if len(filhos)!=21: resultados.append({"funil":"pacote","aprovado":False,"erros":[f"{len(filhos)} filhos, esperado 21"],"avisos":[]})
        # filho idêntico reprova: assinatura de rótulos e types
        assinaturas=Counter(tuple((n["type"],n["label"]) for n in f["nodes"][1:]) for f in filhos)
        docs=Counter(tuple(d.get("content","") for d in f.get("documents",[])) for f in filhos)
        for sig,c in docs.items():
            if c>1: resultados.append({"funil":"pacote","aprovado":False,"erros":[f"{c} filhos com documento idêntico. Construção é própria do canal."],"avisos":[]})
        configs=Counter(json.dumps([n.get("whatsappConfig") for n in f["nodes"]],ensure_ascii=False,sort_keys=True) for f in filhos)
        for sig,c in configs.items():
            if c>1: resultados.append({"funil":"pacote","aprovado":False,"erros":[f"{c} filhos com config de conversa idêntica."],"avisos":[]})
        for sig,c in assinaturas.items():
            if c>1: resultados.append({"funil":"pacote","aprovado":False,"erros":[f"{c} filhos com caminho idêntico depois da entrada. Canal próprio exige captura, conversa e caminho do não próprios."],"avisos":[]})
        for f in filhos:
            texto=json.dumps(f,ensure_ascii=False)
            for exigido in ["Decisão na call","Downsell R$ 380","Onboarding Raphael e Luiz","Película e refrigeração"]:
                if exigido not in texto:
                    resultados.append({"funil":f.get("name"),"aprovado":False,"erros":[f"essência faltando no filho: {exigido}"],"avisos":[]})
            rotulos=[e.get("label","") for e in f.get("edges",[])]
            if not any(r.startswith("sim") for r in rotulos) or not any("espera" in r for r in rotulos):
                resultados.append({"funil":f.get("name"),"aprovado":False,"erros":["decisão sem ramo Sim e espera nomeados"],"avisos":[]})
    else:
        resultados.append(validar(p,p.get("name","funil")))
    return {"aprovado":all(r["aprovado"] for r in resultados),"resultados":resultados}
if __name__=="__main__":
    dados=json.load(open(sys.argv[1]));r=validar_pacote(dados)
    print(json.dumps(r,ensure_ascii=False,indent=2));sys.exit(0 if r["aprovado"] else 1)
