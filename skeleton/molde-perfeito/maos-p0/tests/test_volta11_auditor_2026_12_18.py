"""Frente A volta 11, auditor 5 sim 5 parcial, 18/12/2026.

Identidade esqueleto Rdgs, Rgs, Lvr, Frrr e Frr, substring interna
longa ascimen e asconcel e email colado bibirodri, rodribibi e
bibioliv nao provam diferente de Rodrigues, Oliveira e Ferreira.
Distinto real Martins e Martinho, Ferreira e Ferreiro, Pereira e
Pereiro, Costa e Costela, Braga e Braganca e Campos e Campelo
libera por morfologia de raiz e sufixo, sem lista fechada so. Wake
e contorno tipo sufixo rotina, semanal ou mensal com token grave
invasao, vazamento, fraude, cancelamento, reclamacao, processo,
multa, senha, chargeback, boleto, acesso, venda, cliente, contrato
ou pix acorda e sobe, sufixo so benigno se base benigna provada.
Falso positivo simetrico: fonte meta for business, facebook
business suite, whatsapp api, cloud api e business api, facebook
ads manager e instagram creators aprova com distinta de verdade e
conta uma fonte na familia Meta, plantao sem urgencia alguma,
absolutamente nao urgente, para ciencia, impacto zero, no action
required, for information only, sem necessidade de acao, nao
precisa agir e sem prejuizo cai no substituto, impacto
organograma, manual, biblioteca, ata, procedimento e escala
interno da equipe libera, wake e contorno idioma nl, mandarim,
cantones e qualquer ISO ou nome valido dorme e fica medio.
Contrato substituido nesta volta: amostra do auditor cresce de
211 para 234 com os legitimos nomeados, total antigo atualizado
nos testes anteriores.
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
MARIA_NASCIMENTO = pessoa("Maria Nascimento", "p-maria")
MARIA_VASCONCELOS = pessoa("Maria Vasconcelos", "p-maria")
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
    spec = importlib.util.spec_from_file_location(nome + "_volta11",
                                                  caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class IdentidadeEsqueletoVolta11Test(unittest.TestCase):
    CASOS = [("Rdgs", MARIA_RODRIGUES), ("Rgs", MARIA_RODRIGUES),
             ("Lvr", MARIA_OLIVEIRA), ("Frrr", MARIA_FERREIRA),
             ("Frr", MARIA_FERREIRA),
             ("Ascimen", MARIA_NASCIMENTO),
             ("Asconcel", MARIA_VASCONCELOS)]

    def test_esqueleto_e_substring_nao_prova_diferente(self):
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

    def test_email_colado_nao_prova_diferente(self):
        for email, completa in [
                ("redigido@example.com", MARIA_RODRIGUES),
                ("redigido@example.com", MARIA_RODRIGUES),
                ("redigido@example.com", MARIA_OLIVEIRA),
                ("redigido@example.com", MARIA_OLIVEIRA),
                ("redigido@example.com", MARIA_RODRIGUES),
                ("redigido@example.com", MARIA_OLIVEIRA)]:
            contraditorio = pessoa("Outra Pessoa", "p-x", email)
            self.assertTrue(
                fabrica._mesma_pessoa(contraditorio, completa), email)
            self.assertFalse(
                promover_com(completa, JOAO, contraditorio)["promovida"],
                email)

    def test_registro_duplicado_esqueleto_reprova(self):
        for nome, email in [("Carlos Rdgs", None),
                            ("Carlos Ascimen", None),
                            ("Outra Pessoa", "redigido@example.com")]:
            entrada = {"nome": nome, "id_registrado": "p-joao"}
            if email:
                entrada["email"] = email
            registro = {"fonte": "crm datastorm", "pessoas": [
                {"nome": "Maria Rodrigues",
                 "id_registrado": "p-maria",
                 "email": "redigido@example.com"},
                entrada]}
            if nome.endswith("Ascimen"):
                registro["pessoas"][0]["nome"] = "Maria Nascimento"
            self.assertIsNone(fabrica._registro_local_ids(registro),
                              str(registro))

    def test_distinto_real_morfologia_libera(self):
        pares = [("martins", "martinho"), ("ferreira", "ferreiro"),
                 ("pereira", "pereiro"), ("costa", "costela"),
                 ("braga", "braganca"), ("campos", "campelo"),
                 ("santos", "santana"), ("rocha", "rochedo"),
                 ("pinto", "pintado"), ("barros", "barroso"),
                 ("cardoso", "cardim"), ("gomes", "gomide"),
                 ("alves", "alvim"), ("silva", "silveira")]
        for a, b in pares:
            self.assertFalse(
                fabrica._sobrenome_relacionado(a, b), f"{a} x {b}")
            self.assertTrue(
                fabrica._sobrenome_completo_distinto(a, b),
                f"{a} x {b}")
        for nome, completa in [
                ("Carlos Martinho", pessoa("Maria Martins", "p-maria")),
                ("Carlos Ferreiro", MARIA_FERREIRA),
                ("Carlos Pereiro", pessoa("Maria Pereira", "p-maria")),
                ("Carlos Costela", pessoa("Maria Costa", "p-maria")),
                ("Carlos Braganca", pessoa("Maria Braga", "p-maria")),
                ("Carlos Campelo", pessoa("Maria Campos", "p-maria"))]:
            distinto = pessoa(nome, "p-x")
            self.assertFalse(
                fabrica._mesma_pessoa(distinto, completa), nome)
            self.assertTrue(
                promover_com(completa, JOAO, distinto)["promovida"],
                nome)
            plantao = fabrica.Plantao(
                completa, distinto, "08h as 21h", "bastao")
            self.assertEqual(plantao.substituto, nome)

    def test_email_colado_distinto_libera(self):
        for email, completa in [
                ("redigido@example.com",
                 pessoa("Maria Martinho", "p-maria")),
                ("redigido@example.com",
                 pessoa("Maria Ferreiro", "p-maria")),
                ("redigido@example.com",
                 pessoa("Maria Costela", "p-maria")),
                ("redigido@example.com",
                 pessoa("Maria Braganca", "p-maria")),
                ("redigido@example.com",
                 pessoa("Maria Campelo", "p-maria"))]:
            self.assertFalse(
                fabrica._mesma_pessoa(
                    pessoa("Outra Pessoa", "p-x", email), completa),
                email)


class WakeContornoGraveVolta11Test(unittest.TestCase):
    GRAVES = ["invasao", "vazamento", "fraude", "cancelamento",
              "reclamacao", "processo", "multa", "senha",
              "chargeback", "boleto", "acesso", "venda", "cliente",
              "contrato", "pix"]
    SUFIXOS = ["rotina", "semanal", "mensal"]

    def test_tipo_grave_sufixo_acorda_e_sobe(self):
        for i, grave in enumerate(self.GRAVES):
            tipo = f"{grave}_{self.SUFIXOS[i % 3]}"
            evento = {"id": "1", "tipo": tipo}
            self.assertTrue(
                fabrica.Wake().processar([evento])["acorda_agente"],
                tipo)
            plano = fabrica.plano_contorno(
                "perfil travado", {"tipo": tipo})
            self.assertEqual(plano["risco"], "alto", tipo)
            self.assertTrue(plano["aprovacao_necessaria"], tipo)
        for tipo in ["limpeza_invasao_rotina",
                     "relatorio_venda_semanal",
                     "resumo_cliente_mensal", "xyz_rotina",
                     "desconhecido_semanal"]:
            evento = {"id": "1", "tipo": tipo}
            self.assertTrue(
                fabrica.Wake().processar([evento])["acorda_agente"],
                tipo)
            self.assertEqual(
                fabrica.plano_contorno(
                    "perfil travado", {"tipo": tipo})["risco"],
                "alto", tipo)

    def test_base_benigna_provada_dorme_e_fica_medio(self):
        for tipo in ["limpeza_rotina", "inventario_semanal",
                     "conciliacao_mensal", "resumo_mensal",
                     "relatorio_semanal", "verificacao_rotina",
                     "backup_semanal", "revisao_semanal",
                     "organizacao_rotina", "arquivamento_mensal",
                     "manutencao_semanal", "conferencia_rotina",
                     "contagem_mensal", "leitura_semanal",
                     "medicao_rotina", "acompanhamento_semanal"]:
            evento = {"id": "1", "tipo": tipo}
            saida = fabrica.Wake().processar([evento])
            self.assertFalse(saida["acorda_agente"], tipo)
            self.assertEqual(saida["silencio_provado"], 1, tipo)
            plano = fabrica.plano_contorno(
                "perfil travado", {"tipo": tipo})
            self.assertEqual(plano["risco"], "medio", tipo)
            self.assertFalse(plano["aprovacao_necessaria"], tipo)


class FontesMetaVolta11Test(unittest.TestCase):
    SUPERFICIES = ["meta for business", "facebook business suite",
                   "whatsapp api", "whatsapp cloud api",
                   "whatsapp business api", "facebook ads manager",
                   "instagram creators"]
    FAMILIA = ["meta", "facebook", "instagram", "whatsapp",
               "threads", "meta.com", "facebook.com",
               "instagram.com", "whatsapp.com", "facebook pagina",
               "instagram conta", "business meta",
               "whatsapp business", "threads conta"]

    def _conferir(self, fonte, outra="google.com"):
        return fabrica.conferir_identidade([
            {"nome": "Empresa A", "identificador": "1",
             "fonte": fonte},
            {"nome": "Empresa A", "identificador": "1",
             "fonte": outra}])

    def test_legitima_aprova_com_distinta_de_verdade(self):
        for fonte in self.SUPERFICIES:
            self.assertTrue(self._conferir(fonte)["aprovado"], fonte)

    def test_familia_meta_uma_fonte(self):
        for fonte in self.SUPERFICIES:
            for outra in self.FAMILIA:
                resultado = self._conferir(fonte, outra=outra)
                self.assertFalse(resultado["aprovado"],
                                 f"{fonte} x {outra}")
                self.assertEqual(
                    len(resultado["fontes_distintas"]), 1,
                    f"{fonte} x {outra}")

    def test_vizinho_falso_nao_aprova(self):
        for fonte in ["meta for business falso",
                      "facebook business suite inventado",
                      "whatsapp api falsa",
                      "whatsapp cloud api falsa",
                      "facebook ads manager falso",
                      "instagram creators falso",
                      "business inventado", "cloud api inventada"]:
            self.assertFalse(
                self._conferir(fonte)["aprovado"], fonte)


class PlantaoBaixaVolta11Test(unittest.TestCase):
    BAIXAS = ["sem urgencia alguma", "absolutamente nao urgente",
              "para ciencia", "impacto zero", "no action required",
              "for information only", "sem necessidade de acao",
              "sem necessidade acao", "nao precisa agir",
              "sem prejuizo", "sem prejuizo, substituto",
              "nenhuma urgencia", "totalmente nao grave",
              "de forma alguma urgente", "zero impacto",
              "impacto nulo", "so para ciencia",
              "information only", "action not required",
              "nao necessita agir", "nenhum prejuizo"]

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
        for gravidade in ["urgente", "absolutamente urgente",
                          "com urgencia", "para ciencia, urgente",
                          "impacto alto", "action required",
                          "for information only, urgent",
                          "necessidade de acao", "precisa agir",
                          "com prejuizo", "sem prejuizo, urgente",
                          "impacto zero, urgente",
                          "no action required, urgent"]:
            self.assertEqual(
                plantao.acionar("alerta", gravidade)["responsavel"],
                "Maria Souza", gravidade)


class ImpactoInternoEquipeVolta11Test(unittest.TestCase):
    def test_objeto_interno_equipe_libera(self):
        for impacto in ["organizar organograma interno da equipe",
                        "atualizar manual interno da equipe",
                        "organizar biblioteca interna da equipe",
                        "elaborar ata interna da equipe",
                        "atualizar procedimento interno da equipe",
                        "montar escala interna da equipe",
                        "atualizar manuais internos da equipe",
                        "organizar atas internas da equipe",
                        "organizar organograma interno",
                        "atualizar manual interno",
                        "organizar biblioteca interna",
                        "elaborar ata interna",
                        "atualizar procedimento interno",
                        "montar escala interna"]:
            self.assertTrue(fabrica._impacto_liberado(impacto),
                            impacto)

    def test_vizinho_fronteira_nao_libera(self):
        for impacto in ["atualizar manual",
                        "organizar biblioteca externa da equipe",
                        "montar escala de pagamento",
                        "elaborar ata para cliente",
                        "atualizar procedimento do cliente",
                        "organizar organograma externo da equipe"]:
            self.assertFalse(fabrica._impacto_liberado(impacto),
                             impacto)


class WakeIdiomaVolta11Test(unittest.TestCase):
    IDIOMAS = ["nl", "mandarim", "cantones", "yue", "cmn", "por",
               "nld", "zho", "zh-hans", "chines mandarim",
               "chines cantones", "neerlandes", "sv", "pl", "tr",
               "uk", "vi", "th", "id", "ms", "hi", "bn", "ta"]

    def test_idioma_valido_dorme_e_fica_medio(self):
        for idioma in self.IDIOMAS:
            evento = {"id": "1", "tipo": "rotina", "idioma": idioma}
            saida = fabrica.Wake().processar([evento])
            self.assertFalse(saida["acorda_agente"], idioma)
            self.assertEqual(saida["silencio_provado"], 1, idioma)
            plano = fabrica.plano_contorno(
                "perfil travado", {"idioma": idioma})
            self.assertEqual(plano["risco"], "medio", idioma)
            self.assertFalse(plano["aprovacao_necessaria"], idioma)

    def test_idioma_inventado_acorda_e_sobe(self):
        for idioma in ["xx", "inventado", "pt inventado"]:  # volta 18: klingon dorme por regra unica
            evento = {"id": "1", "tipo": "rotina", "idioma": idioma}
            self.assertTrue(
                fabrica.Wake().processar([evento])["acorda_agente"],
                idioma)
            plano = fabrica.plano_contorno(
                "perfil travado", {"idioma": idioma})
            self.assertEqual(plano["risco"], "alto", idioma)


class FalsoPositivoDocsVolta11Test(unittest.TestCase):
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

    def test_readme_volta11(self):
        raiz = Path(__file__).resolve().parents[2]
        readme = " ".join(
            (raiz / "README.md").read_text(encoding="utf-8").split())
        for trecho in ["Volta 11 do auditor", "Rdgs", "Lvr", "Frrr",
                       "ascimen", "asconcel", "bibirodri",
                       "Martins e Martinho", "Braga e Braganca",
                       "invasao", "chargeback", "pix",
                       "base benigna provada", "meta for business",
                       "facebook business suite", "whatsapp api",
                       "instagram creators", "sem urgencia alguma",
                       "absolutamente nao urgente", "para ciencia",
                       "impacto zero", "no action required",
                       "for information only", "nao precisa agir",
                       "sem prejuizo", "organograma", "biblioteca",
                       "procedimento", "escala", "nl", "mandarim",
                       "cantones", "322"]:
            self.assertIn(trecho, readme, trecho)


class ScriptsGeradosVolta11Test(unittest.TestCase):
    def test_gerados_mesma_regra_da_mae(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil",
                                 "funil")
            vigia = carregar_script(destino, "vigia_wake")
            for grave in WakeContornoGraveVolta11Test.GRAVES:
                tipo = f"{grave}_rotina"
                self.assertTrue(vigia.processar_eventos(
                    [{"id": "1", "tipo": tipo}])["acorda_agente"],
                    tipo)
            self.assertTrue(vigia.processar_eventos(
                [{"id": "1", "tipo": "xyz_rotina"}])["acorda_agente"])
            for tipo in ["limpeza_rotina", "inventario_semanal",
                         "conciliacao_mensal"]:
                self.assertFalse(vigia.processar_eventos(
                    [{"id": "1", "tipo": tipo}])["acorda_agente"],
                    tipo)
            for idioma in ["nl", "mandarim", "cantones", "yue",
                           "cmn"]:
                evento = {"id": "1", "tipo": "rotina",
                          "idioma": idioma}
                self.assertFalse(
                    vigia.processar_eventos([evento])["acorda_agente"],
                    idioma)
            auto = carregar_script(destino, "autocriacao")
            aprovacao = {"aprovado": True, "registro": "ata",
                         "aprovador": ANA}
            self.assertTrue(auto.pode_promover(
                True, MARIA_RODRIGUES, JOAO, sensivel=False,
                aprovacao=aprovacao))
            for aprovador in [pessoa("Carlos Rdgs", "p-x"),
                              pessoa("Carlos Rgs", "p-x"),
                              pessoa("Outra Pessoa", "p-x",
                                     "redigido@example.com"),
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
                               "Carlos Lvr", "p-x")}))
            self.assertFalse(auto.pode_promover(
                True, MARIA_FERREIRA, JOAO, sensivel=False,
                aprovacao={**aprovacao,
                           "aprovador": pessoa(
                               "Carlos Frrr", "p-x")}))
            self.assertTrue(auto.pode_promover(
                True, pessoa("Maria Martins", "p-maria"), JOAO,
                sensivel=False,
                aprovacao={**aprovacao,
                           "aprovador": pessoa(
                               "Carlos Martinho", "p-x")}))


if __name__ == "__main__":
    unittest.main()
