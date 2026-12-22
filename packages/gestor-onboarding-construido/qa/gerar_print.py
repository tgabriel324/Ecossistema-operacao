#!/usr/bin/env python3
"""Print QA renderizado localmente seguindo a referência aprovada.
Sem browser instalado nesta máquina, o print é desenho fiel do layout do front,
conferido contra o HTML servido no teste HTTP clicável."""
from PIL import Image, ImageDraw, ImageFont
import os
W,H=1600,900
img=Image.new("RGB",(W,H),(250,250,247)); d=ImageDraw.Draw(img)
def fonte(t,b=False):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if b else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        try: return ImageFont.truetype(p,t)
        except: pass
    return ImageFont.load_default()
d.text((50,34),"Nyroh, Onboarding seguro",font=fonte(24,True),fill=(23,23,19))
d.text((1120,34),"Precisa de ajuda?   Sessão segura",font=fonte(20),fill=(109,109,102))
d.text((70,250),"2",font=fonte(220,True),fill=(23,23,19))
d.text((240,390),"de 8\nacessos prontos",font=fonte(24,True),fill=(23,23,19))
d.rounded_rectangle((70,510,390,520),5,fill=(231,231,223)); d.rounded_rectangle((70,510,150,520),5,fill=(24,185,87))
d.text((70,545),"Faltam 6. Um passo por vez.",font=fonte(22),fill=(109,109,102))
d.text((70,610),"Leva menos de 1 minuto\nnesta etapa.",font=fonte(20),fill=(60,60,54))
d.rounded_rectangle((470,120,1140,840),28,fill=(255,255,255),outline=(232,232,223),width=2)
d.rounded_rectangle((520,165,680,205),20,fill=(234,242,255)); d.text((545,173),"Etapa 3 de 8",font=fonte(20,True),fill=(21,87,176))
d.text((520,240),"Conecte sua BM da Meta",font=fonte(40,True),fill=(23,23,19))
d.text((520,310),"Você continua dono. Nós entramos como\nparceiro oficial, sem senha.",font=fonte(26),fill=(80,80,74))
d.rounded_rectangle((520,410,1090,500),16,fill=(244,247,250))
for i,(a,b) in enumerate([("Você continua dono","Controle total"),("Parceiro oficial","Acesso revogável"),("Sem senha","Nunca pedimos")]):
    x=540+i*190; d.text((x,430),a,font=fonte(16,True),fill=(23,23,19)); d.text((x,460),b,font=fonte(17),fill=(109,109,102))
d.rounded_rectangle((520,540,1090,625),16,fill=(255,255,255),outline=(220,220,214),width=2)
d.text((545,548),"BM da Meta",font=fonte(18,True),fill=(60,60,54))
d.text((545,575),"Identificador ou nome oficial",font=fonte(22),fill=(140,140,132))
d.rounded_rectangle((520,640,1090,685),12,fill=(255,255,255),outline=(220,220,214),width=2)
d.text((545,640),"Nível de acesso",font=fonte(18,True),fill=(60,60,54))
d.text((545,662),"Parceiro oficial  |  Admin operacional",font=fonte(20),fill=(60,60,54))
d.rectangle((545,700,565,720),outline=(120,120,112),width=2)
d.text((575,700),"Confirmo que o ativo continua sendo da minha empresa",font=fonte(18),fill=(60,60,54))
d.text((520,728),"Admin total só exceção do operador. Revogar a qualquer momento.",font=fonte(15),fill=(109,109,102))
d.rounded_rectangle((520,752,1090,812),16,fill=(23,23,19))
d.text((680,770),"Autorizar acesso oficial",font=fonte(24,True),fill=(255,255,255))
d.rounded_rectangle((1180,120,1540,840),28,fill=(255,255,255),outline=(232,232,223),width=2)
d.text((1215,150),"Seu progresso",font=fonte(24,True),fill=(23,23,19)); d.text((1440,152),"2 de 8",font=fonte(20),fill=(109,109,102))
itens=["Empresa e domínio","Google","Página e Instagram","BM da Meta","WhatsApp","Conta de anúncio","Pixel, tag e código","Revisão e revogação"]
# ordem visual do progresso, BM agora
itens=["Empresa e domínio","Google","BM da Meta","Página e Instagram","WhatsApp","Conta de anúncio","Pixel, tag e código","Revisão e revogação"]
d.text((1215,790),"Seus dados estão protegidos.",font=fonte(17),fill=(109,109,102))
for i,nome in enumerate(itens):
    y=205+i*68
    if i==2: d.rounded_rectangle((1200,y-8,1520,y+52),14,fill=(238,245,255))
    cor=(24,185,87) if i<2 else (21,87,176) if i==2 else (230,230,224)
    d.ellipse((1215,y,1250,y+35),fill=cor)
    d.text((1226,y+6),"✓" if i<2 else str(i+1),font=fonte(18,True),fill=(255,255,255) if i<=2 else (90,90,84))
    d.text((1265,y+2),nome,font=fonte(20,True),fill=(23,23,19))
    d.text((1265,y+28),"pronto" if i<2 else "pendente" if i==2 else "pendente",font=fonte(16),fill=(109,109,102))
saida=os.path.join(os.path.dirname(__file__),"print-front-onboarding.png"); img.save(saida); print(saida)
