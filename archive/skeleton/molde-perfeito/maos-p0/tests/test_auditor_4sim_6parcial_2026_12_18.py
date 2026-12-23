"""Frente A volta 2, auditor 4 sim 6 parcial, 18/12/2026.

Contratos substituidos nesta volta, marcados aqui: nome incompleto e
papel sozinho nao provam pessoa diferente, fonte generica em par nao
aprova, interno qualifica so objeto vizinho, chave grave presente
acorda, numero em texto no contorno e parseado, qualidade gerada exige
os quatro criterios da mae.
"""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

from maos_p0 import fabrica

# Contrato substituido na volta 4: declaracao e email nao provam
# pessoa diferente, so id em registro local verificavel. Aprovacao
# expressa registrada sempre na autocriacao.
_REGISTRO_PESSOAS = {"fonte": "crm datastorm",
                     "ids": ["p-maria", "p-joao"]}
MARIA_REG = {"nome": "Maria Souza", "id_registrado": "p-maria",
             "fonte_registro": "crm datastorm",
             "registro": _REGISTRO_PESSOAS}
JOAO_REG = {"nome": "Joao Lima", "id_registrado": "p-joao",
            "fonte_registro": "crm datastorm",
            "registro": _REGISTRO_PESSOAS}
# Contrato substituido na volta 5: aprovacao True solto e aprovador
# em texto livre nao promovem, aprovador precisa identidade
# registrada distinta de criador e auditor.
ANA_REG = {"nome": "Ana Reis", "id_registrado": "p-ana",
           "fonte_registro": "crm datastorm",
           "registro": {"fonte": "crm datastorm",
                        "ids": ["p-maria", "p-joao", "p-ana"]}}
APROVACAO = {"aprovado": True, "registro": "ata de aprovacao",
             "aprovador": ANA_REG}


def peca_criada(auto, impacto="operacao"):
    peca = None
    for _ in range(3):
        peca = auto.registrar_problema(
            "tracking", "evento some", impacto=impacto)["peca_criada"]
    return peca


def carregar_script(destino, nome):
    caminho = destino / "scripts" / f"{nome}.py"
    spec = importlib.util.spec_from_file_location(nome, caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class AutocriacaoInternoVizinhoTest(unittest.TestCase):
    FUROS = [
        "criar relatorio interno anuncio",
        "atualizar cadastro interno anuncio",
        "preparar rascunho interno comando",
        "criar documento interno email",
        "atualizar painel interno cadastro",
        "organizar lista interna pagina",
        "relatorio interno anuncio criado",
        "anuncio interno relatorio criado",
        "criar relatorio interno e anuncio",
        "atualizar relatorio interno base",
        "criar relatorio interno, anuncio",
        "criar anuncio, relatorio interno",
        "atualizar cadastro interno e pagina",
    ]
    LEGITIMOS = [
        "atualizar cadastro interno",
        "criar relatorio interno e anuncio interno",
        "criar anuncio interno, relatorio interno",
        "analisar anuncio e email",
        "revisar e corrigir pagina",
        "anuncio interno criado",
        "organizar lista interna e pagina interna",
    ]

    def test_interno_vaza_para_vizinho_trava_e_nao_promove(self):
        for impacto in self.FUROS:
            self.assertFalse(fabrica._impacto_liberado(impacto), impacto)
            auto = fabrica.Autocriacao()
            peca = peca_criada(auto)
            auto.registrar_problema("tracking", "evento some",
                                    impacto=impacto)
            self.assertTrue(auto.fila[0]["aprovacao_necessaria"], impacto)
            sem = auto.promover(peca["id"], teste_ok=True,
                                auditor=MARIA_REG,
                                criador=JOAO_REG, depois={"erros": 0})
            self.assertFalse(sem["promovida"], impacto)
            com = auto.promover(peca["id"], teste_ok=True,
                                auditor=MARIA_REG,
                                criador=JOAO_REG, depois={"erros": 0},
                                aprovacao=APROVACAO)
            self.assertTrue(com["promovida"], impacto)

    def test_legitimo_qualificado_no_vizinho_promove(self):
        for impacto in self.LEGITIMOS:
            self.assertTrue(fabrica._impacto_liberado(impacto), impacto)


class PessoaApelidoTest(unittest.TestCase):
    MESMA = [
        ("Cris", "Cristina"), ("Pri", "Priscila"), ("Pedrao", "Pedro"),
        ("Dani", "Daniel"), ("Dani", "Daniela"), ("Fer", "Fernanda"),
        ("Ale", "Alexandre"), ("Thi", "Thiago"), ("Lipe", "Felipe"),
        ("Nanda", "Fernanda"), ("Joe", "John"), ("Johnny", "Joao"),
        ("Joe", "Joao"), ("Mary", "Maria"), ("Bob", "Roberto"),
        ("Cris Souza", "Cristina Lima"), ("Bob Silva", "Roberto Souza"),
        ("Joao Silva", "redigido@example.com"),
        ("Maria Silva", "redigido@example.com"),
        ("Pedro Santos", "redigido@example.com"),
        ("Maria", "Joao"), ("auditor", "criador"),
        ("Kael", "substituto"),
    ]
    # Contrato substituido na volta 3: nome completo sozinho, email
    # sozinho e id em texto nao provam diferente. So email exato com
    # nome completo e sobrenome distinto, ou identidade registrada
    # estruturada distinta.
    DIFERENTE = [
        (MARIA_REG,
         JOAO_REG),
        ({"nome": "Cristina Souza", "id_registrado": "p-cristina",
          "fonte_registro": "crm datastorm",
          "registro": {"fonte": "crm datastorm",
                       "ids": ["p-cristina", "p-pedro"]}},
         {"nome": "Pedro Lima", "id_registrado": "p-pedro",
          "fonte_registro": "crm datastorm",
          "registro": {"fonte": "crm datastorm",
                       "ids": ["p-cristina", "p-pedro"]}}),
        # Contrato substituido na volta 7: Maria Silva e Joao Silva
        # com mesmo sobrenome completo nao provam diferente, mesmo
        # registrados com ids distintos.
    ]

    def test_apelido_e_incompleto_nao_promovem(self):
        for auditor, criador in self.MESMA:
            self.assertTrue(fabrica._mesma_pessoa(auditor, criador),
                            f"{auditor} x {criador}")
            auto = fabrica.Autocriacao()
            peca = peca_criada(auto)
            saida = auto.promover(peca["id"], teste_ok=True,
                                  auditor=auditor, criador=criador,
                                  depois={"erros": 0})
            self.assertFalse(saida["promovida"],
                             f"{auditor} x {criador}")

    def test_diferente_provado_promove_e_plantao_aceita(self):
        for auditor, criador in self.DIFERENTE:
            self.assertFalse(fabrica._mesma_pessoa(auditor, criador),
                             f"{auditor} x {criador}")
        plantao = fabrica.Plantao(MARIA_REG, JOAO_REG,
                                  "08h as 21h", "bastao")
        self.assertEqual(plantao.substituto, "Joao Lima")
        for dono, substituto in [("Cris", "Cristina"),
                                 ("Pedrao", "Pedro"),
                                 ("Maria", "Joao")]:
            with self.assertRaises(ValueError,
                                   msg=f"{dono} x {substituto}"):
                fabrica.Plantao(dono, substituto, "08h as 21h", "bastao")


class WakeGraveMascaradoTest(unittest.TestCase):
    GRAVES = [
        {"id": "1", "tipo": "rotina", "urgente": 1},
        {"id": "2", "tipo": "rotina", "cliente_quente": 1},
        {"id": "3", "tipo": "rotina", "grave": 1},
        {"id": "4", "tipo": "rotina", "sensivel": 1},
        {"id": "5", "tipo": "rotina", "detalhe": {"urgente": 1}},
        {"id": "6", "tipo": "rotina", "erro_critico": "ok"},
        {"id": "7", "tipo": "rotina", "online": False},
        {"id": "8", "tipo": "rotina", "ativo": False},
        {"id": "9", "tipo": "rotina", "status": "offline"},
        {"id": "10", "tipo": "rotina", "sensivel": "1"},
    ]
    LEGITIMOS = [
        {"id": "1", "tipo": "rotina", "origem": "whatsapp"},
        {"id": "2", "tipo": "verificacao_rotina"},
        {"id": "3", "tipo": "monitoramento_rotina"},
        {"id": "4", "tipo": "atualizacao_rotina"},
        {"id": "5", "tipo": "rotina", "urgente": 0},
        {"id": "6", "tipo": "rotina", "risco": "baixo"},
        {"id": "7", "tipo": "rotina", "online": True, "ativo": True},
    ]

    def test_grave_mascarado_acorda(self):
        for evento in self.GRAVES:
            self.assertTrue(
                fabrica.Wake().processar([evento])["acorda_agente"],
                str(evento))

    def test_legitimo_dorme_e_atualizacao_sozinha_acorda(self):
        for evento in self.LEGITIMOS:
            self.assertFalse(
                fabrica.Wake().processar([evento])["acorda_agente"],
                str(evento))
        self.assertTrue(fabrica.Wake().processar(
            [{"id": "9", "tipo": "atualizacao"}])["acorda_agente"])

    def test_duplicado_conteudo_novo_acorda_com_prova_relida(self):
        with tempfile.TemporaryDirectory() as tmp:
            estado = Path(tmp) / "wake.json"
            wake = fabrica.Wake(caminho_estado=estado)
            self.assertTrue(wake.processar(
                [{"id": "x", "tipo": "erro", "descricao": "a"}]
            )["acorda_agente"])
            novo = wake.processar(
                [{"id": "x", "tipo": "erro", "descricao": "b novo"}])
            self.assertTrue(novo["acorda_agente"])
            relido = json.loads(estado.read_text(encoding="utf-8"))
            self.assertEqual(relido["wakes"], 2)
            wake2 = fabrica.Wake(caminho_estado=estado)
            exato = wake2.processar(
                [{"id": "x", "tipo": "erro", "descricao": "b novo"}])
            self.assertFalse(exato["acorda_agente"])
            self.assertEqual(exato["duplicados"], 1)

    def test_sem_id_gera_hash_sem_excecao(self):
        self.assertTrue(fabrica.Wake().processar(
            [{"tipo": "erro"}])["acorda_agente"])
        self.assertFalse(fabrica.Wake().processar(
            [{"tipo": "rotina"}])["acorda_agente"])


class ContornoContextoTest(unittest.TestCase):
    def test_contexto_grave_mascarado_sobe(self):
        for contexto in [{"urgente": 1}, {"quantidade": "100"},
                         {"dinheiro": "1000"}, {"dinheiro": "1.000"},
                         {"interno": False}, {"teste": False},
                         {"rotina": False},
                         {"detalhe": {"cliente_quente": 1}},
                         {"online": False}]:
            plano = fabrica.plano_contorno("perfil travado", contexto)
            self.assertEqual(plano["risco"], "alto", str(contexto))
            self.assertTrue(plano["aprovacao_necessaria"], str(contexto))

    def test_contexto_benigno_segue_medio(self):
        for contexto in [{"quantidade": "2"}, {"status": "operacao normal"},
                         {"urgente": 0}, {"interno": True},
                         {"risco": "baixo"}]:
            plano = fabrica.plano_contorno("perfil travado", contexto)
            self.assertEqual(plano["risco"], "medio", str(contexto))
            self.assertFalse(plano["aprovacao_necessaria"], str(contexto))


class FontesEspecificasTest(unittest.TestCase):
    def _conferir(self, fonte_a, fonte_b, nome="Empresa A"):
        return fabrica.conferir_identidade([
            {"nome": nome, "identificador": "1", "fonte": fonte_a},
            {"nome": nome, "identificador": "1", "fonte": fonte_b}])

    def test_generico_em_par_e_dominio_parcial_nao_aprovam(self):
        casos = [
            (("empresa", "contrato"), "Empresa A"),
            (("email", "calendario"), "Empresa A"),
            (("site oficial", "registro interno"), "Empresa A"),
            (("crm", "sistema interno"), "Empresa A"),
            (("site da empresa", "google.com"), "Empresa A"),
            (("solar.com.br", "google.com"), "Acquaheat Solar"),
            (("silva.com.br", "google.com"), "Silva"),
            (("central.com.br", "google.com"), "Central"),
        ]
        for par, nome in casos:
            resultado = self._conferir(par[0], par[1], nome=nome)
            self.assertFalse(resultado["aprovado"], f"{par} {nome}")
            self.assertTrue(resultado["fontes_nao_provadas"],
                            f"{par} {nome}")

    def test_legitima_especifica_aprova_com_outra_distinta(self):
        casos = [
            (("registro na receita federal", "google.com"), "Empresa A"),
            (("documento da prefeitura", "google.com"), "Empresa A"),
            (("certidao junta comercial", "google.com"), "Empresa A"),
            (("pagina no instagram", "google.com"), "Empresa A"),
            (("acqua-heat.com.br", "google.com"), "Acquaheat"),
            (("crm datastorm", "sistema nyroh"), "Empresa A"),
        ]
        for par, nome in casos:
            resultado = self._conferir(par[0], par[1], nome=nome)
            self.assertTrue(resultado["aprovado"], f"{par} {nome}")
            self.assertEqual(len(resultado["fontes_distintas"]), 2,
                             f"{par} {nome}")
        mesma = self._conferir("pagina no instagram",
                               "perfil oficial do instagram")
        self.assertFalse(mesma["aprovado"])
        self.assertEqual(len(mesma["fontes_distintas"]), 1)


class QualidadeEPlantaoTest(unittest.TestCase):
    def test_qualidade_mae_um_criterio_e_invalida_reprovam(self):
        self.assertFalse(fabrica.gate_qualidade(
            {"clareza": 9, "prova": "x"})["aprovado"])
        for entrada in [None, [], "x", 9,
                        {"utilidade": "9", "clareza": 9, "confianca": 9,
                         "desejo": 9, "prova": "x"}]:
            self.assertFalse(fabrica.gate_qualidade(entrada)["aprovado"],
                             repr(entrada))
        self.assertTrue(fabrica.gate_qualidade(
            {"utilidade": 9, "clareza": 9, "confianca": 9, "desejo": 9,
             "generico": False, "prova": "x"})["aprovado"])

    def test_plantao_gravidade_aciona_dono(self):
        for gravidade in ["alto", "alta", "emergencia", "critical",
                          "urgent", "fatal", "grave", "risco alto"]:
            plantao = fabrica.Plantao(MARIA_REG, JOAO_REG,
                                      "08h as 21h", "bastao")
            self.assertEqual(
                plantao.acionar("alerta", gravidade)["responsavel"],
                "Maria Souza", gravidade)
        plantao = fabrica.Plantao(MARIA_REG, JOAO_REG,
                                  "08h as 21h", "bastao")
        self.assertEqual(
            plantao.acionar("alerta", "baixa")["responsavel"], "Joao Lima")


class ScriptsGeradosParidadeTest(unittest.TestCase):
    def test_gerados_mesma_regra_da_mae(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil", "funil")
            vigia = carregar_script(destino, "vigia_wake")
            for evento in WakeGraveMascaradoTest.GRAVES:
                self.assertTrue(
                    vigia.processar_eventos([evento])["acorda_agente"],
                    str(evento))
            for evento in WakeGraveMascaradoTest.LEGITIMOS:
                self.assertFalse(
                    vigia.processar_eventos([evento])["acorda_agente"],
                    str(evento))
            self.assertTrue(vigia.processar_eventos(
                [{"tipo": "erro"}])["acorda_agente"])
            primeiro = vigia.processar_eventos(
                [{"id": "x", "tipo": "erro", "descricao": "a"}])
            novo = vigia.processar_eventos(
                [{"id": "x", "tipo": "erro", "descricao": "b"}],
                vistos=primeiro["vistos"])
            self.assertTrue(novo["acorda_agente"])
            auto = carregar_script(destino, "autocriacao")
            for auditor, criador in PessoaApelidoTest.MESMA:
                self.assertFalse(auto.pode_promover(
                    True, auditor, criador, sensivel=False),
                    f"{auditor} x {criador}")
            for auditor, criador in PessoaApelidoTest.DIFERENTE:
                self.assertTrue(auto.pode_promover(
                    True, auditor, criador, sensivel=False,
                    aprovacao=APROVACAO),
                    f"{auditor} x {criador}")
            qualidade = carregar_script(destino, "qualidade")
            self.assertFalse(qualidade.aprovado({"clareza": 9}, "prova"))
            self.assertTrue(qualidade.aprovado(
                {"utilidade": 9, "clareza": 9, "confianca": 9,
                 "desejo": 9, "generico": False}, "prova"))
            for notas, prova in [(None, None), ([], "x"), ("x", "y"),
                                 ({"utilidade": "9", "clareza": 9,
                                   "confianca": 9, "desejo": 9}, "prova"),
                                 ({"utilidade": True, "clareza": 9,
                                   "confianca": 9, "desejo": 9}, "prova")]:
                self.assertFalse(qualidade.aprovado(notas, prova),
                                 repr(notas))


class FalsoPositivoAuditorTest(unittest.TestCase):
    def test_fixture_e_amostra_auditor_taxa_zero(self):
        relatorio = fabrica.medir_falso_positivo()
        self.assertEqual(
            relatorio["fixture_legitima"]["total"]["total"], 67)
        self.assertEqual(
            relatorio["fixture_legitima"]["total"]["falso_positivo"], 0)
        self.assertEqual(
            relatorio["fixture_variacao_real"]["total"]["total"], 52)
        self.assertEqual(
            relatorio["fixture_variacao_real"]["total"]
            ["falso_positivo"], 0)
        self.assertEqual(
            relatorio["amostra_legitima_ampla"]["total"]["total"], 32)
        self.assertEqual(
            relatorio["amostra_legitima_ampla"]["total"]
            ["falso_positivo"], 0)
        amostra = relatorio["amostra_auditor"]
        # Amostra ampliada nas voltas 3 e 4 com falso positivo nomeado.
        self.assertEqual(amostra["total"]["total"], 1684)
        self.assertEqual(amostra["total"]["falso_positivo"], 0)
        self.assertEqual(amostra["total"]["taxa"], 0.0)


if __name__ == "__main__":
    unittest.main()
