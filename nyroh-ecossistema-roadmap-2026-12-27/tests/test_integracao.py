import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import nyroh_core
from nyroh_core import integracao, nucleo
from nyroh_core.fonte_supervisor import (
    Cerebros, FonteRegistry, FonteUnica, reiniciar_fonte_padrao,
)
from nyroh_core.integracao import (
    ConflitoIdempotencia, ConflitoVersao, ContextoAcesso,
    EstadoEcossistema, carregar_cerebros, carregar_fonte,
    salvar_cerebros, salvar_fonte,
)


class BaseIntegracao(unittest.TestCase):
    """Nucleo real em memoria: tenant, usuarios e sessoes de verdade."""

    @classmethod
    def setUpClass(cls):
        # Usuarios e sessoes uma vez por classe, hash de senha e
        # caro de proposito. Estado e fonte nascem novos por teste.
        cls.conn = nucleo.abrir_banco()
        cls.addClassCleanup(cls.conn.close)
        cls.tenant = nucleo.criar_tenant(cls.conn, "Nyroh", "nyroh")
        cls.owner = nucleo.criar_usuario(
            cls.conn, cls.tenant, "owner@nyroh.com", "senha-owner-1",
            "owner")
        cls.token_owner = nucleo.autenticar(
            cls.conn, cls.tenant, "owner@nyroh.com", "senha-owner-1")
        for papel in ("admin", "member", "viewer"):
            nucleo.criar_usuario(
                cls.conn, cls.tenant, f"{papel}@nyroh.com",
                f"senha-{papel}-1", papel,
                ator_id=cls.owner, token_sessao=cls.token_owner)
            setattr(cls, f"token_{papel}", nucleo.autenticar(
                cls.conn, cls.tenant, f"{papel}@nyroh.com",
                f"senha-{papel}-1"))
        cls.outro = nucleo.criar_tenant(
            cls.conn, "Outro", "outro", token_sessao=cls.token_owner,
            tenant_origem_id=cls.tenant)
        nucleo.criar_usuario(
            cls.conn, cls.outro, "owner@outro.com", "senha-outro-1",
            "owner")
        cls.token_outro = nucleo.autenticar(
            cls.conn, cls.outro, "owner@outro.com", "senha-outro-1")
        # Viewer so le particao vinculada, volta 5: vincula as
        # particoes que os testes leem com viewer.
        for slug in ("cliente-a", "a", "b", "nyroh"):
            nucleo.criar_cliente(
                cls.conn, cls.tenant, f"Cliente {slug}", slug,
                token_sessao=cls.token_admin)
            nucleo.vincular_usuario_cliente(
                cls.conn, cls.tenant, "viewer@nyroh.com", slug,
                token_sessao=cls.token_admin)
            nucleo.vincular_usuario_cliente(
                cls.conn, cls.tenant, "member@nyroh.com", slug,
                token_sessao=cls.token_admin)

    def setUp(self):
        reiniciar_fonte_padrao()
        self.addCleanup(reiniciar_fonte_padrao)
        self.estado = EstadoEcossistema(nucleo_conn=self.conn)


class TestIntegracao(BaseIntegracao):
    def test_grava_rele_versiona_e_isola(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "estado.db"
            estado = EstadoEcossistema(caminho, nucleo_conn=self.conn)
            r1 = estado.gravar("nyroh", "cliente-a", "crm", "timeline",
                               {"eventos": 1},
                               token_sessao=self.token_member)
            r2 = estado.gravar("nyroh", "cliente-a", "crm", "timeline",
                               {"eventos": 2},
                               token_sessao=self.token_member)
            self.assertEqual((r1.versao, r2.versao), (1, 2))
            # Ator e papel gravados vem da sessao, nao de alegacao.
            self.assertEqual(
                (r2.ator_id, r2.papel), ("member@nyroh.com", "operador"))
            relido = EstadoEcossistema(caminho, nucleo_conn=self.conn).ler(
                "nyroh", "cliente-a", "crm", "timeline",
                token_sessao=self.token_viewer)
            self.assertEqual(relido.dados, {"eventos": 2})
            self.assertIsNone(estado.ler(
                "nyroh", "cliente-b", "crm", "timeline",
                token_sessao=self.token_member))
            # Tenant pelo id numerico do nucleo e o mesmo tenant.
            pelo_id = estado.ler(
                str(self.tenant), "cliente-a", "crm", "timeline",
                token_sessao=self.token_member)
            self.assertEqual(pelo_id.tenant_id, "nyroh")

    def test_contexto_derivado_da_sessao(self):
        contexto = self.estado.contexto_da_sessao(self.token_member)
        self.assertEqual(contexto.tenant_id, "nyroh")
        self.assertEqual(contexto.ator_id, "member@nyroh.com")
        self.assertEqual(contexto.papel, "operador")
        self.assertEqual(contexto.papel_nucleo, "member")
        self.assertEqual(contexto.tenant_nucleo_id, self.tenant)
        # Contexto derivado junto do token confere e grava.
        registro = self.estado.gravar(
            "nyroh", "a", "crm", "k", {"v": 1}, contexto=contexto,
            token_sessao=self.token_member)
        self.assertEqual(registro.versao, 1)
        viewer = self.estado.contexto_da_sessao(self.token_viewer)
        self.assertEqual(viewer.papel, "leitura")
        owner = self.estado.contexto_da_sessao(self.token_owner)
        self.assertEqual((owner.papel, owner.papel_nucleo),
                         ("admin", "owner"))

    def test_contexto_forjado_sem_token_e_com_token_barra(self):
        self.estado.gravar("nyroh", "cliente-a", "crm", "timeline",
                           {"eventos": 1}, token_sessao=self.token_member)
        forjado_admin = ContextoAcesso(
            "nyroh", "member@nyroh.com", "admin")
        # Contexto solto, mesmo com cara de admin, nao autoriza nada.
        for operacao in (
                lambda: self.estado.ler(
                    "nyroh", "cliente-a", "crm", "timeline",
                    contexto=forjado_admin),
                lambda: self.estado.gravar(
                    "nyroh", "cliente-a", "crm", "timeline",
                    {"eventos": 2}, contexto=forjado_admin),
                lambda: self.estado.registrar_evento(
                    "nyroh", "cliente-a", "placar", "venda", "v1", {},
                    contexto=forjado_admin),
                lambda: self.estado.eventos(
                    "nyroh", "cliente-a", contexto=forjado_admin),
                lambda: self.estado.ler(
                    "nyroh", "cliente-a", "crm", "timeline"),
                lambda: self.estado.ler(
                    "nyroh", "cliente-a", "crm", "timeline",
                    token_sessao="token-inventado"),
                lambda: self.estado.ler(
                    "nyroh", "cliente-a", "crm", "timeline",
                    contexto=None, token_sessao=None)):
            with self.assertRaises(PermissionError):
                operacao()
        # Com token de member, alegar papel, ator, tenant ou cliente
        # diferente da sessao e forja e barra, mesmo lendo.
        for alegado in (
                ContextoAcesso("nyroh", "member@nyroh.com", "admin"),
                ContextoAcesso("nyroh", "owner@nyroh.com", "operador"),
                ContextoAcesso("outro", "member@nyroh.com", "operador"),
                ContextoAcesso("nyroh", "member@nyroh.com", "cliente",
                               cliente_id="cliente-a"),
                ContextoAcesso("nyroh", "member@nyroh.com", "operador",
                               cliente_id="cliente-a"),
                ContextoAcesso("nyroh", "member@nyroh.com", "root")):
            with self.assertRaises(PermissionError, msg=repr(alegado)):
                self.estado.ler(
                    "nyroh", "cliente-a", "crm", "timeline",
                    contexto=alegado, token_sessao=self.token_member)
            with self.assertRaises(PermissionError, msg=repr(alegado)):
                self.estado.gravar(
                    "nyroh", "cliente-a", "crm", "timeline",
                    {"eventos": 2}, contexto=alegado,
                    token_sessao=self.token_member)
        # Nada gravou nas tentativas forjadas.
        self.assertEqual(
            self.estado.ler("nyroh", "cliente-a", "crm", "timeline",
                            token_sessao=self.token_member).dados,
            {"eventos": 1})

    def test_sessao_outro_tenant_viewer_revogada_e_expirada(self):
        self.estado.gravar("nyroh", "cliente-a", "crm", "timeline",
                           {"eventos": 1}, token_sessao=self.token_member)
        # Sessao de outro tenant nao alcanca este tenant.
        with self.assertRaises(PermissionError):
            self.estado.ler("nyroh", "cliente-a", "crm", "timeline",
                            token_sessao=self.token_outro)
        with self.assertRaises(PermissionError):
            self.estado.gravar("outro", "cliente-a", "crm", "timeline",
                               {"eventos": 2},
                               token_sessao=self.token_member)
        # Viewer le, nao escreve nem registra evento.
        self.assertIsNotNone(self.estado.ler(
            "nyroh", "cliente-a", "crm", "timeline",
            token_sessao=self.token_viewer))
        with self.assertRaises(PermissionError):
            self.estado.gravar("nyroh", "cliente-a", "crm", "timeline",
                               {"eventos": 2},
                               token_sessao=self.token_viewer)
        with self.assertRaises(PermissionError):
            self.estado.registrar_evento(
                "nyroh", "cliente-a", "placar", "venda", "v1", {},
                token_sessao=self.token_viewer)
        # Sessao revogada nao le mais.
        token_revogado = nucleo.autenticar(
            self.conn, self.tenant, "member@nyroh.com", "senha-member-1")
        nucleo.revogar_sessao(self.conn, self.tenant, token_revogado)
        with self.assertRaises(PermissionError):
            self.estado.ler("nyroh", "cliente-a", "crm", "timeline",
                            token_sessao=token_revogado)
        # Sessao expirada nao le mais.
        token_expirado = nucleo.autenticar(
            self.conn, self.tenant, "member@nyroh.com", "senha-member-1",
            validade_segundos=3600,
            agora=datetime.now(timezone.utc) - timedelta(hours=2))
        with self.assertRaises(PermissionError):
            self.estado.ler("nyroh", "cliente-a", "crm", "timeline",
                            token_sessao=token_expirado)
        # Estado sem banco do nucleo ligado nao autoriza token nenhum.
        sem_nucleo = EstadoEcossistema()
        with self.assertRaises(PermissionError):
            sem_nucleo.ler("nyroh", "cliente-a", "crm", "timeline",
                           token_sessao=self.token_member)

    def test_mesmo_arquivo_nucleo_e_estado(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "nyroh.db"
            conn = nucleo.abrir_banco(caminho)
            tenant = nucleo.criar_tenant(conn, "Nyroh", "nyroh")
            nucleo.criar_usuario(
                conn, tenant, "owner@nyroh.com", "senha-owner-1", "owner")
            token = nucleo.autenticar(
                conn, tenant, "owner@nyroh.com", "senha-owner-1")
            nucleo.criar_cliente(conn, tenant, "Cliente a", "a",
                                 token_sessao=token)
            conn.close()
            # Mesmo arquivo: estado acha as tabelas do nucleo sozinho.
            estado = EstadoEcossistema(caminho)
            estado.gravar("nyroh", "a", "crm", "k", {"v": 1},
                          token_sessao=token)
            self.assertEqual(
                estado.ler("nyroh", "a", "crm", "k",
                           token_sessao=token).dados, {"v": 1})
            with self.assertRaises(PermissionError):
                estado.ler("nyroh", "a", "crm", "k",
                           contexto=ContextoAcesso(
                               "nyroh", "owner@nyroh.com", "admin"))

    def test_versao_esperada_conflito(self):
        estado = self.estado
        r1 = estado.gravar("nyroh", "a", "crm", "k", {"v": 1},
                           token_sessao=self.token_member,
                           versao_esperada=0)
        self.assertEqual(r1.versao, 1)
        with self.assertRaises(ConflitoVersao):
            estado.gravar("nyroh", "a", "crm", "k", {"v": 2},
                          token_sessao=self.token_member,
                          versao_esperada=0)
        r2 = estado.gravar("nyroh", "a", "crm", "k", {"v": 2},
                           token_sessao=self.token_member,
                           versao_esperada=1)
        self.assertEqual(r2.versao, 2)
        with self.assertRaises(ConflitoVersao):
            estado.gravar("nyroh", "a", "crm", "k", {"v": 3},
                          token_sessao=self.token_member,
                          versao_esperada=1)
        self.assertEqual(
            estado.ler("nyroh", "a", "crm", "k",
                       token_sessao=self.token_member).dados, {"v": 2})
        with self.assertRaises(ConflitoVersao):
            estado.gravar("nyroh", "a", "crm", "nova", {"v": 1},
                          token_sessao=self.token_member,
                          versao_esperada=3)
        for invalida in (-1, 1.0, True, "1"):
            with self.assertRaises(ValueError, msg=repr(invalida)):
                estado.gravar("nyroh", "a", "crm", "k", {"v": 9},
                              token_sessao=self.token_member,
                              versao_esperada=invalida)

    def test_mesmo_conteudo_nao_sobe_versao(self):
        estado = self.estado
        r1 = estado.gravar("nyroh", "a", "crm", "k",
                           {"eventos": 2, "detalhes": {"x": [1, 2]}},
                           token_sessao=self.token_member)
        r2 = estado.gravar("nyroh", "a", "crm", "k",
                           {"detalhes": {"x": [1, 2]}, "eventos": 2},
                           token_sessao=self.token_member,
                           versao_esperada=1)
        self.assertEqual(r2.versao, 1)
        self.assertEqual(r2.atualizado_em, r1.atualizado_em)
        self.assertEqual(r2.hash, r1.hash)
        r3 = estado.gravar("nyroh", "a", "crm", "n", {"v": 1},
                           token_sessao=self.token_member)
        r4 = estado.gravar("nyroh", "a", "crm", "n", {"v": 1.0},
                           token_sessao=self.token_member)
        r5 = estado.gravar("nyroh", "a", "crm", "n", {"v": True},
                           token_sessao=self.token_member)
        self.assertEqual((r3.versao, r4.versao, r5.versao), (1, 2, 3))

    def test_evento_idempotente_por_cliente(self):
        estado = self.estado
        self.assertTrue(estado.registrar_evento(
            "nyroh", "a", "placar", "venda", "v1", {"valor": 100000},
            token_sessao=self.token_member))
        self.assertFalse(estado.registrar_evento(
            "nyroh", "a", "placar", "venda", "v1", {"valor": 100000},
            token_sessao=self.token_member))
        self.assertTrue(estado.registrar_evento(
            "nyroh", "b", "placar", "venda", "v1", {"valor": 100000},
            token_sessao=self.token_member))
        eventos = estado.eventos("nyroh", "a",
                                 token_sessao=self.token_viewer)
        self.assertEqual(len(eventos), 1)
        self.assertEqual(
            (eventos[0]["ator_id"], eventos[0]["papel"]),
            ("member@nyroh.com", "operador"))

    def test_evento_duplicado_payload_diferente_erro(self):
        estado = self.estado
        estado.registrar_evento("nyroh", "a", "placar", "venda", "v1",
                                {"valor": 100000},
                                token_sessao=self.token_member)
        with self.assertRaises(ConflitoIdempotencia):
            estado.registrar_evento("nyroh", "a", "placar", "venda",
                                    "v1", {"valor": 50000},
                                    token_sessao=self.token_member)
        with self.assertRaises(ConflitoIdempotencia):
            estado.registrar_evento("nyroh", "a", "placar", "estorno",
                                    "v1", {"valor": 100000},
                                    token_sessao=self.token_member)
        with self.assertRaises(ConflitoIdempotencia):
            estado.registrar_evento("nyroh", "a", "placar", "venda",
                                    "v1", {"valor": 100000.0},
                                    token_sessao=self.token_member)
        eventos = estado.eventos("nyroh", "a",
                                 token_sessao=self.token_member)
        self.assertEqual(len(eventos), 1)
        self.assertEqual(eventos[0]["dados"], {"valor": 100000})

    def test_valida_tipo_chave_dados_dict_e_frente(self):
        estado = self.estado
        token = self.token_member
        with self.assertRaises(ValueError):
            estado.gravar("nyroh", "a", "inventada", "x", {},
                          token_sessao=token)
        with self.assertRaises(ValueError):
            estado.ler("nyroh", "a", "inventada", "x", token_sessao=token)
        with self.assertRaises(ValueError):
            estado.eventos("nyroh", "a", "inventada", token_sessao=token)
        for dados in ([], "texto", 1, None, {"x": {1, 2}},
                      {"x": float("nan")}, {1: "a"}):
            with self.assertRaises(ValueError, msg=repr(dados)):
                estado.gravar("nyroh", "a", "crm", "x", dados,
                              token_sessao=token)
            with self.assertRaises(ValueError, msg=repr(dados)):
                estado.registrar_evento("nyroh", "a", "crm", "tipo",
                                        "k1", dados, token_sessao=token)
        for tipo, chave in (("", "k1"), ("  ", "k1"), (None, "k1"),
                            (123, "k1"), ("venda", ""), ("venda", None),
                            ("venda", 123)):
            with self.assertRaises(ValueError, msg=repr((tipo, chave))):
                estado.registrar_evento("nyroh", "a", "placar", tipo,
                                        chave, {}, token_sessao=token)
        for tenant, cliente, chave in (("", "a", "x"), ("nyroh", "", "x"),
                                       ("nyroh", "a", " "), (1, "a", "x")):
            with self.assertRaises(ValueError,
                                   msg=repr((tenant, cliente, chave))):
                estado.gravar(tenant, cliente, "crm", chave, {},
                              token_sessao=token)

    def test_fonte_e_cerebros_no_estado_comum(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "estado.db"
            estado = EstadoEcossistema(caminho, nucleo_conn=self.conn)
            registro = FonteRegistry(FonteUnica(
                versao=1, vigente_desde="2026-12-27T00:00:00-03:00"))
            salvar_fonte(estado, registro, "nyroh",
                         token_sessao=self.token_owner)
            estado.publicar_fonte(
                registro, FonteUnica(
                    versao=2,
                    vigente_desde="2026-12-27T00:00:00-03:00",
                    oferta_centavos=120_000,
                    downsell_centavos=40_000),
                "nyroh", token_sessao=self.token_owner)
            cerebros = Cerebros(self.conn, self.tenant)
            cerebros.semear_da_fonte(registro)
            cerebros.definir("mae", "tom", "direto", 1, "manual:mae",
                             token_sessao=self.token_admin)
            cerebros.definir("cliente", "tom", "tom cliente um", 1,
                             "onboarding:cliente-1",
                             nicho_id="pelicula",
                             cliente_id="cliente-1",
                             token_sessao=self.token_member)
            cerebros.definir("cliente", "ticket", 50_000, 1,
                             "tentativa:cliente-1",
                             cliente_id="cliente-1",
                             token_sessao=self.token_member)
            # Viewer nao salva, contexto forjado nao salva.
            with self.assertRaises(PermissionError):
                salvar_fonte(estado, registro, "nyroh",
                             token_sessao=self.token_viewer)
            with self.assertRaises(PermissionError):
                salvar_cerebros(
                    estado, cerebros, "nyroh",
                    contexto=ContextoAcesso(
                        "nyroh", "admin@nyroh.com", "admin"))
            salvar_cerebros(estado, cerebros, "nyroh",
                            token_sessao=self.token_admin)
            # Processo novo, mesmo arquivo: fonte e cerebros voltam
            # do estado comum, com hash e mae conferidos.
            relido = EstadoEcossistema(caminho, nucleo_conn=self.conn)
            fonte_volta = carregar_fonte(
                relido, "nyroh", token_sessao=self.token_viewer)
            self.assertEqual(fonte_volta.versoes(), (1, 2))
            self.assertEqual(fonte_volta.atual().hash(),
                             registro.atual().hash())
            cerebros_volta = carregar_cerebros(
                relido, "nyroh", registro_fonte=fonte_volta,
                token_sessao=self.token_viewer)
            self.assertEqual(
                cerebros_volta.resolver(
                    "tom", cliente_id="cliente-1")["valor"],
                "tom cliente um")
            r = cerebros_volta.resolver("ticket", cliente_id="cliente-1")
            self.assertEqual((r["valor"], r["camada"]), (120_000, "mae"))
            # Historico volta com escopo, sem vazar outro cliente.
            with self.assertRaises(ValueError):
                cerebros_volta.historico("tom")
            valores = [e["valor"] for e in cerebros_volta.historico(
                "tom", cliente_id="cliente-1")]
            self.assertEqual(valores, ["direto", "tom cliente um"])

    def test_all_integracao_e_pacote(self):
        self.assertIn("integracao", nyroh_core.__all__)
        for nome in ("ContextoAcesso", "EstadoEcossistema",
                     "RegistroEstado", "ConflitoVersao",
                     "ConflitoIdempotencia", "FRENTES", "PAPEIS",
                     "MAPA_PAPEIS_NUCLEO", "salvar_fonte",
                     "carregar_fonte", "salvar_cerebros",
                     "carregar_cerebros"):
            self.assertIn(nome, integracao.__all__)
            self.assertTrue(hasattr(integracao, nome))
        self.assertIs(nyroh_core.EstadoEcossistema, EstadoEcossistema)
        self.assertIs(nyroh_core.ContextoAcesso, ContextoAcesso)
        self.assertTrue(callable(nyroh_core.fonte_padrao))
        self.assertIn("fonte_padrao", dir(nyroh_core))


if __name__ == "__main__":
    unittest.main()
