"""Volta 6 adversarial: autoridade selada, escopo, backup, auth."""
from __future__ import annotations
import hashlib, json, sqlite3, tempfile, unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from nyroh_core import integracao, nucleo
from nyroh_core.fonte_supervisor import (
    Cerebros, FonteRegistry, FonteUnica, Supervisor, fonte_padrao,
    reiniciar_fonte_padrao)
VIGENTE = "2026-12-27T00:00:00-03:00"

def ambiente():
    reiniciar_fonte_padrao()
    conn = nucleo.abrir_banco()
    tenant = nucleo.criar_tenant(conn, "Nyroh", "nyroh")
    nucleo.criar_usuario(conn, tenant, "owner@nyroh.com", "senha-owner-123", "owner")
    tokens = {"owner": nucleo.autenticar(conn, tenant, "owner@nyroh.com", "senha-owner-123")}
    for papel in ("admin", "member", "viewer"):
        nucleo.criar_usuario(conn, tenant, f"{papel}@nyroh.com", f"senha-{papel}-123", papel, token_sessao=tokens["owner"])
        tokens[papel] = nucleo.autenticar(conn, tenant, f"{papel}@nyroh.com", f"senha-{papel}-123")
    estado = integracao.EstadoEcossistema(); estado.ligar_nucleo(conn)
    for slug in ("nyroh", "cliente-a", "cliente-b"):
        estado.registrar_cliente("nyroh", slug, slug, token_sessao=tokens["owner"])
    estado.vincular_usuario_cliente("nyroh", "member@nyroh.com", "cliente-a", token_sessao=tokens["owner"])
    estado.vincular_usuario_cliente("nyroh", "viewer@nyroh.com", "cliente-a", token_sessao=tokens["owner"])
    estado.vincular_usuario_cliente("nyroh", "viewer@nyroh.com", "nyroh", token_sessao=tokens["owner"])
    return conn, tenant, tokens, estado

class Base(unittest.TestCase):
    def setUp(self): self.conn, self.tenant, self.tok, self.estado = ambiente()
    def tearDown(self):
        reiniciar_fonte_padrao(token_sessao=self.tok["owner"], nucleo_conn=self.conn, tenant_id=self.tenant)

class TestFonteSelada(Base):
    def test_local_fabricado_nao_governa(self):
        local = FonteRegistry(FonteUnica(versao=1, vigente_desde=VIGENTE, oferta_centavos=200000))
        self.assertFalse(local.selado)
        with self.assertRaises(PermissionError): local.atual()
        with self.assertRaises(PermissionError): local.validar_divergencia({"parcela": 2000})
        with self.assertRaises(PermissionError): Cerebros().semear_da_fonte(local)
        with self.assertRaises(PermissionError):
            self.estado.salvar_fonte(local, "nyroh", token_sessao=self.tok["owner"])
        with self.assertRaises(ValueError):
            self.estado.gravar("nyroh", "nyroh", "fonte", "registro", local.to_dict(), token_sessao=self.tok["owner"])
    def test_bootstrap_e_owner_publica_admin_nao(self):
        padrao = fonte_padrao(); self.assertTrue(padrao.selado)
        self.assertEqual(padrao.atual().oferta_centavos, 100000)
        self.estado.salvar_fonte(padrao, "nyroh", token_sessao=self.tok["owner"])
        v2 = FonteUnica(versao=2, vigente_desde=VIGENTE, oferta_centavos=110000)
        with self.assertRaises(PermissionError):
            self.estado.publicar_fonte(padrao, v2, "nyroh", token_sessao=self.tok["admin"])
        self.assertEqual(padrao.atual().versao, 1)
        self.estado.publicar_fonte(padrao, v2, "nyroh", token_sessao=self.tok["owner"])
        self.assertEqual(padrao.atual().oferta_centavos, 110000)
        carregado = self.estado.carregar_fonte("nyroh", token_sessao=self.tok["member"])
        self.assertTrue(carregado.selado)
        self.assertEqual(carregado.atual().oferta_centavos, 110000)
    def test_vigente_e_sla_extra(self):
        with self.assertRaises(ValueError):
            FonteRegistry().publicar(FonteUnica(versao=1, vigente_desde="2026-12-27"))
        futuro = (datetime.now(timezone.utc) + timedelta(days=30)).isoformat()
        with self.assertRaises(ValueError):
            FonteRegistry().publicar(FonteUnica(versao=2, vigente_desde=futuro))
        sla = dict(FonteUnica(1,VIGENTE).sla_minutos); sla["extra"] = 5
        self.assertTrue(FonteUnica(1,VIGENTE,sla_minutos=sla).validar_interna())
        suporte = {k: dict(v) for k, v in FonteUnica(1,VIGENTE).sla_suporte_minutos.items()}
        suporte["alta"]["extra"] = 5
        self.assertTrue(FonteUnica(1,VIGENTE,sla_suporte_minutos=suporte).validar_interna())
        div = fonte_padrao().validar_divergencia({"parcela": 1, "quantia_total": 2, "montante": 3, "vigente_desde": "2020-01-01T00:00:00-03:00"})
        bloqueantes = [d for d in div if d.severidade == "bloqueante"]
        self.assertEqual({d.campo for d in bloqueantes}, {"parcela", "quantia_total", "montante", "vigente_desde"})
        self.assertTrue(all(d.esperado == 100000 for d in bloqueantes if d.campo != "vigente_desde"))
    def test_excecao_owner_only(self):
        valida = datetime.now(timezone.utc) + timedelta(days=1)
        with self.assertRaises(Exception):
            nucleo.aprovar_excecao_preco(self.conn, self.tenant, "cliente-a", 90000, "t", valida, token_sessao=self.tok["admin"])
        self.assertTrue(nucleo.aprovar_excecao_preco(self.conn, self.tenant, "cliente-a", 90000, "t", valida, token_sessao=self.tok["owner"]))

class TestEscopoCatalogoLer(Base):
    def test_member_escopo_sem_auto_registro(self):
        ok = self.estado.gravar("nyroh", "cliente-a", "crm", "lead-1", {"nome": "A", "status": "novo"}, token_sessao=self.tok["member"])
        self.assertEqual(ok.versao, 1)
        for cliente in ("cliente-b", "fantasma"):
            with self.assertRaises(PermissionError):
                self.estado.gravar("nyroh", cliente, "crm", "x", {"nome": "A"}, token_sessao=self.tok["member"])
        with self.assertRaises(PermissionError):
            self.estado.gravar("nyroh", "fantasma", "crm", "x", {"nome": "A"}, token_sessao=self.tok["admin"])
        self.assertIsNone(nucleo._buscar_cliente(self.conn, self.tenant, "fantasma"))
        with self.assertRaises(PermissionError):
            self.estado.salvar_cerebros(Cerebros(), "nyroh", token_sessao=self.tok["member"])
    def test_catalogo_estrito_recursivo(self):
        casos = [{"campo_livre": 1}, {"detalhes": {"a": {"parcela": 500}}},
                 {"detalhes": {"itens": [{"quantiaTotal": 5}]}},
                 {"detalhes": {"montante_total": 5}}, {"nome": 123}]
        for i, dados in enumerate(casos):
            with self.assertRaises(ValueError):
                self.estado.gravar("nyroh", "cliente-a", "crm", f"caso-{i}", dados, token_sessao=self.tok["member"])
    def test_ler_revalida_adulterado(self):
        self.estado.gravar("nyroh", "cliente-a", "crm", "lead-1", {"nome": "A", "status": "novo"}, token_sessao=self.tok["member"])
        dados = {"nome": "A", "detalhes": {"parcela": 1}}
        bruto = json.dumps(dados, sort_keys=True, separators=(",", ":")).encode()
        self.estado.conn.execute("UPDATE estado_ecossistema SET dados_json = ?, hash = ? WHERE cliente_id = 'cliente-a' AND chave = 'lead-1'",
                                 (json.dumps(dados, sort_keys=True), hashlib.sha256(bruto).hexdigest()))
        self.estado.conn.commit()
        with self.assertRaises(ValueError):
            self.estado.ler("nyroh", "cliente-a", "crm", "lead-1", token_sessao=self.tok["member"])

class TestSupervisorCerebros(Base):
    def test_supervisor_identidade(self):
        sup = Supervisor(":memory:", nucleo_conn=self.conn, tenant_id=self.tenant)
        agora = datetime.now(timezone.utc)
        with self.assertRaises(PermissionError):
            sup.criar_missao("t", "in", "out", "member@nyroh.com", quando=agora, token_sessao=self.tok["admin"])
        mid = sup.criar_missao("t", "in", "out", "member@nyroh.com", quando=agora, token_sessao=self.tok["member"])
        with self.assertRaises(PermissionError):
            sup.registrar_checkpoint(mid, "etapa", "prova-1", quando=agora, token_sessao=self.tok["admin"])
        with self.assertRaises(ValueError):
            sup.registrar_checkpoint(mid, "etapa", "prova-1", quando=agora + timedelta(days=1), token_sessao=self.tok["member"])
        with self.assertRaises(ValueError):
            sup.registrar_checkpoint(mid, "etapa", " ", quando=agora, token_sessao=self.tok["member"])
        sup.registrar_checkpoint(mid, "etapa", "prova-1", quando=agora, token_sessao=self.tok["member"])
        with self.assertRaises(Exception):
            sup.concluir(mid, "prova-1", "member@nyroh.com", quando=agora, token_sessao=self.tok["member"])
        sup.concluir(mid, "prova-1", "admin@nyroh.com", quando=agora, token_sessao=self.tok["admin"])
        self.assertEqual(sup.missao(mid, token_sessao=self.tok["admin"])["auditor"], "admin@nyroh.com")
    def test_supervisor_persistido_sem_autoridade(self):
        with tempfile.TemporaryDirectory() as pasta:
            sup = Supervisor(str(Path(pasta) / "sup.db"))
            with self.assertRaises(PermissionError): sup.criar_missao("t", "in", "out", "dono")
    def test_cerebros_sessao_fonte(self):
        cer = Cerebros(self.conn, self.tenant); cer.semear_da_fonte(fonte_padrao())
        with self.assertRaises(PermissionError):
            cer.definir("mae", "tom", "x", 1, "manual:mae", token_sessao=self.tok["member"])
        with self.assertRaises(ValueError):
            cer.definir("nicho", "tom", "x", 1, "texto livre", nicho_id="pelicula", token_sessao=self.tok["member"])
        cer.definir("nicho", "parcela", 500, 1, "onboarding:cliente-a", nicho_id="pelicula", token_sessao=self.tok["member"])
        self.assertNotEqual(cer.resolver("oferta_centavos", nicho_id="pelicula")["valor"], 500)
        entrada = cer.definir("nicho", "tom", "direto", 1, "onboarding:cliente-a", nicho_id="pelicula", token_sessao=self.tok["member"])
        self.assertTrue(entrada.selada); self.assertEqual(entrada.ator, "member@nyroh.com")
        rascunho = Cerebros(); rascunho.definir("nicho", "tom", "x", 1, "livre", nicho_id="pelicula")
        with self.assertRaises(PermissionError):
            self.estado.salvar_cerebros(rascunho, "nyroh", token_sessao=self.tok["admin"])

class TestNucleoVolta6(Base):
    def test_auth_politica_lockout_dummy(self):
        with self.assertRaises(nucleo.AuthError):
            nucleo.criar_usuario(self.conn, self.tenant, "invalido", "senha-forte-123", "member", token_sessao=self.tok["owner"])
        with self.assertRaises(nucleo.AuthError):
            nucleo.criar_usuario(self.conn, self.tenant, "novo@nyroh.com", "senha-123", "member", token_sessao=self.tok["owner"])
        chamadas = []; original = nucleo.verificar_senha
        def espiao(senha, hash_senha):
            chamadas.append(hash_senha); return original(senha, hash_senha)
        nucleo.verificar_senha = espiao
        try:
            with self.assertRaises(nucleo.AuthError):
                nucleo.autenticar(self.conn, self.tenant, "fantasma@nyroh.com", "senha-forte-123")
        finally: nucleo.verificar_senha = original
        self.assertEqual(len(chamadas), 1)
        for _ in range(nucleo.LOGIN_MAX_FALHAS):
            with self.assertRaises(nucleo.AuthError):
                nucleo.autenticar(self.conn, self.tenant, "member@nyroh.com", "errada-123456")
        with self.assertRaises(nucleo.AuthError):
            nucleo.autenticar(self.conn, self.tenant, "member@nyroh.com", "senha-member-123")
    def test_backup_cripto_recuperacao(self):
        with tempfile.TemporaryDirectory() as pasta:
            base = Path(pasta); origem = base / "nucleo.db"
            conn = nucleo.abrir_banco(origem); tenant = nucleo.criar_tenant(conn, "Nyroh", "nyroh")
            nucleo.criar_usuario(conn, tenant, "owner@nyroh.com", "senha-owner-123", "owner")
            token = nucleo.autenticar(conn, tenant, "owner@nyroh.com", "senha-owner-123"); conn.close()
            with self.assertRaises(nucleo.NucleoError):
                nucleo.backup_banco(origem, origem, True, tenant_id=tenant, token_sessao=token)
            cifrado = base / "backup.nyroh"
            info = nucleo.backup_banco(origem, cifrado, tenant_id=tenant, token_sessao=token, senha_backup="senha-backup-123")
            self.assertTrue(info["criptografado"])
            self.assertFalse(cifrado.read_bytes().startswith(b"SQLite format 3"))
            self.assertEqual(oct(cifrado.stat().st_mode)[-3:], "600")
            destino = base / "destino.db"; destino.write_bytes(b"anterior")
            with self.assertRaises(nucleo.AuthError):
                nucleo.restaurar_banco(cifrado, destino, True, tenant_id=tenant, senha_backup="senha-errada-123",
                                       recuperacao_owner_email="owner@nyroh.com", recuperacao_owner_senha="senha-owner-123")
            self.assertEqual(destino.read_bytes(), b"anterior")
            restaurado = nucleo.restaurar_banco(cifrado, destino, True, tenant_id=tenant, token_sessao="expirado",
                                                senha_backup="senha-backup-123",
                                                recuperacao_owner_email="owner@nyroh.com", recuperacao_owner_senha="senha-owner-123")
            self.assertIn("destino_anterior_preservado", restaurado)
            self.assertTrue(Path(restaurado["destino_anterior_preservado"]).exists())
            with self.assertRaises(nucleo.NucleoError):
                nucleo.restaurar_banco(destino, destino, True, tenant_id=tenant, token_sessao=token)
    def test_poda_unico_vigente(self):
        with self.assertRaises(Exception):
            nucleo.publicar_indice(self.conn, self.tenant, "chave", "v1", token_sessao=self.tok["member"])
        nucleo.publicar_indice(self.conn, self.tenant, "chave", "v1", token_sessao=self.tok["admin"])
        nucleo.publicar_indice(self.conn, self.tenant, "chave", "v2", token_sessao=self.tok["owner"])
        vigentes = self.conn.execute("SELECT COUNT(*) FROM indice_conhecimento WHERE tenant_id = ? AND chave = 'chave' AND estado = 'vigente'", (self.tenant,)).fetchone()[0]
        self.assertEqual(vigentes, 1)
        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute("INSERT INTO indice_conhecimento (tenant_id, chave, conteudo, hash_conteudo, estado, criado_em) VALUES (?, 'chave', 'x', 'h', 'vigente', '2026-12-27T00:00:00+00:00')", (self.tenant,))
        self.conn.rollback()
        with self.assertRaises(Exception):
            nucleo.podar_indice(self.conn, self.tenant, "chave", "motivo", token_sessao=self.tok["member"])
        self.assertEqual(nucleo.podar_indice(self.conn, self.tenant, "chave", "motivo", token_sessao=self.tok["admin"]), 1)
    def _peca(self, conteudo, nome="peca-teste"):
        registro = nucleo.registrar_autocriacao_com_sessao(self.conn, self.tenant, nome, "script", conteudo, token_sessao=self.tok["member"])
        return registro["id"] if isinstance(registro, dict) else registro
    def _aprovar(self, registro_id):
        aprovacao = nucleo.emitir_aprovacao(self.conn, self.tenant, nucleo.ESCOPO_PROMOVER, registro_id, "owner@nyroh.com", validade_segundos=900, token_sessao=self.tok["owner"])
        return aprovacao["token"] if isinstance(aprovacao, dict) else aprovacao
    def test_autocriacao_sandbox_instala_teto(self):
        registro_id = self._peca("print('ok')")
        evidencia = nucleo.executar_teste_sandbox_autocriacao(self.conn, self.tenant, registro_id, token_sessao=self.tok["member"])
        self.assertEqual(evidencia["resultado"], "passou")
        nucleo.registrar_auditoria_autocriacao_com_sessao(self.conn, self.tenant, registro_id, True,
            {"tipo": "revisao", "referencia": "auditoria:volta6", "resultado": "aprovada", "criterio": "sandbox e hash"}, token_sessao=self.tok["admin"])
        with self.assertRaises(Exception):
            nucleo.emitir_aprovacao(self.conn, self.tenant, nucleo.ESCOPO_PROMOVER, registro_id, "owner@nyroh.com", validade_segundos=3601, token_sessao=self.tok["owner"])
        nucleo.promover_autocriacao(self.conn, self.tenant, registro_id, self._aprovar(registro_id), token_sessao=self.tok["owner"])
        instaladas = nucleo.pecas_instaladas(self.conn, self.tenant, token_sessao=self.tok["owner"])
        self.assertEqual([p["nome"] for p in instaladas], ["peca-teste"])
        nucleo.revogar_autocriacao(self.conn, self.tenant, registro_id, "owner@nyroh.com", "revogada", token_sessao=self.tok["owner"])
        self.assertEqual(nucleo.pecas_instaladas(self.conn, self.tenant, token_sessao=self.tok["owner"]), [])
    def test_autocriacao_fabricada_nao_promove(self):
        registro_id = self._peca("raise SystemExit(3)", "peca-ruim")
        nucleo.registrar_teste_autocriacao_com_sessao(self.conn, self.tenant, registro_id, True,
            {"tipo": "sandbox", "referencia": "fabricada", "resultado": "passou", "comando": "alegado"}, token_sessao=self.tok["member"])
        nucleo.registrar_auditoria_autocriacao_com_sessao(self.conn, self.tenant, registro_id, True,
            {"tipo": "revisao", "referencia": "auditoria:volta6", "resultado": "aprovada", "criterio": "sandbox e hash"}, token_sessao=self.tok["admin"])
        with self.assertRaises(nucleo.AutocriacaoError):
            nucleo.promover_autocriacao(self.conn, self.tenant, registro_id, self._aprovar(registro_id), token_sessao=self.tok["owner"])
        usada = self.conn.execute("SELECT usada_em FROM aprovacoes WHERE tenant_id = ?", (self.tenant,)).fetchone()
        self.assertIsNone(usada[0])

if __name__ == "__main__":
    unittest.main()
