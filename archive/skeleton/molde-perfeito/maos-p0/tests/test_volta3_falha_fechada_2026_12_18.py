"""Frente A volta 3, falha fechada real, 18/12/2026.

Raiz: desconhecido tratado como benigno. Contrato novo: silencio, medio
sem aprovacao, fonte aprovada, pessoa diferente provada e qualidade
aprovada so com prova positiva no formato exato. Nome completo sozinho,
email sozinho, id em texto, token distintivo de fonte e gravidade
desconhecida nao provam nada. Custo: auditor, criador, dono e
substituto precisam identidade registrada estruturada ou email exato
com nome completo e sobrenome distinto.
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

MARIA = MARIA_REG
JOAO = JOAO_REG
NOTAS = {"utilidade": 9, "clareza": 9, "confianca": 9, "desejo": 9,
         "generico": False, "prova": "print conferido"}


def peca_criada(auto, impacto="operacao"):
    peca = None
    for _ in range(3):
        peca = auto.registrar_problema(
            "tracking", "evento some", impacto=impacto)["peca_criada"]
    return peca


def carregar_script(destino, nome):
    caminho = destino / "scripts" / f"{nome}.py"
    spec = importlib.util.spec_from_file_location(nome + "_volta3",
                                                  caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class QualidadeGenericoTest(unittest.TestCase):
    def test_so_generico_false_expresso_passa(self):
        self.assertTrue(fabrica.gate_qualidade(NOTAS)["aprovado"])
        for generico in [1, "sim", "true", True, 0, "false", None, [],
                         {}, "nao", 0.0]:
            saida = fabrica.gate_qualidade({**NOTAS, "generico": generico})
            self.assertFalse(saida["aprovado"], repr(generico))
            self.assertIn("generico", saida["falhas"], repr(generico))
        sem = {k: v for k, v in NOTAS.items() if k != "generico"}
        self.assertFalse(fabrica.gate_qualidade(sem)["aprovado"])


class PessoaApelidoArbitrarioTest(unittest.TestCase):
    MESMA = [
        ("Bibi Silva", "Beatriz Silva"),
        ("Caco Silva", "Carlos Silva"),
        ("Mimi Silva", "Miriam Silva"),
        ("Tito Silva", "Roberto Silva"),
        ("redigido@example.com", "redigido@example.com"),
        ("Bibi", "Beatriz Silva"),
        ("Maria Souza", "Joao Lima"),
        ("Maria Silva", "Joao Silva"),
        ("Maria [id:1]", "Joao [id:2]"),
        ("redigido@example.com", "redigido@example.com"),
        ("Bibi Silva <redigido@example.com>",
         "Beatriz Silva <redigido@example.com>"),
        ({"nome": "Bibi Silva", "id_registrado": "p-1"},
         {"nome": "Beatriz Silva", "id_registrado": "p-2"}),
        ({"nome": "Bibi Silva", "id_registrado": "p-1",
          "fonte_registro": "inventada"},
         {"nome": "Beatriz Silva", "id_registrado": "p-2",
          "fonte_registro": "inventada"}),
        ({"nome": "Bibi Silva", "id_registrado": "p-1",
          "fonte_registro": "crm datastorm"},
         {"nome": "Beatriz Silva", "id_registrado": "p-1",
          "fonte_registro": "crm datastorm"}),
    ]
    DIFERENTE = [
        (MARIA, JOAO),
        # Contrato substituido na volta 7: Bibi Silva e Beatriz
        # Silva com mesmo sobrenome completo nao provam diferente.
    ]

    def test_apelido_arbitrario_nao_promove_nem_plantao(self):
        for auditor, criador in self.MESMA:
            self.assertTrue(fabrica._mesma_pessoa(auditor, criador),
                            f"{auditor} x {criador}")
            auto = fabrica.Autocriacao()
            peca = peca_criada(auto)
            saida = auto.promover(peca["id"], teste_ok=True,
                                  auditor=auditor, criador=criador,
                                  depois={"erros": 0}, aprovacao=APROVACAO)
            self.assertFalse(saida["promovida"],
                             f"{auditor} x {criador}")
            with self.assertRaises(ValueError,
                                   msg=f"{auditor} x {criador}"):
                fabrica.Plantao(auditor, criador, "08h as 21h", "bastao")

    def test_diferente_provado_promove_e_plantao_aceita(self):
        for auditor, criador in self.DIFERENTE:
            self.assertFalse(fabrica._mesma_pessoa(auditor, criador),
                             f"{auditor} x {criador}")
            auto = fabrica.Autocriacao()
            peca = peca_criada(auto)
            saida = auto.promover(peca["id"], teste_ok=True,
                                  auditor=auditor, criador=criador,
                                  depois={"erros": 0}, aprovacao=APROVACAO)
            self.assertTrue(saida["promovida"],
                            f"{auditor} x {criador}")
            plantao = fabrica.Plantao(auditor, criador,
                                      "08h as 21h", "bastao")
            self.assertNotEqual(plantao.dono, plantao.substituto)


class WakeDesconhecidoTest(unittest.TestCase):
    GRAVES = [
        {"id": "1", "tipo": "rotina", "urgent": 1},
        {"id": "2", "tipo": "rotina", "hot_lead": 1},
        {"id": "3", "tipo": "rotina", "lead_quente": 1},
        {"id": "4", "tipo": "rotina", "offline": 1},
        {"id": "5", "tipo": "rotina", "critical": 1},
        {"id": "6", "tipo": "rotina", "error": 1},
        {"id": "7", "tipo": "rotina", "suspenso": 1},
        {"id": "8", "tipo": "rotina", "priority": 90},
        {"id": "9", "tipo": "rotina", "mortes": 1},
        {"id": "10", "tipo": "rotina", "perdas": 1},
        {"id": "11", "tipo": "rotina", "clientes_insatisfeitos": 1},
        {"id": "12", "tipo": "rotina", "xyz": 5},
        {"id": "13", "tipo": "rotina", "xyz": "ok"},
        {"id": "14", "tipo": "rotina", "detalhe": {"xyz": 2}},
        {"id": "15", "tipo": "rotina", "xyz": 0},
    ]
    LEGITIMOS = [
        {"id": "a", "tipo": "rotina", "ambiente": "producao"},
        {"id": "b", "tipo": "rotina", "origem": "whatsapp"},
        {"id": "c", "tipo": "rotina", "urgent": 0},
        {"id": "e", "tipo": "rotina", "priority": 10},
        {"id": "f", "tipo": "verificacao_rotina"},
        {"id": "g", "tipo": "rotina", "dono": "Maria Souza"},
        {"id": "h", "tipo": "rotina", "horario": 8},
    ]

    def test_desconhecido_numerico_e_ingles_acordam(self):
        for evento in self.GRAVES:
            saida = fabrica.Wake().processar([evento])
            self.assertTrue(saida["acorda_agente"], str(evento))

    def test_benigno_provado_dorme(self):
        for evento in self.LEGITIMOS:
            saida = fabrica.Wake().processar([evento])
            self.assertFalse(saida["acorda_agente"], str(evento))
            self.assertEqual(saida["silencio_provado"], 1, str(evento))

    def test_recorrencia_mesmo_erro_horario_novo_acorda(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "wake.json"
            wake = fabrica.Wake(caminho_estado=caminho)
            primeiro = wake.processar(
                [{"id": "e", "tipo": "erro", "horario": 8}])
            self.assertTrue(primeiro["acorda_agente"])
            repetido = wake.processar(
                [{"id": "e", "tipo": "erro", "horario": 8}])
            self.assertFalse(repetido["acorda_agente"])
            self.assertEqual(repetido["duplicados"], 1)
            recorrencia = wake.processar(
                [{"id": "e", "tipo": "erro", "horario": 20}])
            self.assertTrue(recorrencia["acorda_agente"])
            relido = json.loads(caminho.read_text(encoding="utf-8"))
            self.assertEqual(relido["wakes"], 2)
            wake2 = fabrica.Wake(caminho_estado=caminho)
            self.assertFalse(wake2.processar(
                [{"id": "e", "tipo": "erro", "horario": 20}])
                ["acorda_agente"])
            self.assertTrue(wake2.processar(
                [{"id": "e", "tipo": "erro", "horario": 21}])
                ["acorda_agente"])
            rotina = fabrica.Wake()
            self.assertFalse(rotina.processar(
                [{"id": "r", "tipo": "rotina", "horario": 8}])
                ["acorda_agente"])
            self.assertFalse(rotina.processar(
                [{"id": "r", "tipo": "rotina", "horario": 20}])
                ["acorda_agente"])


class ContornoDesconhecidoTest(unittest.TestCase):
    def test_contexto_desconhecido_sobe_alto_com_aprovacao(self):
        for contexto in [{"xyz": 5}, {"urgent": 1}, {"hot_lead": 1},
                         {"mortes": 2}, {"xyz": "ok"},
                         {"detalhe": {"xyz": 1}}, {"xyz": 0}]:
            plano = fabrica.plano_contorno("perfil travado", contexto)
            self.assertEqual(plano["risco"], "alto", str(contexto))
            self.assertTrue(plano["aprovacao_necessaria"], str(contexto))

    def test_contexto_benigno_provado_segue_medio(self):
        for contexto in [{"ambiente": "producao"},
                         {"dono": "Maria Souza"},
                         {"urgent": 0}, {"priority": 10},
                         {"tentativas": 2}]:
            plano = fabrica.plano_contorno("perfil travado", contexto)
            self.assertEqual(plano["risco"], "medio", str(contexto))
            self.assertFalse(plano["aprovacao_necessaria"], str(contexto))


class FontesAllowlistTest(unittest.TestCase):
    def _conferir(self, fonte, nome="Empresa A"):
        return fabrica.conferir_identidade([
            {"nome": nome, "identificador": "1", "fonte": fonte},
            {"nome": nome, "identificador": "1", "fonte": "google.com"}])

    def test_sistema_nomeado_falso_nao_aprova(self):
        for fonte in ["crm inventado", "sistema qwerty", "registro xyzabc",
                      "documento prefeitura falsa",
                      "pagina instagram falsa", "consulta cnpj falsa",
                      "consulta inventada", "cnpj", "crm empresa",
                      "site oficial acquaheat"]:
            saida = self._conferir(fonte)
            self.assertFalse(saida["aprovado"], fonte)
            self.assertIn(fonte, saida["fontes_nao_provadas"], fonte)

    def test_allowlist_e_consulta_cnpj_aprovam(self):
        for fonte in ["crm datastorm", "sistema nyroh",
                      "documento da prefeitura", "pagina no instagram",
                      "consulta cnpj", "consulta cnpj receita federal",
                      "registro na receita federal",
                      "certidao junta comercial"]:
            self.assertTrue(self._conferir(fonte)["aprovado"], fonte)
        vinculado = self._conferir("site oficial acquaheat",
                                   nome="Acquaheat")
        self.assertTrue(vinculado["aprovado"])


class PlantaoGravidadeTest(unittest.TestCase):
    def test_desconhecida_e_alta_plausivel_acionam_dono(self):
        plantao = fabrica.Plantao(MARIA, JOAO, "08h as 21h", "bastao")
        for gravidade in ["P1", "sev1", "nivel5", "5", 5, "risco morte",
                          "catastrofico", "imediato", "urgentissimo",
                          "media", "xyz", "grave", "alto", "critical"]:
            saida = plantao.acionar("alerta", gravidade)
            self.assertEqual(saida["responsavel"], "Maria Souza",
                             str(gravidade))

    def test_baixa_provada_e_nao_grave_caem_no_substituto(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "plantao.jsonl"
            plantao = fabrica.Plantao(MARIA, JOAO, "08h as 21h",
                                      "fila e risco")
            for gravidade in ["baixa", "baixo", "risco baixo", "leve",
                              "normal", "rotina", "nao grave",
                              "sem gravidade", "gravidade baixa"]:
                saida = plantao.acionar("alerta", gravidade,
                                        caminho_registro=caminho)
                self.assertEqual(saida["responsavel"], "Joao Lima",
                                 gravidade)
                self.assertEqual(saida["prova_relida"]["responsavel"],
                                 "Joao Lima", gravidade)


class RessalvasTest(unittest.TestCase):
    def test_adaptador_campo_extra_rejeita(self):
        adaptador = fabrica.AdaptadorFixture("crm")
        registro = adaptador.fixture_exemplo()
        adaptador.escrever_simulado(registro)
        for extra in [{"apagar": True}, {"xyz": 1}, {"enviar": "sim"}]:
            with self.assertRaises(ValueError, msg=str(extra)):
                adaptador.escrever_simulado({**registro, **extra})
            with self.assertRaises(ValueError, msg=str(extra)):
                fabrica.AdaptadorFixture("crm", [{**registro, **extra}])

    def test_piloto_bool_e_extra_rejeitam(self):
        base = {"abordados": 1000, "respostas": 20, "vendas": 3,
                "erros": 1, "custo_wake": 6, "qualidade": 9}
        self.assertEqual(fabrica.avaliar_piloto(base)["decisao"],
                         "escalar")
        for metrica in [{**base, "vendas": True},
                        {**base, "qualidade": False},
                        {**base, "apagar": True}, None, []]:
            with self.assertRaises(ValueError, msg=repr(metrica)):
                fabrica.avaliar_piloto(metrica)
        with self.assertRaises(ValueError):
            fabrica.avaliar_piloto(base, custo_maximo_por_venda=True)


class FalsoPositivoVolta3Test(unittest.TestCase):
    def test_legitimos_nomeados_nao_travam(self):
        for impacto in ["revisar e anuncio", "update internal report",
                        "criar relatorio interno detalhado",
                        "create detailed internal report"]:
            self.assertTrue(fabrica._impacto_liberado(impacto), impacto)
        for impacto in ["criar e anuncio", "update external report",
                        "criar anuncio detalhado"]:
            self.assertFalse(fabrica._impacto_liberado(impacto), impacto)
        relatorio = fabrica.medir_falso_positivo()
        for amostra in ["fixture_legitima", "fixture_variacao_real",
                        "amostra_legitima_ampla", "amostra_auditor"]:
            self.assertEqual(
                relatorio[amostra]["total"]["falso_positivo"], 0,
                amostra)
        self.assertEqual(
            relatorio["amostra_auditor"]["total"]["total"], 1684)


class ScriptsGeradosVolta3Test(unittest.TestCase):
    def test_gerados_mesma_regra_da_mae(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil",
                                 "funil")
            vigia = carregar_script(destino, "vigia_wake")
            for evento in WakeDesconhecidoTest.GRAVES:
                self.assertTrue(
                    vigia.processar_eventos([evento])["acorda_agente"],
                    str(evento))
            for evento in WakeDesconhecidoTest.LEGITIMOS:
                self.assertFalse(
                    vigia.processar_eventos([evento])["acorda_agente"],
                    str(evento))
            primeiro = vigia.processar_eventos(
                [{"id": "e", "tipo": "erro", "horario": 8}])
            self.assertTrue(primeiro["acorda_agente"])
            self.assertFalse(vigia.processar_eventos(
                [{"id": "e", "tipo": "erro", "horario": 8}],
                vistos=primeiro["vistos"])["acorda_agente"])
            self.assertTrue(vigia.processar_eventos(
                [{"id": "e", "tipo": "erro", "horario": 20}],
                vistos=primeiro["vistos"])["acorda_agente"])
            auto = carregar_script(destino, "autocriacao")
            for auditor, criador in PessoaApelidoArbitrarioTest.MESMA:
                self.assertFalse(auto.pode_promover(
                    True, auditor, criador, sensivel=False,
                    aprovacao=APROVACAO), f"{auditor} x {criador}")
            for auditor, criador in PessoaApelidoArbitrarioTest.DIFERENTE:
                self.assertTrue(auto.pode_promover(
                    True, auditor, criador, sensivel=False,
                    aprovacao=APROVACAO),
                    f"{auditor} x {criador}")
            qualidade = carregar_script(destino, "qualidade")
            notas = {k: v for k, v in NOTAS.items() if k != "prova"}
            self.assertTrue(qualidade.aprovado(notas, "prova"))
            for generico in [1, "sim", "true", True, 0, None, []]:
                self.assertFalse(qualidade.aprovado(
                    {**notas, "generico": generico}, "prova"),
                    repr(generico))
            sem = {k: v for k, v in notas.items() if k != "generico"}
            self.assertFalse(qualidade.aprovado(sem, "prova"))


if __name__ == "__main__":
    unittest.main()
