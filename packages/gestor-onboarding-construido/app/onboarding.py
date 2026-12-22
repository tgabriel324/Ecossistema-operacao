#!/usr/bin/env python3
"""Gestor de Onboarding Nyroh. Link guiado, acessos oficiais, sem senha.
Cliente continua dono dos ativos. SQLite local, stdlib apenas.
"""
import hashlib, html, ipaddress, json, os, re, secrets, socket, sqlite3, sys, threading, unicodedata, urllib.parse, urllib.request
from datetime import datetime, timezone, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PADRAO = os.path.join(BASE, "estado", "onboarding.sqlite3")

PASSOS = [
 ("empresa_dominio","Empresa e domínio","Confirme empresa, site e domínio. Você continua dono do domínio.",["dominio"]),
 ("google","Google","Autorize acesso oficial ao Google da empresa, sem senha.",["google_business","google_ads"]),
 ("meta_bm","BM da Meta","Você continua dono. Nós entramos como parceiro oficial, sem senha.",["bm"]),
 ("pagina_instagram","Página e Instagram","Conecte página do Facebook e Instagram da empresa.",["pagina","instagram"]),
 ("whatsapp","WhatsApp","Conecte o WhatsApp oficial da empresa.",["whatsapp"]),
 ("conta_anuncio","Conta de anúncio","Autorize a conta de anúncio dentro da sua BM.",["conta_anuncio"]),
 ("pixel_codigo","Pixel, tag e código","Conferimos pixel e tag no site e geramos o código que faltar.",["pixel"]),
 ("revisao","Revisão e revogação","Revise tudo. Você pode revogar qualquer acesso quando quiser.",[]),
]
ROTULO = {"empresa":"Empresa","site":"Site","dominio":"Domínio","google_business":"Google Meu Negócio",
 "google_ads":"Google Ads","bm":"BM da Meta","pagina":"Página do Facebook","instagram":"Instagram",
 "whatsapp":"WhatsApp","conta_anuncio":"Conta de anúncio","pixel":"Pixel da Meta"}
INSTRUCAO = {
 "dominio":"No registrador do domínio, compartilhe acesso de parceiro ou delegue DNS. Nunca passe senha.",
 "google_business":"Google Meu Negócio, Usuários, Adicionar, acesso de gerente para o e-mail oficial Nyroh.",
 "google_ads":"Google Ads, Ferramentas, Acesso e segurança, convidar parceiro oficial Nyroh.",
 "bm":"Meta Business Suite, Configurações, Parceiros, Adicionar parceiro com o ID oficial Nyroh e atribuir ativos.",
 "pagina":"Meta Business Suite, Parceiros, atribuir a Página ao parceiro oficial Nyroh.",
 "instagram":"Meta Business Suite, Parceiros, atribuir a conta do Instagram ao parceiro oficial Nyroh.",
 "whatsapp":"Meta Business Suite, Parceiros, atribuir a conta do WhatsApp ao parceiro oficial Nyroh.",
 "conta_anuncio":"Meta Business Suite, Parceiros, atribuir a conta de anúncio ao parceiro oficial Nyroh.",
 "pixel":"Meta Business Suite, Parceiros, atribuir o conjunto de dados e pixel ao parceiro oficial Nyroh.",
}
NIVEIS = {"parceiro","admin_operacional","admin_total_excecao"}

def agora(): return datetime.now(timezone.utc).isoformat()
def sha(s): return hashlib.sha256(s.encode()).hexdigest()

class ErroOnboarding(ValueError): pass

class Loja:
    def __init__(self, db=DB_PADRAO):
        os.makedirs(os.path.dirname(db), exist_ok=True)
        self._trava=threading.RLock()
        self.db = db
        self.cx = sqlite3.connect(db, check_same_thread=False)
        self.cx.row_factory = sqlite3.Row
        self.cx.execute("PRAGMA journal_mode=WAL"); self.cx.execute("PRAGMA busy_timeout=10000")
        self.cx.executescript("""
        CREATE TABLE IF NOT EXISTS onboardings(id TEXT PRIMARY KEY, empresa TEXT, contato TEXT,
          token_hash TEXT UNIQUE, nyroh_id TEXT, criado_em TEXT, status TEXT DEFAULT 'aberto',
          email_oficial TEXT DEFAULT '');
        CREATE TABLE IF NOT EXISTS passos(onboarding_id TEXT, chave TEXT, dados TEXT, status TEXT,
          atualizado_em TEXT, PRIMARY KEY(onboarding_id,chave));
        CREATE TABLE IF NOT EXISTS pedidos(id TEXT PRIMARY KEY, onboarding_id TEXT, ativo TEXT,
          identificador TEXT, nivel TEXT, instrucao TEXT, status TEXT, evidencia TEXT,
          criado_em TEXT, atualizado_em TEXT, UNIQUE(onboarding_id,ativo));
        CREATE TABLE IF NOT EXISTS conferencias(id INTEGER PRIMARY KEY AUTOINCREMENT,
          onboarding_id TEXT, tipo TEXT, resultado TEXT, criado_em TEXT);
        CREATE TABLE IF NOT EXISTS auditoria(id INTEGER PRIMARY KEY AUTOINCREMENT,
          onboarding_id TEXT, evento TEXT, detalhe TEXT, hash_anterior TEXT, hash TEXT, criado_em TEXT);
        CREATE TABLE IF NOT EXISTS wake(chave TEXT PRIMARY KEY, detalhe TEXT, criado_em TEXT);
        CREATE TABLE IF NOT EXISTS meta(chave TEXT PRIMARY KEY, valor TEXT);
        CREATE TABLE IF NOT EXISTS trilha_cabeca(onboarding_id TEXT PRIMARY KEY, hash TEXT, total INTEGER);
        CREATE TABLE IF NOT EXISTS autocriacao(id TEXT PRIMARY KEY, nome TEXT, estado TEXT,
          construtor TEXT, auditor TEXT, prova TEXT, criado_em TEXT);
        """); self.cx.commit()
        if not self.cx.execute("SELECT valor FROM meta WHERE chave='db_id'").fetchone():
            self.cx.execute("INSERT INTO meta VALUES('db_id',?)",(secrets.token_hex(8),)); self.cx.commit()
        self.db_id=self.cx.execute("SELECT valor FROM meta WHERE chave='db_id'").fetchone()[0]
        colunas=[r[1] for r in self.cx.execute("PRAGMA table_info(onboardings)")]
        if "email_oficial" not in colunas:
            self.cx.execute("ALTER TABLE onboardings ADD COLUMN email_oficial TEXT DEFAULT ''"); self.cx.commit()
        for nome in ("criar","por_token","estado","registrar_passo","verificar_pedido",
                     "aprovar_admin_total","revogar_link","reabrir_pedido","autocriacao_revogar","trilha_valida","vigia","autocriacao_promover"):
            orig=getattr(self,nome,None)
            if orig:
                def embrulhado(*a,_orig=orig,**k):
                    with self._trava: return _orig(*a,**k)
                setattr(self,nome,embrulhado)

    def auditar(self, oid, evento, detalhe):
        with self._trava:
            self.cx.execute("BEGIN IMMEDIATE")
            try:
                ant=self.cx.execute("SELECT hash FROM auditoria WHERE onboarding_id=? ORDER BY id DESC LIMIT 1",(oid,)).fetchone()
                anterior=ant["hash"] if ant else "inicio"; em=agora()
                corpo=json.dumps({"oid":oid,"evento":evento,"detalhe":detalhe,"ant":anterior,"em":em},sort_keys=True,ensure_ascii=False)
                self.cx.execute("INSERT INTO auditoria(onboarding_id,evento,detalhe,hash_anterior,hash,criado_em) VALUES(?,?,?,?,?,?)",
                                (oid,evento,json.dumps(detalhe,ensure_ascii=False),anterior,sha(corpo),em))
                total=self.cx.execute("SELECT COUNT(*) FROM auditoria WHERE onboarding_id=?",(oid,)).fetchone()[0]
                self.cx.execute("INSERT INTO trilha_cabeca VALUES(?,?,?) ON CONFLICT(onboarding_id) DO UPDATE SET hash=excluded.hash,total=excluded.total",
                                (oid,sha(corpo),total)); self.cx.commit()
            except Exception:
                self.cx.rollback(); raise
            pasta=os.path.join(BASE,"estado","trilhas",self.db_id+"-"+sha(os.path.realpath(self.db))[:8]); os.makedirs(pasta,exist_ok=True)
            tmp=os.path.join(pasta,oid+"-"+sha(os.path.realpath(self.db))[:8]+"."+secrets.token_hex(6)+".tmp")
            with open(tmp,"w") as f: json.dump({"hash":sha(corpo),"total":total},f)
            os.replace(tmp,os.path.join(pasta,oid+".json"))

    def criar(self, empresa, contato, nyroh_id="", permitir_exemplo=False, email_oficial=""):
        if not empresa.strip(): raise ErroOnboarding("empresa obrigatória")
        validar_sem_segredo(empresa+" "+contato)
        if not permitir_exemplo and not email_oficial.strip():
            raise ErroOnboarding("e-mail oficial Nyroh obrigatório para instrução Google executável")
        nid=(nyroh_id or "").strip()
        sequencial=nid in "01234567890123456789" or nid in "98765432109876543210"
        if not permitir_exemplo and (not re.fullmatch(r"\d{10,}",nid) or len(set(nid))<3 or sequencial):
            raise ErroOnboarding("ID oficial Nyroh real obrigatório, BM parceira com pelo menos 10 dígitos")
        oid = "onb-" + secrets.token_hex(6); token = secrets.token_urlsafe(24)
        if email_oficial and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+",email_oficial.strip()):
            raise ErroOnboarding("e-mail oficial inválido")
        self.cx.execute("INSERT INTO onboardings VALUES(?,?,?,?,?,?, 'aberto',?)",
                        (oid,empresa.strip(),contato.strip(),sha(token),nyroh_id,agora(),email_oficial.strip()))
        for chave,_,_,_ in PASSOS:
            self.cx.execute("INSERT INTO passos VALUES(?,?,'{}','pendente',?)",(oid,chave,agora()))
        self.cx.commit(); self.auditar(oid,"criado",{"empresa":empresa})
        return {"id":oid,"token":token,"link":"/o/"+token}

    def por_token(self, token):
        r = self.cx.execute("SELECT * FROM onboardings WHERE token_hash=?",(sha(token),)).fetchone()
        if not r: raise ErroOnboarding("link inválido ou revogado")
        return dict(r)

    def estado(self, oid):
        linha=self.cx.execute("SELECT id,empresa,contato,nyroh_id,criado_em,status,email_oficial FROM onboardings WHERE id=?",(oid,)).fetchone()
        if not linha: raise ErroOnboarding("onboarding não encontrado")
        ob=dict(linha); ob["email_oficial"]=ob.get("email_oficial") or ""
        passos = []
        for chave,titulo,desc,ativos in PASSOS:
            p = self.cx.execute("SELECT * FROM passos WHERE onboarding_id=? AND chave=?",(oid,chave)).fetchone()
            if not p:
                self.cx.execute("INSERT INTO passos VALUES(?,?,'{}','pendente',?)",(oid,chave,agora())); self.cx.commit()
                p = self.cx.execute("SELECT * FROM passos WHERE onboarding_id=? AND chave=?",(oid,chave)).fetchone()
            pedidos = [dict(x) for x in self.cx.execute("SELECT * FROM pedidos WHERE onboarding_id=? AND ativo IN (%s)" %
                       (",".join("?"*len(ativos)) or "''"), (oid,*ativos))] if ativos else []
            passos.append({"chave":chave,"titulo":titulo,"descricao":desc,"ativos":ativos,
                           "status":p["status"],"dados":(json.loads(p["dados"]) if p["dados"] and p["dados"].strip().startswith("{") else {}),"pedidos":pedidos})
        pedidos = [dict(x) for x in self.cx.execute("SELECT * FROM pedidos WHERE onboarding_id=? ORDER BY criado_em",(oid,))]
        confs = [dict(x) for x in self.cx.execute("SELECT * FROM conferencias WHERE onboarding_id=? ORDER BY id",(oid,))]
        for c in confs: c["resultado"] = json.loads(c["resultado"])
        prontos = sum(1 for p in passos if p["status"]=="pronto")
        return {"onboarding":ob,"passos":passos,"pedidos":pedidos,"conferencias":confs,
                "prontos":prontos,"total":len(PASSOS)}

    def registrar_passo(self, token, chave, dados, fetcher=None):
        ob = self.por_token(token)
        if chave not in [p[0] for p in PASSOS]: raise ErroOnboarding("passo desconhecido")
        ativos_passo=[p[3] for p in PASSOS if p[0]==chave][0]
        permitidos={"dono_confirmado","nivel","empresa","site"}|{"ident_"+a for a in ativos_passo}
        for k,v in dados.items():
            if k not in permitidos: raise ErroOnboarding(f"campo não permitido: {k}")
            if isinstance(v,str): validar_sem_segredo(v)
        nivel = dados.get("nivel","parceiro")
        if nivel not in NIVEIS: raise ErroOnboarding("nível de acesso inválido")
        if nivel=="admin_total_excecao":
            raise ErroOnboarding("admin total não é escolhido pelo cliente. Operador aprova com contrato e devolução")
        if chave=="empresa_dominio":
            host=urllib.parse.urlparse(normalizar_url(dados.get("site",""))).hostname or ""
            if host.removeprefix("www.")!=dados.get("ident_dominio","").removeprefix("www."):
                raise ErroOnboarding("domínio informado não bate com o site")
        ordem=[p[0] for p in PASSOS]; pos=ordem.index(chave)
        for anterior in ordem[:pos]:
            linha=self.cx.execute("SELECT status FROM passos WHERE onboarding_id=? AND chave=?",(ob["id"],anterior)).fetchone()
            st=linha[0] if linha else "pendente"
            if st in ("pendente","recusado"): raise ErroOnboarding("faça os passos na ordem, um por vez")
        if dados.get("dono_confirmado")!="sim" and chave!="revisao":
            raise ErroOnboarding("confirme que o ativo continua sendo da sua empresa")
        ativos = [p[3] for p in PASSOS if p[0]==chave][0]
        for ativo in ativos:
            atual=self.cx.execute("SELECT status FROM pedidos WHERE onboarding_id=? AND ativo=?",(ob["id"],ativo)).fetchone()
            if atual and atual[0]=="revogado":
                raise ErroOnboarding(f"{ROTULO.get(ativo,ativo)} está revogado. Operador reabre com motivo")
        for ativo in ativos:
            atual=self.cx.execute("SELECT status FROM pedidos WHERE onboarding_id=? AND ativo=?",(ob["id"],ativo)).fetchone()
            if atual and atual[0]=="recebido": continue
            ident = (dados.get("ident_"+ativo) or "").strip()
            if len(set(ident.lower()))<=2 or ident.lower() in ("teste","exemplo","xxx","abc"):
                raise ErroOnboarding(f"identificador placeholder recusado para {ROTULO.get(ativo,ativo)}")
            if not conferir_fixture({ativo:ident})[ativo]["formato_ok"]:
                raise ErroOnboarding(f"identificador inválido para {ROTULO.get(ativo,ativo)}")
            instrucao = INSTRUCAO.get(ativo,"Autorize acesso oficial Nyroh, sem senha.")
            if ativo.startswith("google"):
                instrucao += f" E-mail oficial Nyroh: {ob.get('email_oficial') or 'configurar com operador antes de enviar'}."
            if ativo in ("bm","pagina","instagram","whatsapp","conta_anuncio","pixel"):
                instrucao += f" ID oficial Nyroh: {ob['nyroh_id']}."
            pid = "ped-" + sha(ob["id"]+ativo)[:12]
            self.cx.execute("""INSERT INTO pedidos VALUES(?,?,?,?,?,?, 'pendente','',?,?)
              ON CONFLICT(onboarding_id,ativo) DO UPDATE SET identificador=excluded.identificador,
              nivel=excluded.nivel,instrucao=excluded.instrucao,status='pendente',evidencia='',atualizado_em=excluded.atualizado_em
              WHERE pedidos.status NOT IN ('recebido','revogado')""",
              (pid,ob["id"],ativo,ident,nivel,instrucao,agora(),agora()))
        sts=[r[0] for r in self.cx.execute("SELECT status FROM pedidos WHERE onboarding_id=? AND ativo IN (%s)" %
             (",".join("?"*len(ativos)) or "''"),(ob["id"],*ativos))] if ativos else []
        status_passo="pronto" if sts and all(x=="recebido" for x in sts) else "aguardando"
        anterior=self.cx.execute("SELECT dados FROM passos WHERE onboarding_id=? AND chave=?",(ob["id"],chave)).fetchone()
        if not anterior:
            self.cx.execute("INSERT INTO passos VALUES(?,?,'{}','pendente',?)",(ob["id"],chave,agora())); self.cx.commit()
            anterior=("{}" ,)
        if anterior:
            dados_ant=json.loads(anterior[0] or "{}")
            for ativo in ativos:
                atual=self.cx.execute("SELECT status,identificador FROM pedidos WHERE onboarding_id=? AND ativo=?",(ob["id"],ativo)).fetchone()
                if atual and atual[0]=="recebido":
                    dados["ident_"+ativo]=atual[1]
                    dados.setdefault("avisos",[]).append(f"{ROTULO.get(ativo,ativo)} recebido preservado, identificador não alterado")
        if status_passo=="pronto":
            raise ErroOnboarding("passo já pronto. Reabrir só pelo operador")
        self.cx.execute("UPDATE passos SET dados=?,status=?,atualizado_em=? WHERE onboarding_id=? AND chave=?",
                        (json.dumps(dados,ensure_ascii=False),status_passo,agora(),ob["id"],chave)); self.cx.commit()
        self.auditar(ob["id"],"passo_registrado",{"passo":chave,"nivel":nivel})
        if chave=="empresa_dominio":
            host=urllib.parse.urlparse(normalizar_url(dados.get("site",""))).hostname or ""
            if host.removeprefix("www.")!=dados.get("ident_dominio","").removeprefix("www."):
                raise ErroOnboarding("domínio informado não bate com o site")
        site = dados.get("site") or dados.get("ident_site")
        if chave=="empresa_dominio" and site:
            resultado = conferir_publico(site, fetcher=fetcher)
            self.cx.execute("INSERT INTO conferencias(onboarding_id,tipo,resultado,criado_em) VALUES(?,?,?,?)",
                            (ob["id"],"publico",json.dumps(resultado,ensure_ascii=False),agora())); self.cx.commit()
            self.auditar(ob["id"],"conferencia_publica",{"site":site,"ok":resultado["site_ok"]})
        conf_cruz=self.cx.execute("SELECT resultado FROM conferencias WHERE onboarding_id=? ORDER BY id DESC LIMIT 1",(ob["id"],)).fetchone()
        if conf_cruz and chave in ("pagina_instagram","whatsapp"):
            r=json.loads(conf_cruz[0]); alertas=[]
            if chave=="pagina_instagram":
                if r.get("instagram") and dados.get("ident_instagram","").lstrip("@").lower()!=r["instagram"].lower():
                    alertas.append("Instagram declarado diverge do Instagram no site")
                if r.get("facebook") and dados.get("ident_pagina","").lower().replace(" ","") not in r["facebook"].lower().replace("-",""):
                    alertas.append("Página declarada pode divergir do Facebook no site")
            wa_site=r.get("whatsapp") or ""; wa_site=wa_site if wa_site.startswith("55") else "55"+wa_site
            if chave=="whatsapp" and r.get("whatsapp") and dados.get("ident_whatsapp")!=wa_site:
                alertas.append("WhatsApp declarado diverge do WhatsApp no site")
            if alertas:
                dados["alerta"]="; ".join(alertas)
                self.cx.execute("UPDATE passos SET dados=? WHERE onboarding_id=? AND chave=?",
                                (json.dumps(dados,ensure_ascii=False),ob["id"],chave)); self.cx.commit()
        if chave=="pixel_codigo":
            pid=dados.get("ident_pixel","")
            conf=self.cx.execute("SELECT resultado FROM conferencias WHERE onboarding_id=? ORDER BY id DESC LIMIT 1",(ob["id"],)).fetchone()
            if conf:
                site_pixel=json.loads(conf[0]).get("pixel_meta")
                dados["pixel_confere_com_site"]=bool(site_pixel and site_pixel==pid)
                if site_pixel and site_pixel!=pid:
                    dados["alerta"]="pixel informado diverge do pixel encontrado no site"
                    dados["codigo_instalacao"]=""
            if not dados.get("alerta"):
             dados["codigo_instalacao"]=("<script>!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?"
              "n.callMethod.apply(n,arguments):n.queue.push(arguments)};n.push=n;n.loaded=!0;n.version='2.0';"
              "n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];"
              "s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');"
              f"fbq('init','{pid}');fbq('track','PageView');</script>")
            conf2=self.cx.execute("SELECT resultado FROM conferencias WHERE onboarding_id=? ORDER BY id DESC LIMIT 1",(ob["id"],)).fetchone()
            if conf2:
                r=json.loads(conf2[0])
                dados["codigo_gtm"]=(f"<!-- GTM {r['gtm']} ja encontrado no site -->" if r.get("gtm")
                    else "Criar contêiner GTM oficial da empresa e instalar o código gerado pelo Google.")
                dados["codigo_ga4"]=(f"<script async src='https://www.googletagmanager.com/gtag/js?id={r['ga4']}'></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','{r['ga4']}');</script>" if r.get("ga4")
                    else "Criar propriedade GA4 oficial da empresa e instalar a tag gerada pelo Google.")
            self.cx.execute("UPDATE passos SET dados=? WHERE onboarding_id=? AND chave=?",
                            (json.dumps(dados,ensure_ascii=False),ob["id"],chave)); self.cx.commit()
        if chave=="revisao":
            sts=[r[0] for r in self.cx.execute("SELECT status FROM pedidos WHERE onboarding_id=?",(ob["id"],))]
            novo="pronto" if sts and all(x=="recebido" for x in sts) else "aguardando"
            self.cx.execute("UPDATE passos SET status=?,atualizado_em=? WHERE onboarding_id=? AND chave='revisao'",(novo,agora(),ob["id"])); self.cx.commit()
        return self.estado(ob["id"])

    TRANSICOES={"pendente":{"recebido","recusado","revogado"},"recusado":{"pendente","revogado"},
                "recebido":{"revogado"},"revogado":set(),"encerrado":set()}
    def verificar_pedido(self, oid, ativo, status, evidencia, verificador=os.environ.get("OPERADOR_NOME","operador-autenticado")):
        ob=self.cx.execute("SELECT status FROM onboardings WHERE id=?",(oid,)).fetchone()
        if ob and ob[0]=="link_revogado" and verificador!="cliente_revogando":
            raise ErroOnboarding("link revogado, operador não verifica nem aprova")
        if status not in ("recebido","recusado","revogado","pendente"): raise ErroOnboarding("status inválido")
        atual=self.cx.execute("SELECT status FROM pedidos WHERE onboarding_id=? AND ativo=?",(oid,ativo)).fetchone()
        if not atual: raise ErroOnboarding("pedido não encontrado")
        if status!=atual[0] and status not in self.TRANSICOES[atual[0]]:
            raise ErroOnboarding(f"transição proibida: {atual[0]} para {status}")
        if status=="recebido":
            m=re.match(r"^(painel_oficial|api_oficial|print_conferido):\s*(.{12,})$",evidencia.strip())
            if not m: raise ErroOnboarding("recebido exige evidência oficial estruturada com referência")
            ped=self.cx.execute("SELECT identificador FROM pedidos WHERE onboarding_id=? AND ativo=?",(oid,ativo)).fetchone()
            ob=self.cx.execute("SELECT nyroh_id FROM onboardings WHERE id=?",(oid,)).fetchone()
            if ped[0] not in evidencia or ob[0] not in evidencia:
                raise ErroOnboarding("evidência precisa citar identificador do ativo e ID oficial Nyroh")
        cur = self.cx.execute("UPDATE pedidos SET status=?,evidencia=?,atualizado_em=? WHERE onboarding_id=? AND ativo=?",
                              (status,evidencia,agora(),oid,ativo)); self.cx.commit()
        if cur.rowcount==0: raise ErroOnboarding("pedido não encontrado")
        self.auditar(oid,"pedido_"+status,{"ativo":ativo,"evidencia":evidencia,"verificador":verificador})
        self._recalcular(oid)
        return self.estado(oid)

    def _recalcular(self, oid):
        for chave,_,_,ativos in PASSOS:
            if not ativos: continue
            sts = [r[0] for r in self.cx.execute("SELECT status FROM pedidos WHERE onboarding_id=? AND ativo IN (%s)" %
                   ",".join("?"*len(ativos)),(oid,*ativos))]
            novo = "pronto" if sts and all(s=="recebido" for s in sts) else (
                   "recusado" if "recusado" in sts else "aguardando" if sts else "pendente")
            self.cx.execute("UPDATE passos SET status=?,atualizado_em=? WHERE onboarding_id=? AND chave=?",
                            (novo,agora(),oid,chave))
        sts=[r[0] for r in self.cx.execute("SELECT status FROM pedidos WHERE onboarding_id=?",(oid,))]
        rev=self.cx.execute("SELECT status FROM passos WHERE onboarding_id=? AND chave='revisao'",(oid,)).fetchone()
        if rev and rev[0]!="pendente":
            novo="pronto" if sts and all(x=="recebido" for x in sts) else "aguardando"
            self.cx.execute("UPDATE passos SET status=?,atualizado_em=? WHERE onboarding_id=? AND chave='revisao'",(novo,agora(),oid))
        self.cx.commit()

    def aprovar_admin_total(self, oid, ativo, contrato_ref, autorizacao_ref, plano_devolucao, aprovador):
        ob=self.cx.execute("SELECT status FROM onboardings WHERE id=?",(oid,)).fetchone()
        if ob and ob[0]=="link_revogado": raise ErroOnboarding("link revogado, admin total bloqueado")
        if ativo not in ("bm","pagina","instagram","conta_anuncio","pixel"):
            raise ErroOnboarding("admin total só se aplica a ativo Meta")
        if len(contrato_ref.strip())<12 or len(autorizacao_ref.strip())<12 or len(plano_devolucao.strip())<40 or "devolver" not in plano_devolucao.lower():
            raise ErroOnboarding("admin total exige contrato, autorização e plano de devolução completos")
        cur=self.cx.execute("UPDATE pedidos SET nivel='admin_total_excecao',atualizado_em=? WHERE onboarding_id=? AND ativo=? AND status='pendente'",
                            (agora(),oid,ativo)); self.cx.commit()
        if cur.rowcount==0: raise ErroOnboarding("pedido pendente não encontrado")
        self.auditar(oid,"admin_total_aprovado",{"ativo":ativo,"contrato":contrato_ref,
                     "autorizacao":autorizacao_ref,"plano_devolucao":plano_devolucao,"aprovador":aprovador})
        return self.estado(oid)

    def reabrir_pedido(self, oid, ativo, motivo, operador_nome):
        ob=self.cx.execute("SELECT status FROM onboardings WHERE id=?",(oid,)).fetchone()
        if ob and ob[0]=="link_revogado": raise ErroOnboarding("link revogado, reabrir bloqueado")
        if len(motivo.strip())<12: raise ErroOnboarding("reabrir exige motivo registrado")
        cur=self.cx.execute("UPDATE pedidos SET status='pendente',evidencia='',atualizado_em=? WHERE onboarding_id=? AND ativo=? AND status='revogado'",
                            (agora(),oid,ativo)); self.cx.commit()
        if cur.rowcount==0: raise ErroOnboarding("pedido revogado não encontrado")
        self.auditar(oid,"pedido_reaberto",{"ativo":ativo,"motivo":motivo,"operador":operador_nome})
        self._recalcular(oid); return self.estado(oid)

    def autocriacao_revogar(self, aid, motivo):
        if len(motivo.strip())<12: raise ErroOnboarding("revogar autocriação exige motivo registrado")
        cur=self.cx.execute("UPDATE autocriacao SET estado='revogado',prova=prova||? WHERE id=? AND estado='promovido'",
                            (json.dumps({"revogacao_motivo":motivo}),aid))
        self.cx.commit()
        if cur.rowcount==0: raise ErroOnboarding("autocriação promovida não encontrada")
        return {"id":aid,"estado":"revogado","motivo":motivo}

    def revogar_link(self, oid):
        self.cx.execute("UPDATE pedidos SET status='encerrado',atualizado_em=? WHERE onboarding_id=? AND status IN ('pendente','recusado')",(agora(),oid))
        self.cx.execute("UPDATE onboardings SET token_hash=?,status='link_revogado' WHERE id=?",(sha(secrets.token_urlsafe(24)),oid))
        self.cx.commit(); self.auditar(oid,"link_revogado",{})

    def trilha_valida(self, oid):
        anterior="inicio"
        for r in self.cx.execute("SELECT * FROM auditoria WHERE onboarding_id=? ORDER BY id",(oid,)):
            if r["hash_anterior"]!=anterior: return False
            corpo=json.dumps({"oid":oid,"evento":r["evento"],"detalhe":json.loads(r["detalhe"]),
                              "ant":anterior,"em":r["criado_em"]},sort_keys=True,ensure_ascii=False)
            if sha(corpo)!=r["hash"]: return False
            anterior=r["hash"]
        cab=self.cx.execute("SELECT * FROM trilha_cabeca WHERE onboarding_id=?",(oid,)).fetchone()
        total=self.cx.execute("SELECT COUNT(*) FROM auditoria WHERE onboarding_id=?",(oid,)).fetchone()[0]
        externa=os.path.join(BASE,"estado","trilhas",self.db_id+"-"+sha(os.path.realpath(self.db))[:8],oid+".json")
        if not os.path.isfile(externa): return False
        ext=json.load(open(externa))
        return bool(cab) and cab["hash"]==anterior and cab["total"]==total and ext=={"hash":anterior,"total":total}

    def vigia(self, horas=24):
        """Script barato. Silêncio sem novidade, wake só grave ou parado."""
        limite = (datetime.now(timezone.utc)-timedelta(hours=horas)).isoformat(); eventos=[]
        for r in self.cx.execute("SELECT * FROM pedidos WHERE status IN ('recusado','pendente','revogado')"):
            grave = r["status"] in ("recusado","revogado")
            parado = r["status"]=="pendente" and r["atualizado_em"]<limite
            if not (grave or parado): continue
            vezes=self.cx.execute("SELECT COUNT(*) FROM auditoria WHERE onboarding_id=? AND evento=? AND detalhe LIKE ?",
                    (r["onboarding_id"],"pedido_"+r["status"],f'%"ativo": "{r["ativo"]}"%')).fetchone()[0]
            chave = f"{r['id']}:{r['status']}:{vezes}"
            cur = self.cx.execute("INSERT OR IGNORE INTO wake VALUES(?,?,?)",
                (chave,json.dumps({"pedido":r["id"],"ativo":r["ativo"],"status":r["status"],"grave":grave}),agora()))
            self.cx.commit()
            if cur.rowcount: eventos.append({"pedido":r["id"],"ativo":r["ativo"],"status":r["status"],"grave":grave})
        return eventos

    def autocriacao_promover(self, nome, construtor, auditor, teste_ruim_reprova, teste_bom_aprova, evidencia=""):
        if not construtor.strip() or not auditor.strip() or construtor.strip().lower()==auditor.strip().lower():
            raise ErroOnboarding("auditor precisa ser diferente do construtor")
        caminho=os.path.realpath(os.path.join(BASE,nome))
        if not caminho.startswith(os.path.join(BASE,"scripts")+os.sep) or not caminho.endswith(".py") or not os.path.isfile(caminho):
            raise ErroOnboarding("script candidato precisa ser .py dentro de scripts/")
        def limpo(x):
            mapa=str.maketrans("аеорсхуАВЕКМНОРСТХαβγδεζηθικλμνξοπρστυφχψω","aeopcxyABEKMHOPCTXabgdezhqiklmnxoprstyfxpw")
            x=unicodedata.normalize("NFKD",x.translate(mapa)).encode("ascii","ignore").decode()
            return re.sub(r"[^a-z0-9]","",x.lower()).translate(str.maketrans("l1","ii"))
        if limpo(construtor)==limpo(auditor): raise ErroOnboarding("auditor precisa ser diferente do construtor")
        m=re.search(r"(testes/[A-Za-z0-9_./-]+\.py)",evidencia)
        if not m or not os.path.isfile(os.path.join(BASE,m.group(1))):
            raise ErroOnboarding("evidência precisa citar arquivo de testes/ existente")
        import shutil,subprocess,tempfile
        with tempfile.TemporaryDirectory() as sandbox:
            for pasta in ("app","scripts","testes"):
                shutil.copytree(os.path.join(BASE,pasta),os.path.join(sandbox,pasta),
                                ignore=shutil.ignore_patterns("__pycache__"))
            r=subprocess.run([sys.executable,"-m","unittest",m.group(1).replace("/",".").removesuffix(".py")],
                             cwd=sandbox,capture_output=True,text=True,timeout=120,
                             env={"PATH":os.environ.get("PATH",""),"PYTHONDONTWRITEBYTECODE":"1","HOME":sandbox})
        if r.returncode!=0: raise ErroOnboarding("teste da autocriação falhou ao rodar")
        nome=os.path.relpath(caminho,BASE)
        hash_script=hashlib.sha256(open(caminho,"rb").read()).hexdigest()
        if nome not in evidencia: raise ErroOnboarding("evidência precisa citar o script promovido")
        conteudo_teste=open(os.path.join(BASE,m.group(1))).read()
        if os.path.basename(nome) not in conteudo_teste or re.search(r"assert(True\(1\)|Equal\(1,1\))",conteudo_teste):
            raise ErroOnboarding("teste citado não testa o script promovido")
        revogado=self.cx.execute("SELECT prova FROM autocriacao WHERE nome=? AND estado='revogado' ORDER BY criado_em DESC LIMIT 1",(nome,)).fetchone()
        if revogado and hash_script in revogado[0]:
            raise ErroOnboarding("repromover após revogar exige script alterado e prova nova")
        if self.cx.execute("SELECT 1 FROM autocriacao WHERE nome=? AND estado='promovido'",(nome,)).fetchone():
            raise ErroOnboarding("script já promovido, duplicado recusado")
        if not (teste_ruim_reprova and teste_bom_aprova): raise ErroOnboarding("script precisa reprovar caso ruim e aprovar caso bom")
        if len(evidencia.strip())<20: raise ErroOnboarding("autocriação exige evidência dos testes, arquivo e resultado")
        aid="auto-"+sha(nome+agora())[:10]
        self.cx.execute("INSERT INTO autocriacao VALUES(?,?,'promovido',?,?,?,?)",
            (aid,nome,construtor,auditor,json.dumps({"ruim_reprova":True,"bom_aprova":True,"evidencia":evidencia,"sha256":hash_script,"sha256_teste":hashlib.sha256(open(os.path.join(BASE,m.group(1)),"rb").read()).hexdigest()}),agora()))
        self.cx.commit(); return aid

def validar_sem_segredo(v):
    limpo=unicodedata.normalize("NFKD",str(v).lower().translate(str.maketrans("аеорсхуαβγδεζηθικλμνξοπρστυφχψω","aeopcxyabgdezhqiklmnxoprstyfxpw"))).encode("ascii","ignore").decode()
    palavras=[w.translate(str.maketrans("340157","eaoist")) if any(c.isalpha() for c in w) else w for w in re.findall(r"[a-z0-9]+",limpo)]
    fortes={"senha","password","pwd","passcode","secret","credential","verification","bearer","apikey"}
    fracas={"pin","pass","codigo","2fa","token","otp","segredo","verificacao","credencial",
            "credenciais","chave","auth","autenticacao","acesso","login","usuario","code","entrada","secreto","secreta","private"}
    legitimas={"tecnologia","digital","barras","ouro","empresa","solucoes","solutions","servicos","brasil","ltda","livre","house","mestra","total","direto","labs","certa","seguro","tech"}
    segredo_apos=any(palavras[i] in fracas and i+1<len(palavras) and palavras[i+1] not in legitimas
                     and len(palavras[i+1])>=3 for i in range(len(palavras)))
    junto="".join(palavras).translate(str.maketrans("340157","eaoist"))
    letras_soltas="".join(x for x in palavras if len(x)==1)
    colada=any(re.match(r"(codigo|token|pin|pass|auth|otp|chave|login)\d",w) for w in palavras)
    if (colada or fortes.intersection(palavras) or segredo_apos or "senha" in junto or "password" in junto
        or "onetime" in junto or "accesskey" in junto or "apikey" in junto or "privatekey" in junto
        or any(x in letras_soltas for x in ("password","codigo","token","pin","otp","senha"))):
        raise ErroOnboarding("senha ou código de verificação nunca é pedido nem aceito")

def normalizar_url(site):
    site=site.strip()
    if not re.match(r"https?://",site): site="https://"+site
    return site

def host_publico(host):
    if not host or host.lower() in ("localhost",) or host.lower().endswith(".local"): return False
    try:
        infos=socket.getaddrinfo(host,443)
        def ok(ip):
            a=ipaddress.ip_address(ip)
            # proxy DNS deste ambiente resolve nome publico para 198.18.0.0/15
            if a in ipaddress.ip_network("198.18.0.0/15"):
                try: ipaddress.ip_address(host); return False
                except Exception: return True
            return a.is_global
        return all(ok(i[4][0]) for i in infos)
    except Exception:
        try: return ipaddress.ip_address(host).is_global
        except Exception: return False

def buscar_publico(url):
    host=urllib.parse.urlparse(url).hostname or ""
    if not host_publico(host): raise ErroOnboarding("endereço interno bloqueado na conferência pública")
    req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0 NyrohOnboardingCheck/1.0"})
    class SemRedirectInterno(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,req,fp,code,msg,headers,newurl):
            if not host_publico(urllib.parse.urlparse(newurl).hostname or ""):
                raise ErroOnboarding("redirect para endereço interno bloqueado")
            return super().redirect_request(req,fp,code,msg,headers,newurl)
    opener=urllib.request.build_opener(SemRedirectInterno)
    with opener.open(req,timeout=12) as r:
        return r.status, r.geturl(), r.read(600000).decode("utf-8","ignore")

def conferir_publico(site, fetcher=None, fonte=None):
    """Conferência pública real quando der. Não prova acesso em conta."""
    url=normalizar_url(site); host=urllib.parse.urlparse(url).hostname or ""
    out={"url":url,"host":host,"dns_ok":False,"site_ok":False,"status":None,"titulo":"",
         "pixel_meta":None,"gtm":None,"ga4":None,"instagram":None,"facebook":None,"whatsapp":None,
         "google_verificacao":False,"schema":False,"fonte":fonte or ("fixture" if fetcher else "publico")}
    out["dns_ok"]=host_publico(host)
    if not out["dns_ok"]: out["erro_dns"]="host não público ou não resolve"
    try:
        status,final,corpo=(fetcher or buscar_publico)(url)
        out.update(status=status,url_final=final,site_ok=200<=status<400)
        m=re.search(r"<title[^>]*>(.*?)</title>",corpo,re.I|re.S); out["titulo"]=html.unescape(re.sub(r"\s+"," ",m.group(1)).strip())[:160] if m else ""
        for chave,padrao in [("pixel_meta",r"fbq\(['\"]init['\"],\s*['\"](\d+)"),
                             ("gtm",r"(GTM-[A-Z0-9]+)"),("ga4",r"(G-[A-Z0-9]{6,})"),
                             ("instagram",r"instagram\.com/([A-Za-z0-9_.]+)"),
                             ("facebook",r"facebook\.com/([A-Za-z0-9_.\-]+)"),
                             ("whatsapp",r"(?:wa\.me/|api\.whatsapp\.com/send\?phone=)(\d+)")]:
            m=re.search(padrao,corpo,re.I); out[chave]=m.group(1) if m else None
        out["google_verificacao"]=bool(re.search(r"google-site-verification",corpo,re.I))
        out["schema"]=bool(re.search(r"application/ld\+json",corpo,re.I))
    except Exception as e: out["erro_site"]=str(e)[:200]
    return out

def conferir_fixture(ativos):
    """Adaptador fixture: valida formato e dono declarado. Não é conta real."""
    regras={"bm":r"^\d{10,}$","conta_anuncio":r"^(act_)?\d{10,}$","pixel":r"^\d{10,}$",
            "pagina":r"^[A-Za-zÀ-ÿ0-9 .&'\-]{3,}$","instagram":r"^@?[A-Za-z0-9_.]{2,}$",
            "whatsapp":r"^55[1-9]\d9\d{8}$",
            "google_business":r"^[A-Za-zÀ-ÿ0-9 .&'\-]{3,}$","google_ads":r"^\d{3}-\d{3}-\d{4}$",
            "dominio":r"^(?!-)[A-Za-z0-9\-]{1,63}(?<!-)(\.(?!-)[A-Za-z0-9\-]{1,63}(?<!-))*\.[A-Za-z]{2,}$"}
    return {a:{"formato_ok":bool(re.match(regras.get(a,r"^.{2,}$"),str(v).strip())),
               "fonte":"fixture","conta_real_provada":False} for a,v in ativos.items()}

CSS="""*{box-sizing:border-box}body{font-family:Inter,system-ui,sans-serif;background:#fafaf7;color:#171713;margin:0}
.top{display:flex;justify-content:space-between;padding:22px 40px;font-weight:650}.wrap{display:grid;grid-template-columns:300px 1fr 320px;gap:28px;max-width:1440px;margin:30px auto;padding:0 32px;align-items:start}
.num{font-size:150px;font-weight:800;line-height:.95;letter-spacing:-6px}.mut{color:#6d6d66}.bar{height:7px;background:#e7e7df;border-radius:9px;overflow:hidden}.bar i{display:block;height:100%;background:#18b957}
.card{background:#fff;border:1px solid #e8e8df;border-radius:26px;padding:42px;box-shadow:0 18px 50px #0000000d}h1{font-size:44px;letter-spacing:-1.5px;margin:14px 0}
.pill{display:inline-block;background:#eaf2ff;color:#1557b0;padding:7px 13px;border-radius:99px;font-weight:700}
input,select,textarea{width:100%;padding:15px;border:1px solid #ddd;border-radius:13px;margin:6px 0 14px;font-size:16px}
button{width:100%;background:#171713;color:#fff;border:0;border-radius:16px;padding:19px;font-size:19px;font-weight:750;cursor:pointer}
.seg{display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px;background:#f4f7fa;border-radius:16px;padding:18px;margin:22px 0}
.item{display:flex;gap:12px;padding:13px;border-radius:15px}.item.agora{background:#eef5ff}.ok{color:#0a9b4a;font-weight:800}.dot{width:30px;height:30px;border-radius:50%;background:#eee;display:grid;place-items:center;flex:none}
@media(max-width:900px){.wrap{grid-template-columns:1fr}.num{font-size:90px}h1{font-size:34px}.top{padding:18px}}"""

def pagina(estado, token):
    csrf=sha("csrf:"+token)[:24]
    passos=estado["passos"]; prontos=estado["prontos"]
    atual=next((p for p in passos if p["status"] in ("pendente","recusado")),passos[-1]); idx=passos.index(atual)+1
    campos=""
    for ativo in atual["ativos"]:
        campos+=f'<label>{ROTULO.get(ativo,ativo)}<input name="ident_{ativo}" placeholder="Identificador ou nome oficial"></label>'
    if atual["chave"]=="empresa_dominio":
        campos=f'<label>Empresa<input name="empresa" value="{html.escape(estado["onboarding"]["empresa"])}"></label><label>Site<input name="site" placeholder="suaempresa.com.br"></label>'+campos
    for alerta in [p["dados"].get("alerta") for p in passos if p["dados"].get("alerta")]:
        campos+=f'<p><b>Alerta:</b> {html.escape(alerta)}</p>'
    if atual["chave"]=="pixel_codigo":
        campos+='<p class="mut">Multilogin só se Thomas aprovar. Padrão é acesso oficial. Código de instalação é gerado depois da conferência, nunca compartilhe código de verificação.</p>'
    lista="".join(f'<div class="item {"agora" if p is atual else ""}"><span class="dot">{"✓" if p["status"]=="pronto" else i+1}</span><div><b>{p["titulo"]}</b><div class="mut">{p["status"]}</div></div></div>' for i,p in enumerate(passos))
    pedidos="".join(f'<p><b>{ROTULO.get(p["ativo"],p["ativo"])}</b>, {p["status"]}<br><span class="mut">{html.escape(p["instrucao"])}</span></p>' for p in atual["pedidos"])
    if atual["chave"]=="revisao":
        pedidos="".join(f'<p><b>{ROTULO.get(p["ativo"],p["ativo"])}</b>, {p["status"]}<br>'
            f'<span class="mut">Identificador {html.escape(p["identificador"] or "não informado")}, nível {p["nivel"]}, ID oficial Nyroh {estado["onboarding"]["nyroh_id"]}</span><br>'
            f'<span class="mut">{html.escape(p["instrucao"])}</span>'
            + (f'<form method="post" action="/o/{token}/revogar/{p["ativo"]}"><input type="hidden" name="csrf" value="{csrf}"><button>Revogar {ROTULO.get(p["ativo"],p["ativo"])}</button></form>' if p["status"]!="revogado" else "")
            + '</p>' for p in estado["pedidos"])
        pedidos+=f'<form method="post" action="/o/{token}/revogar-link"><input type="hidden" name="csrf" value="{csrf}"><button>Revogar este link guiado</button></form>' 
        pd=next((p["dados"] for p in passos if p["chave"]=="pixel_codigo"),{})
        for alerta in [p["dados"].get("alerta") for p in passos if p["dados"].get("alerta")]: pedidos+=f'<p><b>Alerta:</b> {html.escape(alerta)}</p>'
        if pd.get("codigo_instalacao"): pedidos+=f'<p><b>Código de instalação</b><br><code>{html.escape(pd["codigo_instalacao"])}</code></p>'
        if pd.get("codigo_gtm"): pedidos+=f'<p><b>GTM</b><br><code>{html.escape(pd["codigo_gtm"])}</code></p>'
        if pd.get("codigo_ga4"): pedidos+=f'<p><b>GA4</b><br><code>{html.escape(pd["codigo_ga4"])}</code></p>' 
    return f"""<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Onboarding seguro Nyroh</title><style>{CSS}</style>
<div class="top"><span>Nyroh, Onboarding seguro</span><span class="mut">Precisa de ajuda? &nbsp; Sessão segura</span></div>
<main class="wrap"><section><div class="num">{prontos}</div><p><b>de {estado['total']} acessos prontos</b></p>
<div class="bar"><i style="width:{prontos*100//estado['total']}%"></i></div><p class="mut">Faltam {estado['total']-prontos}. Um passo por vez.</p><p>Leva menos de 1 minuto nesta etapa.</p></section>
<section class="card"><span class="pill">Etapa {idx} de {estado['total']}</span><h1>{"Conecte sua BM da Meta" if atual["chave"]=="meta_bm" else atual["titulo"]}</h1><p class="mut">{atual['descricao']}</p>
<div class="seg"><span><b>Você continua dono</b><br><small>Controle total</small></span><span><b>Parceiro oficial</b><br><small>Acesso revogável</small></span><span><b>Sem senha</b><br><small>Nunca pedimos</small></span></div>
{pedidos}<form method="post" action="/o/{token}/passo/{atual['chave']}"><input type="hidden" name="csrf" value="{csrf}">{campos}
<label>Nível de acesso<select name="nivel"><option value="parceiro">Parceiro oficial</option>
<option value="admin_operacional">Admin operacional</option></select></label>
<label><input type="checkbox" name="dono_confirmado" value="sim" style="width:auto"> Confirmo que o ativo continua sendo da minha empresa</label>
<p class="mut">Admin total não é padrão. Só exceção aprovada pelo operador com contrato e devolução.</p>
<button>Autorizar acesso oficial</button></form><p class="mut">Você poderá revogar a qualquer momento.</p></section>
<aside class="card"><b>Seu progresso</b><span class="mut"> {prontos} de {estado['total']}</span>{lista}<p class="mut">Seus dados estão protegidos.</p></aside></main>"""

def home():
    return f"""<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Gestor de Onboarding</title><style>{CSS}</style>
<div class="top"><span>Nyroh, Gestor de Onboarding</span><span class="mut">Operador</span></div>
<main class="wrap"><section><div class="num">8</div><p><b>passos sem burocracia</b></p></section>
<section class="card"><span class="pill">Novo cliente</span><h1>Gerar link guiado</h1>
<p class="mut">Cliente continua dono. Acesso oficial, sem senha. Token do operador em estado/operador-token.txt ou OPERADOR_TOKEN.</p>
<form method="post" action="/criar"><label>Token do operador<input name="operador_token" type="password" required></label><label>Empresa<input name="empresa" required></label>
<label>Contato<input name="contato"></label><label>ID oficial Nyroh<input name="nyroh_id" placeholder="ID da BM parceira Nyroh"></label><label>E-mail oficial Nyroh<input name="email_oficial" placeholder="redigido@example.com"></label>
<button>Gerar link guiado</button></form></section><aside class="card"><b>Regra</b><p class="mut">Parceiro ou admin operacional. Admin total só exceção com contrato, autorização e devolução.</p></aside></main>"""

def token_operador():
    if os.environ.get("OPERADOR_TOKEN"): return os.environ["OPERADOR_TOKEN"]
    caminho=os.path.join(BASE,"estado","operador-token.txt"); os.makedirs(os.path.dirname(caminho),exist_ok=True)
    if not os.path.exists(caminho):
        with open(caminho,"w") as f: f.write(secrets.token_urlsafe(24))
        os.chmod(caminho,0o600)
    return open(caminho).read().strip()

def servidor(loja, porta=8799, operador=None):
    operador=operador or token_operador()
    tentativas={}
    class H(BaseHTTPRequestHandler):
        def log_message(self,*a): pass
        def enviar(self,corpo,tipo="text/html; charset=utf-8",codigo=200):
            b=corpo.encode() if isinstance(corpo,str) else corpo
            self.send_response(codigo);self.send_header("Content-Type",tipo);self.send_header("Content-Length",str(len(b)))
            self.send_header("X-Content-Type-Options","nosniff");self.send_header("X-Frame-Options","DENY")
            self.send_header("Referrer-Policy","no-referrer");self.send_header("Cache-Control","no-store")
            self.send_header("Content-Security-Policy","default-src 'self'; style-src 'unsafe-inline'; form-action 'self'")
            self.end_headers();self.wfile.write(b)
        def form(self):
            n=int(self.headers.get("Content-Length",0)); dados=urllib.parse.parse_qs(self.rfile.read(n).decode())
            return {k:v[0] for k,v in dados.items()}
        def autorizado(self,dados=None):
            enviado=self.headers.get("X-Operador") or (dados or {}).get("operador_token","")
            return secrets.compare_digest(enviado,operador)
        def do_GET(self):
            try:
                if self.path=="/": return self.enviar(home())
                m=re.match(r"/o/([^/]+)$",self.path)
                if m:
                    import time
                    ip=self.client_address[0]+":"+sha(m.group(1))[:8]; agora_ts=time.time()
                    tentativas[ip]=[t for t in tentativas.get(ip,[]) if agora_ts-t<60]
                    if len(tentativas[ip])>=30: return self.enviar("muitas tentativas, aguarde",codigo=429)
                    try: ob=loja.por_token(m.group(1))
                    except Exception:
                        tentativas[ip].append(agora_ts); raise
                    return self.enviar(pagina(loja.estado(ob["id"]),m.group(1)))
                m=re.match(r"/api/estado/([^/]+)$",self.path)
                if m:
                    if not self.autorizado(): return self.enviar("operador não autorizado",codigo=401)
                    return self.enviar(json.dumps(loja.estado(m.group(1)),ensure_ascii=False),"application/json")
                return self.enviar("não encontrado",codigo=404)
            except Exception as e: return self.enviar(html.escape(str(e)),codigo=400)
        def do_POST(self):
            try:
                import time
                ip="post:"+self.client_address[0]; agora_ts=time.time()
                tentativas[ip]=[t for t in tentativas.get(ip,[]) if agora_ts-t<60]
                if len(tentativas[ip])>=60: return self.enviar("muitas tentativas, aguarde",codigo=429)
                tentativas[ip].append(agora_ts)
                dados=self.form()
                if self.path.startswith("/o/"):
                    token=self.path.split("/")[2]
                    if dados.pop("csrf","")!=sha("csrf:"+token)[:24]:
                        return self.enviar("CSRF inválido",codigo=403)
                if self.path=="/criar":
                    if not self.autorizado(dados): return self.enviar("operador não autorizado",codigo=401)
                    r=loja.criar(dados.get("empresa",""),dados.get("contato",""),dados.get("nyroh_id",""),email_oficial=dados.get("email_oficial",""))
                    return self.enviar(f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><main class="wrap"><section class="card"><h1>Link guiado pronto</h1><p><a href="{r["link"]}">{r["link"]}</a></p><p class="mut">ID interno {r["id"]}. Enviar ao cliente só com sim específico de Thomas.</p></section></main>')
                m=re.match(r"/o/([^/]+)/passo/([^/]+)$",self.path)
                if m:
                    loja.registrar_passo(m.group(1),m.group(2),dados)
                    ob=loja.por_token(m.group(1)); return self.enviar(pagina(loja.estado(ob["id"]),m.group(1)))
                m=re.match(r"/o/([^/]+)/revogar-link$",self.path)
                if m:
                    ob=loja.por_token(m.group(1)); loja.revogar_link(ob["id"])
                    return self.enviar("Link revogado. Peça um novo link ao operador.")
                m=re.match(r"/o/([^/]+)/revogar/([^/]+)$",self.path)
                if m:
                    ob=loja.por_token(m.group(1))
                    loja.verificar_pedido(ob["id"],m.group(2),"revogado","revogado pelo cliente no link guiado","cliente_revogando")
                    return self.enviar(pagina(loja.estado(ob["id"]),m.group(1)))
                m=re.match(r"/operador/([^/]+)/verificar$",self.path)
                if m:
                    if not self.autorizado(dados): return self.enviar("operador não autorizado",codigo=401)
                    est=loja.verificar_pedido(m.group(1),dados["ativo"],dados["status"],dados.get("evidencia",""),os.environ.get("OPERADOR_NOME","operador-autenticado"))
                    return self.enviar(json.dumps(est,ensure_ascii=False),"application/json")
                m=re.match(r"/operador/([^/]+)/admin-total$",self.path)
                if m:
                    if not self.autorizado(dados): return self.enviar("operador não autorizado",codigo=401)
                    est=loja.aprovar_admin_total(m.group(1),dados["ativo"],dados.get("contrato_ref",""),
                        dados.get("autorizacao_ref",""),dados.get("plano_devolucao",""),os.environ.get("OPERADOR_NOME","operador-autenticado"))
                    return self.enviar(json.dumps(est,ensure_ascii=False),"application/json")
                m=re.match(r"/operador/([^/]+)/reabrir$",self.path)
                if m:
                    if not self.autorizado(dados): return self.enviar("operador não autorizado",codigo=401)
                    est=loja.reabrir_pedido(m.group(1),dados["ativo"],dados.get("motivo",""),os.environ.get("OPERADOR_NOME","operador-autenticado"))
                    return self.enviar(json.dumps(est,ensure_ascii=False),"application/json")
                if self.path=="/operador/autocriacao/revogar":
                    if not self.autorizado(dados): return self.enviar("operador não autorizado",codigo=401)
                    return self.enviar(json.dumps(loja.autocriacao_revogar(dados["id"],dados.get("motivo",""))),"application/json")
                m=re.match(r"/operador/([^/]+)/revogar-link$",self.path)
                if m:
                    if not self.autorizado(dados): return self.enviar("operador não autorizado",codigo=401)
                    loja.revogar_link(m.group(1)); return self.enviar(json.dumps({"ok":True}),"application/json")
                return self.enviar("não encontrado",codigo=404)
            except Exception as e: return self.enviar(html.escape(str(e)),codigo=400)
    return ThreadingHTTPServer(("127.0.0.1",porta),H)

if __name__=="__main__":
    porta=int(os.environ.get("PORTA","8799")); print(f"http://127.0.0.1:{porta}")
    servidor(Loja(),porta).serve_forever()
