from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
W,H=1240,1754
OUT=os.path.expanduser('~/workspace/your_files/nyroh-plano-1000')
PRE=os.path.join(OUT,'preview'); os.makedirs(PRE,exist_ok=True)
BEGE=(239,232,220); BEGE2=(247,243,236); PRETO=(5,8,13); CARD=(13,20,29)
AZUL=(3,89,161); VERDE=(5,246,138); BRANCO=(255,255,255); TINTA=(17,24,32)
CINZA=(82,94,106); PRATA=(213,214,219); LINHA=(211,203,190)
F='/usr/share/fonts/truetype/noto/'
def font(n,s): return ImageFont.truetype(F+n,s)
def wrap(d,t,f,w):
    lines=[];cur=''
    for x in t.split():
        test=(cur+' '+x).strip()
        if d.textlength(test,font=f)<=w:cur=test
        else:lines.append(cur);cur=x
    if cur:lines.append(cur)
    return lines
def text(d,x,y,t,f,fill,w,lh=None):
    lh=lh or int(f.size*1.3)
    for para in t.split('\n'):
        for ln in wrap(d,para,f,w):
            d.text((x,y),ln,font=f,fill=fill);y+=lh
    return y
def page(bg=BEGE2):
    im=Image.new('RGB',(W,H),bg);return im,ImageDraw.Draw(im)
def header(d,n,dark=False):
    d.rectangle([0,0,W,14],fill=VERDE)
    d.text((84,58),'NYROH',font=font('NotoSans-Black.ttf',30),fill=BRANCO if dark else TINTA)
    d.text((W-84,62),f'{n:02d} / 08',font=font('NotoSans-Bold.ttf',24),fill=VERDE if dark else AZUL,anchor='ra')
def footer(d,dark=False):
    d.text((84,H-72),'@nyrohtech',font=font('NotoSans-SemiBold.ttf',24),fill=PRATA if dark else CINZA)
    d.text((W-84,H-72),'Plano Nyroh',font=font('NotoSans-Regular.ttf',24),fill=PRATA if dark else CINZA,anchor='ra')
def eyebrow(d,x,y,t,dark=False):
    d.rectangle([x,y,x+58,y+7],fill=VERDE)
    d.text((x,y+24),t.upper(),font=font('NotoSans-Bold.ttf',25),fill=VERDE if dark else AZUL)
    return y+74
def title(d,x,y,t,dark=False,size=72):
    return text(d,x,y,t,font('NotoSansDisplay-ExtraBold.ttf',size),BRANCO if dark else TINTA,1072,int(size*1.08))
def body(d,x,y,t,dark=False,size=34,w=1072):
    return text(d,x,y,t,font('NotoSans-Regular.ttf',size),PRATA if dark else CINZA,w,int(size*1.42))
def card(d,x,y,w,h,fill=BRANCO,outline=LINHA):
    d.rounded_rectangle([x,y,x+w,y+h],radius=28,fill=fill,outline=outline,width=2)
def bullet(d,x,y,t,w=980,dark=False,size=31):
    d.rectangle([x,y+15,x+30,y+21],fill=VERDE)
    return text(d,x+52,y,t,font('NotoSans-Regular.ttf',size),PRATA if dark else TINTA,w-52,int(size*1.34))+16
def paste_screen(base,logo,x,y):
    import numpy as np
    a=np.asarray(base.crop((x,y,x+logo.width,y+logo.height))).astype(float)/255
    b=np.asarray(logo).astype(float)/255
    r=1-(1-a)*(1-b)
    base.paste(Image.fromarray((r*255).astype('uint8')),(x,y))

logo_path=os.path.expanduser('~/workspace/nyroh-primeiro-post-jevons-v2/logo-fonte/nyroh-logo-extraida-proposta-black-friday-895x500.png')
logo=Image.open(logo_path).convert('RGB').resize((640,358))
pages=[]

# 1 capa
im,d=page(PRETO)
glow=Image.new('RGB',(W,H),PRETO);gd=ImageDraw.Draw(glow)
gd.ellipse([700,-350,1500,450],fill=(0,45,90));gd.ellipse([-350,1250,350,1950],fill=(0,55,45))
im=Image.blend(im,glow.filter(ImageFilter.GaussianBlur(180)),.75)
paste_screen(im,logo,300,110);d=ImageDraw.Draw(im)
y=eyebrow(d,84,590,'Assinatura mensal',True)
y=title(d,84,y,'Plano Nyroh',True,104)
y=body(d,84,y+30,'Presença, conteúdo, anúncios, atendimento e gestão trabalhando juntos para sua empresa receber mais pedidos de orçamento.',True,37)
card(d,84,1210,1072,300,CARD,(30,42,56))
d.text((132,1275),'R$ 1.000',font=font('NotoSansDisplay-ExtraBold.ttf',90),fill=BRANCO)
d.text((580,1315),'/mês',font=font('NotoSans-Bold.ttf',40),fill=VERDE)
body(d,132,1400,'Sem fidelidade mínima. Verba de anúncio separada.',True,31,950)
footer(d,True);pages.append(im)

# 2 resumo
im,d=page(BEGE2);header(d,2);y=eyebrow(d,84,150,'Resumo do plano')
y=title(d,84,y,'O que está incluso')
y=body(d,84,y+24,'Seis frentes em uma assinatura mensal. Cada uma tem uma função clara na empresa.',size=34);y+=42
items=[
('Site, Google, SEO e GEO','Sua empresa aparece e passa confiança.'),
('Social media','Conteúdo mostra trabalho real e prova.'),
('Meta Ads','Anúncios levam pessoas da região ao WhatsApp.'),
('Google Ads','Você aparece para quem já procura o serviço.'),
('CRM e atendimento','Contatos organizados, resposta e retorno.'),
('Gestão e relatório','Acompanhamento, ajustes e próximo passo.')]
for a,b in items:
    card(d,84,y,1072,154,BEGE);d.rectangle([84,y,98,y+154],fill=VERDE)
    d.text((140,y+24),a,font=font('NotoSansDisplay-ExtraBold.ttf',39),fill=TINTA)
    body(d,140,y+82,b,size=29,w=940);y+=176
footer(d);pages.append(im)

# 3 presença e conteúdo
im,d=page(BEGE);header(d,3);y=eyebrow(d,84,150,'Presença e conteúdo')
y=title(d,84,y,'Para ser encontrado\ne gerar confiança');y+=42
card(d,84,y,520,820)
d.text((132,y+42),'Site e Google',font=font('NotoSansDisplay-ExtraBold.ttf',42),fill=TINTA)
body(d,132,y+108,'O que entregamos',size=27,w=420);yy=y+168
for t in ['Site novo ou melhoria do atual','Páginas por serviço e região','Botão de WhatsApp claro','Perfil do Google organizado','SEO para buscas no Google','Presença nas respostas de busca']:
    yy=bullet(d,132,yy,t,430,size=28)
body(d,132,y+690,'Benefício: cliente encontra, entende e chama com mais confiança.',size=28,w=420)
card(d,636,y,520,820,PRETO,PRETO)
d.text((684,y+42),'Social media',font=font('NotoSansDisplay-ExtraBold.ttf',42),fill=BRANCO)
body(d,684,y+108,'O que entregamos',True,27,420);yy=y+168
for t in ['Posts com prova do trabalho','Vídeos curtos e stories','Roteiros simples para gravar','2 vídeos por semana e stories','Cerca de 1 post por dia']:
    yy=bullet(d,684,yy,t,430,True,28)
body(d,684,y+690,'Benefício: quem visita o perfil vê empresa ativa e trabalho real.',True,28,420)
y+=880;body(d,84,y,'Fotos, vídeos e avaliações reais são usados sempre que a empresa tiver esse material.',size=31)
footer(d);pages.append(im)

# 4 anúncios
im,d=page(PRETO);header(d,4,True);y=eyebrow(d,84,150,'Anúncios',True)
y=title(d,84,y,'Para gerar pedidos\nde orçamento',True);y+=42
cols=[
('Meta Ads','Anúncios no Instagram e Facebook para pessoas da sua região.','Criativos por serviço e dor do cliente. Conversa direcionada ao WhatsApp.'),
('Google Ads','Anúncios para quem pesquisa pelo serviço na sua cidade ou região.','Página certa para cada busca e medição dos contatos recebidos.')]
for i,(a,b,c) in enumerate(cols):
    x=84+i*552;card(d,x,y,520,650,CARD,(30,42,56));d.rectangle([x+42,y+42,x+100,y+49],fill=VERDE)
    d.text((x+42,y+80),a,font=font('NotoSansDisplay-ExtraBold.ttf',44),fill=BRANCO)
    yy=body(d,x+42,y+160,b,True,31,430);body(d,x+42,yy+28,c,True,29,430)
y+=710
card(d,84,y,1072,300,CARD,(30,42,56))
d.text((132,y+42),'Como cuidamos da verba',font=font('NotoSansDisplay-ExtraBold.ttf',42),fill=BRANCO)
body(d,132,y+112,'Testamos anúncios, acompanhamos contatos e orçamento pedido, pausamos o que não funciona e reforçamos o que traz conversa boa. A verba é paga direto na plataforma.',True,31,960)
footer(d,True);pages.append(im)

# 5 CRM gestão
im,d=page(BEGE2);header(d,5);y=eyebrow(d,84,150,'Atendimento e gestão')
y=title(d,84,y,'Para não perder\ncontato no caminho');y+=42
items=[
('CRM organizado','Cada contato com origem, etapa, responsável e próximo passo.'),
('Atendimento e retorno','Respostas preparadas, retorno para quem pediu orçamento e aviso quando o contato estiver pronto para fechar. Suporte de segunda a sábado, das 8h às 18h.'),
('Gestão mensal','Revisão de site, conteúdo, anúncios e contatos para decidir o próximo ajuste.'),
('Relatório claro','Resumo mensal do que foi feito, quantos contatos chegaram, o que funcionou e o que será ajustado.')]
for a,b in items:
    card(d,84,y,1072,220,BEGE);d.rectangle([84,y,98,y+220],fill=VERDE)
    d.text((140,y+34),a,font=font('NotoSansDisplay-ExtraBold.ttf',42),fill=TINTA)
    body(d,140,y+102,b,size=31,w=940);y+=248
body(d,84,y+8,'Você entra principalmente para aprovar, atender contato pronto e fechar a venda.',size=32)
footer(d);pages.append(im)

# 6 como funciona
im,d=page(BEGE);header(d,6);y=eyebrow(d,84,150,'Como funciona')
y=title(d,84,y,'Do início à rotina\nmensal');y+=42
steps=[
('1','Organização inicial','Acessos oficiais, site, Google, perfis, CRM, medição e oferta.'),
('2','Produção','Conteúdo, páginas, criativos e campanhas preparados para começar.'),
('3','Campanhas no ar','Anúncios rodando, contatos chegando e atendimento acompanhado.'),
('4','Ajuste mensal','Leitura dos resultados, troca do que não funciona e plano do próximo mês.')]
for n,a,b in steps:
    card(d,84,y,1072,250);d.text((132,y+58),n,font=font('NotoSansDisplay-ExtraBold.ttf',86),fill=AZUL)
    d.text((285,y+44),a,font=font('NotoSansDisplay-ExtraBold.ttf',44),fill=TINTA)
    body(d,285,y+116,b,size=31,w=790);y+=282
body(d,84,y+8,'O prazo de cada entrega depende de acessos, material da empresa e aprovações.',size=30)
footer(d);pages.append(im)

# 7 cliente e preço
im,d=page(BEGE2);header(d,7);y=eyebrow(d,84,150,'Sua parte e investimento')
y=title(d,84,y,'O que precisamos\nde você');y+=38
for t in ['Liberar acessos oficiais, sem passar senha','Enviar fotos, vídeos e informações da empresa','Aprovar conteúdo, oferta e campanhas','Atender contatos prontos e fechar vendas','Informar orçamento, venda e motivo da perda']:
    card(d,84,y,1072,112);bullet(d,132,y+24,t,960,size=31);y+=136
y+=28;card(d,84,y,1072,330,PRETO,PRETO)
d.text((132,y+40),'Plano Nyroh',font=font('NotoSans-Bold.ttf',30),fill=VERDE)
d.text((132,y+88),'R$ 1.000/mês',font=font('NotoSansDisplay-ExtraBold.ttf',76),fill=BRANCO)
body(d,132,y+190,'Sem fidelidade mínima. Verba de anúncio separada e paga direto na plataforma. Contas e ativos continuam da sua empresa.',True,30,950)
footer(d);pages.append(im)

# 8 FAQ próximo passo
im,d=page(PRETO);header(d,8,True)
paste_screen(im,logo.resize((520,291)),360,130);d=ImageDraw.Draw(im)
y=eyebrow(d,84,500,'Perguntas frequentes',True)
faqs=[
('A verba está inclusa?','Não. Você define o valor e paga direto no Meta ou Google.'),
('Preciso passar senha?','Não. O acesso é oficial e as contas continuam suas.'),
('Existe fidelidade?','Não. A assinatura é mensal, sem fidelidade mínima.'),
('Vocês garantem vendas?','Não prometemos número de vendas. Mostramos contatos, custos e ajustes com clareza.')]
for a,b in faqs:
    d.text((84,y),a,font=font('NotoSansDisplay-ExtraBold.ttf',38),fill=BRANCO)
    y=body(d,84,y+56,b,True,30)+30
y+=10;card(d,84,y,1072,230,VERDE,VERDE)
d.text((620,y+48),'Próximo passo',font=font('NotoSansDisplay-ExtraBold.ttf',54),fill=PRETO,anchor='ma')
d.text((620,y+132),'Chame no Instagram @nyrohtech',font=font('NotoSans-SemiBold.ttf',31),fill=PRETO,anchor='ma')
footer(d,True);pages.append(im)

for i,im in enumerate(pages,1):im.save(os.path.join(PRE,f'pagina-{i:02d}.png'))
for old in range(9,11):
    p=os.path.join(PRE,f'pagina-{old:02d}.png')
    if os.path.exists(p):os.remove(p)
pdf=os.path.join(OUT,'nyroh-plano-1000.pdf')
pages[0].save(pdf,save_all=True,append_images=pages[1:],resolution=150)
thumb=[p.resize((310,438)) for p in pages]
sheet=Image.new('RGB',(310*4+50,438*2+30),(255,255,255))
for i,t in enumerate(thumb):sheet.paste(t,(10+(i%4)*310,10+(i//4)*438))
sheet.save(os.path.join(PRE,'grade-contato.png'))
print('ok',len(pages),pdf)
