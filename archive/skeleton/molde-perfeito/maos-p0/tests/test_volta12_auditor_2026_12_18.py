"""Frente A volta 12, auditor 5 sim 5 parcial, 18/12/2026.

Identidade truncamento com cara de sufixo completo Nasciment,
Carval, Carva, Cardos, Cardo, Barbos e Barbo nao prova diferente
de Nascimento, Carvalho, Cardoso e Barbosa, esqueleto curto de
duas consoantes com vogal Fra, Fro, Rga, Rgo, Lva e Lvo relaciona
com Ferreira, Rodrigues e Oliveira, email colado bibivalca,
valcabibi, nascimentbibi e bibinasciment, substring colada nas
duas ordens, relaciona com Cavalcante e Nascimento. Wake e
contorno idioma en leak, pt scam, en hack, nl pix, spam, virus e
worm acorda e sobe, idioma so com codigo ou subtag provada,
script e regiao validos na estrutura, token grave nunca benigno.
Falso positivo simetrico: idioma guarani, tupi, crioulo,
papiamento, asturiano, aragones, tetum, mirandes, grn, ast, arg,
tet, pap, mwl, espanhol latino americano, alemao austriaco,
ingles australiano, portugues angolano, portugues mocambicano,
frances belga e italiano suico dorme e fica medio por regra ISO
completa, fonte meta developers, facebook developers, instagram
api, threads api, meta pixel, facebook pixel, facebook
marketplace, instagram shopping, meta ai, linkedin company e
pinterest business aprova com distinta de verdade e familia
correta, plantao sem qualquer urgencia, de jeito nenhum urgente,
somente informativo, not time sensitive, no hurry, when you can,
tranquilo sem pressa, aguarda substituto e nenhuma pressa
substituto cai no substituto, impacto quadro, fluxograma, guia,
tutorial, inventario, modelo, template e formulario interno da
equipe e atualizar cadastro interno da equipe libera, wake e
contorno base higienizacao, treinamento, planejamento,
levantamento, inspecao, fechamento, etiquetagem, digitacao,
checagem, catalogacao, abertura e varredura com rotina, semanal
ou mensal dorme e fica medio. Contrato substituido nesta volta:
amostra do auditor cresce de 234 para 322 com os legitimos
nomeados, total antigo atualizado nos testes anteriores.
"""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

from maos_p0 import fabrica

REGISTRO = {"fonte": "crm datastorm",
            "ids": ["p-maria", "p-joao", "p-ana", "p-x", "p-y"]}


def pessoa(nome, id_registrado, email=None, registro=REGISTRO, **extra):
    identidade = {"nome": nome, "id_registrado": id_registrado,
                  "fonte_registro": "crm datastorm",
                  "registro": registro}
    if email:
        identidade["email"] = email
    identidade.update(extra)
    return identidade


MARIA = pessoa("Maria Souza", "p-maria", "redigido@example.com")
JOAO = pessoa("Joao Lima", "p-joao", "redigido@example.com")
ANA = pessoa("Ana Reis", "p-ana", "redigido@example.com")


def peca_criada(auto):
    peca = None
    for _ in range(3):
        peca = auto.registrar_problema(
            "tracking", "evento some", impacto="operacao")["peca_criada"]
    return peca


def promover_com(auditor, criador, aprovador):
    auto = fabrica.Autocriacao()
    peca = peca_criada(auto)
    return auto.promover(
        peca["id"], teste_ok=True, auditor=auditor, criador=criador,
        depois={"erros": 0},
        aprovacao={"aprovado": True, "registro": "ata",
                   "aprovador": aprovador})


def carregar_script(destino, nome):
    caminho = destino / "scripts" / f"{nome}.py"
    spec = importlib.util.spec_from_file_location(nome + "_volta12",
                                                  caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class IdentidadeTruncamentoVolta12Test(unittest.TestCase):
    CASOS = [("Nasciment", "Nascimento"), ("Carval", "Carvalho"),
             ("Carva", "Carvalho"), ("Cardos", "Cardoso"),
             ("Cardo", "Cardoso"), ("Barbos", "Barbosa"),
             ("Barbo", "Barbosa"), ("Fra", "Ferreira"),
             ("Fro", "Ferreira"), ("Rga", "Rodrigues"),
             ("Rgo", "Rodrigues"), ("Lva", "Oliveira"),
             ("Lvo", "Oliveira")]

    def test_truncamento_e_esqueleto_curto_relaciona(self):
        for sobrenome, completo in self.CASOS:
            completa = pessoa(f"Maria {completo}", "p-maria")
            contraditorio = pessoa(f"Carlos {sobrenome}", "p-x")
            self.assertTrue(
                fabrica._sobrenome_relacionado(sobrenome, completo),
                sobrenome)
            self.assertFalse(
                fabrica._sobrenome_completo_distinto(
                    sobrenome, completo), sobrenome)
            self.assertTrue(
                fabrica._mesma_pessoa(contraditorio, completa),
                sobrenome)
            self.assertFalse(
                promover_com(completa, JOAO, contraditorio)["promovida"],
                sobrenome)
            with self.assertRaises(ValueError, msg=sobrenome):
                fabrica.Plantao(
                    completa, contraditorio, "08h as 21h", "bastao")

    def test_email_colado_substring_duas_ordens(self):
        for email, completo in [
                ("redigido@example.com", "Cavalcante"),
                ("redigido@example.com", "Cavalcante"),
                ("redigido@example.com", "Nascimento"),
                ("redigido@example.com", "Nascimento")]:
            completa = pessoa(f"Maria {completo}", "p-maria")
            contraditorio = pessoa("Outra Pessoa", "p-x", email)
            self.assertTrue(
                fabrica._mesma_pessoa(contraditorio, completa), email)
            self.assertFalse(
                promover_com(completa, JOAO, contraditorio)["promovida"],
                email)

    def test_registro_duplicado_truncamento_reprova(self):
        for nome, completo, email in [
                ("Carlos Nasciment", "Nascimento", None),
                ("Carlos Carval", "Carvalho", None),
                ("Carlos Fra", "Ferreira", None),
                ("Outra Pessoa", "Cavalcante",
                 "redigido@example.com"),
                ("Outra Pessoa", "Nascimento",
                 "redigido@example.com")]:
            entrada = {"nome": nome, "id_registrado": "p-joao"}
            if email:
                entrada["email"] = email
            registro = {"fonte": "crm datastorm", "pessoas": [
                {"nome": f"Maria {completo}",
                 "id_registrado": "p-maria",
                 "email": "redigido@example.com"},
                entrada]}
            self.assertIsNone(fabrica._registro_local_ids(registro),
                              str(registro))

    def test_distinto_real_segue_liberando(self):
        for a, b in [("braga", "braganca"), ("costa", "costela"),
                     ("martins", "martinho"),
                     ("ferreira", "ferreiro"), ("moura", "mourao"),
                     ("barros", "barroso"), ("silva", "silveira"),
                     ("leite", "leiteiro"), ("fraga", "fragata")]:
            self.assertFalse(
                fabrica._sobrenome_relacionado(a, b), f"{a} x {b}")
            self.assertTrue(
                fabrica._sobrenome_completo_distinto(a, b),
                f"{a} x {b}")
        distinto = pessoa("Carlos Braganca", "p-x")
        completa = pessoa("Maria Braga", "p-maria")
        self.assertTrue(
            promover_com(completa, JOAO, distinto)["promovida"])
        plantao = fabrica.Plantao(
            completa, distinto, "08h as 21h", "bastao")
        self.assertEqual(plantao.substituto, "Carlos Braganca")


class WakeIdiomaGraveVolta12Test(unittest.TestCase):
    GRAVES = ["en leak", "pt scam", "en hack", "nl pix", "spam",
              "virus", "worm", "pix", "en malware", "pt phishing",
              "en-US-leak", "pt-BR-scam",
              "portugues scam", "ingles leak"]

    def test_idioma_token_grave_acorda_e_sobe(self):
        for idioma in self.GRAVES:
            evento = {"id": "1", "tipo": "rotina", "idioma": idioma}
            self.assertFalse(fabrica._idioma_benigno(idioma), idioma)
            self.assertTrue(
                fabrica.Wake().processar([evento])["acorda_agente"],
                idioma)
            plano = fabrica.plano_contorno(
                "perfil travado", {"idioma": idioma})
            self.assertEqual(plano["risco"], "alto", idioma)
            self.assertTrue(plano["aprovacao_necessaria"], idioma)

    def test_subtag_invalida_acorda_e_sobe(self):
        # Contrato substituido na volta 14: i-klingon e tag
        # grandfathered provada e dorme, fora desta lista grave.
        # Volta 18: klingon solto dorme por regra unica.
        for idioma in ["xx", "en-XXXX",
                       "en-ZZ", "en-AA", "qaa", "und", "mis",
                       "pt-cmn", "en-usa", "en-x-private",
                       "de-1901-1901", "idioma inventado"]:
            evento = {"id": "1", "tipo": "rotina", "idioma": idioma}
            self.assertTrue(
                fabrica.Wake().processar([evento])["acorda_agente"],
                idioma)
            self.assertEqual(
                fabrica.plano_contorno(
                    "perfil travado", {"idioma": idioma})["risco"],
                "alto", idioma)


class WakeIdiomaIsoVolta12Test(unittest.TestCase):
    IDIOMAS = ["guarani", "tupi", "crioulo", "papiamento",
               "asturiano", "aragones", "tetum", "mirandes",
               "grn", "ast", "arg", "tet", "pap", "mwl",
               "espanhol latino americano", "alemao austriaco",
               "ingles australiano", "portugues angolano",
               "portugues mocambicano", "frances belga",
               "italiano suico", "por", "eng", "spa", "fra",
               "deu", "nld", "zho", "es-419", "de-AT", "en-AU",
               "pt-AO", "pt-MZ", "fr-BE", "it-CH", "zh-Hans",
               "zh-cmn-Hans-CN", "sr-Latn-RS", "de-CH-1901",
               "ca-ES-valencia", "nl", "mandarim", "cantones",
               "arabe egipcio", "frances canadense"]

    def test_idioma_iso_dorme_e_fica_medio(self):
        for idioma in self.IDIOMAS:
            evento = {"id": "1", "tipo": "rotina", "idioma": idioma}
            saida = fabrica.Wake().processar([evento])
            self.assertFalse(saida["acorda_agente"], idioma)
            self.assertEqual(saida["silencio_provado"], 1, idioma)
            plano = fabrica.plano_contorno(
                "perfil travado", {"idioma": idioma})
            self.assertEqual(plano["risco"], "medio", idioma)
            self.assertFalse(plano["aprovacao_necessaria"], idioma)


class FontesVolta12Test(unittest.TestCase):
    META = ["meta developers", "facebook developers",
            "instagram api", "threads api", "meta pixel",
            "facebook pixel", "facebook marketplace",
            "instagram shopping", "meta ai"]
    FAMILIA = ["meta", "facebook", "instagram", "whatsapp",
               "threads", "meta.com", "facebook.com",
               "instagram.com", "whatsapp.com"]

    def _conferir(self, fonte, outra="google.com"):
        return fabrica.conferir_identidade([
            {"nome": "Empresa A", "identificador": "1",
             "fonte": fonte},
            {"nome": "Empresa A", "identificador": "1",
             "fonte": outra}])

    def test_meta_aprova_distinta_e_uma_fonte_na_familia(self):
        for fonte in self.META:
            self.assertTrue(self._conferir(fonte)["aprovado"], fonte)
            for outra in self.FAMILIA:
                resultado = self._conferir(fonte, outra=outra)
                self.assertFalse(resultado["aprovado"],
                                 f"{fonte} x {outra}")
                self.assertEqual(
                    len(resultado["fontes_distintas"]), 1,
                    f"{fonte} x {outra}")

    def test_linkedin_e_pinterest_familia_correta(self):
        self.assertTrue(
            self._conferir("linkedin company")["aprovado"])
        self.assertTrue(self._conferir(
            "linkedin company", outra="meta.com")["aprovado"])
        resultado = self._conferir(
            "linkedin company", outra="linkedin.com")
        self.assertFalse(resultado["aprovado"])
        self.assertEqual(len(resultado["fontes_distintas"]), 1)
        self.assertTrue(
            self._conferir("pinterest business")["aprovado"])
        self.assertTrue(self._conferir(
            "pinterest business", outra="linkedin.com")["aprovado"])
        resultado = self._conferir(
            "pinterest business", outra="pinterest.com")
        self.assertFalse(resultado["aprovado"])
        self.assertEqual(len(resultado["fontes_distintas"]), 1)

    def test_vizinho_falso_nao_aprova(self):
        for fonte in self.META + ["linkedin company",
                                  "pinterest business"]:
            self.assertFalse(
                self._conferir(fonte + " falso")["aprovado"], fonte)


class PlantaoBaixaVolta12Test(unittest.TestCase):
    BAIXAS = ["sem qualquer urgencia", "de jeito nenhum urgente",
              "somente informativo", "not time sensitive",
              "no hurry", "when you can", "tranquilo sem pressa",
              "aguarda substituto", "nenhuma pressa substituto",
              "sem qualquer pressa", "de maneira nenhuma urgente",
              "aguardando substituto", "nenhuma pressa",
              "pode aguardar substituto", "somente para registro",
              "just informational", "no urgency at all",
              "not urgent at all", "take your time"]

    def test_baixa_nomeada_substituto_com_prova(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "plantao.jsonl"
            plantao = fabrica.Plantao(MARIA, JOAO, "08h as 21h",
                                      "fila e risco")
            for gravidade in self.BAIXAS:
                saida = plantao.acionar("alerta", gravidade,
                                        caminho_registro=caminho)
                self.assertEqual(saida["responsavel"], "Joao Lima",
                                 gravidade)
                self.assertEqual(saida["prova_relida"]["responsavel"],
                                 "Joao Lima", gravidade)
            relido = json.loads(
                caminho.read_text(encoding="utf-8")
                .strip().splitlines()[-1])
            self.assertEqual(relido["responsavel"], "Joao Lima")

    def test_vizinho_grave_aciona_dono(self):
        plantao = fabrica.Plantao(MARIA, JOAO, "08h as 21h", "bastao")
        for gravidade in ["urgente", "time sensitive", "hurry",
                          "when you can, urgent",
                          "tranquilo com pressa", "aguarda dono",
                          "sem qualquer urgencia, urgente",
                          "de jeito nenhum urgente, mas urgente",
                          "somente informativo, urgente",
                          "not time sensitive, urgent",
                          "no hurry, urgent"]:
            self.assertEqual(
                plantao.acionar("alerta", gravidade)["responsavel"],
                "Maria Souza", gravidade)


class ImpactoInternoEquipeVolta12Test(unittest.TestCase):
    OBJETOS = ["quadro", "fluxograma", "guia", "tutorial",
               "inventario", "modelo", "template", "formulario",
               "cadastro"]

    def test_objeto_interno_equipe_libera(self):
        for objeto in self.OBJETOS:
            for impacto in [
                    f"atualizar {objeto} interno da equipe",
                    f"atualizar {objeto} interna da equipe",
                    f"atualizar {objeto} interno",
                    f"atualizar {objeto} interna"]:
                self.assertTrue(fabrica._impacto_liberado(impacto),
                                impacto)

    def test_vizinho_fronteira_nao_libera(self):
        for objeto in self.OBJETOS:
            for impacto in [f"atualizar {objeto}",
                            f"atualizar {objeto} externo da equipe",
                            f"atualizar {objeto} do cliente"]:
                self.assertFalse(fabrica._impacto_liberado(impacto),
                                 impacto)


class WakeBaseBenignaVolta12Test(unittest.TestCase):
    BASES = ["higienizacao", "treinamento", "planejamento",
             "levantamento", "inspecao", "fechamento",
             "etiquetagem", "digitacao", "checagem",
             "catalogacao", "abertura", "varredura"]

    def test_base_benigna_dorme_e_fica_medio(self):
        for i, base in enumerate(self.BASES):
            for sufixo in ["rotina", "semanal", "mensal"]:
                tipo = f"{base}_{sufixo}"
                evento = {"id": "1", "tipo": tipo}
                saida = fabrica.Wake().processar([evento])
                self.assertFalse(saida["acorda_agente"], tipo)
                self.assertEqual(saida["silencio_provado"], 1, tipo)
                plano = fabrica.plano_contorno(
                    "perfil travado", {"tipo": tipo})
                self.assertEqual(plano["risco"], "medio", tipo)
                self.assertFalse(plano["aprovacao_necessaria"], tipo)

    def test_grave_junto_da_base_acorda_e_sobe(self):
        for tipo in ["fechar_rotina", "fechamento_cliente_rotina",
                     "higienizacao_pix_semanal",
                     "treinamento_urgente_mensal",
                     "varredura_spam_rotina",
                     "abertura_virus_semanal"]:
            evento = {"id": "1", "tipo": tipo}
            self.assertTrue(
                fabrica.Wake().processar([evento])["acorda_agente"],
                tipo)
            self.assertEqual(
                fabrica.plano_contorno(
                    "perfil travado", {"tipo": tipo})["risco"],
                "alto", tipo)


class FalsoPositivoDocsVolta12Test(unittest.TestCase):
    def test_amostra_nova_taxa_zero(self):
        relatorio = fabrica.medir_falso_positivo()
        esperado = {"fixture_legitima": 67,
                    "fixture_variacao_real": 52,
                    "amostra_legitima_ampla": 32,
                    "amostra_auditor": 1684}
        for amostra, total in esperado.items():
            self.assertEqual(
                relatorio[amostra]["total"]["total"], total, amostra)
            self.assertEqual(
                relatorio[amostra]["total"]["falso_positivo"], 0,
                amostra)

    def test_readme_volta12(self):
        raiz = Path(__file__).resolve().parents[2]
        readme = " ".join(
            (raiz / "README.md").read_text(encoding="utf-8").split())
        for trecho in ["Volta 12 do auditor", "Nasciment", "Carval",
                       "Cardos", "Barbos", "Fra", "Rga", "Lva",
                       "bibivalca", "nascimentbibi", "en leak",
                       "pt scam", "en hack", "nl pix", "spam",
                       "virus", "worm", "guarani", "tupi",
                       "crioulo", "papiamento", "asturiano",
                       "aragones", "tetum", "mirandes", "grn",
                       "espanhol latino americano",
                       "alemao austriaco", "ingles australiano",
                       "portugues angolano",
                       "portugues mocambicano", "frances belga",
                       "italiano suico", "meta developers",
                       "instagram api", "threads api", "meta pixel",
                       "facebook marketplace", "instagram shopping",
                       "meta ai", "linkedin company",
                       "pinterest business", "sem qualquer urgencia",
                       "de jeito nenhum urgente",
                       "somente informativo", "not time sensitive",
                       "no hurry", "when you can",
                       "tranquilo sem pressa", "aguarda substituto",
                       "nenhuma pressa substituto", "quadro",
                       "fluxograma", "tutorial", "inventario",
                       "template", "formulario",
                       "cadastro interno da equipe",
                       "higienizacao", "treinamento",
                       "planejamento", "levantamento", "inspecao",
                       "fechamento", "etiquetagem", "digitacao",
                       "checagem", "catalogacao", "abertura",
                       "varredura", "322"]:
            self.assertIn(trecho, readme, trecho)


class ScriptsGeradosVolta12Test(unittest.TestCase):
    def test_gerados_mesma_regra_da_mae(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil",
                                 "funil")
            vigia = carregar_script(destino, "vigia_wake")
            for idioma in WakeIdiomaGraveVolta12Test.GRAVES:
                evento = {"id": "1", "tipo": "rotina",
                          "idioma": idioma}
                self.assertTrue(
                    vigia.processar_eventos([evento])["acorda_agente"],
                    idioma)
            for idioma in WakeIdiomaIsoVolta12Test.IDIOMAS:
                evento = {"id": "1", "tipo": "rotina",
                          "idioma": idioma}
                self.assertFalse(
                    vigia.processar_eventos([evento])["acorda_agente"],
                    idioma)
            for base in WakeBaseBenignaVolta12Test.BASES:
                tipo = f"{base}_rotina"
                self.assertFalse(vigia.processar_eventos(
                    [{"id": "1", "tipo": tipo}])["acorda_agente"],
                    tipo)
            self.assertTrue(vigia.processar_eventos(
                [{"id": "1", "tipo": "fechar_rotina"}])["acorda_agente"])
            auto = carregar_script(destino, "autocriacao")
            aprovacao = {"aprovado": True, "registro": "ata",
                         "aprovador": ANA}
            for sobrenome, completo in \
                    IdentidadeTruncamentoVolta12Test.CASOS:
                auditor = pessoa(f"Maria {completo}", "p-maria")
                aprovador = pessoa(f"Carlos {sobrenome}", "p-x")
                self.assertFalse(auto.pode_promover(
                    True, auditor, JOAO, sensivel=False,
                    aprovacao={**aprovacao, "aprovador": aprovador}),
                    sobrenome)
            for email, completo in [
                    ("redigido@example.com", "Cavalcante"),
                    ("redigido@example.com", "Nascimento")]:
                auditor = pessoa(f"Maria {completo}", "p-maria")
                aprovador = pessoa("Outra Pessoa", "p-x", email)
                self.assertFalse(auto.pode_promover(
                    True, auditor, JOAO, sensivel=False,
                    aprovacao={**aprovacao, "aprovador": aprovador}),
                    email)
            self.assertTrue(auto.pode_promover(
                True, pessoa("Maria Braga", "p-maria"), JOAO,
                sensivel=False,
                aprovacao={**aprovacao,
                           "aprovador": pessoa(
                               "Carlos Braganca", "p-x")}))


if __name__ == "__main__":
    unittest.main()
