"""Testes da camada 3, dinheiro: itens 11, 12 e 13 do roadmap Nyroh."""

import contextlib
import copy
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from nyroh_core import nucleo  # noqa: E402
from nyroh_core.dinheiro import (  # noqa: E402
    AprovadorPrecoValidado,
    AtorCobrancaValidado,
    Cobranca,
    ConfigCobranca,
    EstadoCobranca,
    EstadoRetencao,
    ExcecaoPrecoAprovada,
    LancamentoExtrato,
    MaquinaRetencao,
    MetodoPagamento,
    OfertaVigente,
    PagamentoDuplicado,
    Periodo,
    PesosHealth,
    PlacarUnico,
    PrecoNaoPermitido,
    RegistroCoorte,
    RegistroDuplicado,
    RegistroAprovacoesPreco,
    RegistroPlacar,
    SessaoAprovacaoPreco,
    SubscoresHealth,
    TaxaMetodo,
    TaxonomiaChurn,
    TransicaoInvalida,
    analisar_coortes,
    calcular_health,
    contar_churn,
    fonte_padrao,
    precos_permitidos,
    reconciliar,
    registrar_aprovacao_preco,
    registro_aprovacoes_padrao,
    registro_fonte_padrao,
    registro_fonte_padrao_para_dict,
    restaurar_registro_aprovacoes_padrao,
    restaurar_registro_fonte_padrao,
)
from nyroh_core import dinheiro as dinheiro_mod  # noqa: E402
from nyroh_core.fonte_supervisor import (  # noqa: E402
    FonteRegistry, FonteUnica, reiniciar_fonte_padrao,
)

JAN = Periodo.mes(2027, 1)
FEV = Periodo.mes(2027, 2)

EMAIL_APROVADOR = "thomas@nyroh.com.br"
EMAIL_ATOR = "operacao@nyroh.com.br"
_APROVADOR = None
_ATOR = None
_FIXTURE = {}


def _iniciar_fixture_canonica():
    """Banco canonico temporario da implantacao, volta 6.

    Autoridade de preco e ator de cobranca so nascem de sessao do
    banco canonico, caminho em NYROH_NUCLEO_CAMINHO. A fixture cria
    esse banco em pasta temporaria, declara o caminho no ambiente
    durante o modulo e restaura o ambiente anterior no fim, para
    nao vazar autoridade para os outros modulos da suite.
    """
    global _APROVADOR, _ATOR
    if _FIXTURE:
        return _FIXTURE
    pasta = tempfile.TemporaryDirectory(prefix="nyroh-dinheiro-")
    caminho = os.path.join(pasta.name, "nucleo.db")
    env_anterior = os.environ.get("NYROH_NUCLEO_CAMINHO")
    os.environ["NYROH_NUCLEO_CAMINHO"] = caminho
    conn = nucleo.abrir_banco(caminho)
    tenant = nucleo.criar_tenant(conn, "Nyroh", "nyroh")
    nucleo.criar_usuario(
        conn, tenant, EMAIL_APROVADOR, "senha-forte-123", "owner")
    token_owner = nucleo.autenticar(
        conn, tenant, EMAIL_APROVADOR, "senha-forte-123")
    nucleo.criar_usuario(
        conn, tenant, EMAIL_ATOR, "senha-forte-123", "member",
        token_sessao=token_owner)
    token_ator = nucleo.autenticar(
        conn, tenant, EMAIL_ATOR, "senha-forte-123")
    _APROVADOR = AprovadorPrecoValidado.da_sessao_nucleo(
        conn, tenant, token_owner)
    _ATOR = AtorCobrancaValidado.da_sessao_nucleo(conn, tenant, token_ator)
    _FIXTURE.update(pasta=pasta, caminho=caminho, conn=conn,
                    tenant=tenant, token_owner=token_owner,
                    env_anterior=env_anterior)
    return _FIXTURE


def _encerrar_fixture_canonica():
    global _APROVADOR, _ATOR
    if not _FIXTURE:
        return
    reiniciar_fonte_padrao(
        token_sessao=_FIXTURE["token_owner"],
        nucleo_conn=_FIXTURE["conn"], tenant_id=_FIXTURE["tenant"])
    if _FIXTURE["env_anterior"] is None:
        os.environ.pop("NYROH_NUCLEO_CAMINHO", None)
    else:
        os.environ["NYROH_NUCLEO_CAMINHO"] = _FIXTURE["env_anterior"]
    _FIXTURE["conn"].close()
    _FIXTURE["pasta"].cleanup()
    _FIXTURE.clear()
    _APROVADOR = None
    _ATOR = None


def setUpModule():
    _iniciar_fixture_canonica()


def tearDownModule():
    _encerrar_fixture_canonica()


def aprovador_teste():
    """Aprovador real de sessao canonica, nunca nome em texto livre."""
    _iniciar_fixture_canonica()
    return _APROVADOR


def ator_teste():
    """Ator de cobranca de sessao canonica, member que registra."""
    _iniciar_fixture_canonica()
    return _ATOR


@contextlib.contextmanager
def fonte_v2_selada(oferta_centavos=120_000, downsell_centavos=40_000):
    """Publica a v2 no registro canonico selado, com sessao owner.

    Registro local fabricado nao governa preco na volta 6. A v2
    entra no padrao selado que manda e sai no fim do bloco, com
    reinicio governado pela mesma sessao owner, para o preco
    padrao dos outros testes seguir na v1 oficial.
    """
    fixture = _iniciar_fixture_canonica()
    fonte_v2 = FonteUnica(
        versao=2, vigente_desde=datetime.now(timezone.utc).isoformat(),
        oferta_centavos=oferta_centavos,
        downsell_centavos=downsell_centavos)
    registro = fonte_padrao()
    registro.publicar(
        fonte_v2, token_sessao=fixture["token_owner"],
        nucleo_conn=fixture["conn"], tenant_id=fixture["tenant"])
    try:
        yield fonte_v2, registro
    finally:
        reiniciar_fonte_padrao(
            token_sessao=fixture["token_owner"],
            nucleo_conn=fixture["conn"], tenant_id=fixture["tenant"])

def registro(cliente="cli-1", nicho="pelicula", canal="meta_ads", periodo=JAN,
             meta=100_000, realizado=80_000, gargalo="criativo fraco",
             decisao="trocar criativo", dono="Raphael", prazo=date(2027, 1, 20),
             registro_id=None):
    return RegistroPlacar(
        cliente_id=cliente, nicho=nicho, canal=canal, periodo=periodo,
        meta_centavos=meta, realizado_centavos=realizado, gargalo=gargalo,
        decisao=decisao, dono=dono, prazo=prazo, registro_id=registro_id,
    )


class TestPlacarUnico(unittest.TestCase):
    def setUp(self):
        self.placar = PlacarUnico()
        self.placar.adicionar(registro())
        self.placar.adicionar(registro(
            cliente="cli-2", canal="google_ads", realizado=120_000,
            gargalo="nenhum", decisao="escalar", dono="Luiz",
            prazo=date(2027, 1, 25)))
        self.placar.adicionar(registro(
            cliente="cli-3", nicho="refrigeracao", periodo=FEV,
            meta=50_000, realizado=10_000, gargalo="sem tecnico",
            decisao="contratar parceiro", dono="Thomas",
            prazo=date(2027, 2, 10)))

    def test_resumo_total(self):
        total = self.placar.resumo()
        self.assertEqual(total.meta_centavos, 250_000)
        self.assertEqual(total.realizado_centavos, 210_000)
        self.assertEqual(total.falta_centavos, 40_000)
        self.assertEqual(total.atingimento_bps, 8400)
        self.assertEqual(total.status, "atencao")
        self.assertEqual(total.registros, 3)

    def test_gargalo_principal_e_o_da_maior_falta(self):
        total = self.placar.resumo()
        self.assertEqual(total.gargalo_principal, "sem tecnico")
        self.assertEqual(total.decisao_prioritaria, "contratar parceiro")
        self.assertEqual(total.dono, "Thomas")
        self.assertEqual(total.prazo_mais_proximo, date(2027, 1, 20))

    def test_agrupar_por_cliente_nicho_canal_periodo(self):
        por_cliente = {l.chave: l for l in self.placar.agrupar_por("cliente")}
        self.assertEqual(por_cliente["cli-2"].status, "meta_atingida")
        self.assertEqual(por_cliente["cli-2"].excedente_centavos, 20_000)
        por_nicho = {l.chave: l for l in self.placar.agrupar_por("nicho")}
        self.assertEqual(por_nicho["pelicula"].realizado_centavos, 200_000)
        self.assertEqual(por_nicho["refrigeracao"].status, "critico")
        por_canal = {l.chave: l for l in self.placar.agrupar_por("canal")}
        self.assertEqual(por_canal["google_ads"].meta_centavos, 100_000)
        por_periodo = self.placar.agrupar_por("periodo")
        self.assertEqual(len(por_periodo), 2)
        # Pior atingimento primeiro.
        self.assertEqual(por_periodo[0].realizado_centavos, 10_000)

    def test_filtros(self):
        self.assertEqual(len(self.placar.filtrar(nicho="pelicula")), 2)
        self.assertEqual(len(self.placar.filtrar(periodo=JAN)), 2)
        self.assertEqual(self.placar.resumo(canal="meta_ads").registros, 2)

    def test_alertas_prazo_vencido_abaixo_da_meta(self):
        alertas = self.placar.alertas(hoje=date(2027, 1, 21))
        self.assertEqual([r.cliente_id for r in alertas], ["cli-1"])

    def test_registro_exige_gargalo_decisao_dono_prazo(self):
        with self.assertRaises(ValueError):
            registro(gargalo="  ")
        with self.assertRaises(ValueError):
            registro(dono="")
        with self.assertRaises(ValueError):
            registro(meta=-1)

    def test_dimensao_invalida_e_meta_zero(self):
        with self.assertRaises(ValueError):
            self.placar.agrupar_por("cidade")
        vazio = PlacarUnico()
        vazio.adicionar(registro(meta=0, realizado=5_000))
        self.assertEqual(vazio.resumo().status, "sem_meta")
        self.assertIsNone(vazio.resumo().atingimento_bps)

    def test_periodo_mes(self):
        self.assertEqual(JAN.inicio, date(2027, 1, 1))
        self.assertEqual(JAN.fim, date(2027, 1, 31))
        self.assertEqual(Periodo.mes(2027, 12).fim, date(2027, 12, 31))
        self.assertTrue(JAN.contem(date(2027, 1, 15)))

    def test_adicionar_repetido_e_idempotente_e_nao_dobra(self):
        placar = PlacarUnico()
        linha = registro(registro_id="ev-1")
        self.assertIs(placar.adicionar(linha), linha)
        # Retry do mesmo objeto, do mesmo registro_id e da mesma linha
        # sem id: nenhum dobra meta nem realizado.
        self.assertIs(placar.adicionar(linha), linha)
        self.assertIs(placar.adicionar(registro(registro_id="ev-1")), linha)
        self.assertIs(placar.adicionar(registro()), linha)
        self.assertIs(placar.adicionar(registro(registro_id="ev-2")), linha)
        self.assertEqual(len(placar.registros), 1)
        self.assertEqual(placar.resumo().meta_centavos, 100_000)
        self.assertEqual(placar.resumo().realizado_centavos, 80_000)

    def test_mesma_linha_com_conteudo_diferente_e_conflito(self):
        placar = PlacarUnico()
        placar.adicionar(registro(registro_id="ev-1"))
        with self.assertRaises(RegistroDuplicado):
            placar.adicionar(registro(realizado=90_000, registro_id="ev-1"))
        with self.assertRaises(RegistroDuplicado):
            placar.adicionar(registro(realizado=90_000))
        with self.assertRaises(RegistroDuplicado):
            placar.adicionar(registro(cliente="cli-9", registro_id="ev-1"))
        # Conflito não altera o placar.
        self.assertEqual(len(placar.registros), 1)
        self.assertEqual(placar.resumo().realizado_centavos, 80_000)

    def test_atualizar_substitui_a_linha_sem_dobrar(self):
        placar = PlacarUnico()
        placar.adicionar(registro(registro_id="ev-1"))
        placar.adicionar(registro(cliente="cli-2", canal="google_ads"))
        atualizada = registro(realizado=95_000, gargalo="quase la",
                               registro_id="ev-2")
        self.assertIs(
            placar.atualizar(atualizada, ator=EMAIL_APROVADOR,
                             motivo="realizado conferido"),
            atualizada)
        self.assertEqual(len(placar.registros), 2)
        self.assertEqual(placar.resumo().meta_centavos, 200_000)
        self.assertEqual(placar.resumo().realizado_centavos, 175_000)
        # Atualizar linha nova insere, reusar id de outra linha recusa.
        placar.atualizar(registro(cliente="cli-3", nicho="refrigeracao"),
                         ator=EMAIL_APROVADOR, motivo="linha nova")
        self.assertEqual(len(placar.registros), 3)
        with self.assertRaises(RegistroDuplicado):
            placar.atualizar(registro(cliente="cli-4", registro_id="ev-2"),
                             ator=EMAIL_APROVADOR, motivo="conflito")


class TestHealth(unittest.TestCase):
    def test_score_ponderado_e_faixa(self):
        resultado = calcular_health(SubscoresHealth(80, 60, 90, 100, 50))
        # 80*35 + 60*20 + 90*20 + 100*15 + 50*10 = 7800, score 78.
        self.assertEqual(resultado.score, 78)
        self.assertEqual(resultado.faixa, "saudavel")
        self.assertEqual(resultado.subscore_mais_fraco, "suporte")
        self.assertIn("chamado", resultado.acao_recomendada)

    def test_faixas_e_tendencia(self):
        critico = calcular_health(SubscoresHealth(10, 10, 10, 10, 10),
                                  score_anterior=40)
        self.assertEqual(critico.faixa, "critico")
        self.assertEqual(critico.tendencia, "caindo")
        self.assertEqual(critico.delta, -30)
        subindo = calcular_health(SubscoresHealth(90, 90, 90, 90, 90),
                                  score_anterior=80)
        self.assertEqual(subindo.tendencia, "subindo")
        sem_base = calcular_health(SubscoresHealth(60, 60, 60, 60, 60))
        self.assertEqual(sem_base.tendencia, "sem_base")
        self.assertEqual(sem_base.faixa, "atencao")

    def test_subscore_fora_da_faixa(self):
        with self.assertRaises(ValueError):
            SubscoresHealth(101, 50, 50, 50, 50)

    def test_pesos_configuraveis_mudam_o_score(self):
        subscores = SubscoresHealth(80, 60, 90, 100, 50)
        pesos = PesosHealth(resultado=50, uso=10, relacionamento=10,
                            pagamento=20, suporte=10)
        # 80*50 + 60*10 + 90*10 + 100*20 + 50*10 = 8000, score 80.
        self.assertEqual(calcular_health(subscores, pesos=pesos).score, 80)
        # Mesmo peso vindo de configuração em mapa, validado igual.
        por_mapa = calcular_health(subscores, pesos={
            "resultado": 50, "uso": 10, "relacionamento": 10,
            "pagamento": 20, "suporte": 10,
        })
        self.assertEqual(por_mapa.score, 80)
        # Peso zero desliga o subscore da conta.
        so_resultado = PesosHealth(resultado=100, uso=0, relacionamento=0,
                                   pagamento=0, suporte=0)
        self.assertEqual(
            calcular_health(subscores, pesos=so_resultado).score, 80)

    def test_pesos_invalidos_recusam(self):
        with self.assertRaises(ValueError):
            PesosHealth(resultado=40, uso=20, relacionamento=20,
                        pagamento=15, suporte=10)  # soma 105
        with self.assertRaises(ValueError):
            PesosHealth(resultado=35.5, uso=19.5, relacionamento=20,
                        pagamento=15, suporte=10)  # float não entra
        with self.assertRaises(ValueError):
            PesosHealth(resultado=True, uso=19, relacionamento=20,
                        pagamento=15, suporte=45)  # bool não entra
        with self.assertRaises(ValueError):
            PesosHealth(resultado=-5, uso=40, relacionamento=20,
                        pagamento=25, suporte=20)
        with self.assertRaises(ValueError):
            PesosHealth(resultado="35", uso=20, relacionamento=20,
                        pagamento=15, suporte=10)
        with self.assertRaises(ValueError):
            PesosHealth.de_dict({"resultado": 35, "uso": 20,
                                 "relacionamento": 20, "pagamento": 15})
        with self.assertRaises(ValueError):
            PesosHealth.de_dict({"resultado": 35, "uso": 20,
                                 "relacionamento": 20, "pagamento": 15,
                                 "suporte": 10, "extra": 0})
        with self.assertRaises(ValueError):
            calcular_health(SubscoresHealth(50, 50, 50, 50, 50),
                            score_anterior=101)


class TestRetencao(unittest.TestCase):
    def test_fluxo_feliz_com_historico(self):
        maquina = MaquinaRetencao("cli-1")
        maquina.transicionar(EstadoRetencao.ATIVO, "onboarding feito",
                             "Raphael", date(2027, 1, 5))
        maquina.transicionar(EstadoRetencao.EM_RISCO, "health caiu",
                             "Raphael", date(2027, 2, 1))
        maquina.transicionar(EstadoRetencao.RECUPERACAO, "plano de resgate",
                             "Luiz", date(2027, 2, 3))
        maquina.transicionar(EstadoRetencao.ATIVO, "resultado voltou",
                             "Luiz", date(2027, 3, 1))
        self.assertEqual(maquina.estado, EstadoRetencao.ATIVO)
        self.assertEqual(len(maquina.historico), 4)
        self.assertEqual(maquina.historico[0].de, EstadoRetencao.ONBOARDING)

    def test_transicao_invalida(self):
        maquina = MaquinaRetencao("cli-1")
        with self.assertRaises(TransicaoInvalida):
            maquina.transicionar(EstadoRetencao.RECUPERACAO, "pulo",
                                 "Raphael", date(2027, 1, 5))
        with self.assertRaises(TransicaoInvalida):
            maquina.transicionar(EstadoRetencao.ONBOARDING, "fica",
                                 "Raphael", date(2027, 1, 5))

    def test_churn_exige_taxonomia_e_reativa(self):
        maquina = MaquinaRetencao("cli-1", EstadoRetencao.ATIVO)
        with self.assertRaises(ValueError):
            maquina.transicionar(EstadoRetencao.CHURN, "saiu",
                                 "Thomas", date(2027, 2, 1))
        maquina.transicionar(EstadoRetencao.CHURN, "saiu", "Thomas",
                             date(2027, 2, 1),
                             motivo_churn=TaxonomiaChurn.SEM_RESULTADO)
        self.assertEqual(maquina.motivo_churn, TaxonomiaChurn.SEM_RESULTADO)
        maquina.transicionar(EstadoRetencao.REATIVADO, "voltou com oferta nova",
                             "Thomas", date(2027, 4, 1))
        self.assertIsNone(maquina.motivo_churn)

    def test_motivo_churn_fora_de_churn_recusa(self):
        maquina = MaquinaRetencao("cli-1")
        with self.assertRaises(ValueError):
            maquina.transicionar(EstadoRetencao.ATIVO, "ok", "Raphael",
                                 date(2027, 1, 5),
                                 motivo_churn=TaxonomiaChurn.PRECO)

    def test_taxonomia_categorias_e_contagem(self):
        self.assertEqual(TaxonomiaChurn.PRECO.categoria, "evitavel")
        self.assertEqual(TaxonomiaChurn.FECHOU_EMPRESA.categoria, "inevitavel")
        self.assertEqual(TaxonomiaChurn.OUTRO.categoria, "indefinido")
        contagem = contar_churn([TaxonomiaChurn.PRECO, TaxonomiaChurn.PRECO,
                                 TaxonomiaChurn.FECHOU_EMPRESA])
        self.assertEqual(contagem["por_motivo"]["preco"], 2)
        self.assertEqual(contagem["por_categoria"]["evitavel"], 2)
        self.assertEqual(contagem["total"]["clientes"], 3)

    def test_coorte_retencao_por_idade(self):
        registros = [
            RegistroCoorte("a", date(2027, 1, 10)),
            RegistroCoorte("b", date(2027, 1, 12), saida=date(2027, 3, 5)),
            RegistroCoorte("c", date(2027, 1, 20), saida=date(2027, 1, 28)),
            RegistroCoorte("d", date(2027, 2, 2)),
        ]
        coortes = analisar_coortes(registros, ate=date(2027, 4, 30))
        jan = coortes["2027-01"]
        self.assertEqual([p.retidos for p in jan], [2, 2, 1, 1])
        self.assertEqual(jan[0].taxa_retencao_bps, 6666)
        self.assertEqual(jan[2].taxa_churn_bps, 6667)
        fev = coortes["2027-02"]
        self.assertEqual([p.retidos for p in fev], [1, 1, 1])


OFERTA = OfertaVigente(nome="assinatura nyroh", valor_centavos=100_000,
                       inicio_vigencia=date(2026, 12, 1))
CONFIG = ConfigCobranca(
    taxas={
        MetodoPagamento.PIX: TaxaMetodo(bps=99),
        MetodoPagamento.CARTAO: TaxaMetodo(bps=349, fixo_centavos=39),
        MetodoPagamento.BOLETO: TaxaMetodo(fixo_centavos=349),
    },
    aliquota_imposto_bps=600,
    reserva_bps=1000,
)


def cobranca_emitida(config=CONFIG, vencimento=date(2027, 1, 10)):
    cobranca = Cobranca.criar_de_oferta(
        "cob-1", "cli-1", OFERTA, data_emissao=date(2027, 1, 1),
        vencimento=vencimento, config=config)
    cobranca.emitir(date(2027, 1, 1))
    return cobranca


class TestCobranca(unittest.TestCase):
    def test_le_oferta_vigente_e_grava_retrato(self):
        cobranca = cobranca_emitida()
        self.assertEqual(cobranca.valor_centavos, 100_000)
        self.assertEqual(cobranca.oferta_nome, "assinatura nyroh")
        self.assertEqual(cobranca.estado, EstadoCobranca.AGUARDANDO_PAGAMENTO)

    def test_oferta_fora_de_vigencia_recusa(self):
        antiga = OfertaVigente("antiga", 38_000, date(2026, 1, 1),
                               fim_vigencia=date(2026, 6, 30))
        with self.assertRaises(ValueError):
            Cobranca.criar_de_oferta("cob-x", "cli-1", antiga,
                                     date(2027, 1, 1), date(2027, 1, 10))

    def test_preco_amarrado_a_fonte_oferta_e_downsell(self):
        self.assertEqual(precos_permitidos(), frozenset({100_000, 38_000}))
        oferta = OfertaVigente("assinatura nyroh", 100_000, date(2026, 12, 1))
        downsell = OfertaVigente("downsell nyroh", 38_000, date(2026, 12, 1))
        self.assertEqual(oferta.preco_origem, "oferta_fonte")
        self.assertEqual(downsell.preco_origem, "downsell_fonte")
        cobranca = Cobranca.criar_de_oferta(
            "cob-down", "cli-1", downsell, date(2027, 1, 1), date(2027, 1, 10))
        self.assertEqual(cobranca.valor_centavos, 38_000)
        self.assertEqual(cobranca.preco_origem, "downsell_fonte")
        self.assertEqual(cobranca.fonte_versao, 1)
        self.assertTrue(cobranca.fonte_hash)
        # Preço inventado não entra, nem na oferta nem direto na cobrança.
        with self.assertRaises(PrecoNaoPermitido):
            OfertaVigente("inventada", 50_000, date(2026, 12, 1))
        with self.assertRaises(PrecoNaoPermitido):
            OfertaVigente("quase", 99_999, date(2026, 12, 1))
        with self.assertRaises(PrecoNaoPermitido):
            Cobranca("cob-y", "cli-1", "direta", 12_345, date(2027, 1, 1),
                     date(2027, 1, 10), MetodoPagamento.PIX)

    def test_preco_fora_da_fonte_so_com_excecao_aprovada_explicita(self):
        excecao = registrar_aprovacao_preco(
            valor_centavos=50_000, aprovador=aprovador_teste(),
            motivo="piloto aprovado para este cliente",
            data_aprovacao=date(2026, 12, 27),
            valida_ate=date(2027, 1, 31), cliente_id="cli-1")
        oferta = OfertaVigente("piloto", 50_000, date(2026, 12, 1),
                               excecao_aprovada=excecao)
        cobranca = Cobranca.criar_de_oferta(
            "cob-piloto", "cli-1", oferta, date(2027, 1, 1), date(2027, 1, 10))
        self.assertEqual(cobranca.valor_centavos, 50_000)
        self.assertEqual(cobranca.preco_origem, "excecao_aprovada")
        self.assertEqual(cobranca.excecao_aprovada.aprovado_por,
                         EMAIL_APROVADOR)
        # Exceção de outro valor não cobre, e exceção sem dono não existe.
        with self.assertRaises(PrecoNaoPermitido):
            OfertaVigente("outro valor", 60_000, date(2026, 12, 1),
                          excecao_aprovada=excecao)
        with self.assertRaises(ValueError):
            ExcecaoPrecoAprovada(50_000, " ", "motivo", date(2026, 12, 27),
                                 date(2027, 1, 31), cliente_id="cli-1")
        with self.assertRaises(ValueError):
            ExcecaoPrecoAprovada(50_000, "Thomas", "", date(2026, 12, 27),
                                 date(2027, 1, 31), cliente_id="cli-1")

    def test_fonte_nova_muda_os_precos_permitidos(self):
        with fonte_v2_selada() as (fonte_v2, registro):
            self.assertTrue(registro.selado)
            self.assertEqual(
                precos_permitidos(fonte_v2, registro_fonte=registro),
                frozenset({120_000, 40_000}))
            self.assertEqual(
                precos_permitidos(registro_fonte=registro),
                frozenset({120_000, 40_000}))
            self.assertEqual(precos_permitidos(),
                             frozenset({120_000, 40_000}))
            nova = OfertaVigente("assinatura v2", 120_000, date.today(),
                                 fonte=fonte_v2, registro_fonte=registro)
            cobranca = Cobranca.criar_de_oferta(
                "cob-v2", "cli-1", nova, date.today(),
                date.today() + timedelta(days=9))
            self.assertEqual(cobranca.fonte_versao, 2)
            with self.assertRaises(PrecoNaoPermitido):
                OfertaVigente("preco velho", 100_000, date.today(),
                              fonte=fonte_v2, registro_fonte=registro)
        self.assertEqual(precos_permitidos(), frozenset({100_000, 38_000}))

    def test_pagamento_pix_total_com_taxa_nota_imposto_reserva(self):
        cobranca = cobranca_emitida()
        pagamento = cobranca.registrar_pagamento(
            "tx-1", 100_000, MetodoPagamento.PIX, date(2027, 1, 5), ator=ator_teste())
        self.assertEqual(pagamento.taxa_centavos, 990)
        self.assertEqual(pagamento.valor_liquido_centavos, 99_010)
        self.assertEqual(cobranca.estado, EstadoCobranca.PAGA)
        self.assertTrue(cobranca.quitada)
        self.assertEqual(cobranca.nota_status, "pendente_emissao")
        provisoes = cobranca.provisoes()
        self.assertEqual(provisoes.imposto_centavos, 6_000)
        # Líquido 100000 - 990 - 6000 = 93010, reserva de 10% = 9301.
        self.assertEqual(provisoes.reserva_centavos, 9_301)
        self.assertEqual(provisoes.disponivel_centavos, 83_709)
        cobranca.marcar_nota_emitida("NF-123", ator=aprovador_teste())
        self.assertEqual(cobranca.nota_status, "emitida")
        self.assertEqual(cobranca.nota_numero, "NF-123")

    def test_parcial_cartao_e_boleto_ate_quitar(self):
        cobranca = cobranca_emitida()
        cobranca.registrar_pagamento("tx-1", 40_000, MetodoPagamento.CARTAO,
                                     date(2027, 1, 5), ator=ator_teste())
        self.assertEqual(cobranca.estado, EstadoCobranca.PARCIALMENTE_PAGA)
        self.assertEqual(cobranca.saldo_devedor_centavos, 60_000)
        # Taxa cartão: 3,49% de 40000 = 1396, mais 39 fixos.
        self.assertEqual(cobranca.total_taxas_centavos, 1_435)
        cobranca.registrar_pagamento("tx-2", 60_000, MetodoPagamento.BOLETO,
                                     date(2027, 1, 8), ator=ator_teste())
        self.assertEqual(cobranca.estado, EstadoCobranca.PAGA)
        self.assertEqual(cobranca.total_taxas_centavos, 1_435 + 349)

    def test_pagamento_duplicado_e_sem_emitir_recusam(self):
        cobranca = cobranca_emitida()
        cobranca.registrar_pagamento("tx-1", 10_000, MetodoPagamento.PIX,
                                     date(2027, 1, 5), ator=ator_teste())
        with self.assertRaises(PagamentoDuplicado):
            cobranca.registrar_pagamento("tx-1", 10_000, MetodoPagamento.PIX,
                                         date(2027, 1, 6), ator=ator_teste())
        nao_emitida = Cobranca.criar_de_oferta(
            "cob-2", "cli-2", OFERTA, date(2027, 1, 1), date(2027, 1, 10))
        with self.assertRaises(TransicaoInvalida):
            nao_emitida.registrar_pagamento("tx-9", 100_000,
                                            MetodoPagamento.PIX,
                                            date(2027, 1, 5), ator=ator_teste())

    def test_excedente_vira_credito(self):
        cobranca = cobranca_emitida()
        cobranca.registrar_pagamento("tx-1", 110_000, MetodoPagamento.PIX,
                                     date(2027, 1, 5), ator=ator_teste())
        self.assertEqual(cobranca.estado, EstadoCobranca.PAGA)
        self.assertEqual(cobranca.excedente_centavos, 10_000)
        # Imposto só sobre o valor da cobrança, não sobre o excedente.
        self.assertEqual(cobranca.provisoes().imposto_centavos, 6_000)

    def test_regua_vencida_cobranca_inadimplente(self):
        cobranca = cobranca_emitida()
        self.assertEqual(cobranca.atualizar_por_data(date(2027, 1, 10)),
                         EstadoCobranca.AGUARDANDO_PAGAMENTO)
        self.assertEqual(cobranca.atualizar_por_data(date(2027, 1, 12)),
                         EstadoCobranca.VENCIDA)
        self.assertEqual(cobranca.atualizar_por_data(date(2027, 1, 20)),
                         EstadoCobranca.EM_COBRANCA)
        self.assertEqual(cobranca.atualizar_por_data(date(2027, 2, 1)),
                         EstadoCobranca.INADIMPLENTE)
        # Pagar depois da régua quita normalmente.
        cobranca.registrar_pagamento("tx-1", 100_000, MetodoPagamento.PIX,
                                     date(2027, 2, 2), ator=ator_teste())
        self.assertEqual(cobranca.estado, EstadoCobranca.PAGA)

    def test_regua_anda_criada_vencida_sem_emitir(self):
        # Criada, nunca emitida, vencimento passou: a régua anda mesmo
        # assim, passo a passo, e não trava em criada.
        cobranca = Cobranca.criar_de_oferta(
            "cob-criada", "cli-1", OFERTA, date(2027, 1, 1),
            date(2027, 1, 10), config=CONFIG)
        self.assertEqual(cobranca.estado, EstadoCobranca.CRIADA)
        self.assertEqual(cobranca.atualizar_por_data(date(2027, 1, 10)),
                         EstadoCobranca.CRIADA)
        self.assertEqual(cobranca.atualizar_por_data(date(2027, 1, 12)),
                         EstadoCobranca.VENCIDA)
        self.assertEqual(
            [(h.de, h.para) for h in cobranca.historico],
            [(EstadoCobranca.CRIADA, EstadoCobranca.VENCIDA)])
        self.assertEqual(cobranca.atualizar_por_data(date(2027, 1, 20)),
                         EstadoCobranca.EM_COBRANCA)
        self.assertEqual(cobranca.atualizar_por_data(date(2027, 2, 1)),
                         EstadoCobranca.INADIMPLENTE)
        # E paga normalmente depois da régua.
        cobranca.registrar_pagamento("tx-1", 100_000, MetodoPagamento.PIX,
                                     date(2027, 2, 2), ator=ator_teste())
        self.assertEqual(cobranca.estado, EstadoCobranca.PAGA)

    def test_regua_criada_muito_atrasada_passa_por_todos_os_passos(self):
        cobranca = Cobranca.criar_de_oferta(
            "cob-atrasada", "cli-1", OFERTA, date(2027, 1, 1),
            date(2027, 1, 10), config=CONFIG)
        self.assertEqual(cobranca.atualizar_por_data(date(2027, 3, 1)),
                         EstadoCobranca.INADIMPLENTE)
        self.assertEqual(
            [h.para for h in cobranca.historico],
            [EstadoCobranca.VENCIDA, EstadoCobranca.EM_COBRANCA,
             EstadoCobranca.INADIMPLENTE])

    def test_renegociar_e_pagar(self):
        cobranca = cobranca_emitida()
        cobranca.atualizar_por_data(date(2027, 1, 20))
        cobranca.renegociar(date(2027, 2, 15), date(2027, 1, 20),
                            "cliente pediu prazo")
        self.assertEqual(cobranca.estado, EstadoCobranca.RENEGOCIADA)
        self.assertEqual(cobranca.vencimento, date(2027, 2, 15))
        cobranca.emitir(date(2027, 1, 21))
        cobranca.registrar_pagamento("tx-1", 100_000, MetodoPagamento.PIX,
                                     date(2027, 2, 10), ator=ator_teste())
        self.assertEqual(cobranca.estado, EstadoCobranca.PAGA)

    def test_cancelar_sem_pagamento_e_estornar_com_nota(self):
        cobranca = cobranca_emitida()
        cobranca.cancelar(date(2027, 1, 3), "cliente desistiu antes de pagar", ator=aprovador_teste())
        self.assertEqual(cobranca.estado, EstadoCobranca.CANCELADA)
        with self.assertRaises(TransicaoInvalida):
            cobranca.registrar_pagamento("tx-1", 100_000, MetodoPagamento.PIX,
                                         date(2027, 1, 4), ator=ator_teste())

        paga = cobranca_emitida()
        paga.registrar_pagamento("tx-1", 100_000, MetodoPagamento.PIX,
                                 date(2027, 1, 5), ator=ator_teste())
        paga.marcar_nota_emitida("NF-9", ator=aprovador_teste())
        with self.assertRaises(TransicaoInvalida):
            paga.cancelar(date(2027, 1, 6), "tentativa errada", ator=aprovador_teste())
        paga.estornar(date(2027, 1, 7), "pagamento devolvido pelo banco", ator=aprovador_teste())
        self.assertEqual(paga.estado, EstadoCobranca.ESTORNADA)
        self.assertEqual(paga.nota_status, "a_cancelar")

    def test_sem_config_taxa_e_imposto_zero(self):
        cobranca = cobranca_emitida(config=ConfigCobranca())
        cobranca.registrar_pagamento("tx-1", 100_000, MetodoPagamento.CARTAO,
                                     date(2027, 1, 5), ator=ator_teste())
        provisoes = cobranca.provisoes()
        self.assertEqual(provisoes.taxas_centavos, 0)
        self.assertEqual(provisoes.imposto_centavos, 0)
        self.assertEqual(provisoes.disponivel_centavos, 100_000)


class TestReconciliacao(unittest.TestCase):
    def setUp(self):
        self.cobranca = cobranca_emitida()
        self.cobranca.registrar_pagamento("tx-1", 40_000, MetodoPagamento.PIX,
                                          date(2027, 1, 5), ator=ator_teste())
        self.cobranca.registrar_pagamento("tx-2", 60_000,
                                          MetodoPagamento.BOLETO,
                                          date(2027, 1, 8), ator=ator_teste())

    def test_extrato_igual_fecha(self):
        resultado = reconciliar([self.cobranca], [
            LancamentoExtrato("tx-1", 40_000, MetodoPagamento.PIX,
                              date(2027, 1, 5)),
            LancamentoExtrato("tx-2", 60_000, MetodoPagamento.BOLETO,
                              date(2027, 1, 9)),
        ])
        self.assertTrue(resultado.fechou)
        self.assertEqual(resultado.conciliados, ("tx-1", "tx-2"))

    def test_divergencia_faltante_e_desconhecido(self):
        resultado = reconciliar([self.cobranca], [
            LancamentoExtrato("tx-1", 39_900, MetodoPagamento.PIX,
                              date(2027, 1, 5)),
            LancamentoExtrato("tx-99", 5_000, MetodoPagamento.PIX,
                              date(2027, 1, 6)),
        ])
        self.assertFalse(resultado.fechou)
        self.assertEqual(resultado.divergencias[0].campo, "valor")
        self.assertEqual(resultado.divergencias[0].esperado, "40000")
        self.assertEqual(resultado.faltantes_no_extrato, ("tx-2",))
        self.assertEqual(resultado.desconhecidos_no_extrato, ("tx-99",))

    def test_divergencia_de_metodo_e_extrato_duplicado(self):
        resultado = reconciliar([self.cobranca], [
            LancamentoExtrato("tx-1", 40_000, MetodoPagamento.CARTAO,
                              date(2027, 1, 5)),
            LancamentoExtrato("tx-2", 60_000, MetodoPagamento.BOLETO,
                              date(2027, 1, 9)),
        ])
        self.assertEqual(resultado.divergencias[0].campo, "metodo")
        with self.assertRaises(ValueError):
            reconciliar([self.cobranca], [
                LancamentoExtrato("tx-1", 40_000, MetodoPagamento.PIX,
                                  date(2027, 1, 5)),
                LancamentoExtrato("tx-1", 40_000, MetodoPagamento.PIX,
                                  date(2027, 1, 5)),
            ])

def excecao_piloto(**mudancas):
    dados = dict(
        valor_centavos=50_000,
        motivo="piloto aprovado para este cliente",
        data_aprovacao=date(2026, 12, 27),
        valida_ate=date(2027, 1, 31),
        cliente_id="cli-1",
    )
    dados.update(mudancas)
    aprovado_por = dados.pop("aprovado_por", None)
    if aprovado_por is not None:
        # Texto livre continua recusando, nome generico ou nao.
        return registrar_aprovacao_preco(
            aprovado_por=aprovado_por, **dados)
    # Aprovação nasce registrada da sessao do nucleo. Construção
    # solta, com nome de aprovador e sem registro, é barrada nos
    # probes abaixo.
    solta = ExcecaoPrecoAprovada(
        aprovado_por=EMAIL_APROVADOR, **dados)
    return registrar_aprovacao_preco(
        solta, aprovador=aprovador_teste())


class TestFonteVivaEFabricada(unittest.TestCase):
    def test_fonte_oficial_viva_sem_retrato_da_importacao(self):
        antiga = cobranca_emitida()
        self.assertEqual(antiga.valor_centavos, 100_000)
        oferta = OfertaVigente("assinatura nyroh", 100_000, date(2026, 12, 1))
        self.assertEqual(oferta.preco_origem, "oferta_fonte")
        with fonte_v2_selada():
            self.assertEqual(precos_permitidos(),
                             frozenset({120_000, 40_000}))
            with self.assertRaises(PrecoNaoPermitido):
                _ = oferta.preco_origem
            nova = OfertaVigente("assinatura v2", 120_000, date.today())
            cobranca = Cobranca.criar_de_oferta(
                "cob-viva", "cli-1", nova, date.today(),
                date.today() + timedelta(days=9))
            self.assertEqual(cobranca.valor_centavos, 120_000)
            self.assertEqual(cobranca.fonte_versao, 2)
        self.assertEqual(antiga.valor_centavos, 100_000)
        self.assertEqual(antiga.fonte_versao, 1)
        self.assertEqual(precos_permitidos(), frozenset({100_000, 38_000}))

    def test_fonte_fabricada_sem_registro_recusa_em_todo_lugar(self):
        fonte_v2 = FonteUnica(
            versao=2,
            vigente_desde=datetime.now(timezone.utc).isoformat(),
            oferta_centavos=120_000, downsell_centavos=40_000)
        with self.assertRaises(PrecoNaoPermitido):
            precos_permitidos(fonte_v2)
        with self.assertRaises(PrecoNaoPermitido):
            OfertaVigente("fabricada", 120_000, date.today(),
                          fonte=fonte_v2)
        with self.assertRaises(PrecoNaoPermitido):
            Cobranca("cob-fab", "cli-1", "fabricada", 120_000,
                     date.today(), date.today() + timedelta(days=9),
                     MetodoPagamento.PIX, fonte=fonte_v2)
        with self.assertRaises(ValueError):
            precos_permitidos(registro_fonte=FonteRegistry())
        local = FonteRegistry()
        local.publicar(fonte_v2)
        self.assertFalse(local.selado)
        with self.assertRaises(PrecoNaoPermitido):
            precos_permitidos(fonte_v2, registro_fonte=local)
        with self.assertRaises(PrecoNaoPermitido):
            precos_permitidos(registro_fonte=local)
        adulterada = FonteUnica(
            versao=2, vigente_desde=fonte_v2.vigente_desde,
            oferta_centavos=999_000, downsell_centavos=40_000)
        with fonte_v2_selada() as (_selada, registro):
            with self.assertRaises(PrecoNaoPermitido):
                precos_permitidos(adulterada, registro_fonte=registro)

    def test_hash_esperado_opcional_confere_a_fonte(self):
        oficial = dinheiro_mod.fonte_padrao().atual()
        self.assertEqual(
            precos_permitidos(hash_esperado=oficial.hash()),
            frozenset({100_000, 38_000}))
        with fonte_v2_selada() as (fonte_v2, registro):
            self.assertEqual(
                precos_permitidos(registro_fonte=registro,
                                  hash_esperado=fonte_v2.hash()),
                frozenset({120_000, 40_000}))
            with self.assertRaises(PrecoNaoPermitido):
                precos_permitidos(registro_fonte=registro,
                                  hash_esperado="0" * 64)
            with self.assertRaises(PrecoNaoPermitido):
                OfertaVigente("hash errado", 120_000, date.today(),
                              registro_fonte=registro,
                              hash_esperado="0" * 64)
            with self.assertRaises(PrecoNaoPermitido):
                precos_permitidos(hash_esperado=oficial.hash())
            fixture = _iniciar_fixture_canonica()
            registro.publicar(
                FonteUnica(
                    versao=3,
                    vigente_desde=datetime.now(timezone.utc).isoformat(),
                    oferta_centavos=130_000, downsell_centavos=45_000),
                token_sessao=fixture["token_owner"],
                nucleo_conn=fixture["conn"],
                tenant_id=fixture["tenant"])
            with self.assertRaises(PrecoNaoPermitido):
                precos_permitidos(fonte_v2, registro_fonte=registro)
            self.assertEqual(precos_permitidos(),
                             frozenset({130_000, 45_000}))
        self.assertEqual(precos_permitidos(), frozenset({100_000, 38_000}))

class TestExcecaoUsoUnicoValidade(unittest.TestCase):
    def test_uso_unico_segunda_cobranca_recusa(self):
        excecao = excecao_piloto()
        oferta = OfertaVigente("piloto", 50_000, date(2026, 12, 1),
                               excecao_aprovada=excecao)
        # Criar oferta não consome.
        self.assertFalse(excecao.usada)
        primeira = Cobranca.criar_de_oferta(
            "cob-1", "cli-1", oferta, date(2027, 1, 1), date(2027, 1, 10))
        self.assertTrue(excecao.usada)
        self.assertEqual(excecao.usada_em_cobranca_id, "cob-1")
        self.assertEqual(primeira.preco_origem, "excecao_aprovada")
        with self.assertRaises(PrecoNaoPermitido):
            Cobranca.criar_de_oferta(
                "cob-2", "cli-1", oferta, date(2027, 1, 2),
                date(2027, 1, 10))
        with self.assertRaises(PrecoNaoPermitido):
            Cobranca("cob-3", "cli-1", "piloto", 50_000, date(2027, 1, 2),
                     date(2027, 1, 10), MetodoPagamento.PIX,
                     excecao_aprovada=excecao)

    def test_validade_e_data_de_aprovacao(self):
        # Uso depois da validade recusa e não consome.
        excecao = excecao_piloto(valida_ate=date(2027, 1, 15))
        oferta = OfertaVigente("piloto", 50_000, date(2026, 12, 1),
                               excecao_aprovada=excecao)
        with self.assertRaises(PrecoNaoPermitido):
            Cobranca.criar_de_oferta(
                "cob-tarde", "cli-1", oferta, date(2027, 1, 16),
                date(2027, 1, 20))
        self.assertFalse(excecao.usada)
        # Uso antes da aprovação recusa.
        with self.assertRaises(PrecoNaoPermitido):
            Cobranca("cob-cedo", "cli-1", "piloto", 50_000,
                     date(2026, 12, 26), date(2027, 1, 10),
                     MetodoPagamento.PIX, excecao_aprovada=excecao)
        # Data de aprovação futura não existe.
        with self.assertRaises(ValueError):
            excecao_piloto(
                data_aprovacao=date.today() + timedelta(days=1),
                valida_ate=date.today() + timedelta(days=30))
        # Validade antes da aprovação não existe.
        with self.assertRaises(ValueError):
            excecao_piloto(valida_ate=date(2026, 12, 26))
        # Exceção vencida antes da vigência da oferta recusa na oferta.
        vencida = excecao_piloto(valida_ate=date(2026, 12, 31))
        with self.assertRaises(PrecoNaoPermitido):
            OfertaVigente("piloto vencido", 50_000, date(2027, 2, 1),
                          excecao_aprovada=vencida)

    def test_aprovador_nomeado_e_cliente_amarrado(self):
        for generico in ("admin", "sistema", "equipe", "aprovador", "x"):
            with self.assertRaises(ValueError, msg=generico):
                excecao_piloto(aprovado_por=generico)
        excecao = excecao_piloto(cliente_id="cli-1")
        with self.assertRaises(PrecoNaoPermitido):
            Cobranca("cob-outro", "cli-2", "piloto", 50_000,
                     date(2027, 1, 1), date(2027, 1, 10),
                     MetodoPagamento.PIX, excecao_aprovada=excecao)
        self.assertFalse(excecao.usada)
        cobranca = Cobranca("cob-certa", "cli-1", "piloto", 50_000,
                            date(2027, 1, 1), date(2027, 1, 10),
                            MetodoPagamento.PIX, excecao_aprovada=excecao)
        self.assertEqual(cobranca.valor_centavos, 50_000)


class TestCobrancaImutavelECriadaVencida(unittest.TestCase):
    def test_valor_e_retrato_imutaveis(self):
        cobranca = cobranca_emitida()
        for campo, valor in (
            ("valor_centavos", 1), ("cliente_id", "cli-9"),
            ("oferta_nome", "outra"), ("fonte_versao", 99),
            ("fonte_hash", "0" * 64), ("preco_origem", "excecao_aprovada"),
            ("estado", EstadoCobranca.PAGA),
            ("vencimento", date(2030, 1, 1)),
            ("nota_status", "emitida"), ("emitida_em", None),
        ):
            with self.assertRaises(AttributeError, msg=campo):
                setattr(cobranca, campo, valor)
        self.assertEqual(cobranca.valor_centavos, 100_000)
        self.assertEqual(cobranca.estado, EstadoCobranca.AGUARDANDO_PAGAMENTO)
        # Pagamentos e histórico são retratos, não listas mutáveis.
        self.assertIsInstance(cobranca.pagamentos, tuple)
        self.assertIsInstance(cobranca.historico, tuple)
        with self.assertRaises(AttributeError):
            cobranca.pagamentos.append("x")
        with self.assertRaises(AttributeError):
            del cobranca.valor_centavos

    def test_criada_vencida_emite(self):
        cobranca = Cobranca.criar_de_oferta(
            "cob-criada", "cli-1", OFERTA, date(2027, 1, 1),
            date(2027, 1, 10), config=CONFIG)
        self.assertEqual(cobranca.atualizar_por_data(date(2027, 1, 12)),
                         EstadoCobranca.VENCIDA)
        self.assertIsNone(cobranca.emitida_em)
        cobranca.emitir(date(2027, 1, 12))
        self.assertEqual(cobranca.estado, EstadoCobranca.AGUARDANDO_PAGAMENTO)
        self.assertEqual(cobranca.emitida_em, date(2027, 1, 12))
        # Régua volta a andar depois da emissão tardia.
        self.assertEqual(cobranca.atualizar_por_data(date(2027, 1, 13)),
                         EstadoCobranca.VENCIDA)
        # Já emitida não reemite.
        with self.assertRaises(TransicaoInvalida):
            cobranca.emitir(date(2027, 1, 13))
        cobranca.registrar_pagamento("tx-1", 100_000, MetodoPagamento.PIX,
                                     date(2027, 1, 14), ator=ator_teste())
        self.assertEqual(cobranca.estado, EstadoCobranca.PAGA)

    def test_criada_muito_atrasada_emite_e_emitir_apos_vencimento(self):
        cobranca = Cobranca.criar_de_oferta(
            "cob-atrasada", "cli-1", OFERTA, date(2027, 1, 1),
            date(2027, 1, 10), config=CONFIG)
        self.assertEqual(cobranca.atualizar_por_data(date(2027, 3, 1)),
                         EstadoCobranca.INADIMPLENTE)
        cobranca.emitir(date(2027, 3, 1))
        self.assertEqual(cobranca.estado, EstadoCobranca.AGUARDANDO_PAGAMENTO)
        self.assertEqual(cobranca.emitida_em, date(2027, 3, 1))
        # Emitir criada depois do vencimento, sem régua antes, também vai.
        direta = Cobranca.criar_de_oferta(
            "cob-direta", "cli-1", OFERTA, date(2027, 1, 1),
            date(2027, 1, 10), config=CONFIG)
        direta.emitir(date(2027, 1, 20))
        self.assertEqual(direta.estado, EstadoCobranca.AGUARDANDO_PAGAMENTO)
        self.assertEqual(direta.atualizar_por_data(date(2027, 1, 20)),
                         EstadoCobranca.EM_COBRANCA)


class TestSerializacao(unittest.TestCase):
    def test_placar_dict_from_dict_json(self):
        placar = PlacarUnico()
        placar.adicionar(registro(registro_id="ev-1"))
        placar.adicionar(registro(
            cliente="cli-2", canal="google_ads", realizado=120_000,
            gargalo="nenhum", decisao="escalar", dono="Luiz",
            prazo=date(2027, 1, 25)))
        dados = json.loads(json.dumps(placar.to_dict()))
        restaurado = PlacarUnico.from_dict(dados)
        self.assertEqual(restaurado.to_dict(), placar.to_dict())
        self.assertEqual(restaurado.resumo().meta_centavos, 200_000)
        self.assertEqual(restaurado.registros[0].registro_id, "ev-1")
        # Repetição idêntica na restauração não dobra.
        dados["registros"].append(dados["registros"][0])
        self.assertEqual(len(PlacarUnico.from_dict(dados).registros), 2)
        # Conteúdo diferente na mesma linha é conflito.
        dados["registros"][0] = dict(dados["registros"][0],
                                     realizado_centavos=1)
        with self.assertRaises(RegistroDuplicado):
            PlacarUnico.from_dict(dados)
        with self.assertRaises(ValueError):
            PlacarUnico.from_dict({"registros": [], "extra": 1})
        with self.assertRaises(ValueError):
            RegistroPlacar.from_dict({"cliente_id": "cli-1"})

    def test_retencao_dict_from_dict_json(self):
        maquina = MaquinaRetencao("cli-1")
        maquina.transicionar(EstadoRetencao.ATIVO, "onboarding feito",
                             "Raphael", date(2027, 1, 5))
        maquina.transicionar(EstadoRetencao.CHURN, "saiu", "Thomas",
                             date(2027, 2, 1),
                             motivo_churn=TaxonomiaChurn.PRECO)
        dados = json.loads(json.dumps(maquina.to_dict()))
        restaurada = MaquinaRetencao.from_dict(dados)
        self.assertEqual(restaurada.to_dict(), maquina.to_dict())
        self.assertEqual(restaurada.estado, EstadoRetencao.CHURN)
        self.assertEqual(restaurada.motivo_churn, TaxonomiaChurn.PRECO)
        # Histórico quebrado, estado divergente e churn sem motivo recusam.
        quebrado = json.loads(json.dumps(dados))
        quebrado["historico"][0]["para"] = "em_risco"
        with self.assertRaises(ValueError):
            MaquinaRetencao.from_dict(quebrado)
        divergente = json.loads(json.dumps(dados))
        divergente["estado"] = "ativo"
        with self.assertRaises(ValueError):
            MaquinaRetencao.from_dict(divergente)
        sem_motivo = json.loads(json.dumps(dados))
        sem_motivo["historico"][1]["motivo_churn"] = None
        with self.assertRaises(ValueError):
            MaquinaRetencao.from_dict(sem_motivo)

    def test_cobranca_dict_from_dict_json_completa(self):
        cobranca = cobranca_emitida()
        cobranca.registrar_pagamento("tx-1", 40_000, MetodoPagamento.PIX,
                                     date(2027, 1, 5), ator=ator_teste())
        dados = json.loads(json.dumps(cobranca.to_dict()))
        restaurada = Cobranca.from_dict(dados)
        self.assertEqual(restaurada.to_dict(), cobranca.to_dict())
        self.assertEqual(restaurada.valor_centavos, 100_000)
        self.assertEqual(restaurada.estado, EstadoCobranca.PARCIALMENTE_PAGA)
        self.assertEqual(restaurada.emitida_em, date(2027, 1, 1))
        self.assertEqual(restaurada.saldo_devedor_centavos, 60_000)
        self.assertEqual(restaurada.provisoes(), cobranca.provisoes())
        # Restaurada continua a máquina de estados e segue imutável.
        restaurada.registrar_pagamento("tx-2", 60_000,
                                       MetodoPagamento.BOLETO,
                                       date(2027, 1, 8), ator=ator_teste())
        self.assertEqual(restaurada.estado, EstadoCobranca.PAGA)
        with self.assertRaises(AttributeError):
            restaurada.valor_centavos = 1
        with self.assertRaises(PagamentoDuplicado):
            restaurada.registrar_pagamento("tx-1", 1, MetodoPagamento.PIX,
                                           date(2027, 1, 9), ator=ator_teste())

    def test_cobranca_from_dict_recusa_retrato_adulterado(self):
        cobranca = cobranca_emitida()
        base = json.loads(json.dumps(cobranca.to_dict()))
        for mudanca in (
            {"valor_centavos": 50_000},
            {"fonte_hash": "0" * 64},
            {"fonte_versao": 99},
            {"preco_origem": "downsell_fonte"},
            {"estado": "paga"},
            {"nota_status": "emitida"},
            {"extra": 1},
        ):
            dados = dict(base, **mudanca)
            with self.assertRaises(ValueError, msg=str(mudanca)):
                Cobranca.from_dict(dados)
        dados = json.loads(json.dumps(base))
        dados["historico"][0]["para"] = "paga"
        with self.assertRaises(ValueError):
            Cobranca.from_dict(dados)
        dados = json.loads(json.dumps(base))
        dados["fonte"]["oferta_centavos"] = 50_000
        with self.assertRaises(ValueError):
            Cobranca.from_dict(dados)

    def test_cobranca_excecao_restaurada_nao_reutiliza(self):
        excecao = excecao_piloto(cliente_id="cli-1")
        oferta = OfertaVigente("piloto", 50_000, date(2026, 12, 1),
                               excecao_aprovada=excecao)
        cobranca = Cobranca.criar_de_oferta(
            "cob-piloto", "cli-1", oferta, date(2027, 1, 1),
            date(2027, 1, 10))
        dados = json.loads(json.dumps(cobranca.to_dict()))
        restaurada = Cobranca.from_dict(dados)
        self.assertEqual(restaurada.to_dict(), dados)
        self.assertTrue(restaurada.excecao_aprovada.usada)
        # A exceção restaurada continua queimada para cobrança nova.
        with self.assertRaises(PrecoNaoPermitido):
            Cobranca("cob-nova", "cli-1", "piloto", 50_000,
                     date(2027, 1, 2), date(2027, 1, 10),
                     MetodoPagamento.PIX,
                     excecao_aprovada=restaurada.excecao_aprovada)
        # Marca de uso apagada do dict não ressuscita a exceção: o uso
        # gravado no registro restaura a marca e ela continua queimada.
        sem_marca = json.loads(json.dumps(dados))
        sem_marca["excecao_aprovada"]["usada_em_cobranca_id"] = None
        sem_marca["excecao_aprovada"]["usada_em"] = None
        restaurada_sem_marca = Cobranca.from_dict(sem_marca)
        self.assertTrue(restaurada_sem_marca.excecao_aprovada.usada)
        self.assertEqual(restaurada_sem_marca.to_dict(), dados)

    def test_oferta_dict_from_dict_e_fonte_registrada(self):
        oferta = OfertaVigente("assinatura nyroh", 100_000, date(2026, 12, 1))
        dados = json.loads(json.dumps(oferta.to_dict()))
        self.assertIsNone(dados["fonte"])
        restaurada = OfertaVigente.from_dict(dados)
        self.assertEqual(restaurada.preco_origem, "oferta_fonte")
        with fonte_v2_selada() as (fonte_v2, registro):
            oferta_v2 = OfertaVigente("assinatura v2", 120_000, date.today(),
                                      fonte=fonte_v2,
                                      registro_fonte=registro)
            dados_v2 = json.loads(json.dumps(oferta_v2.to_dict()))
            restaurada_v2 = OfertaVigente.from_dict(
                dados_v2, registro_fonte=registro)
            self.assertEqual(restaurada_v2.valor_centavos, 120_000)
            self.assertEqual(restaurada_v2.fonte_resolvida().versao, 2)
        with self.assertRaises(PrecoNaoPermitido):
            OfertaVigente.from_dict(dados_v2)

class TestFontePadraoUnicaPersistida(unittest.TestCase):
    def test_registro_padrao_e_sempre_o_mesmo_objeto(self):
        self.assertIs(fonte_padrao(), fonte_padrao())
        self.assertIs(registro_fonte_padrao(), fonte_padrao())
        self.assertIs(dinheiro_mod.fonte_padrao(), fonte_padrao())

    def test_publicar_v2_no_padrao_propaga_e_persiste(self):
        # Processo separado para a v2 publicada não poluir os demais
        # testes, que seguem na fonte oficial v1.
        raiz = Path(__file__).resolve().parents[1]
        script = """
import json
from datetime import date
from nyroh_core.dinheiro import (
    Cobranca, OfertaVigente, fonte_padrao, precos_permitidos,
    registro_fonte_padrao_para_dict, restaurar_registro_fonte_padrao,
)
from nyroh_core import nucleo
from nyroh_core.fonte_supervisor import FonteUnica

conn = nucleo.abrir_banco()
tenant = nucleo.criar_tenant(conn, "Nyroh", "nyroh")
nucleo.criar_usuario(conn, tenant, "owner@nyroh.com", "senha-forte-123", "owner")
token = nucleo.autenticar(conn, tenant, "owner@nyroh.com", "senha-forte-123")
assert precos_permitidos() == frozenset({100000, 38000})
from datetime import datetime, timedelta, timezone
fonte_padrao().publicar(FonteUnica(
    versao=2, vigente_desde=datetime.now(timezone.utc).isoformat(),
    oferta_centavos=120000, downsell_centavos=40000),
    token_sessao=token, nucleo_conn=conn, tenant_id=tenant)
# Publicou no registro padrao unico, todo uso padrao enxerga a v2.
assert precos_permitidos() == frozenset({120000, 40000})
oferta = OfertaVigente("assinatura v2", 120000, date.today())
cobranca = Cobranca.criar_de_oferta(
    "cob-v2", "cli-1", oferta, date.today(),
    date.today() + timedelta(days=9))
assert cobranca.valor_centavos == 120000
assert cobranca.fonte_versao == 2
dados = registro_fonte_padrao_para_dict()
assert [v["versao"] for v in dados["versoes"]] == [1, 2]
print(json.dumps(dados))
"""
        resultado = subprocess.run(
            [sys.executable, "-c", script],
            cwd=raiz, env={"PYTHONPATH": str(raiz / "src"),
                           "PATH": "/usr/bin:/bin",
                           "NYROH_FONTE_SEGREDO":
                           "segredo-de-teste-do-ci-nyroh-volta8-0123456789"},
            capture_output=True, text=True, timeout=60)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        dados = json.loads(resultado.stdout)
        # Processo novo, registro persistido com a v2 restaura e propaga.
        script_volta = """
import json, sys
from nyroh_core import nucleo
from nyroh_core.dinheiro import (
    precos_permitidos, restaurar_registro_fonte_padrao,
)
dados = json.load(sys.stdin)
conn = nucleo.abrir_banco()
tenant = nucleo.criar_tenant(conn, "Nyroh", "nyroh")
nucleo.criar_usuario(conn, tenant, "owner@nyroh.com", "senha-forte-123", "owner")
token = nucleo.autenticar(conn, tenant, "owner@nyroh.com", "senha-forte-123")
assert precos_permitidos() == frozenset({100000, 38000})
restaurar_registro_fonte_padrao(
    dados, token_sessao=token, nucleo_conn=conn, tenant_id=tenant)
assert precos_permitidos() == frozenset({120000, 40000})
# Restaurar de novo e idempotente, retrato velho nao rebaixa.
restaurar_registro_fonte_padrao(
    dados, token_sessao=token, nucleo_conn=conn, tenant_id=tenant)
restaurar_registro_fonte_padrao(
    {"versoes": dados["versoes"][:1]},
    token_sessao=token, nucleo_conn=conn, tenant_id=tenant)
assert precos_permitidos() == frozenset({120000, 40000})
print("ok")
"""
        volta = subprocess.run(
            [sys.executable, "-c", script_volta],
            cwd=raiz, env={"PYTHONPATH": str(raiz / "src"),
                           "PATH": "/usr/bin:/bin",
                           "NYROH_FONTE_SEGREDO":
                           "segredo-de-teste-do-ci-nyroh-volta8-0123456789"},
            input=json.dumps(dados),
            capture_output=True, text=True, timeout=60)
        self.assertEqual(volta.returncode, 0, volta.stderr)
        self.assertEqual(volta.stdout.strip(), "ok")
        # Neste processo, nada vazou: padrão segue na v1.
        self.assertEqual(precos_permitidos(), frozenset({100_000, 38_000}))

    def test_restaurar_padrao_idempotente_e_divergente_recusa(self):
        dados = registro_fonte_padrao_para_dict()
        self.assertIs(restaurar_registro_fonte_padrao(dados), fonte_padrao())
        adulterado = json.loads(json.dumps(dados))
        adulterado["versoes"][0]["oferta_centavos"] = 999_000
        with self.assertRaises(ValueError):
            restaurar_registro_fonte_padrao(adulterado)
        self.assertEqual(precos_permitidos(), frozenset({100_000, 38_000}))


class TestAprovacaoRegistradaProbes(unittest.TestCase):
    def test_aprovador_inventado_sem_registro_barra(self):
        solta = ExcecaoPrecoAprovada(
            valor_centavos=50_000, aprovado_por="Fulano Inventado",
            motivo="aprovacao inventada", data_aprovacao=date(2026, 12, 27),
            valida_ate=date(2027, 1, 31), cliente_id="cli-1")
        with self.assertRaises(PrecoNaoPermitido):
            OfertaVigente("piloto inventado", 50_000, date(2026, 12, 1),
                          excecao_aprovada=solta)
        with self.assertRaises(PrecoNaoPermitido):
            Cobranca("cob-inventada", "cli-1", "piloto", 50_000,
                     date(2027, 1, 1), date(2027, 1, 10),
                     MetodoPagamento.PIX, excecao_aprovada=solta)
        self.assertFalse(solta.usada)
        # Clone serializado com aprovacao_id inventado também barra.
        dados = json.loads(json.dumps(solta.to_dict()))
        dados["aprovacao_id"] = "inventado-123"
        clone = ExcecaoPrecoAprovada.from_dict(dados)
        with self.assertRaises(PrecoNaoPermitido):
            Cobranca("cob-clone-inventado", "cli-1", "piloto", 50_000,
                     date(2027, 1, 1), date(2027, 1, 10),
                     MetodoPagamento.PIX, excecao_aprovada=clone)

    def test_sessao_do_aprovador_registra_e_uso_unico(self):
        sessao = SessaoAprovacaoPreco(aprovador_teste())
        excecao = sessao.aprovar(
            50_000, "piloto aprovado", date(2026, 12, 27),
            date(2027, 1, 31), cliente_id="cli-1")
        self.assertTrue(excecao.aprovacao_id)
        cobranca = Cobranca(
            "cob-sessao", "cli-1", "piloto", 50_000, date(2027, 1, 1),
            date(2027, 1, 10), MetodoPagamento.PIX,
            excecao_aprovada=excecao)
        self.assertEqual(cobranca.preco_origem, "excecao_aprovada")
        with self.assertRaises(PrecoNaoPermitido):
            Cobranca("cob-sessao-2", "cli-1", "piloto", 50_000,
                     date(2027, 1, 2), date(2027, 1, 10),
                     MetodoPagamento.PIX, excecao_aprovada=excecao)

    def test_clone_serializado_e_copia_nao_reusam(self):
        excecao = excecao_piloto(cliente_id="cli-1")
        clone_dict = json.loads(json.dumps(excecao.to_dict()))
        clone = ExcecaoPrecoAprovada.from_dict(clone_dict)
        copia = copy.deepcopy(excecao)
        Cobranca("cob-original", "cli-1", "piloto", 50_000,
                 date(2027, 1, 1), date(2027, 1, 10),
                 MetodoPagamento.PIX, excecao_aprovada=excecao)
        # Clone feito antes do uso, cópia profunda e clone restaurado
        # depois do uso: nenhum reusa.
        for tentativa in (clone, copia,
                          ExcecaoPrecoAprovada.from_dict(clone_dict)):
            self.assertTrue(tentativa.usada)
            with self.assertRaises(PrecoNaoPermitido):
                Cobranca("cob-clone", "cli-1", "piloto", 50_000,
                         date(2027, 1, 2), date(2027, 1, 10),
                         MetodoPagamento.PIX, excecao_aprovada=tentativa)
        # Marca de uso apagada do dict restaurado não ressuscita.
        apagado = json.loads(json.dumps(excecao.to_dict()))
        apagado["usada_em_cobranca_id"] = None
        apagado["usada_em"] = None
        restaurado = ExcecaoPrecoAprovada.from_dict(apagado)
        self.assertTrue(restaurado.usada)
        with self.assertRaises(PrecoNaoPermitido):
            Cobranca("cob-apagada", "cli-1", "piloto", 50_000,
                     date(2027, 1, 2), date(2027, 1, 10),
                     MetodoPagamento.PIX, excecao_aprovada=restaurado)
        # Clone adulterado com o mesmo id e outro valor diverge.
        adulterado = json.loads(json.dumps(clone_dict))
        adulterado["valor_centavos"] = 40_000
        clone_adulterado = ExcecaoPrecoAprovada.from_dict(adulterado)
        with self.assertRaises(PrecoNaoPermitido):
            Cobranca("cob-adulterada", "cli-1", "piloto", 40_000,
                     date(2027, 1, 2), date(2027, 1, 10),
                     MetodoPagamento.PIX,
                     excecao_aprovada=clone_adulterado)

    def test_registro_persistido_nao_ressuscita_uso(self):
        registro = RegistroAprovacoesPreco()
        excecao = registro.registrar(
            50_000, aprovador=aprovador_teste(),
            motivo="piloto aprovado",
            data_aprovacao=date(2026, 12, 27),
            valida_ate=date(2027, 1, 31),
            cliente_id="cli-1")
        retrato_antes = json.loads(json.dumps(registro.to_dict()))
        Cobranca("cob-registro", "cli-1", "piloto", 50_000,
                 date(2027, 1, 1), date(2027, 1, 10),
                 MetodoPagamento.PIX, excecao_aprovada=excecao)
        # Restaurar retrato anterior ao consumo não ressuscita.
        restaurado = RegistroAprovacoesPreco.from_dict(
            retrato_antes, aprovador=aprovador_teste())
        queimada = restaurado.obter(excecao.aprovacao_id)
        self.assertTrue(queimada.usada)
        with self.assertRaises(PrecoNaoPermitido):
            Cobranca("cob-restaurada", "cli-1", "piloto", 50_000,
                     date(2027, 1, 2), date(2027, 1, 10),
                     MetodoPagamento.PIX, excecao_aprovada=queimada)
        # Retrato depois do consumo restaura queimada do mesmo jeito.
        depois = RegistroAprovacoesPreco.from_dict(
            json.loads(json.dumps(registro.to_dict())),
            aprovador=aprovador_teste())
        self.assertTrue(depois.obter(excecao.aprovacao_id).usada)

    def test_registro_padrao_persistido_sem_ressuscitar(self):
        excecao = excecao_piloto(cliente_id="cli-1")
        retrato_antes = json.loads(
            json.dumps(registro_aprovacoes_padrao().to_dict()))
        Cobranca("cob-padrao", "cli-1", "piloto", 50_000,
                 date(2027, 1, 1), date(2027, 1, 10),
                 MetodoPagamento.PIX, excecao_aprovada=excecao)
        restaurar_registro_aprovacoes_padrao(
            retrato_antes, aprovador=aprovador_teste())
        queimada = registro_aprovacoes_padrao().obter(excecao.aprovacao_id)
        self.assertTrue(queimada.usada)
        with self.assertRaises(PrecoNaoPermitido):
            Cobranca("cob-padrao-2", "cli-1", "piloto", 50_000,
                     date(2027, 1, 2), date(2027, 1, 10),
                     MetodoPagamento.PIX, excecao_aprovada=queimada)

    def test_cobranca_restaurada_queima_clone_da_excecao(self):
        excecao = excecao_piloto(cliente_id="cli-1")
        clone_dict = json.loads(json.dumps(excecao.to_dict()))
        cobranca = Cobranca(
            "cob-volta", "cli-1", "piloto", 50_000, date(2027, 1, 1),
            date(2027, 1, 10), MetodoPagamento.PIX,
            excecao_aprovada=excecao)
        restaurada = Cobranca.from_dict(
            json.loads(json.dumps(cobranca.to_dict())))
        self.assertTrue(restaurada.excecao_aprovada.usada)
        clone = ExcecaoPrecoAprovada.from_dict(clone_dict)
        with self.assertRaises(PrecoNaoPermitido):
            Cobranca("cob-volta-2", "cli-1", "piloto", 50_000,
                     date(2027, 1, 2), date(2027, 1, 10),
                     MetodoPagamento.PIX, excecao_aprovada=clone)


if __name__ == "__main__":
    unittest.main()
