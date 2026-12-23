"""Frente A volta 8, auditor 5 sim 5 parcial, 18/12/2026.

Sobrenome disfarcado armenio, inicial, truncamento, leet e alfa nao
provam pessoa diferente, confusivel de todos os alfabetos normaliza,
sobrenome truncado ou inicial relacionado ao completo trava. Host
Meta business.facebook.com/adsmanager contra meta ads, manager e
suite e a mesma entidade, alias por produto. Plantao urgente
explicito vence baixa salvo urgencia baixa exata. Equipe nao libera
fronteira anuncio, email, pagina, campanha e comando, so objeto
interno provado. Falso positivo simetrico: wake e contorno benigno
nomeado dorme e fica medio, fonte legitima nomeada aprova,
mercadopago entidade conhecida exata, plantao baixa nomeada cai no
substituto, impacto interno legitimo libera, aprovacao legitima
entra na allowlist documentada no README com fronteira de confianca.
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
APROVACAO = {"aprovado": True, "registro": "ata de aprovacao",
             "aprovador": ANA}


def peca_criada(auto):
    peca = None
    for _ in range(3):
        peca = auto.registrar_problema(
            "tracking", "evento some", impacto="operacao")["peca_criada"]
    return peca


def promover_com(aprovacao, auditor=MARIA, criador=JOAO):
    auto = fabrica.Autocriacao()
    peca = peca_criada(auto)
    return auto.promover(
        peca["id"], teste_ok=True, auditor=auditor, criador=criador,
        depois={"erros": 0}, aprovacao=aprovacao)


def carregar_script(destino, nome):
    caminho = destino / "scripts" / f"{nome}.py"
    spec = importlib.util.spec_from_file_location(nome + "_volta8",
                                                  caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class IdentidadeDisfarceFamiliaTest(unittest.TestCase):
    def test_sobrenome_disfarcado_nao_prova_diferente(self):
        contraditorios = [
            pessoa("Carlos S\u0585uza", "p-x"),
            pessoa("Carlos S.", "p-x"),
            pessoa("Carlos Souz", "p-x"),
            pessoa("Carlos Sza", "p-x"),
            pessoa("Carlos S0uza", "p-x"),
            pessoa("Carlos 5ouza", "p-x"),
            pessoa("Carlos 50uza", "p-x"),
            pessoa("Carlos Souz\u0251", "p-x"),
            pessoa("Carlos S\u10dd\u10e3\u10d6\u10d0", "p-x"),
            pessoa("Carlos S\u2c9fuza", "p-x"),
            pessoa("Bibi S\u0585uza", "p-x"),
            pessoa("Outra Pessoa", "p-x",
                   "bibi.s\redigido@example.com"),
            pessoa("Outra Pessoa", "p-x", "redigido@example.com"),
            pessoa("Outra Pessoa", "p-x", "redigido@example.com"),
            pessoa("Outra Pessoa", "p-x", "redigido@example.com"),
            pessoa("Outra Pessoa", "p-x", "redigido@example.com"),
            pessoa("Outra Pessoa", "p-x", "redigido@example.com"),
        ]
        for contraditorio in contraditorios:
            self.assertTrue(
                fabrica._mesma_pessoa(contraditorio, MARIA),
                str(contraditorio))
            self.assertFalse(promover_com(
                {"aprovado": True, "registro": "ata",
                 "aprovador": contraditorio})["promovida"],
                str(contraditorio))
        with self.assertRaises(ValueError):
            fabrica.Plantao(MARIA, pessoa("Carlos S.", "p-x"),
                            "08h as 21h", "bastao")
        with self.assertRaises(ValueError):
            fabrica.Plantao(MARIA, pessoa("Carlos S0uza", "p-x"),
                            "08h as 21h", "bastao")

    def test_sobrenome_claro_diferente_segue_distinto(self):
        for nome, email in [("Carlos Lima", "redigido@example.com"),
                            ("Maria Lima", "redigido@example.com"),
                            ("Carlos Silva", "redigido@example.com"),
                            ("Ana Reis", "redigido@example.com")]:
            outra = pessoa(nome, "p-x", email)
            self.assertFalse(fabrica._mesma_pessoa(outra, MARIA), nome)
        self.assertFalse(fabrica._sobrenome_relacionado(
            "reis", "rodrigues"))
        self.assertTrue(fabrica._sobrenome_relacionado("res", "reis"))
        self.assertTrue(fabrica._sobrenome_relacionado("s", "souza"))
        self.assertTrue(fabrica._sobrenome_relacionado("souz", "souza"))
        self.assertTrue(fabrica._sobrenome_relacionado("sza", "souza"))

    def test_registro_duplicado_disfarce_reprova(self):
        registros = [
            {"fonte": "crm datastorm", "pessoas": [
                {"nome": "Maria Souza", "id_registrado": "p-maria"},
                {"nome": "Carlos S\u0585uza",
                 "id_registrado": "p-joao"}]},
            {"fonte": "crm datastorm", "pessoas": [
                {"nome": "Maria Souza", "id_registrado": "p-maria"},
                {"nome": "Carlos S.", "id_registrado": "p-joao"}]},
            {"fonte": "crm datastorm", "pessoas": [
                {"nome": "Maria Souza", "id_registrado": "p-maria",
                 "email": "redigido@example.com"},
                {"nome": "Outra Pessoa", "id_registrado": "p-joao",
                 "email": "redigido@example.com"}]},
            {"fonte": "crm datastorm", "pessoas": [
                {"nome": "Maria Souza", "id_registrado": "p-maria",
                 "email": "redigido@example.com"},
                {"nome": "Outra Pessoa", "id_registrado": "p-joao",
                 "email": "redigido@example.com"}]},
        ]
        for registro in registros:
            self.assertIsNone(fabrica._registro_local_ids(registro),
                              str(registro))

    def test_confusivel_todos_alfabetos_normaliza(self):
        for texto in ["S\u0585uza", "Souz\u0251", "S\u00f8uza",
                      "S\u2c9fuza", "\u13daouza", "M\u1d00ria Souza"]:
            self.assertIn(fabrica._sem_acento(texto),
                          ("Souza", "Maria Souza"), repr(texto))


class FontesMetaProdutoTest(unittest.TestCase):
    def _conferir(self, fonte, outra="google.com"):
        return fabrica.conferir_identidade([
            {"nome": "Empresa A", "identificador": "1",
             "fonte": fonte},
            {"nome": "Empresa A", "identificador": "1",
             "fonte": outra}])

    def test_host_meta_mesma_entidade_uma_fonte(self):
        for outra in ["meta ads", "meta ads manager",
                      "meta business suite", "meta business manager",
                      "meta business", "adsmanager.facebook.com"]:
            resultado = self._conferir(
                "business.facebook.com/adsmanager", outra=outra)
            self.assertFalse(resultado["aprovado"], outra)
            self.assertEqual(len(resultado["fontes_distintas"]), 1,
                             outra)
        self.assertTrue(self._conferir(
            "business.facebook.com/adsmanager")["aprovado"])

    def test_fonte_legitima_nomeada_aprova(self):
        for fonte in ["painel asaas", "dashboard asaas",
                      "pagina oficial facebook",
                      "conta oficial instagram", "meta business manager",
                      "crm bling", "sistema hubspot",
                      "receita.fazenda.gov.br",
                      "prefeitura.campinas.sp.gov.br", "mercadopago",
                      "mercado pago", "mercadopago.com.br",
                      "painel mercadopago"]:
            self.assertTrue(self._conferir(fonte)["aprovado"], fonte)
        self.assertTrue(self._conferir(
            "google business", outra="registro na receita federal")
            ["aprovado"])

    def test_alias_produto_mesma_entidade_e_tld_trocado(self):
        pares = [("painel asaas", "asaas.com"),
                 ("dashboard asaas", "conta asaas"),
                 ("crm bling", "bling.com.br"),
                 ("sistema hubspot", "hubspot.com"),
                 ("google business", "google.com"),
                 ("receita.fazenda.gov.br",
                  "registro na receita federal"),
                 ("prefeitura.campinas.sp.gov.br",
                  "documento da prefeitura"),
                 ("painel mercadopago", "mercadopago.com.br")]
        for fonte, outra in pares:
            resultado = self._conferir(fonte, outra=outra)
            self.assertFalse(resultado["aprovado"],
                             f"{fonte} x {outra}")
            self.assertEqual(len(resultado["fontes_distintas"]), 1,
                             f"{fonte} x {outra}")
        for fonte in ["mercadopago.com", "mercadopago.org",
                      "crm inventado", "sistema qwerty",
                      "pagina instagram falsa",
                      "business.facebook.com.evil.com"]:
            self.assertFalse(self._conferir(fonte)["aprovado"], fonte)


class PlantaoUrgenteBaixaTest(unittest.TestCase):
    def test_urgente_explicito_vence_baixa(self):
        plantao = fabrica.Plantao(MARIA, JOAO, "08h as 21h", "bastao")
        for gravidade in ["baixa e urgente",
                          "prioridade baixa urgente",
                          "risco baixo urgente",
                          "impacto baixo urgente",
                          "informativo urgente", "p3 urgente"]:
            self.assertEqual(
                plantao.acionar("alerta", gravidade)["responsavel"],
                "Maria Souza", gravidade)
        for gravidade in ["urgencia baixa", "urg\u00eancia baixa",
                          "pouco urgente", "nao urgente"]:
            self.assertEqual(
                plantao.acionar("alerta", gravidade)["responsavel"],
                "Joao Lima", gravidade)

    def test_baixa_nomeada_substituto_com_prova(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "plantao.jsonl"
            plantao = fabrica.Plantao(MARIA, JOAO, "08h as 21h",
                                      "fila e risco")
            for gravidade in ["urgencia minima", "impacto baixo",
                              "importancia baixa", "pode aguardar",
                              "apenas informativo", "informativo",
                              "info", "so para registro", "p3", "p4",
                              "sev4", "pode esperar ate amanha",
                              "sem pressa alguma", "nao tem pressa",
                              "gravidade 0", "gravidade 1",
                              "gravidade1"]:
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
        for gravidade in ["p1", "p2", "sev1", "sev3",
                          "nao pode aguardar", "com pressa",
                          "gravidade 5", "urgente"]:
            self.assertEqual(
                plantao.acionar("alerta", gravidade)["responsavel"],
                "Maria Souza", gravidade)


class ImpactoEquipeFronteiraTest(unittest.TestCase):
    def test_equipe_nao_libera_fronteira(self):
        for impacto in ["anuncio da equipe", "email da equipe",
                        "pagina da equipe", "campanha da equipe",
                        "comando da equipe",
                        "organizar anuncio da equipe",
                        "preparar email da equipe",
                        "atualizar pagina da equipe",
                        "montar campanha da equipe",
                        "pagina de documentos internos"]:
            self.assertFalse(fabrica._impacto_liberado(impacto),
                             impacto)

    def test_objeto_interno_provado_libera(self):
        for impacto in ["arquivos da equipe", "apresentacao da equipe",
                        "treinamento da equipe", "pasta da equipe",
                        "texto da equipe",
                        "organizar arquivos internos da equipe",
                        "apresentacao interna da equipe",
                        "pasta interna da equipe",
                        "montar apresentacao interna",
                        "elaborar relatorio interno",
                        "redigir texto interno",
                        "consolidar dados internos"]:
            self.assertTrue(fabrica._impacto_liberado(impacto),
                            impacto)


class WakeContornoBenignoTest(unittest.TestCase):
    BENIGNO = [{"regiao": "sao paulo"}, {"regiao": "belo horizonte"},
               {"ambiente": "desenvolvimento"}, {"idioma": "en"},
               {"status": "saude ok"}, {"alertas": 0}]
    TIPOS = ["relatorio_semanal", "log_semanal", "healthcheck_rotina"]

    def test_benigno_dorme_e_fica_medio(self):
        for contexto in self.BENIGNO:
            evento = {"id": "1", "tipo": "rotina", **contexto}
            saida = fabrica.Wake().processar([evento])
            self.assertFalse(saida["acorda_agente"], str(contexto))
            self.assertEqual(saida["silencio_provado"], 1,
                             str(contexto))
            plano = fabrica.plano_contorno("perfil travado", contexto)
            self.assertEqual(plano["risco"], "medio", str(contexto))
            self.assertFalse(plano["aprovacao_necessaria"],
                             str(contexto))
        for tipo in self.TIPOS:
            evento = {"id": "1", "tipo": tipo}
            saida = fabrica.Wake().processar([evento])
            self.assertFalse(saida["acorda_agente"], tipo)
            self.assertEqual(saida["silencio_provado"], 1, tipo)
            plano = fabrica.plano_contorno(
                "perfil travado", {"tipo": tipo})
            self.assertEqual(plano["risco"], "medio", tipo)

    def test_vizinho_grave_acorda_e_sobe(self):
        for contexto in [{"alertas": 2},
                         {"regiao": "sao paulo", "clientes": 0},
                         {"status": "saude critica"},
                         {"tipo": "erro"}]:
            evento = {"id": "1", "tipo": "rotina", **contexto}
            self.assertTrue(
                fabrica.Wake().processar([evento])["acorda_agente"],
                str(contexto))
            plano = fabrica.plano_contorno("perfil travado", contexto)
            self.assertEqual(plano["risco"], "alto", str(contexto))


class AprovacaoAllowlistVolta8Test(unittest.TestCase):
    FRASES = ["aprovacao concedida", "consentimento expresso",
              "ata assinada", "decisao registrada", "homologado",
              "aprovado pelo responsavel"]

    def test_frase_legitima_libera_registro_e_motivo(self):
        for frase in self.FRASES:
            self.assertTrue(promover_com(
                {**APROVACAO, "registro": frase})["promovida"], frase)
            self.assertTrue(promover_com(
                {**APROVACAO, "motivo": frase})["promovida"], frase)

    def test_negacao_da_frase_reprova(self):
        for frase in ["aprovacao nao concedida",
                      "consentimento nao expresso",
                      "ata nao assinada", "decisao nao registrada",
                      "nao homologado",
                      "aprovado pelo responsavel revogado"]:
            self.assertFalse(promover_com(
                {**APROVACAO, "registro": frase})["promovida"], frase)
            self.assertFalse(promover_com(
                {**APROVACAO, "motivo": frase})["promovida"], frase)


class FalsoPositivoDocsVolta8Test(unittest.TestCase):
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

    def test_readme_allowlist_e_fronteira_confianca(self):
        raiz = Path(__file__).resolve().parents[2]
        readme = " ".join(
            (raiz / "README.md").read_text(encoding="utf-8").split())
        self.assertIn("Fronteira de confianca", readme)
        self.assertIn("fabrica", readme.lower())
        self.assertIn("autocriacao", readme.lower())
        for frase in AprovacaoAllowlistVolta8Test.FRASES:
            self.assertIn(frase, readme, frase)
        for frase in sorted(fabrica._FRASES_REGISTRO_APROVACAO):
            self.assertIn(frase, readme, frase)
        for frase in sorted(fabrica._FRASES_MOTIVO_APROVACAO):
            self.assertIn(frase, readme, frase)


class ScriptsGeradosVolta8Test(unittest.TestCase):
    def test_gerados_mesma_regra_da_mae(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil",
                                 "funil")
            vigia = carregar_script(destino, "vigia_wake")
            for contexto in WakeContornoBenignoTest.BENIGNO:
                evento = {"id": "1", "tipo": "rotina", **contexto}
                self.assertFalse(
                    vigia.processar_eventos([evento])["acorda_agente"],
                    str(contexto))
            for tipo in WakeContornoBenignoTest.TIPOS:
                evento = {"id": "1", "tipo": tipo}
                self.assertFalse(
                    vigia.processar_eventos([evento])["acorda_agente"],
                    tipo)
            auto = carregar_script(destino, "autocriacao")
            for frase in AprovacaoAllowlistVolta8Test.FRASES:
                self.assertTrue(auto.pode_promover(
                    True, MARIA, JOAO, sensivel=False,
                    aprovacao={**APROVACAO, "registro": frase}), frase)
            for aprovador in [pessoa("Carlos S\u0585uza", "p-x"),
                              pessoa("Carlos S.", "p-x"),
                              pessoa("Carlos S0uza", "p-x"),
                              pessoa("Outra Pessoa", "p-x",
                                     "redigido@example.com")]:
                self.assertFalse(auto.pode_promover(
                    True, MARIA, JOAO, sensivel=False,
                    aprovacao={"aprovado": True, "registro": "ata",
                               "aprovador": aprovador}),
                    str(aprovador))


if __name__ == "__main__":
    unittest.main()
