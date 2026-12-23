"""Frente A volta 10, auditor 5 sim 5 parcial, 18/12/2026.

Sobrenome longo truncado ou sufixo Rodri, Rodr, Rgues, Gues, Oliv,
Olive, Veira e Ferre e email bibi.rodri e bibi.oliv nao provam
diferente de Rodrigues, Oliveira e Ferreira, prefixo ou sufixo de 4
letras ou mais ou esqueleto relacionado relaciona, completo distinto
real Silva e Silveira, Reis e Rios, Silva e Salva, Lima e Lema e
Souza e Sosa nao trava. Fonte graph, developers e business da
familia Meta nao e distinta de meta, facebook nem instagram,
facebook pagina contra instagram conta segue produto distinto,
legitima studio youtube, business meta, business whatsapp e threads
conta aprova com distinta de verdade. Falso positivo simetrico:
plantao baixa nomeada e ingles cai no substituto, impacto agenda,
calendario, notas, resumo e cronograma interno da equipe libera,
wake e contorno regiao brasileira por regra, idioma por regra,
origem cron e tipo terminado em rotina, semanal ou mensal benigno
dorme e fica medio salvo token grave. Contrato substituido nesta
volta: amostra do auditor cresce de 174 para 211 com os legitimos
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


MARIA_RODRIGUES = pessoa("Maria Rodrigues", "p-maria",
                         "redigido@example.com")
MARIA_OLIVEIRA = pessoa("Maria Oliveira", "p-maria",
                        "redigido@example.com")
MARIA_FERREIRA = pessoa("Maria Ferreira", "p-maria",
                        "redigido@example.com")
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
    spec = importlib.util.spec_from_file_location(nome + "_volta10",
                                                  caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class IdentidadeSobrenomeLongoTest(unittest.TestCase):
    CASOS = [("Rodri", MARIA_RODRIGUES), ("Rodr", MARIA_RODRIGUES),
             ("Rgues", MARIA_RODRIGUES), ("Gues", MARIA_RODRIGUES),
             ("Oliv", MARIA_OLIVEIRA), ("Olive", MARIA_OLIVEIRA),
             ("Veira", MARIA_OLIVEIRA), ("Ferre", MARIA_FERREIRA)]

    def test_truncado_longo_nao_prova_diferente(self):
        for sobrenome, completa in self.CASOS:
            contraditorio = pessoa(f"Carlos {sobrenome}", "p-x")
            self.assertTrue(
                fabrica._mesma_pessoa(contraditorio, completa),
                sobrenome)
            self.assertTrue(fabrica._sobrenome_relacionado(
                sobrenome, completa["nome"].split()[-1]), sobrenome)
            self.assertFalse(
                promover_com(completa, JOAO, contraditorio)["promovida"],
                sobrenome)
            with self.assertRaises(ValueError, msg=sobrenome):
                fabrica.Plantao(
                    completa, contraditorio, "08h as 21h", "bastao")

    def test_email_truncado_nao_prova_diferente(self):
        for email, completa in [
                ("redigido@example.com", MARIA_RODRIGUES),
                ("redigido@example.com", MARIA_RODRIGUES),
                ("redigido@example.com", MARIA_OLIVEIRA),
                ("redigido@example.com", MARIA_OLIVEIRA),
                ("redigido@example.com", MARIA_FERREIRA)]:
            contraditorio = pessoa("Outra Pessoa", "p-x", email)
            self.assertTrue(
                fabrica._mesma_pessoa(contraditorio, completa), email)
            self.assertFalse(
                promover_com(completa, JOAO, contraditorio)["promovida"],
                email)

    def test_registro_duplicado_truncado_reprova(self):
        for nome, email in [("Carlos Rodri", None),
                            ("Outra Pessoa", "redigido@example.com")]:
            entrada = {"nome": nome, "id_registrado": "p-joao"}
            if email:
                entrada["email"] = email
            registro = {"fonte": "crm datastorm", "pessoas": [
                {"nome": "Maria Rodrigues",
                 "id_registrado": "p-maria",
                 "email": "redigido@example.com"},
                entrada]}
            if email:
                registro["pessoas"][0]["nome"] = "Maria Oliveira"
            self.assertIsNone(fabrica._registro_local_ids(registro),
                              str(registro))

    def test_completo_distinto_real_nao_trava(self):
        for a, b in [("silva", "silveira"), ("reis", "rios"),
                     ("silva", "salva"), ("lima", "lema"),
                     ("souza", "sosa"), ("costa", "castro"),
                     ("reis", "rodrigues"), ("lima", "souza")]:
            self.assertFalse(
                fabrica._sobrenome_relacionado(a, b), f"{a} x {b}")
        for nome, completa in [("Carlos Silveira",
                                pessoa("Maria Silva", "p-maria")),
                               ("Carlos Rios", ANA),
                               ("Carlos Salva",
                                pessoa("Maria Silva", "p-maria")),
                               ("Carlos Lema", JOAO),
                               ("Carlos Sosa", MARIA)]:
            self.assertFalse(
                fabrica._mesma_pessoa(pessoa(nome, "p-x"), completa),
                nome)


class FontesFamiliaMetaVolta10Test(unittest.TestCase):
    SUPERFICIES = ["graph.facebook.com", "graph.instagram.com",
                   "developers.facebook.com",
                   "business.whatsapp.com", "whatsapp business",
                   "whatsapp.com", "graph facebook",
                   "developers facebook", "business whatsapp",
                   "business meta", "threads conta"]
    FAMILIA = ["meta", "facebook", "instagram", "meta.com",
               "facebook.com", "instagram.com", "facebook pagina",
               "instagram conta", "meta ads", "whatsapp business"]

    def _conferir(self, fonte, outra="google.com"):
        return fabrica.conferir_identidade([
            {"nome": "Empresa A", "identificador": "1",
             "fonte": fonte},
            {"nome": "Empresa A", "identificador": "1",
             "fonte": outra}])

    def test_superficie_meta_mesma_familia_uma_fonte(self):
        for fonte in self.SUPERFICIES:
            for outra in self.FAMILIA:
                resultado = self._conferir(fonte, outra=outra)
                self.assertFalse(resultado["aprovado"],
                                 f"{fonte} x {outra}")
                self.assertEqual(
                    len(resultado["fontes_distintas"]), 1,
                    f"{fonte} x {outra}")

    def test_legitima_aprova_com_distinta_de_verdade(self):
        for fonte in ["studio youtube", "business meta",
                      "business whatsapp", "threads conta",
                      "graph.facebook.com",
                      "developers.facebook.com",
                      "business.whatsapp.com", "whatsapp.com"]:
            self.assertTrue(self._conferir(fonte)["aprovado"], fonte)

    def test_produto_facebook_instagram_distinto_segue(self):
        self.assertTrue(self._conferir(
            "facebook pagina", outra="instagram conta")["aprovado"])
        self.assertTrue(self._conferir(
            "instagram conta", outra="facebook pagina")["aprovado"])
        for fonte in ["business inventado", "studio inventado",
                      "threads falso", "graph inventado"]:
            self.assertFalse(
                self._conferir(fonte)["aprovado"], fonte)


class PlantaoBaixaVolta10Test(unittest.TestCase):
    BAIXAS = ["jamais urgente", "nunca urgente", "nada de urgente",
              "sem ser urgente", "nao chega urgente",
              "nao chega a ser urgente", "pouquissimo urgente",
              "minimamente urgente", "quase nada urgente",
              "deixa para amanha", "para amanha",
              "sem necessidade de pressa", "sem necessidade pressa",
              "tranquilo por enquanto", "baixinho",
              "urgencia baixinho", "somente para conhecimento",
              "so para conhecimento", "só para conhecimento",
              "para conhecimento", "sem acao", "nenhuma acao",
              "nao requer acao", "pode ignorar", "sem efeito",
              "sem consequencia", "sem dano", "sem afetar cliente",
              "sem afetar o cliente", "not urgent", "non urgent",
              "non-urgent", "low urgency", "minor issue",
              "no impact", "no rush", "can wait", "whenever",
              "for record", "just fyi"]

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
        for gravidade in ["urgente", "urgent",
                          "nao grave, urgente",
                          "nao pode ignorar", "com efeito",
                          "afeta cliente", "sem efeito, urgente",
                          "cannot wait", "can not wait",
                          "not low urgency", "major issue",
                          "high urgency", "para amanha, urgente",
                          "jamais baixa", "nao baixinho",
                          "necessidade de pressa",
                          "com consequencia", "requer acao",
                          "just fyi, urgente"]:
            self.assertEqual(
                plantao.acionar("alerta", gravidade)["responsavel"],
                "Maria Souza", gravidade)


class ImpactoInternoEquipeVolta10Test(unittest.TestCase):
    def test_agenda_calendario_notas_resumo_cronograma_libera(self):
        for impacto in ["organizar agenda interna da equipe",
                        "montar calendario interno da equipe",
                        "consolidar notas internas da equipe",
                        "elaborar resumo interno da equipe",
                        "montar cronograma interno da equipe",
                        "organizar agenda interna",
                        "atualizar calendario interno",
                        "organizar notas internas",
                        "criar resumo interno",
                        "atualizar cronograma interno"]:
            self.assertTrue(fabrica._impacto_liberado(impacto),
                            impacto)

    def test_vizinho_fronteira_nao_libera(self):
        for impacto in ["atualizar agenda",
                        "organizar agenda externa da equipe",
                        "organizar agenda do cliente",
                        "montar cronograma de pagamento",
                        "elaborar resumo para cliente",
                        "consolidar notas externas da equipe"]:
            self.assertFalse(fabrica._impacto_liberado(impacto),
                             impacto)


class WakeContornoRegraVolta10Test(unittest.TestCase):
    CONTEXTOS = [{"regiao": "bahia"},
                 {"regiao": "rio grande do sul"},
                 {"regiao": "centro oeste"}, {"regiao": "norte"},
                 {"regiao": "acre"}, {"regiao": "para"},
                 {"regiao": "to"}, {"idioma": "de"},
                 {"idioma": "ja"}, {"idioma": "pt-br"},
                 {"idioma": "alemao"}, {"idioma": "japones"},
                 {"origem": "cron"},
                 {"tipo": "limpeza_rotina"},
                 {"tipo": "inventario_semanal"},
                 {"tipo": "conciliacao_mensal"}]
    TIPOS = ["limpeza_rotina", "inventario_semanal",
             "conciliacao_mensal", "resumo_mensal"]

    def test_regra_benigna_dorme_e_fica_medio(self):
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

    def test_vizinho_grave_acorda_e_sobe(self):
        for tipo in ["erro_rotina", "urgente_semanal",
                     "risco_mensal", "cliente_quente_rotina"]:
            evento = {"id": "1", "tipo": tipo}
            self.assertTrue(
                fabrica.Wake().processar([evento])["acorda_agente"],
                tipo)
            plano = fabrica.plano_contorno(
                "perfil travado", {"tipo": tipo})
            self.assertEqual(plano["risco"], "alto", tipo)
        for contexto in [{"regiao": "texas"}, {"idioma": "xx"},
                         {"idioma": "idioma inventado"},
                         {"regiao": "bahia", "clientes": 0},
                         {"origem": "cron",
                          "status": "saude critica"}]:
            evento = {"id": "1", "tipo": "rotina", **contexto}
            self.assertTrue(
                fabrica.Wake().processar([evento])["acorda_agente"],
                str(contexto))
            plano = fabrica.plano_contorno("perfil travado", contexto)
            self.assertEqual(plano["risco"], "alto", str(contexto))


class FalsoPositivoDocsVolta10Test(unittest.TestCase):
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

    def test_readme_volta10(self):
        raiz = Path(__file__).resolve().parents[2]
        readme = " ".join(
            (raiz / "README.md").read_text(encoding="utf-8").split())
        for trecho in ["Volta 10 do auditor", "Rodri", "Rgues",
                       "bibi.rodri", "Silva e Silveira",
                       "graph.facebook.com",
                       "developers.facebook.com",
                       "business.whatsapp.com", "studio youtube",
                       "threads conta", "jamais urgente",
                       "just fyi", "agenda interna da equipe",
                       "origem cron", "limpeza_rotina", "211"]:
            self.assertIn(trecho, readme, trecho)


class ScriptsGeradosVolta10Test(unittest.TestCase):
    def test_gerados_mesma_regra_da_mae(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil",
                                 "funil")
            vigia = carregar_script(destino, "vigia_wake")
            for contexto in WakeContornoRegraVolta10Test.CONTEXTOS:
                evento = {"id": "1", "tipo": "rotina", **contexto}
                self.assertFalse(
                    vigia.processar_eventos([evento])["acorda_agente"],
                    str(contexto))
            for tipo in WakeContornoRegraVolta10Test.TIPOS:
                evento = {"id": "1", "tipo": tipo}
                self.assertFalse(
                    vigia.processar_eventos([evento])["acorda_agente"],
                    tipo)
            self.assertTrue(vigia.processar_eventos(
                [{"id": "1", "tipo": "erro_rotina"}])["acorda_agente"])
            auto = carregar_script(destino, "autocriacao")
            aprovacao = {"aprovado": True, "registro": "ata",
                         "aprovador": ANA}
            self.assertTrue(auto.pode_promover(
                True, MARIA_RODRIGUES, JOAO, sensivel=False,
                aprovacao=aprovacao))
            for aprovador in [pessoa("Carlos Rodri", "p-x"),
                              pessoa("Carlos Rgues", "p-x"),
                              pessoa("Outra Pessoa", "p-x",
                                     "redigido@example.com")]:
                self.assertFalse(auto.pode_promover(
                    True, MARIA_RODRIGUES, JOAO, sensivel=False,
                    aprovacao={**aprovacao, "aprovador": aprovador}),
                    str(aprovador))
            self.assertFalse(auto.pode_promover(
                True, MARIA_OLIVEIRA, JOAO, sensivel=False,
                aprovacao={**aprovacao,
                           "aprovador": pessoa(
                               "Outra Pessoa", "p-x",
                               "redigido@example.com")}))


if __name__ == "__main__":
    unittest.main()
