#!/usr/bin/env python3
"""Redesenho aquisição v3. Macro 3 fases, fase com canais em grade, filho por canal.
Portal sempre lead_mql neutro, sem template com oferta ou número inventado.
Dashboard do macro lê 3 fases em ordem de prioridade, nunca canal como etapa."""
import json, copy, os
BASE=os.path.expanduser("~/workspace/vektor-deploy-2026-12-21/canal-aquisicao-nyroh-v2.json")
OUT=os.path.join(os.path.dirname(__file__),"redesenho-aquisicao")
os.makedirs(OUT,exist_ok=True)
v2=json.load(open(BASE))
canais={n["id"]:n for n in v2["nodes"] if n["id"].startswith("acq-")}
ORDEM=[
 ("acq-disparo-whatsapp","Agora, vender"),("acq-ligacao-quente","Agora, vender"),
 ("acq-reativacao","Agora, vender"),("acq-captura-pdf","Agora, vender"),
 ("acq-meta-vsl","Depois, escalar"),("acq-youtube-vsl","Depois, escalar"),
 ("acq-instagram-thomas","Depois, escalar"),("acq-instagram-nyroh","Depois, escalar"),
 ("acq-google-ads","Depois, escalar"),("acq-retargeting","Depois, escalar"),
 ("acq-google-geo","Depois, expandir"),("acq-parceria-b2b","Depois, expandir"),
 ("acq-ponto-qr","Depois, expandir"),("acq-indicacao","Depois, expandir"),
 ("acq-afiliado","Depois, expandir"),("acq-rede-franquia","Depois, expandir"),
 ("acq-evento-live","Depois, expandir"),("acq-prospeccao-brasil","Depois, expandir"),
 ("acq-marketplace","Depois, expandir"),("acq-email-sms","Depois, expandir"),
 ("acq-prospeccao-fora","Depois, expandir"),
]
# caminho próprio por canal: captura, conversa, caminho do não
CAMINHO={
 "acq-disparo-whatsapp":("Respondeu ao disparo","Conversa no WhatsApp, janela 24h","Follow-up pelo sinal, sem cobrança"),
 "acq-ligacao-quente":("Atendeu a ligação","Diagnóstico curto na ligação","Nova tentativa com horário marcado"),
 "acq-reativacao":("Voltou a responder","Retomada de quem pediu proposta","Espera nomeada, reativar com fato novo"),
 "acq-captura-pdf":("Baixou o PDF do plano","WhatsApp depois do PDF","Lembrete leve com página do nicho"),
 "acq-meta-vsl":("Assistiu a VSL e chamou","Qualificação depois da VSL","Retargeting de quem viu e não chamou"),
 "acq-youtube-vsl":("Veio do vídeo ou corte","Conversa com origem do vídeo","Corte novo para quem assistiu"),
 "acq-instagram-thomas":("Chamou no perfil do Thomas","Conversa com contexto do post","Conteúdo de prova para quem segue"),
 "acq-instagram-nyroh":("Chamou no perfil Nyroh","Conversa com contexto do carrossel","Retargeting de engajado sem conversa"),
 "acq-google-ads":("Clicou na busca quente","Conversa com intenção de compra","Remarketing de busca sem contato"),
 "acq-retargeting":("Voltou pelo retargeting","Conversa de quem já viu a oferta","Pausar público frio, trocar peça"),
 "acq-google-geo":("Achou no Google ou na IA","Conversa com página do nicho","Conteúdo novo por cidade e serviço"),
 "acq-parceria-b2b":("Indicado pelo parceiro","Conversa com aval do parceiro","Parceiro reforça com caso real"),
 "acq-ponto-qr":("Escaneou o QR no ponto","Conversa com origem do ponto","Trocar peça do ponto, medir escaneio"),
 "acq-indicacao":("Indicado por cliente","Conversa com nome de quem indicou","Cliente reforça depois do resultado"),
 "acq-afiliado":("Veio pelo afiliado","Conversa com origem do afiliado","Afiliado recebe peça nova aprovada"),
 "acq-rede-franquia":("Veio da rede local","Conversa por unidade da rede","Prova da primeira unidade para as outras"),
 "acq-evento-live":("Entrou pela live ou evento","Conversa depois da live","Gravação e corte para quem faltou"),
 "acq-prospeccao-brasil":("Respondeu a prospecção","Conversa por nicho e cidade","Nova abordagem com fato do Google"),
 "acq-marketplace":("Veio do diretório local","Conversa com origem do diretório","Melhorar ficha e avaliações reais"),
 "acq-email-sms":("Respondeu e-mail ou SMS","Conversa com permissão registrada","Parar envio sem resposta, respeitar opt-out"),
 "acq-prospeccao-fora":("Respondeu de fora do Brasil","Conversa no fuso e idioma certos","Espera nomeada por país e nicho"),
}
COMP="comp-1869e0fe"; BRAND="brd-fbac3b18"
# type próprio de captura e conversa por canal, validado no catálogo 266
CAPTURA={"acq-disparo-whatsapp":"wa_reply","acq-ligacao-quente":"lead_mql","acq-reativacao":"lead_mql","acq-captura-pdf":"lead_mql","acq-meta-vsl":"meta_ads","acq-youtube-vsl":"youtube_ads","acq-instagram-thomas":"direct_social","acq-instagram-nyroh":"ig_feed_post","acq-google-ads":"google_search","acq-retargeting":"meta_retargeting","acq-google-geo":"seo_organic","acq-parceria-b2b":"comarketing_partner","acq-ponto-qr":"qr_offline","acq-indicacao":"referral_program","acq-afiliado":"affiliate","acq-rede-franquia":"comarketing_partner","acq-evento-live":"webinar_live","acq-prospeccao-brasil":"cold_email","acq-marketplace":"marketplace_channel","acq-email-sms":"email_blast","acq-prospeccao-fora":"linkedin_outreach"}
CIDADE={"prospeccao-fora":"Fora do Brasil","prospeccao-brasil":"Brasil","rede-franquia":"Brasil","afiliado":"Brasil","marketplace":"Brasil","email-sms":"Brasil","evento-live":"Belo Horizonte","parceria-b2b":"Belo Horizonte","ponto-qr":"Belo Horizonte","indicacao":"Belo Horizonte"}
def spec(idx,fase,slug,etapa):
    return {"nichoPrimario":"pelicula","nichoSecundario":"refrigeracao","cidade":CIDADE.get(slug,"Belo Horizonte"),"fase":fase,"prioridade":idx,"canal":slug,"etapa":etapa,"origem":"canal-marcado","metrica":"zero-honesto-ate-medir"}
def trafego(slug):
    return {"utmSource":slug,"utmCampaign":f"nyroh-{slug}","cpc":0,"ctr":0}
def no(nid,tipo,label,sub,x,y,**kw):
    n={"id":nid,"type":tipo,"label":label,"subtitle":sub,"x":x,"y":y,
       "metrics":{"visitors":0,"conversions":0,"conversionRate":0,"cost":0,"revenue":0}}
    n.update(kw); return n
def filho(idx,cid,fase):
    c=canais[cid]; slug=cid.replace("acq-","")
    cap,conv,nao=CAMINHO[cid]
    dono=c.get("subtitle","")
    nodes=[
      no(cid,{"acq-ligacao-quente":"lead_mql","acq-reativacao":"lead_mql","acq-captura-pdf":"lead_mql"}.get(cid,c["type"]),c["label"],f"{dono.split(chr(183))[0].strip()} · Película e refrigeração",60,160,
         opsRules=c.get("opsRules"),dossier=c.get("dossier"),nodeSpec=spec(idx,fase,slug,"entrada-canal"),trafficConfig=trafego(slug)),
      no(f"{slug}-captura",CAPTURA[cid],cap,"Dono: Kael · Origem marcada",460,160,nodeSpec=spec(idx,fase,slug,"captura"),trafficConfig=trafego(slug)),
      no(f"{slug}-conversa","lead_mql" if cid=="acq-ligacao-quente" else "whatsapp_flow",conv,"Respondeu, pediu preço ou mostrou objeção",860,160,
         whatsappConfig={"exactMessage":f"Rascunho não aprovado do canal {c['label']}: conversa curta, qualificar responsável e oferecer call de 10 min com Thomas. Nada enviar sem sim.","customerCondition":f"Veio de {c['label']}. {cap}. Pediu preço, mostrou objeção ou confirmou ser responsável.","owner":"Kael e Thomas","window24hActive":True,"followUpDeadlineHours":24,"nextStep":f"Quente de {c['label']}: call de 10 min com Thomas, dois horários. Não quente: {nao.lower()}."}),
      no(f"{slug}-qualificado","lead_sql","Qualificado, dono da empresa","Dono: Kael e Thomas · Responsável confirmado",1260,160),
      no(f"{slug}-call","closer_meeting","Call com Thomas, 10 min","Dono: Thomas · Dois horários",1660,160,
         themeConfig={"showRate":0,"callDurationMin":10}),
      no(f"{slug}-decisao","lead_opportunity","Decisão na call","Dono: Thomas · Sim, não ou espera",1660,560),
      no(f"{slug}-cliente","subscription_mrr","Cliente R$ 1.000","Dono: Thomas · Sem fidelidade",1260,560),
      no(f"{slug}-onboarding","lead_mql","Onboarding Raphael e Luiz","Dono: Raphael e Luiz · Resultado",860,560,
         opsRules={"phase":"Entrega","criteria":"Cliente entrou, origem do canal registrada.","qaGate":"Checklist cliente entrou antes de prometer prazo.","thinker":"Resultado e retenção, sem promessa de resultado.","checklist":["Registrar origem","Abrir onboarding","Primeira entrega","Pedir indicação no resultado"]}),
      no(f"{slug}-downsell","lead_opportunity","Downsell R$ 380","Dono: Thomas · Só objeção de preço",2060,560),
      no(f"{slug}-nao","lead_mql",nao,"Dono: Kael · Caminho do não",2060,160),
    ]
    dono_nome=dono.replace("Dono: ","").split(" · ")[0] or "Kael"
    for n in nodes[:3]:
        n.setdefault("whatsappConfig",{"exactMessage":f"Rascunho não aprovado do canal {c['label']}: conversa curta, qualificar responsável e oferecer call de 10 min com Thomas. Nada enviar sem sim.","customerCondition":f"Veio de {c['label']}.","owner":dono_nome,"window24hActive":True,"followUpDeadlineHours":24,"nextStep":f"Próximo passo de {c['label']} com dono {dono_nome}, sem envio sem aprovação."})
    for n in nodes:
        n.setdefault("nodeSpec",spec(idx,fase,slug,n["id"].replace(slug+"-","")))
        n.setdefault("trafficConfig",trafego(slug))
    nodes[0]={k:v for k,v in nodes[0].items() if v is not None}
    nodes[6]["metrics"]["avgTicket"]=1000
    nodes[8]["metrics"]["avgTicket"]=380
    def e(suf,s,t,label,kind=None):
        d={"id":f"e-{slug}-{suf}","source":s,"target":t,"label":label,"conversionRate":0,"volume":0}
        if kind: d["edgeKind"]=kind
        return d
    edges=[e("cap",cid,f"{slug}-captura","entrou"),e("conv",f"{slug}-captura",f"{slug}-conversa","chamou"),
      e("qual",f"{slug}-conversa",f"{slug}-qualificado","qualificou"),e("call",f"{slug}-qualificado",f"{slug}-call","agendou"),
      e("dec",f"{slug}-call",f"{slug}-decisao","decidiu"),e("sim",f"{slug}-decisao",f"{slug}-cliente","sim, fechou","positive"),
      e("onb",f"{slug}-cliente",f"{slug}-onboarding","entrou","positive"),
      e("preco",f"{slug}-decisao",f"{slug}-downsell","não, preço","negative"),
      e("down-onb",f"{slug}-downsell",f"{slug}-onboarding","aceitou R$ 380","positive"),
      e("espera",f"{slug}-decisao",f"{slug}-nao","espera ou não","negative"),
      e("volta",f"{slug}-nao",f"{slug}-call","voltou quente")]
    zones=[{"id":"z-descoberta","label":"Descoberta","color":"blue","x":20,"y":40,"width":760,"height":800},
           {"id":"z-conversa","label":"Conversa e qualificação","color":"emerald","x":800,"y":40,"width":800,"height":800},
           {"id":"z-fechamento","label":"Fechamento","color":"amber","x":1620,"y":40,"width":840,"height":800},
           {"id":"z-entrega","label":"Entrega","color":"slate","x":800,"y":500,"width":800,"height":340}]
    return {"name":f"{idx:02d} · {c['label']}","description":f"Canal {idx} de 21, fase {fase}. Caminho próprio com decisão Sim, Não e espera, downsell R$ 380 controlado e onboarding Raphael e Luiz. Nichos película e refrigeração primeiro. Métricas zeradas, zero honesto.",
      "category":"trafego","mode":"live","status":"rascunho","currency":"BRL","companyId":COMP,"brandId":BRAND,
      "isSubfunnel":True,"zones":zones,"nodes":nodes,"edges":edges,
      "documents":[{"id":f"doc-{slug}","title":f"Como construir {c['label']}","kind":"doc",
        "content":f"Canal {c['label']}, fase {fase}. Entrada: {cap}. Conversa: {conv}. Caminho do não: {nao}. Peças reais na ordem: peça de entrada do canal, rascunho de mensagem do canal, aprovar texto exato antes de enviar, qualificação de responsável, call de 10 min com Thomas, proposta R$ 1.000, downsell R$ 380 só com objeção de preço real, onboarding Raphael e Luiz. Nichos película e refrigeração primeiro, cidade como etiqueta. Nada gastar, enviar ou fechar sem aprovação específica. Métrica só com dado real, zero honesto até medir.",
        "summary":f"Construção própria de {c['label']} e trava de aprovação.","createdAt":"2026-12-21T13:30:00-03:00"},
       {"id":f"doc-{slug}-proposta","title":"Proposta assinatura Nyroh R$ 1.000","kind":"doc",
        "content":f"Peça de fechamento do canal {c['label']}. Assinatura R$ 1.000 com social, site, SEO GEO, Meta Ads, Google Ads e CRM, sem fidelidade, sem promessa de resultado. Downsell R$ 380 só controlado com objeção de preço real. Thomas fecha, Raphael e Luiz assumem pós entrada. PDF final só com aprovação de Thomas antes de enviar.",
        "summary":"Proposta e downsell controlados, sem envio sem aprovação.","createdAt":"2026-12-21T13:30:00-03:00"}],
      "_prioridade":idx,"_fase":fase,"_canalId":cid}
filhos=[filho(i+1,cid,fase) for i,(cid,fase) in enumerate(ORDEM)]
FASES=[("Agora, vender","Canais 01 a 04. Vender agora com o que já existe.","Dono: Thomas e Vitor · Próximo: canal de disparo funcionando"),
       ("Depois, escalar","Canais 05 a 10. Escalar com VSL, conteúdo e mídia.","Dono: Thomas e Kael · Próximo: VSL e verba aprovadas"),
       ("Depois, expandir","Canais 11 a 21. Expandir sem perder o foco.","Dono: Kael · Próximo: só depois de vender e escalar")]
fases=[]
for fi,(fase,desc,sub) in enumerate(FASES):
    do_fase=[f for f in filhos if f["_fase"]==fase]
    nodes=[]
    for j,f in enumerate(do_fase):
        c=canais[f["_canalId"]]
        nodes.append(no(f"portal-{f['_canalId'].replace('acq-','')}","lead_mql",
          f"{f['_prioridade']:02d} {c['label']}",c.get("subtitle",""),
          60+j*560,200,childFunnelRelation="owned",childFunnelSyncMode="rollup",nodeSpec=spec(f["_prioridade"],fase,f["_canalId"].replace("acq-",""),"portal-canal"),trafficConfig=trafego(f["_canalId"].replace("acq-","")),whatsappConfig={"exactMessage":"","customerCondition":"Portal do canal.","owner":c.get("subtitle","Kael").replace("Dono: ","").split(" · ")[0],"window24hActive":True,"followUpDeadlineHours":24,"nextStep":"Abrir funil filho do canal."},
          _prioridade=f["_prioridade"]))
    fases.append({"name":f"Nyroh · Aquisição · {fase}","description":desc+" Cada canal é portal para funil filho próprio, em linha de prioridade com x crescente para o dashboard ler na ordem certa, sem aresta entre canais. Métricas zeradas, zero honesto.",
      "category":"trafego","mode":"live","status":"rascunho","currency":"BRL","companyId":COMP,"brandId":BRAND,
      "isSubfunnel":True,
      "zones":[{"id":"z-fase","label":fase,"color":["emerald","blue","amber"][fi],"x":20,"y":40,"width":120+len(nodes)*560,"height":560}],
      "nodes":nodes,"edges":[],"_fase":fase,"_subtitulo":sub})
macro_nodes=[no(f"portal-fase-{i+1}","audience_segment",f"{i+1} · {fase}",sub,60+i*560,200,
    childFunnelRelation="owned",childFunnelSyncMode="rollup",nodeSpec={"nichoPrimario":"pelicula","nichoSecundario":"refrigeracao","cidade":"Belo Horizonte","fase":fase,"prioridade":i+1,"etapa":"portal-fase","metrica":"zero-honesto-ate-medir"}) for i,(fase,desc,sub) in enumerate(FASES)]
macro={"name":"Nyroh · Aquisição Macro Prioridade","description":"Macro de aquisição Nyroh. Três fases em ordem de prioridade: Agora vender, Depois escalar, Depois expandir. Cada fase abre os canais numerados, cada canal abre o próprio funil. Dashboard lê 3 fases, nunca canal como etapa. Métricas zeradas, zero honesto.",
 "category":"trafego","mode":"live","status":"rascunho","currency":"BRL","companyId":COMP,"brandId":BRAND,
 "zones":[{"id":"z-agora","label":"Agora, vender","color":"emerald","x":20,"y":60,"width":540,"height":560},
          {"id":"z-escalar","label":"Depois, escalar","color":"blue","x":580,"y":60,"width":540,"height":560},
          {"id":"z-expandir","label":"Depois, expandir","color":"amber","x":1140,"y":60,"width":540,"height":560}],
 "nodes":macro_nodes,"edges":[],
 "documents":[{"id":"doc-macro-aquisicao","title":"Regra do macro de aquisição","kind":"doc",
   "content":"Macro responde onde atacar primeiro, em 3 fases. Fase responde quais canais, numerados. Filho responde como o canal funciona, com decisão Sim, Não e espera. Nunca colocar linhas paralelas de canais no mesmo funil, porque o dashboard ordena por x e lê como sequência. Portal de fase e canal sempre card neutro lead_mql. Dentro do filho, entrada e captura usam type próprio do canal com trafficConfig zerado e utm do canal, para não desenhar CTR, link genérico ou oferta inventada. Nicho estruturado em nodeSpec de todo nó: pelicula, refrigeracao, cidade etiqueta, fase, prioridade e canal. Risco dashboard nomeado: buildWaterfallSteps ordena por x, por isso macro e fase têm x crescente na ordem de prioridade. No filho, ramo do não e downsell aparecem na lista zerada entre etapas, com volume real o dashboard filtra só nós com visitors maior que zero. Origem marcada até onboarding. Thomas fecha, Vitor no disparo, Raphael e Luiz pós entrada.",
   "summary":"Prioridade, camadas e anti emaranhado.","createdAt":"2026-12-21T13:30:00-03:00"}]}
pacote={"macro":macro,"fases":fases,"filhos":filhos}
json.dump(pacote,open(os.path.join(OUT,"pacote-aquisicao-macro-filhos.json"),"w"),ensure_ascii=False,indent=2)
json.dump(macro,open(os.path.join(OUT,"macro.json"),"w"),ensure_ascii=False,indent=2)
for i,f in enumerate(fases): json.dump(f,open(os.path.join(OUT,f"fase-{i+1}.json"),"w"),ensure_ascii=False,indent=2)
for f in filhos: json.dump(f,open(os.path.join(OUT,f"filho-{f['_prioridade']:02d}.json"),"w"),ensure_ascii=False,indent=2)
print(f"macro 3 fases, fases {[len(f['nodes']) for f in fases]} canais, filhos {len(filhos)} de {len(filhos[0]['nodes'])} nós")
