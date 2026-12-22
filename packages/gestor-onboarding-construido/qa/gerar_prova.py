#!/usr/bin/env python3
import json,os,sys
sys.path.insert(0,os.path.join(os.path.dirname(__file__),"..","app"))
from onboarding import Loja, conferir_publico
base=os.path.dirname(os.path.abspath(__file__)); db=os.path.join(base,"prova.sqlite3")
if os.path.exists(db): os.remove(db)
loja=Loja(db); c=loja.criar("Empresa Exemplo Marcada Como Exemplo","","1357924680",email_oficial="redigido@example.com")
html="<title>Exemplo</title><script>fbq('init','111222333444')</script>"
passos=[("empresa_dominio",{"empresa":"Empresa Exemplo","site":"exemplo.com.br","ident_dominio":"exemplo.com.br"}),
("google",{"ident_google_business":"Empresa Exemplo BH","ident_google_ads":"123-456-7890"}),
("meta_bm",{"ident_bm":"1357924680"}),
("pagina_instagram",{"ident_pagina":"Empresa Exemplo","ident_instagram":"@empresa.exemplo"}),
("whatsapp",{"ident_whatsapp":"5531999999999"}),
("conta_anuncio",{"ident_conta_anuncio":"act_9876543210"}),
("pixel_codigo",{"ident_pixel":"111222333444"}),("revisao",{})]
for chave,dados in passos:
    loja.registrar_passo(c["token"],chave,{"dono_confirmado":"sim",**dados},fetcher=lambda u:(200,u,html))
loja.verificar_pedido(c["id"],"bm","recebido","painel_oficial: BM 1357924680 parceiro 1357924680 dono cliente")
relido=Loja(db).estado(c["id"])
prova={"onboarding":c["id"],"link":"gerado e nao gravado na prova, token so em hash no banco",
"pedidos":[(p["ativo"],p["status"]) for p in relido["pedidos"]],
"conferencia":relido["conferencias"][0]["resultado"],"trilha_valida":loja.trilha_valida(c["id"]),
"publico_real_example_com":next((r for r in (conferir_publico("example.com") for _ in range(3)) if r["site_ok"]),conferir_publico("example.com"))}
json.dump(prova,open(os.path.join(base,"prova.json"),"w"),ensure_ascii=False,indent=2)
print(prova["pedidos"],prova["publico_real_example_com"]["site_ok"])
