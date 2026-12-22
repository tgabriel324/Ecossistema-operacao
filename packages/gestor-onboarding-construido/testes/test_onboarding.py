import json,os,sys,tempfile,threading,unittest,urllib.parse,urllib.request
sys.path.insert(0,os.path.join(os.path.dirname(__file__),"..","app"))
from onboarding import Loja,ErroOnboarding,conferir_publico,conferir_fixture,servidor,PASSOS

HTML_FIXTURE="""<title>Empresa Exemplo</title><script>fbq('init','111222333444')</script>
<script src="https://www.googletagmanager.com/gtm.js?id=GTM-ABC123"></script>
<script>gtag('config','G-ABC12345')</script><meta name="google-site-verification" content="x">
<a href="https://instagram.com/empresa.exemplo">ig</a><a href="https://facebook.com/empresaexemplo">fb</a>
<a href="https://wa.me/5531999999999">wa</a><script type="application/ld+json">{}</script>"""

class Teste(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.loja=Loja(os.path.join(self.tmp.name,"t.sqlite3"))
        self.criado=self.loja.criar("Empresa Exemplo","contato","1357924680",email_oficial="redigido@example.com")
    def tearDown(self): self.tmp.cleanup()
    def passo(self,chave,**extra):
        dados={"dono_confirmado":"sim","nivel":"parceiro"}; dados.update(extra)
        return self.loja.registrar_passo(self.criado["token"],chave,dados,
            fetcher=lambda url:(200,url,HTML_FIXTURE))
    def test_link_token_hash_e_estado(self):
        est=self.loja.estado(self.criado["id"]); self.assertEqual(est["total"],8)
        linha=self.loja.cx.execute("SELECT token_hash FROM onboardings").fetchone()[0]
        self.assertNotIn(self.criado["token"],linha)
    def test_fluxo_completo_pedidos_e_releitura(self):
        self.passo("empresa_dominio",empresa="Empresa Exemplo",site="exemplo.com.br",ident_dominio="exemplo.com.br")
        self.passo("google",ident_google_business="Empresa Exemplo BH",ident_google_ads="123-456-7890")
        self.passo("meta_bm",ident_bm="1357924680"); self.passo("pagina_instagram",ident_pagina="Empresa Exemplo",ident_instagram="@empresa.exemplo")
        self.passo("whatsapp",ident_whatsapp="5531999999999"); self.passo("conta_anuncio",ident_conta_anuncio="act_9876543210")
        self.passo("pixel_codigo",ident_pixel="111222333444"); self.passo("revisao")
        est=self.loja.estado(self.criado["id"])
        self.assertEqual(len(est["pedidos"]),9); self.assertTrue(all(p["status"]=="pendente" for p in est["pedidos"]))
        self.assertEqual(est["conferencias"][0]["resultado"]["pixel_meta"],"111222333444")
        for p in est["pedidos"]:
            self.loja.verificar_pedido(self.criado["id"],p["ativo"],"recebido","painel_oficial: ativo "+p["identificador"]+" parceiro 1357924680 dono cliente")
        est2=Loja(self.loja.db).estado(self.criado["id"])  # gravado e relido
        self.assertEqual(est2["prontos"],8); self.assertTrue(self.loja.trilha_valida(self.criado["id"]))
    def test_recusado_revogado_e_evidencia(self):
        self.passo("empresa_dominio",empresa="Empresa Exemplo",site="exemplo.com.br",ident_dominio="exemplo.com.br")
        self.passo("google",ident_google_business="Empresa Exemplo BH",ident_google_ads="123-456-7890")
        self.passo("meta_bm",ident_bm="1357924680")
        with self.assertRaises(ErroOnboarding): self.loja.verificar_pedido(self.criado["id"],"bm","recebido","ok")
        self.loja.verificar_pedido(self.criado["id"],"bm","recusado","cliente recusou parceiro")
        self.assertEqual(self.loja.estado(self.criado["id"])["passos"][2]["status"],"recusado")
        self.loja.verificar_pedido(self.criado["id"],"bm","revogado","revogado pelo cliente")
        self.assertEqual([p for p in self.loja.estado(self.criado["id"])["pedidos"] if p["ativo"]=="bm"][0]["status"],"revogado")
    def test_senha_e_admin_total_bloqueados(self):
        with self.assertRaises(ErroOnboarding): self.passo("meta_bm",senha="x")
        with self.assertRaises(ErroOnboarding): self.passo("meta_bm",nivel="admin_total_excecao")
        with self.assertRaises(ErroOnboarding): self.passo("meta_bm",nivel="admin_total_excecao")
        self.passo("empresa_dominio",empresa="Empresa Exemplo",site="exemplo.com.br",ident_dominio="exemplo.com.br")
        self.passo("google",ident_google_business="Empresa Exemplo BH",ident_google_ads="123-456-7890")
        self.passo("meta_bm",ident_bm="1357924680")
        est=self.loja.aprovar_admin_total(self.criado["id"],"bm","contrato-assinado-123","autorizacao-registrada-456",
            "devolver admin em 30 dias com registro, prova e conferencia do dono","thomas")
        self.assertEqual([p for p in est["pedidos"] if p["ativo"]=="bm"][0]["nivel"],"admin_total_excecao")
    def test_conferencia_publica_e_fixture(self):
        r=conferir_publico("exemplo.com.br",fetcher=lambda u:(200,u,HTML_FIXTURE))
        self.assertTrue(r["site_ok"]); self.assertEqual(r["gtm"],"GTM-ABC123"); self.assertEqual(r["instagram"],"empresa.exemplo")
        f=conferir_fixture({"bm":"1357924680","whatsapp":"5531999999999"})
        self.assertTrue(all(v["formato_ok"] and not v["conta_real_provada"] for v in f.values()))
    def test_vigia_silencio_e_grave(self):
        self.assertEqual(self.loja.vigia(),[])
        self.passo("empresa_dominio",empresa="Empresa Exemplo",site="exemplo.com.br",ident_dominio="exemplo.com.br")
        self.passo("google",ident_google_business="Empresa Exemplo BH",ident_google_ads="123-456-7890")
        self.passo("meta_bm",ident_bm="1357924680"); self.assertEqual(self.loja.vigia(),[])
        self.loja.verificar_pedido(self.criado["id"],"bm","recusado","recusado")
        self.assertEqual(len(self.loja.vigia()),1); self.assertEqual(self.loja.vigia(),[])  # dedup
    def test_autocriacao_governada(self):
        with self.assertRaises(ErroOnboarding): self.loja.autocriacao_promover("x","a","a",True,True)
        with self.assertRaises(ErroOnboarding): self.loja.autocriacao_promover("x","a","b",False,True)
        self.assertTrue(self.loja.autocriacao_promover("scripts/vigia.py","a","b",True,True,"scripts/vigia.py testes/test_vigia_script.py ok"))
    def test_http_clicavel(self):
        srv=servidor(self.loja,0,operador="token-teste"); porta=srv.server_address[1]
        t=threading.Thread(target=srv.serve_forever,daemon=True); t.start()
        try:
            home=urllib.request.urlopen(f"http://127.0.0.1:{porta}/").read().decode()
            self.assertIn("Gerar link guiado",home)
            dados=urllib.parse.urlencode({"empresa":"Cliente HTTP","contato":"","nyroh_id":"1357924680","email_oficial":"redigido@example.com","operador_token":"token-teste"}).encode()
            criado=urllib.request.urlopen(f"http://127.0.0.1:{porta}/criar",dados).read().decode()
            import re; link=re.search(r'href="(/o/[^"]+)"',criado).group(1)
            pagina=urllib.request.urlopen(f"http://127.0.0.1:{porta}{link}").read().decode()
            self.assertIn("Empresa e domínio",pagina); self.assertIn("Sem senha",pagina)
            import re as _re; csrf=_re.search(r'name="csrf" value="([^"]+)"',pagina).group(1)
            dados=urllib.parse.urlencode({"empresa":"Cliente HTTP","site":"exemplo.com.br","ident_dominio":"exemplo.com.br",
                "dono_confirmado":"sim","nivel":"parceiro","csrf":csrf}).encode()
            # site real pode falhar rede, fluxo nao pode quebrar
            pagina2=urllib.request.urlopen(f"http://127.0.0.1:{porta}{link}/passo/empresa_dominio",dados).read().decode()
            self.assertIn("Seu progresso",pagina2)
        finally: srv.shutdown()

if __name__=="__main__": unittest.main(verbosity=2)


class Seguranca(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.loja=Loja(os.path.join(self.tmp.name,"t.sqlite3"))
        self.criado=self.loja.criar("Empresa Exemplo","","1357924680",email_oficial="redigido@example.com")
    def tearDown(self): self.tmp.cleanup()
    def test_senha_disfarcada_e_campo_extra(self):
        for dados in [{"ident_bm":"senha: hunter2"},{"codigo_verificacao":"123456"},{"pwd":"hunter2"}]:
            with self.assertRaises(ErroOnboarding):
                self.loja.registrar_passo(self.criado["token"],"empresa_dominio",
                    {"dono_confirmado":"sim","empresa":"E","site":"exemplo.com.br","ident_dominio":"exemplo.com.br",**dados})
    def test_ordem_e_identificador(self):
        with self.assertRaises(ErroOnboarding):
            self.loja.registrar_passo(self.criado["token"],"revisao",{"dono_confirmado":"sim"})
        with self.assertRaises(ErroOnboarding):
            self.loja.registrar_passo(self.criado["token"],"empresa_dominio",
                {"dono_confirmado":"sim","empresa":"E","site":"exemplo.com.br","ident_dominio":"lixo"})
    def test_ssrf_bloqueado(self):
        r=conferir_publico("http://127.0.0.1:8799/api/estado/x")
        self.assertFalse(r["site_ok"]); self.assertIn("interno",r.get("erro_site",""))
    def test_transicoes_e_trilha_adulterada(self):
        self.loja.registrar_passo(self.criado["token"],"empresa_dominio",
            {"dono_confirmado":"sim","empresa":"E","site":"exemplo.com.br","ident_dominio":"exemplo.com.br"},
            fetcher=lambda u:(200,u,"<title>E</title>"))
        self.loja.verificar_pedido(self.criado["id"],"dominio","revogado","revogado pelo cliente")
        with self.assertRaises(ErroOnboarding):
            self.loja.verificar_pedido(self.criado["id"],"dominio","recebido","painel_oficial: referencia conferida")
        self.assertTrue(self.loja.trilha_valida(self.criado["id"]))
        self.loja.cx.execute("UPDATE auditoria SET detalhe='{}' WHERE id=1"); self.loja.cx.commit()
        self.assertFalse(self.loja.trilha_valida(self.criado["id"]))
    def test_operador_sem_token_401(self):
        srv=servidor(self.loja,0,operador="segredo"); porta=srv.server_address[1]
        t=threading.Thread(target=srv.serve_forever,daemon=True); t.start()
        try:
            for caminho,dados in [("/criar",{"empresa":"X","nyroh_id":"1357924680"}),
                                  (f"/operador/{self.criado['id']}/verificar",{"ativo":"bm","status":"revogado","evidencia":"x"})]:
                req=urllib.request.Request(f"http://127.0.0.1:{porta}{caminho}",
                    urllib.parse.urlencode(dados).encode())
                with self.assertRaises(urllib.error.HTTPError) as e: urllib.request.urlopen(req)
                self.assertEqual(e.exception.code,401)
        finally: srv.shutdown()
