#!/usr/bin/env python3
import os, subprocess, html
BASE = os.path.dirname(os.path.abspath(__file__))
CHROME = os.path.expanduser("~/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome")

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Noto Sans','DejaVu Sans',sans-serif;background:#F4EFE8;color:#1C1E22;width:1600px;height:1000px;overflow:hidden}
.app{display:flex;height:1000px}
.side{width:250px;background:#1C1E22;color:#F7F2EA;padding:36px 28px;display:flex;flex-direction:column}
.logo{font-size:34px;font-weight:800;letter-spacing:.5px}
.logo span{color:#FF5A3C}
.tag{font-size:13px;color:#B9B2A6;margin:6px 0 42px}
.nav div{padding:13px 16px;border-radius:12px;font-size:16px;color:#D8D2C7;margin-bottom:6px}
.nav .on{background:#FF5A3C;color:white;font-weight:700}
.side .foot{margin-top:auto;font-size:13px;color:#B9B2A6;line-height:1.6;border-top:1px solid #34373D;padding-top:18px}
.main{flex:1;padding:42px 52px}
.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:26px}
.crumb{font-size:14px;color:#8A8174;font-weight:600;letter-spacing:1.5px;text-transform:uppercase}
.badge{background:#FFE3DB;color:#C23A20;font-weight:700;font-size:13px;padding:8px 16px;border-radius:999px}
h1{font-size:52px;font-weight:800;letter-spacing:-1px}
.sub{font-size:19px;color:#6E6659;margin:8px 0 34px}
.hero{background:white;border-radius:26px;padding:38px 44px;display:flex;justify-content:space-between;align-items:center;box-shadow:0 10px 34px rgba(28,30,34,.07);margin-bottom:26px}
.hero .lab{font-size:15px;color:#8A8174;font-weight:700;letter-spacing:1.5px;text-transform:uppercase}
.hero .big{font-size:96px;font-weight:800;letter-spacing:-3px;line-height:1.05}
.hero .big em{font-style:normal;color:#FF5A3C}
.hero .note{font-size:18px;color:#6E6659;margin-top:6px}
.btn{background:#FF5A3C;color:white;font-size:21px;font-weight:800;padding:24px 40px;border-radius:18px;white-space:nowrap}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:22px}
.card{background:white;border-radius:22px;padding:28px;box-shadow:0 8px 26px rgba(28,30,34,.06)}
.card .lab{font-size:13px;color:#8A8174;font-weight:700;letter-spacing:1.4px;text-transform:uppercase;margin-bottom:10px}
.card .num{font-size:54px;font-weight:800;letter-spacing:-1.5px}
.card .txt{font-size:16px;color:#6E6659;line-height:1.5;margin-top:8px}
.list{margin-top:26px;background:white;border-radius:22px;padding:14px 30px;box-shadow:0 8px 26px rgba(28,30,34,.06)}
.row{display:flex;justify-content:space-between;align-items:center;padding:19px 0;border-bottom:1px solid #EFE9DF;font-size:18px}
.row:last-child{border-bottom:none}
.row b{font-size:19px}
.row .who{color:#6E6659;font-size:16px;margin-top:3px}
.pill{font-size:14px;font-weight:800;padding:8px 16px;border-radius:999px;background:#F4EFE8;color:#6E6659;white-space:nowrap}
.pill.hot{background:#FF5A3C;color:white}
.pill.warn{background:#FFE9C9;color:#9A6200}
.pill.dark{background:#1C1E22;color:white}
.bar{height:12px;background:#EFE9DF;border-radius:999px;margin-top:16px;overflow:hidden}
.bar i{display:block;height:100%;background:#FF5A3C;border-radius:999px}
.chat{background:white;border-radius:22px;padding:30px;box-shadow:0 8px 26px rgba(28,30,34,.06)}
.msg{max-width:78%;padding:18px 22px;border-radius:20px;font-size:18px;line-height:1.5;margin-bottom:16px}
.msg.them{background:#F4EFE8;border-bottom-left-radius:6px}
.msg.us{background:#1C1E22;color:white;margin-left:auto;border-bottom-right-radius:6px}
.msg small{display:block;font-size:13px;opacity:.65;margin-top:8px}
.two{display:grid;grid-template-columns:1.35fr 1fr;gap:22px}
"""

NAV = ["Hoje","Disparo","Inbox","Produção","Venda","Clientes","Agentes","Financeiro","Variáveis"]

def page(active, crumb, title, sub, hero_lab, hero_big, hero_note, btn, body):
    nav = "".join(f'<div class="{"on" if n==active else ""}">{n}</div>' for n in NAV)
    return f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><style>{CSS}</style></head>
<body><div class="app">
<aside class="side"><div class="logo">NYROH<span>.</span></div><div class="tag">Sistema de operação</div>
<nav class="nav">{nav}</nav>
<div class="foot">Suporte seg a sáb<br>8h às 18h<br>Exemplo marcado</div></aside>
<main class="main">
<div class="top"><div class="crumb">{crumb}</div><div class="badge">EXEMPLO</div></div>
<h1>{title}</h1><p class="sub">{sub}</p>
<section class="hero"><div><div class="lab">{hero_lab}</div><div class="big">{hero_big}</div><div class="note">{hero_note}</div></div><div class="btn">{btn}</div></section>
{body}
</main></div></body></html>"""

def cards(items):
    inner = "".join(f'<div class="card"><div class="lab">{a}</div><div class="num">{b}</div><div class="txt">{c}</div></div>' for a,b,c in items)
    return f'<div class="grid">{inner}</div>'

def rows(items):
    inner = "".join(f'<div class="row"><div><b>{a}</b><div class="who">{b}</div></div><div class="pill {d}">{c}</div></div>' for a,b,c,d in items)
    return f'<div class="list">{inner}</div>'

SCREENS = []

SCREENS.append(("01-decisao-thomas.png", page("Hoje","Hoje de Thomas","Decisão de hoje","Só o que depende de você. O resto a máquina toca e prova.",
"Quentes esperando você","<em>3</em>","Exemplo: preço, objeção e exceção prontos para decidir","Decidir agora",
cards([("Caixa do mês","R$ 12 mil","Exemplo de mensalidades ativas"),("Fogo","1","Janela vencendo hoje"),("Só confirmar","5","Aprovações curtas na fila")]) +
rows([("Cliente quente pediu preço","Exemplo, call pronta com dois horários","AGORA","hot"),("Objeção de orçamento","Exemplo, resposta preparada para aprovar","CONFIRMAR","warn")]))))

SCREENS.append(("02-vitor-disparo.png", page("Disparo","Área do Vitor","Disparo","Lote, BM, número e limite em número grande. Sem ruído.",
"Leads no lote aprovado","<em>1.000</em>","Exemplo: película e refrigeração, El Niño 2027","Liberar lote aprovado",
cards([("BM","Saudável","Exemplo de status conferido"),("Limite do dia","2.000","Exemplo configurável"),("Bloqueios","0","Nenhum lote travado")]) +
rows([("Lote refrigeração BH","Exemplo, WhatsApp validado","PRONTO","dark"),("Lote película BH","Exemplo, aguardando aprovação","AGUARDA","warn")]))))

SCREENS.append(("03-inbox-classificacao.png", page("Inbox","Inbox única","Inbox e classificação","Conversa exata, hora, remetente e janela visível.",
"Janela aberta","<em>18h</em>","Exemplo: tempo restante antes de vencer","Responder no padrão",
'<div class="two"><div class="chat">'
'<div class="msg them">Oi, sou eu que cuido aqui. Pode mandar a proposta.<small>Exemplo, cliente, 10h42</small></div>'
'<div class="msg us">Perfeito. Te mando agora e já deixo dois horários de call.<small>Exemplo, Nyroh, 10h44</small></div>'
'</div><div class="card"><div class="lab">Classificação</div><div class="num">Fila B</div><div class="txt">Confirmou ser responsável. Próximo passo: proposta forte de R$ 1.000, sem promessa de resultado.</div></div></div>')))

SCREENS.append(("04-producao-premium.png", page("Produção","Produção premium","Produção","Identidade real provada, imagem primeiro e QA antes de enviar.",
"Peças no QA","<em>4</em>","Exemplo: PDF, site e criativo com auditor diferente","Passar pelo QA",
cards([("Identidade provada","100%","Logo, foto e cor da fonte real"),("Site prêmio","12+","Seções mínimas, exemplo"),("Auditor","OK","Diferente de quem produziu")]) +
rows([("PDF diagnóstico","Exemplo, identidade do cliente aplicada","QA","warn"),("Site direto","Exemplo, foto real, sem preço na página","PRONTO","dark")]))))

SCREENS.append(("05-venda-fechamento.png", page("Venda","Venda e fechamento","Fechamento","Call curta, preço na mesa e decisão registrada.",
"Assinatura mensal","R$ <em>1.000</em>","Sem fidelidade. Downsell de R$ 380 se não fechar","Fechar na call",
cards([("Calls hoje","3","Exemplo com horário marcado"),("Propostas abertas","7","Exemplo em follow-up"),("Downsell","R$ 380","Pagamento único, escopo fechado")]) +
rows([("Call refrigeração","Exemplo, projeção com número do cliente","HOJE 15H","hot"),("Call película","Exemplo, objeção preparada","AMANHÃ","")]))))

SCREENS.append(("06-onboarding.png", page("Clientes","Onboarding","Onboarding em 48h","Acesso, perfil, site, social, pixel e CRM com prova.",
"Checklist concluído","<em>8</em> de 10","Exemplo: faltam pixel e verba aprovada","Concluir onboarding",
cards([("Google","Pronto","Perfil conferido"),("CRM","Ativo","Cliente logado, exemplo"),("Tráfego","Aguarda","Verba aprovada pelo dono")]) +
'<div class="list"><div class="row"><div><b>Progresso do cliente exemplo</b><div class="who">Cada item com dono, prazo e prova gravada</div><div class="bar"><i style="width:80%"></i></div></div><div class="pill dark">80%</div></div></div>')))

SCREENS.append(("07-entrega-mensal.png", page("Clientes","Entrega mensal","Entrega do mês","R$ 1.000 para entregar resultado, escopo configurável.",
"Entregáveis no mês","<em>9</em>","Exemplo: presença local, social, tráfego e CRM","Ver relatório",
cards([("Social","38 posts","Exemplo: 1 por dia, 2 vídeos por semana"),("Google e Meta","Ativos","Verba fora, gestão inclusa"),("Reativação","42","Exemplo de base antiga chamada")]) +
rows([("Relatório de dinheiro","E-mail, WhatsApp e sistema","ENVIADO","dark"),("Feedback do cliente","Exemplo registrado na ficha","NOVO","warn")]))))

SCREENS.append(("08-cliente-crm-ia-quente.png", page("Clientes","CRM do cliente","Seus leads","IA atende, qualifica e avisa quando esquentar.",
"Lead quente agora","<em>1</em>","Exemplo: dono assume a conversa no WhatsApp","Assumir no WhatsApp",
'<div class="two"><div class="chat">'
'<div class="msg them">Preciso de instalação essa semana. Qual o valor?<small>Exemplo, lead, agora</small></div>'
'<div class="msg us">Já te passo. Me confirma bairro e aparelho?<small>Exemplo, IA Nyroh, agora</small></div>'
'</div><div class="card"><div class="lab">Aviso ao dono</div><div class="num">Quente</div><div class="txt">Preço e urgência detectados. IA nunca finge ser humano. Você assume daqui.</div></div></div>')))

SCREENS.append(("09-agentes.png", page("Agentes","Agentes operando","Agentes","Cada agente com área, fila, trava, custo e auditoria.",
"Agentes ativos","<em>7</em>","Exemplo: tráfego, cliente, social, SEO GEO e QA","Aprovar regra",
cards([("Gestor de tráfego","OK","Ciclo diário e semanal ativo"),("Gestor de cliente","OK","Follow-up supervisionado"),("Erros hoje","0","Feedback vira peça testada")]) +
rows([("Regra nova proposta","Exemplo aguardando auditor diferente","APROVAR","warn"),("Peça criada por feedback","Exemplo em teste controlado","EM TESTE","dark")]))))

SCREENS.append(("10-financeiro.png", page("Financeiro","Financeiro","Dinheiro","Mensalidade, vencimento, atraso, margem e LTV.",
"Receita recorrente","R$ <em>12 mil</em>","Exemplo: 12 clientes de R$ 1.000","Cobrar vencidos",
cards([("Vencendo hoje","2","Exemplo Pix, cartão e boleto"),("Atrasados","1","Não pagou, pausa no fim do mês pago"),("LTV médio","6 meses","Exemplo de retenção")]) +
rows([("Cliente exemplo refrigeração","Vence hoje, Pix preparado","COBRAR","hot"),("Cliente exemplo película","Pago, comprovante gravado","PAGO","dark")]))))

SCREENS.append(("11-variaveis-scripts-precos.png", page("Variáveis","Variáveis e versões","Scripts e preços","Dado editável com versão, teste, aprovação e histórico.",
"Preço vigente","R$ <em>1.000</em>","Exemplo: versão 3, aprovada por Thomas","Propor rascunho",
cards([("Camadas","3","Mãe, nicho e cliente"),("Em teste","2","Exemplo controlado"),("Histórico","Imutável","Voltar atrás cria versão nova")]) +
rows([("Script de proposta fila B","Exemplo, camada nicho refrigeração","VIGENTE","dark"),("Preço downsell R$ 380","Exemplo, pagamento único","VIGENTE","dark")]))))

SCREENS.append(("12-nicho-elnino-2027.png", page("Hoje","Nicho película e refrigeração","El Niño 2027","Oferta dos dois nichos primeiros, calor e agenda cheia.",
"Meta por 1.000 disparos","<em>1</em> cliente","Exemplo: R$ 1.000 por mês vale mais que 2 sites","Abrir oferta do nicho",
cards([("Película solar","Calor","Dor: casa quente, conta alta"),("Refrigeração","Urgência","Dor: emergência e manutenção"),("Suporte","Seg a sáb","8h às 18h, grave fora disso")]) +
rows([("Mensagem do nicho","Exemplo editável na camada nicho","VIGENTE","dark"),("Projeção sem promessa","Número do cliente, rotulado projeção","OK","")]))))

for name, doc in SCREENS:
    html_path = os.path.join(BASE, name.replace(".png", ".html"))
    png_path = os.path.join(BASE, name)
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(doc)
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-sandbox",
                    "--window-size=1600,1000", "--hide-scrollbars",
                    f"--screenshot={png_path}", f"file://{html_path}"],
                   check=True, capture_output=True)
    os.remove(html_path)
    print(name, os.path.getsize(png_path))
print("total", len(SCREENS))
