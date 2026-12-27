"""Volta 8, correcao do auditor, 13 sim, 4 parcial, 1 nao.

Itens 16 sandbox bubblewrap real, 13 aprovador de preco owner-only
alinhado, 1 fonte persistida assinada pelo owner, 2 leitura
governada do supervisor com sessao e 14 consequencia no catalogo
de permissoes e acoes sensiveis.
"""
from __future__ import annotations

import copy
import json
import os
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
os.environ.setdefault(
    "NYROH_FONTE_SEGREDO",
    "segredo-de-teste-do-ci-nyroh-volta8-0123456789")

from nyroh_core import dinheiro, integracao, nucleo  # noqa: E402
from nyroh_core.fonte_supervisor import (  # noqa: E402
    FonteRegistry, FonteUnica, Supervisor, fonte_padrao,
    reiniciar_fonte_padrao)

VIGENTE = "2026-12-27T00:00:00-03:00"
SEGREDO = os.environ["NYROH_FONTE_SEGREDO"]


def fonte(versao, oferta=100_000):
    return FonteUnica(versao=versao, vigente_desde=VIGENTE,
                      oferta_centavos=oferta)


def ambiente():
    reiniciar_fonte_padrao()
    conn = nucleo.abrir_banco()
    tenant = nucleo.criar_tenant(conn, "Nyroh", "nyroh")
    nucleo.criar_usuario(conn, tenant, "owner@nyroh.com",
                         "senha-owner-123", "owner")
    tokens = {"owner": nucleo.autenticar(
        conn, tenant, "owner@nyroh.com", "senha-owner-123")}
    for papel in ("admin", "member", "viewer"):
        nucleo.criar_usuario(conn, tenant, f"{papel}@nyroh.com",
                             f"senha-{papel}-123", papel,
                             token_sessao=tokens["owner"])
        tokens[papel] = nucleo.autenticar(
            conn, tenant, f"{papel}@nyroh.com", f"senha-{papel}-123")
    estado = integracao.EstadoEcossistema()
    estado.ligar_nucleo(conn)
    for slug in ("nyroh", "cliente-a"):
        estado.registrar_cliente("nyroh", slug, slug,
                                 token_sessao=tokens["owner"])
    return conn, tenant, tokens, estado


class Base(unittest.TestCase):
    def setUp(self):
        self.conn, self.tenant, self.tok, self.estado = ambiente()

    def tearDown(self):
        reiniciar_fonte_padrao(token_sessao=self.tok["owner"],
                               nucleo_conn=self.conn,
                               tenant_id=self.tenant)
        self.conn.close()


class TestSandboxBubblewrap(Base):
    def _peca(self, conteudo, nome="peca-v8"):
        registro = nucleo.registrar_autocriacao_com_sessao(
            self.conn, self.tenant, nome, "script", conteudo,
            token_sessao=self.tok["member"])
        return registro["id"] if isinstance(registro, dict) else registro

    def test_member_so_executa_na_sandbox_provada(self):
        conteudo = (
            "import os, socket\n"
            "assert not os.path.exists('/etc/passwd')\n"
            "assert not os.path.exists('/home')\n"
            "assert os.getuid() == 65534\n"
            "assert not any(k.startswith('NYROH_') "
            "for k in os.environ)\n"
            "try:\n"
            "    open('/usr/escape', 'w'); raise SystemExit(9)\n"
            "except OSError:\n"
            "    pass\n"
            "s = socket.socket(); s.settimeout(2)\n"
            "try:\n"
            "    s.connect(('1.1.1.1', 53)); raise SystemExit(10)\n"
            "except OSError:\n"
            "    pass\n"
            "open('/tmp/ok', 'w').write('ok')\n"
            "print('contido')\n")
        registro = self._peca(conteudo)
        evidencia = nucleo.executar_teste_sandbox_autocriacao(
            self.conn, self.tenant, registro,
            token_sessao=self.tok["member"])
        self.assertEqual(evidencia["tipo"], "sandbox_bubblewrap")
        self.assertEqual(evidencia["resultado"], "passou")
        detalhes = evidencia["detalhes"]
        self.assertEqual(detalhes["sandbox"], "bubblewrap")
        self.assertIn("bubblewrap", detalhes["bwrap_versao"])
        self.assertTrue(detalhes["sonda"]["rede_morta"])
        self.assertTrue(detalhes["sonda"]["raiz_somente_leitura"])
        self.assertTrue(detalhes["sonda"]["tmp_gravavel"])
        self.assertEqual(detalhes["limites"]["memoria_bytes"],
                         256 * 1024 * 1024)
        estado = nucleo.estado_autocriacao(
            self.conn, self.tenant, registro,
            token_sessao=self.tok["member"])
        self.assertTrue(estado["teste_passou"])
        self.assertEqual(
            estado["teste_evidencia"]["detalhes"]["sonda"]["uid"],
            65534)

    def test_sem_bwrap_member_nao_executa_nem_registra(self):
        registro = self._peca("print('ok')", "peca-sem-bwrap")
        with mock.patch.dict(
                os.environ,
                {"NYROH_BWRAP_CAMINHO": "/nao/existe/bwrap"}):
            with self.assertRaises(nucleo.SandboxIndisponivelError):
                nucleo.executar_teste_sandbox_autocriacao(
                    self.conn, self.tenant, registro,
                    token_sessao=self.tok["member"])
        estado = nucleo.estado_autocriacao(
            self.conn, self.tenant, registro,
            token_sessao=self.tok["member"])
        self.assertEqual(estado["estado"], "registrado")
        self.assertIsNone(estado["teste_passou"])

    def test_viewer_nao_executa_e_limites_barram(self):
        registro = self._peca("print('ok')", "peca-viewer")
        with self.assertRaises(nucleo.AuthError):
            nucleo.executar_teste_sandbox_autocriacao(
                self.conn, self.tenant, registro,
                token_sessao=self.tok["viewer"])
        memoria = self._peca(
            "x = bytearray(400 * 1024 * 1024)\nprint(len(x))",
            "peca-memoria")
        evidencia = nucleo.executar_teste_sandbox_autocriacao(
            self.conn, self.tenant, memoria,
            token_sessao=self.tok["member"])
        self.assertEqual(evidencia["resultado"], "falhou")
        self.assertNotEqual(evidencia["detalhes"]["exit_code"], 0)
        saida = self._peca("print('x' * (20 * 1024 * 1024))",
                           "peca-saida")
        evidencia = nucleo.executar_teste_sandbox_autocriacao(
            self.conn, self.tenant, saida,
            token_sessao=self.tok["member"])
        self.assertEqual(evidencia["resultado"], "falhou")

    def test_promover_sem_bwrap_nao_consume_nem_instala(self):
        registro = self._peca("print('ok')", "peca-promover")
        nucleo.executar_teste_sandbox_autocriacao(
            self.conn, self.tenant, registro,
            token_sessao=self.tok["member"])
        nucleo.registrar_auditoria_autocriacao_com_sessao(
            self.conn, self.tenant, registro, True,
            {"tipo": "revisao", "referencia": "auditoria:volta8",
             "resultado": "aprovada", "criterio": "sandbox bwrap"},
            token_sessao=self.tok["admin"])
        aprovacao = nucleo.emitir_aprovacao(
            self.conn, self.tenant, nucleo.ESCOPO_PROMOVER, registro,
            "owner@nyroh.com", validade_segundos=900,
            token_sessao=self.tok["owner"])
        token_aprovacao = aprovacao["token"] \
            if isinstance(aprovacao, dict) else aprovacao
        with mock.patch.dict(
                os.environ,
                {"NYROH_BWRAP_CAMINHO": "/nao/existe/bwrap"}):
            with self.assertRaises(nucleo.SandboxIndisponivelError):
                nucleo.promover_autocriacao(
                    self.conn, self.tenant, registro, token_aprovacao,
                    token_sessao=self.tok["owner"])
        estado = nucleo.estado_autocriacao(
            self.conn, self.tenant, registro,
            token_sessao=self.tok["owner"])
        self.assertEqual(estado["estado"], "auditado")
        self.assertEqual(nucleo.pecas_instaladas(
            self.conn, self.tenant, token_sessao=self.tok["owner"]),
            [])
        # Aprovacao nao foi consumida: com bwrap de volta, promove.
        nucleo.promover_autocriacao(
            self.conn, self.tenant, registro, token_aprovacao,
            token_sessao=self.tok["owner"])
        instaladas = nucleo.pecas_instaladas(
            self.conn, self.tenant, token_sessao=self.tok["owner"])
        self.assertEqual([p["nome"] for p in instaladas],
                         ["peca-promover"])
        linha = self.conn.execute(
            "SELECT sandbox_evidencia FROM pecas_instaladas"
            " WHERE tenant_id = ? AND registro_id = ?",
            (self.tenant, registro)).fetchone()
        gravada = json.loads(linha[0])
        self.assertEqual(gravada["detalhes"]["sandbox"], "bubblewrap")
        self.assertTrue(gravada["detalhes"]["sonda"]["rede_morta"])


class TestFonteAssinada(Base):
    def _registro_v2(self):
        registro = FonteRegistry(fonte(1))
        registro.publicar(
            fonte(2, 110_000), token_sessao=self.tok["owner"],
            nucleo_conn=self.conn, tenant_id=self.tenant)
        return registro

    def test_publica_assina_e_carrega_conferindo(self):
        registro = self._registro_v2()
        dados = registro.to_dict()
        self.assertIn("2", dados["assinaturas"])
        assinatura = dados["assinaturas"]["2"]
        self.assertEqual(assinatura["email"], "owner@nyroh.com")
        self.assertEqual(assinatura["algoritmo"], "hmac-sha256")
        self.assertNotIn(SEGREDO, json.dumps(dados))
        carregado = FonteRegistry.from_dict(copy.deepcopy(dados))
        self.assertTrue(carregado.selado)
        self.assertEqual(carregado.atual().oferta_centavos, 110_000)
        # Estado comum: salva e carrega a cadeia assinada.
        padrao = fonte_padrao()
        self.estado.publicar_fonte(
            padrao, fonte(2, 110_000), "nyroh",
            token_sessao=self.tok["owner"])
        relido = self.estado.carregar_fonte(
            "nyroh", token_sessao=self.tok["member"])
        self.assertTrue(relido.selado)
        self.assertEqual(relido.atual().oferta_centavos, 110_000)

    def test_forjada_sem_assinatura_ou_adulterada_recusa(self):
        dados = self._registro_v2().to_dict()
        sem = copy.deepcopy(dados)
        sem["assinaturas"] = {}
        relido = FonteRegistry.from_dict(sem)
        self.assertFalse(relido.selado)
        with self.assertRaises(PermissionError):
            relido.atual()
        with self.assertRaises(ValueError):
            relido._selar_carregado("carregado_estado")
        adulterada = copy.deepcopy(dados)
        adulterada["versoes"][1]["oferta_centavos"] = 120_000
        adulterada["versoes"][1].pop("hash_fonte", None)
        with self.assertRaises(ValueError):
            FonteRegistry.from_dict(adulterada)
        assinatura_trocada = copy.deepcopy(dados)
        assinatura_trocada["assinaturas"]["2"]["assinatura"] = "0" * 64
        with self.assertRaises(ValueError):
            FonteRegistry.from_dict(assinatura_trocada)
        # Dict forjado direto no estado comum nao grava governando.
        with self.assertRaises(ValueError):
            self.estado.gravar(
                "nyroh", "nyroh", "fonte", "registro", sem,
                token_sessao=self.tok["owner"])

    def test_sem_segredo_ou_segredo_errado_fail_closed(self):
        registro = FonteRegistry(fonte(1))
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("NYROH_FONTE_SEGREDO", None)
            with self.assertRaises(PermissionError):
                registro.publicar(
                    fonte(2, 110_000),
                    token_sessao=self.tok["owner"],
                    nucleo_conn=self.conn, tenant_id=self.tenant)
        self.assertEqual(registro.versoes(), (1,))
        dados = self._registro_v2().to_dict()
        with mock.patch.dict(
                os.environ,
                {"NYROH_FONTE_SEGREDO":
                 "outro-segredo-com-32-caracteres-123"}):
            with self.assertRaises(ValueError):
                FonteRegistry.from_dict(copy.deepcopy(dados))
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("NYROH_FONTE_SEGREDO", None)
            with self.assertRaises(ValueError):
                FonteRegistry.from_dict(copy.deepcopy(dados))
            # Bootstrap canonico v1 exato, sem assinatura, carrega.
            bootstrap = FonteRegistry.from_dict(
                {"versoes": [fonte(1).to_dict()], "atual": 1,
                 "assinaturas": {}})
            self.assertTrue(bootstrap.selado)
            self.assertEqual(bootstrap.atual().versao, 1)

    def test_arquivo_persistido_forjado_recusa_na_carga(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "fonte.db"
            registro = FonteRegistry(fonte(1), caminho=caminho)
            registro.publicar(
                fonte(2, 110_000), token_sessao=self.tok["owner"],
                nucleo_conn=self.conn, tenant_id=self.tenant)
            registro.fechar()
            relido = FonteRegistry(caminho=caminho)
            self.assertTrue(relido.selado)
            self.assertEqual(relido.atual().oferta_centavos, 110_000)
            relido.fechar()
            # Linha v3 forjada direto no SQLite, sem assinatura.
            bruto = sqlite3.connect(caminho)
            v3 = fonte(3, 130_000)
            bruto.execute(
                "INSERT INTO fonte_unica_versoes"
                " (versao, dados_json, hash, assinatura_json)"
                " VALUES (?, ?, ?, NULL)",
                (3, json.dumps(v3.to_dict(), sort_keys=True),
                 v3.hash()))
            bruto.commit()
            bruto.close()
            with self.assertRaises(ValueError):
                FonteRegistry(caminho=caminho)


class TestSupervisorLeituraGovernada(Base):
    def test_leituras_exigem_sessao_interna(self):
        sup = Supervisor(":memory:", nucleo_conn=self.conn,
                         tenant_id=self.tenant)
        agora = datetime.now(timezone.utc)
        mid = sup.criar_missao(
            "t", "in", "out", "member@nyroh.com", quando=agora,
            token_sessao=self.tok["member"])
        sup.registrar_checkpoint(
            mid, "etapa", "prova", quando=agora,
            token_sessao=self.tok["member"])
        leituras = (
            lambda token: sup.missao(mid, token_sessao=token),
            lambda token: sup.checkpoints(mid, token_sessao=token),
            lambda token: sup.painel(quando=agora, token_sessao=token),
            lambda token: sup.vigia_decisoes(
                quando=agora, token_sessao=token),
        )
        for leitura in leituras:
            for token in (None, "invalido", self.tok["viewer"]):
                with self.assertRaises(PermissionError):
                    leitura(token)
            self.assertTrue(leitura(self.tok["member"]))

    def test_persistido_sem_autoridade_nao_le_e_rascunho_le(self):
        with tempfile.TemporaryDirectory() as pasta:
            sup = Supervisor(str(Path(pasta) / "sup.db"))
            for leitura in (
                    lambda: sup.missao("x"),
                    lambda: sup.checkpoints("x"),
                    lambda: sup.painel(),
                    lambda: sup.vigia_decisoes()):
                with self.assertRaises(PermissionError):
                    leitura()
        rascunho = Supervisor()
        mid = rascunho.criar_missao("t", "in", "out", "especialista-a")
        self.assertEqual(rascunho.missao(mid)["dono"],
                         "especialista-a")
        self.assertEqual(rascunho.checkpoints(mid), [])
        self.assertTrue(rascunho.painel()["missoes"])


class TestAprovadorOwnerOnlyEItem14(Base):
    def test_catalogo_permissoes_e_acoes_sensiveis(self):
        self.assertTrue(nucleo.tem_permissao(
            "owner", "aprovar_excecao"))
        self.assertTrue(nucleo.tem_permissao(
            "owner", "publicar_fonte"))
        for papel in ("admin", "member", "viewer"):
            self.assertFalse(nucleo.tem_permissao(
                papel, "aprovar_excecao"))
            self.assertFalse(nucleo.tem_permissao(
                papel, "publicar_fonte"))
        for papel in ("owner", "admin", "member"):
            self.assertTrue(nucleo.tem_permissao(
                papel, "executar_sandbox"))
        self.assertFalse(nucleo.tem_permissao(
            "viewer", "executar_sandbox"))
        for acao in ("publicar_fonte", "aprovar_excecao",
                     "executar_sandbox"):
            self.assertEqual(nucleo.ACOES_SENSIVEIS[acao], acao)
        manifesto = nucleo.manifesto_base()
        self.assertIn("executar_sandbox",
                      manifesto["acoes_sensiveis"])

    def test_aprovador_preco_admin_nao_nasce_owner_sim(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = str(Path(pasta) / "nucleo.db")
            with mock.patch.dict(
                    os.environ, {"NYROH_NUCLEO_CAMINHO": caminho}):
                conn = nucleo.abrir_banco(caminho)
                tenant = nucleo.criar_tenant(conn, "Nyroh", "nyroh")
                nucleo.criar_usuario(conn, tenant, "owner@nyroh.com",
                                     "senha-owner-123", "owner")
                tok_owner = nucleo.autenticar(
                    conn, tenant, "owner@nyroh.com", "senha-owner-123")
                tokens = {}
                for papel in ("admin", "member"):
                    nucleo.criar_usuario(
                        conn, tenant, f"{papel}@nyroh.com",
                        f"senha-{papel}-123", papel,
                        token_sessao=tok_owner)
                    tokens[papel] = nucleo.autenticar(
                        conn, tenant, f"{papel}@nyroh.com",
                        f"senha-{papel}-123")
                for papel in ("admin", "member"):
                    with self.assertRaises(dinheiro.PrecoNaoPermitido):
                        dinheiro.AprovadorPrecoValidado.da_sessao_nucleo(
                            conn, tenant, tokens[papel])
                aprovador = dinheiro.AprovadorPrecoValidado \
                    .da_sessao_nucleo(conn, tenant, tok_owner)
                self.assertEqual(aprovador.papel, "owner")
                conn.close()
        with self.assertRaises(ValueError):
            dinheiro.ExcecaoPrecoAprovada(
                50_000, "admin@nyroh.com", "piloto",
                datetime.now(timezone.utc).date(),
                datetime.now(timezone.utc).date()
                + timedelta(days=30),
                cliente_id="cliente-a", aprovador_tenant_id=1,
                aprovador_usuario_id=2, aprovador_papel="admin")
        # Alinhado com o nucleo: admin nao aprova excecao, owner sim.
        valida = datetime.now(timezone.utc) + timedelta(days=1)
        with self.assertRaises(Exception):
            nucleo.aprovar_excecao_preco(
                self.conn, self.tenant, "cliente-a", 90_000, "t",
                valida, token_sessao=self.tok["admin"])
        self.assertTrue(nucleo.aprovar_excecao_preco(
            self.conn, self.tenant, "cliente-a", 90_000, "t",
            valida, token_sessao=self.tok["owner"]))


if __name__ == "__main__":
    unittest.main()
