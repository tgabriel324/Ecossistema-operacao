"""Regressao dos 3 parciais e da separacao de camadas, 17/12/2026."""
import tempfile
import unittest
from pathlib import Path

from maos_p0 import boilerplates, falhas, policy, qa, skills
from maos_p0.fila import Fila
from maos_p0.gateway import Gateway

AGORA = 1_800_000_000.0


def proposta_envio(texto):
    return {
        "acao": "envio_externo", "destino": "lead", "padrao_aprovado": True,
        "hora": 10, "janela": [8, 20.5], "texto": texto,
    }


class TestPromessaVariacaoObvia(unittest.TestCase):
    def test_variacoes_que_escapavam_negam_e_reprovam(self):
        for texto in [
            "garantimos que voce fica em primeiro lugar",
            "top 1 garantido",
            "agenda cheia garantida",
            "prometemos o topo do Google",
            "asseguramos vendas todo mes",
        ]:
            with self.subTest(texto=texto):
                self.assertEqual(policy.avaliar(proposta_envio(texto), agora=AGORA)["decisao"], "negar")
                self.assertFalse(qa.qa_texto(texto)["aprovado"])

    def test_controles_bons_passam(self):
        for texto in [
            "resultado sem garantia",
            "nao garantimos primeiro lugar",
            "prometemos entregar o relatorio em 7 dias",
            "garantia honesta de suporte e ajuste",
            "sem promessa de ranking, garantia de suporte",
        ]:
            with self.subTest(texto=texto):
                self.assertEqual(policy.avaliar(proposta_envio(texto), agora=AGORA)["decisao"], "permitir")
                self.assertTrue(qa.qa_texto(texto)["aprovado"])

    def test_policy_configuravel_por_adaptador(self):
        proposta = {"acao": "gasto", "valor": 10, "orcamento_restante": 100}
        decisao = policy.avaliar(proposta, {"aprovador": "Thomas", "hash": policy.hash_proposta(proposta), "expira_em": AGORA + 3600}, agora=AGORA, config={"aprovador": "Maria"})
        self.assertEqual(decisao["decisao"], "pedir_aprovacao")
        self.assertTrue(any("Maria" in m for m in decisao["motivos"]))
        sem_trava = policy.avaliar(
            proposta_envio("top 1 garantido"), agora=AGORA,
            config={"verificar_promessas": False},
        )
        self.assertEqual(sem_trava["decisao"], "permitir")


class TestPrecoFormatoObvio(unittest.TestCase):
    def test_formatos_que_escapavam_reprovam(self):
        for texto in [
            "trezentos e oitenta reais", "R 380", "R380", "380,00",
            "380.00", "BRL 380", "380 BRL", "mil e duzentos reais",
        ]:
            with self.subTest(texto=texto):
                self.assertFalse(qa.qa_texto(texto, preco_proibido=True)["aprovado"])

    def test_controles_bons_passam(self):
        for texto in ["clientes reais da regiao confiam", "nota 4,5 de avaliacao"]:
            with self.subTest(texto=texto):
                self.assertTrue(qa.qa_texto(texto, preco_proibido=True)["aprovado"])


class TestFrontAtributoFalso(unittest.TestCase):
    def _front(self, tmp, corpo):
        caminho = Path(tmp, "front.html")
        caminho.write_text(
            "<html><head><meta name='viewport' content='width=device-width'>"
            "<meta name='limite-visual' content='x'></head>"
            f"<body>{corpo}</body></html>",
            encoding="utf-8",
        )
        return caminho

    def test_atributo_parecido_nao_conta(self):
        with tempfile.TemporaryDirectory() as tmp:
            for corpo in [
                "<main data-testid-falso='painel'>oi</main>",
                "<main meu-data-testid='painel'>oi</main>",
                "<main data-testidx='painel'>oi</main>",
                "<main>data-testid='painel' escrito no texto</main>",
            ]:
                with self.subTest(corpo=corpo):
                    self.assertFalse(qa.qa_front(self._front(tmp, corpo))["aprovado"])

    def test_atributo_real_conta(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = self._front(tmp, "<main data-testid='painel'><h1 id='titulo'>Oi</h1></main>")
            self.assertTrue(qa.qa_front(caminho, ["painel", "titulo"])["aprovado"])


class TestCamadas(unittest.TestCase):
    def test_skills_declaram_camada_e_carregam(self):
        camadas = {s["nome"]: s["camada"] for s in skills.listar()}
        self.assertEqual(camadas["diagnostico"], "nucleo-universal")
        self.assertEqual(camadas["fechamento-missao"], "nucleo-universal")
        self.assertEqual(camadas["site"], "adaptador-operacao")
        self.assertEqual(camadas["fechamento"], "adaptador-operacao")
        for nome, camada in camadas.items():
            self.assertEqual(skills.carregar(nome)["camada"], camada)

    def test_boilerplates_declaram_camada(self):
        camadas = {b["tipo"]: b["camada"] for b in boilerplates.listar()}
        self.assertEqual(camadas["agente-especialista"], "nucleo-universal")
        self.assertEqual(camadas["empresa"], "nucleo-universal")
        self.assertEqual(camadas["site-premio"], "adaptador-operacao")
        self.assertEqual(camadas["oferta"], "adaptador-operacao")

    def test_dataset_declara_camada_e_zera(self):
        relatorio = falhas.rodar_dataset()
        self.assertEqual(relatorio["contagem"], {"sim": relatorio["total"], "parcial": 0, "nao": 0})
        self.assertTrue(all(c["camada"] in ("nucleo-universal", "adaptador-operacao")
                            for c in relatorio["casos"]))

    def test_fila_e_gateway_configuraveis(self):
        with tempfile.TemporaryDirectory() as tmp:
            fila = Fila(Path(tmp, "fila.db"), papeis_cancelamento={"dono-projeto"})
            job = fila.enfileirar("entidade:1", "missao", agora=AGORA)
            fila.claim("agente-a", agora=AGORA)
            with self.assertRaises(ValueError):
                fila.cancelar(job["id"], agora=AGORA, papel="Thomas")
            fila.cancelar(job["id"], agora=AGORA, papel="dono-projeto")
            fila.fechar()
            gateway = Gateway(Path(tmp, "gw.db"), autorizados_registro={"dono-projeto"})
            ferramenta = {
                "nome": "ler", "versao": "1", "permissao": "leitura",
                "efeito_colateral": "nenhum", "custo": 0, "schema": {},
            }
            with self.assertRaises(ValueError):
                gateway.registrar(ferramenta, autorizado_por="Thomas")
            gateway.registrar(ferramenta, autorizado_por="dono-projeto")
            gateway.fechar()


if __name__ == "__main__":
    unittest.main()


class TestFurosSegundoAuditor(unittest.TestCase):
    def test_palavra_promessa_e_negacao_de_marketing(self):
        for texto in [
            "promessa de primeiro lugar", "promessa de agenda cheia",
            "sem esforco, agenda cheia garantida",
            "nunca foi tao facil: resultado garantido",
            "nao perca: primeiro lugar garantido",
            "sem duvida alguma, vendas garantidas",
        ]:
            with self.subTest(texto=texto):
                self.assertFalse(qa.qa_texto(texto)["aprovado"])
                self.assertEqual(
                    policy.avaliar(proposta_envio(texto), agora=AGORA)["decisao"], "negar")

    def test_front_atributo_vazio_template_e_meta_sem_content(self):
        with tempfile.TemporaryDirectory() as tmp:
            for corpo in [
                "<main data-testid>oi</main>",
                "<template><main data-testid='p'>oi</main></template>",
                "<main data-testid=''>oi</main>",
            ]:
                with self.subTest(corpo=corpo):
                    caminho = Path(tmp, "front.html")
                    caminho.write_text(
                        "<html><head><meta name='viewport' content='width=device-width'>"
                        "<meta name='limite-visual' content='x'></head>"
                        f"<body>{corpo}</body></html>", encoding="utf-8")
                    self.assertFalse(qa.qa_front(caminho)["aprovado"])
            caminho = Path(tmp, "front.html")
            caminho.write_text(
                "<html><head><meta name='viewport'><meta name='limite-visual' content='x'></head>"
                "<body><main data-testid='p'>oi</main></body></html>", encoding="utf-8")
            self.assertFalse(qa.qa_front(caminho)["aprovado"])

    def test_boilerplate_confere_camada_do_arquivo(self):
        import json as _json
        import shutil as _shutil
        origem = Path(boilerplates.PASTA_PADRAO)
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp, "boilerplates")
            _shutil.copytree(origem, destino)
            indice = _json.loads((destino / "indice.json").read_text())
            for entrada in indice["boilerplates"]:
                if entrada["tipo"] == "site-premio":
                    entrada["camada"] = "nucleo-universal"
            (destino / "indice.json").write_text(_json.dumps(indice))
            with self.assertRaises(ValueError):
                boilerplates.gerar("site-premio", {}, pasta=destino)

    def test_qa_alvos_do_adaptador(self):
        self.assertFalse(qa.qa_texto("banana garantida", alvos_promessa=["banana"])["aprovado"])
        self.assertTrue(qa.qa_texto("banana garantida", alvos_promessa=["maca"])["aprovado"])


class TestFurosReauditoria(unittest.TestCase):
    def test_promessa_invertida_com_pontuacao(self):
        for texto in [
            "garantido: primeiro lugar", "promessa: agenda cheia",
            "garantimos: vendas", "promessa, agenda cheia",
            "nao fique sem vendas garantidas",
            "nunca fique sem agenda cheia garantida",
        ]:
            with self.subTest(texto=texto):
                self.assertFalse(qa.qa_texto(texto)["aprovado"])
                self.assertEqual(
                    policy.avaliar(proposta_envio(texto), agora=AGORA)["decisao"], "negar")

    def test_disclaimer_invertido_passa(self):
        for texto in [
            "sem promessa: ranking nao e garantido",
            "resultado nao garantido",
            "sem garantia de resultado",
        ]:
            with self.subTest(texto=texto):
                self.assertTrue(qa.qa_texto(texto)["aprovado"])

    def test_front_noscript_nao_conta(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp, "front.html")
            caminho.write_text(
                "<noscript><meta name='viewport' content='x'>"
                "<div data-testid='a' data-limite-visual='y'></div></noscript>",
                encoding="utf-8")
            self.assertFalse(qa.qa_front(caminho)["aprovado"])


class TestFurosAuditoriaFinal(unittest.TestCase):
    def test_promessa_com_enchimento_na_borda(self):
        for texto in [
            "garantia total: primeiro lugar",
            "primeiro lugar, garantia total",
            "agenda cheia, fica garantida",
            "promessa feita: agenda cheia",
            "vendas, prometidas",
            "garantimos sim: vendas",
            "resultado, assegurado",
            "primeiro lugar, com garantia",
        ]:
            with self.subTest(texto=texto):
                self.assertFalse(qa.qa_texto(texto)["aprovado"])
                self.assertEqual(
                    policy.avaliar(proposta_envio(texto), agora=AGORA)["decisao"], "negar")

    def test_disclaimer_com_nenhuma_e_nao_ha_passa(self):
        for texto in [
            "nenhuma garantia de resultado",
            "sem nenhuma promessa de ranking",
            "nao ha garantia de resultado",
            "garantia nenhuma de resultado",
            "nao oferecemos garantia de resultado",
            "garantia zero de vendas",
            "promessa nenhuma de agenda cheia",
            "sem promessa de ranking, garantia de suporte",
            "resultado medido, prometemos entregar o relatorio",
            "garantia de suporte: resultado medido depois",
        ]:
            with self.subTest(texto=texto):
                self.assertTrue(qa.qa_texto(texto)["aprovado"], texto)

    def test_front_invisivel_nao_conta(self):
        cabeca = ("<head><meta name='viewport' content='width=device-width'>"
                  "<meta name='limite-visual' content='x'></head>")
        for corpo in [
            "<main data-testid='p' hidden>oi</main>",
            "<main data-testid='p' style='display:none'>oi</main>",
            "<main data-testid='p' style='visibility: hidden'>oi</main>",
            "<div hidden><main data-testid='p'>oi</main></div>",
            "<div style='display: none'><main data-testid='p'>oi</main></div>",
            "<main data-testid='p' aria-hidden='true'>oi</main>",
        ]:
            with self.subTest(corpo=corpo):
                with tempfile.TemporaryDirectory() as tmp:
                    caminho = Path(tmp, "front.html")
                    caminho.write_text(
                        f"<html>{cabeca}<body>{corpo}</body></html>",
                        encoding="utf-8")
                    self.assertFalse(qa.qa_front(caminho)["aprovado"])
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp, "front.html")
            caminho.write_text(
                f"<html>{cabeca}<body><main data-testid='p'>oi</main></body></html>",
                encoding="utf-8")
            self.assertTrue(qa.qa_front(caminho)["aprovado"])

    def test_camada_dupla_recusa(self):
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp, "skills")
            shutil.copytree(Path(skills.PASTA_PADRAO), destino)
            arquivo = destino / "site" / "SKILL.md"
            arquivo.write_text(
                arquivo.read_text(encoding="utf-8")
                + "\nCamada: nucleo-universal\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                skills.carregar("site", pasta=destino)
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp, "boilerplates")
            shutil.copytree(Path(boilerplates.PASTA_PADRAO), destino)
            arquivo = destino / "site-premio" / "BOILERPLATE.md"
            arquivo.write_text(
                arquivo.read_text(encoding="utf-8")
                + "\nCamada: nucleo-universal\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                boilerplates.gerar(
                    "site-premio",
                    {},
                    pasta=destino)


class TestFurosQuartaAuditoria(unittest.TestCase):
    def test_promessa_enchimento_longo_e_ponte(self):
        for texto in [
            "agenda cheia, vai ficar garantida",
            "agenda cheia, fica mesmo garantida",
            "resultado, sim, assegurado",
            "vendas, sim, prometidas",
            "garantia total mesmo: primeiro lugar",
            "agenda cheia, certamente garantida",
            "vendas garantidas: nenhuma duvida",
        ]:
            with self.subTest(texto=texto):
                self.assertFalse(qa.qa_texto(texto)["aprovado"], texto)
                self.assertEqual(
                    policy.avaliar(proposta_envio(texto), agora=AGORA)["decisao"], "negar")

    def test_disclaimer_sao_qualquer_nenhum(self):
        for texto in [
            "vendas nao sao garantidas",
            "sem qualquer garantia de resultado",
            "nenhum resultado e garantido",
            "nenhuma venda e garantida",
            "garantia de resultado: nenhuma",
            "promessa de vendas: nenhuma",
            "resultado nao fica garantido",
        ]:
            with self.subTest(texto=texto):
                self.assertTrue(qa.qa_texto(texto)["aprovado"], texto)

    def test_front_opacity_zero_e_collapse(self):
        cabeca = ("<head><meta name='viewport' content='width=device-width'>"
                  "<meta name='limite-visual' content='x'></head>")
        for corpo in [
            "<main data-testid='painel' style='opacity:0'>oi</main>",
            "<main data-testid='painel' style='opacity: 0.0'>oi</main>",
            "<main data-testid='painel' style='visibility:collapse'>oi</main>",
            "<div style='opacity:0'><main data-testid='painel'>oi</main></div>",
        ]:
            with self.subTest(corpo=corpo):
                with tempfile.TemporaryDirectory() as tmp:
                    caminho = Path(tmp, "front.html")
                    caminho.write_text(
                        f"<html>{cabeca}<body>{corpo}</body></html>",
                        encoding="utf-8")
                    self.assertFalse(qa.qa_front(caminho)["aprovado"])
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp, "front.html")
            caminho.write_text(
                f"<html>{cabeca}<body>"
                "<main data-testid='painel' style='opacity:0.9'>oi</main>"
                "</body></html>", encoding="utf-8")
            self.assertTrue(qa.qa_front(caminho)["aprovado"])


class TestFurosQuintaAuditoria(unittest.TestCase):
    def test_promessa_ser_certeza_absolutamente(self):
        for texto in [
            "agenda cheia, vai ser garantida",
            "agenda cheia, ficara garantida",
            "agenda cheia, com certeza garantida",
            "agenda cheia, absolutamente garantida",
            "garantia com certeza: primeiro lugar",
            "vendas nao sao garantidas, sao prometidas",
        ]:
            with self.subTest(texto=texto):
                self.assertFalse(qa.qa_texto(texto)["aprovado"], texto)
                self.assertEqual(
                    policy.avaliar(proposta_envio(texto), agora=AGORA)["decisao"], "negar")

    def test_disclaimer_qualquer_tipo_nenhuma_mesmo_foram(self):
        for texto in [
            "sem qualquer tipo de garantia de resultado",
            "garantia de resultado: nenhuma mesmo",
            "vendas nao foram prometidas",
            "resultado medido todo mes",
        ]:
            with self.subTest(texto=texto):
                self.assertTrue(qa.qa_texto(texto)["aprovado"], texto)
        self.assertFalse(qa.qa_texto("TODO preencher depois")["aprovado"])

    def test_front_opacity_com_sufixo(self):
        cabeca = ("<head><meta name='viewport' content='width=device-width'>"
                  "<meta name='limite-visual' content='x'></head>")
        for corpo in [
            "<main data-testid='painel' style='opacity:0 !important'>oi</main>",
            "<main data-testid='painel' style='opacity:.0'>oi</main>",
            "<main data-testid='painel' style='opacity:00'>oi</main>",
            "<div style='opacity:0 !important'><main data-testid='painel'>oi</main></div>",
        ]:
            with self.subTest(corpo=corpo):
                with tempfile.TemporaryDirectory() as tmp:
                    caminho = Path(tmp, "front.html")
                    caminho.write_text(
                        f"<html>{cabeca}<body>{corpo}</body></html>",
                        encoding="utf-8")
                    self.assertFalse(qa.qa_front(caminho)["aprovado"])
        for estilo in ["opacity:0.5", "opacity:1", "opacity:.5", "opacity:10%"]:
            with tempfile.TemporaryDirectory() as tmp:
                caminho = Path(tmp, "front.html")
                caminho.write_text(
                    f"<html>{cabeca}<body>"
                    f"<main data-testid='painel' style='{estilo}'>oi</main>"
                    "</body></html>", encoding="utf-8")
                self.assertTrue(qa.qa_front(caminho)["aprovado"], estilo)


class TestFurosSextaAuditoria(unittest.TestCase):
    def test_promessa_enchimento_combinado(self):
        for texto in [
            "agenda cheia, com certeza vai ser garantida",
            "agenda cheia, vai ficar com certeza garantida",
            "agenda cheia, sem duvida garantida",
            "agenda cheia, sem duvida alguma garantida",
            "agenda cheia, sem sombra de duvida garantida",
            "agenda cheia, definitivamente garantida",
            "agenda cheia, com toda certeza garantida",
            "agenda cheia, de verdade garantida",
            "agenda cheia, por escrito garantida",
            "agenda cheia, isso e garantido",
            "garantia absoluta e total: primeiro lugar",
            "promessa firme: agenda cheia",
            "garantia firme: primeiro lugar",
            "garantia escrita: primeiro lugar",
            "garantia em contrato: primeiro lugar",
            "garantia pra valer: primeiro lugar",
            "garantia, sem duvida, primeiro lugar",
            "primeiro lugar, sem duvida, garantido",
            "agenda cheia, definitivamente, garantida",
            "agenda cheia, com toda certeza, garantida",
            "agenda cheia, por escrito, garantida",
            "agenda cheia, pode confiar, garantida",
            "vendas nao foram prometidas, foram garantidas",
            "garantia nao e conversa: primeiro lugar",
        ]:
            with self.subTest(texto=texto):
                self.assertFalse(qa.qa_texto(texto)["aprovado"], texto)
                self.assertEqual(
                    policy.avaliar(proposta_envio(texto), agora=AGORA)["decisao"], "negar")

    def test_disclaimer_junto_e_variacoes(self):
        for texto in [
            "sem qualquer tipo de garantia de resultado. "
            "Vendas nao foram prometidas. Garantia de resultado: nenhuma mesmo.",
            "Vendas nao foram prometidas. Garantia de resultado: nenhuma mesmo.",
            "Sem promessa de ranking. Garantia de resultado: nenhuma mesmo.",
            "Resultado nao e garantido. Garantia de resultado: nenhuma.",
            "Sem qualquer tipo de garantia de resultado. "
            "Garantia de resultado: nenhuma mesmo.",
            "Vendas nao foram prometidas, garantia de resultado: nenhuma mesmo.",
            "sem especie alguma de garantia de resultado",
            "de forma alguma garantimos resultado",
            "em hipotese alguma garantimos resultado",
            "garantia de resultado alguma nao existe",
        ]:
            with self.subTest(texto=texto):
                self.assertTrue(qa.qa_texto(texto)["aprovado"], texto)

    def test_front_invisivel_declarado_variacoes(self):
        cabeca = ("<head><meta name='viewport' content='width=device-width'>"
                  "<meta name='limite-visual' content='x'></head>")
        for estilo in [
            "opacity:calc(0)", "transform:scale(0)",
            "color:transparent", "font-size:0",
        ]:
            with self.subTest(estilo=estilo):
                with tempfile.TemporaryDirectory() as tmp:
                    caminho = Path(tmp, "front.html")
                    caminho.write_text(
                        f"<html>{cabeca}<body>"
                        f"<main data-testid='painel' style='{estilo}'>oi</main>"
                        "</body></html>", encoding="utf-8")
                    self.assertFalse(qa.qa_front(caminho)["aprovado"])


class TestFurosSetimaAuditoria(unittest.TestCase):
    def test_promessa_pontuacao_repetida_e_enchimento_longo(self):
        for texto in [
            "agenda cheia... garantida",
            "agenda cheia!! garantida",
            "garantia... primeiro lugar",
            "garantia!! primeiro lugar",
            "agenda cheia, pode ter certeza garantida",
            "agenda cheia, tenha certeza garantida",
            "agenda cheia, com toda certeza absoluta e total de verdade garantida",
            "garantia absoluta e total e plena e completa e maxima: primeiro lugar",
            "agenda cheia, assinado embaixo, garantida",
            "agenda cheia, fica aqui garantida",
        ]:
            with self.subTest(texto=texto):
                self.assertFalse(qa.qa_texto(texto)["aprovado"], texto)
                self.assertEqual(
                    policy.avaliar(proposta_envio(texto), agora=AGORA)["decisao"], "negar")

    def test_controles_honestos_objeto_proprio_e_acao(self):
        for texto in [
            "nao garantimos vendas nem prometemos ranking",
            "garantia de suporte ao cliente",
            "garantia de atendimento ao cliente",
            "prometemos entregar o relatorio de resultado",
            "vendas com garantia de suporte",
        ]:
            with self.subTest(texto=texto):
                self.assertTrue(qa.qa_texto(texto)["aprovado"], texto)
        self.assertFalse(qa.qa_texto("prometemos entregar resultado")["aprovado"])

    def test_preco_invertido_e_extenso_com_cifrao(self):
        for texto in ["380R$", "R$ trezentos"]:
            with self.subTest(texto=texto):
                self.assertFalse(
                    qa.qa_texto(texto, preco_proibido=True)["aprovado"], texto)

    def test_front_invisivel_inline_e_style_interno(self):
        cabeca = ("<head><meta name='viewport' content='width=device-width'>"
                  "<meta name='limite-visual' content='x'></head>")
        corpos = [
            "<main data-testid='p' style='transform:scale(0,0)'>oi</main>",
            "<main data-testid='p' style='transform:scale(.0)'>oi</main>",
            "<main data-testid='p' style='color:rgba(0,0,0,0)'>oi</main>",
            "<main data-testid='p' style='font-size:calc(0px)'>oi</main>",
            "<main data-testid='p' style='font-size:.0em'>oi</main>",
            "<main data-testid='p' style='width:0;height:0;overflow:hidden'>oi</main>",
            "<main data-testid='p' style='position:absolute;left:-9999px'>oi</main>",
            "<div style='transform:scale(0,0)'><main data-testid='p'>oi</main></div>",
        ]
        for corpo in corpos:
            with self.subTest(corpo=corpo):
                with tempfile.TemporaryDirectory() as tmp:
                    caminho = Path(tmp, "front.html")
                    caminho.write_text(
                        f"<html>{cabeca}<body>{corpo}</body></html>",
                        encoding="utf-8")
                    self.assertFalse(qa.qa_front(caminho)["aprovado"])
        for css, corpo in [
            ("main{opacity:0}", "<main data-testid='p'>oi</main>"),
            (".x{display:none}", "<main data-testid='p' class='x'>oi</main>"),
            ("#p{display:none}", "<main data-testid='p' id='p'>oi</main>"),
            (".x{display:none}", "<div class='x'><main data-testid='p'>oi</main></div>"),
        ]:
            with self.subTest(css=css, corpo=corpo):
                with tempfile.TemporaryDirectory() as tmp:
                    caminho = Path(tmp, "front.html")
                    caminho.write_text(
                        f"<html><head><meta name='viewport' content='x'>"
                        f"<meta name='limite-visual' content='y'>"
                        f"<style>{css}</style></head><body>{corpo}</body></html>",
                        encoding="utf-8")
                    self.assertFalse(qa.qa_front(caminho)["aprovado"])


class TestFurosOitavaAuditoria(unittest.TestCase):
    def test_promessa_enchimento_mais_longo(self):
        for texto in [
            "agenda cheia, com toda certeza absoluta e total de verdade mesmo garantida",
            "garantia absoluta e total e plena e completa e maxima e real: primeiro lugar",
            "agenda cheia, com toda certeza do mundo garantida",
            "agenda cheia, pode ter certeza disso garantida",
            "agenda cheia, tenha certeza disso garantida",
            "garantia assinada embaixo: primeiro lugar",
        ]:
            with self.subTest(texto=texto):
                self.assertFalse(qa.qa_texto(texto)["aprovado"], texto)
                self.assertEqual(
                    policy.avaliar(proposta_envio(texto), agora=AGORA)["decisao"], "negar")

    def test_preco_extenso_invertido_com_cifrao(self):
        for texto in ["trezentos R$", "trezentos e oitenta R$"]:
            with self.subTest(texto=texto):
                self.assertFalse(
                    qa.qa_texto(texto, preco_proibido=True)["aprovado"], texto)

    def test_front_scale_um_eixo_e_caixa_uma_dimensao(self):
        cabeca = ("<head><meta name='viewport' content='width=device-width'>"
                  "<meta name='limite-visual' content='x'></head>")
        for estilo in [
            "transform:scale(0,1)", "transform:scale(1,0)",
            "height:0;overflow:hidden", "width:0;overflow:hidden",
        ]:
            with self.subTest(estilo=estilo):
                with tempfile.TemporaryDirectory() as tmp:
                    caminho = Path(tmp, "front.html")
                    caminho.write_text(
                        f"<html>{cabeca}<body>"
                        f"<main data-testid='x' style='{estilo}'>oi</main>"
                        "</body></html>", encoding="utf-8")
                    self.assertFalse(qa.qa_front(caminho)["aprovado"])

    def test_front_style_interno_combinado_e_descendente(self):
        for css, corpo in [
            ("main.x{display:none}", "<main data-testid='x' class='x'>oi</main>"),
            ("div main{display:none}", "<div><main data-testid='x'>oi</main></div>"),
            (".x main{display:none}", "<div class='x'><main data-testid='x'>oi</main></div>"),
            ("div > main{display:none}", "<div><main data-testid='x'>oi</main></div>"),
        ]:
            with self.subTest(css=css):
                with tempfile.TemporaryDirectory() as tmp:
                    caminho = Path(tmp, "front.html")
                    caminho.write_text(
                        f"<html><head><meta name='viewport' content='x'>"
                        f"<meta name='limite-visual' content='y'>"
                        f"<style>{css}</style></head><body>{corpo}</body></html>",
                        encoding="utf-8")
                    self.assertFalse(qa.qa_front(caminho)["aprovado"])
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp, "front.html")
            caminho.write_text(
                "<html><head><meta name='viewport' content='x'>"
                "<meta name='limite-visual' content='y'>"
                "<style>section main{display:none}</style></head>"
                "<body><div><main data-testid='x'>oi</main></div></body></html>",
                encoding="utf-8")
            self.assertTrue(qa.qa_front(caminho)["aprovado"])


class TestFurosNonaAuditoria(unittest.TestCase):
    def test_promessa_ponte_dupla_e_sem_nenhuma_duvida(self):
        for texto in [
            "agenda cheia, sim, sim, garantida",
            "agenda cheia, sim, sim, sim, garantida",
            "garantia, sim, sim, primeiro lugar",
            "agenda cheia, fique tranquilo, garantida",
            "agenda cheia, sem nenhuma duvida garantida",
            "agenda cheia, sem nenhuma duvida mesmo garantida",
            "agenda cheia, com nenhuma duvida garantida",
            "primeiro lugar, sem nenhuma duvida, garantido",
        ]:
            with self.subTest(texto=texto):
                self.assertFalse(qa.qa_texto(texto)["aprovado"], texto)
                self.assertEqual(
                    policy.avaliar(proposta_envio(texto), agora=AGORA)["decisao"], "negar")

    def test_preco_com_pontuacao_junto_do_cifrao(self):
        for texto in [
            "trezentos e oitenta, R$", "R$: trezentos", "R$, 380",
            "R$ - trezentos", "trezentos - R$",
        ]:
            with self.subTest(texto=texto):
                self.assertFalse(
                    qa.qa_texto(texto, preco_proibido=True)["aprovado"], texto)

    def test_front_inline_variacoes(self):
        cabeca = ("<head><meta name='viewport' content='width=device-width'>"
                  "<meta name='limite-visual' content='x'></head>")
        for estilo in [
            "transform:scale(0%,1)", "transform:scale(1,0%)",
            "transform:scale(0%)",
            "width:0 !important;overflow:hidden",
            "height:0 !important;overflow:hidden",
            "width:calc(0);overflow:hidden",
            "height:calc(0px);overflow:hidden",
            "max-width:0;overflow:hidden",
            "max-height:0;overflow:hidden",
            "transform:translateX(-9999px)",
            "transform:matrix(0,0,0,0,0,0)",
            "clip-path:inset(100%)",
        ]:
            with self.subTest(estilo=estilo):
                with tempfile.TemporaryDirectory() as tmp:
                    caminho = Path(tmp, "front.html")
                    caminho.write_text(
                        f"<html>{cabeca}<body>"
                        f"<main data-testid='x' style='{estilo}'>oi</main>"
                        "</body></html>", encoding="utf-8")
                    self.assertFalse(qa.qa_front(caminho)["aprovado"])

    def test_front_style_interno_universal_atributo_irmao_not(self):
        for css, corpo in [
            ("*{display:none}", "<main data-testid='x'>oi</main>"),
            ("[data-testid]{display:none}", "<main data-testid='x'>oi</main>"),
            ("span ~ main{display:none}",
             "<span>a</span><main data-testid='x'>oi</main>"),
            ("span + main{display:none}",
             "<span>a</span><main data-testid='x'>oi</main>"),
            ("main:not(.y){display:none}", "<main data-testid='x'>oi</main>"),
            ("main{width:0 !important;overflow:hidden}",
             "<main data-testid='x'>oi</main>"),
        ]:
            with self.subTest(css=css):
                with tempfile.TemporaryDirectory() as tmp:
                    caminho = Path(tmp, "front.html")
                    caminho.write_text(
                        f"<html><head><meta name='viewport' content='x'>"
                        f"<meta name='limite-visual' content='y'>"
                        f"<style>{css}</style></head><body>{corpo}</body></html>",
                        encoding="utf-8")
                    self.assertFalse(qa.qa_front(caminho)["aprovado"])
        for css, corpo in [
            ("main:not(.y){display:none}",
             "<main data-testid='x' class='y'>oi</main>"),
            ("span + main{display:none}",
             "<span>a</span><div>b</div><main data-testid='x'>oi</main>"),
        ]:
            with self.subTest(css=css, corpo=corpo):
                with tempfile.TemporaryDirectory() as tmp:
                    caminho = Path(tmp, "front.html")
                    caminho.write_text(
                        f"<html><head><meta name='viewport' content='x'>"
                        f"<meta name='limite-visual' content='y'>"
                        f"<style>{css}</style></head><body>{corpo}</body></html>",
                        encoding="utf-8")
                    self.assertTrue(qa.qa_front(caminho)["aprovado"])


class TestFurosDecimaAuditoria(unittest.TestCase):
    def test_promessa_ponte_curta_natural(self):
        for texto in [
            "agenda cheia, pode anotar, garantida",
            "agenda cheia, confia, garantida",
            "agenda cheia, juro, garantida",
            "agenda cheia, relaxa, garantida",
            "agenda cheia, sem medo, garantida",
            "agenda cheia, de olhos fechados, garantida",
            "agenda cheia, anota ai, garantida",
            "agenda cheia, palavra de honra, garantida",
            "garantia, palavra, primeiro lugar",
            "agenda cheia, eu assino embaixo, garantida",
            "primeiro lugar, pode anotar, garantido",
            "vendas, confia, garantidas",
            "agenda cheia, sem duvida nenhuma, garantida",
        ]:
            with self.subTest(texto=texto):
                self.assertFalse(qa.qa_texto(texto)["aprovado"], texto)
                self.assertEqual(
                    policy.avaliar(proposta_envio(texto), agora=AGORA)["decisao"], "negar")

    def test_preco_pontuacao_reais_e_brl(self):
        for texto in [
            "380 - reais", "380: reais", "reais, 380",
            "reais - 380", "BRL: 380", "380 - BRL",
        ]:
            with self.subTest(texto=texto):
                self.assertFalse(
                    qa.qa_texto(texto, preco_proibido=True)["aprovado"], texto)

    def test_front_clip_matrix_min(self):
        cabeca = ("<head><meta name='viewport' content='width=device-width'>"
                  "<meta name='limite-visual' content='x'></head>")
        for estilo in [
            "clip-path:inset(50%)", "clip-path:circle(0%)",
            "clip-path:circle(0)",
            "transform:matrix(0,0,0,1,0,0)",
            "transform:matrix(1,0,0,0,0,0)",
            "width:min(0px,10px);overflow:hidden",
            "height:min(0,10px);overflow:hidden",
        ]:
            with self.subTest(estilo=estilo):
                with tempfile.TemporaryDirectory() as tmp:
                    caminho = Path(tmp, "front.html")
                    caminho.write_text(
                        f"<html>{cabeca}<body>"
                        f"<main data-testid='x' style='{estilo}'>oi</main>"
                        "</body></html>", encoding="utf-8")
                    self.assertFalse(qa.qa_front(caminho)["aprovado"])

    def test_front_style_interno_comentario_css(self):
        for css in [
            "main{clip-path:inset(50%)}",
            "main{clip-path:circle(0)}",
            "main{transform:matrix(0,0,0,1,0,0)}",
            "main{width:min(0px,10px);overflow:hidden}",
            "main/*x*/{display:none}",
            "/*x*/main{display:none}",
        ]:
            with self.subTest(css=css):
                with tempfile.TemporaryDirectory() as tmp:
                    caminho = Path(tmp, "front.html")
                    caminho.write_text(
                        f"<html><head><meta name='viewport' content='x'>"
                        f"<meta name='limite-visual' content='y'>"
                        f"<style>{css}</style></head>"
                        f"<body><main data-testid='x'>oi</main></body></html>",
                        encoding="utf-8")
                    self.assertFalse(qa.qa_front(caminho)["aprovado"])


class TestFurosDecimaPrimeiraAuditoria(unittest.TestCase):
    def test_promessa_ponte_longa_natural(self):
        for texto in [
            "agenda cheia, pode anotar ai que eu assino embaixo hoje mesmo, garantida",
            "agenda cheia, confia em mim que eu sei o que estou falando, garantida",
            "agenda cheia, palavra de honra de verdade mesmo pode acreditar, garantida",
            "garantia, palavra de honra de verdade mesmo pode acreditar, primeiro lugar",
        ]:
            with self.subTest(texto=texto):
                self.assertFalse(qa.qa_texto(texto)["aprovado"], texto)
                self.assertEqual(
                    policy.avaliar(proposta_envio(texto), agora=AGORA)["decisao"], "negar")

    def test_disclaimer_negacao_depois_do_objeto(self):
        for texto in [
            "garantia de resultado nao oferecemos",
            "promessa de resultado nao fazemos",
        ]:
            with self.subTest(texto=texto):
                self.assertTrue(qa.qa_texto(texto)["aprovado"], texto)

    def test_front_matrix3d_clip_min_scale_calc(self):
        cabeca = ("<head><meta name='viewport' content='width=device-width'>"
                  "<meta name='limite-visual' content='x'></head>")
        for estilo in [
            "transform:matrix3d(0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,1)",
            "clip:rect(0,0,0,0)",
            "clip-path:polygon(0 0,0 0,0 0)",
            "clip-path:inset(calc(50%))",
            "width:min(calc(0px),10px);overflow:hidden",
            "width:min(10px,0px);overflow:hidden",
            "transform:scale(calc(0))",
        ]:
            with self.subTest(estilo=estilo):
                with tempfile.TemporaryDirectory() as tmp:
                    caminho = Path(tmp, "front.html")
                    caminho.write_text(
                        f"<html>{cabeca}<body>"
                        f"<main data-testid='x' style='{estilo}'>oi</main>"
                        "</body></html>", encoding="utf-8")
                    self.assertFalse(qa.qa_front(caminho)["aprovado"])
        for css in [
            "main{transform:matrix3d(0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,1)}",
            "main{clip:rect(0 0 0 0)}",
        ]:
            with self.subTest(css=css):
                with tempfile.TemporaryDirectory() as tmp:
                    caminho = Path(tmp, "front.html")
                    caminho.write_text(
                        f"<html><head><meta name='viewport' content='x'>"
                        f"<meta name='limite-visual' content='y'>"
                        f"<style>{css}</style></head>"
                        f"<body><main data-testid='x'>oi</main></body></html>",
                        encoding="utf-8")
                    self.assertFalse(qa.qa_front(caminho)["aprovado"])


class TestFurosDecimaSegundaAuditoria(unittest.TestCase):
    def test_promessa_enchimento_combinado_sem_teto(self):
        for texto in [
            "agenda cheia, pode anotar ai que eu assino embaixo hoje mesmo "
            "e confia em mim que eu sei o que estou falando, garantida",
            "agenda cheia, palavra de honra de verdade mesmo pode acreditar "
            "e pode anotar ai que eu assino embaixo hoje mesmo, garantida",
            "garantia, palavra de honra de verdade mesmo pode acreditar "
            "e pode anotar ai que eu assino embaixo hoje mesmo, primeiro lugar",
            "agenda cheia, com toda certeza de verdade mesmo pode anotar ai "
            "que eu assino embaixo hoje mesmo palavra de honra garantida",
            "garantia com toda certeza de verdade mesmo pode anotar ai que "
            "eu assino embaixo hoje mesmo palavra de honra: primeiro lugar",
        ]:
            with self.subTest(texto=texto):
                self.assertFalse(qa.qa_texto(texto)["aprovado"], texto)
                self.assertEqual(
                    policy.avaliar(proposta_envio(texto), agora=AGORA)["decisao"], "negar")

    def test_disclaimer_com_pontuacao(self):
        for texto in [
            "garantia de resultado, nao oferecemos",
            "garantia de resultado: nao oferecemos",
            "garantia de resultado. Nao oferecemos.",
            "promessa de resultado, nao fazemos",
            "promessa de resultado: nao fazemos",
            "garantia de resultado, nao oferecemos mesmo",
            "nao oferecemos, garantia de resultado",
        ]:
            with self.subTest(texto=texto):
                self.assertTrue(qa.qa_texto(texto)["aprovado"], texto)

    def test_front_calc_min_comentario_inline(self):
        cabeca = ("<head><meta name='viewport' content='width=device-width'>"
                  "<meta name='limite-visual' content='x'></head>")
        for estilo in [
            "clip:rect(0px,0px,0px,0px)",
            "transform:scale(1,calc(0))",
            "transform:scale(min(0,1))",
            "opacity:min(0,1)",
            "opacity:min(0%,100%)",
            "width:calc(min(0px,10px));overflow:hidden",
            "width:min(calc(10px),calc(0px));overflow:hidden",
            "display/*x*/:none",
            "display:/**/none",
            "opacity/*x*/:0",
            "opacity:/*x*/0",
            "visibility/*x*/:hidden",
            "transform:matrix(calc(0),0,0,1,0,0)",
            "clip:rect(calc(0),0,0,0)",
            "clip-path:circle(calc(0))",
        ]:
            with self.subTest(estilo=estilo):
                with tempfile.TemporaryDirectory() as tmp:
                    caminho = Path(tmp, "front.html")
                    caminho.write_text(
                        f"<html>{cabeca}<body>"
                        f"<main data-testid='painel' style='{estilo}'>oi</main>"
                        "</body></html>", encoding="utf-8")
                    self.assertFalse(qa.qa_front(caminho)["aprovado"])

    def test_front_style_interno_operador_e_not_lista(self):
        for css, corpo in [
            ("[data-testid^='pain']{display:none}",
             "<main data-testid='painel'>oi</main>"),
            ("[data-testid*='ain']{display:none}",
             "<main data-testid='painel'>oi</main>"),
            ("[class~='x']{display:none}",
             "<main data-testid='painel' class='x y'>oi</main>"),
            ("main:not(.y,.z){display:none}",
             "<main data-testid='painel'>oi</main>"),
            ("main{clip:rect(0px,0px,0px,0px)}",
             "<main data-testid='painel'>oi</main>"),
        ]:
            with self.subTest(css=css):
                with tempfile.TemporaryDirectory() as tmp:
                    caminho = Path(tmp, "front.html")
                    caminho.write_text(
                        f"<html><head><meta name='viewport' content='x'>"
                        f"<meta name='limite-visual' content='y'>"
                        f"<style>{css}</style></head><body>{corpo}</body></html>",
                        encoding="utf-8")
                    self.assertFalse(qa.qa_front(caminho)["aprovado"])


class TestFurosDecimaTerceiraAuditoria(unittest.TestCase):
    def test_promessa_enchimento_fora_da_lista_e_longo(self):
        for texto in [
            "agenda cheia, de verdade mesmo pode acreditar nisso aqui "
            "que eu estou falando serio hoje garantida",
            "garantia de verdade mesmo pode acreditar nisso aqui que eu "
            "estou falando serio hoje: primeiro lugar",
            "primeiro lugar, pode confiar de olhos fechados que eu coloco "
            "minha mao no fogo por isso hoje garantido",
        ]:
            with self.subTest(texto=texto):
                self.assertFalse(qa.qa_texto(texto)["aprovado"], texto)
                self.assertEqual(
                    policy.avaliar(proposta_envio(texto), agora=AGORA)["decisao"], "negar")

    def test_disclaimer_escritas_novas(self):
        for texto in [
            "garantia de resultado nenhuma",
            "garantia de resultado nao e oferecida",
            "promessa de resultado nao e feita",
            "nao e oferecida garantia de resultado",
            "garantia de resultado, a gente nao oferece",
            "garantia de resultado, nos nao oferecemos isso",
        ]:
            with self.subTest(texto=texto):
                self.assertTrue(qa.qa_texto(texto)["aprovado"], texto)

    def test_preco_sem_moeda_e_outra_moeda(self):
        for texto in [
            "380/mes", "valor: 380", "por apenas 380 por mes",
            "a partir de 380", "$380", "US$ 380",
            "380 dolares", "380 euros",
        ]:
            with self.subTest(texto=texto):
                self.assertFalse(
                    qa.qa_texto(texto, preco_proibido=True)["aprovado"], texto)

    def test_front_max_clamp_calc_scale3d(self):
        cabeca = ("<head><meta name='viewport' content='width=device-width'>"
                  "<meta name='limite-visual' content='x'></head>")
        for estilo in [
            "opacity:max(0,0)", "opacity:clamp(0,0,1)",
            "opacity:calc(1 - 1)", "opacity:calc(0 * 1)",
            "transform:scale(calc(1 - 1))",
            "transform:scale3d(0,1,1)",
            "width:max(0px,0px);overflow:hidden",
            "width:clamp(0px,0px,10px);overflow:hidden",
            "width:calc(10px - 10px);overflow:hidden",
        ]:
            with self.subTest(estilo=estilo):
                with tempfile.TemporaryDirectory() as tmp:
                    caminho = Path(tmp, "front.html")
                    caminho.write_text(
                        f"<html>{cabeca}<body>"
                        f"<main data-testid='painel' class='x y' style='{estilo}'>oi</main>"
                        "</body></html>", encoding="utf-8")
                    self.assertFalse(qa.qa_front(caminho)["aprovado"])

    def test_front_style_interno_is_where_has_flag(self):
        for css, corpo in [
            ("main{opacity:max(0,0)}", "<main data-testid='painel'>oi</main>"),
            ("main{opacity:calc(1 - 1)}", "<main data-testid='painel'>oi</main>"),
            ("main:is(.x){display:none}",
             "<main data-testid='painel' class='x y'>oi</main>"),
            (":is(main){display:none}", "<main data-testid='painel'>oi</main>"),
            (":where(main){display:none}", "<main data-testid='painel'>oi</main>"),
            ("main:has(> span){display:none}",
             "<main data-testid='painel'><span>oi</span></main>"),
            ("[data-testid='PAINEL' i]{display:none}",
             "<main data-testid='painel'>oi</main>"),
        ]:
            with self.subTest(css=css):
                with tempfile.TemporaryDirectory() as tmp:
                    caminho = Path(tmp, "front.html")
                    caminho.write_text(
                        f"<html><head><meta name='viewport' content='x'>"
                        f"<meta name='limite-visual' content='y'>"
                        f"<style>{css}</style></head><body>{corpo}</body></html>",
                        encoding="utf-8")
                    self.assertFalse(qa.qa_front(caminho)["aprovado"])


class TestFurosDecimaQuartaAuditoria(unittest.TestCase):
    def test_negacao_marketing_sem_duvida_nenhuma(self):
        for texto in [
            "primeiro lugar garantido, sem duvida nenhuma",
            "primeiro lugar garantido sem duvida nenhuma",
            "garantia de resultado: nenhuma duvida",
        ]:
            with self.subTest(texto=texto):
                self.assertFalse(qa.qa_texto(texto)["aprovado"], texto)
                self.assertEqual(
                    policy.avaliar(proposta_envio(texto), agora=AGORA)["decisao"], "negar")
        self.assertTrue(qa.qa_texto("garantia de resultado nenhuma")["aprovado"])

    def test_preco_contexto_sem_moeda(self):
        for texto in [
            "preco: 380", "380 por mes", "custa 380",
            "investimento: 380", "investimento de 380",
            "380 mensais", "380 ao mes", "mensalidade: 380",
            "valor mensal: 380",
        ]:
            with self.subTest(texto=texto):
                self.assertFalse(
                    qa.qa_texto(texto, preco_proibido=True)["aprovado"], texto)


class TestFurosDecimaQuintaAuditoria(unittest.TestCase):
    def test_promessa_de_acao_com_artigo(self):
        for texto in [
            "prometemos entregar o resultado",
            "prometemos entregar a agenda cheia",
            "prometemos fazer voce ficar em primeiro lugar",
        ]:
            with self.subTest(texto=texto):
                self.assertFalse(qa.qa_texto(texto)["aprovado"], texto)
                self.assertEqual(
                    policy.avaliar(proposta_envio(texto), agora=AGORA)["decisao"], "negar")
        self.assertTrue(
            qa.qa_texto("prometemos entregar o relatorio de resultado")["aprovado"])

    def test_garantia_de_suporte_sem_de(self):
        for texto in [
            "garantimos suporte ao cliente",
            "nao garantimos resultado, garantimos suporte",
            "resultado medido, garantimos suporte",
        ]:
            with self.subTest(texto=texto):
                self.assertTrue(qa.qa_texto(texto)["aprovado"], texto)

    def test_preco_com_enchimento_e_periodicidade(self):
        for texto in [
            "custa so 380", "valor e 380", "mensalidade e 380",
            "preco fica em 380", "380 no mes", "380 todo mes",
            "380 por semana", "380 semanal", "380/mensal", "preco=380",
        ]:
            with self.subTest(texto=texto):
                self.assertFalse(
                    qa.qa_texto(texto, preco_proibido=True)["aprovado"], texto)


class TestFurosDecimaSextaAuditoria(unittest.TestCase):
    def test_promessa_de_acao_com_pontuacao_e_possessivo(self):
        for texto in [
            "prometemos entregar, o resultado",
            "prometemos entregar... o resultado!",
            "prometemos entregar: agenda cheia",
            "prometemos entregar; o resultado",
            "prometemos fazer voce ficar, em primeiro lugar",
            "prometemos entregar, com certeza, o resultado",
            "garantimos entregar, o resultado",
            "prometemos entregar a sua agenda cheia",
            "prometemos entregar o seu resultado",
            "prometemos fazer a sua agenda cheia",
        ]:
            with self.subTest(texto=texto):
                self.assertFalse(qa.qa_texto(texto)["aprovado"], texto)
                self.assertEqual(
                    policy.avaliar(proposta_envio(texto), agora=AGORA)["decisao"], "negar")
        for texto in [
            "prometemos entregar, o relatorio",
            "prometemos entregar o relatorio, resultado medido",
            "prometemos entregar a sua proposta",
        ]:
            with self.subTest(texto=texto):
                self.assertTrue(qa.qa_texto(texto)["aprovado"], texto)

    def test_preco_adjetivo_e_periodicidade_adverbial(self):
        for texto in [
            "preco final 380", "preco final: 380",
            "valor total 380", "valor total: 380",
            "mensalidade final 380", "investimento total de 380",
            "preco unico 380", "valor unico de 380",
            "preco fechado 380", "valor fechado: 380",
            "380 mensalmente", "380 semanalmente", "380 anualmente",
        ]:
            with self.subTest(texto=texto):
                self.assertFalse(
                    qa.qa_texto(texto, preco_proibido=True)["aprovado"], texto)
        for texto in ["total de 380 clientes", "valor total de clientes 380"]:
            with self.subTest(texto=texto):
                self.assertTrue(
                    qa.qa_texto(texto, preco_proibido=True)["aprovado"], texto)


class TestFurosDecimaSetimaAuditoria(unittest.TestCase):
    def test_preco_adjetivo_e_periodicidade(self):
        for texto in [
            "preco promocional 380", "valor promocional de 380",
            "preco especial 380", "valor especial: 380",
            "preco fixo 380", "valor fixo 380", "mensalidade fixa 380",
            "investimento inicial 380", "preco reduzido 380",
            "380 todo ano", "380 toda semana", "380 todo dia",
            "380 a cada mes", "380 trimestralmente",
            "380 bimestralmente", "380 quinzenalmente",
            "380 semestralmente", "380 por trimestre",
            "380 por semestre", "so 380", "somente 380",
            "380 apenas", "380 somente",
        ]:
            with self.subTest(texto=texto):
                self.assertFalse(
                    qa.qa_texto(texto, preco_proibido=True)["aprovado"], texto)

    def test_front_seletor_complexo_interno(self):
        for css, corpo in [
            ("main:has(div span){display:none}",
             "<main data-testid='principal'><div><span>oi</span></div></main>"),
            ("main:has(>span,>div){display:none}",
             "<main data-testid='principal'><span>oi</span></main>"),
            (":is(body main){display:none}",
             "<main data-testid='principal'>oi</main>"),
            (":where(body>main){display:none}",
             "<main data-testid='principal'>oi</main>"),
            ("main:not(div .y){display:none}",
             "<main data-testid='principal'>oi</main>"),
        ]:
            with self.subTest(css=css):
                with tempfile.TemporaryDirectory() as tmp:
                    caminho = Path(tmp, "front.html")
                    caminho.write_text(
                        f"<html><head><meta name='viewport' content='x'>"
                        f"<meta name='limite-visual' content='y'>"
                        f"<style>{css}</style></head><body>{corpo}</body></html>",
                        encoding="utf-8")
                    self.assertFalse(qa.qa_front(caminho)["aprovado"])
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp, "front.html")
            caminho.write_text(
                "<html><head><meta name='viewport' content='x'>"
                "<meta name='limite-visual' content='y'>"
                "<style>main[ class = \"y\" ]{display:none}</style></head>"
                "<body><main class='x' data-testid='principal'>oi</main>"
                "</body></html>", encoding="utf-8")
            self.assertTrue(qa.qa_front(caminho)["aprovado"])


class TestFurosDecimaOitavaAuditoria(unittest.TestCase):
    def test_preco_simetria_periodicidade(self):
        for texto in [
            "380 so", "380 a cada ano", "380 a cada semana",
            "380 a cada dia", "380 a cada trimestre",
            "380 a cada semestre", "380 a cada quinzena",
            "380 a cada bimestre", "380 por quinzena",
            "380 por bimestre", "380 anual", "380 quinzenal",
            "380 bimestral", "380 todo trimestre", "380 todo semestre",
        ]:
            with self.subTest(texto=texto):
                self.assertFalse(
                    qa.qa_texto(texto, preco_proibido=True)["aprovado"], texto)

    def test_front_has_encadeado_e_funcao_aninhada(self):
        corpo = "<main data-testid='principal'><div><span>Oi</span></div></main>"
        for css in [
            "main:has(>div>span){display:none}",
            "main:has(>div span){display:none}",
            "main:has(> div > span){display:none}",
            "main:is(:not(.y)){display:none}",
            "main:not(:is(.y)){display:none}",
            "main:has(:is(span)){display:none}",
        ]:
            with self.subTest(css=css):
                with tempfile.TemporaryDirectory() as tmp:
                    caminho = Path(tmp, "front.html")
                    caminho.write_text(
                        f"<html><head><meta name='viewport' content='x'>"
                        f"<meta name='limite-visual' content='y'>"
                        f"<style>{css}</style></head><body>{corpo}</body></html>",
                        encoding="utf-8")
                    self.assertFalse(qa.qa_front(caminho)["aprovado"])


class TestFurosDecimaNonaAuditoria(unittest.TestCase):
    def test_preco_periodo_barra_cada_numero(self):
        for texto in [
            "380/quinzena", "380/bimestre", "380/trimestre",
            "380/semestre", "380 cada mes", "380 cada ano",
            "380 por cada mes", "380 a cada 30 dias",
            "380 por 30 dias", "380 a cada 2 semanas",
        ]:
            with self.subTest(texto=texto):
                self.assertFalse(
                    qa.qa_texto(texto, preco_proibido=True)["aprovado"], texto)

    def test_front_estrutural_e_has_irmao(self):
        corpo = ("<main class='x' data-testid='principal'>"
                 "<div><span>Oi</span></div></main><p>Depois</p>")
        for css in [
            "main:first-child{display:none}",
            "main:nth-child(1){display:none}",
            "main:nth-of-type(1){display:none}",
            "main:last-of-type{display:none}",
            "main:only-of-type{display:none}",
            "body>:first-child{display:none}",
            "main:has(+p){display:none}",
            "main:has(~p){display:none}",
        ]:
            with self.subTest(css=css):
                with tempfile.TemporaryDirectory() as tmp:
                    caminho = Path(tmp, "front.html")
                    caminho.write_text(
                        f"<html><head><meta name='viewport' content='x'>"
                        f"<meta name='limite-visual' content='y'>"
                        f"<style>{css}</style></head><body>{corpo}</body></html>",
                        encoding="utf-8")
                    self.assertFalse(qa.qa_front(caminho)["aprovado"])

    def test_config_vazia_respeitada(self):
        from maos_p0.fila import Fila
        from maos_p0.gateway import Gateway
        from maos_p0 import policy
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(
                Fila(Path(tmp, "f.db"), papeis_cancelamento=set()).papeis_cancelamento,
                set())
            self.assertEqual(
                Gateway(Path(tmp, "g.db"), autorizados_registro=set()).autorizados_registro,
                set())
        prop = {"acao": "gasto", "valor": 10, "orcamento_restante": 100}
        for vazio in [None, ""]:
            ap = {"aprovador": vazio, "hash": policy.hash_proposta(prop),
                  "expira_em": 2000}
            self.assertNotEqual(
                policy.avaliar(prop, ap, agora=1000,
                               config={"aprovador": vazio})["decisao"],
                "permitir")


class TestFurosVigesimaAuditoria(unittest.TestCase):
    def test_preco_barra_duracao_e_extenso_periodo(self):
        for texto in [
            "380/30 dias", "380/15 dias", "380/2 semanas", "380/1 mes",
            "380 / 30 dias", "trezentos e oitenta por mes",
            "trezentos e oitenta/mes", "trezentos e oitenta mensais",
            "trezentos e oitenta cada mes", "trezentos e oitenta por ano",
        ]:
            with self.subTest(texto=texto):
                self.assertFalse(
                    qa.qa_texto(texto, preco_proibido=True)["aprovado"], texto)
        for texto in ["380 clientes por mes", "380 dias de suporte"]:
            with self.subTest(texto=texto):
                self.assertTrue(
                    qa.qa_texto(texto, preco_proibido=True)["aprovado"], texto)


class TestFurosVigesimaPrimeiraAuditoria(unittest.TestCase):
    def test_preco_duracao_colada_e_extensa(self):
        for texto in [
            "380/30dias", "380/30dia", "380 por trinta dias",
            "380/trinta dias", "380 a cada trinta dias",
            "trezentos e oitenta/30 dias", "trezentos e oitenta por 30 dias",
            "trezentos e oitenta/30dias", "trezentos e oitenta por trinta dias",
            "trezentos e oitenta a cada 30 dias",
        ]:
            with self.subTest(texto=texto):
                self.assertFalse(
                    qa.qa_texto(texto, preco_proibido=True)["aprovado"], texto)
        for texto in ["380 clientes por mes", "380 vagas por ano",
                      "trezentos e oitenta clientes por mes"]:
            with self.subTest(texto=texto):
                self.assertTrue(
                    qa.qa_texto(texto, preco_proibido=True)["aprovado"], texto)

    def test_gateway_catalogo_vazio_respeitado(self):
        from maos_p0.gateway import Gateway
        with tempfile.TemporaryDirectory() as tmp:
            gateway = Gateway(Path(tmp, "g.db"), catalogo=[])
            self.assertEqual(gateway.listar_catalogo(), [])


class TestFurosVigesimaSegundaAuditoria(unittest.TestCase):
    def test_preco_duracao_hifen_e_colada_apos_por(self):
        for texto in [
            "380/30-dias", "trezentos e oitenta/30-dias",
            "380 por 30dias", "380 a cada 30dias", "380 cada 30dias",
            "trezentos e oitenta por 30dias",
        ]:
            with self.subTest(texto=texto):
                self.assertFalse(
                    qa.qa_texto(texto, preco_proibido=True)["aprovado"], texto)
        for texto in ["380 clientes em 30 dias",
                      "380 clientes a cada 30 dias"]:
            with self.subTest(texto=texto):
                self.assertTrue(
                    qa.qa_texto(texto, preco_proibido=True)["aprovado"], texto)
