#!/usr/bin/env python3
"""Trava executável pré-envio DataStorm. Correção vira código, não anotação.
Uso:
  python3 qa_gate.py texto --fila B --empresa "X" --nota 5 --nicho "oficina" --arquivo msg.txt
  python3 qa_gate.py site --manifesto cliente.json
  python3 qa_gate.py crm --arquivo ~/workspace/crm-ligacoes-menino/leads.json --esperado 9
  python3 qa_gate.py decisao
  python3 qa_gate.py ciclo --arquivo ciclo.json
Sai 1 e lista motivos quando reprova. Nada envia se reprovar.
"""
import argparse, json, re, sys, unicodedata
from datetime import datetime, timedelta, time as dtime
from pathlib import Path
from urllib.parse import urlparse

BASE = Path(__file__).resolve().parent
VIGIA = Path.home() / "workspace/goals/datastorm-lead-pipeline-and-seo-pdfs/crons/minutely/redigido@example.com"

def is_url(v):
    if not isinstance(v, str): return False
    u = urlparse(v.strip())
    return u.scheme in ("http", "https") and "." in u.netloc

def is_hex(v):
    return isinstance(v, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", v.strip()) is not None

def is_image_file(p):
    path = Path(p).expanduser() if isinstance(p, str) else None
    if not path or not path.is_file() or path.stat().st_size < 1024: return False
    head = path.read_bytes()[:16]
    return (head.startswith(b"\x89PNG\r\n\x1a\n") or head.startswith(b"\xff\xd8\xff")
            or (head[:4] == b"RIFF" and head[8:12] == b"WEBP"))

def check_text(text, fila, empresa, nota, nicho):
    errs=[]
    if "—" in text or "–" in text: errs.append("travessão proibido no texto")
    if "--" in text: errs.append("'--' proibido no texto (erro Syndex 14/12)")
    if re.search(r"\[[A-ZÁÉÍÓÚ][^\]]{1,40}\]", text): errs.append("variável quebrada tipo [Nota Google] no texto")
    if "muse.ai" in text or "sandbox://" in text: errs.append("link interno/Muse proibido para cliente")
    if fila=="B":
        low = text.lower()
        blocks = ["pra não tomar seu tempo", "dois pés na porta 2027", "só mais dois clientes", "el niño", "surfar essa onda", "análise rápida", "diagnóstico gratuito", "posso te mandar aqui?"]
        pos = []
        for must in blocks:
            if must not in low: errs.append(f"fila B sem trecho padrão: {must}")
            pos.append(low.find(must))
        if all(p >= 0 for p in pos) and pos != sorted(pos):
            errs.append("fila B fora da ordem padrão Dois Pés na Porta 2027")
        if not low.rstrip().endswith("posso te mandar aqui?"):
            errs.append("fila B não fecha com: Posso te mandar aqui?")
        if len(text.strip()) < 250:
            errs.append("fila B curta demais, sem personalização suficiente")
        if "google" not in low or ("respostas das ias" not in low and "buscas" not in low):
            errs.append("fila B sem Google e buscas ou respostas das IAs")
        for label,val in [("empresa",empresa),("nicho",nicho)]:
            if not val: errs.append(f"fila B sem {label} real informado")
            elif str(val).lower() not in low: errs.append(f"fila B não cita {label} real: {val}")
        if not nota:
            errs.append("fila B sem nota real informada na ficha")
    return errs

def check_site(m):
    errs=[]
    # Fonte unica: site bom nao ganha remake, fila A PDF mais site junto.
    atual=m.get("site_atual",{})
    entrega=m.get("entrega",{})
    classe=norm(atual.get("classe")) if isinstance(atual,dict) else ""
    tipo=norm(entrega.get("tipo")) if isinstance(entrega,dict) else ""
    if classe not in ("sem-site","ruim","bom"):
        errs.append("manifesto sem site_atual.classe sem_site, ruim ou bom")
    if classe in ("ruim","bom"):
        if not is_url(atual.get("url")): errs.append("site atual ruim ou bom sem site_atual.url verificavel")
        score=atual.get("score")
        if not isinstance(score,(int,float)) or not (0 <= score <= 100):
            errs.append("site atual ruim ou bom sem checkup score de 0 a 100")
    if tipo not in ("site-novo","analise-outros-servicos"):
        errs.append("manifesto sem entrega.tipo site_novo ou analise_outros_servicos")
    if classe=="bom" and tipo=="site-novo":
        errs.append("SITE BOM SEM REMAKE: cliente ja tem site bom, entrega tem que ser analise_outros_servicos, nao site novo")
    if tipo=="analise-outros-servicos" and classe!="bom":
        errs.append("analise_outros_servicos so para site atual bom, sem site ou ruim recebe site novo")
    if not isinstance(entrega,dict) or entrega.get("pdf_junto_site") is not True:
        errs.append("fila A sem entrega.pdf_junto_site verdadeiro, PDF sozinho proibido")
    if not isinstance(entrega,dict) or entrega.get("sequencia_unica") is not True:
        errs.append("fila A sem entrega.sequencia_unica verdadeiro, PDF e site na mesma sequencia")
    ident=m.get("identidade",{})
    for k in ["nome","telefone","endereco"]:
        if not ident.get(k): errs.append(f"identidade sem {k}")
    if ident.get("telefone") and len(re.sub(r"\D", "", str(ident["telefone"]))) < 10:
        errs.append("telefone da identidade incompleto")
    fontes=ident.get("fontes",[])
    if len(fontes)<2 or len(set(fontes))<2: errs.append("identidade com menos de 2 fontes distintas")
    for f in fontes:
        if not is_url(f): errs.append(f"fonte da identidade não é link verificável: {f}")
    if not ident.get("certeza"): errs.append("identidade sem certeza confirmada")
    fotos=m.get("fotos_reais",[])
    fontes_fotos=m.get("fontes_fotos",{})
    for fonte in ["google_galeria","street_view","instagram","facebook","site"]:
        item=fontes_fotos.get(fonte) if isinstance(fontes_fotos,dict) else None
        if not isinstance(item,dict) or not is_url(item.get("link")) or item.get("resultado") not in ("foto_achada","zero_foto"):
            errs.append(f"fontes_fotos sem prova completa: {fonte} precisa link e resultado foto_achada ou zero_foto")
    achou=any(isinstance(v,dict) and v.get("resultado")=="foto_achada" for v in fontes_fotos.values()) if isinstance(fontes_fotos,dict) else False
    if achou and not fotos: errs.append("NUNCA MAIS SITE SEM FOTOS: fonte tinha foto real e site nasceu sem foto")
    if not fotos and not (isinstance(fontes_fotos,dict) and len(fontes_fotos)>=5 and all(isinstance(v,dict) and v.get("resultado")=="zero_foto" for v in fontes_fotos.values())):
        errs.append("nenhuma foto real confirmada e sem prova de zero foto em Google, Street View, Instagram, Facebook e site")
    for i,f in enumerate(fotos):
        if not is_url(f.get("fonte")): errs.append(f"foto {i} sem link de fonte verificável")
        if not f.get("certeza_cliente"): errs.append(f"foto {i} sem certeza de ser do cliente")
        if f.get("origem") in ("mockup","print_thomas","generica","front"): errs.append(f"foto {i} origem proibida: {f.get('origem')}")
    logo=m.get("logo",{})
    if not is_url(logo.get("fonte")): errs.append("logo sem link de fonte real verificável")
    if not is_hex(logo.get("fundo_site")) or not is_hex(logo.get("cor_borda")):
        errs.append("cor do fundo ou da borda da logo sem hex válido")
    elif logo["fundo_site"].lower()!=logo["cor_borda"].lower():
        errs.append("fundo da abertura/header diferente da borda da logo, efeito colado")
    if logo.get("vetorizada_diferente"): errs.append("logo vetorizada diferente da original")
    ds=m.get("design_system",{})
    if not is_url(ds.get("fonte")): errs.append("design system sem link de fonte do cliente, inventado")
    cores=ds.get("cores",[])
    if len(cores)<2 or not all(is_hex(c) for c in cores):
        errs.append("design system sem pelo menos 2 cores reais em hex")
    if not ds.get("tipografia"): errs.append("design system sem tipografia identificada")
    servicos=m.get("servicos_reais",[])
    if len(servicos)<3:
        errs.append("menos de 3 serviços reais coletados")
    for i,srv in enumerate(servicos):
        if not isinstance(srv, dict) or not srv.get("nome") or not is_url(srv.get("fonte")):
            errs.append(f"serviço {i} sem nome e link de fonte verificável")
    av=m.get("avaliacoes",{})
    if not isinstance(av, dict) or not is_url(av.get("fonte")):
        errs.append("avaliações sem link de fonte real verificável")
    elif av.get("nota") is None or not av.get("quantidade"):
        errs.append("avaliações sem nota e quantidade da fonte")
    nomes=m.get("secoes_nomes",[])
    if len(nomes)<12 or len(set(nomes))<12:
        errs.append(f"seções nomeadas abaixo de 12 distintas: {len(nomes)}")
    for k in ["screenshot_desktop","screenshot_mobile"]:
        if not is_image_file(m.get(k)):
            errs.append(f"{k} ausente, não é imagem real ou arquivo pequeno demais")
    proibidos=m.get("elementos_proibidos",[])
    for x in proibidos: errs.append(f"elemento proibido presente: {x}")
    if m.get("copiou_leal"): errs.append("copiou Leal, só nível de experiência é permitido")
    construtor=str(m.get("construtor","")).strip().lower()
    auditor=str(m.get("auditor","")).strip().lower()
    if not construtor or not auditor:
        errs.append("sem nome de quem construiu e de quem auditou")
    elif construtor==auditor:
        errs.append("auditor igual a quem construiu")
    return errs

def norm(v):
    s = unicodedata.normalize("NFKD", str(v or "").strip().lower())
    return "".join(c for c in s if not unicodedata.combining(c)).replace("_", "-").replace(" ", "-")

GRUPOS_SEM_INTERESSE = {"automatica", "sem-confirmacao", "sem-interesse", "base-sem-interesse", "sem-resposta", "nao-confirmou"}
CLASSES = {"sem-site": 1, "semsite": 1, "1": 1, "site-ruim": 2, "ruim": 2, "2": 2,
           "site-bom": 3, "bom": 3, "outros-servicos": 3, "3": 3}

def classe_lead(lead):
    for k in ("prioridade", "classe", "site_classe", "classe_site", "classe_prioridade"):
        if lead.get(k) is not None and str(lead[k]).strip() != "":
            return CLASSES.get(norm(lead[k])), k
    if lead.get("semSite") is True or lead.get("sem_site") is True:
        return 1, "semSite"
    if not lead.get("site"):
        return 1, "site vazio"
    return None, None

def checkup_score(lead):
    for k in ("checkup_score", "score_checkup", "checkupScore"):
        if isinstance(lead.get(k), (int, float)):
            return lead[k]
    chk = lead.get("checkup")
    if isinstance(chk, dict) and isinstance(chk.get("score"), (int, float)):
        return chk["score"]
    return None

def check_crm(data, esperado=None):
    errs = []
    leads = data.get("leads") if isinstance(data, dict) else data
    if not isinstance(leads, list):
        return ["CRM sem lista de leads"]
    if esperado is not None and len(leads) != esperado:
        errs.append(f"CRM com {len(leads)} leads, esperado exatamente {esperado}")
    telefones, chaves_ordem = {}, []
    for i, lead in enumerate(leads):
        nome = lead.get("name") or lead.get("nome") or f"lead {i}"
        grupo = norm(lead.get("grupo") or lead.get("group"))
        if "proposta" in grupo or "silencio" in grupo:
            errs.append(f"{nome}: grupo de proposta ou proposta em silêncio proibido no CRM do menino: {grupo}")
        elif grupo not in GRUPOS_SEM_INTERESSE:
            errs.append(f"{nome}: grupo fora de sem interesse no CRM do menino: {grupo or 'vazio'}")
        tel = re.sub(r"\D", "", str(lead.get("phone") or lead.get("telefone") or ""))
        if len(tel) < 10:
            errs.append(f"{nome}: telefone incompleto")
        elif tel in telefones:
            errs.append(f"{nome}: telefone duplicado com {telefones[tel]}")
        else:
            telefones[tel] = nome
        if lead.get("n") is not None and lead["n"] != i + 1:
            errs.append(f"{nome}: campo n fora da sequência, {lead['n']} na posição {i + 1}")
        classe, origem = classe_lead(lead)
        if classe is None:
            errs.append(f"{nome}: tem site mas sem classe de prioridade declarada")
            classe = 99
        sem_site = lead.get("semSite") is True or lead.get("sem_site") is True or not lead.get("site")
        if sem_site and classe != 1:
            errs.append(f"{nome}: sem site tem que ser prioridade 1, está {classe}")
        if not sem_site and classe == 1:
            errs.append(f"{nome}: tem site mas está como prioridade 1 sem site")
        if classe == 3:
            score = checkup_score(lead)
            if score is None or not (0 <= score <= 100):
                errs.append(f"{nome}: site bom sem checkup com score de 0 a 100")
            if not lead.get("site"):
                errs.append(f"{nome}: site bom sem site registrado")
        chaves_ordem.append((classe, 0 if grupo == "automatica" else 1 if grupo == "sem-confirmacao" else 2, nome))
    if chaves_ordem != sorted(chaves_ordem, key=lambda x: (x[0], x[1])):
        errs.append("CRM fora de ordem: prioridade sem site, site ruim, site bom, com automática antes dentro da mesma prioridade")
    return errs


PAPEIS_PARALELOS = {"triagem","identidade","pdf","site","qa","auditor","follow-up"}
CLASSES_CENSO = {"nova","quente","fila-a","fila-b","janela-fechando","recusou"}

def parse_dt(v):
    try:
        return datetime.fromisoformat(str(v).replace("Z","+00:00"))
    except Exception:
        return None

def check_ciclo(data):
    errs=[]
    if not isinstance(data, dict):
        return ["manifesto do ciclo nao e objeto JSON"]
    censo=data.get("censo_recentes",{})
    if not isinstance(censo,dict) or censo.get("feito") is not True:
        errs.append("censo recentes nao feito neste ciclo")
    if not isinstance(censo,dict) or censo.get("antes_fila_antiga") is not True:
        errs.append("censo recentes nao foi antes da fila antiga")
    novas=censo.get("conversas_novas") if isinstance(censo,dict) else None
    if not isinstance(novas,list):
        errs.append("censo sem lista conversas_novas")
        novas=[]
    vistos=set()
    for i,c in enumerate(novas):
        lead=str(c.get("lead","")).strip() if isinstance(c,dict) else ""
        if not lead:
            errs.append(f"conversa nova {i} sem lead"); continue
        if lead.lower() in vistos:
            errs.append(f"censo duplicado: {lead}")
        vistos.add(lead.lower())
        if c.get("aberta") is not True:
            errs.append(f"conversa nova nao aberta: {lead}")
        if norm(c.get("classificacao")) not in CLASSES_CENSO:
            errs.append(f"conversa nova sem classificacao valida: {lead} ({c.get('classificacao')})")
    atribuicoes=data.get("atribuicoes")
    if not isinstance(atribuicoes,list) or not atribuicoes:
        errs.append("ciclo sem atribuicoes de agentes paralelos")
        atribuicoes=[]
    trava={}
    por_lead={}
    for i,a in enumerate(atribuicoes):
        if not isinstance(a,dict):
            errs.append(f"atribuicao {i} invalida"); continue
        lead=str(a.get("lead","")).strip(); agente=str(a.get("agente","")).strip(); papel=norm(a.get("papel"))
        if not lead or not agente:
            errs.append(f"atribuicao {i} sem lead ou agente"); continue
        if papel not in PAPEIS_PARALELOS:
            errs.append(f"{lead}: papel fora dos agentes paralelos: {a.get('papel')}")
        if a.get("trava") is not True:
            errs.append(f"{lead} papel {papel} sem trava duplicidade")
        chave=(lead.lower(),papel)
        if chave in trava:
            errs.append(f"DUPLICIDADE: {lead} papel {papel} com dois agentes: {trava[chave]} e {agente}")
        trava[chave]=agente
        por_lead.setdefault(lead.lower(),{})[papel]=agente
    for lead,papeis in por_lead.items():
        construtores={papeis[p] for p in ("pdf","site","identidade") if p in papeis}
        if papeis.get("auditor") and papeis["auditor"] in construtores:
            errs.append(f"{lead}: auditor igual a quem construiu")
    janela=data.get("janela")
    if not isinstance(janela,list):
        errs.append("ciclo sem lista janela 24h por lead")
        janela=[]
    for i,j in enumerate(janela):
        if not isinstance(j,dict):
            errs.append(f"janela {i} invalida"); continue
        lead=str(j.get("lead","")).strip() or f"janela {i}"
        ultima=parse_dt(j.get("ultima_msg_cliente"))
        if ultima is None:
            errs.append(f"{lead}: janela sem ultima_msg_cliente valida"); continue
        destino=norm(j.get("destino"))
        agendado_raw=j.get("follow_up_agendado")
        if destino=="ligacao":
            continue
        if destino!="texto":
            errs.append(f"{lead}: destino janela invalido, texto ou ligacao"); continue
        agendado=parse_dt(agendado_raw)
        if agendado is None:
            errs.append(f"{lead}: follow-up texto sem follow_up_agendado valido"); continue
        try:
            limite=ultima+timedelta(hours=24)
            if agendado>limite:
                errs.append(f"{lead}: JANELA EXPIRADA follow-up texto depois de 24h da ultima mensagem do cliente, destino tem que ser ligacao")
        except TypeError:
            errs.append(f"{lead}: horarios janela com fuso incompativel")
        if agendado.time()>dtime(20,30):
            errs.append(f"{lead}: follow-up depois das 20h30, fica para amanha")
    if data.get("registro_vivo") is not True:
        errs.append("ciclo sem registro_vivo verdadeiro")
    metricas=data.get("metricas")
    if not isinstance(metricas,dict):
        errs.append("ciclo sem metricas do funil")
    else:
        for k in ["disparos","respostas","aceites","pdf_site_entregues","preco_perguntado","call_marcada","fechamentos","receita_por_mil"]:
            if not isinstance(metricas.get(k),(int,float)):
                errs.append(f"metrica funil ausente ou nao numerica: {k}")
    return errs

CORTEX_ARQUIVOS = ["00-missao.md","01-conversa.md","02-fontes.md","03-regras.md","04-decisoes.md","05-erros.md","06-qa.md","07-memoria-lead.md"]
ORDEM_FONTES = ["google","street-view","site","instagram","facebook"]

def check_processo(m):
    """Processo perfeito 15/12/2026: agente exatamente como Kael faria.
    Cortex proprio, ficha obrigatoria, Google primeiro, print evidencia nao asset,
    imagem primeiro, especificacao, QA gate, auditor diferente, matriz parcial
    reprova, Kael confere. Sem fonte para e reporta, nunca troca identidade.
    Erro que criou: Silvano, logo Instagram preto e amarelo trocando fachada azul Google."""
    errs=[]
    if not isinstance(m, dict):
        return ["manifesto de processo nao e objeto JSON"]
    agente=str(m.get("agente","")).strip()
    if not agente: errs.append("processo sem agente")
    if not str(m.get("missao","")).strip(): errs.append("processo sem missao fechada")
    cortex=m.get("cortex",{})
    pasta=Path(str(cortex.get("pasta",""))).expanduser() if isinstance(cortex,dict) else Path("")
    if not isinstance(cortex,dict) or not pasta.is_dir():
        errs.append("agente sem cortex proprio, pasta nao existe")
    else:
        for nome in CORTEX_ARQUIVOS:
            arq=pasta/nome
            if not arq.is_file():
                errs.append(f"cortex sem {nome}")
            elif len(arq.read_text(encoding="utf-8",errors="ignore").strip())<80:
                errs.append(f"cortex com {nome} vazio ou raso")
    if not isinstance(cortex,dict) or cortex.get("lido_antes_de_agir") is not True:
        errs.append("cortex nao lido antes de agir")
    if not isinstance(cortex,dict) or cortex.get("atualizado_depois") is not True:
        errs.append("cortex nao atualizado depois da acao")
    ficha=m.get("ficha_lead",{})
    if not isinstance(ficha,dict):
        errs.append("sem ficha obrigatoria do lead"); ficha={}
    for k in ["nome","empresa","nicho","regiao","telefone","endereco"]:
        item=ficha.get(k)
        if not isinstance(item,dict) or not str(item.get("valor","")).strip() or not is_url(item.get("fonte")):
            errs.append(f"ficha sem {k} com valor e fonte verificavel")
    if ficha.get("conversa_inteira_lida") is not True:
        errs.append("ficha sem conversa inteira lida, resumo nao substitui conversa")
    if not str(ficha.get("sinal_exato_cliente","")).strip():
        errs.append("ficha sem sinal exato do cliente")
    if parse_dt(ficha.get("janela_24h_ate")) is None:
        errs.append("ficha sem janela_24h_ate valida da ultima mensagem do cliente")
    if norm(ficha.get("classe_site")) not in ("sem-site","ruim","bom"):
        errs.append("ficha sem classe_site sem_site, ruim ou bom")
    if ficha.get("excecoes_conferidas") is not True:
        errs.append("ficha sem excecoes conferidas")
    if not str(ficha.get("proximo_passo","")).strip() or not str(ficha.get("dono","")).strip():
        errs.append("ficha sem proximo passo e dono")
    fontes=m.get("fontes_identidade")
    if not isinstance(fontes,list) or not fontes:
        errs.append("sem fontes_identidade na ordem obrigatoria"); fontes=[]
    ordem=[norm(f.get("tipo")) for f in fontes if isinstance(f,dict)]
    if not ordem or ordem[0]!="google":
        errs.append("GOOGLE PRIMEIRO: primeira fonte de identidade tem que ser Google Meu Negocio")
    pos=[ORDEM_FONTES.index(o) for o in ordem if o in ORDEM_FONTES]
    if pos!=sorted(pos):
        errs.append("fontes fora da ordem Google, Street View, site, Instagram, Facebook")
    for tipo in ORDEM_FONTES:
        item=next((f for f in fontes if isinstance(f,dict) and norm(f.get("tipo"))==tipo),None)
        if item is None:
            errs.append(f"fonte nao aberta nem registrada: {tipo}")
        elif item.get("aberta") is True and not is_url(item.get("link")):
            errs.append(f"fonte {tipo} marcada aberta sem link verificavel")
        elif item.get("aberta") is not True and not str(item.get("motivo_nao_aberta","")).strip():
            errs.append(f"fonte {tipo} nao aberta sem motivo registrado")
    ident=m.get("identidade",{})
    if not isinstance(ident,dict): ident={}
    logo=ident.get("logo",{}) if isinstance(ident.get("logo"),dict) else {}
    if norm(logo.get("fonte_tipo")) not in ("google","street-view","site"):
        errs.append("logo fora do Google, Street View ou site: Instagram e Facebook confirmam, nunca substituem a fachada do Google, erro Silvano")
    if not is_url(logo.get("fonte")):
        errs.append("logo sem link de fonte real verificavel")
    if logo.get("certeza_cliente") is not True:
        errs.append("logo sem certeza de ser do cliente")
    cores=ident.get("cores",[])
    if len(cores)<2 or not all(is_hex(c) for c in cores):
        errs.append("identidade sem pelo menos 2 cores reais provadas em hex")
    if not is_url(ident.get("cores_fonte")):
        errs.append("cores sem link de fonte do cliente")
    if ident.get("divergencia_fontes") and ident.get("divergencia_decidida_por_kael") is not True:
        errs.append("divergencia de identidade entre fontes sem decisao do Kael, troca silenciosa proibida")
    if m.get("print_thomas_como_asset") is not False:
        errs.append("print do Thomas e evidencia, nunca asset: declarar print_thomas_como_asset falso")
    if m.get("sem_fonte_para_e_reporta") is not True:
        errs.append("sem trava sem fonte para e reporta")
    imagem=m.get("imagem_primeiro",{})
    if not isinstance(imagem,dict) or imagem.get("feita_antes_do_codigo") is not True:
        errs.append("front sem imagem primeiro antes do codigo")
    elif not is_image_file(imagem.get("arquivo")):
        errs.append("imagem primeiro sem arquivo de imagem real")
    if not isinstance(imagem,dict) or not str(imagem.get("especificacao","")).strip():
        errs.append("imagem sem especificacao extraida tela por tela")
    qa=m.get("qa",{})
    if not isinstance(qa,dict) or qa.get("gate_exit")!=0:
        errs.append("QA gate nao aprovado com exit 0")
    auditor=str(m.get("auditor","")).strip().lower()
    if not auditor:
        errs.append("sem auditor")
    elif auditor==agente.lower():
        errs.append("auditor igual a quem construiu")
    matriz=m.get("matriz",{})
    if not isinstance(matriz,dict):
        errs.append("sem matriz sim parcial nao"); matriz={}
    sim,parcial,nao=matriz.get("sim"),matriz.get("parcial"),matriz.get("nao")
    if not all(isinstance(x,int) and x>=0 for x in (sim,parcial,nao)):
        errs.append("matriz sem sim, parcial e nao inteiros")
    else:
        if sim==0: errs.append("matriz sem nenhum sim")
        if nao>0: errs.append(f"matriz com {nao} nao, parcial e nao reprovam")
        if parcial>0 and not (matriz.get("parcial_so_decisao_externa") is True and str(matriz.get("dono_decisao_externa","")).strip()):
            errs.append(f"matriz com {parcial} parcial sem ser so decisao externa com dono, parcial reprova")
    if m.get("kael_conferiu_prova") is not True:
        errs.append("Kael nao conferiu a prova antes de Thomas ver ou de enviar")
    return errs

def check_decisao():
    errs = []
    regra = BASE / "REGRA-DECISAO-LINHA-RACIOCINIO.md"
    registro = BASE / "registro-pipeline.json"
    for caminho, rotulo in [(regra, "regra"), (VIGIA, "vigia"), (registro, "registro")]:
        if not caminho.is_file():
            errs.append(f"arquivo da decisão ausente: {rotulo} {caminho}")
    if errs:
        return errs
    textos = {"regra": regra.read_text(), "vigia": VIGIA.read_text()}
    obrigatorios = {
        "regra": ["decisão de linha de raciocínio", "PDF e site prêmio vão juntos", "Site bom não se refaz",
                  "texto exato", "CRM do menino", "antes do próximo lead", "NUNCA MAIS SITE SEM FOTOS", "FONTE ÚNICA DE VERDADE", "Site bom sem remake", "Josimar Oliveira nunca repetir follow-up", "Paulo e Hostel Vintage", "Censo recentes cada ciclo antes fila antiga", "Agentes paralelos", "trava duplicidade", "Kael coordena", "Métrica funil", "Radar só de manhã", "Processo perfeito agente exatamente Kael", "Córtex próprio cada agente", "Ficha obrigatória do lead", "Google primeiro identidade", "Print evidência nunca asset", "Sem fonte para e reporta nunca troca identidade", "qa_gate.py processo", "Fala de cliente só transcrita exata", "Resumo de conversa nunca vira citação", "citacao_cliente_transcricao", "Scripts ligados nos pontos do fluxo", "orquestrador.py abertura", "orquestrador.py mensagem", "orquestrador.py proposta-b", "orquestrador.py fila-a", "orquestrador.py pre-envio", "orquestrador.py fechamento"],
        "vigia": ["BLOCO OBRIGATÓRIO QA GATE", "qa_gate.py texto", "qa_gate.py site", "qa_gate.py crm",
                  "texto exato colado", "Auditor diferente", "Reprovou, não envia",
                  "antes do próximo lead", "FONTE ÚNICA DE VERDADE", "Site bom sem remake", "Josimar Oliveira nunca repetir follow-up", "Paulo e Hostel Vintage", "Follow-up 1 hora uma única vez", "Censo recentes cada ciclo antes fila antiga", "Agentes paralelos", "trava duplicidade", "Kael coordena", "Métrica funil", "Radar só manhã", "Processo perfeito agente exatamente Kael", "Córtex próprio cada agente", "Ficha obrigatória do lead", "Google primeiro identidade", "Print evidência nunca asset", "Sem fonte para e reporta nunca troca identidade", "qa_gate.py processo", "Scripts ligados nos pontos do fluxo", "orquestrador.py abertura", "orquestrador.py mensagem", "orquestrador.py proposta-b", "orquestrador.py fila-a", "orquestrador.py pre-envio", "orquestrador.py fechamento"],
    }
    for rotulo, trechos in obrigatorios.items():
        for trecho in trechos:
            if trecho not in textos[rotulo]:
                errs.append(f"{rotulo} sem trecho obrigatório da decisão: {trecho}")
    try:
        regras = json.loads(registro.read_text()).get("regras", {})
    except Exception as e:
        return errs + [f"registro-pipeline.json inválido: {e}"]
    for chave in ["decisao_linha_raciocinio", "qa_gate_obrigatorio", "fila_a_pdf_site_juntos",
                  "site_bom_outros_servicos", "identidade_foto_logo_reais", "logo_fundo_borda",
                  "delegacao_texto_exato", "travessao_proibido", "duvida_nao_trava_fila",
                  "follow_up_1h", "janela_24h_cliente", "crm_menino", "auditor_diferente", "nunca_site_sem_fotos", "fonte_unica_verdade", "excecoes_permanentes", "site_bom_sem_remake_qa", "entrega_fila_a_qa", "estrutura_crm_2000_disparos", "censo_recentes_cada_ciclo", "agentes_paralelos_trava_duplicidade", "kael_coordena_thomas_quente", "texto_padrao_automatico_fora_padrao_ok", "janela_24h_relogio_followup_sinal", "registro_vivo", "metrica_funil", "erro_vira_regra_mesmo_dia", "radar_manha_urgente_quente", "processo_perfeito_agente_kael", "cortex_proprio_cada_agente", "ficha_obrigatoria_lead", "google_primeiro_identidade", "print_evidencia_nunca_asset", "sem_fonte_para_reporta", "imagem_primeiro_especificacao", "matriz_parcial_reprova", "kael_confere_prova", "fala_cliente_transcricao_exata", "scripts_ligados_pontos_fluxo"]:
        if not regras.get(chave):
            errs.append(f"registro sem regra vigente: {chave}")
    return errs

def main():
    ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest="cmd",required=True)
    t=sub.add_parser("texto"); t.add_argument("--fila",default="B"); t.add_argument("--empresa"); t.add_argument("--nota"); t.add_argument("--nicho"); t.add_argument("--arquivo",required=True)
    s=sub.add_parser("site"); s.add_argument("--manifesto",required=True)
    c=sub.add_parser("crm"); c.add_argument("--arquivo",required=True); c.add_argument("--esperado",type=int)
    sub.add_parser("decisao")
    ci=sub.add_parser("ciclo"); ci.add_argument("--arquivo",required=True)
    pr=sub.add_parser("processo"); pr.add_argument("--manifesto",required=True)
    a=ap.parse_args()
    if a.cmd=="texto": errs=check_text(Path(a.arquivo).expanduser().read_text(),a.fila,a.empresa,a.nota,a.nicho)
    elif a.cmd=="site": errs=check_site(json.loads(Path(a.manifesto).expanduser().read_text()))
    elif a.cmd=="crm": errs=check_crm(json.loads(Path(a.arquivo).expanduser().read_text()),a.esperado)
    elif a.cmd=="ciclo": errs=check_ciclo(json.loads(Path(a.arquivo).expanduser().read_text()))
    elif a.cmd=="processo": errs=check_processo(json.loads(Path(a.manifesto).expanduser().read_text()))
    else: errs=check_decisao()
    if errs:
        print("REPROVADO, não enviar:"); [print("-",e) for e in errs]; return 1
    print("APROVADO na trava QA"); return 0
if __name__=="__main__": sys.exit(main())
