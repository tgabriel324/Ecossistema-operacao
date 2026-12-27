import contextlib
import json
import os
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from nyroh_core.entrega import (  # noqa: E402
    ColetaUnicaProvas, ContratoCampanha, DecisaoTrafego, EventoCRM,
    MetricaSocial, MetricasCampanha, PainelPromptsGEO,
    PRONTIDAO_MINIMA_ONBOARDING_PCT, ProvaColetada, RodadaGEO,
    TicketSuporte, TimelineUnica, atribuir_lead, avaliar_qualidade_suporte,
    classificar_whatsapp, definir_prioridade, divergencias_sla_fonte,
    fila_suporte, gerar_pautas, prazo_inicio_onboarding,
    status_sla_inicio_onboarding, tempo_resposta_maximo_min,
    gerar_rascunho_whatsapp, motor_decisao_trafego, normalizar_motor_geo,
    pode_enviar_texto_livre,
    proxima_acao_onboarding, status_janela_24h, tabela_sla_suporte_horas,
    tabela_sla_suporte_minutos, validar_canonical, validar_contrato_campanha,
    validar_nap, validar_onboarding, validar_prova, validar_robots,
    validar_schema,
)
from nyroh_core import nucleo  # noqa: E402
from nyroh_core.fonte_supervisor import (  # noqa: E402
    FonteRegistry, FonteUnica, fonte_padrao, reiniciar_fonte_padrao,
)

AGORA = datetime(2026, 12, 27, 12, 0, tzinfo=timezone.utc)

ONBOARDING_OK = {
    "empresa": "Designers Peliculas", "responsavel": "Elmar",
    "whatsapp": "61 99999-0000", "email": "contato@exemplo.com.br",
    "nicho": "pelicula", "servicos": ["pelicula residencial"],
    "regioes": ["Brasilia"], "oferta": "orcamento com medida",
    "ticket_medio_centavos": 150_000, "logo_recebida": True,
    "fotos_reais_recebidas": True,
    "acessos": {"instagram": True, "google": True, "meta": True},
    "horario_atendimento": "seg a sab 8h as 18h",
    "endereco": "Sobradinho, Brasilia",
    "cnpj_ou_cpf": "11.222.333/0001-81",
    "forma_pagamento": "pix e cartao",
    "oferta_centavos": 100_000,
    "contratado_em": "2026-12-26T12:00:00+00:00",
    "inicio_onboarding_em": "2026-12-26T18:00:00+00:00",
}

# So os bloqueantes reais, sem nenhum item nao bloqueante.
ONBOARDING_SO_BLOQUEANTES = {
    "empresa": "Loja A", "responsavel": "Ana", "whatsapp": "31 99999-0000",
    "nicho": "refrigeracao", "servicos": ["manutencao"], "regioes": ["BH"],
    "oferta": "visita tecnica", "logo_recebida": True,
    "fotos_reais_recebidas": True,
    "acessos": {"instagram": True, "google": True, "meta": True},
    "oferta_centavos": 100_000,
    "contratado_em": "2026-12-26T12:00:00+00:00",
    "inicio_onboarding_em": "2026-12-26T18:00:00+00:00",
}

FONTE_VIVA = FonteUnica(
    versao=2, vigente_desde="2026-12-27T00:00:00-03:00",
    oferta_centavos=120_000, downsell_centavos=50_000,
    sla_minutos={"primeira_resposta_suporte": 30,
                 "lead_quente_para_closer": 3,
                 "onboarding_inicio": 720, "checkpoint_missao": 5},
    sla_suporte_minutos={
        "critica": {"primeira_resposta": 30, "resolucao": 240},
        "alta": {"primeira_resposta": 120, "resolucao": 720},
        "normal": {"primeira_resposta": 240, "resolucao": 2160},
        "baixa": {"primeira_resposta": 720, "resolucao": 3600}})

# Fonte diferente da oficial so manda selada no registro canonico,
# igual ao dinheiro, volta 6. FONTE_VIVA solta ou em registro local
# fabricado e fonte falsa e tem que barrar. REGISTRO_VIVO e o
# proprio registro canonico padrao, onde a v2 entra publicada com
# sessao owner da fixture e sai com reinicio governado.
REGISTRO_VIVO = fonte_padrao()
_FIXTURE = {}


def _iniciar_fixture_canonica():
    """Banco canonico temporario, caminho em NYROH_NUCLEO_CAMINHO."""
    if _FIXTURE:
        return _FIXTURE
    pasta = tempfile.TemporaryDirectory(prefix="nyroh-entrega-")
    caminho = os.path.join(pasta.name, "nucleo.db")
    env_anterior = os.environ.get("NYROH_NUCLEO_CAMINHO")
    os.environ["NYROH_NUCLEO_CAMINHO"] = caminho
    conn = nucleo.abrir_banco(caminho)
    tenant = nucleo.criar_tenant(conn, "Nyroh", "nyroh")
    nucleo.criar_usuario(
        conn, tenant, "owner@nyroh.com.br", "senha-forte-123", "owner")
    token_owner = nucleo.autenticar(
        conn, tenant, "owner@nyroh.com.br", "senha-forte-123")
    _FIXTURE.update(pasta=pasta, caminho=caminho, conn=conn,
                    tenant=tenant, token_owner=token_owner,
                    env_anterior=env_anterior)
    return _FIXTURE


def _encerrar_fixture_canonica():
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


def setUpModule():
    _iniciar_fixture_canonica()


def tearDownModule():
    _encerrar_fixture_canonica()


@contextlib.contextmanager
def fonte_viva_publicada():
    """Publica FONTE_VIVA selada no canonico e reinicia no fim."""
    fixture = _iniciar_fixture_canonica()
    REGISTRO_VIVO.publicar(
        FONTE_VIVA, token_sessao=fixture["token_owner"],
        nucleo_conn=fixture["conn"], tenant_id=fixture["tenant"])
    try:
        yield REGISTRO_VIVO
    finally:
        reiniciar_fonte_padrao(
            token_sessao=fixture["token_owner"],
            nucleo_conn=fixture["conn"], tenant_id=fixture["tenant"])


# AGORA e domingo, suporte seg a sab 8h as 18h na fonte: o relogio
# comercial do SLA so comeca a contar na abertura de segunda.
SEGUNDA_8H = datetime(2026, 12, 28, 8, 0, tzinfo=timezone.utc)


class TestItem4Onboarding(unittest.TestCase):
    def test_completo_aprova_100(self):
        r = validar_onboarding(ONBOARDING_OK)
        self.assertTrue(r.ok, r.erros)
        self.assertEqual(r.prontidao_pct, 100.0)
        self.assertEqual(r.bloqueantes, [])
        self.assertIn("completo", proxima_acao_onboarding(ONBOARDING_OK))

    def test_bloqueante_ausente_reprova_e_nomeia(self):
        dados = dict(ONBOARDING_OK, whatsapp="", servicos=[])
        r = validar_onboarding(dados)
        self.assertFalse(r.ok)
        self.assertTrue(any("WhatsApp" in e for e in r.erros))
        self.assertIn("WhatsApp comercial", r.bloqueantes)
        self.assertLess(r.prontidao_pct, 100)

    def test_so_bloqueantes_nao_atinge_prontidao_minima(self):
        r = validar_onboarding(ONBOARDING_SO_BLOQUEANTES)
        self.assertEqual(r.bloqueantes, [])
        self.assertLess(r.prontidao_pct, PRONTIDAO_MINIMA_ONBOARDING_PCT)
        self.assertFalse(r.ok)
        self.assertTrue(any("prontidao" in e and "minima" in e for e in r.erros))
        self.assertIn("prontidao minima",
                      proxima_acao_onboarding(ONBOARDING_SO_BLOQUEANTES))

    def test_bloqueantes_mais_minimo_aprova_com_pendencia_nomeada(self):
        dados = dict(ONBOARDING_SO_BLOQUEANTES,
                     email="contato@exemplo.com.br",
                     horario_atendimento="seg a sab 8h as 18h")
        r = validar_onboarding(dados)
        self.assertGreaterEqual(r.prontidao_pct, PRONTIDAO_MINIMA_ONBOARDING_PCT)
        self.assertTrue(r.ok, r.erros)
        self.assertIn("ticket medio confirmado", r.pendencias)

    def test_logo_fotos_e_acesso_sao_bloqueantes_reais(self):
        for alteracao in ({"logo_recebida": False},
                          {"fotos_reais_recebidas": False},
                          {"acessos": {"instagram": True, "google": True,
                                       "meta": False}}):
            r = validar_onboarding(dict(ONBOARDING_OK, **alteracao))
            self.assertFalse(r.ok, alteracao)
            self.assertTrue(r.bloqueantes, alteracao)

    def test_telefone_e_nicho_invalidos_nao_contam_prontidao(self):
        r = validar_onboarding(dict(ONBOARDING_OK, whatsapp="123", nicho="padaria"))
        self.assertFalse(r.ok)
        self.assertEqual(len(r.bloqueantes), 2)
        self.assertLess(r.prontidao_pct, 100)

    def test_espaco_em_branco_nao_e_dado(self):
        r = validar_onboarding(dict(ONBOARDING_OK, empresa="   ",
                                    servicos=["  "], regioes=[]))
        self.assertFalse(r.ok)
        self.assertEqual(len(r.bloqueantes), 3)

    def test_sem_ticket_nao_inventa_preco(self):
        r = validar_onboarding(dict(ONBOARDING_OK, ticket_medio_centavos=None))
        self.assertTrue(r.ok)
        self.assertIn("ticket medio confirmado", r.pendencias)

    def test_ticket_float_reprova_e_legado_em_reais_converte(self):
        r = validar_onboarding(dict(ONBOARDING_OK, ticket_medio_centavos=1500.0))
        self.assertFalse(r.ok)
        self.assertTrue(any("centavos inteiros" in e for e in r.erros))
        legado = dict(ONBOARDING_OK)
        del legado["ticket_medio_centavos"]
        legado["ticket_medio"] = 1500
        self.assertTrue(validar_onboarding(legado).ok)

    def test_documento_com_digito_verificador(self):
        self.assertTrue(validar_onboarding(ONBOARDING_OK).ok)
        r = validar_onboarding(dict(ONBOARDING_OK,
                                    cnpj_ou_cpf="11.222.333/0001-82"))
        self.assertFalse(r.ok)
        self.assertTrue(any("cnpj ou cpf invalido" in e for e in r.erros))


    def test_oferta_amarrada_a_fonte_passada_viva(self):
        with fonte_viva_publicada():
            # oferta da fonte padrao v1 nao vale na v2 selada de 120 mil
            r = validar_onboarding(ONBOARDING_OK, fonte=REGISTRO_VIVO)
            self.assertFalse(r.ok)
            self.assertTrue(any("diverge da fonte" in e for e in r.erros),
                            r.erros)
            self.assertIn("oferta contratada amarrada a fonte",
                          r.bloqueantes)
            # oferta e downsell da fonte selada aprovam
            for valor in (120_000, 50_000):
                dados = dict(ONBOARDING_OK, oferta_centavos=valor)
                self.assertTrue(
                    validar_onboarding(dados, fonte=REGISTRO_VIVO).ok)
        # sem oferta em centavos ou com float nao amarra
        for valor in (None, 1000.0, 0):
            r = validar_onboarding(dict(ONBOARDING_OK, oferta_centavos=valor))
            self.assertFalse(r.ok, valor)

    def test_sla_inicio_lido_da_fonte(self):
        with fonte_viva_publicada():
            # fonte viva pede inicio em 720 minutos, inicio em 6h cabe
            dados = dict(ONBOARDING_OK, oferta_centavos=120_000)
            self.assertTrue(validar_onboarding(dados, fonte=REGISTRO_VIVO).ok)
            self.assertEqual(
                prazo_inicio_onboarding(dados["contratado_em"], REGISTRO_VIVO),
                datetime(2026, 12, 27, 0, 0, tzinfo=timezone.utc))
            status = status_sla_inicio_onboarding(dados, REGISTRO_VIVO, AGORA)
            self.assertEqual(status["sla_minutos"], 720)
            self.assertFalse(status["violado"])
            tarde = dict(dados, inicio_onboarding_em="2026-12-27T06:00:00+00:00")
            r = validar_onboarding(tarde, fonte=REGISTRO_VIVO)
            self.assertFalse(r.ok)
            self.assertTrue(any("fora do SLA de 720 minutos" in e
                                for e in r.erros))
            sem_inicio = dict(dados, inicio_onboarding_em=None)
            vencido = validar_onboarding(sem_inicio, fonte=REGISTRO_VIVO,
                                         agora=AGORA)
            self.assertFalse(vencido.ok)
            self.assertTrue(any("SLA" in e and "vencido" in e
                                for e in vencido.erros))
            dentro = validar_onboarding(
                sem_inicio, fonte=REGISTRO_VIVO,
                agora=datetime(2026, 12, 26, 20, 0, tzinfo=timezone.utc))
            self.assertTrue(dentro.ok, dentro.erros)
            self.assertTrue(any("inicio do onboarding ate" in p
                                for p in dentro.pendencias))
        # sem contratacao nao ha SLA, bloqueante nomeado
        r = validar_onboarding(dict(ONBOARDING_OK, contratado_em=None))
        self.assertFalse(r.ok)
        self.assertTrue(any("contratacao" in b for b in r.bloqueantes))

    def test_onboarding_serializa_e_volta(self):
        from nyroh_core.entrega import OnboardingComercial
        ob = OnboardingComercial.de_dict(ONBOARDING_OK)
        bruto = json.dumps(ob.como_dict())
        volta = OnboardingComercial.from_dict(json.loads(bruto))
        self.assertEqual(volta.como_dict(), ob.como_dict())
        self.assertTrue(validar_onboarding(volta).ok)


class TestItem5Social(unittest.TestCase):
    def test_pautas_dois_nichos(self):
        for nicho in ("pelicula", "refrigeracao"):
            pautas = gerar_pautas(nicho, semanas=4, por_semana=3)
            self.assertEqual(len(pautas), 12)
            self.assertTrue(all(p.prova_necessaria for p in pautas))
            self.assertTrue(all("WhatsApp" in p.cta for p in pautas))

    def test_nicho_invalido(self):
        with self.assertRaises(ValueError):
            gerar_pautas("padaria")

    def test_metrica_de_dinheiro(self):
        m = MetricaSocial(alcance=1000, cliques_whatsapp=20,
                          conversas_iniciadas=10, orcamentos=6,
                          fechamentos=2, receita_centavos=300_000,
                          custo_centavos=50_000)
        self.assertEqual(m.taxa_conversa_pct(), 1.0)
        self.assertEqual(m.taxa_fechamento_pct(), 20.0)
        self.assertEqual(m.custo_por_conversa_centavos(), 5_000)
        self.assertEqual(m.custo_por_fechamento_centavos(), 25_000)
        self.assertEqual(m.receita_por_conversa_centavos(), 30_000)
        self.assertEqual(m.resultado_centavos(), 250_000)
        self.assertEqual(m.retorno_sobre_custo_pct(), 600.0)
        self.assertEqual(m.roi_pct(), 500.0)
        self.assertIn("gerou dinheiro", m.avaliar())
        self.assertTrue(m.validar_funil().ok)

    def test_conversa_sem_fechamento_nao_vira_dinheiro(self):
        m = MetricaSocial(alcance=1000, conversas_iniciadas=10)
        self.assertIn("sem fechamento registrado", m.avaliar())
        self.assertIn("nao concluir", MetricaSocial().avaliar())

    def test_funil_inconsistente_e_float_reprovam(self):
        m = MetricaSocial(conversas_iniciadas=2, orcamentos=1, fechamentos=3)
        self.assertFalse(m.validar_funil().ok)
        self.assertIn("inconsistente", m.avaliar())
        with self.assertRaises(ValueError):
            MetricaSocial(receita_centavos=10.5)
        with self.assertRaises(ValueError):
            MetricaSocial(alcance=-1)

    def test_prova_sem_autorizacao_ou_cliente_nao_publica(self):
        r = validar_prova(ProvaColetada("antes_depois", autorizada=False,
                                        arquivo_ou_link="a.jpg", cliente_id="c1"))
        self.assertFalse(r.ok)
        sem_cliente = validar_prova(ProvaColetada("depoimento", True, "link",
                                                  "pelicula"))
        self.assertFalse(sem_cliente.ok)
        r2 = validar_prova(ProvaColetada("depoimento", True, "link", "pelicula",
                                         cliente_id="c1"))
        self.assertTrue(r2.ok, r2.erros)

    def test_coleta_unica_dedup_por_cliente(self):
        coleta = ColetaUnicaProvas()
        prova = ProvaColetada("antes_depois", True,
                              "https://exemplo.com/foto.jpg?utm_source=ig",
                              "pelicula", cliente_id="c1", hash_conteudo="ABC")
        self.assertTrue(coleta.registrar(prova))
        # mesmo cliente, mesmo arquivo sem utm: duplicada
        self.assertFalse(coleta.registrar(ProvaColetada(
            "antes_depois", True, "https://exemplo.com/foto.jpg",
            "pelicula", cliente_id="c1")))
        # mesmo cliente, outro link, mesmo hash: duplicada
        self.assertFalse(coleta.registrar(ProvaColetada(
            "antes_depois", True, "https://exemplo.com/outra.jpg",
            "pelicula", cliente_id="c1", hash_conteudo="abc")))
        # outro cliente, mesmo arquivo: prova de outro dono, entra
        self.assertTrue(coleta.registrar(ProvaColetada(
            "antes_depois", True, "https://exemplo.com/foto.jpg",
            "pelicula", cliente_id="c2")))
        self.assertEqual(coleta.resumo("c1")["total"], 1)
        self.assertEqual(coleta.resumo()["total"], 2)
        lote = coleta.registrar_lote([
            ProvaColetada("bastidor", True, "b.jpg", cliente_id="c1"),
            ProvaColetada("bastidor", True, "b.jpg", cliente_id="c1")])
        self.assertEqual(lote, {"aceitas": 1, "duplicadas": 1})
        with self.assertRaises(ValueError):
            coleta.registrar(ProvaColetada("bastidor", False, "x.jpg",
                                           cliente_id="c1"))

    def test_provas_serializam_e_voltam_sem_duplicar(self):
        coleta = ColetaUnicaProvas()
        coleta.registrar(ProvaColetada(
            "antes_depois", True, "https://exemplo.com/foto.jpg",
            "pelicula", "2026-12-27", cliente_id="c1", hash_conteudo="abc"))
        coleta.registrar(ProvaColetada(
            "depoimento", True, "https://exemplo.com/depoimento",
            "pelicula", cliente_id="c2"))
        bruto = json.dumps(coleta.como_dict())
        dados = json.loads(bruto)
        dados["provas"].append(dict(dados["provas"][0]))  # duplicada no retorno
        volta = ColetaUnicaProvas.from_dict(dados)
        self.assertEqual(volta.resumo()["total"], 2)
        self.assertEqual(volta.como_dict(), coleta.to_dict())
        prova = ProvaColetada.from_dict(dados["provas"][0])
        self.assertEqual(prova.to_dict(), dados["provas"][0])


class TestItem6SeoGeo(unittest.TestCase):
    def test_nap_consistente_e_divergente(self):
        ok = validar_nap({
            "site": {"nome": "Loja A", "endereco": "Rua 1, BH", "telefone": "31 99999-0000"},
            "google": {"nome": "Loja A", "endereco": "Rua 1, BH", "telefone": "+55 31 99999-0000"}})
        self.assertTrue(ok.ok, ok.erros)
        ruim = validar_nap({
            "site": {"nome": "Loja A", "endereco": "Rua 1", "telefone": "31 99999-0000"},
            "google": {"nome": "Loja B", "endereco": "Rua 2", "telefone": "31 98888-0000"}})
        self.assertFalse(ruim.ok)
        self.assertEqual(len(ruim.erros), 3)

    def test_schema_sem_nota_e_com_nota_com_fonte(self):
        bom = {"@type": "LocalBusiness", "name": "Loja A", "telephone": "31 99999-0000",
               "address": "Rua 1", "url": "https://exemplo.com.br", "areaServed": "BH"}
        self.assertTrue(validar_schema(bom).ok)
        com_nota = dict(bom, aggregateRating={
            "ratingValue": 4.9, "reviewCount": 57,
            "fonte": "https://www.google.com/maps/place/loja-a"})
        self.assertTrue(validar_schema(com_nota).ok, validar_schema(com_nota).erros)
        contagem_texto = dict(bom, aggregateRating={
            "ratingValue": "4,9", "reviewCount": "57", "fonte": "google"})
        self.assertTrue(validar_schema(contagem_texto).ok)
        self.assertFalse(validar_schema({}).ok)

    def test_nota_exige_fonte_e_review_count_valido(self):
        bom = {"@type": "LocalBusiness", "name": "Loja A", "telephone": "31 99999-0000",
               "address": "Rua 1", "url": "https://exemplo.com.br"}
        casos = [
            {"ratingValue": 5},  # sem reviewCount e sem fonte
            {"ratingValue": 5, "reviewCount": 57},  # sem fonte
            {"ratingValue": 5, "fonte": "google"},  # sem reviewCount
            {"ratingValue": 5, "reviewCount": 0, "fonte": "google"},
            {"ratingValue": 5, "reviewCount": -2, "fonte": "google"},
            {"ratingValue": 5, "reviewCount": "abc", "fonte": "google"},
            {"ratingValue": 5, "reviewCount": 2.5, "fonte": "google"},
            {"ratingValue": 5, "reviewCount": True, "fonte": "google"},
            {"ratingValue": 6, "reviewCount": 57, "fonte": "google"},
            {"ratingValue": 5, "reviewCount": 57, "fonte": "http://google.com/x"},
        ]
        for nota in casos:
            r = validar_schema(dict(bom, aggregateRating=nota))
            self.assertFalse(r.ok, nota)

    def test_robots_e_canonical(self):
        self.assertTrue(validar_robots("User-agent: *\nSitemap: https://e.com/sitemap.xml",
                                       "https://e.com/sitemap.xml").ok)
        self.assertFalse(validar_robots("User-agent: *\nDisallow: /").ok)
        html = '<link rel="canonical" href="https://e.com/pagina">'
        self.assertTrue(validar_canonical(html, "https://e.com/pagina").ok)
        self.assertFalse(validar_canonical(html, "https://e.com/outra").ok)

    def test_painel_prompts_rodadas(self):
        painel = PainelPromptsGEO()
        painel.registrar(RodadaGEO("pelicula em BH", "Chat GPT", True, 2,
                                   ["Concorrente X"], cliente_id="c1"))
        painel.registrar(RodadaGEO("pelicula em BH", "gemini", False, None,
                                   ["Concorrente X"], cliente_id="c1"))
        resumo = painel.resumo()
        self.assertEqual(resumo["taxa_citacao_pct"], 50.0)
        self.assertEqual(resumo["por_motor"]["chatgpt"]["citados"], 1)
        self.assertEqual(resumo["concorrentes_mais_citados"][0], ("Concorrente X", 2))
        with self.assertRaises(ValueError):
            painel.registrar(RodadaGEO("", "chatgpt", True, cliente_id="c1"))

    def test_geo_dedup_rodada_mesmo_dia_e_serializacao(self):
        painel = PainelPromptsGEO()
        primeira = painel.registrar(RodadaGEO(
            "pelicula em BH", "chatgpt", True, 2, ["Concorrente X"],
            "2026-12-26", cliente_id="c1"), agora=AGORA)
        self.assertEqual(primeira.motor, "chatgpt")
        # mesmo cliente, prompt, motor e dia, grafia diferente e
        # conteudo identico: mesma rodada, dedup sem inflar
        repetida = painel.registrar(RodadaGEO(
            " Película  em BH ", "Chat GPT", True, 2, ["concorrente x"],
            "2026-12-26", cliente_id="c1"), agora=AGORA)
        self.assertIs(repetida, primeira)
        self.assertEqual(painel.resumo()["total_rodadas"], 1)
        self.assertEqual(painel.resumo()["taxa_citacao_pct"], 100.0)
        # dia diferente e rodada nova, outro cliente tambem
        painel.registrar(RodadaGEO("pelicula em BH", "chatgpt", False,
                                   None, [], "2026-12-27", cliente_id="c1"),
                         agora=AGORA)
        painel.registrar(RodadaGEO("pelicula em BH", "chatgpt", True, 1,
                                   [], "2026-12-26", cliente_id="c2"),
                         agora=AGORA)
        self.assertEqual(painel.resumo()["total_rodadas"], 3)
        lote = painel.registrar_lote([
            RodadaGEO("pelicula em BH", "Gemini AI", True, 1, [],
                      "2026-12-26", cliente_id="c1"),
            RodadaGEO("pelicula em BH", "gemini", True, 1, [],
                      "2026-12-26", cliente_id="c1")], agora=AGORA)
        self.assertEqual(lote, {"aceitas": 1, "duplicadas": 1})
        # sem data, conteudo identico normalizado duplica, diferente nao
        sem_data = PainelPromptsGEO()
        # concorrente nomeado de verdade, placeholder nao e medicao
        sem_data.registrar(RodadaGEO("a", "gemini", True, 1,
                                     ["Concorrente Xis"], cliente_id="c1"))
        sem_data.registrar(RodadaGEO("A", "Gemini", True, 1,
                                     ["concorrente xis"], cliente_id="c1"))
        sem_data.registrar(RodadaGEO("a", "gemini", False, None,
                                     ["Concorrente Xis"], cliente_id="c1"))
        self.assertEqual(sem_data.resumo()["total_rodadas"], 2)
        # serializa, volta pelo JSON e nao duplica no retorno
        bruto = json.dumps(painel.como_dict())
        dados = json.loads(bruto)
        dados["rodadas"].append(dict(dados["rodadas"][0]))
        volta = PainelPromptsGEO.from_dict(dados, agora=AGORA)
        self.assertEqual(volta.resumo(), painel.resumo())
        self.assertEqual(volta.to_dict(), painel.como_dict())
        rodada = RodadaGEO.from_dict(dados["rodadas"][0], agora=AGORA)
        self.assertEqual(rodada.to_dict(), dados["rodadas"][0])


def contrato_ok(**alteracoes):
    base = dict(canal="meta", objetivo="conversas_whatsapp",
                verba_diaria_centavos=5_000, publico="raio curto",
                regiao="BH", criativos=["video 1"], destino="whatsapp",
                utm="utm_source=meta", cpl_maximo_centavos=4_000,
                quem_responde="cliente", tempo_resposta_min=5)
    base.update(alteracoes)
    return ContratoCampanha(**base)


class TestItem7Trafego(unittest.TestCase):
    def test_contrato_meta_google_centavos(self):
        self.assertTrue(validar_contrato_campanha(contrato_ok()).ok)
        self.assertTrue(validar_contrato_campanha(
            contrato_ok(canal="google", objetivo="ligacoes")).ok)
        self.assertFalse(validar_contrato_campanha(ContratoCampanha(canal="tiktok")).ok)

    def test_float_de_dinheiro_reprova(self):
        for alteracao in ({"verba_diaria_centavos": 50.0},
                          {"verba_diaria_centavos": 50.5},
                          {"cpl_maximo_centavos": 40.0},
                          {"verba_diaria_centavos": True},
                          {"verba_diaria_centavos": 0}):
            r = validar_contrato_campanha(contrato_ok(**alteracao))
            self.assertFalse(r.ok, alteracao)
            self.assertTrue(any("centavos inteiros" in e for e in r.erros), alteracao)

    def test_resposta_acima_de_5_min_e_erro_nao_aviso(self):
        for tempo in (6, 30, None, -1, 2.5):
            r = validar_contrato_campanha(contrato_ok(tempo_resposta_min=tempo))
            self.assertFalse(r.ok, tempo)
            self.assertTrue(any("5 minutos" in e for e in r.erros), tempo)
        self.assertTrue(validar_contrato_campanha(
            contrato_ok(tempo_resposta_min=0)).ok)

    def test_teto_resposta_le_lead_quente_da_fonte_viva(self):
        # padrao canonico v1 tem lead quente de 5 minutos
        self.assertEqual(tempo_resposta_maximo_min(), 5)
        with fonte_viva_publicada():
            # fonte viva selada tem lead quente de 3, tempo 5 reprova
            self.assertEqual(tempo_resposta_maximo_min(REGISTRO_VIVO), 3)
            r = validar_contrato_campanha(contrato_ok(tempo_resposta_min=5),
                                          fonte=REGISTRO_VIVO)
            self.assertFalse(r.ok)
            self.assertTrue(any("ate 3 minutos" in e for e in r.erros),
                            r.erros)
            self.assertTrue(validar_contrato_campanha(
                contrato_ok(tempo_resposta_min=3), fonte=REGISTRO_VIVO).ok)
            self.assertEqual(
                tempo_resposta_maximo_min(FONTE_VIVA,
                                          registro_fonte=REGISTRO_VIVO), 3)
        # dict com lead quente generoso e fonte falsa, barra igual dinheiro
        fonte_mapa = {"sla_minutos": {"lead_quente_para_closer": 999}}
        r = validar_contrato_campanha(
            contrato_ok(tempo_resposta_min=99), fonte=fonte_mapa)
        self.assertFalse(r.ok)
        self.assertTrue(any("fonte falsa" in e for e in r.erros), r.erros)
        with self.assertRaises(ValueError):
            tempo_resposta_maximo_min(fonte_mapa)
        with self.assertRaises(ValueError):
            tempo_resposta_maximo_min({"sla_minutos": {}})

    def test_motor_matar_manter_escalar_aguardar_em_centavos(self):
        matar = motor_decisao_trafego(
            MetricasCampanha(gasto_centavos=4_000, qualificados=0), 4_000)
        self.assertEqual(matar.acao, DecisaoTrafego.MATAR)
        manter = motor_decisao_trafego(
            MetricasCampanha(gasto_centavos=8_000, qualificados=2), 4_000)
        self.assertEqual(manter.acao, DecisaoTrafego.MANTER)
        self.assertEqual(manter.cpl_centavos, 4_000)
        escalar = motor_decisao_trafego(
            MetricasCampanha(gasto_centavos=5_000, qualificados=2,
                             fechamentos=1, receita_centavos=150_000), 4_000)
        self.assertEqual(escalar.acao, DecisaoTrafego.ESCALAR)
        self.assertEqual(escalar.ajuste_verba_pct, 20.0)
        aguardar = motor_decisao_trafego(
            MetricasCampanha(gasto_centavos=1_000), 4_000)
        self.assertEqual(aguardar.acao, DecisaoTrafego.AGUARDAR_DADO)
        caro = motor_decisao_trafego(
            MetricasCampanha(gasto_centavos=9_000, qualificados=2), 4_000)
        self.assertEqual(caro.acao, DecisaoTrafego.MATAR)

    def test_motor_rejeita_float_e_inconsistencia(self):
        with self.assertRaises(ValueError):
            motor_decisao_trafego(MetricasCampanha(gasto_centavos=40.0), 4_000)
        with self.assertRaises(ValueError):
            motor_decisao_trafego(MetricasCampanha(gasto_centavos=4_000), 40.0)
        with self.assertRaises(ValueError):
            motor_decisao_trafego(
                MetricasCampanha(gasto_centavos=4_000, qualificados=1,
                                 fechamentos=2), 4_000)

    def test_atribuicao(self):
        toques = [{"canal": "google", "campanha": "busca"},
                  {"canal": "meta", "campanha": "remarketing", "utm": "utm_source=meta"}]
        self.assertEqual(atribuir_lead(toques, "ultimo")["canal"], "meta")
        self.assertEqual(atribuir_lead(toques, "primeiro")["canal"], "google")
        self.assertEqual(atribuir_lead([])["canal"], "desconhecido")
        with self.assertRaises(ValueError):
            atribuir_lead([], "meio")


class TestItem8Crm(unittest.TestCase):
    def test_timeline_unica_dedup_e_resumo(self):
        tl = TimelineUnica()
        e1 = EventoCRM("c1", "lead_criado", "lead entrou", AGORA, chave_idempotencia="k1")
        self.assertTrue(tl.adicionar(e1))
        self.assertFalse(tl.adicionar(e1))  # duplicado nao entra de novo
        tl.adicionar(EventoCRM("c1", "fechamento", "fechou", AGORA + timedelta(days=2)))
        tl.adicionar(EventoCRM("c2", "nota", "outro cliente", AGORA))
        resumo = tl.resumo("c1")
        self.assertEqual(resumo["total_eventos"], 2)
        self.assertTrue(resumo["tem_fechamento"])
        self.assertEqual([e.tipo for e in tl.do_cliente("c1")], ["lead_criado", "fechamento"])

    def test_dedup_e_por_cliente_nao_global(self):
        tl = TimelineUnica()
        self.assertTrue(tl.adicionar(EventoCRM(
            "c1", "mensagem_recebida", "oi", AGORA, chave_idempotencia="k1")))
        # mesma chave, outro cliente: evento legitimo de outro dono
        self.assertTrue(tl.adicionar(EventoCRM(
            "c2", "mensagem_recebida", "oi", AGORA, chave_idempotencia="k1")))
        # mesmo cliente e mesma chave: duplicado
        self.assertFalse(tl.adicionar(EventoCRM(
            "c1", "mensagem_recebida", "oi de novo", AGORA,
            chave_idempotencia="k1")))
        self.assertEqual(tl.resumo("c1")["total_eventos"], 1)
        self.assertEqual(tl.resumo("c2")["total_eventos"], 1)

    def test_dedup_por_conteudo_sem_chave(self):
        tl = TimelineUnica()
        self.assertTrue(tl.adicionar(EventoCRM("c1", "nota", "Ligou  hoje", AGORA)))
        self.assertFalse(tl.adicionar(EventoCRM("c1", "nota", "ligou hoje", AGORA)))
        self.assertTrue(tl.adicionar(EventoCRM("c2", "nota", "ligou hoje", AGORA)))
        self.assertTrue(tl.adicionar(EventoCRM(
            "c1", "nota", "ligou hoje", AGORA + timedelta(hours=1))))

    def test_momento_sem_fuso_nao_quebra_ordenacao(self):
        tl = TimelineUnica()
        tl.adicionar(EventoCRM("c1", "nota", "com fuso", AGORA))
        tl.adicionar(EventoCRM("c1", "nota", "sem fuso",
                               datetime(2026, 12, 27, 11, 0)))
        self.assertEqual([e.descricao for e in tl.do_cliente("c1")],
                         ["sem fuso", "com fuso"])

    def test_tipo_invalido(self):
        with self.assertRaises(ValueError):
            TimelineUnica().adicionar(EventoCRM("c1", "inventado", "x", AGORA))

    def test_timeline_serializa_e_volta_sem_duplicar(self):
        tl = TimelineUnica()
        tl.adicionar(EventoCRM("c1", "lead_criado", "lead entrou", AGORA,
                               canal="meta", ator="sistema",
                               chave_idempotencia="k1"))
        tl.adicionar(EventoCRM("c1", "fechamento", "fechou",
                               AGORA + timedelta(days=2)))
        tl.adicionar(EventoCRM("c2", "nota", "outro cliente", AGORA,
                               chave_idempotencia="k1"))
        bruto = json.dumps(tl.como_dict())
        dados = json.loads(bruto)
        dados["eventos"].append(dict(dados["eventos"][0]))  # duplicado no retorno
        volta = TimelineUnica.from_dict(dados)
        self.assertEqual(volta.resumo("c1"), tl.resumo("c1"))
        self.assertEqual(volta.resumo("c2")["total_eventos"], 1)
        self.assertEqual(volta.to_dict(), tl.como_dict())
        evento = EventoCRM.from_dict(dados["eventos"][0])
        self.assertEqual(evento.to_dict(), dados["eventos"][0])
        with self.assertRaises(ValueError):
            EventoCRM.de_dict({"cliente_id": "c1", "tipo": "nota",
                               "descricao": "x", "quando": "ontem"})


class TestItem9WhatsApp(unittest.TestCase):
    def test_classificacoes(self):
        c = classificar_whatsapp("Oi, quanto custa pelicula para janela? Preciso hoje")
        self.assertEqual(c.intencao, "orcamento")
        self.assertEqual(c.urgencia, "alta")
        self.assertIn("medida", gerar_rascunho_whatsapp(c, "Ana"))

        risco = classificar_whatsapp("Vou no Procon e chamo advogado")
        self.assertEqual(risco.risco, "alto")
        self.assertTrue(risco.requer_aprovacao_humana)
        self.assertIn("responsavel", gerar_rascunho_whatsapp(risco))

        obj = classificar_whatsapp("Achei caro, o concorrente faz mais barato")
        self.assertEqual(obj.objecao, "preco")

        rec = classificar_whatsapp("O ar quebrou de novo, pessimo")
        self.assertEqual(rec.intencao, "reclamacao")
        self.assertEqual(rec.sentimento, "negativo")

    def test_negacao_de_interesse_e_orcamento(self):
        for texto in ("Nao tenho interesse, obrigado",
                      "Nao quero orcamento",
                      "Sem interesse por enquanto",
                      "Nao quero, valeu"):
            c = classificar_whatsapp(texto)
            self.assertEqual(c.intencao, "sem_interesse", texto)
            self.assertIn("Nao vou insistir", gerar_rascunho_whatsapp(c), texto)
        # nao quero cancelar e o contrario de cancelamento
        c = classificar_whatsapp("Nao quero cancelar, quero um orcamento")
        self.assertEqual(c.intencao, "orcamento")

    def test_escopo_negacao_quero_orcamento_interesse_cancelar(self):
        casos = {
            "Quero orcamento": "orcamento",
            "Nao tenho interesse": "sem_interesse",
            "Nao interesse": "sem_interesse",
            "Nao tenho nenhum interesse": "sem_interesse",
            "Nao estou interessado": "sem_interesse",
            "Cancelar": "cancelamento",
            "Quero cancelar": "cancelamento",
            # interesse negado com escopo no cancelar nao mata o orcamento
            "Quero orcamento, nao tenho interesse em cancelar": "orcamento",
            "Sem interesse em cancelar, quero orcamento": "orcamento",
            "Nao interesse em cancelar, quero orcamento": "orcamento",
            "Quero orcamento, nao e para cancelar": "orcamento",
            "Nao quero de forma alguma cancelar, quero orcamento": "orcamento",
            "Nao quero cancelar nem desistir, quero orcamento": "orcamento",
            # interesse negado sem complemento continua sem interesse
            "Quero orcamento, nao tenho interesse": "sem_interesse",
            "Nao quero orcamento, quero cancelar": "cancelamento",
        }
        for texto, esperado in casos.items():
            self.assertEqual(classificar_whatsapp(texto).intencao,
                             esperado, texto)
        # nao quero cancelar sozinho nunca vira cancelamento
        c = classificar_whatsapp("Nao quero cancelar")
        self.assertNotEqual(c.intencao, "cancelamento")
        self.assertNotIn("registrar", gerar_rascunho_whatsapp(c))

    def test_negacao_de_urgencia_preco_risco_e_sentimento(self):
        c = classificar_whatsapp("Nao e urgente, quanto custa a pelicula?")
        self.assertEqual(c.intencao, "orcamento")
        self.assertEqual(c.urgencia, "baixa")

        c = classificar_whatsapp("Sem pressa, pode ser amanha")
        self.assertEqual(c.urgencia, "baixa")

        c = classificar_whatsapp("Nao achei caro, quero fechar")
        self.assertEqual(c.objecao, "")

        c = classificar_whatsapp("Nao vou chamar advogado, so quero resolver")
        self.assertEqual(c.risco, "baixo")
        self.assertFalse(c.requer_aprovacao_humana)

        c = classificar_whatsapp("Nao gostei do servico")
        self.assertEqual(c.intencao, "reclamacao")
        self.assertEqual(c.sentimento, "negativo")

    def test_oi_dentro_de_outra_palavra_nao_e_saudacao(self):
        self.assertEqual(classificar_whatsapp("Foi ontem o servico").intencao,
                         "outro")
        self.assertEqual(classificar_whatsapp("Oi").intencao, "saudacao")

    def test_janela_24h(self):
        ultima = AGORA - timedelta(hours=23, minutes=59)
        self.assertTrue(pode_enviar_texto_livre(ultima, AGORA))
        status = status_janela_24h(ultima, AGORA)
        self.assertTrue(status["dentro_janela"])
        self.assertFalse(status["exige_template_aprovado"])

        # 24 horas completas ja e janela fechada, so template aprovado
        fechada = AGORA - timedelta(hours=24)
        self.assertFalse(pode_enviar_texto_livre(fechada, AGORA))
        status = status_janela_24h(AGORA - timedelta(hours=30), AGORA)
        self.assertTrue(status["exige_template_aprovado"])
        self.assertEqual(status["minutos_restantes"], 0)

    def test_classificacao_e_rascunho_fora_da_janela(self):
        ultima = AGORA - timedelta(days=2)
        c = classificar_whatsapp("quanto custa?", ultima, AGORA)
        self.assertFalse(c.janela_24h_aberta)
        self.assertTrue(c.exige_template_aprovado)
        self.assertTrue(c.requer_aprovacao_humana)
        self.assertIn("template aprovado necessario",
                      gerar_rascunho_whatsapp(c, "Ana"))
        self.assertIn("template aprovado necessario",
                      gerar_rascunho_whatsapp(
                          classificar_whatsapp("quanto custa?"), "Ana",
                          ultima, AGORA))
        dentro = classificar_whatsapp("quanto custa?",
                                      AGORA - timedelta(hours=2), AGORA)
        self.assertTrue(dentro.janela_24h_aberta)
        self.assertNotIn("template", gerar_rascunho_whatsapp(dentro, "Ana"))

    def test_rascunho_sem_preco_inventado(self):
        rascunho = gerar_rascunho_whatsapp(classificar_whatsapp("quanto custa?"))
        self.assertNotIn("R$", rascunho)


class TestItem10Suporte(unittest.TestCase):
    def test_tabela_alinhada_a_fonte(self):
        tabela = tabela_sla_suporte_minutos()
        self.assertEqual(tabela, {"critica": (60, 480), "alta": (240, 1440),
                                  "media": (480, 4320), "baixa": (1440, 7200)})
        horas = tabela_sla_suporte_horas()
        self.assertEqual([horas[p][0] for p in ("critica", "alta", "media", "baixa")],
                         [1, 4, 8, 24])
        self.assertEqual([horas[p][1] for p in ("critica", "alta", "media", "baixa")],
                         [8, 24, 72, 120])

    def test_sla_le_tabela_alinhada_da_fonte(self):
        # igual a oficial, mesmo hash, passa sem registro
        fonte_alinhada = FonteUnica(
            versao=1, vigente_desde="2026-12-27T00:00:00-03:00")
        self.assertEqual(divergencias_sla_fonte(fonte_alinhada), [])
        self.assertEqual(tabela_sla_suporte_minutos(fonte_alinhada)["media"],
                         (480, 4320))
        ticket = TicketSuporte("c1", "sem ar", "normal", AGORA, dono="Raphael")
        self.assertEqual(ticket.prioridade, "media")
        # Relogio comercial, volta 6: AGORA e domingo, 480 minutos
        # uteis comecam segunda 8h e vencem segunda 16h. Resolucao
        # de 4320 minutos uteis vence terca 2027-01-05 as 10h.
        prazos = ticket.prazos(fonte_alinhada)
        self.assertEqual(prazos["relogio_sla"], "horario_comercial")
        self.assertEqual(prazos["resposta_ate"],
                         SEGUNDA_8H + timedelta(hours=8))
        self.assertEqual(prazos["resolucao_ate"],
                         datetime(2027, 1, 5, 10, 0, tzinfo=timezone.utc))

    def test_sla_le_fonte_passada_viva_sem_tabela_fixa_vencer(self):
        ticket = TicketSuporte("c1", "sem ar", "critica", AGORA, dono="Raphael")
        # Padrao canonico v1: critica responde em 60 minutos uteis,
        # domingo aberto conta de segunda 8h, vence segunda 9h.
        self.assertEqual(tabela_sla_suporte_minutos(REGISTRO_VIVO)["critica"],
                         (60, 480))
        self.assertEqual(ticket.prazos()["resposta_ate"],
                         SEGUNDA_8H + timedelta(hours=1))
        with fonte_viva_publicada():
            # tabela da fonte selada, diferente da fixa, e a vigente
            tabela = tabela_sla_suporte_minutos(REGISTRO_VIVO)
            self.assertEqual(tabela["critica"], (30, 240))
            self.assertEqual(tabela["media"], (240, 2160))
            self.assertEqual(divergencias_sla_fonte(REGISTRO_VIVO), [])
            # 30 minutos uteis de domingo vencem segunda 8h30
            self.assertEqual(ticket.prazos(REGISTRO_VIVO)["resposta_ate"],
                             SEGUNDA_8H + timedelta(minutes=30))
        # dict com tabela generosa e fonte falsa, nao manda no SLA
        fonte_mapa = {"sla_suporte_minutos": {
            "critica": {"primeira_resposta": 1, "resolucao": 2},
            "alta": {"primeira_resposta": 120, "resolucao": 720},
            "normal": {"primeira_resposta": 240, "resolucao": 2160},
            "baixa": {"primeira_resposta": 720, "resolucao": 3600}}}
        with self.assertRaises(ValueError):
            tabela_sla_suporte_minutos(fonte_mapa)
        with self.assertRaises(ValueError):
            tabela_sla_suporte_minutos(
                {"sla_minutos": {"primeira_resposta_suporte": 30}})

    def test_divergencia_e_interna_da_fonte(self):
        fonte = FonteUnica(
            versao=2, vigente_desde="2026-12-27T00:00:00-03:00",
            sla_minutos={"primeira_resposta_suporte": 30,
                         "lead_quente_para_closer": 5,
                         "onboarding_inicio": 1440, "checkpoint_missao": 5})
        # fonte que se contradiz por dentro nao publica nem manda,
        # a divergencia barra nomeada em vez de virar tabela
        with self.assertRaises(ValueError) as ctx:
            divergencias_sla_fonte(fonte)
        self.assertIn("primeira resposta critica diverge", str(ctx.exception))
        with self.assertRaises(ValueError):
            tabela_sla_suporte_minutos(fonte)
        with self.assertRaises(ValueError):
            tabela_sla_suporte_minutos(fonte, exigir_alinhamento=True)
        with self.assertRaises(ValueError):
            FonteRegistry(fonte)

    def test_prioridade_e_sla_com_dono(self):
        self.assertEqual(definir_prioridade("alto", "alto"), "critica")
        self.assertEqual(definir_prioridade("baixo", "baixo"), "baixa")
        t = TicketSuporte("c1", "sem ar", "critica", AGORA, dono="Raphael")
        # Domingo 14h ainda nao violou: relogio comercial comeca
        # segunda 8h, restam os 60 minutos uteis inteiros.
        status = t.status_sla(AGORA + timedelta(hours=2))
        self.assertEqual(status["dono"], "Raphael")
        self.assertFalse(status["resposta_violada"])
        self.assertEqual(status["minutos_para_resposta"], 60)
        self.assertFalse(status["resolucao_violada"])
        t.primeira_resposta_em = SEGUNDA_8H + timedelta(minutes=30)
        self.assertFalse(t.status_sla(SEGUNDA_8H + timedelta(hours=2))
                         ["resposta_violada"])
        # Prazos em minutos uteis seg a sab 8h as 18h, de domingo.
        esperado = {
            "critica": (datetime(2026, 12, 28, 9, 0, tzinfo=timezone.utc),
                        datetime(2026, 12, 28, 16, 0, tzinfo=timezone.utc)),
            "alta": (datetime(2026, 12, 28, 12, 0, tzinfo=timezone.utc),
                     datetime(2026, 12, 30, 12, 0, tzinfo=timezone.utc)),
            "media": (datetime(2026, 12, 28, 16, 0, tzinfo=timezone.utc),
                      datetime(2027, 1, 5, 10, 0, tzinfo=timezone.utc)),
            "baixa": (datetime(2026, 12, 30, 12, 0, tzinfo=timezone.utc),
                      datetime(2027, 1, 9, 18, 0, tzinfo=timezone.utc)),
        }
        for prioridade, (resposta_ate, resolucao_ate) in esperado.items():
            ticket = TicketSuporte("c1", "x", prioridade, AGORA, dono="Luiz")
            prazos = ticket.prazos()
            self.assertEqual(prazos["resposta_ate"], resposta_ate, prioridade)
            self.assertEqual(prazos["resolucao_ate"], resolucao_ate,
                             prioridade)

    def test_ticket_sem_dono_nao_nasce_e_transferencia(self):
        with self.assertRaises(ValueError):
            TicketSuporte("c1", "sem ar", "critica", AGORA)
        with self.assertRaises(ValueError):
            TicketSuporte("c1", "sem ar", "critica", AGORA, dono="  ")
        with self.assertRaises(ValueError):
            TicketSuporte("c1", "sem ar", "urgentissima", AGORA, dono="Raphael")
        t = TicketSuporte("c1", "sem ar", "alta", AGORA, dono="Raphael")
        troca = t.transferir_para("Luiz")
        self.assertEqual(troca, {"dono_anterior": "Raphael", "dono_atual": "Luiz"})
        self.assertEqual(t.dono, "Luiz")
        with self.assertRaises(ValueError):
            t.transferir_para("")

    def test_fila_unica_e_qualidade(self):
        baixa = TicketSuporte("c1", "duvida", "baixa", AGORA, dono="Luiz")
        critica = TicketSuporte("c2", "parou", "critica", AGORA, dono="Raphael")
        resolvido = TicketSuporte("c3", "ok", "alta", AGORA,
                                  resolvido_em=AGORA, dono="Raphael")
        fila = fila_suporte([baixa, critica, resolvido])
        self.assertEqual([t.cliente_id for t in fila], ["c2", "c1"])
        self.assertTrue(all(t.dono for t in fila))
        q = avaliar_qualidade_suporte({
            "respondeu_no_prazo": True, "resolveu_sem_retrabalho": True,
            "tom_respeitoso": True, "registrou_na_timeline": True,
            "cliente_confirmou": False, "dono_responsavel": True})
        self.assertEqual(q["nota"], 83.3)
        self.assertTrue(q["aprovado"])
        self.assertEqual(q["faltaram"], ["cliente_confirmou"])
        sem_dono = avaliar_qualidade_suporte({
            "respondeu_no_prazo": True, "resolveu_sem_retrabalho": True,
            "tom_respeitoso": True, "registrou_na_timeline": True,
            "cliente_confirmou": True})
        self.assertEqual(sem_dono["faltaram"], ["dono_responsavel"])



class TestVolta3Probes(unittest.TestCase):
    """Probes da volta 3: fonte falsa, GEO, WhatsApp e janela."""

    def test_fonte_falsa_dict_barra_em_toda_leitura(self):
        falsa = {"oferta_centavos": 1, "downsell_centavos": 1,
                 "sla_minutos": {"lead_quente_para_closer": 999,
                                 "onboarding_inicio": 99999,
                                 "primeira_resposta_suporte": 1},
                 "sla_suporte_minutos": {
                     "critica": {"primeira_resposta": 1, "resolucao": 2},
                     "alta": {"primeira_resposta": 3, "resolucao": 4},
                     "normal": {"primeira_resposta": 5, "resolucao": 6},
                     "baixa": {"primeira_resposta": 7, "resolucao": 8}}}
        # onboarding com oferta de 1 centavo da fonte falsa nao aprova
        r = validar_onboarding(dict(ONBOARDING_OK, oferta_centavos=1),
                               fonte=falsa)
        self.assertFalse(r.ok)
        self.assertTrue(any("fonte falsa" in e for e in r.erros), r.erros)
        self.assertIn("fonte unica valida, sem fonte falsa", r.bloqueantes)
        self.assertIn("fonte falsa", proxima_acao_onboarding(
            ONBOARDING_OK, fonte=falsa))
        r = validar_contrato_campanha(contrato_ok(tempo_resposta_min=99),
                                      fonte=falsa)
        self.assertFalse(r.ok)
        self.assertTrue(any("fonte falsa" in e for e in r.erros), r.erros)
        ticket = TicketSuporte("c1", "sem ar", "critica", AGORA, dono="Raphael")
        leituras = [
            lambda: tempo_resposta_maximo_min(falsa),
            lambda: prazo_inicio_onboarding(AGORA, falsa),
            lambda: status_sla_inicio_onboarding(ONBOARDING_OK, falsa, AGORA),
            lambda: tabela_sla_suporte_minutos(falsa),
            lambda: tabela_sla_suporte_horas(falsa),
            lambda: divergencias_sla_fonte(falsa),
            lambda: ticket.prazos(falsa),
            lambda: ticket.status_sla(AGORA, falsa),
            lambda: fila_suporte([ticket], falsa),
            lambda: fila_suporte([], falsa),
            lambda: tempo_resposta_maximo_min(registro_fonte=falsa),
            lambda: tempo_resposta_maximo_min("fonte"),
            lambda: tempo_resposta_maximo_min(123),
        ]
        for leitura in leituras:
            with self.assertRaises(ValueError):
                leitura()

    def test_fonte_fabricada_solta_barra_igual_dinheiro(self):
        # FONTE_VIVA diferente da oficial, sem selo nao manda
        r = validar_onboarding(dict(ONBOARDING_OK, oferta_centavos=120_000),
                               fonte=FONTE_VIVA)
        self.assertFalse(r.ok)
        self.assertTrue(any("fonte falsa" in e for e in r.erros), r.erros)
        with self.assertRaises(ValueError):
            tempo_resposta_maximo_min(FONTE_VIVA)
        with self.assertRaises(ValueError):
            tabela_sla_suporte_minutos(FONTE_VIVA)
        # registro local com a v2 publicada sem selo tambem nao manda
        local = FonteRegistry()
        local.publicar(FONTE_VIVA)
        self.assertFalse(local.selado)
        with self.assertRaises(ValueError):
            tempo_resposta_maximo_min(local)
        with fonte_viva_publicada():
            # publicada selada no canonico manda, nas duas formas
            self.assertEqual(tempo_resposta_maximo_min(REGISTRO_VIVO), 3)
            self.assertEqual(
                tempo_resposta_maximo_min(FONTE_VIVA,
                                          registro_fonte=REGISTRO_VIVO), 3)
            self.assertTrue(validar_onboarding(
                dict(ONBOARDING_OK, oferta_centavos=120_000),
                fonte=FONTE_VIVA, registro_fonte=REGISTRO_VIVO).ok)
            # hash esperado errado e versao antiga barram
            with self.assertRaises(ValueError):
                tempo_resposta_maximo_min(REGISTRO_VIVO, hash_esperado="0" * 64)
            self.assertEqual(
                tempo_resposta_maximo_min(REGISTRO_VIVO,
                                          hash_esperado=FONTE_VIVA.hash()), 3)
            antiga = FonteUnica(versao=1,
                                vigente_desde="2026-12-27T00:00:00-03:00")
            with self.assertRaises(ValueError):
                tempo_resposta_maximo_min(antiga, registro_fonte=REGISTRO_VIVO)
            # mesma versao com outro conteudo nao entra no registro selado
            outra_v2 = FonteUnica(versao=2,
                                  vigente_desde="2026-12-27T00:00:00-03:00")
            with self.assertRaises(ValueError):
                tempo_resposta_maximo_min(outra_v2, registro_fonte=REGISTRO_VIVO)
        with self.assertRaises(ValueError):
            tempo_resposta_maximo_min(FonteRegistry())

    def test_geo_conflito_mesmo_dia_nao_sobrescreve(self):
        painel = PainelPromptsGEO()
        painel.registrar(RodadaGEO("pelicula em BH", "Chat GPT", True, 2,
                                   ["Concorrente X"], "2026-12-26",
                                   cliente_id="c1"), agora=AGORA)
        divergentes = [
            RodadaGEO("pelicula em BH", "chatgpt", False, None,
                      ["Concorrente X"], "2026-12-26", cliente_id="c1"),
            RodadaGEO("pelicula em BH", "chat-gpt", True, 1,
                      ["Concorrente X"], "2026-12-26", cliente_id="c1"),
            RodadaGEO("pelicula em BH", "CHATGPT", True, 2,
                      ["Outro"], "2026-12-26", cliente_id="c1"),
            RodadaGEO("pelicula em BH", "chatgpt", True, None,
                      ["Concorrente X"], "2026-12-26", cliente_id="c1"),
        ]
        for rodada in divergentes:
            with self.assertRaises(ValueError) as ctx:
                painel.registrar(rodada, agora=AGORA)
            self.assertIn("conflito GEO no mesmo dia", str(ctx.exception))
        resumo = painel.resumo()
        self.assertEqual(resumo["total_rodadas"], 1)
        self.assertEqual(resumo["taxa_citacao_pct"], 100.0)
        self.assertEqual(list(resumo["por_motor"]), ["chatgpt"])
        # lote com conflito e atomico, nada parcial fica registrado
        with self.assertRaises(ValueError):
            painel.registrar_lote([
                RodadaGEO("outro prompt", "gemini", True, 1, [],
                          "2026-12-26", cliente_id="c1"),
                divergentes[0]], agora=AGORA)
        self.assertEqual(painel.resumo()["total_rodadas"], 1)

    def test_geo_tipo_estrito_cliente_e_data_futura(self):
        painel = PainelPromptsGEO()
        invalidas = [
            RodadaGEO("a", "gemini", 1, cliente_id="c1"),
            RodadaGEO("a", "gemini", "true", cliente_id="c1"),
            RodadaGEO("a", "gemini", True, True, cliente_id="c1"),
            RodadaGEO("a", "gemini", True, 1.0, cliente_id="c1"),
            RodadaGEO("a", "gemini", True, "1", cliente_id="c1"),
            RodadaGEO("a", "gemini", True, 0, cliente_id="c1"),
            RodadaGEO("a", "gemini", False, 1, cliente_id="c1"),
            RodadaGEO("a", "gemini", True, 1, ("X",), cliente_id="c1"),
            RodadaGEO("a", "gemini", True, 1, "X", cliente_id="c1"),
            RodadaGEO("a", "gemini", True, 1, [123], cliente_id="c1"),
            RodadaGEO(123, "gemini", True, cliente_id="c1"),
            RodadaGEO("a", None, True, cliente_id="c1"),
            RodadaGEO("a", "gemini", True, cliente_id=""),
            RodadaGEO("a", "gemini", True, cliente_id="   "),
            RodadaGEO("a", "gemini", True, cliente_id=None),
            RodadaGEO("a", "gemini", True, cliente_id=123),
            RodadaGEO("a", "gemini", True, data=20261226, cliente_id="c1"),
            RodadaGEO("a", "gemini", True, data="26/12/2026", cliente_id="c1"),
            RodadaGEO("a", "gemini", True, data="2026-02-30", cliente_id="c1"),
            RodadaGEO("a", "gemini", True, data="2026-12-28", cliente_id="c1"),
            RodadaGEO("a", "gemini", True, data="2999-01-01", cliente_id="c1"),
            RodadaGEO("a", "gemini", True,
                      data="2026-12-27T13:00:00+00:00", cliente_id="c1"),
        ]
        for rodada in invalidas:
            with self.assertRaises(ValueError, msg=repr(rodada)):
                painel.registrar(rodada, agora=AGORA)
        self.assertEqual(painel.resumo()["total_rodadas"], 0)
        with self.assertRaises(ValueError):
            painel.registrar({"prompt": "a"}, agora=AGORA)
        # de_dict estrito: desconhecido, ausente e tipo errado
        base = {"prompt": "a", "motor": "Chat GPT", "citado": True,
                "posicao": 1, "concorrentes_citados": [],
                "data": "2026-12-26", "cliente_id": "c1"}
        self.assertEqual(RodadaGEO.de_dict(base, agora=AGORA).motor, "chatgpt")
        for alteracao in ({"extra": 1}, {"citado": "sim"}, {"cliente_id": ""},
                          {"data": "2026-12-28"}):
            with self.assertRaises(ValueError):
                RodadaGEO.de_dict(dict(base, **alteracao), agora=AGORA)
        sem_cliente = {k: v for k, v in base.items() if k != "cliente_id"}
        with self.assertRaises(ValueError):
            RodadaGEO.de_dict(sem_cliente, agora=AGORA)
        with self.assertRaises(ValueError):
            PainelPromptsGEO.de_dict({"rodadas": [dict(base, citado=1)]},
                                     agora=AGORA)

    def test_geo_motor_normalizado(self):
        casos = {"Chat GPT": "chatgpt", "chat-gpt": "chatgpt",
                 "CHATGPT": "chatgpt", "Google AI": "google_ai",
                 "google-ai": "google_ai", "google_ai": "google_ai",
                 "Gemini AI": "gemini", "Perplexity AI": "perplexity",
                 "Microsoft Copilot": "copilot"}
        for bruto, esperado in casos.items():
            self.assertEqual(normalizar_motor_geo(bruto), esperado, bruto)
        with self.assertRaises(ValueError):
            normalizar_motor_geo(None)
        with self.assertRaises(ValueError):
            normalizar_motor_geo("   ")

    def test_whatsapp_advogado_nao_e_so_orcamento(self):
        for texto in ("Quero um orcamento, mas vou chamar meu advogado",
                      "Quanto custa? Vou no Procon",
                      "Me passa o preco, vou abrir processo judicial",
                      "Vou chamar minha advogada"):
            c = classificar_whatsapp(texto)
            self.assertEqual(c.intencao, "reclamacao", texto)
            self.assertEqual(c.risco, "alto", texto)
            self.assertTrue(c.requer_aprovacao_humana, texto)
            self.assertIn("responsavel", gerar_rascunho_whatsapp(c), texto)
        # profissao e negacao nao viram risco
        c = classificar_whatsapp("Sou advogado, quero um orcamento")
        self.assertEqual((c.intencao, c.risco), ("orcamento", "baixo"))
        c = classificar_whatsapp("Nao vou chamar advogado, so quero orcamento")
        self.assertEqual((c.intencao, c.risco), ("orcamento", "baixo"))

    def test_whatsapp_preco_menor_e_lead(self):
        c = classificar_whatsapp("Nao gostei do preco, quero um orcamento menor")
        self.assertEqual(c.intencao, "orcamento")
        self.assertEqual(c.objecao, "preco")
        self.assertEqual(c.risco, "baixo")
        self.assertEqual(c.sentimento, "negativo")
        rascunho = gerar_rascunho_whatsapp(c, "Ana")
        self.assertIn("medida", rascunho)
        self.assertIn("bairro", rascunho)
        self.assertNotIn("R$", rascunho)
        for texto in ("Nao gostei do valor, tem opcao mais barata?",
                      "Achei caro, consegue um desconto?",
                      "Preco alto, quero um menor"):
            c = classificar_whatsapp(texto)
            self.assertEqual(c.intencao, "orcamento", texto)
            self.assertEqual(c.objecao, "preco", texto)
        c = classificar_whatsapp("Nao gostei do preco")
        self.assertEqual((c.intencao, c.objecao), ("objecao_preco", "preco"))
        # reclamacao de servico continua reclamacao
        c = classificar_whatsapp("Nao gostei do servico, ficou pessimo")
        self.assertEqual(c.intencao, "reclamacao")
        # negacao de preco nao e objecao
        c = classificar_whatsapp("Nao achei caro, quero fechar")
        self.assertEqual(c.objecao, "")

    def test_whatsapp_urgencia_contraditoria(self):
        casos = {
            "Sem pressa, mas e urgente": "alta",
            "Nao e urgente, preciso hoje": "alta",
            "Pode esperar, mas quebrou agora": "alta",
            "E urgente, mas sem pressa": "baixa",
            "Preciso hoje, mas nao e urgente": "baixa",
            "Sem pressa, pode ser amanha": "baixa",
            "Quanto custa? Preciso hoje": "alta",
        }
        for texto, esperado in casos.items():
            c = classificar_whatsapp(texto)
            self.assertEqual(c.urgencia, esperado, texto)
        for texto in ("Sem pressa, mas e urgente", "E urgente, mas sem pressa"):
            self.assertIn("urgencia_contraditoria",
                          classificar_whatsapp(texto).sinais, texto)
        # sem pressa vencendo vira objecao de tempo, perdendo nao
        self.assertEqual(
            classificar_whatsapp("E urgente, mas sem pressa").objecao,
            "tempo_para_decidir")
        self.assertNotEqual(
            classificar_whatsapp("Sem pressa, mas e urgente, quero orcamento").objecao,
            "tempo_para_decidir")

    def test_whatsapp_timestamp_futuro_janela_fechada(self):
        futuro = AGORA + timedelta(seconds=1)
        status = status_janela_24h(futuro, AGORA)
        self.assertFalse(status["dentro_janela"])
        self.assertTrue(status["exige_template_aprovado"])
        self.assertTrue(status["timestamp_futuro"])
        self.assertEqual(status["minutos_restantes"], 0)
        self.assertFalse(pode_enviar_texto_livre(futuro, AGORA))
        self.assertFalse(pode_enviar_texto_livre(
            AGORA + timedelta(days=30), AGORA))
        c = classificar_whatsapp("quanto custa?", futuro, AGORA)
        self.assertFalse(c.janela_24h_aberta)
        self.assertTrue(c.exige_template_aprovado)
        self.assertTrue(c.requer_aprovacao_humana)
        self.assertIn("timestamp_futuro", c.sinais)
        self.assertIn("template aprovado necessario",
                      gerar_rascunho_whatsapp(c, "Ana"))
        self.assertIn("timestamp futuro",
                      gerar_rascunho_whatsapp(
                          classificar_whatsapp("quanto custa?"), "Ana",
                          futuro, AGORA))
        # agora exato e dentro da janela, sem falso futuro
        status = status_janela_24h(AGORA, AGORA)
        self.assertTrue(status["dentro_janela"])
        self.assertFalse(status["timestamp_futuro"])
        self.assertEqual(status["minutos_restantes"], 24 * 60)


if __name__ == "__main__":
    unittest.main()
