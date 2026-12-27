"""Volta 6 dinheiro: autoridade canonica, placar auditavel, gatilhos."""

import copy
import os
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
_TMP = tempfile.mkdtemp(prefix="nyroh-v6-")
_CAMINHO = os.path.join(_TMP, "nucleo.db")
os.environ["NYROH_NUCLEO_CAMINHO"] = _CAMINHO

from nyroh_core import dinheiro as d  # noqa: E402
from nyroh_core import nucleo  # noqa: E402
from nyroh_core.fonte_supervisor import FonteRegistry, FonteUnica  # noqa: E402

HOJE = date.today()
CONN = nucleo.abrir_banco(_CAMINHO)
TENANT = nucleo.criar_tenant(CONN, "Nyroh", "nyroh")
nucleo.criar_usuario(CONN, TENANT, "owner@nyroh.com.br",
                     "senha-forte-123", "owner")
TOK_OWNER = nucleo.autenticar(CONN, TENANT, "owner@nyroh.com.br",
                              "senha-forte-123")
nucleo.criar_usuario(CONN, TENANT, "member@nyroh.com.br",
                     "senha-forte-123", "member", token_sessao=TOK_OWNER)
TOK_MEMBER = nucleo.autenticar(CONN, TENANT, "member@nyroh.com.br",
                               "senha-forte-123")
APROVADOR = d.AprovadorPrecoValidado.da_sessao_nucleo(CONN, TENANT, TOK_OWNER)
ATOR = d.AtorCobrancaValidado.da_sessao_nucleo(CONN, TENANT, TOK_MEMBER)


def cobranca_emitida(cid="cob-v6", cliente="cli-1"):
    cob = d.Cobranca(cid, cliente, "assinatura nyroh", 100_000, HOJE,
                     HOJE + timedelta(days=9), d.MetodoPagamento.PIX)
    cob.emitir(HOJE)
    return cob


def registro_placar(realizado=0):
    return d.RegistroPlacar(
        "cli-1", "pelicula", "meta_ads",
        d.Periodo.mes(HOJE.year, HOJE.month), 100_000, realizado,
        "criativo", "trocar", "Raphael", HOJE + timedelta(days=10))


class TestVolta6(unittest.TestCase):
    def test_registro_local_nao_governa(self):
        fonte_v2 = FonteUnica(
            versao=2, vigente_desde="2026-12-01T00:00:00-03:00",
            oferta_centavos=120_000, downsell_centavos=40_000)
        local = FonteRegistry()
        local.publicar(fonte_v2)
        for chamada in (
                lambda: d.precos_permitidos(registro_fonte=local),
                lambda: d.OfertaVigente("assinatura v2", 120_000, HOJE,
                                        fonte=fonte_v2,
                                        registro_fonte=local),
                lambda: d.Cobranca(
                    "cob-local", "cli-1", "assinatura v2", 120_000,
                    HOJE, HOJE + timedelta(days=9),
                    d.MetodoPagamento.PIX, fonte=fonte_v2,
                    registro_fonte=local)):
            with self.assertRaises(d.PrecoNaoPermitido):
                chamada()
        self.assertEqual(d.precos_permitidos(
            registro_fonte=d.fonte_padrao()), frozenset({100_000, 38_000}))
        dados = cobranca_emitida("cob-fake").to_dict()
        dados["fonte"]["oferta_centavos"] = 1
        dados["valor_centavos"] = 1
        with self.assertRaises(ValueError):
            d.Cobranca.from_dict(dados)

    def test_banco_fabricado_e_texto_livre_nao_sao_autoridade(self):
        for caminho in (None, os.path.join(_TMP, "fabricado.db")):
            conn = nucleo.abrir_banco(caminho) if caminho \
                else nucleo.abrir_banco()
            tenant = nucleo.criar_tenant(conn, "Fake", "fake")
            nucleo.criar_usuario(conn, tenant, "fake@x.com.br",
                                 "senha-forte-123", "owner")
            token = nucleo.autenticar(conn, tenant, "fake@x.com.br",
                                      "senha-forte-123")
            with self.assertRaises(d.PrecoNaoPermitido):
                d.AprovadorPrecoValidado.da_sessao_nucleo(
                    conn, tenant, token)
            with self.assertRaises(d.PrecoNaoPermitido):
                d.AtorCobrancaValidado.da_sessao_nucleo(
                    conn, tenant, token)
        with self.assertRaises(d.PrecoNaoPermitido):
            d.registrar_aprovacao_preco(
                50_000, aprovado_por="owner@nyroh.com.br",
                motivo="piloto", data_aprovacao=HOJE,
                valida_ate=HOJE + timedelta(days=30), cliente_id="cli-1")
        with self.assertRaises(d.PrecoNaoPermitido):
            d.SessaoAprovacaoPreco("Thomas")
        with self.assertRaises(d.PrecoNaoPermitido):
            d.RegistroAprovacoesPreco.from_dict({"aprovacoes": []})
        exc = d.registrar_aprovacao_preco(
            50_000, aprovador=APROVADOR, motivo="piloto cli-9",
            data_aprovacao=HOJE, valida_ate=HOJE + timedelta(days=30),
            cliente_id="cli-9")
        self.assertEqual((exc.aprovado_por, exc.aprovador_papel),
                         ("owner@nyroh.com.br", "owner"))

    def test_excecao_cliente_e_teto(self):
        with self.assertRaises(ValueError):
            d.ExcecaoPrecoAprovada(50_000, "owner@nyroh.com.br",
                                   "piloto", HOJE,
                                   HOJE + timedelta(days=30))
        with self.assertRaises(ValueError):
            d.ExcecaoPrecoAprovada(
                50_000, "owner@nyroh.com.br", "piloto", HOJE,
                HOJE + timedelta(
                    days=d.VALIDADE_MAXIMA_EXCECAO_DIAS + 1),
                cliente_id="cli-1")
        exc = d.registrar_aprovacao_preco(
            50_000, aprovador=APROVADOR, motivo="piloto cli-7",
            data_aprovacao=HOJE, valida_ate=HOJE + timedelta(days=30),
            cliente_id="cli-7")
        with self.assertRaises(d.PrecoNaoPermitido):
            exc.validar_uso(HOJE)
        with self.assertRaises(d.PrecoNaoPermitido):
            exc.validar_uso(HOJE, cliente_id="cli-8")
        exc.validar_uso(HOJE, cliente_id="cli-7")

    def test_atos_cobranca_exigem_ator(self):
        cob = cobranca_emitida("cob-ator-1")
        with self.assertRaises(d.PrecoNaoPermitido):
            cob.registrar_pagamento("tx-1", 100_000,
                                    d.MetodoPagamento.PIX, HOJE)
        with self.assertRaises(d.PrecoNaoPermitido):
            cob.cancelar(HOJE, "desistiu", ator=ATOR)
        cob.registrar_pagamento("tx-1", 100_000, d.MetodoPagamento.PIX,
                                HOJE, ator=ATOR)
        with self.assertRaises(d.PrecoNaoPermitido):
            cob.marcar_nota_emitida("NF-1", ator=ATOR)
        cob.marcar_nota_emitida("NF-1", ator=APROVADOR)
        with self.assertRaises(d.PrecoNaoPermitido):
            cob.estornar(HOJE, "devolvido", ator=ATOR)
        cob.estornar(HOJE, "devolvido", ator=APROVADOR)
        self.assertEqual([e["acao"] for e in cob.auditoria],
                         ["pagamento", "nota_emitida", "estorno"])
        self.assertEqual(
            len(d.Cobranca.from_dict(cob.to_dict()).auditoria), 3)
        outra = cobranca_emitida("cob-ator-2")
        outra.cancelar(HOJE, "desistiu", ator=APROVADOR)
        self.assertEqual(outra.estado, d.EstadoCobranca.CANCELADA)

    def test_placar_historico_e_reconciliacao(self):
        placar = d.PlacarUnico()
        placar.adicionar(registro_placar(0))
        with self.assertRaises(ValueError):
            placar.atualizar(registro_placar(50_000))
        placar.atualizar(registro_placar(90_000),
                         ator="owner@nyroh.com.br", motivo="parcial",
                         data=HOJE)
        self.assertEqual([e.tipo for e in placar.historico],
                         ["adicionado", "atualizado"])
        self.assertEqual(
            placar.historico[1].anterior.realizado_centavos, 0)
        adulterado = copy.deepcopy(placar.to_dict())
        adulterado["historico"][1]["anterior"]["realizado_centavos"] = 7
        with self.assertRaises(ValueError):
            d.PlacarUnico.from_dict(adulterado)
        cob = cobranca_emitida("cob-placar")
        cob.registrar_pagamento("tx-p", 100_000, d.MetodoPagamento.PIX,
                                HOJE, ator=ATOR)
        extrato = [d.LancamentoExtrato("tx-p", 100_000,
                                       d.MetodoPagamento.PIX, HOJE)]
        resultado = placar.reconciliar_com_cobrancas([cob], extrato)
        self.assertFalse(resultado.fechou)
        self.assertEqual(resultado.divergencias[0].esperado_centavos,
                         100_000)
        placar.atualizar(registro_placar(100_000),
                         ator="owner@nyroh.com.br", motivo="extrato")
        self.assertTrue(
            placar.reconciliar_com_cobrancas([cob], extrato).fechou)
        self.assertEqual(
            d.PlacarUnico().reconciliar_com_cobrancas(
                [cob]).clientes_sem_placar, ("cli-1",))

    def test_gatilhos_retencao(self):
        maquina = d.MaquinaRetencao("cli-1", d.EstadoRetencao.ATIVO)
        cob = cobranca_emitida("cob-ret")
        cob.atualizar_por_data(HOJE + timedelta(days=30))
        transicao = maquina.aplicar_evento_cobranca(
            cob, dono="Raphael", data=HOJE + timedelta(days=30))
        self.assertEqual((maquina.estado, transicao.gatilho),
                         (d.EstadoRetencao.EM_RISCO, "inadimplencia"))
        cob.registrar_pagamento("tx-r", 100_000, d.MetodoPagamento.PIX,
                                HOJE + timedelta(days=31), ator=ATOR)
        maquina.aplicar_evento_cobranca(
            cob, dono="Raphael", data=HOJE + timedelta(days=31))
        self.assertEqual(maquina.estado, d.EstadoRetencao.ATIVO)
        maquina.aplicar_evento_suporte(dono="Raphael", data=HOJE + timedelta(days=32),
                                       prioridade="critica")
        self.assertEqual(maquina.estado, d.EstadoRetencao.EM_RISCO)
        maquina.aplicar_evento_suporte(dono="Raphael", data=HOJE + timedelta(days=32),
                                       resolvido=True)
        self.assertEqual(maquina.estado, d.EstadoRetencao.RECUPERACAO)
        maquina.aplicar_evento_suporte(dono="Raphael", data=HOJE + timedelta(days=32),
                                       sla_estourado=True)
        self.assertEqual(maquina.estado, d.EstadoRetencao.EM_RISCO)
        with self.assertRaises(ValueError):
            maquina.aplicar_evento("livre", dono="Raphael", data=HOJE + timedelta(days=32))
        with self.assertRaises(ValueError):
            maquina.aplicar_evento_cobranca(
                cobranca_emitida("cob-outro", cliente="cli-9"),
                dono="Raphael", data=HOJE + timedelta(days=32))
        self.assertEqual(
            d.MaquinaRetencao.from_dict(
                maquina.to_dict()).historico[0].gatilho, "inadimplencia")

    def test_sinonimos_recursivos(self):
        base = registro_placar(0).to_dict()
        mutacoes = (
            lambda r: r["periodo"].update(precoPromocional=1),
            lambda r: r.update(detalhe={"mensalidade_especial": 1}),
            lambda r: r.update(detalhe=[{"preco.final": 1}]),
            lambda r: r.update(ticket_mensal=1),
        )
        for mutacao in mutacoes:
            dados = {"registros": [copy.deepcopy(base)]}
            mutacao(dados["registros"][0])
            with self.assertRaises(ValueError):
                d.PlacarUnico.from_dict(dados)
        with self.assertRaises(ValueError):
            d.PesosHealth.de_dict({
                "resultado": 35, "uso": 20, "relacionamento": 20,
                "pagamento": 15, "suporte": 10, "preco": 100_000})
        with self.assertRaises(d.PrecoNaoPermitido):
            d.OfertaVigente("preco promocional", 100_000, HOJE)
        with self.assertRaises(d.PrecoNaoPermitido):
            d.OfertaVigente("downsell especial", 100_000, HOJE)


if __name__ == "__main__":
    unittest.main()
