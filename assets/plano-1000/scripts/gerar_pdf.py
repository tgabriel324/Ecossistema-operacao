from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, textwrap
W,H=1240,1754
OUT=os.path.expanduser('~/workspace/your_files/nyroh-plano-1000')
PRE=os.path.join(OUT,'preview'); os.makedirs(PRE,exist_ok=True)
BEGE=(239,232,220); BEGE2=(247,243,236); PRETO=(5,8,13); CARD=(13,20,29); AZUL=(3,89,161); AZULC=(32,129,201); VERDE=(5,246,138); BRANCO=(255,255,255); TINTA=(17,24,32); CINZA=(91,102,114); PRATA=(213,214,219); LINHA=(211,203,190)
F='/usr/share/fonts/truetype/noto/'
def font(n,s): return ImageFont.truetype(F+n,s)
def wrap(d,t,f,w):
    words=t.split(); lines=[]; cur=''
    for x in words:
        test=(cur+' '+x).strip()
        if d.textlength(test,font=f)<=w: cur=test
        else: lines.append(cur);cur=x
    if cur:lines.append(cur)
    return lines
def text(d,x,y,t,f,fill,w,lh=None):
    lh=lh or int(f.size*1.28)
    for line in t.split('\n'):
        for ln in wrap(d,line,f,w):
            d.text((x,y),ln,font=f,fill=fill);y+=lh
    return y
def page(bg=BEGE2):
    im=Image.new('RGB',(W,H),bg); return im,ImageDraw.Draw(im)
def header(d,n,dark=False):
    c=BRANCO if dark else TINTA; d.rectangle([0,0,W,14],fill=VERDE)
    d.text((84,58),'NYROH',font=font('NotoSans-Black.ttf',30),fill=c)
    d.text((W-84,62),f'{n:02d} / 10',font=font('NotoSans-Bold.ttf',24),fill=VERDE if dark else AZUL,anchor='ra')
def footer(d,dark=False):
    d.text((84,H-72),'@nyrohtech',font=font('NotoSans-SemiBold.ttf',24),fill=PRATA if dark else CINZA)
    d.text((W-84,H-72),'Sistema operando por você',font=font('NotoSans-Regular.ttf',24),fill=PRATA if dark else CINZA,anchor='ra')
def eyebrow(d,x,y,t,dark=False):
    d.rectangle([x,y,x+58,y+7],fill=VERDE)
    d.text((x,y+24),t.upper(),font=font('NotoSans-Bold.ttf',25),fill=VERDE if dark else AZUL)
    return y+72
def title(d,x,y,t,dark=False,size=72,w=1072):
    return text(d,x,y,t,font('NotoSansDisplay-ExtraBold.ttf',size),BRANCO if dark else TINTA,w,int(size*1.08))
def body(d,x,y,t,dark=False,size=34,w=1072):
    return text(d,x,y,t,font('NotoSans-Regular.ttf',size),PRATA if dark else CINZA,w,int(size*1.42))
def card(d,x,y,w,h,fill=BRANCO,outline=LINHA):
    d.rounded_rectangle([x,y,x+w,y+h],radius=28,fill=fill,outline=outline,width=2)
def bullet(d,x,y,t,w=980,dark=False,size=32):
    d.rectangle([x,y+15,x+30,y+21],fill=VERDE)
    return text(d,x+52,y,t,font('NotoSans-Regular.ttf',size),PRATA if dark else TINTA,w-52,int(size*1.35))+18
def paste_screen(base,logo,x,y):
    import numpy as np
    a=np.asarray(base.crop((x,y,x+logo.width,y+logo.height))).astype(float)/255
    b=np.asarray(logo).astype(float)/255
    r=1-(1-a)*(1-b)
    base.paste(Image.fromarray((r*255).astype('uint8')),(x,y))
pages=[]
#1 cover
im,d=page(PRETO); d.rectangle([0,0,W,14],fill=VERDE)
# glow
glow=Image.new('RGB',(W,H),PRETO); gd=ImageDraw.Draw(glow); gd.ellipse([700,-350,1500,450],fill=(0,45,90)); gd.ellipse([-350,1250,350,1950],fill=(0,55,45)); glow=glow.filter(ImageFilter.GaussianBlur(180)); im=Image.blend(im,glow,.75); d=ImageDraw.Draw(im)
logo=Image.open(os.path.expanduser('~/workspace/nyroh-primeiro-post-jevons-v2/logo-fonte/nyroh-logo-extraida-proposta-black-friday-895x500.png')).convert('RGB').resize((640,358))
# screen blend
region=im.crop((300,120,940,478)); import numpy as np
# no numpy guarantee fallback paste black bg blends near black
paste_screen(im,logo,300,120); d=ImageDraw.Draw(im)
y=eyebrow(d,84,610,'Plano Nyroh',True); y=title(d,84,y,'Você vende.\nO sistema opera.',True,92); y=body(d,84,y+34,'Seis frentes que normalmente você contrataria separado, operando como um sistema só para lead chegar e você entrar na hora de fechar.',True,36)
card(d,84,1240,1072,280,CARD,(30,42,56)); d.text((132,1305),'R$ 1.000',font=font('NotoSansDisplay-ExtraBold.ttf',88),fill=BRANCO); d.text((575,1340),'/mês',font=font('NotoSans-Bold.ttf',38),fill=VERDE); body(d,132,1410,'Sem fidelidade mínima. Verba de anúncio fora, paga direto na plataforma.',True,30,950)
footer(d,True); pages.append(im)
#2 modelo antigo separado
im,d=page(BEGE);header(d,2);y=eyebrow(d,84,150,'Modelo antigo');y=title(d,84,y,'Separado sai caro.\nE não conversa.');y=body(d,84,y+30,'Site com um, social com outro, tráfego com outro, CRM com outro. Você paga várias vezes e ainda vira gerente de todo mundo.',size=36)
items=[('Seis contratos','Seis preços, seis prazos, seis cobranças e seis conversas para você tocar.'),('Peças desconectadas','Post não sabe da oferta. Anúncio não sabe do site. Site não sabe do WhatsApp.'),('Qualidade irregular','Cada profissional entrega do seu jeito. Ninguém responde pelo resultado inteiro.'),('Lead no meio do caminho','Mensagem entra, esfria e some porque follow-up não era trabalho de ninguém.')] 
y+=55
for a,b in items:
 card(d,84,y,1072,190);d.text((132,y+34),a,font=font('NotoSansDisplay-ExtraBold.ttf',40),fill=TINTA);body(d,132,y+92,b,size=30,w=960);y+=220
y=title(d,84,y+15,'O problema não é falta\nde serviço. É desconexão.',size=54);footer(d);pages.append(im)
#3 mecanismo
im,d=page(PRETO);header(d,3,True);y=eyebrow(d,84,150,'O mecanismo',True);y=title(d,84,y,'Uma operação,\nnão peças soltas.',True);y=body(d,84,y+28,'Uma empresa só, todas as peças conversando. Processo e tecnologia nos bastidores tiram repetição. Julgamento humano cuida de qualidade, oferta e fechamento. É por isso que custa menos sem virar serviço meia boca.',True,34);y+=55
steps=[('01','Ser encontrado','Google, site e SEO GEO'),('02','Gerar demanda','Social, Meta Ads e Google Ads'),('03','Responder rápido','CRM qualificando a conversa'),('04','Fechar','Lead quente no seu WhatsApp'),('05','Aprender','Relatório e próximo ajuste')]
for n,a,b in steps:
 card(d,84,y,1072,170,CARD,(30,42,56));d.text((132,y+48),n,font=font('NotoSansDisplay-ExtraBold.ttf',46),fill=VERDE);d.text((250,y+34),a,font=font('NotoSansDisplay-ExtraBold.ttf',42),fill=BRANCO);body(d,250,y+92,b,True,29,820);y+=198
footer(d,True);pages.append(im)
#4 incluso mapa
im,d=page(BEGE2);header(d,4);y=eyebrow(d,84,150,'Tudo incluso');y=title(d,84,y,'Tudo isso por\nR$ 1.000/mês.');y+=45
fronts=[('Site + Google','Site, Google completo, SEO e GEO'),('Social de prova','Post, vídeo e stories configuráveis'),('Meta Ads','Criativo local e conversa no WhatsApp'),('Google Ads','Busca de quem já quer orçamento'),('CRM + atendimento','Resposta, follow-up e lead quente'),('Gestão','Relatório, suporte e próximo plano')]
for a,b in fronts:
 card(d,84,y,1072,150,BEGE);d.rectangle([84,y,98,y+150],fill=VERDE);d.text((140,y+24),a,font=font('NotoSansDisplay-ExtraBold.ttf',40),fill=TINTA);body(d,140,y+80,b,size=29,w=940);y+=172
body(d,84,y+5,'Conta ilustrativa: se cada uma de seis frentes custasse só R$ 300, separado já seriam R$ 1.800/mês. Na Nyroh, sistema integrado por R$ 1.000/mês. Não é cotação de mercado, é matemática para enxergar a soma.',size=29);footer(d);pages.append(im)
#5 presença conteudo
im,d=page(BEGE);header(d,5);y=eyebrow(d,84,150,'Presença e conteúdo');y=title(d,84,y,'Confiança antes\ndo orçamento.');y+=40
card(d,84,y,520,650);d.text((132,y+42),'Site + Google',font=font('NotoSansDisplay-ExtraBold.ttf',42),fill=TINTA);yy=y+125
for t in ['Site novo ou ajuste do site que já é bom','Página por serviço e região','WhatsApp claro','SEO para Google','GEO para ser indicado nas buscas','Google completo, foto real e avaliações']:yy=bullet(d,132,yy,t,430,size=29)
card(d,636,y,520,650,PRETO,PRETO);d.text((684,y+42),'Social de prova',font=font('NotoSansDisplay-ExtraBold.ttf',42),fill=BRANCO);yy=y+125
for t in ['Ritmo combinado antes de começar','Post, vídeo e stories de prova','Quantidade conforme capacidade','Instalação, bastidor e prova real','Roteiro para você gravar rápido','Quantidade configurável']:yy=bullet(d,684,yy,t,430,True,29)
y+=720;y=body(d,84,y,'Nada de foto inventada fingindo cliente. Prova real da sua empresa, organizada para vender.',size=34);footer(d);pages.append(im)
#6 trafego crm
im,d=page(PRETO);header(d,6,True);y=eyebrow(d,84,150,'Demanda e conversão',True);y=title(d,84,y,'Lead chegando.\nVocê fechando.',True);y+=42
cols=[('Meta Ads','Criativo por dor, público local e conversa qualificada no WhatsApp.'),('Google Ads','Busca de quem já quer orçamento, página certa e medição de contato.'),('CRM + atendimento','Sistema responde e qualifica. Quando esquenta, você é avisado para assumir e fechar.'),('Follow-up','Lead com dono, prazo e próximo passo. Nada esfriando esquecido.')]
for i,(a,b) in enumerate(cols):
 x=84+(i%2)*552; yy=y+(i//2)*430;card(d,x,yy,520,390,CARD,(30,42,56));d.rectangle([x+42,yy+42,x+100,yy+49],fill=VERDE);d.text((x+42,yy+78),a,font=font('NotoSansDisplay-ExtraBold.ttf',42),fill=BRANCO);body(d,x+42,yy+150,b,True,30,430)
y+=900;body(d,84,y,'Verba de anúncio é separada e paga direto na plataforma. Sem medição de conversa e fechamento, não escala.',True,32);footer(d,True);pages.append(im)
#7 30 60 90
im,d=page(BEGE2);header(d,7);y=eyebrow(d,84,150,'Como funciona');y=title(d,84,y,'30, 60, 90 dias.');y+=45
ph=[('30','Base pronta','Acessos oficiais, site, Google, CRM, tracking, oferta e primeiros criativos.'),('60','Demanda rodando','Campanhas testando ângulo, conteúdo de prova, follow-up e leitura de lead.'),('90','Ajuste pelo dinheiro','Mata o que não traz orçamento, reforça vencedor e define próximo plano.')]
for n,a,b in ph:
 card(d,84,y,1072,300,BEGE);d.text((132,y+55),n,font=font('NotoSansDisplay-ExtraBold.ttf',92),fill=AZUL);d.text((340,y+48),a,font=font('NotoSansDisplay-ExtraBold.ttf',46),fill=TINTA);body(d,340,y+122,b,size=32,w=740);y+=335
body(d,84,y+5,'Prazo de cada entrega depende de acesso, material e aprovação. O plano mostra o que está pronto, travado e próximo.',size=30);footer(d);pages.append(im)
#8 cliente faz
im,d=page(BEGE);header(d,8);y=eyebrow(d,84,150,'Sua parte');y=title(d,84,y,'Você entra onde\nsó dono entra.');y+=45
for t in ['Liberar acessos oficiais, sem passar senha','Mandar foto, vídeo e prova real quando pedir','Aprovar conteúdo e oferta','Assumir lead quente e fechar','Informar orçamento, venda e perda','Pagar verba direto na plataforma']:
 card(d,84,y,1072,128);y=bullet(d,132,y+28,t,960,size=33)+28
y+=25;card(d,84,y,1072,230,PRETO,PRETO);d.text((132,y+38),'Suporte',font=font('NotoSansDisplay-ExtraBold.ttf',44),fill=BRANCO);body(d,132,y+105,'Segunda a sábado, das 8h às 18h. Relatório por e-mail, WhatsApp e sistema.',True,31,950);footer(d);pages.append(im)
#9 preco faq
im,d=page(BEGE2);header(d,9);y=eyebrow(d,84,150,'Investimento');y=title(d,84,y,'Claro, sem letra\nmiúda escondida.');y+=40
card(d,84,y,1072,330,PRETO,PRETO);d.text((132,y+42),'Assinatura Nyroh',font=font('NotoSans-Bold.ttf',30),fill=VERDE);d.text((132,y+92),'R$ 1.000/mês',font=font('NotoSansDisplay-ExtraBold.ttf',76),fill=BRANCO);body(d,132,y+195,'Sem fidelidade mínima. Verba fora. Contas e ativos continuam seus. Pagou o mês, usa o mês.',True,30,950);y+=375
card(d,84,y,1072,250,BEGE);d.text((132,y+38),'Começar menor: R$ 380 único',font=font('NotoSansDisplay-ExtraBold.ttf',42),fill=TINTA);body(d,132,y+105,'Escopo fechado antes de pagar: base inicial de site e presença. Social, tráfego, CRM e operação mensal ficam no plano de R$ 1.000.',size=30,w=950);y+=300
faqs=[('Garante resultado?','Não. Ninguém sério garante. O risco que tiramos é contrato preso e peça solta: sem fidelidade, medição aberta e ajuste pelo dinheiro.'),('Preciso passar senha?','Não. Acesso oficial de parceiro, você continua dono das contas.'),('Verba e quantidade?','Verba combinada por região. Conteúdo e ritmo fechados antes de começar, sem surpresa.'),('E se eu cancelar?','Sem fidelidade mínima. Pagou o mês, usa o mês.')]
for a,b in faqs:
 d.text((84,y),a,font=font('NotoSansDisplay-ExtraBold.ttf',36),fill=TINTA);y=body(d,84,y+52,b,size=29)+28
footer(d);pages.append(im)
#10 fechamento
im,d=page(PRETO);header(d,10,True)
logo2=logo.resize((520,291));paste_screen(im,logo2,360,150);d=ImageDraw.Draw(im)
y=eyebrow(d,84,560,'Próximo passo',True);y=title(d,84,y,'Janeiro se constrói\nem dezembro.',True,82);y=body(d,84,y+32,'Na call, a gente olha sua empresa, região, oferta e capacidade. Se fizer sentido, você sai com plano, verba sugerida e data de início.',True,36);y+=55
for t in ['Diagnóstico da presença atual','Frentes certas para seu momento','Verba e meta de conversa','Começo sem fidelidade mínima']:
 y=bullet(d,84,y,t,1000,True,34)
card(d,84,1370,1072,210,VERDE,VERDE);d.text((620,1425),'Chama SISTEMA',font=font('NotoSansDisplay-ExtraBold.ttf',54),fill=PRETO,anchor='ma');d.text((620,1500),'Toque para abrir conversa no Instagram @nyrohtech.',font=font('NotoSans-SemiBold.ttf',28),fill=PRETO,anchor='ma')
footer(d,True);pages.append(im)
for i,im in enumerate(pages,1):im.save(os.path.join(PRE,f'pagina-{i:02d}.png'))
pages[0].save(os.path.join(OUT,'nyroh-plano-1000.pdf'),save_all=True,append_images=pages[1:],resolution=150)
# contact sheet
thumb=[p.resize((310,438)) for p in pages];sheet=Image.new('RGB',(310*5+40,438*2+30),(255,255,255))
for i,t in enumerate(thumb):sheet.paste(t,(10+(i%5)*310,10+(i//5)*438))
sheet.save(os.path.join(PRE,'grade-contato.png'))

pdf=os.path.join(OUT,'nyroh-plano-1000.pdf'); data=open(pdf,'rb').read(); startxref=int(data.rstrip().split(b'startxref')[-1].split()[0]); off=len(data)
objs=[]
objs.append(b'34 0 obj<< /Type /Annot /Subtype /Link /Rect [40.3 83.5 554.9 184.3] /Border [0 0 0] /A << /S /URI /URI (https://ig.me/m/nyrohtech) >> >>endobj\n')
objs.append(b'29 0 obj<< /Resources << /ProcSet [ /PDF /ImageC ] /XObject << /image 28 0 R >> >> /MediaBox [0 0 595.2 841.92] /Contents 30 0 R /Type /Page /Parent 32 0 R /Annots [34 0 R] >>endobj\n')
out=data.rstrip()+b'\n'; offsets={}
for o in objs:
    num=int(o.split()[0]); offsets[num]=len(out); out+=o
xref=len(out); out+=b'xref\n29 1\n%010d 00000 n \n34 1\n%010d 00000 n \n'%(offsets[29],offsets[34])
out+=b'trailer<< /Size 35 /Root 31 0 R /Info 33 0 R /Prev %d >>\nstartxref\n%d\n%%%%EOF\n'%(startxref,xref)
open(pdf,'wb').write(out)
print('ok',len(pages),'link instagram')
