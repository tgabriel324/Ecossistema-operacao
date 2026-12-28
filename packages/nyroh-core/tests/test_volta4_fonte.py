"""Volta 4, furos 1, 3, 6, 7 e 8 e adaptador de estado 4 a 13.

Probes adversariais: member nao salva fonte fabricada que manda,
apelido de preco fora do catalogo nao vira campo livre, autoridade
exige sessao do nucleo, cerebro acompanha volta de versao da fonte,
tenant e cliente tem nome unico e viewer vinculado so le a particao
dele, e o estado comum valida dominio por frente.
"""
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from nyroh_core import integracao, nucleo
from nyroh_core.fonte_supervisor import (
    Cerebros, FonteRegistry, FonteUnica, fonte_padrao,
    reiniciar_fonte_padrao,
)
from nyroh_core.integracao import EstadoEcossistema

EVIDENCIA_TESTE = {
    "tipo": "unittest", "comando": "python3 -m unittest",
    "referencia": "volta4", "resultado": "passou",
}
EVIDENCIA_AUDITORIA = {
    "tipo": "revisao_independente", "criterio": "auditor diferente",
    "referencia": "volta4", "resultado": "aprovada",
}


def fonte(versao, oferta=100_000, downsell=38_000):
    return FonteUnica(
        versao=versao, vigente_desde="2026-12-27T00:00:00-03:00",
        oferta_centavos=oferta, downsell_centavos=downsell)


class BaseVolta4(unittest.TestCase):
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
        for slug, nome in (("cliente-a", "Cliente A"),
                           ("cliente-b", "Cliente B"),
                           ("nyroh", "Nyroh Global")):
            nucleo.criar_cliente(
                cls.conn, cls.tenant, nome, slug,
                token_sessao=cls.token_admin)
        # Viewer so le particao vinculada: fonte global exige
        # vinculo explicito ao cliente nyroh.
        for slug in ("nyroh", "cliente-a"):
            nucleo.vincular_usuario_cliente(
                cls.conn, cls.tenant, "viewer@nyroh.com", slug,
                token_sessao=cls.token_admin)
        for slug in ("cliente-a", "cliente-b"):
            nucleo.vincular_usuario_cliente(
                cls.conn, cls.tenant, "member@nyroh.com", slug,
                token_sessao=cls.token_admin)

    def setUp(self):
        self._reiniciar()
        self.addCleanup(self._reiniciar)

    def _reiniciar(self):
        try:
            reiniciar_fonte_padrao()
        except PermissionError:
            reiniciar_fonte_padrao(
                token_sessao=self.token_owner, nucleo_conn=self.conn,
                tenant_id=self.tenant)
        self.estado = EstadoEcossistema(nucleo_conn=self.conn)


class TestFuro1FonteFabricada(BaseVolta4):
    def test_member_nao_salva_fonte_fabricada_que_manda(self):
        fabricada = FonteRegistry(fonte(1, oferta=2_000, downsell=1_000))
        with self.assertRaises(PermissionError):
            self.estado.salvar_fonte(
                fabricada, "nyroh", token_sessao=self.token_member)
        with self.assertRaises(PermissionError):
            self.estado.gravar(
                "nyroh", "nyroh", "fonte", "registro",
                fabricada.to_dict(), token_sessao=self.token_member)
        with self.assertRaises(PermissionError):
            self.estado.salvar_fonte(
                fabricada, "nyroh", token_sessao=self.token_viewer)
        # Nada persistiu, nada governa.
        self.assertIsNone(self.estado.carregar_fonte(
            "nyroh", token_sessao=self.token_viewer))

    def test_admin_salva_e_fonte_persistida_so_anda_para_frente(self):
        registro = FonteRegistry(fonte(1))
        with self.assertRaises(PermissionError):
            self.estado.salvar_fonte(
                registro, "nyroh", token_sessao=self.token_admin)
        self.estado.salvar_fonte(
            registro, "nyroh", token_sessao=self.token_owner)
        # Member nao sobrescreve a fonte que manda.
        with self.assertRaises(PermissionError):
            self.estado.salvar_fonte(
                FonteRegistry(fonte(2, oferta=2_000, downsell=1_000)),
                "nyroh", token_sessao=self.token_member)
        # Owner nao reescreve a mesma versao com outro conteudo.
        with self.assertRaises((ValueError, PermissionError)):
            self.estado.salvar_fonte(
                FonteRegistry(fonte(1, oferta=120_000, downsell=40_000)),
                "nyroh", token_sessao=self.token_owner)
        registro.publicar(fonte(2, oferta=120_000, downsell=40_000),
                          token_sessao=self.token_owner)
        self.estado.salvar_fonte(
            registro, "nyroh", token_sessao=self.token_owner)
        with self.assertRaises(ValueError):
            self.estado.salvar_fonte(
                FonteRegistry(fonte(1)), "nyroh",
                token_sessao=self.token_owner)
        volta = self.estado.carregar_fonte(
            "nyroh", token_sessao=self.token_viewer)
        self.assertEqual(volta.atual().oferta_centavos, 120_000)
        self.assertEqual(volta.versoes(), (1, 2))

    def test_fonte_em_particao_de_cliente_nao_manda(self):
        with self.assertRaises(ValueError):
            self.estado.gravar(
                "nyroh", "cliente-a", "fonte", "registro",
                FonteRegistry(fonte(1)).to_dict(),
                token_sessao=self.token_owner)

    def test_cerebros_fabricados_contra_fonte_que_manda_recusam(self):
        registro = FonteRegistry(fonte(1))
        self.estado.salvar_fonte(
            registro, "nyroh", token_sessao=self.token_owner)
        self.estado.publicar_fonte(
            registro, fonte(2, oferta=120_000, downsell=40_000),
            "nyroh", token_sessao=self.token_owner)
        cerebros = Cerebros()
        cerebros.semear_da_fonte(fonte_padrao())  # mae de 100_000, velha
        with self.assertRaises(ValueError):
            self.estado.salvar_cerebros(
                cerebros, "nyroh", token_sessao=self.token_admin)
        dados = cerebros.to_dict()
        for entrada in dados["entradas"]:
            if entrada["chave"] == "oferta_centavos":
                entrada["valor"] = 1
        with self.assertRaises(ValueError):
            self.estado.gravar(
                "nyroh", "nyroh", "cerebros", "cerebros", dados,
                token_sessao=self.token_admin)

    def test_cerebros_persistidos_nao_apagam_historico(self):
        cerebros = Cerebros()
        cerebros.semear_da_fonte(fonte_padrao())
        self.estado.salvar_cerebros(
            cerebros, "nyroh", token_sessao=self.token_admin)
        truncado = cerebros.to_dict()
        truncado["entradas"] = truncado["entradas"][:2]
        with self.assertRaises(ValueError):
            self.estado.gravar(
                "nyroh", "nyroh", "cerebros", "cerebros", truncado,
                token_sessao=self.token_admin)


class TestFuro3ApelidoPreco(BaseVolta4):
    APELIDOS = (
        "preco_promocional", "valor_com_desconto", "precoPromocional",
        "preço.final", "mensalidade_especial", "investimento_total",
        "custo_mensal_cliente", "plano_mensal", "valor_do_contrato",
        "preco-com-desconto", "assinatura_com_desconto",
        "ticket_especial_cliente",
    )

    def test_apelido_fora_do_catalogo_nao_vira_campo_livre(self):
        for apelido in self.APELIDOS:
            cerebros = Cerebros()
            cerebros.semear_da_fonte(fonte_padrao())
            cerebros.definir("cliente", apelido, 50_000, 1, "tentativa",
                             cliente_id="cliente-a")
            r = cerebros.resolver(apelido, cliente_id="cliente-a")
            self.assertEqual(r["chave"], "oferta_centavos", apelido)
            self.assertTrue(r["protegida"], apelido)
            self.assertEqual((r["valor"], r["camada"]),
                             (100_000, "mae"), apelido)
            self.assertEqual(r["conflitos"][0]["tipo"], "bloqueante",
                             apelido)
            with self.assertRaises(ValueError, msg=apelido):
                cerebros.definir("mae", apelido, 100_000, 2, "manual")
            divs = fonte_padrao().validar_divergencia({apelido: 50_000})
            self.assertEqual(divs[0].severidade, "bloqueante", apelido)
            self.assertTrue(
                fonte_padrao().conforme({apelido: 100_000}), apelido)

    def test_downsell_fora_do_catalogo_e_preco_aninhado(self):
        cerebros = Cerebros()
        cerebros.semear_da_fonte(fonte_padrao())
        cerebros.definir("cliente", "downsell_especial", 1, 1,
                         "tentativa", cliente_id="cliente-a")
        r = cerebros.resolver("downsell_especial",
                              cliente_id="cliente-a")
        self.assertEqual((r["chave"], r["valor"]),
                         ("downsell_centavos", 38_000))
        with self.assertRaises(ValueError):
            cerebros.definir(
                "cliente", "condicoes", {"preco_promocional": 50_000},
                1, "tentativa", cliente_id="cliente-a")
        with self.assertRaises(ValueError):
            cerebros.definir(
                "nicho", "condicoes",
                {"detalhe": [{"valor_com_desconto": 50_000}]},
                1, "tentativa", nicho_id="pelicula")
        # Campo livre de verdade continua livre.
        cerebros.definir("cliente", "tom", "direto", 1, "onboarding",
                         cliente_id="cliente-a")
        self.assertEqual(
            cerebros.resolver("tom", cliente_id="cliente-a")["valor"],
            "direto")


class TestFuro6AutoridadeSessao(BaseVolta4):
    def test_publicar_fonte_exige_sessao_admin(self):
        registro = FonteRegistry(fonte(1))
        self.estado.salvar_fonte(
            registro, "nyroh", token_sessao=self.token_owner)
        # Registro que manda, ligado: sem token, member e admin barram.
        with self.assertRaises(PermissionError):
            registro.publicar(fonte(2))
        with self.assertRaises(PermissionError):
            registro.publicar(fonte(2), token_sessao=self.token_member)
        with self.assertRaises(PermissionError):
            registro.publicar(fonte(2), token_sessao=self.token_viewer)
        with self.assertRaises(PermissionError):
            self.estado.publicar_fonte(
                registro, fonte(2), "nyroh",
                token_sessao=self.token_member)
        self.assertEqual(registro.atual().versao, 1)
        with self.assertRaises(PermissionError):
            self.estado.publicar_fonte(
                registro, fonte(2), "nyroh",
                token_sessao=self.token_admin)
        # Owner publica e persiste pela porta governada.
        self.estado.publicar_fonte(
            registro, fonte(2, oferta=120_000, downsell=40_000),
            "nyroh", token_sessao=self.token_owner)
        volta = self.estado.carregar_fonte(
            "nyroh", token_sessao=self.token_viewer)
        self.assertEqual(volta.atual().versao, 2)
        # Registro solto nao publica com sessao sem autoridade ligada.
        with self.assertRaises(PermissionError):
            FonteRegistry(fonte(1)).publicar_com_sessao(
                fonte(2), token_sessao=self.token_owner)

    def test_autocriacao_com_sessao_deriva_autor(self):
        with self.assertRaises(nucleo.AuthError):
            nucleo.registrar_autocriacao_com_sessao(
                self.conn, self.tenant, "peca", "script", "conteudo v4",
                token_sessao=self.token_viewer)
        with self.assertRaises(nucleo.AuthError):
            nucleo.registrar_autocriacao(
                self.conn, self.tenant, "peca", "script",
                "owner@nyroh.com", "conteudo v4b",
                token_sessao=self.token_member)
        registro = nucleo.registrar_autocriacao_com_sessao(
            self.conn, self.tenant, "peca", "script", "conteudo v4c",
            token_sessao=self.token_member)
        estado = nucleo.estado_autocriacao(
            self.conn, self.tenant, registro,
            token_sessao=self.token_member)
        self.assertEqual(estado["autor"], "member@nyroh.com")
        nucleo.registrar_teste_autocriacao_com_sessao(
            self.conn, self.tenant, registro, True, dict(EVIDENCIA_TESTE),
            token_sessao=self.token_member)
        # Auditor e o mesmo usuario da sessao do autor, barra.
        with self.assertRaises(nucleo.AutocriacaoError):
            nucleo.registrar_auditoria_autocriacao_com_sessao(
                self.conn, self.tenant, registro, True,
                dict(EVIDENCIA_AUDITORIA), token_sessao=self.token_member)
        nucleo.registrar_auditoria_autocriacao_com_sessao(
            self.conn, self.tenant, registro, True,
            dict(EVIDENCIA_AUDITORIA), token_sessao=self.token_admin)
        eventos = nucleo.eventos_autocriacao(
            self.conn, self.tenant, registro,
            token_sessao=self.token_member)
        self.assertEqual(
            [e["detalhe"].get("autoridade") for e in eventos],
            ["sessao_nucleo"] * 3)

    def test_excecao_preco_exige_sessao_admin_e_uso_unico(self):
        with self.assertRaises(nucleo.AuthError):
            nucleo.aprovar_excecao_preco(
                self.conn, self.tenant, "cliente-a", 50_000, "motivo",
                "2027-06-01T00:00:00+00:00",
                token_sessao=self.token_member)
        with self.assertRaises(nucleo.AuthError):
            self.estado.aprovar_excecao_preco(
                "nyroh", "cliente-a", 50_000, "motivo",
                "2027-06-01T00:00:00+00:00",
                token_sessao=self.token_member)
        with self.assertRaises(nucleo.AuthError):
            self.estado.aprovar_excecao_preco(
                "nyroh", "cliente-a", 50_000, "motivo",
                "2027-06-01T00:00:00+00:00",
                token_sessao=self.token_admin)
        excecao = self.estado.aprovar_excecao_preco(
            "nyroh", "cliente-a", 50_000, "cliente antigo",
            "2027-06-01T00:00:00+00:00", token_sessao=self.token_owner)
        self.assertEqual(excecao["aprovado_por"], "owner@nyroh.com")
        # Id fabricado e excecao de outro cliente nao mandam.
        with self.assertRaises(ValueError):
            self.estado.gravar(
                "nyroh", "cliente-a", "cobranca", "principal",
                {"valor_centavos": 50_000, "status": "pendente",
                 "excecao_aprovacao_id": "inventado"},
                token_sessao=self.token_member)
        with self.assertRaises(ValueError):
            self.estado.gravar(
                "nyroh", "cliente-b", "cobranca", "principal",
                {"valor_centavos": 50_000, "status": "pendente",
                 "excecao_aprovacao_id": excecao["id"]},
                token_sessao=self.token_member)
        # Excecao aprovada grava uma vez, reuso em outra chave barra.
        self.estado.gravar(
            "nyroh", "cliente-a", "cobranca", "principal",
            {"valor_centavos": 50_000, "status": "pendente",
             "excecao_aprovacao_id": excecao["id"]},
            token_sessao=self.token_member)
        with self.assertRaises(ValueError):
            self.estado.gravar(
                "nyroh", "cliente-a", "cobranca", "outra",
                {"valor_centavos": 50_000, "status": "pendente",
                 "excecao_aprovacao_id": excecao["id"]},
                token_sessao=self.token_member)


class TestFuro7VoltaDeVersao(BaseVolta4):
    def test_cerebros_acompanha_volta_de_versao_da_fonte(self):
        cerebros = Cerebros()
        cerebros.semear_da_fonte(fonte_padrao())
        fonte_padrao().publicar(
            fonte(2, oferta=120_000, downsell=40_000),
            token_sessao=self.token_owner, nucleo_conn=self.conn,
            tenant_id=self.tenant)
        r = cerebros.resolver("oferta_centavos")
        self.assertEqual((r["valor"], r["versao"]), (120_000, 2))
        # Volta governada com sessao admin, nao reinicio solto.
        reiniciar_fonte_padrao(token_sessao=self.token_owner, nucleo_conn=self.conn, tenant_id=self.tenant)
        r = cerebros.resolver("oferta_centavos")
        self.assertEqual((r["valor"], r["versao"]), (100_000, 1))
        historico = cerebros.historico("oferta_centavos", camada="mae")
        self.assertEqual([e["valor"] for e in historico],
                         [100_000, 120_000, 100_000])

    def test_cerebros_acompanha_mesma_versao_outro_hash(self):
        registro = FonteRegistry(fonte(1))
        cerebros = Cerebros()
        cerebros.semear_da_fonte(registro)
        outro = FonteRegistry(fonte(1, oferta=90_000, downsell=30_000))
        with self.assertRaises(PermissionError):
            registro._adotar(outro)
        r = cerebros.resolver("oferta_centavos")
        self.assertEqual((r["valor"], r["versao"]), (100_000, 1))

    def test_serializado_velho_nao_governa_depois_da_volta(self):
        registro = FonteRegistry(fonte(1))
        registro.publicar(fonte(2, oferta=120_000, downsell=40_000),
                          token_sessao=self.token_owner,
                          nucleo_conn=self.conn, tenant_id=self.tenant)
        cerebros = Cerebros()
        cerebros.semear_da_fonte(registro)
        dados = copy.deepcopy(cerebros.to_dict())
        # Registro com historico, atual de volta na v1 por adocao de
        # conteudo conhecido: carga ressemeia a mae atual.
        volta = Cerebros.from_dict(dados, registro_fonte=registro)
        self.assertEqual(volta.resolver("oferta_centavos")["valor"],
                         120_000)
        adulterado = copy.deepcopy(dados)
        for entrada in adulterado["entradas"]:
            if entrada["chave"] == "oferta_centavos" \
                    and entrada["versao"] == 2:
                entrada["valor"] = 1
        with self.assertRaises(ValueError):
            Cerebros.from_dict(adulterado, registro_fonte=registro)


class TestFuro8TenantClienteViewer(BaseVolta4):
    def test_nome_de_tenant_e_cliente_unicos(self):
        with self.assertRaises(nucleo.TenantError):
            nucleo.criar_tenant(
                self.conn, " NYROH ", "outro-slug",
                token_sessao=self.token_owner, tenant_origem_id=self.tenant)
        with self.assertRaises(nucleo.TenantError):
            nucleo.criar_tenant(
                self.conn, "Nome Novo", "nyroh",
                token_sessao=self.token_owner, tenant_origem_id=self.tenant)
        with self.assertRaises(nucleo.TenantError):
            nucleo.criar_cliente(
                self.conn, self.tenant, "cliente á", "cliente-c",
                token_sessao=self.token_admin)
        with self.assertRaises(nucleo.TenantError):
            nucleo.criar_cliente(
                self.conn, self.tenant, "Nome Livre", "cliente-a",
                token_sessao=self.token_admin)
        with self.assertRaises(nucleo.AuthError):
            nucleo.criar_cliente(
                self.conn, self.tenant, "Cliente C", "cliente-c",
                token_sessao=self.token_member)

    def test_viewer_vinculado_so_le_particao_dele(self):
        nucleo.criar_usuario(
            self.conn, self.tenant, "viewer2@nyroh.com", "senha-viewer2-1",
            "viewer", ator_id=self.owner, token_sessao=self.token_owner)
        token_viewer2 = nucleo.autenticar(
            self.conn, self.tenant, "viewer2@nyroh.com", "senha-viewer2-1")
        for cliente in ("cliente-a", "cliente-b"):
            self.estado.gravar(
                "nyroh", cliente, "crm", "timeline", {"eventos": 1},
                token_sessao=self.token_member)
            self.estado.registrar_evento(
                "nyroh", cliente, "placar", "venda", "v1",
                {"valor": 100_000}, token_sessao=self.token_member)
        self.estado.vincular_usuario_cliente(
            "nyroh", "viewer2@nyroh.com", "cliente-a",
            token_sessao=self.token_admin)
        self.assertIsNotNone(self.estado.ler(
            "nyroh", "cliente-a", "crm", "timeline",
            token_sessao=token_viewer2))
        with self.assertRaises(PermissionError):
            self.estado.ler(
                "nyroh", "cliente-b", "crm", "timeline",
                token_sessao=token_viewer2)
        with self.assertRaises(PermissionError):
            self.estado.eventos(
                "nyroh", "cliente-b", token_sessao=token_viewer2)
        clientes = nucleo.listar_clientes(
            self.conn, self.tenant, token_sessao=token_viewer2)
        self.assertEqual([c["slug"] for c in clientes], ["cliente-a"])

    def test_particao_gravada_vira_cliente_do_modelo(self):
        with self.assertRaises(PermissionError):
            self.estado.gravar(
                "nyroh", "cliente-novo", "crm", "timeline",
                {"eventos": 1}, token_sessao=self.token_member)
        clientes = nucleo.listar_clientes(
            self.conn, self.tenant, token_sessao=self.token_admin)
        self.assertNotIn("cliente-novo", [c["slug"] for c in clientes])
        nucleo.criar_cliente(
            self.conn, self.tenant, "Cliente Novo Real", "cliente-novo",
            token_sessao=self.token_admin)
        nucleo.vincular_usuario_cliente(
            self.conn, self.tenant, "member@nyroh.com", "cliente-novo",
            token_sessao=self.token_admin)
        self.estado.gravar(
            "nyroh", "cliente-novo", "crm", "timeline", {"eventos": 1},
            token_sessao=self.token_member)
        with self.assertRaises(nucleo.TenantError):
            nucleo.criar_cliente(
                self.conn, self.tenant, "cliente novo real", "outro",
                token_sessao=self.token_admin)


class TestAdaptadorItens4a13(BaseVolta4):
    VALIDOS = {
        "onboarding": {"etapa": "inicio", "status": "em_andamento",
                       "servicos": ["pelicula"]},
        "social": {"rede": "instagram", "formato": "reel",
                   "status": "rascunho"},
        "seo_geo": {"url": "https://exemplo.com", "posicao": 3,
                    "indexado": True},
        "trafego": {"campanha": "c1", "verba_centavos": 30_000,
                    "plataforma": "meta"},
        "crm": {"eventos": 1, "status": "novo"},
        "whatsapp": {"conversa_id": "c1", "janela_24h": True},
        "suporte": {"chamado_id": "s1", "prioridade": "alta",
                    "status": "aberto"},
        "placar": {"valor": 100_000, "vendas": 1, "periodo": "2026-12"},
        "retencao": {"meses": 3, "status": "ativo",
                     "valor_centavos": 100_000},
        "cobranca": {"valor_centavos": 100_000, "status": "pendente",
                     "vencimento": "2027-01-10"},
    }
    EVENTOS = {
        "onboarding": "onboarding_iniciado",
        "social": "post_publicado",
        "seo_geo": "pagina_publicada",
        "trafego": "campanha_criada",
        "crm": "lead_criado",
        "whatsapp": "mensagem_enviada",
        "suporte": "chamado_aberto",
        "placar": "venda",
        "retencao": "renovacao",
        "cobranca": "cobranca_emitida",
    }

    def test_todas_as_frentes_gravam_e_releem(self):
        for frente, dados in self.VALIDOS.items():
            registro = self.estado.gravar(
                "nyroh", "cliente-a", frente, "principal", dados,
                token_sessao=self.token_member)
            self.assertEqual(registro.dados, dados, frente)
            self.assertTrue(self.estado.registrar_evento(
                "nyroh", "cliente-a", frente, self.EVENTOS[frente],
                f"ev-{frente}", {}, token_sessao=self.token_member),
                frente)

    def test_campo_desconhecido_tipo_errado_e_status_invalido(self):
        for frente, dados in self.VALIDOS.items():
            with self.assertRaises(ValueError, msg=frente):
                self.estado.gravar(
                    "nyroh", "cliente-a", frente, "principal",
                    {**dados, "campo_inventado": 1},
                    token_sessao=self.token_member)
            with self.assertRaises(ValueError, msg=frente):
                self.estado.gravar(
                    "nyroh", "cliente-a", frente, "principal",
                    {**dados, "status": "inventado"},
                    token_sessao=self.token_member)
            with self.assertRaises(ValueError, msg=frente):
                self.estado.registrar_evento(
                    "nyroh", "cliente-a", frente, "tipo_inventado",
                    f"ev-x-{frente}", {}, token_sessao=self.token_member)
        with self.assertRaises(ValueError):
            self.estado.gravar(
                "nyroh", "cliente-a", "trafego", "principal",
                {"verba_centavos": 300.0}, token_sessao=self.token_member)
        with self.assertRaises(ValueError):
            self.estado.gravar(
                "nyroh", "cliente-a", "seo_geo", "principal",
                {"indexado": 1}, token_sessao=self.token_member)

    def test_particao_divergente_nos_dados_nao_grava(self):
        for dados in ({"eventos": 1, "cliente_id": "cliente-b"},
                      {"eventos": 1, "tenant_id": "outro"},
                      {"eventos": 1,
                       "detalhes": {"cliente_id": "cliente-b"}}):
            with self.assertRaises(ValueError, msg=repr(dados)):
                self.estado.gravar(
                    "nyroh", "cliente-a", "crm", "timeline", dados,
                    token_sessao=self.token_member)
        with self.assertRaises((ValueError, PermissionError)):
            self.estado.gravar(
                "nyroh", "Cliente A", "crm", "timeline", {"eventos": 1},
                token_sessao=self.token_member)

    def test_preco_fora_da_fonte_sem_excecao_nao_grava(self):
        for frente in ("onboarding", "retencao", "cobranca"):
            with self.assertRaises(ValueError, msg=frente):
                self.estado.gravar(
                    "nyroh", "cliente-a", frente, "principal",
                    {"valor_centavos": 50_000, "status": "pendente"},
                    token_sessao=self.token_member)
        with self.assertRaises(ValueError):
            self.estado.gravar(
                "nyroh", "cliente-a", "cobranca", "principal",
                {"valor_centavos": 100_000,
                 "detalhes": {"preco_promocional": 50_000}},
                token_sessao=self.token_member)
        # Apelido de preco fora do catalogo nao escapa por chave livre
        # nem aninhado em camelCase.
        for dados in ({"preco_promocional": 50_000},
                      {"oferta": 50_000},
                      {"valor_centavos": 100_000,
                       "detalhes": {"precoPromocional": 50_000}}):
            with self.assertRaises(ValueError, msg=repr(dados)):
                self.estado.gravar(
                    "nyroh", "cliente-a", "cobranca", "livre", dados,
                    token_sessao=self.token_member)
        # Oferta e downsell da fonte gravam sem excecao.
        for valor in (100_000, 38_000):
            self.estado.gravar(
                "nyroh", "cliente-a", "cobranca", f"c{valor}",
                {"valor_centavos": valor, "status": "pendente"},
                token_sessao=self.token_member)

    def test_registro_de_validadores(self):
        self.assertEqual(
            set(integracao.VALIDADORES_FRENTE), integracao.FRENTES)
        with self.assertRaises(ValueError):
            integracao.registrar_validador_frente("fonte", lambda d: None)
        with self.assertRaises(ValueError):
            integracao.registrar_validador_frente("inventada", lambda d: None)

        def sem_marcador(dados):
            if dados.get("detalhes", {}).get("marcador") == "proibido":
                raise ValueError("marcador proibido no crm")

        integracao.registrar_validador_frente("crm", sem_marcador)
        self.addCleanup(
            integracao.VALIDADORES_FRENTE.__setitem__, "crm", None)
        with self.assertRaises(ValueError):
            self.estado.gravar(
                "nyroh", "cliente-a", "crm", "timeline",
                {"eventos": 1, "detalhes": {"marcador": "proibido"}},
                token_sessao=self.token_member)


if __name__ == "__main__":
    unittest.main()
