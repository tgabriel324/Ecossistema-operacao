"""Frente A volta 14, auditor 5 sim 5 parcial, 18/12/2026.

Identidade esqueleto sem primeira consoante sobrenome medio Rga
de Braga, Rta de Duarte, Lha de Coelho, Cdo de Macedo, Lso de
Veloso, Lla de Vilela, Vra de Xavier, Rra de Guerra e Rre de
Freire relaciona em nome, email rtabibi, rgabibi e lhabibi
colado nas duas ordens, registro duplicado, aprovador, dono e
substituto, mae e gerado. Idioma token grave ISO mal, dor, ira,
mau e ill acorda e sobe, nunca benigno. Falso positivo
simetrico: distinto completo Santos e Santoro, Pereira e Perera,
Ferreira e Ferrari e Martins e Martin libera, idioma i-navajo,
i-klingon, i-hak, i-lux, navajo, quechua, nheengatu, american
sign language e british sign language dorme e fica medio, fonte
meta business center, whatsapp channels, whatsapp communities,
whatsapp payments, meta content library, meta pay, facebook
watch, facebook live, instagram explore, instagram live,
instagram business, threads profile, linkedin recruiter,
linkedin learning, linkedin campaign manager, pinterest
analytics, pinterest trends, google drive, google docs, google
sheets, google calendar, google workspace, google cloud, google
merchant center, google trends, youtube creators, youtube
music, tiktok shop, tiktok business center, tiktok analytics,
github actions, github issues, vercel deployments e bing
webmaster aprova com distinta de verdade e familia correta,
plantao grau minimo, grau zero, pressa zero, urgencia, risco e
gravidade zero ou nula, pode aguardar tranquilo, com calma,
calma, relaxa, de boa, tempo sobra, prazo folgado, deixa para
segunda, deixa para semana que vem, olha quando der, depois ve,
no big deal, low stakes, minor thing, small thing, tiny issue,
non critical, not critical, no need to rush, not in a hurry,
when you get around to it, as time permits, for awareness, for
visibility, just a heads up, least urgent, bottom priority,
back burner e backlog cai no substituto, impacto regimento,
estatuto, regulamento, diretriz, orientacao, instrucao, codigo,
caderno, mural, acervo, repositorio, indice e catalogo interno
da equipe e verbos compilar, digitalizar, transcrever, traduzir,
ilustrar, diagramar, reestruturar, simplificar, detalhar,
expandir, completar, preencher, validar, auditar e inspecionar
quadro interno da equipe libera, wake e contorno base lavagem,
poda, rega, pesagem, embalagem, separacao, armazenagem,
recebimento, afericao, lubrificacao, vacinacao, tosa, banho,
costura, carpintaria, marcenaria, alvenaria, plantio, colheita,
ordenha, protocolo, correspondencia, malote, turno, beneficios,
ferias, estoque, auditoria, vistoria, avaliacao, triagem e
selecao com rotina, troca oleo mensal e revisao veicular mensal
dorme e fica medio por regra de base substantivo benigno sem
token grave. Contrato substituido nesta volta: amostra do
auditor cresce de 380 para 528 com os legitimos nomeados, total
antigo atualizado nos testes anteriores, e i-klingon sai
da lista grave da volta 12. Contrato substituido na volta 15:
amostra cresce de 528 para 844, total atualizado.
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
    spec = importlib.util.spec_from_file_location(nome + "_volta14",
                                                  caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class IdentidadeEsqueletoVolta14Test(unittest.TestCase):
    CASOS = [("Rga", "Braga"), ("Rta", "Duarte"), ("Lha", "Coelho"),
             ("Cdo", "Macedo"), ("Lso", "Veloso"), ("Lla", "Vilela"),
             ("Vra", "Xavier"), ("Rra", "Guerra"), ("Rre", "Freire")]

    def test_esqueleto_medio_sem_primeira_consoante_relaciona(self):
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

    def test_email_colado_esqueleto_duas_ordens(self):
        for email, completo in [
                ("redigido@example.com", "Duarte"),
                ("redigido@example.com", "Duarte"),
                ("redigido@example.com", "Braga"),
                ("redigido@example.com", "Braga"),
                ("redigido@example.com", "Coelho"),
                ("redigido@example.com", "Coelho"),
                ("redigido@example.com", "Macedo"),
                ("redigido@example.com", "Macedo"),
                ("redigido@example.com", "Vilela"),
                ("redigido@example.com", "Vilela"),
                ("redigido@example.com", "Guerra"),
                ("redigido@example.com", "Guerra")]:
            completa = pessoa(f"Maria {completo}", "p-maria")
            contraditorio = pessoa("Outra Pessoa", "p-x", email)
            self.assertTrue(
                fabrica._mesma_pessoa(contraditorio, completa), email)
            self.assertFalse(
                promover_com(completa, JOAO, contraditorio)["promovida"],
                email)

    def test_registro_duplicado_esqueleto_reprova(self):
        for nome, completo, email in [
                ("Carlos Rga", "Braga", None),
                ("Carlos Rta", "Duarte", None),
                ("Carlos Lla", "Vilela", None),
                ("Outra Pessoa", "Duarte",
                 "redigido@example.com"),
                ("Outra Pessoa", "Braga",
                 "redigido@example.com"),
                ("Outra Pessoa", "Coelho",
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

    def test_distinto_completo_libera(self):
        pares = [("santos", "santoro"), ("pereira", "perera"),
                 ("ferreira", "ferrari"), ("martins", "martin"),
                 ("santos", "santora"), ("pereira", "perero"),
                 ("ferreira", "ferraro")]
        for a, b in pares:
            self.assertFalse(
                fabrica._sobrenome_relacionado(a, b), f"{a} x {b}")
            self.assertTrue(
                fabrica._sobrenome_completo_distinto(a, b),
                f"{a} x {b}")
        for nome, completo in [
                ("Carlos Santoro", "Santos"),
                ("Carlos Perera", "Pereira"),
                ("Carlos Ferrari", "Ferreira"),
                ("Carlos Martin", "Martins")]:
            completo_pessoa = pessoa(f"Maria {completo}", "p-maria")
            distinto = pessoa(nome, "p-x")
            self.assertFalse(
                fabrica._mesma_pessoa(distinto, completo_pessoa), nome)
            self.assertTrue(
                promover_com(completo_pessoa, JOAO,
                             distinto)["promovida"], nome)
            plantao = fabrica.Plantao(
                completo_pessoa, distinto, "08h as 21h", "bastao")
            self.assertEqual(plantao.substituto, nome)


class WakeIdiomaGraveVolta14Test(unittest.TestCase):
    GRAVES = ["mal", "dor", "ira", "mau", "ill",
              "en-mal", "pt-dor", "pt-ira", "en-ill"]

    def test_token_grave_iso_acorda_e_sobe(self):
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


class WakeIdiomaBenignoVolta14Test(unittest.TestCase):
    IDIOMAS = ["i-navajo", "i-klingon", "i-hak", "i-lux", "navajo",
               "quechua", "nheengatu", "american sign language",
               "british sign language", "i-ami", "i-bnn",
               "i-default", "i-enochian", "i-mingo", "i-pwn",
               "i-tao", "i-tay", "i-tsu"]

    def test_grandfathered_e_nome_dorme_e_fica_medio(self):
        for idioma in self.IDIOMAS:
            evento = {"id": "1", "tipo": "rotina", "idioma": idioma}
            saida = fabrica.Wake().processar([evento])
            self.assertFalse(saida["acorda_agente"], idioma)
            self.assertEqual(saida["silencio_provado"], 1, idioma)
            plano = fabrica.plano_contorno(
                "perfil travado", {"idioma": idioma})
            self.assertEqual(plano["risco"], "medio", idioma)
            self.assertFalse(plano["aprovacao_necessaria"], idioma)

    def test_i_inventado_acorda_e_sobe(self):
        for idioma in ["i-inventado", "i-xyz", "navajo falso"]:
            evento = {"id": "1", "tipo": "rotina", "idioma": idioma}
            self.assertTrue(
                fabrica.Wake().processar([evento])["acorda_agente"],
                idioma)
            self.assertEqual(
                fabrica.plano_contorno(
                    "perfil travado", {"idioma": idioma})["risco"],
                "alto", idioma)


class FontesVolta14Test(unittest.TestCase):
    META = ["meta business center", "whatsapp channels",
            "whatsapp communities", "whatsapp payments",
            "meta content library", "meta pay", "facebook watch",
            "facebook live", "instagram explore", "instagram live",
            "instagram business", "threads profile"]
    FAMILIA_META = ["meta", "facebook", "instagram", "whatsapp",
                    "threads", "meta.com", "facebook.com",
                    "instagram.com", "whatsapp.com"]
    OUTRAS = [
        ("linkedin recruiter", "linkedin.com", "google.com"),
        ("linkedin learning", "linkedin.com", "google.com"),
        ("linkedin campaign manager", "linkedin.com", "google.com"),
        ("pinterest analytics", "pinterest.com", "google.com"),
        ("pinterest trends", "pinterest.com", "google.com"),
        ("google drive", "google.com",
         "registro na receita federal"),
        ("google docs", "google.com",
         "registro na receita federal"),
        ("google sheets", "google.com",
         "registro na receita federal"),
        ("google calendar", "google.com",
         "registro na receita federal"),
        ("google workspace", "google.com",
         "registro na receita federal"),
        ("google cloud", "google.com",
         "registro na receita federal"),
        ("google merchant center", "google.com",
         "registro na receita federal"),
        ("google trends", "google.com",
         "registro na receita federal"),
        ("youtube creators", "youtube.com", "google.com"),
        ("youtube music", "youtube.com", "google.com"),
        ("tiktok shop", "tiktok.com", "google.com"),
        ("tiktok business center", "tiktok.com", "google.com"),
        ("tiktok analytics", "tiktok.com", "google.com"),
        ("github actions", "github.com", "google.com"),
        ("github issues", "github.com", "google.com"),
        ("vercel deployments", "vercel.com", "google.com"),
        ("bing webmaster", "bing.com", "google.com"),
    ]

    def _conferir(self, fonte, outra="google.com"):
        return fabrica.conferir_identidade([
            {"nome": "Empresa A", "identificador": "1",
             "fonte": fonte},
            {"nome": "Empresa A", "identificador": "1",
             "fonte": outra}])

    def test_meta_aprova_distinta_e_uma_fonte_na_familia(self):
        for fonte in self.META:
            self.assertTrue(self._conferir(fonte)["aprovado"], fonte)
            for outra in self.FAMILIA_META:
                resultado = self._conferir(fonte, outra=outra)
                self.assertFalse(resultado["aprovado"],
                                 f"{fonte} x {outra}")
                self.assertEqual(
                    len(resultado["fontes_distintas"]), 1,
                    f"{fonte} x {outra}")

    def test_outras_familias_corretas(self):
        for fonte, familia, distinta in self.OUTRAS:
            self.assertTrue(
                self._conferir(fonte, outra=distinta)["aprovado"],
                fonte)
            resultado = self._conferir(fonte, outra=familia)
            self.assertFalse(resultado["aprovado"], fonte)
            self.assertEqual(len(resultado["fontes_distintas"]), 1,
                             fonte)

    def test_vizinho_falso_nao_aprova(self):
        for fonte in self.META + [c[0] for c in self.OUTRAS]:
            outra = ("registro na receita federal"
                     if fonte.startswith("google") else "google.com")
            self.assertFalse(
                self._conferir(fonte + " falso",
                               outra=outra)["aprovado"], fonte)


class PlantaoBaixaVolta14Test(unittest.TestCase):
    BAIXAS = ["grau minimo", "grau zero", "pressa zero",
              "urgencia zero", "risco zero", "gravidade zero",
              "urgencia nula", "risco nulo", "gravidade nula",
              "pode aguardar tranquilo", "com calma", "calma",
              "relaxa", "de boa", "tempo sobra", "prazo folgado",
              "deixa para segunda", "deixa segunda",
              "deixa para semana que vem", "olha quando der",
              "depois ve", "no big deal", "low stakes",
              "minor thing", "small thing", "tiny issue",
              "non critical", "not critical", "no need to rush",
              "no need rush", "not in a hurry", "not hurry",
              "when you get around to it", "when get around",
              "as time permits", "for awareness", "for visibility",
              "just a heads up", "just heads up", "least urgent",
              "bottom priority", "back burner", "backlog"]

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
        for gravidade in ["urgente", "grau alto", "com pressa",
                          "pressa", "urgencia alta", "sem calma",
                          "nao relaxa", "big deal", "high stakes",
                          "major thing", "critical", "need to rush",
                          "in a hurry", "top priority",
                          "front burner", "most urgent",
                          "calma, urgente", "backlog urgente",
                          "least urgent, urgent",
                          "deixa para segunda, urgente",
                          "no big deal, urgent",
                          "for awareness, urgent"]:
            self.assertEqual(
                plantao.acionar("alerta", gravidade)["responsavel"],
                "Maria Souza", gravidade)


class ImpactoInternoEquipeVolta14Test(unittest.TestCase):
    OBJETOS = ["regimento", "estatuto", "regulamento", "diretriz",
               "orientacao", "instrucao", "codigo", "caderno",
               "mural", "acervo", "repositorio", "indice",
               "catalogo"]
    VERBOS = ["compilar", "digitalizar", "transcrever", "traduzir",
              "ilustrar", "diagramar", "reestruturar", "simplificar",
              "detalhar", "expandir", "completar", "preencher",
              "validar", "auditar", "inspecionar"]

    def test_objeto_e_verbo_interno_equipe_libera(self):
        for objeto in self.OBJETOS:
            for impacto in [
                    f"atualizar {objeto} interno da equipe",
                    f"atualizar {objeto} interna da equipe",
                    f"atualizar {objeto} interno",
                    f"atualizar {objeto} interna"]:
                self.assertTrue(fabrica._impacto_liberado(impacto),
                                impacto)
        for verbo in self.VERBOS:
            impacto = f"{verbo} quadro interno da equipe"
            self.assertTrue(fabrica._impacto_liberado(impacto),
                            impacto)

    def test_vizinho_fronteira_nao_libera(self):
        for objeto in self.OBJETOS:
            for impacto in [f"atualizar {objeto}",
                            f"atualizar {objeto} externo da equipe",
                            f"atualizar {objeto} do cliente"]:
                self.assertFalse(fabrica._impacto_liberado(impacto),
                                 impacto)
        for verbo in self.VERBOS:
            self.assertFalse(fabrica._impacto_liberado(
                f"{verbo} quadro"), verbo)
            self.assertFalse(fabrica._impacto_liberado(
                f"{verbo} quadro externo da equipe"), verbo)
            self.assertFalse(fabrica._impacto_liberado(
                f"{verbo} quadro do cliente"), verbo)


class WakeBaseBenignaVolta14Test(unittest.TestCase):
    BASES = ["lavagem", "poda", "rega", "pesagem", "embalagem",
             "separacao", "armazenagem", "recebimento", "afericao",
             "lubrificacao", "vacinacao", "tosa", "banho", "costura",
             "carpintaria", "marcenaria", "alvenaria", "plantio",
             "colheita", "ordenha", "protocolo", "correspondencia",
             "malote", "turno", "beneficios", "ferias", "estoque",
             "auditoria", "vistoria", "avaliacao", "triagem",
             "selecao"]
    COMPOSTOS = ["troca_oleo_mensal", "revisao_veicular_mensal",
                 "troca de oleo mensal", "revisao veicular mensal"]

    def test_base_benigna_dorme_e_fica_medio(self):
        for base in self.BASES:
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
        for tipo in self.COMPOSTOS:
            evento = {"id": "1", "tipo": tipo}
            saida = fabrica.Wake().processar([evento])
            self.assertFalse(saida["acorda_agente"], tipo)
            self.assertEqual(saida["silencio_provado"], 1, tipo)
            plano = fabrica.plano_contorno(
                "perfil travado", {"tipo": tipo})
            self.assertEqual(plano["risco"], "medio", tipo)

    def test_grave_junto_da_base_acorda_e_sobe(self):
        for tipo in ["lavagem_pix_rotina", "poda_urgente_semanal",
                     "estoque_cliente_mensal", "banho_spam_rotina",
                     "troca_oleo_urgente_mensal",
                     "revisao_veicular_pix_mensal",
                     "auditoria_mal_rotina"]:
            evento = {"id": "1", "tipo": tipo}
            self.assertTrue(
                fabrica.Wake().processar([evento])["acorda_agente"],
                tipo)
            self.assertEqual(
                fabrica.plano_contorno(
                    "perfil travado", {"tipo": tipo})["risco"],
                "alto", tipo)


class FalsoPositivoDocsVolta14Test(unittest.TestCase):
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

    def test_readme_volta14(self):
        raiz = Path(__file__).resolve().parents[2]
        readme = " ".join(
            (raiz / "README.md").read_text(encoding="utf-8").split())
        for trecho in ["Volta 14 do auditor", "Rga", "Braga",
                       "Rta", "Duarte", "Lha", "Coelho", "Cdo",
                       "Macedo", "Lso", "Veloso", "Lla", "Vilela",
                       "Vra", "Xavier", "Rra", "Guerra", "Rre",
                       "Freire", "rtabibi", "rgabibi", "lhabibi",
                       "mal", "dor", "ira", "mau", "ill", "Santos",
                       "Santoro", "Pereira", "Perera", "Ferreira",
                       "Ferrari", "Martins", "Martin", "i-navajo",
                       "i-klingon", "i-hak", "i-lux", "navajo",
                       "quechua", "nheengatu",
                       "american sign language",
                       "british sign language",
                       "meta business center", "whatsapp channels",
                       "whatsapp communities", "whatsapp payments",
                       "meta content library", "meta pay",
                       "facebook watch", "facebook live",
                       "instagram explore", "instagram live",
                       "instagram business", "threads profile",
                       "linkedin recruiter", "linkedin learning",
                       "linkedin campaign manager",
                       "pinterest analytics", "pinterest trends",
                       "google drive", "google docs", "google sheets",
                       "google calendar", "google workspace",
                       "google cloud", "google merchant center",
                       "google trends", "youtube creators",
                       "youtube music", "tiktok shop",
                       "tiktok business center", "tiktok analytics",
                       "github actions", "github issues",
                       "vercel deployments", "bing webmaster",
                       "grau minimo", "pressa zero",
                       "urgencia nula", "pode aguardar tranquilo",
                       "com calma", "relaxa", "de boa",
                       "tempo sobra", "prazo folgado",
                       "deixa para segunda",
                       "deixa para semana que vem",
                       "olha quando der", "depois ve",
                       "no big deal", "low stakes", "minor thing",
                       "small thing", "tiny issue", "non critical",
                       "not critical", "no need to rush",
                       "not in a hurry", "when you get around to it",
                       "as time permits", "for awareness",
                       "for visibility", "just a heads up",
                       "least urgent", "bottom priority",
                       "back burner", "backlog", "regimento",
                       "estatuto", "regulamento", "diretriz",
                       "orientacao", "instrucao", "codigo",
                       "caderno", "mural", "acervo", "repositorio",
                       "indice", "catalogo", "compilar",
                       "digitalizar", "transcrever", "traduzir",
                       "ilustrar", "diagramar", "reestruturar",
                       "simplificar", "detalhar", "expandir",
                       "completar", "preencher", "validar",
                       "auditar", "inspecionar", "lavagem", "poda",
                       "rega", "pesagem", "embalagem", "separacao",
                       "armazenagem", "recebimento", "afericao",
                       "lubrificacao", "vacinacao", "tosa", "banho",
                       "costura", "carpintaria", "marcenaria",
                       "alvenaria", "plantio", "colheita", "ordenha",
                       "protocolo", "correspondencia", "malote",
                       "turno", "beneficios", "ferias", "estoque",
                       "auditoria", "vistoria", "avaliacao",
                       "triagem", "selecao", "troca oleo mensal",
                       "revisao veicular mensal", "844"]:
            self.assertIn(trecho, readme, trecho)


class ScriptsGeradosVolta14Test(unittest.TestCase):
    def test_gerados_mesma_regra_da_mae(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil",
                                 "funil")
            vigia = carregar_script(destino, "vigia_wake")
            for idioma in WakeIdiomaGraveVolta14Test.GRAVES:
                evento = {"id": "1", "tipo": "rotina",
                          "idioma": idioma}
                self.assertTrue(
                    vigia.processar_eventos([evento])["acorda_agente"],
                    idioma)
            for idioma in WakeIdiomaBenignoVolta14Test.IDIOMAS:
                evento = {"id": "1", "tipo": "rotina",
                          "idioma": idioma}
                self.assertFalse(
                    vigia.processar_eventos([evento])["acorda_agente"],
                    idioma)
            for base in WakeBaseBenignaVolta14Test.BASES:
                tipo = f"{base}_rotina"
                self.assertFalse(vigia.processar_eventos(
                    [{"id": "1", "tipo": tipo}])["acorda_agente"],
                    tipo)
            for tipo in WakeBaseBenignaVolta14Test.COMPOSTOS:
                self.assertFalse(vigia.processar_eventos(
                    [{"id": "1", "tipo": tipo}])["acorda_agente"],
                    tipo)
            self.assertTrue(vigia.processar_eventos(
                [{"id": "1", "tipo": "lavagem_pix_rotina"}]
            )["acorda_agente"])
            auto = carregar_script(destino, "autocriacao")
            aprovacao = {"aprovado": True, "registro": "ata",
                         "aprovador": ANA}
            for sobrenome, completo in \
                    IdentidadeEsqueletoVolta14Test.CASOS:
                auditor = pessoa(f"Maria {completo}", "p-maria")
                aprovador = pessoa(f"Carlos {sobrenome}", "p-x")
                self.assertFalse(auto.pode_promover(
                    True, auditor, JOAO, sensivel=False,
                    aprovacao={**aprovacao, "aprovador": aprovador}),
                    sobrenome)
            for email, completo in [
                    ("redigido@example.com", "Duarte"),
                    ("redigido@example.com", "Braga"),
                    ("redigido@example.com", "Coelho")]:
                auditor = pessoa(f"Maria {completo}", "p-maria")
                aprovador = pessoa("Outra Pessoa", "p-x", email)
                self.assertFalse(auto.pode_promover(
                    True, auditor, JOAO, sensivel=False,
                    aprovacao={**aprovacao, "aprovador": aprovador}),
                    email)
            for nome, completo in [("Carlos Santoro", "Santos"),
                                   ("Carlos Perera", "Pereira"),
                                   ("Carlos Ferrari", "Ferreira"),
                                   ("Carlos Martin", "Martins")]:
                self.assertTrue(auto.pode_promover(
                    True, pessoa(f"Maria {completo}", "p-maria"),
                    JOAO, sensivel=False,
                    aprovacao={**aprovacao,
                               "aprovador": pessoa(nome, "p-x")}),
                    nome)


if __name__ == "__main__":
    unittest.main()
