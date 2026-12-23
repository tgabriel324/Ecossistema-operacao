"""Frente A volta 9, auditor 3 sim 7 parcial, 18/12/2026.

Sobrenome So, Ouza, Sua, simbolo inicial, confusivel inicial e
partido nao provam diferente de Maria Souza, email idem. Host
business e ads da Meta e a mesma familia de facebook, meta e
instagram. Plantao urgente posterior vence negacao anterior.
Falso positivo simetrico: wake e contorno benigno nomeado dorme
e fica medio, fonte em ordem reversa aprova, plantao baixa
nomeada cai no substituto, impacto interno da equipe libera.
Contrato substituido nesta volta: amostra do auditor cresce de
143 para 174 com os legitimos nomeados, total antigo atualizado
nos testes anteriores. Volta 10 amplia a amostra de 174 para 211.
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


def promover_com(aprovador):
    auto = fabrica.Autocriacao()
    peca = peca_criada(auto)
    return auto.promover(
        peca["id"], teste_ok=True, auditor=MARIA, criador=JOAO,
        depois={"erros": 0},
        aprovacao={"aprovado": True, "registro": "ata",
                   "aprovador": aprovador})


def carregar_script(destino, nome):
    caminho = destino / "scripts" / f"{nome}.py"
    spec = importlib.util.spec_from_file_location(nome + "_volta9",
                                                  caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class IdentidadeSobrenomePartidoTest(unittest.TestCase):
    SOBRENOMES = ["So", "So.", "Ouza", "Sua", "$ouza", "$0uz4",
                  "S ouza", "Ƨouza", "ꓢouza"]
    EMAILS = ["redigido@example.com", "redigido@example.com",
              "redigido@example.com", "redigido@example.com",
              "redigido@example.com"]

    def test_sobrenome_nao_prova_diferente(self):
        contraditorios = [pessoa(f"Carlos {s}", "p-x")
                          for s in self.SOBRENOMES]
        contraditorios += [pessoa("Outra Pessoa", "p-x", e)
                           for e in self.EMAILS]
        for contraditorio in contraditorios:
            self.assertTrue(
                fabrica._mesma_pessoa(contraditorio, MARIA),
                str(contraditorio))
            self.assertFalse(promover_com(contraditorio)["promovida"],
                             str(contraditorio))
        for sobrenome in ["So", "$ouza", "Ƨouza"]:
            with self.assertRaises(ValueError):
                fabrica.Plantao(
                    MARIA, pessoa(f"Carlos {sobrenome}", "p-x"),
                    "08h as 21h", "bastao")

    def test_relacao_e_simbolo_inicial(self):
        for curto in ["so", "ouza", "sua", "$ouza", "$0uz4",
                      "Ƨouza", "ꓢouza"]:
            self.assertTrue(
                fabrica._sobrenome_relacionado(curto, "souza"), curto)
        self.assertEqual(fabrica._sem_acento("Ƨouza"), "Souza")
        self.assertEqual(fabrica._sem_acento("ꓢouza"), "Souza")
        self.assertIn("souza", fabrica._sobrenomes_nome(
            fabrica._tokens_pessoa("Carlos S ouza")))

    def test_sobrenome_claro_diferente_segue_distinto(self):
        for nome, email in [("Carlos Lima", "redigido@example.com"),
                            ("Carlos Silva", "redigido@example.com"),
                            ("Ana Reis", "redigido@example.com")]:
            self.assertFalse(
                fabrica._mesma_pessoa(pessoa(nome, "p-x", email), MARIA),
                nome)
        self.assertFalse(fabrica._sobrenome_relacionado(
            "reis", "rodrigues"))
        self.assertFalse(fabrica._sobrenome_relacionado(
            "lima", "souza"))
        self.assertFalse(fabrica._sobrenome_relacionado(
            "silva", "silveira"))

    def test_registro_duplicado_partido_reprova(self):
        registros = [
            {"fonte": "crm datastorm", "pessoas": [
                {"nome": "Maria Souza", "id_registrado": "p-maria"},
                {"nome": "Carlos S ouza",
                 "id_registrado": "p-joao"}]},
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


class FontesFamiliaMetaTest(unittest.TestCase):
    HOSTS = ["business.facebook.com/adsmanager", "ads.facebook.com",
             "business.instagram.com"]
    FAMILIA = ["facebook", "meta", "instagram", "facebook.com",
               "meta.com", "instagram.com",
               "pagina oficial facebook", "conta oficial instagram",
               "meta ads", "meta conta", "facebook pagina",
               "instagram conta"]

    def _conferir(self, fonte, outra="google.com"):
        return fabrica.conferir_identidade([
            {"nome": "Empresa A", "identificador": "1",
             "fonte": fonte},
            {"nome": "Empresa A", "identificador": "1",
             "fonte": outra}])

    def test_host_meta_mesma_familia_uma_fonte(self):
        for host in self.HOSTS:
            for outra in self.FAMILIA:
                resultado = self._conferir(host, outra=outra)
                self.assertFalse(resultado["aprovado"],
                                 f"{host} x {outra}")
                self.assertEqual(
                    len(resultado["fontes_distintas"]), 1,
                    f"{host} x {outra}")
            self.assertTrue(self._conferir(host)["aprovado"], host)

    def test_facebook_e_instagram_produto_distinto(self):
        self.assertTrue(self._conferir(
            "facebook pagina", outra="instagram conta")["aprovado"])


class FontesOrdemReversaTest(unittest.TestCase):
    PARES = [("meta conta", "google.com"),
             ("asaas conta", "google.com"),
             ("hubspot sistema", "google.com"),
             ("mercadopago conta", "google.com"),
             ("bling sistema", "google.com"),
             ("google painel", "registro na receita federal"),
             ("stripe conta", "google.com"),
             ("facebook pagina", "google.com"),
             ("instagram conta", "google.com"),
             ("youtube studio", "google.com")]
    MESMA = [("meta conta", "meta ads"),
             ("asaas conta", "asaas.com"),
             ("hubspot sistema", "hubspot.com"),
             ("mercadopago conta", "mercadopago.com.br"),
             ("bling sistema", "bling.com.br"),
             ("google painel", "google.com"),
             ("stripe conta", "stripe.com"),
             ("facebook pagina", "facebook.com"),
             ("instagram conta", "instagram.com"),
             ("youtube studio", "youtube.com")]

    def _conferir(self, fonte, outra):
        return fabrica.conferir_identidade([
            {"nome": "Empresa A", "identificador": "1",
             "fonte": fonte},
            {"nome": "Empresa A", "identificador": "1",
             "fonte": outra}])

    def test_ordem_reversa_aprova_com_distinta(self):
        for fonte, outra in self.PARES:
            self.assertTrue(
                self._conferir(fonte, outra)["aprovado"], fonte)

    def test_ordem_reversa_mesma_entidade_nao_aprova(self):
        for fonte, outra in self.MESMA:
            resultado = self._conferir(fonte, outra)
            self.assertFalse(resultado["aprovado"],
                             f"{fonte} x {outra}")
            self.assertEqual(len(resultado["fontes_distintas"]), 1,
                             f"{fonte} x {outra}")
        for fonte in ["inventado conta", "qwerty sistema",
                      "youtube studio falso"]:
            self.assertFalse(
                self._conferir(fonte, "google.com")["aprovado"], fonte)


class PlantaoUrgentePosteriorTest(unittest.TestCase):
    def test_urgente_posterior_vence_negacao_anterior(self):
        plantao = fabrica.Plantao(MARIA, JOAO, "08h as 21h", "bastao")
        for gravidade in ["nao grave, urgente",
                          "não grave, urgente",
                          "nao critico, urgente",
                          "sem gravidade, urgente",
                          "nao grave e urgente"]:
            self.assertEqual(
                plantao.acionar("alerta", gravidade)["responsavel"],
                "Maria Souza", gravidade)
        for gravidade in ["nao grave", "nao critico",
                          "urgencia baixa", "pouco urgente",
                          "nao urgente", "nao e urgente"]:
            self.assertEqual(
                plantao.acionar("alerta", gravidade)["responsavel"],
                "Joao Lima", gravidade)

    def test_baixa_nomeada_substituto_com_prova(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "plantao.jsonl"
            plantao = fabrica.Plantao(MARIA, JOAO, "08h as 21h",
                                      "fila e risco")
            for gravidade in ["urgencia leve", "sem impacto",
                              "impacto nenhum", "nao critico",
                              "sem criticidade",
                              "pode ficar para depois", "quando der",
                              "prioridade p4", "urgencia nenhuma",
                              "urgencia zero", "apenas registro",
                              "so registro", "só registro"]:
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
        for gravidade in ["critico", "com impacto", "impacto alto",
                          "com criticidade", "urgencia alta",
                          "prioridade p1", "prioridade p2",
                          "nao pode ficar para depois",
                          "quando der, urgente",
                          "apenas registro, urgente",
                          "urgencia leve, urgente"]:
            self.assertEqual(
                plantao.acionar("alerta", gravidade)["responsavel"],
                "Maria Souza", gravidade)


class WakeContornoBenignoVolta9Test(unittest.TestCase):
    CONTEXTOS = [{"regiao": "minas gerais"}, {"regiao": "sudeste"},
                 {"idioma": "fr"}]
    TIPOS = ["verificacao_semanal", "resumo_semanal",
             "checklist_rotina", "coleta_rotina",
             "exportacao_rotina", "importacao_rotina"]

    def test_benigno_dorme_e_fica_medio(self):
        for contexto in self.CONTEXTOS:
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
            self.assertFalse(plano["aprovacao_necessaria"], tipo)

    def test_vizinho_grave_acorda_e_sobe(self):
        for tipo in ["erro_semanal", "urgente_semanal",
                     "coleta_erro", "checklist_critico"]:
            evento = {"id": "1", "tipo": tipo}
            self.assertTrue(
                fabrica.Wake().processar([evento])["acorda_agente"],
                tipo)
        for contexto in [{"regiao": "minas gerais", "clientes": 0},
                         {"idioma": "fr", "status": "saude critica"}]:
            evento = {"id": "1", "tipo": "rotina", **contexto}
            self.assertTrue(
                fabrica.Wake().processar([evento])["acorda_agente"],
                str(contexto))
            plano = fabrica.plano_contorno("perfil travado", contexto)
            self.assertEqual(plano["risco"], "alto", str(contexto))


class ImpactoEquipeVolta9Test(unittest.TestCase):
    def test_interno_da_equipe_libera(self):
        for impacto in ["organizar planilha interna da equipe",
                        "montar pauta interna da equipe",
                        "consolidar dados internos da equipe"]:
            self.assertTrue(fabrica._impacto_liberado(impacto),
                            impacto)

    def test_vizinho_fronteira_nao_libera(self):
        for impacto in ["anuncio da equipe", "email da equipe",
                        "organizar planilha externa da equipe",
                        "montar pauta externa da equipe",
                        "consolidar dados externos da equipe"]:
            self.assertFalse(fabrica._impacto_liberado(impacto),
                             impacto)


class FalsoPositivoDocsVolta9Test(unittest.TestCase):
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

    def test_readme_volta9(self):
        raiz = Path(__file__).resolve().parents[2]
        readme = " ".join(
            (raiz / "README.md").read_text(encoding="utf-8").split())
        for trecho in ["Volta 9 do auditor", "S ouza",
                       "ads.facebook.com", "business.instagram.com",
                       "nao grave, urgente", "minas gerais",
                       "verificacao_semanal", "youtube studio",
                       "urgencia leve", "pode ficar para depois",
                       "planilha interna da equipe", "211"]:
            self.assertIn(trecho, readme, trecho)


class ScriptsGeradosVolta9Test(unittest.TestCase):
    def test_gerados_mesma_regra_da_mae(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil",
                                 "funil")
            vigia = carregar_script(destino, "vigia_wake")
            for contexto in WakeContornoBenignoVolta9Test.CONTEXTOS:
                evento = {"id": "1", "tipo": "rotina", **contexto}
                self.assertFalse(
                    vigia.processar_eventos([evento])["acorda_agente"],
                    str(contexto))
            for tipo in WakeContornoBenignoVolta9Test.TIPOS:
                evento = {"id": "1", "tipo": tipo}
                self.assertFalse(
                    vigia.processar_eventos([evento])["acorda_agente"],
                    tipo)
            auto = carregar_script(destino, "autocriacao")
            aprovacao = {"aprovado": True, "registro": "ata",
                         "aprovador": ANA}
            self.assertTrue(auto.pode_promover(
                True, MARIA, JOAO, sensivel=False,
                aprovacao=aprovacao))
            for aprovador in [pessoa("Carlos So", "p-x"),
                              pessoa("Carlos $ouza", "p-x"),
                              pessoa("Carlos S ouza", "p-x"),
                              pessoa("Outra Pessoa", "p-x",
                                     "redigido@example.com")]:
                self.assertFalse(auto.pode_promover(
                    True, MARIA, JOAO, sensivel=False,
                    aprovacao={**aprovacao, "aprovador": aprovador}),
                    str(aprovador))


if __name__ == "__main__":
    unittest.main()
