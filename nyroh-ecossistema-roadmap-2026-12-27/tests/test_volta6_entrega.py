import hashlib
import os
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from nyroh_core.entrega import (  # noqa: E402
    ClassificacaoWhatsApp, ColetaUnicaProvas, ContratoCampanha,
    EventoCRM, FonteCanonicaSelada, MetricaSocial, MetricasCampanha,
    PainelPromptsGEO, Pauta, ProvaColetada, RodadaGEO, TicketSuporte,
    TimelineUnica, classificar_whatsapp, deduplicar_pautas,
    detectar_opt_out, gerar_rascunho_whatsapp, hash_conteudo_prova,
    impressao_parafrase, minutos_uteis_entre_suporte,
    normalizar_concorrente_geo, normalizar_motor_geo, sao_parafrases,
    selar_fonte_canonica, somar_minutos_uteis_suporte,
    tabela_sla_suporte_minutos, tempo_resposta_maximo_min,
    validar_ator, validar_contrato_campanha, validar_evento_crm,
    validar_onboarding, validar_pauta, validar_prova,
    validar_ticket_suporte, validar_verdade_crm, validar_verdade_geo,
    validar_verdade_onboarding, validar_verdade_social,
    validar_verdade_suporte, validar_verdade_trafego,
    validar_verdade_whatsapp, verificar_prova_conteudo,
)
from nyroh_core.fonte_supervisor import (  # noqa: E402
    FonteRegistry, FonteUnica, fonte_padrao,
)

AGORA = datetime(2026, 12, 27, 12, 0, tzinfo=timezone.utc)  # domingo
SEGUNDA_8H = datetime(2026, 12, 28, 8, 0, tzinfo=timezone.utc)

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
    "forma_pagamento": "pix e cartao", "oferta_centavos": 100_000,
    "contratado_em": "2026-12-26T12:00:00+00:00",
    "inicio_onboarding_em": "2026-12-26T18:00:00+00:00",
}


def fonte_barata():
    return FonteUnica(
        versao=9, vigente_desde="2026-12-27T00:00:00-03:00",
        oferta_centavos=2_000, downsell_centavos=1_000,
        sla_minutos={"primeira_resposta_suporte": 1,
                     "lead_quente_para_closer": 1,
                     "onboarding_inicio": 1, "checkpoint_missao": 1},
        sla_suporte_minutos={
            "critica": {"primeira_resposta": 1, "resolucao": 2},
            "alta": {"primeira_resposta": 3, "resolucao": 4},
            "normal": {"primeira_resposta": 5, "resolucao": 6},
            "baixa": {"primeira_resposta": 7, "resolucao": 8}})


class TestFonteSelada(unittest.TestCase):
    def test_padrao_canonico_e_selo(self):
        self.assertEqual(tempo_resposta_maximo_min(), 5)
        self.assertEqual(tempo_resposta_maximo_min(fonte_padrao()), 5)
        selo = selar_fonte_canonica()
        self.assertIsInstance(selo, FonteCanonicaSelada)
        self.assertEqual(tempo_resposta_maximo_min(selo), 5)
        self.assertEqual(tempo_resposta_maximo_min(registro_fonte=selo), 5)
        self.assertTrue(validar_onboarding(ONBOARDING_OK, fonte=selo).ok)
        with self.assertRaises(ValueError):
            FonteCanonicaSelada()
        with self.assertRaises(ValueError):
            FonteCanonicaSelada(fonte_padrao(), 1, "x" * 64)

    def test_registro_local_fabricado_nao_governa_preco_nem_sla(self):
        local = FonteRegistry(fonte_barata())
        for leitura in (
                lambda: tempo_resposta_maximo_min(local),
                lambda: tempo_resposta_maximo_min(registro_fonte=local),
                lambda: tempo_resposta_maximo_min(
                    fonte_barata(), registro_fonte=local),
                lambda: tabela_sla_suporte_minutos(local),
                lambda: selar_fonte_canonica(local)):
            with self.assertRaises(ValueError) as ctx:
                leitura()
            self.assertIn("registro local fabricado", str(ctx.exception))
        r = validar_onboarding(
            dict(ONBOARDING_OK, oferta_centavos=2_000), fonte=local)
        self.assertFalse(r.ok)
        self.assertTrue(any("registro local fabricado" in e
                            for e in r.erros), r.erros)
        # bootstrap canonico exato e selado e governa o canonico
        igual = FonteRegistry(FonteUnica(
            versao=1, vigente_desde="2026-12-27T00:00:00-03:00"))
        self.assertTrue(igual.selado)
        self.assertEqual(tempo_resposta_maximo_min(igual), 5)

    def test_local_de_dict_arquivo_subclasse_e_autoridade_declarada(self):
        de_dict = FonteRegistry.from_dict(
            FonteRegistry(fonte_barata()).to_dict())
        with self.assertRaises(ValueError):
            tempo_resposta_maximo_min(de_dict)
        with tempfile.TemporaryDirectory() as pasta:
            caminho = os.path.join(pasta, "fonte.db")
            persistido = FonteRegistry(
                FonteUnica(versao=1,
                           vigente_desde="2026-12-27T00:00:00-03:00"),
                caminho=caminho)
            self.assertTrue(persistido.selado)
            self.assertEqual(tempo_resposta_maximo_min(persistido), 5)
            persistido.fechar()

        class RegistroFilho(FonteRegistry):
            pass

        with self.assertRaises(ValueError):
            tempo_resposta_maximo_min(RegistroFilho(fonte_barata()))

        class FonteFilha(FonteUnica):
            pass

        filha = FonteFilha(versao=1,
                           vigente_desde="2026-12-27T00:00:00-03:00")
        with self.assertRaises(ValueError):
            tempo_resposta_maximo_min(filha)

        class ConnFalsa:
            def execute(self, *a):
                raise AssertionError("nao deveria consultar")

        declarado = FonteRegistry(fonte_barata())
        declarado.ligar_autoridade(ConnFalsa(), 1)
        self.assertTrue(declarado.governa)
        with self.assertRaises(ValueError):
            tempo_resposta_maximo_min(declarado)
        conn = sqlite3.connect(":memory:")
        conn.execute("CREATE TABLE tenants (id INTEGER PRIMARY KEY)")
        conn.execute("INSERT INTO tenants VALUES (1)")
        sem_nucleo = FonteRegistry(fonte_barata())
        sem_nucleo.ligar_autoridade(conn, 1)
        with self.assertRaises(ValueError):
            tempo_resposta_maximo_min(sem_nucleo)
        conn.close()

    def test_autoridade_declarada_nao_sela_registro_barato(self):
        # Ligar autoridade, mesmo com banco em forma de nucleo,
        # nao sela cadeia fabricada: selo e do fonte_supervisor,
        # bootstrap canonico ou publicacao owner sobre a cadeia.
        conn = sqlite3.connect(":memory:")
        conn.executescript(
            "CREATE TABLE schema_migrations (versao INTEGER);"
            "INSERT INTO schema_migrations VALUES (1);"
            "CREATE TABLE tenants (id INTEGER PRIMARY KEY, nome TEXT,"
            " slug TEXT, criado_em TEXT);"
            "CREATE TABLE usuarios (id INTEGER PRIMARY KEY,"
            " tenant_id INTEGER, email TEXT, senha_hash TEXT,"
            " papel TEXT, ativo INTEGER, criado_em TEXT);"
            "CREATE TABLE sessoes (id INTEGER PRIMARY KEY,"
            " tenant_id INTEGER, usuario_id INTEGER, token_hash TEXT,"
            " criada_em TEXT, expira_em TEXT, revogada_em TEXT);"
            "INSERT INTO tenants VALUES (1, 'Nyroh', 'nyroh', 'x');"
            "INSERT INTO usuarios VALUES"
            " (1, 1, 'dono@exemplo.com', 'h', 'owner', 1, 'x');")
        registro = FonteRegistry(fonte_barata())
        registro.ligar_autoridade(conn, 1)
        self.assertFalse(registro.selado)
        with self.assertRaises(ValueError):
            tempo_resposta_maximo_min(registro)
        with self.assertRaises(ValueError):
            selar_fonte_canonica(registro)
        conn.close()


class TestVerdadeEAtor(unittest.TestCase):
    def test_ator_placeholder_e_papel_generico(self):
        for ator in ("", "teste", "fulano", "a definir", "123", None, 7):
            self.assertFalse(validar_ator(ator).ok, ator)
        self.assertTrue(validar_ator("Raphael").ok)
        self.assertTrue(validar_ator("sistema").ok)
        self.assertFalse(validar_ator(
            "sistema", exigir_nome_proprio=True).ok)
        self.assertFalse(validar_ator(
            "cliente", exigir_nome_proprio=True).ok)

    def test_onboarding_placeholder_nao_conta(self):
        for alteracao in ({"empresa": "teste"},
                          {"responsavel": "fulano"},
                          {"servicos": ["a definir"]},
                          {"oferta": "placeholder"},
                          {"acessos": {"instagram": "sim", "google": True,
                                       "meta": True}}):
            r = validar_verdade_onboarding(
                dict(ONBOARDING_OK, **alteracao))
            self.assertFalse(r.ok, alteracao)
        self.assertFalse(validar_verdade_onboarding(
            ONBOARDING_OK, ator="teste").ok)
        self.assertTrue(validar_verdade_onboarding(
            ONBOARDING_OK, ator="Thomas").ok)

    def test_social_pauta_metrica_e_prova(self):
        pauta = Pauta("pelicula", "antes e depois real", "reels curto",
                      "mostrar caso real", "chamar no WhatsApp",
                      "foto real autorizada")
        self.assertTrue(validar_pauta(pauta, ator="Thomas").ok)
        self.assertFalse(validar_pauta(
            Pauta("pelicula", "pilar inventado", "reels curto", "x",
                  "y", "z")).ok)
        self.assertFalse(validar_verdade_social(
            metrica=MetricaSocial(alcance=10, cliques_whatsapp=20)).ok)
        self.assertFalse(validar_verdade_social(ator="fulano").ok)
        self.assertFalse(validar_prova(ProvaColetada(
            "depoimento", 1, "https://exemplo.com/a.jpg",
            cliente_id="c1")).ok)
        self.assertFalse(validar_prova(ProvaColetada(
            "depoimento", True, "http://exemplo.com/a.jpg",
            cliente_id="c1")).ok)
        self.assertFalse(validar_prova(ProvaColetada(
            "depoimento", True, "a.jpg", cliente_id="teste")).ok)

    def test_trafego_crm_whatsapp_geo_suporte(self):
        contrato = ContratoCampanha(
            canal="meta", objetivo="conversas_whatsapp",
            verba_diaria_centavos=5_000, publico="raio curto",
            regiao="BH", criativos=["video 1"], destino="whatsapp",
            utm="utm_source=meta", cpl_maximo_centavos=4_000,
            quem_responde="teste", tempo_resposta_min=5)
        self.assertFalse(validar_contrato_campanha(contrato).ok)
        self.assertFalse(validar_verdade_trafego(
            metricas=MetricasCampanha(
                gasto_centavos=100, receita_centavos=100)).ok)
        self.assertTrue(validar_verdade_trafego(
            metricas=MetricasCampanha(gasto_centavos=100,
                                      qualificados=1),
            ator="Thomas").ok)
        evento = EventoCRM("c1", "nota", "ligou hoje", AGORA,
                           ator="fulano")
        self.assertFalse(validar_evento_crm(evento).ok)
        with self.assertRaises(ValueError):
            TimelineUnica().adicionar(evento)
        self.assertFalse(validar_verdade_crm(
            EventoCRM("c1", "nota", "ligou", AGORA + timedelta(days=1)),
            agora=AGORA).ok)
        self.assertFalse(validar_verdade_whatsapp("").ok)
        self.assertFalse(validar_verdade_whatsapp(
            "oi", cliente_id="teste").ok)
        self.assertTrue(validar_verdade_whatsapp(
            "oi", ator="Thomas", cliente_id="c1").ok)
        self.assertFalse(validar_verdade_geo(
            RodadaGEO("a", "motorx", True, cliente_id="c1")).ok)
        self.assertFalse(validar_verdade_suporte(dono="cliente").ok)
        self.assertTrue(validar_verdade_suporte(dono="Raphael").ok)


class TestGeoQuarentenaEConcorrente(unittest.TestCase):
    def test_motor_desconhecido_rejeita_ou_quarentena_sem_balde(self):
        painel = PainelPromptsGEO()
        with self.assertRaises(ValueError) as ctx:
            painel.registrar(RodadaGEO(
                "pelicula em BH", "MotorXyz", True, 1, [],
                "2026-12-26", cliente_id="c1"), agora=AGORA)
        self.assertIn("motor GEO desconhecido", str(ctx.exception))
        with self.assertRaises(ValueError):
            normalizar_motor_geo("buscador generico")
        resultado = painel.registrar_com_quarentena(RodadaGEO(
            "pelicula em BH", "MotorXyz", True, 1, [],
            "2026-12-26", cliente_id="c1"), agora=AGORA)
        self.assertEqual(resultado["status"], "quarentena")
        resumo = painel.resumo()
        self.assertEqual(resumo["total_rodadas"], 0)
        self.assertEqual(resumo["por_motor"], {})
        self.assertEqual(resumo["quarentena"], 1)
        self.assertEqual(resumo["motores_quarentena"], ["MotorXyz"])
        ok = painel.registrar_com_quarentena(RodadaGEO(
            "pelicula em BH", "ChatGPT Search", True, 1, [],
            "2026-12-26", cliente_id="c1"), agora=AGORA)
        self.assertEqual(ok["status"], "registrado")
        self.assertEqual(list(painel.resumo()["por_motor"]), ["chatgpt"])

    def test_concorrente_grafia_normalizada(self):
        self.assertEqual(normalizar_concorrente_geo("Películas BH LTDA"),
                         normalizar_concorrente_geo("pelicula bh"))
        self.assertEqual(normalizar_concorrente_geo("Insulfilm BH"),
                         normalizar_concorrente_geo("Pelicula BH"))
        self.assertEqual(normalizar_concorrente_geo("Sta. Maria Films"),
                         normalizar_concorrente_geo("santa maria film"))
        painel = PainelPromptsGEO()
        rodada = painel.registrar(RodadaGEO(
            "pelicula em BH", "chatgpt", True, 2,
            ["Películas BH LTDA", "pelicula bh", "Outra Loja"],
            "2026-12-26", cliente_id="c1"), agora=AGORA)
        self.assertEqual(len(rodada.concorrentes_citados), 2)
        repetida = painel.registrar(RodadaGEO(
            "pelicula em BH", "chatgpt", True, 2,
            ["Insulfilm BH", "outra loja"], "2026-12-26",
            cliente_id="c1"), agora=AGORA)
        self.assertIs(repetida, rodada)
        self.assertEqual(painel.resumo()["total_rodadas"], 1)

    def test_prompt_parafrase_dedup_e_conflito(self):
        painel = PainelPromptsGEO()
        primeira = painel.registrar(RodadaGEO(
            "qual a melhor empresa de pelicula em BH", "gemini",
            True, 1, [], "2026-12-26", cliente_id="c1"), agora=AGORA)
        repetida = painel.registrar(RodadaGEO(
            "melhor loja de insulfilm BH qual", "Gemini AI",
            True, 1, [], "2026-12-26", cliente_id="c1"), agora=AGORA)
        self.assertIs(repetida, primeira)
        with self.assertRaises(ValueError):
            painel.registrar(RodadaGEO(
                "melhor loja de insulfilm BH qual", "gemini",
                False, None, [], "2026-12-26", cliente_id="c1"),
                agora=AGORA)


class TestParafraseDedup(unittest.TestCase):
    def test_impressao(self):
        self.assertTrue(sao_parafrases("ligou hoje", "hoje telefonou"))
        self.assertTrue(sao_parafrases(
            "cliente pediu orcamento", "solicitou cotacao o cliente"))
        self.assertTrue(sao_parafrases(
            "mandou a proposta", "enviou orcamento"))
        self.assertFalse(sao_parafrases("ligou hoje", "ligou amanha"))
        self.assertNotEqual(impressao_parafrase("valor 100"),
                            impressao_parafrase("valor 200"))

    def test_crm_parafrase_mesmo_momento(self):
        tl = TimelineUnica()
        self.assertTrue(tl.adicionar(EventoCRM(
            "c1", "ligacao", "cliente ligou hoje", AGORA, canal="telefone")))
        self.assertFalse(tl.adicionar(EventoCRM(
            "c1", "ligacao", "hoje telefonou o cliente", AGORA)))
        self.assertTrue(tl.adicionar(EventoCRM(
            "c1", "ligacao", "hoje telefonou o cliente",
            AGORA + timedelta(hours=1))))
        self.assertTrue(tl.adicionar(EventoCRM(
            "c2", "ligacao", "hoje telefonou o cliente", AGORA)))

    def test_pauta_e_prova_url_parafrase(self):
        pautas = deduplicar_pautas([
            Pauta("pelicula", "antes e depois real", "reels curto",
                  "mostrar caso real", "chamar", "foto"),
            Pauta("pelicula", "antes e depois real", "carrossel",
                  "caso real mostrar", "chamar", "foto")])
        self.assertEqual(len(pautas), 1)
        coleta = ColetaUnicaProvas()
        self.assertTrue(coleta.registrar(ProvaColetada(
            "antes_depois", True,
            "https://www.exemplo.com:443/foto.jpg?utm_source=ig#topo",
            cliente_id="c1")))
        self.assertFalse(coleta.registrar(ProvaColetada(
            "antes_depois", True, "https://exemplo.com/foto.jpg",
            cliente_id="c1")))


class TestWhatsAppAdversarial(unittest.TestCase):
    def test_dupla_negacao(self):
        casos = {
            "Nao e que eu nao queira orcamento, quero sim": "orcamento",
            "Nao digo que nao tenho interesse, quero orcamento": "orcamento",
            "Nunca disse que nao queria orcamento": "orcamento",
            "Nao e que eu nao queira cancelar, quero cancelar": "cancelamento",
            "Nao tenho nenhum interesse": "sem_interesse",
        }
        for texto, esperado in casos.items():
            c = classificar_whatsapp(texto)
            self.assertEqual(c.intencao, esperado, texto)
        self.assertIn("dupla_negacao", classificar_whatsapp(
            "Nao e que eu nao queira orcamento, quero sim").sinais)

    def test_escopo_longo(self):
        c = classificar_whatsapp(
            "Nao quero, de forma alguma, em hipotese nenhuma, "
            "cancelar, quero um orcamento")
        self.assertEqual(c.intencao, "orcamento")
        c = classificar_whatsapp(
            "Nao vou, de forma alguma, mesmo se demorar muito, "
            "chamar advogado, quero um orcamento")
        self.assertEqual((c.intencao, c.risco), ("orcamento", "baixo"))
        c = classificar_whatsapp(
            "Nao tenho, sinceramente, depois de pensar bastante, "
            "nenhum interesse")
        self.assertEqual(c.intencao, "sem_interesse")
        c = classificar_whatsapp(
            "Nao e, de jeito nenhum, urgente, quanto custa?")
        self.assertEqual(c.urgencia, "baixa")
        self.assertEqual(c.intencao, "orcamento")
        c = classificar_whatsapp(
            "Nao quero, em hipotese alguma, um orcamento menor, "
            "quero o completo")
        self.assertNotEqual(c.intencao, "sem_interesse")

    def test_opt_out_classifica_e_barra_rascunho(self):
        for texto in ("Para de mandar mensagem", "STOP",
                      "Nao quero receber propaganda",
                      "Remove meu numero da lista",
                      "Descadastrar"):
            c = classificar_whatsapp(texto)
            self.assertTrue(c.opt_out, texto)
            self.assertTrue(detectar_opt_out(texto), texto)
            rascunho = gerar_rascunho_whatsapp(c, "Ana")
            self.assertIn("opt-out", rascunho)
            self.assertNotIn("orcamento certinho", rascunho)
        self.assertFalse(detectar_opt_out(
            "Nao quero sair, quero um orcamento"))
        forjada = ClassificacaoWhatsApp(
            intencao="orcamento", urgencia="alta", sinais=["opt_out"])
        self.assertIn("opt-out", gerar_rascunho_whatsapp(forjada))
        limpa = classificar_whatsapp("quanto custa?")
        self.assertIn("opt-out", gerar_rascunho_whatsapp(
            limpa, texto_original="para de mandar"))
        self.assertIn("opt-out", gerar_rascunho_whatsapp(
            limpa, opt_out=True))


class TestSuporteRelogioComercial(unittest.TestCase):
    def test_domingo_e_noite_contam_na_abertura(self):
        ticket = TicketSuporte("c1", "sem ar", "critica", AGORA,
                               dono="Raphael")
        prazos = ticket.prazos()
        self.assertEqual(prazos["resposta_ate"],
                         SEGUNDA_8H + timedelta(hours=1))
        self.assertEqual(prazos["relogio_sla"], "horario_comercial")
        status = ticket.status_sla(AGORA + timedelta(hours=2))
        self.assertFalse(status["resposta_violada"])
        self.assertEqual(status["minutos_para_resposta"], 60)
        sexta = datetime(2026, 12, 25, 17, 30, tzinfo=timezone.utc)
        self.assertEqual(somar_minutos_uteis_suporte(sexta, 60),
                         datetime(2026, 12, 26, 8, 30,
                                  tzinfo=timezone.utc))
        sabado = datetime(2026, 12, 26, 17, 30, tzinfo=timezone.utc)
        self.assertEqual(somar_minutos_uteis_suporte(sabado, 60),
                         datetime(2026, 12, 28, 8, 30,
                                  tzinfo=timezone.utc))
        self.assertEqual(minutos_uteis_entre_suporte(AGORA, SEGUNDA_8H), 0)
        self.assertEqual(minutos_uteis_entre_suporte(
            SEGUNDA_8H, SEGUNDA_8H + timedelta(hours=3)), 180)
        self.assertEqual(minutos_uteis_entre_suporte(
            SEGUNDA_8H + timedelta(hours=3), SEGUNDA_8H), -180)
        corrido = ticket.prazos(horario_comercial=False)
        self.assertEqual(corrido["resposta_ate"],
                         AGORA + timedelta(hours=1))
        self.assertEqual(corrido["relogio_sla"], "corrido")

    def test_dono_identidade_validada(self):
        for dono in ("", "  ", "teste", "fulano", "cliente", "dono",
                     "a definir", "123", None):
            with self.assertRaises(ValueError, msg=repr(dono)):
                TicketSuporte("c1", "sem ar", "alta", AGORA, dono=dono)
        ticket = TicketSuporte("c1", "sem ar", "alta", AGORA,
                               dono="Raphael")
        with self.assertRaises(ValueError):
            ticket.transferir_para("cliente")
        ticket.dono = "teste"
        self.assertFalse(validar_ticket_suporte(ticket).ok)
        with self.assertRaises(ValueError):
            ticket.prazos()


class TestProvaHashConteudo(unittest.TestCase):
    def test_hash_e_assinatura(self):
        jpg = b"\xff\xd8\xff\xe0" + b"foto-real"
        digest = hashlib.sha256(jpg).hexdigest()
        self.assertEqual(hash_conteudo_prova(jpg), digest)
        prova = ProvaColetada(
            "antes_depois", True, "https://exemplo.com/foto.jpg",
            "pelicula", cliente_id="c1", hash_conteudo=digest)
        self.assertTrue(verificar_prova_conteudo(
            prova, conteudo=jpg).ok)
        self.assertFalse(verificar_prova_conteudo(
            prova, conteudo=b"\xff\xd8\xffoutra").ok)
        self.assertFalse(verificar_prova_conteudo(prova).ok)
        texto_disfarcado = ProvaColetada(
            "antes_depois", True, "foto.jpg", cliente_id="c1",
            hash_conteudo=hash_conteudo_prova(b"nao sou foto"))
        r = verificar_prova_conteudo(
            texto_disfarcado, conteudo=b"nao sou foto")
        self.assertFalse(r.ok)
        self.assertTrue(any("extensao" in e for e in r.erros))
        curto = ProvaColetada(
            "antes_depois", True, "foto.jpg", cliente_id="c1",
            hash_conteudo="abc")
        self.assertFalse(verificar_prova_conteudo(
            curto, conteudo=jpg).ok)

    def test_caminho_local_e_coleta_com_conteudo(self):
        jpg = b"\xff\xd8\xff\xe0" + b"foto-real"
        prova = ProvaColetada(
            "antes_depois", True, "foto.jpg", cliente_id="c1",
            hash_conteudo=hash_conteudo_prova(jpg))
        with tempfile.TemporaryDirectory() as pasta:
            caminho = os.path.join(pasta, "foto.jpg")
            with open(caminho, "wb") as arquivo:
                arquivo.write(jpg)
            self.assertTrue(verificar_prova_conteudo(
                prova, caminho=caminho).ok)
            self.assertFalse(verificar_prova_conteudo(
                prova, caminho=os.path.join(pasta, "sumiu.jpg")).ok)
        coleta = ColetaUnicaProvas()
        self.assertTrue(coleta.registrar(prova, conteudo=jpg))
        with self.assertRaises(ValueError):
            ColetaUnicaProvas().registrar(prova, conteudo=b"outro")


if __name__ == "__main__":
    unittest.main()
