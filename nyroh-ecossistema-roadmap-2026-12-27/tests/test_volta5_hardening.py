"""Volta 5, hardening de autoridade e adaptadores itens 4 a 13.

Probes: fonte que governa nao publica sem sessao admin do nucleo,
autocriacao nao registra sem token, viewer sem vinculo nao le
particao nenhuma, autoridade em texto livre ou callable nao liga
nada, e objeto de dominio persiste pelo from_dict e to_dict da
classe dona em entrega ou dinheiro, escopado por tenant e cliente.
"""
import copy
import sys
import tempfile
import unittest
from datetime import date, datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from nyroh_core import dinheiro, entrega, integracao, nucleo  # noqa: E402
from nyroh_core.fonte_supervisor import (  # noqa: E402
    FonteRegistry, FonteUnica, fonte_padrao, reiniciar_fonte_padrao,
)
from nyroh_core.integracao import EstadoEcossistema  # noqa: E402

AGORA = datetime(2026, 12, 27, 12, 0, tzinfo=timezone.utc)
EVIDENCIA_TESTE = {
    "tipo": "unittest", "comando": "python3 -m unittest",
    "referencia": "volta5", "resultado": "passou",
}
EVIDENCIA_AUDITORIA = {
    "tipo": "revisao_independente", "criterio": "auditor diferente",
    "referencia": "volta5", "resultado": "aprovada",
}


def fonte(versao, oferta=100_000, downsell=38_000):
    return FonteUnica(
        versao=versao, vigente_desde="2026-12-27T00:00:00-03:00",
        oferta_centavos=oferta, downsell_centavos=downsell)


class BaseVolta5(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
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
        nucleo.criar_usuario(
            cls.conn, cls.tenant, "viewer2@nyroh.com", "senha-viewer2-1",
            "viewer", ator_id=cls.owner, token_sessao=cls.token_owner)
        cls.token_viewer2 = nucleo.autenticar(
            cls.conn, cls.tenant, "viewer2@nyroh.com", "senha-viewer2-1")
        for slug, nome in (("cliente-a", "Cliente A"),
                           ("cliente-b", "Cliente B"),
                           ("nyroh", "Nyroh Global")):
            nucleo.criar_cliente(
                cls.conn, cls.tenant, nome, slug,
                token_sessao=cls.token_admin)
        # viewer vinculado a cliente-a e a global, viewer2 sem vinculo.
        for slug in ("cliente-a", "nyroh"):
            nucleo.vincular_usuario_cliente(
                cls.conn, cls.tenant, "viewer@nyroh.com", slug,
                token_sessao=cls.token_admin)
        for slug in ("cliente-a", "cliente-b"):
            nucleo.vincular_usuario_cliente(
                cls.conn, cls.tenant, "member@nyroh.com", slug,
                token_sessao=cls.token_admin)

    def setUp(self):
        self.estado = EstadoEcossistema(nucleo_conn=self.conn)
        self.addCleanup(self._reiniciar_padrao)

    def _reiniciar_padrao(self):
        try:
            reiniciar_fonte_padrao()
        except PermissionError:
            reiniciar_fonte_padrao(token_sessao=self.token_owner, nucleo_conn=self.conn, tenant_id=self.tenant)


class TestFonteGovernaSemSessao(BaseVolta5):
    def test_padrao_nao_publica_sem_sessao_admin(self):
        for kwargs in ({}, {"token_sessao": self.token_member},
                       {"token_sessao": self.token_viewer},
                       {"token_sessao": "Thomas"},
                       {"token_sessao": self.token_admin}):
            with self.assertRaises(PermissionError, msg=repr(kwargs)):
                fonte_padrao().publicar(
                    fonte(2, oferta=120_000, downsell=40_000), **kwargs)
        self.assertEqual(fonte_padrao().atual().versao, 1)
        with self.assertRaises(PermissionError):
            dinheiro.publicar_fonte_padrao(
                fonte(2, oferta=120_000, downsell=40_000))
        dados = dinheiro.registro_fonte_padrao_para_dict()
        v2 = dict(dados["versoes"][0], versao=2,
                  oferta_centavos=120_000, downsell_centavos=40_000)
        # Volta 8: v2 sem assinatura do owner recusa na conferencia
        # da cadeia, antes de qualquer sessao.
        with self.assertRaises(ValueError):
            dinheiro.restaurar_registro_fonte_padrao(
                {"versoes": [dados["versoes"][0], v2]})
        self.assertEqual(dinheiro.precos_permitidos(),
                         frozenset({100_000, 38_000}))
        # Com sessao owner do nucleo publica e propaga.
        fonte_padrao().publicar(
            fonte(2, oferta=120_000, downsell=40_000),
            token_sessao=self.token_owner, nucleo_conn=self.conn,
            tenant_id=self.tenant)
        self.assertEqual(dinheiro.precos_permitidos(),
                         frozenset({120_000, 40_000}))
        # Reinicio solto nao volta a fonte governada.
        with self.assertRaises(PermissionError):
            reiniciar_fonte_padrao()
        self.assertEqual(fonte_padrao().atual().versao, 2)
        reiniciar_fonte_padrao(token_sessao=self.token_owner, nucleo_conn=self.conn, tenant_id=self.tenant)
        self.assertEqual(fonte_padrao().atual().versao, 1)

    def test_persistido_e_ligar_autoridade_livre_barrados(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "fonte.db"
            with self.assertRaises(PermissionError):
                FonteRegistry(fonte(1, oferta=2_000, downsell=1_000),
                              caminho=caminho)
            reg = FonteRegistry(fonte(1), caminho=caminho)
            with self.assertRaises(PermissionError):
                reg.publicar(fonte(2, oferta=120_000, downsell=40_000))
            with self.assertRaises(PermissionError):
                reg.ligar_autoridade(lambda token: True)
            with self.assertRaises(PermissionError):
                reg.ligar_autoridade("admin@nyroh.com", self.tenant)
            with self.assertRaises(PermissionError):
                FonteRegistry.from_dict(
                    {"versoes": [fonte(1).to_dict(),
                                 fonte(2, oferta=120_000,
                                       downsell=40_000).to_dict()],
                     "atual": 2},
                    caminho=Path(tmp) / "outra.db")
            reg.publicar(
                fonte(2, oferta=120_000, downsell=40_000),
                token_sessao=self.token_owner, nucleo_conn=self.conn,
                tenant_id=self.tenant)
            reg.fechar()
            relido = FonteRegistry(caminho=caminho)
            self.assertEqual(relido.versoes(), (1, 2))
            with self.assertRaises(PermissionError):
                relido.publicar(fonte(3, oferta=130_000,
                                      downsell=45_000))
            relido.fechar()


class TestAutocriacaoSemToken(BaseVolta5):
    def test_registrar_teste_auditoria_exigem_token(self):
        for chamada in (
                lambda: nucleo.registrar_autocriacao(
                    self.conn, self.tenant, "peca", "script",
                    "member@nyroh.com", "conteudo v5"),
                lambda: nucleo.registrar_autocriacao(
                    self.conn, self.tenant, "peca", "script",
                    "member@nyroh.com", "conteudo v5",
                    token_sessao=self.token_viewer),
                lambda: nucleo.registrar_autocriacao(
                    self.conn, self.tenant, "peca", "script",
                    "owner@nyroh.com", "conteudo v5",
                    token_sessao=self.token_member)):
            with self.assertRaises(nucleo.AuthError):
                chamada()
        registro = nucleo.registrar_autocriacao_com_sessao(
            self.conn, self.tenant, "peca", "script", "conteudo v5",
            token_sessao=self.token_member)
        with self.assertRaises(nucleo.AuthError):
            nucleo.registrar_teste_autocriacao(
                self.conn, self.tenant, registro, "member@nyroh.com",
                True, dict(EVIDENCIA_TESTE))
        nucleo.registrar_teste_autocriacao_com_sessao(
            self.conn, self.tenant, registro, True,
            dict(EVIDENCIA_TESTE), token_sessao=self.token_member)
        with self.assertRaises(nucleo.AuthError):
            nucleo.registrar_auditoria_autocriacao(
                self.conn, self.tenant, registro, "admin@nyroh.com",
                True, dict(EVIDENCIA_AUDITORIA))
        nucleo.registrar_auditoria_autocriacao_com_sessao(
            self.conn, self.tenant, registro, True,
            dict(EVIDENCIA_AUDITORIA), token_sessao=self.token_admin)
        # Leitores internos tambem exigem sessao, viewer fora.
        for token in (None, self.token_viewer):
            with self.assertRaises(nucleo.AuthError):
                nucleo.estado_autocriacao(
                    self.conn, self.tenant, registro,
                    token_sessao=token)
            with self.assertRaises(nucleo.AuthError):
                nucleo.eventos_autocriacao(
                    self.conn, self.tenant, registro,
                    token_sessao=token)
            with self.assertRaises(nucleo.AuthError):
                nucleo.buscar_indice_vigente(
                    self.conn, self.tenant, "chave",
                    token_sessao=token)
            with self.assertRaises(nucleo.AuthError):
                nucleo.historico_indice(
                    self.conn, self.tenant, "chave",
                    token_sessao=token)
        estado = nucleo.estado_autocriacao(
            self.conn, self.tenant, registro,
            token_sessao=self.token_member)
        self.assertEqual(estado["autor"], "member@nyroh.com")
        self.assertEqual(estado["auditor"], "admin@nyroh.com")


class TestViewerVinculado(BaseVolta5):
    def test_viewer_sem_vinculo_nao_le_nada(self):
        self.estado.gravar(
            "nyroh", "cliente-a", "crm", "timeline", {"eventos": 1},
            token_sessao=self.token_member)
        self.estado.registrar_evento(
            "nyroh", "cliente-a", "placar", "venda", "v1",
            {"valor": 100_000}, token_sessao=self.token_member)
        registro = FonteRegistry(fonte(1))
        self.estado.salvar_fonte(
            registro, "nyroh", token_sessao=self.token_owner)
        # Sem vinculo: cliente, global e eventos barram.
        for chamada in (
                lambda: self.estado.ler(
                    "nyroh", "cliente-a", "crm", "timeline",
                    token_sessao=self.token_viewer2),
                lambda: self.estado.eventos(
                    "nyroh", "cliente-a",
                    token_sessao=self.token_viewer2),
                lambda: self.estado.carregar_fonte(
                    "nyroh", token_sessao=self.token_viewer2),
                lambda: self.estado.ler(
                    "nyroh", "cliente-b", "crm", "timeline",
                    token_sessao=self.token_viewer)):
            with self.assertRaises(PermissionError):
                chamada()
        self.assertEqual(
            nucleo.listar_clientes(
                self.conn, self.tenant,
                token_sessao=self.token_viewer2), [])
        # Vinculado le a particao dele e a global vinculada.
        self.assertIsNotNone(self.estado.ler(
            "nyroh", "cliente-a", "crm", "timeline",
            token_sessao=self.token_viewer))
        self.assertIsNotNone(self.estado.carregar_fonte(
            "nyroh", token_sessao=self.token_viewer))
        slugs = [c["slug"] for c in nucleo.listar_clientes(
            self.conn, self.tenant, token_sessao=self.token_viewer)]
        self.assertEqual(slugs, ["cliente-a", "nyroh"])


def objetos_por_frente():
    timeline = entrega.TimelineUnica()
    timeline.adicionar(entrega.EventoCRM(
        "cliente-a", "nota", "ligou", AGORA, chave_idempotencia="k1"))
    placar = dinheiro.PlacarUnico()
    placar.adicionar(dinheiro.RegistroPlacar(
        cliente_id="cliente-a", nicho="pelicula", canal="meta_ads",
        periodo=dinheiro.Periodo.mes(2027, 1), meta_centavos=100_000,
        realizado_centavos=80_000, gargalo="criativo",
        decisao="trocar", dono="Raphael", prazo=date(2027, 1, 20)))
    maquina = dinheiro.MaquinaRetencao("cliente-a")
    maquina.transicionar(
        dinheiro.EstadoRetencao.ATIVO, "onboarding feito", "Raphael",
        date(2027, 1, 5))
    oferta = dinheiro.OfertaVigente(
        "assinatura nyroh", 100_000, date(2026, 12, 1))
    cobranca = dinheiro.Cobranca.criar_de_oferta(
        "cob-1", "cliente-a", oferta, date(2027, 1, 1),
        date(2027, 1, 10))
    coleta = entrega.ColetaUnicaProvas()
    coleta.registrar(entrega.ProvaColetada(
        "depoimento", True, "https://exemplo.com/x", "pelicula",
        cliente_id="cliente-a"))
    return {
        "onboarding": entrega.OnboardingComercial(
            empresa="Loja A", servicos=["pelicula"],
            contratado_em=AGORA),
        "social": entrega.gerar_pautas(
            "pelicula", semanas=1, por_semana=1)[0],
        "seo_geo": coleta,
        "trafego": entrega.ContratoCampanha(
            canal="meta", objetivo="conversas_whatsapp",
            verba_diaria_centavos=5_000),
        "crm": timeline,
        "whatsapp": entrega.classificar_whatsapp("quanto custa?"),
        "suporte": entrega.TicketSuporte(
            "cliente-a", "sem ar", "alta", AGORA, dono="Luiz"),
        "placar": placar,
        "retencao": maquina,
        "cobranca": cobranca,
    }


class TestAdaptadoresDominio(BaseVolta5):
    def test_todas_as_frentes_salva_e_rele_objeto(self):
        self.assertEqual(
            set(integracao.ADAPTADORES_DOMINIO),
            {"onboarding", "social", "seo_geo", "trafego", "crm",
             "whatsapp", "suporte", "placar", "retencao", "cobranca"})
        for frente, objeto in objetos_por_frente().items():
            self.estado.salvar_dominio(
                "nyroh", "cliente-a", frente, "principal", objeto,
                token_sessao=self.token_member)
            volta = self.estado.carregar_dominio(
                "nyroh", "cliente-a", frente, "principal",
                token_sessao=self.token_viewer)
            self.assertEqual(type(volta), type(objeto), frente)
            self.assertEqual(volta.to_dict(), objeto.to_dict(), frente)
            self.assertTrue(self.estado.registrar_evento_dominio(
                "nyroh", "cliente-a", frente,
                sorted(integracao.TIPOS_EVENTO_POR_FRENTE[frente])[0],
                f"ev-{frente}", objeto,
                token_sessao=self.token_member), frente)
            # Viewer sem vinculo nao carrega dominio de cliente alheio.
            with self.assertRaises(PermissionError, msg=frente):
                self.estado.carregar_dominio(
                    "nyroh", "cliente-a", frente, "principal",
                    token_sessao=self.token_viewer2)

    def test_envelope_fabricado_nao_grava(self):
        objeto = objetos_por_frente()["cobranca"]
        bom = {"dominio": "Cobranca", "objeto": objeto.to_dict(),
               "cliente_id": "cliente-a"}
        adulterado = copy.deepcopy(bom)
        adulterado["objeto"]["valor_centavos"] = 50_000
        desconhecido = copy.deepcopy(bom)
        desconhecido["objeto"]["campo_inventado"] = 1
        casos = [
            adulterado, desconhecido,
            {"dominio": "TicketSuporte", "objeto": bom["objeto"],
             "cliente_id": "cliente-a"},
            {"dominio": "Cobranca", "objeto": bom["objeto"],
             "cliente_id": "cliente-b"},
            {"dominio": "Cobranca"},
            {"objeto": bom["objeto"]},
            {**bom, "extra_livre": 1},
        ]
        for dados in casos:
            with self.assertRaises(ValueError, msg=repr(dados)[:120]):
                self.estado.gravar(
                    "nyroh", "cliente-a", "cobranca", "principal",
                    dados, token_sessao=self.token_member)
        # Objeto de outra frente pela porta tipada tambem barra.
        with self.assertRaises(ValueError):
            self.estado.salvar_dominio(
                "nyroh", "cliente-a", "crm", "principal", objeto,
                token_sessao=self.token_member)
        # Registro generico nao vira objeto na leitura de dominio.
        self.estado.gravar(
            "nyroh", "cliente-a", "cobranca", "resumo",
            {"valor_centavos": 100_000, "status": "pendente"},
            token_sessao=self.token_member)
        with self.assertRaises(ValueError):
            self.estado.carregar_dominio(
                "nyroh", "cliente-a", "cobranca", "resumo",
                token_sessao=self.token_member)


if __name__ == "__main__":
    unittest.main()
