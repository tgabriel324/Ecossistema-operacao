from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, math
W,H=1240,1754
OUT=os.path.expanduser('~/workspace/your_files/nyroh-plano-1000')
PRE=os.path.join(OUT,'preview');os.makedirs(PRE,exist_ok=True)
BEGE=(239,232,220);BEGE2=(247,243,236);PRETO=(5,8,13);CARD=(13,20,29);CARD2=(18,29,41)
AZUL=(3,89,161);VERDE=(5,246,138);BRANCO=(255,255,255);TINTA=(17,24,32);CINZA=(82,94,106);PRATA=(213,214,219);LINHA=(211,203,190)
F='/usr/share/fonts/truetype/noto/'
def font(n,s):return ImageFont.truetype(F+n,s)
def wrap(d,t,f,w):
 lines=[];cur=''
 for x in t.split():
  test=(cur+' '+x).strip()
  if d.textlength(test,font=f)<=w:cur=test
  else:lines.append(cur);cur=x
 if cur:lines.append(cur)
 return lines
def text(d,x,y,t,f,fill,w,lh=None,align='left'):
 lh=lh or int(f.size*1.3)
 for para in t.split('\n'):
  for ln in wrap(d,para,f,w):
   xx=x if align=='left' else x+w/2
   d.text((xx,y),ln,font=f,fill=fill,anchor='la' if align=='left' else 'ma');y+=lh
 return y
def page(bg=BEGE2):
 im=Image.new('RGB',(W,H),bg);return im,ImageDraw.Draw(im)
def header(d,n,dark=False):
 d.rectangle([0,0,W,14],fill=VERDE);d.text((84,58),'NYROH',font=font('NotoSans-Black.ttf',30),fill=BRANCO if dark else TINTA)
 d.text((W-84,62),f'{n:02d} / 08',font=font('NotoSans-Bold.ttf',24),fill=VERDE if dark else AZUL,anchor='ra')
def footer(d,dark=False,left='@nyrohtech'):
 d.text((84,H-72),left,font=font('NotoSans-SemiBold.ttf',24),fill=PRATA if dark else CINZA)
 d.text((W-84,H-72),'Plano Nyroh  •  R$ 1.000/mês',font=font('NotoSans-Regular.ttf',24),fill=PRATA if dark else CINZA,anchor='ra')
def eyebrow(d,x,y,t,dark=False):
 d.rectangle([x,y,x+58,y+7],fill=VERDE);d.text((x,y+24),t.upper(),font=font('NotoSans-Bold.ttf',25),fill=VERDE if dark else AZUL);return y+74
def title(d,x,y,t,dark=False,size=72):return text(d,x,y,t,font('NotoSansDisplay-ExtraBold.ttf',size),BRANCO if dark else TINTA,1072,int(size*1.08))
def body(d,x,y,t,dark=False,size=34,w=1072):return text(d,x,y,t,font('NotoSans-Regular.ttf',size),PRATA if dark else CINZA,w,int(size*1.42))
def card(d,x,y,w,h,fill=BRANCO,outline=LINHA):d.rounded_rectangle([x,y,x+w,y+h],radius=30,fill=fill,outline=outline,width=2)
def bullet(d,x,y,t,w=980,dark=False,size=31):
 d.rectangle([x,y+15,x+30,y+21],fill=VERDE);return text(d,x+52,y,t,font('NotoSans-Regular.ttf',size),PRATA if dark else TINTA,w-52,int(size*1.34))+16
def paste_screen(base,logo,x,y):
 import numpy as np
 a=np.asarray(base.crop((x,y,x+logo.width,y+logo.height))).astype(float)/255;b=np.asarray(logo).astype(float)/255
 base.paste(Image.fromarray(((1-(1-a)*(1-b))*255).astype('uint8')),(x,y))

def icon(d,kind,cx,cy,s=54,color=VERDE):
 # clean line symbols, s half-size approx
 wdt=max(7,s//7)
 if kind=='site': # globe + pin/search
  d.ellipse([cx-s,cy-s,cx+s,cy+s],outline=color,width=wdt)
  d.ellipse([cx-s//2,cy-s,cx+s//2,cy+s],outline=color,width=max(5,wdt-2))
  d.line([cx-s,cy,cx+s,cy],fill=color,width=max(5,wdt-2))
 elif kind=='social': # camera/play
  d.rounded_rectangle([cx-s,cy-s,cx+s,cy+s],radius=22,outline=color,width=wdt)
  d.ellipse([cx-s//2,cy-s//2,cx+s//2,cy+s//2],outline=color,width=wdt)
  d.ellipse([cx+s//2-8,cy-s+14,cx+s//2+8,cy-s+30],fill=color)
 elif kind=='meta': # megaphone
  d.polygon([(cx-s,cy-18),(cx+20,cy-s),(cx+20,cy+s),(cx-s,cy+18)],outline=color,width=wdt)
  d.line([cx-s+8,cy+18,cx-s+8,cy+s],fill=color,width=wdt)
  d.arc([cx+18,cy-38,cx+s+22,cy+38],-55,55,fill=color,width=wdt)
 elif kind=='google': # G search
  d.arc([cx-s,cy-s,cx+s,cy+s],35,330,fill=color,width=wdt+3)
  d.line([cx+4,cy,cx+s,cy],fill=color,width=wdt+3);d.line([cx+s,cy,cx+s,cy+28],fill=color,width=wdt+3)
 elif kind=='crm': # chat + person
  d.rounded_rectangle([cx-s,cy-s+8,cx+s,cy+s-18],radius=24,outline=color,width=wdt)
  d.polygon([(cx-18,cy+s-18),(cx-18,cy+s+16),(cx+22,cy+s-18)],fill=color)
  d.ellipse([cx-34,cy-28,cx-8,cy-2],fill=color);d.line([cx+10,cy-18,cx+36,cy-18],fill=color,width=wdt);d.line([cx+10,cy+8,cx+36,cy+8],fill=color,width=wdt)
 elif kind=='gestao': # chart
  d.line([cx-s,cy+s,cx+s,cy+s],fill=color,width=wdt);d.line([cx-s,cy+s,cx-s,cy-s],fill=color,width=wdt)
  pts=[(cx-s+18,cy+28),(cx-18,cy-2),(cx+14,cy+14),(cx+s-8,cy-s+8)]
  d.line(pts,fill=color,width=wdt+2,joint='curve')
  for x,y in pts:d.ellipse([x-9,y-9,x+9,y+9],fill=color)
 elif kind=='check':
  d.ellipse([cx-s,cy-s,cx+s,cy+s],outline=color,width=wdt);d.line([(cx-28,cy),(cx-6,cy+24),(cx+34,cy-28)],fill=color,width=wdt+3,joint='curve')
 elif kind=='users':
  d.ellipse([cx-42,cy-42,cx-6,cy-6],outline=color,width=wdt);d.arc([cx-58,cy-2,cx+10,cy+58],180,360,fill=color,width=wdt)
  d.ellipse([cx+12,cy-34,cx+44,cy-2],outline=color,width=wdt);d.arc([cx+2,cy+2,cx+58,cy+52],180,360,fill=color,width=wdt)
 elif kind=='gear':
  import math
  for a in range(0,360,45):
   r=math.radians(a);d.line([cx+34*math.cos(r),cy+34*math.sin(r),cx+52*math.cos(r),cy+52*math.sin(r)],fill=color,width=wdt+3)
  d.ellipse([cx-34,cy-34,cx+34,cy+34],outline=color,width=wdt);d.ellipse([cx-12,cy-12,cx+12,cy+12],outline=color,width=wdt)
 elif kind=='doc':
  d.rounded_rectangle([cx-38,cy-54,cx+38,cy+54],radius=10,outline=color,width=wdt)
  for yy in [-26,0,26]:d.line([cx-20,cy+yy,cx+20,cy+yy],fill=color,width=wdt)
 elif kind=='lock':
  d.rounded_rectangle([cx-42,cy-8,cx+42,cy+52],radius=14,outline=color,width=wdt)
  d.arc([cx-30,cy-52,cx+30,cy+22],180,360,fill=color,width=wdt);d.line([cx-30,cy-15,cx-30,cy-8],fill=color,width=wdt);d.line([cx+30,cy-15,cx+30,cy-8],fill=color,width=wdt);d.ellipse([cx-9,cy+14,cx+9,cy+32],fill=color)

logo_path=os.path.expanduser('~/workspace/nyroh-primeiro-post-jevons-v2/logo-fonte/nyroh-logo-extraida-proposta-black-friday-895x500.png')
logo=Image.open(logo_path).convert('RGB')
pages=[]
fronts=[
('site','Aparecer quando\nprocuram você','Site, Google, SEO e GEO'),
('social','Mostrar seu trabalho\ntodo dia','Social media'),
('meta','Anunciar para quem\nprecisa de você','Meta Ads'),
('google','Aparecer para quem\njá quer comprar','Google Ads'),
('crm','Responder e não\nperder cliente','CRM e atendimento'),
('gestao','Cuidar e mostrar\no resultado','Gestão e relatório')]

# 1 capa simbolos
im,d=page(PRETO);glow=Image.new('RGB',(W,H),PRETO);gd=ImageDraw.Draw(glow)
gd.ellipse([680,-380,1520,460],fill=(0,45,90));gd.ellipse([-380,1220,360,1960],fill=(0,55,45))
im=Image.blend(im,glow.filter(ImageFilter.GaussianBlur(180)),.78);paste_screen(im,logo.resize((500,279)),370,58);d=ImageDraw.Draw(im)
d.text((620,365),'PLANO NYROH',font=font('NotoSans-Bold.ttf',30),fill=VERDE,anchor='ma')
d.text((620,408),'R$ 1.000',font=font('NotoSansDisplay-ExtraBold.ttf',118),fill=BRANCO,anchor='ma')
d.text((620,542),'/mês  •  tudo isto dentro',font=font('NotoSans-SemiBold.ttf',36),fill=PRATA,anchor='ma')
# grid 3x2
for i,(kind,name,sub) in enumerate(fronts):
 x=84+(i%3)*364;y=650+(i//3)*360
 card(d,x,y,332,322,CARD,(31,47,63));icon(d,kind,x+166,y+82,48,VERDE)
 text(d,x+14,y+150,name,font('NotoSansDisplay-ExtraBold.ttf',32),BRANCO,304,38,'center')
 d.text((x+166,y+282),sub,font=font('NotoSans-Regular.ttf',21),fill=PRATA,anchor='ma')
body(d,84,1418,'Sem fidelidade mínima. Verba de anúncio separada.',True,31,1072)
# center last line manually overlay? body left is fine, add green line
d.rectangle([84,1392,220,1400],fill=VERDE);footer(d,True);pages.append(im)

# 2 pecas juntas fluxo
im,d=page(BEGE2);header(d,2);y=eyebrow(d,84,150,'Como funciona')
y=title(d,84,y,'Tudo trabalhando junto\npara trazer cliente');y=body(d,84,y+22,'Uma parte ajuda a outra. O cliente encontra sua empresa, pede orçamento, recebe resposta e você fecha.',size=33);y+=44
flow=[('site','Cliente encontra sua empresa','Site, Google e redes sociais mostram o que você faz.'),('meta','Cliente pede orçamento','Anúncios ajudam a trazer quem precisa do seu serviço.'),('crm','A gente faz o retorno','Resposta e aviso para você, com a lista de clientes organizada.'),('check','Você recebe para fechar','Contato organizado, com nome e o que ele quer.'),('gestao','Você vê o que deu certo','Relatório simples mostra o que repetir e melhorar.')]
for i,(kind,a,b) in enumerate(flow):
 card(d,84,y,1072,176,BEGE);icon(d,kind,190,y+88,42,AZUL)
 d.text((300,y+34),a,font=font('NotoSansDisplay-ExtraBold.ttf',43),fill=TINTA);body(d,300,y+94,b,size=30,w=760)
 if i<4:
  d.line([190,y+176,190,y+204],fill=VERDE,width=8);d.polygon([(174,y+198),(206,y+198),(190,y+220)],fill=VERDE)
 y+=218
body(d,84,y+2,'Se uma parte falha, o cliente pode desistir no caminho.',size=30)
footer(d);pages.append(im)

# 3 presenca
im,d=page(BEGE);header(d,3);y=eyebrow(d,84,150,'Para cliente encontrar e confiar')
y=title(d,84,y,'Fácil de achar.\nFácil de confiar.');y+=40
for i,(kind,name,tech,items,benefit) in enumerate([
('site','Aparecer quando\nprocuram você','Site, Google, SEO e GEO',['Página clara do seu serviço','Telefone e botão de WhatsApp','Endereço e região atendida','Perfil do Google arrumado','Páginas dos principais serviços e cidades'],'Cliente entende rápido e chama com confiança.'),
('social','Mostrar seu trabalho\ntodo dia','Social media',['Cerca de 1 post por dia','2 vídeos por semana e stories','Ideias simples para você gravar','Fotos do trabalho de verdade','Avaliações de clientes, quando houver'],'Quem visita seu perfil vê empresa trabalhando.')]):
 x=84+i*552;dark=i==1;card(d,x,y,520,1040,PRETO if dark else BRANCO,PRETO if dark else LINHA);icon(d,kind,x+260,y+92,48,VERDE)
 text(d,x+30,y+162,name,font('NotoSansDisplay-ExtraBold.ttf',40),BRANCO if dark else TINTA,460,48,'center')
 d.text((x+260,y+278),tech,font=font('NotoSans-Regular.ttf',23),fill=PRATA if dark else CINZA,anchor='ma');yy=y+340
 for t in items:yy=bullet(d,x+48,yy,t,424,dark,28)
 body(d,x+48,y+900,benefit,dark,28,424)
footer(d);pages.append(im)

# 4 anuncios
im,d=page(PRETO);header(d,4,True);y=eyebrow(d,84,150,'Para trazer pedido de orçamento',True);y=title(d,84,y,'Anunciar para quem\nprecisa de você',True);y+=42
for i,(kind,name,tech,desc,items) in enumerate([
('meta','Mostrar sua oferta\nna sua região','Meta Ads • Instagram e Facebook','Sua empresa aparece para pessoas perto de você que precisam do serviço.',['Anúncio de cada serviço','Botão direto para WhatsApp','Testamos o que traz cliente melhor']),
('google','Aparecer quando o\ncliente procura','Google Ads','Quando alguém pesquisa seu serviço na cidade, sua empresa aparece.',['Página certa para cada procura','Contamos ligação e pedido','Ajustamos cidade e palavra'])]):
 x=84+i*552;card(d,x,y,520,780,CARD,(31,47,63));icon(d,kind,x+260,y+92,48,VERDE)
 text(d,x+30,y+162,name,font('NotoSansDisplay-ExtraBold.ttf',40),BRANCO,460,48,'center')
 d.text((x+260,y+278),tech,font=font('NotoSans-Regular.ttf',23),fill=PRATA,anchor='ma')
 yy=body(d,x+48,y+330,desc,True,30,424);yy+=24
 for t in items:yy=bullet(d,x+48,yy,t,424,True,28)
y+=840;card(d,84,y,1072,320,CARD,(31,47,63));d.text((132,y+40),'Verba sob controle',font=font('NotoSansDisplay-ExtraBold.ttf',42),fill=BRANCO)
body(d,132,y+110,'Você escolhe quanto investir e paga direto no Instagram, Facebook ou Google. A gente acompanha os pedidos, para o anúncio ruim e reforça o que traz cliente bom.',True,31,960)
footer(d,True);pages.append(im)

# 5 CRM gestao
im,d=page(BEGE2);header(d,5);y=eyebrow(d,84,150,'Para não perder cliente')
y=title(d,84,y,'Responder, acompanhar\ne mostrar resultado');y+=40
items=[('users','Todos os clientes organizados','Nome, telefone, de onde veio e próximo passo. Isso é o CRM.'),('crm','Responder e fazer retorno','Cliente chamou, a gente responde e faz retorno do orçamento. Atendimento segunda a sábado, 8h às 18h.'),('gear','A gente cuida todo mês','Olhamos página, posts, anúncios e clientes para melhorar. Isso é a gestão.'),('doc','Você vê o resultado','Relatório simples: o que foi feito, quantos chamaram e próximo passo.')]
for kind,a,b in items:
 card(d,84,y,1072,238,BEGE);icon(d,kind,190,y+119,42,AZUL);d.text((300,y+34),a,font=font('NotoSansDisplay-ExtraBold.ttf',42),fill=TINTA);body(d,300,y+98,b,size=29,w=760);y+=266
body(d,84,y+6,'Você entra para aprovar, falar com quem quer comprar e fechar.',size=32);footer(d);pages.append(im)

# 6 onboarding
im,d=page(BEGE);header(d,6);y=eyebrow(d,84,150,'Primeiros passos')
y=title(d,84,y,'Como a gente\ncomeça');y=body(d,84,y+20,'Você libera o acesso pela conta da empresa, sem passar senha. Tudo continua seu. ',size=33);y+=38
steps=[('1','Conhecer sua empresa','Entendemos serviço, cidade, preço e cliente ideal. Você libera Google, Instagram e Facebook.'),('2','Arrumar a casa','Página, perfil, WhatsApp, lista de clientes e mensagens prontas.'),('3','Colocar para funcionar','Posts, vídeos e anúncios no Instagram, Facebook e Google.'),('4','Acompanhar os clientes','Pedidos chegando, retorno feito, ajuste e relatório simples.')]
for n,a,b in steps:
 card(d,84,y,1072,218);d.ellipse([132,y+42,252,y+162],fill=PRETO);d.text((192,y+72),n,font=font('NotoSansDisplay-ExtraBold.ttf',58),fill=VERDE,anchor='ma')
 d.text((300,y+42),a,font=font('NotoSansDisplay-ExtraBold.ttf',43),fill=TINTA);body(d,300,y+108,b,size=30,w=760);y+=242
card(d,84,y+4,1072,156,PRETO,PRETO);icon(d,'lock',190,y+82,40,VERDE);body(d,300,y+40,'Você pode tirar nosso acesso quando quiser. Sem passar senha.',True,30,760)
footer(d);pages.append(im)

# 7 rotina cliente preco
im,d=page(BEGE2);header(d,7);y=eyebrow(d,84,150,'Rotina mensal')
y=title(d,84,y,'O que acontece\ntodo mês');y+=36
for a,b in [('Mostrar trabalho','Posts, vídeos e páginas novas.'),('Buscar pedidos','Anúncios acompanhados todo mês.'),('Responder cliente','Contatos organizados e retorno acompanhado.'),('Melhorar','Relatório simples e próximo passo.')]:
 card(d,84,y,1072,138,BEGE);d.rectangle([84,y,98,y+138],fill=VERDE);d.text((140,y+28),a,font=font('NotoSansDisplay-ExtraBold.ttf',38),fill=TINTA);body(d,570,y+34,b,size=29,w=540);y+=158
y+=14;d.text((84,y),'Sua parte',font=font('NotoSansDisplay-ExtraBold.ttf',44),fill=TINTA);y+=72
for t in ['Enviar fotos e vídeos do seu trabalho','Aprovar posts, oferta e anúncios','Falar com quem quer comprar e fechar','Contar quem comprou e quem não comprou']:
 y=bullet(d,84,y,t,1072,size=31)
y+=12;card(d,84,y,1072,220,PRETO,PRETO);d.text((132,y+36),'R$ 1.000/mês',font=font('NotoSansDisplay-ExtraBold.ttf',68),fill=BRANCO);body(d,132,y+128,'Sem fidelidade mínima. Verba de anúncio separada.',True,30,950)
footer(d);pages.append(im)

# 8 FAQ CTA
im,d=page(PRETO);header(d,8,True);paste_screen(im,logo.resize((520,291)),360,110);d=ImageDraw.Draw(im)
y=eyebrow(d,84,470,'Perguntas frequentes',True)
for a,b in [('O dinheiro do anúncio está incluso?','Não. Você escolhe o valor e paga direto no Instagram, Facebook ou Google.'),('Preciso passar minha senha?','Não. Você libera o acesso pela sua conta e pode tirar quando quiser.'),('Sou obrigado a ficar vários meses?','Não. É mensal, sem fidelidade mínima.'),('Vocês garantem que vou vender?','Não prometemos número de vendas. Mostramos quantos chamaram, quanto custou e o que vamos melhorar.')]:
 d.text((84,y),a,font=font('NotoSansDisplay-ExtraBold.ttf',38),fill=BRANCO);y=body(d,84,y+56,b,True,30)+28
y+=16;cta_y=y;card(d,84,y,1072,250,VERDE,VERDE);d.text((620,y+42),'Próximo passo',font=font('NotoSansDisplay-ExtraBold.ttf',56),fill=PRETO,anchor='ma');d.text((620,y+128),'Toque para chamar no WhatsApp',font=font('NotoSans-SemiBold.ttf',34),fill=PRETO,anchor='ma');d.text((620,y+184),'+55 00 90000-0000',font=font('NotoSans-Bold.ttf',30),fill=PRETO,anchor='ma')
footer(d,True,'NYROH');pages.append(im)

for i,im in enumerate(pages,1):im.save(os.path.join(PRE,f'pagina-{i:02d}.png'))
pdf=os.path.join(OUT,'nyroh-plano-1000.pdf');pages[0].save(pdf,save_all=True,append_images=pages[1:],resolution=150)
# CTA final clicável para o WhatsApp informado por Thomas.
import sys
sys.path.insert(0,'/tmp/nyroh-pdf-libs')
from pypdf import PdfReader,PdfWriter
from pypdf.annotations import Link
from pypdf.generic import NameObject,NumberObject
wa_url='https://wa.me/SEU_NUMERO?text=Ol%C3%A1%21%20Quero%20saber%20mais%20sobre%20o%20plano%20Nyroh%20de%20R%24%201.000%2Fm%C3%AAs.'
reader=PdfReader(pdf);writer=PdfWriter()
for p in reader.pages:writer.add_page(p)
scale=595.2/W
rect=(84*scale,841.92-(cta_y+250)*scale,(84+1072)*scale,841.92-cta_y*scale)
link=Link(rect=rect,url=wa_url)
link[NameObject('/Border')]=writer._add_object(__import__('pypdf.generic',fromlist=['ArrayObject']).ArrayObject([NumberObject(0),NumberObject(0),NumberObject(0)]))
writer.add_annotation(page_number=len(pages)-1,annotation=link)
tmp_pdf=pdf+'.tmp'
with open(tmp_pdf,'wb') as fh:writer.write(fh)
os.replace(tmp_pdf,pdf)
print('cta_y',cta_y,'rect',rect,'url',wa_url)
thumb=[p.resize((310,438)) for p in pages];sheet=Image.new('RGB',(310*4+50,438*2+30),(255,255,255))
for i,t in enumerate(thumb):sheet.paste(t,(10+(i%4)*310,10+(i//4)*438))
sheet.save(os.path.join(PRE,'grade-contato.png'));print('ok',len(pages),pdf)
