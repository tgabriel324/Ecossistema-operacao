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
def footer(d,dark=False):
 d.text((84,H-72),'@nyrohtech',font=font('NotoSans-SemiBold.ttf',24),fill=PRATA if dark else CINZA)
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
('site','Site, Google\nSEO e GEO','Ser encontrado'),
('social','Social media','Mostrar prova'),
('meta','Meta Ads','Gerar conversa'),
('google','Google Ads','Capturar procura'),
('crm','CRM e\natendimento','Não perder contato'),
('gestao','Gestão e\nrelatório','Ajustar todo mês')]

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
 card(d,x,y,332,322,CARD,(31,47,63));icon(d,kind,x+166,y+92,52,VERDE)
 text(d,x+18,y+168,name,font('NotoSansDisplay-ExtraBold.ttf',34),BRANCO,296,40,'center')
 d.text((x+166,y+278),sub,font=font('NotoSans-Regular.ttf',25),fill=PRATA,anchor='ma')
body(d,84,1418,'Sem fidelidade mínima. Verba de anúncio separada.',True,31,1072)
# center last line manually overlay? body left is fine, add green line
d.rectangle([84,1392,220,1400],fill=VERDE);footer(d,True);pages.append(im)

# 2 pecas juntas fluxo
im,d=page(BEGE2);header(d,2);y=eyebrow(d,84,150,'Por que funciona junto')
y=title(d,84,y,'Uma peça alimenta\na próxima');y=body(d,84,y+22,'Não são serviços soltos. Cada frente entrega a pessoa para a etapa seguinte, até o fechamento e o retorno.',size=33);y+=44
flow=[('site','Descoberta','Site, Google e social mostram a empresa.'),('meta','Interesse','Meta e Google Ads trazem quem tem a dor.'),('crm','Conversa','CRM organiza, responde e faz retorno.'),('check','Fechamento','Você recebe contato organizado e fecha.'),('gestao','Retenção','Relatório mostra o que repetir e ajustar.')]
for i,(kind,a,b) in enumerate(flow):
 card(d,84,y,1072,176,BEGE);icon(d,kind,190,y+88,42,AZUL)
 d.text((300,y+34),a,font=font('NotoSansDisplay-ExtraBold.ttf',43),fill=TINTA);body(d,300,y+94,b,size=30,w=760)
 if i<4:
  d.line([190,y+176,190,y+204],fill=VERDE,width=8);d.polygon([(174,y+198),(206,y+198),(190,y+220)],fill=VERDE)
 y+=218
body(d,84,y+2,'Sem uma peça, o caminho quebra e o contato esfria.',size=30)
footer(d);pages.append(im)

# 3 presenca
im,d=page(BEGE);header(d,3);y=eyebrow(d,84,150,'Presença e conteúdo')
y=title(d,84,y,'Ser encontrado\ne gerar confiança');y+=40
for i,(kind,name,items,benefit) in enumerate([
('site','Site, Google\nSEO e GEO',['Site novo ou melhoria do atual','Páginas por serviço e região','Perfil do Google organizado','Botão de WhatsApp claro','SEO e GEO: aparecer no Google e nas respostas de busca'],'Cliente encontra, entende e chama com confiança.'),
('social','Social media',['Cerca de 1 post por dia','2 vídeos por semana e stories','Roteiros simples para gravar','Fotos e trabalho real da empresa','Avaliações e prova quando houver'],'Quem visita o perfil vê empresa ativa.')]):
 x=84+i*552;dark=i==1;card(d,x,y,520,1040,PRETO if dark else BRANCO,PRETO if dark else LINHA);icon(d,kind,x+260,y+105,52,VERDE)
 text(d,x+36,y+190,name,font('NotoSansDisplay-ExtraBold.ttf',42),BRANCO if dark else TINTA,448,50,'center');yy=y+330
 for t in items:yy=bullet(d,x+48,yy,t,424,dark,28)
 body(d,x+48,y+900,benefit,dark,28,424)
footer(d);pages.append(im)

# 4 anuncios
im,d=page(PRETO);header(d,4,True);y=eyebrow(d,84,150,'Anúncios',True);y=title(d,84,y,'Gerar pedidos\nde orçamento',True);y+=42
for i,(kind,name,desc,items) in enumerate([
('meta','Meta Ads','Instagram e Facebook para pessoas da região com a dor que você resolve.',['Criativos por serviço','Conversa no WhatsApp','Teste de ângulos e públicos']),
('google','Google Ads','Para quem já pesquisa pelo serviço na cidade ou região.',['Página certa para cada busca','Medição de contato e orçamento','Ajuste por termo e região'])]):
 x=84+i*552;card(d,x,y,520,780,CARD,(31,47,63));icon(d,kind,x+260,y+105,54,VERDE)
 d.text((x+260,y+190),name,font=font('NotoSansDisplay-ExtraBold.ttf',46),fill=BRANCO,anchor='ma')
 yy=body(d,x+48,y+270,desc,True,30,424);yy+=24
 for t in items:yy=bullet(d,x+48,yy,t,424,True,28)
y+=840;card(d,84,y,1072,320,CARD,(31,47,63));d.text((132,y+40),'Verba sob controle',font=font('NotoSansDisplay-ExtraBold.ttf',42),fill=BRANCO)
body(d,132,y+110,'Você define o valor e paga direto na plataforma. Acompanhamos contato e orçamento pedido, pausamos o que não funciona e reforçamos o que traz conversa boa.',True,31,960)
footer(d,True);pages.append(im)

# 5 CRM gestao
im,d=page(BEGE2);header(d,5);y=eyebrow(d,84,150,'CRM, atendimento e gestão')
y=title(d,84,y,'Não perder contato\nno caminho');y+=40
items=[('users','CRM organizado','Origem, etapa, responsável e próximo passo de cada contato.'),('crm','Atendimento e retorno','Resposta, retorno para orçamento e aviso quando pedir orçamento. Suporte segunda a sábado, 8h às 18h.'),('gear','Gestão mensal','Revisão de site, conteúdo, anúncios e contatos para decidir o ajuste.'),('doc','Relatório claro','O que foi feito, contatos recebidos, o que funcionou e próximo passo.')]
for kind,a,b in items:
 card(d,84,y,1072,238,BEGE);icon(d,kind,190,y+119,42,AZUL);d.text((300,y+34),a,font=font('NotoSansDisplay-ExtraBold.ttf',42),fill=TINTA);body(d,300,y+98,b,size=29,w=760);y+=266
body(d,84,y+6,'Você entra para aprovar, atender quem pediu orçamento e fechar a venda.',size=32);footer(d);pages.append(im)

# 6 onboarding
im,d=page(BEGE);header(d,6);y=eyebrow(d,84,150,'Onboarding')
y=title(d,84,y,'Como a gente\ncomeça');y=body(d,84,y+20,'Acesso pela conta da empresa, sem passar senha. Contas e ativos continuam seus.',size=33);y+=38
steps=[('1','Diagnóstico e acessos','Site, Google, Instagram, Facebook, número de WhatsApp da empresa, contas de anúncio e CRM.'),('2','Base pronta','Oferta, páginas, perfil, medição, CRM e mensagens organizadas.'),('3','Conteúdo e campanhas','Posts, vídeos, criativos, Meta Ads e Google Ads preparados.'),('4','No ar e acompanhando','Contatos chegando, retorno, ajuste e relatório do primeiro ciclo.')]
for n,a,b in steps:
 card(d,84,y,1072,218);d.ellipse([132,y+42,252,y+162],fill=PRETO);d.text((192,y+72),n,font=font('NotoSansDisplay-ExtraBold.ttf',58),fill=VERDE,anchor='ma')
 d.text((300,y+42),a,font=font('NotoSansDisplay-ExtraBold.ttf',43),fill=TINTA);body(d,300,y+108,b,size=30,w=760);y+=242
card(d,84,y+4,1072,156,PRETO,PRETO);icon(d,'lock',190,y+82,40,VERDE);body(d,300,y+40,'Permissão pela conta da empresa, removível quando quiser. Sem senha.',True,30,760)
footer(d);pages.append(im)

# 7 rotina cliente preco
im,d=page(BEGE2);header(d,7);y=eyebrow(d,84,150,'Rotina mensal')
y=title(d,84,y,'O que acontece\ntodo mês');y+=36
for a,b in [('Produzir','Conteúdo, páginas e criativos novos.'),('Anunciar','Meta Ads e Google Ads acompanhados.'),('Atender','Contatos organizados e retorno feito.'),('Ajustar','Relatório, leitura de resultado e próximo passo.')]:
 card(d,84,y,1072,138,BEGE);d.rectangle([84,y,98,y+150],fill=VERDE);d.text((140,y+28),a,font=font('NotoSansDisplay-ExtraBold.ttf',40),fill=TINTA);body(d,420,y+34,b,size=30,w=660);y+=158
y+=14;d.text((84,y),'Sua parte',font=font('NotoSansDisplay-ExtraBold.ttf',44),fill=TINTA);y+=72
for t in ['Enviar fotos, vídeos e informações reais','Aprovar conteúdo, oferta e campanhas','Atender quem pediu orçamento e fechar','Contar orçamento, venda e motivo da perda']:
 y=bullet(d,84,y,t,1072,size=31)
y+=12;card(d,84,y,1072,220,PRETO,PRETO);d.text((132,y+36),'R$ 1.000/mês',font=font('NotoSansDisplay-ExtraBold.ttf',68),fill=BRANCO);body(d,132,y+128,'Sem fidelidade mínima. Verba de anúncio separada.',True,30,950)
footer(d);pages.append(im)

# 8 FAQ CTA
im,d=page(PRETO);header(d,8,True);paste_screen(im,logo.resize((520,291)),360,110);d=ImageDraw.Draw(im)
y=eyebrow(d,84,470,'Perguntas frequentes',True)
for a,b in [('A verba está inclusa?','Não. Você define o valor e paga direto no Meta ou Google.'),('Preciso passar senha?','Não. Acesso pela conta da empresa, contas continuam suas.'),('Existe fidelidade?','Não. Assinatura mensal, sem fidelidade mínima.'),('Vocês garantem vendas?','Não prometemos número de vendas. Mostramos contatos, custos e ajustes com clareza.')]:
 d.text((84,y),a,font=font('NotoSansDisplay-ExtraBold.ttf',38),fill=BRANCO);y=body(d,84,y+56,b,True,30)+28
y+=16;card(d,84,y,1072,250,VERDE,VERDE);d.text((620,y+48),'Próximo passo',font=font('NotoSansDisplay-ExtraBold.ttf',56),fill=PRETO,anchor='ma');d.text((620,y+140),'Chame no Instagram @nyrohtech',font=font('NotoSans-SemiBold.ttf',32),fill=PRETO,anchor='ma')
footer(d,True);pages.append(im)

for i,im in enumerate(pages,1):im.save(os.path.join(PRE,f'pagina-{i:02d}.png'))
pdf=os.path.join(OUT,'nyroh-plano-1000.pdf');pages[0].save(pdf,save_all=True,append_images=pages[1:],resolution=150)
thumb=[p.resize((310,438)) for p in pages];sheet=Image.new('RGB',(310*4+50,438*2+30),(255,255,255))
for i,t in enumerate(thumb):sheet.paste(t,(10+(i%4)*310,10+(i//4)*438))
sheet.save(os.path.join(PRE,'grade-contato.png'));print('ok',len(pages),pdf)
