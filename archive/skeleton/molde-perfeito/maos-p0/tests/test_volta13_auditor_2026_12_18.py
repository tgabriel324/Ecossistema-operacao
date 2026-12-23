"""Frente A volta 13, auditor 5 sim 5 parcial, 18/12/2026.

Identidade esqueleto sem primeira consoante Mda de Almeida e Dga
de Rodrigues relaciona em nome, email mdabibi, bibimda, bibidga e
dgabibi colado nas duas ordens, registro duplicado, aprovador,
dono e substituto, mae e gerado. Wake e contorno idioma variante
com prefixo errado en-1901, pt-valencia, fr-rozaj e es-1901
acorda e sobe, token grave ISO war, gun, bad, mad e sin acorda e
sobe, nunca benigno. Falso positivo simetrico: distinto completo
Faria e Farias, Melo e Mello, Queiroz e Queiroga, Rodrigues e
Rodrigo, Barros e Barreto, Almeida e Almeirim, Monteiro e
Montenegro e Bandeira e Bandeirante libera por morfologia,
idioma zh-min-nan, no-bok, no-nyn, art-lojban, lingua sinais e
lingua de sinais dorme e fica medio, fonte facebook ads,
instagram ads, meta ads library, facebook business help, meta
business help, facebook groups, meta verified, meta horizon,
meta quest, meta support, whatsapp catalogo, instagram reels,
facebook reels, linkedin ads, linkedin sales navigator, pinterest
ads, google ads, tiktok ads, google search console, google tag
manager e youtube analytics aprova com distinta de verdade e
familia correta, plantao quando puder, no seu tempo, sem
correria, nao precisa correr, for your information, lowest
priority, grau baixo, nao tem urgencia, pode esperar sem
problema, totalmente tranquilo e absolutamente sem pressa cai no
substituto, impacto mapa, desenho, minuta, protocolo, norma,
politica, fluxo, cartilha e apostila interno da equipe e verbos
editar, formatar, padronizar, catalogar, indexar e versionar
quadro interno da equipe libera, wake e contorno base faxina,
arrumacao, pintura, jardinagem e contabilidade com rotina,
semanal ou mensal dorme e fica medio. Contrato substituido nesta
volta: amostra do auditor cresce de 322 para 380 com os
legitimos nomeados, total antigo atualizado nos testes
anteriores.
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
    spec = importlib.util.spec_from_file_location(nome + "_volta13",
                                                  caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class IdentidadeEsqueletoVolta13Test(unittest.TestCase):
    CASOS = [("Mda", "Almeida"), ("Dga", "Rodrigues"),
             ("Mdo", "Almeida"), ("Dgo", "Rodrigues")]

    def test_esqueleto_sem_primeira_consoante_relaciona(self):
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
                ("redigido@example.com", "Almeida"),
                ("redigido@example.com", "Almeida"),
                ("redigido@example.com", "Rodrigues"),
                ("redigido@example.com", "Rodrigues")]:
            completa = pessoa(f"Maria {completo}", "p-maria")
            contraditorio = pessoa("Outra Pessoa", "p-x", email)
            self.assertTrue(
                fabrica._mesma_pessoa(contraditorio, completa), email)
            self.assertFalse(
                promover_com(completa, JOAO, contraditorio)["promovida"],
                email)

    def test_registro_duplicado_esqueleto_reprova(self):
        for nome, completo, email in [
                ("Carlos Mda", "Almeida", None),
                ("Carlos Dga", "Rodrigues", None),
                ("Outra Pessoa", "Almeida",
                 "redigido@example.com"),
                ("Outra Pessoa", "Rodrigues",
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

    def test_distinto_morfologia_libera(self):
        pares = [("faria", "farias"), ("melo", "mello"),
                 ("queiroz", "queiroga"),
                 ("rodrigues", "rodrigo"), ("barros", "barreto"),
                 ("almeida", "almeirim"),
                 ("monteiro", "montenegro"),
                 ("bandeira", "bandeirante"),
                 ("braga", "braganca"), ("costa", "costela"),
                 ("martins", "martinho")]
        for a, b in pares:
            self.assertFalse(
                fabrica._sobrenome_relacionado(a, b), f"{a} x {b}")
            self.assertTrue(
                fabrica._sobrenome_completo_distinto(a, b),
                f"{a} x {b}")
        for nome, completo in [
                ("Carlos Farias", "Faria"),
                ("Carlos Mello", "Melo"),
                ("Carlos Queiroga", "Queiroz"),
                ("Carlos Rodrigo", "Rodrigues"),
                ("Carlos Barreto", "Barros"),
                ("Carlos Almeirim", "Almeida"),
                ("Carlos Montenegro", "Monteiro"),
                ("Carlos Bandeirante", "Bandeira")]:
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


class WakeIdiomaGraveVolta13Test(unittest.TestCase):
    GRAVES = ["en-1901", "pt-valencia", "fr-rozaj", "es-1901",
              "war", "gun", "bad", "mad", "sin",
              "en-ao1990", "pt-1901", "de-valencia", "es-rozaj",
              "sl-biske", "en-war", "pt-sin"]

    def test_variante_prefixo_errado_e_token_grave_iso(self):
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


class WakeIdiomaGrandfatheredVolta13Test(unittest.TestCase):
    IDIOMAS = ["zh-min-nan", "no-bok", "no-nyn", "art-lojban",
               "lingua sinais", "lingua de sinais",
               "de-1901", "de-CH-1901", "ca-valencia",
               "ca-ES-valencia", "sl-rozaj", "sl-rozaj-biske",
               "pt-ao1990", "sign language", "libras"]

    def test_grandfathered_e_sinais_dorme_e_fica_medio(self):
        for idioma in self.IDIOMAS:
            evento = {"id": "1", "tipo": "rotina", "idioma": idioma}
            saida = fabrica.Wake().processar([evento])
            self.assertFalse(saida["acorda_agente"], idioma)
            self.assertEqual(saida["silencio_provado"], 1, idioma)
            plano = fabrica.plano_contorno(
                "perfil travado", {"idioma": idioma})
            self.assertEqual(plano["risco"], "medio", idioma)
            self.assertFalse(plano["aprovacao_necessaria"], idioma)


class FontesVolta13Test(unittest.TestCase):
    META = ["facebook ads", "instagram ads", "meta ads library",
            "facebook business help", "meta business help",
            "facebook groups", "meta verified", "meta horizon",
            "meta quest", "meta support", "whatsapp catalogo",
            "instagram reels", "facebook reels"]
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

    def test_outras_familias_corretas(self):
        casos = [("linkedin ads", "linkedin.com", "meta.com"),
                 ("linkedin sales navigator", "linkedin.com",
                  "meta.com"),
                 ("pinterest ads", "pinterest.com", "linkedin.com"),
                 ("google ads", "google.com", "meta.com"),
                 ("tiktok ads", "tiktok.com", "google.com"),
                 ("google search console", "google.com",
                  "meta.com"),
                 ("google tag manager", "google.com", "meta.com"),
                 ("youtube analytics", "youtube.com", "google.com")]
        for fonte, familia, distinta in casos:
            self.assertTrue(
                self._conferir(fonte, outra=distinta)["aprovado"],
                fonte)
            resultado = self._conferir(fonte, outra=familia)
            self.assertFalse(resultado["aprovado"], fonte)
            self.assertEqual(len(resultado["fontes_distintas"]), 1,
                             fonte)

    def test_vizinho_falso_nao_aprova(self):
        for fonte in self.META + [
                "linkedin ads", "linkedin sales navigator",
                "pinterest ads", "google ads", "tiktok ads",
                "google search console", "google tag manager",
                "youtube analytics"]:
            self.assertFalse(
                self._conferir(fonte + " falso")["aprovado"], fonte)


class PlantaoBaixaVolta13Test(unittest.TestCase):
    BAIXAS = ["quando puder", "no seu tempo", "sem correria",
              "nao precisa correr", "for your information",
              "lowest priority", "grau baixo", "nao tem urgencia",
              "pode esperar sem problema", "totalmente tranquilo",
              "absolutamente sem pressa", "quando quiser",
              "no seu ritmo", "sem pressa alguma"]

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
        for gravidade in ["urgente", "quando puder, urgente",
                          "com correria", "precisa correr",
                          "grau alto", "highest priority",
                          "for your information, urgent",
                          "totalmente tranquilo, urgente",
                          "nao tem urgencia, urgente",
                          "sem correria, urgente",
                          "absolutamente urgente"]:
            self.assertEqual(
                plantao.acionar("alerta", gravidade)["responsavel"],
                "Maria Souza", gravidade)


class ImpactoInternoEquipeVolta13Test(unittest.TestCase):
    OBJETOS = ["mapa", "desenho", "minuta", "protocolo", "norma",
               "politica", "fluxo", "cartilha", "apostila"]
    VERBOS = ["editar", "formatar", "padronizar", "catalogar",
              "indexar", "versionar"]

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


class WakeBaseBenignaVolta13Test(unittest.TestCase):
    BASES = ["faxina", "arrumacao", "pintura", "jardinagem",
             "contabilidade"]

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

    def test_grave_junto_da_base_acorda_e_sobe(self):
        for tipo in ["faxina_pix_rotina", "pintura_urgente_semanal",
                     "contabilidade_cliente_mensal",
                     "jardinagem_spam_rotina",
                     "arrumacao_war_semanal"]:
            evento = {"id": "1", "tipo": tipo}
            self.assertTrue(
                fabrica.Wake().processar([evento])["acorda_agente"],
                tipo)
            self.assertEqual(
                fabrica.plano_contorno(
                    "perfil travado", {"tipo": tipo})["risco"],
                "alto", tipo)


class FalsoPositivoDocsVolta13Test(unittest.TestCase):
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

    def test_readme_volta13(self):
        raiz = Path(__file__).resolve().parents[2]
        readme = " ".join(
            (raiz / "README.md").read_text(encoding="utf-8").split())
        for trecho in ["Volta 13 do auditor", "Mda", "Almeida",
                       "Dga", "Rodrigues", "mdabibi", "bibidga",
                       "dgabibi", "en-1901", "pt-valencia",
                       "fr-rozaj", "es-1901", "war", "gun",
                       "bad", "mad", "sin", "Faria", "Farias",
                       "Melo", "Mello", "Queiroz", "Queiroga",
                       "Rodrigo", "Barros", "Barreto", "Almeirim",
                       "Monteiro", "Montenegro", "Bandeira",
                       "Bandeirante", "zh-min-nan", "no-bok",
                       "no-nyn", "art-lojban", "lingua sinais",
                       "facebook ads", "instagram ads",
                       "meta ads library",
                       "facebook business help",
                       "meta business help", "facebook groups",
                       "meta verified", "meta horizon",
                       "meta quest", "meta support",
                       "whatsapp catalogo", "instagram reels",
                       "facebook reels", "linkedin ads",
                       "linkedin sales navigator", "pinterest ads",
                       "google ads", "tiktok ads",
                       "google search console",
                       "google tag manager", "youtube analytics",
                       "quando puder", "no seu tempo",
                       "sem correria", "nao precisa correr",
                       "for your information", "lowest priority",
                       "grau baixo", "nao tem urgencia",
                       "pode esperar sem problema",
                       "totalmente tranquilo",
                       "absolutamente sem pressa", "mapa",
                       "desenho", "minuta", "protocolo", "norma",
                       "politica", "fluxo", "cartilha", "apostila",
                       "editar", "formatar", "padronizar",
                       "catalogar", "indexar", "versionar",
                       "faxina", "arrumacao", "pintura",
                       "jardinagem", "contabilidade", "380"]:
            self.assertIn(trecho, readme, trecho)


class ScriptsGeradosVolta13Test(unittest.TestCase):
    def test_gerados_mesma_regra_da_mae(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil",
                                 "funil")
            vigia = carregar_script(destino, "vigia_wake")
            for idioma in WakeIdiomaGraveVolta13Test.GRAVES:
                evento = {"id": "1", "tipo": "rotina",
                          "idioma": idioma}
                self.assertTrue(
                    vigia.processar_eventos([evento])["acorda_agente"],
                    idioma)
            for idioma in WakeIdiomaGrandfatheredVolta13Test.IDIOMAS:
                evento = {"id": "1", "tipo": "rotina",
                          "idioma": idioma}
                self.assertFalse(
                    vigia.processar_eventos([evento])["acorda_agente"],
                    idioma)
            for base in WakeBaseBenignaVolta13Test.BASES:
                tipo = f"{base}_rotina"
                self.assertFalse(vigia.processar_eventos(
                    [{"id": "1", "tipo": tipo}])["acorda_agente"],
                    tipo)
            self.assertTrue(vigia.processar_eventos(
                [{"id": "1", "tipo": "faxina_pix_rotina"}]
            )["acorda_agente"])
            auto = carregar_script(destino, "autocriacao")
            aprovacao = {"aprovado": True, "registro": "ata",
                         "aprovador": ANA}
            for sobrenome, completo in \
                    IdentidadeEsqueletoVolta13Test.CASOS:
                auditor = pessoa(f"Maria {completo}", "p-maria")
                aprovador = pessoa(f"Carlos {sobrenome}", "p-x")
                self.assertFalse(auto.pode_promover(
                    True, auditor, JOAO, sensivel=False,
                    aprovacao={**aprovacao, "aprovador": aprovador}),
                    sobrenome)
            for email, completo in [
                    ("redigido@example.com", "Almeida"),
                    ("redigido@example.com", "Rodrigues")]:
                auditor = pessoa(f"Maria {completo}", "p-maria")
                aprovador = pessoa("Outra Pessoa", "p-x", email)
                self.assertFalse(auto.pode_promover(
                    True, auditor, JOAO, sensivel=False,
                    aprovacao={**aprovacao, "aprovador": aprovador}),
                    email)
            for nome, completo in [("Carlos Farias", "Faria"),
                                   ("Carlos Mello", "Melo"),
                                   ("Carlos Bandeirante",
                                    "Bandeira")]:
                self.assertTrue(auto.pode_promover(
                    True, pessoa(f"Maria {completo}", "p-maria"),
                    JOAO, sensivel=False,
                    aprovacao={**aprovacao,
                               "aprovador": pessoa(nome, "p-x")}),
                    nome)


if __name__ == "__main__":
    unittest.main()
