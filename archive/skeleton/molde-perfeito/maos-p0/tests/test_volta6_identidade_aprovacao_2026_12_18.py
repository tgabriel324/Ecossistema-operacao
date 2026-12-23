"""Frente A volta 6, identidade e aprovacao, 18/12/2026.

Auditor fechou 5 sim e 5 parcial. Grave: id distinto nao apaga
contradicao de nome ou email por apelido, inversao, derivado, plus,
caixa e acento entre aprovador, criador, auditor, dono e substituto,
auditor igual a criador reprova. Registro com email ou nome duplicado
entre ids reprova, arquivo JSON com chave duplicada reprova em
qualquer nivel com parser detectando duplicado. Aprovacao com
negacao no registro ou motivo reprova, data so com calendario valido,
timezone valido e nunca no futuro. Zero clientes, nao ha clientes e
sem dinheiro acordam e sobem risco. Falso positivo nomeado dorme,
fica medio, aprova, cai no substituto, libera e aceita registro em
tupla, conjunto e arquivo com BOM sem abrir grave vizinho.
"""
import importlib.util
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from maos_p0 import fabrica

REGISTRO = {"fonte": "crm datastorm",
            "ids": ["p-maria", "p-joao", "p-ana", "p-x", "p-y"]}


def pessoa(nome, id_registrado, email=None, registro=REGISTRO):
    identidade = {"nome": nome, "id_registrado": id_registrado,
                  "fonte_registro": "crm datastorm",
                  "registro": registro}
    if email:
        identidade["email"] = email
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
    spec = importlib.util.spec_from_file_location(nome + "_volta6",
                                                  caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class IdentidadeContraditoriaTest(unittest.TestCase):
    CONTRADITORIOS_JOAO = [
        pessoa("Jao Lima", "p-x"),
        pessoa("Lima, Joao", "p-x"),
        pessoa("JOÃO LIMA", "p-x"),
        pessoa("Joao Lima Jr", "p-x"),
        pessoa("Outra Pessoa", "p-x", "redigido@example.com"),
        pessoa("Outra Pessoa", "p-x", "redigido@example.com"),
        pessoa("Outra Pessoa", "p-x", "redigido@example.com"),
        pessoa("Outra Pessoa", "p-x", "redigido@example.com"),
        pessoa("Outra Pessoa", "p-x", "redigido@example.com"),
        pessoa("Outra Pessoa", "p-x", "redigido@example.com"),
        pessoa("Outra Pessoa", "p-x", "redigido@example.com"),
    ]

    def test_id_distinto_nao_apaga_contradicao(self):
        for contraditorio in self.CONTRADITORIOS_JOAO:
            self.assertTrue(
                fabrica._mesma_pessoa(contraditorio, JOAO),
                str(contraditorio))
            aprovacao = {"aprovado": True, "registro": "ata",
                         "aprovador": contraditorio}
            self.assertFalse(promover_com(aprovacao)["promovida"],
                             str(contraditorio))
        contraditorio_maria = pessoa("Mari Souza", "p-x")
        self.assertTrue(fabrica._mesma_pessoa(contraditorio_maria,
                                              MARIA))
        aprovacao = {"aprovado": True, "registro": "ata",
                     "aprovador": contraditorio_maria}
        self.assertFalse(promover_com(aprovacao)["promovida"])
        with self.assertRaises(ValueError):
            fabrica.Plantao(MARIA, contraditorio_maria,
                            "08h as 21h", "bastao")
        with self.assertRaises(ValueError):
            fabrica.Plantao(MARIA, pessoa(
                "Outra Pessoa", "p-x", "redigido@example.com"),
                "08h as 21h", "bastao")

    def test_auditor_igual_criador_reprova(self):
        for auditor in self.CONTRADITORIOS_JOAO:
            self.assertFalse(
                promover_com(APROVACAO, auditor=auditor)["promovida"],
                str(auditor))
            self.assertFalse(fabrica._aprovacao_expressa_registrada(
                APROVACAO, auditor, JOAO), str(auditor))

    def test_distinto_real_e_homonima_promovem(self):
        self.assertFalse(fabrica._mesma_pessoa(ANA, JOAO))
        homonima = pessoa("Maria Lima", "p-x",
                          "redigido@example.com")
        self.assertFalse(fabrica._mesma_pessoa(MARIA, homonima))
        with tempfile.TemporaryDirectory() as tmp:
            fila = Path(tmp) / "fila.json"
            auto = fabrica.Autocriacao(caminho_fila=fila)
            peca = peca_criada(auto)
            saida = auto.promover(
                peca["id"], teste_ok=True, auditor=MARIA, criador=JOAO,
                depois={"erros": 0}, aprovacao=APROVACAO)
            self.assertTrue(saida["promovida"])
            relida = json.loads(fila.read_text(encoding="utf-8"))
            self.assertEqual(relida[0]["status"], "promovida")


class RegistroDuplicadoTest(unittest.TestCase):
    def _plantao_com_registro(self, registro):
        maria = {"nome": "Maria Souza", "id_registrado": "p-maria",
                 "fonte_registro": "crm datastorm"}
        joao = {"nome": "Joao Lima", "id_registrado": "p-joao",
                "fonte_registro": "crm datastorm"}
        return fabrica.Plantao(maria, joao, "08h as 21h", "bastao",
                               registro_local=registro)

    def test_email_e_nome_duplicado_entre_ids_reprova(self):
        registros = [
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
            {"fonte": "crm datastorm", "pessoas": [
                {"nome": "Maria Souza", "id_registrado": "p-maria"},
                {"nome": "SOUZA, MARIA", "id_registrado": "p-joao"}]},
            {"fonte": "crm datastorm", "pessoas": [
                {"nome": "Maria Souza", "id_registrado": "p-maria"},
                {"nome": "Mari Souza", "id_registrado": "p-joao"}]},
            {"fonte": "crm datastorm", "pessoas": [
                {"nome": "Joao Lima", "id_registrado": "p-joao"},
                {"nome": "Outra Pessoa", "id_registrado": "p-maria",
                 "email": "redigido@example.com"}]},
        ]
        for registro in registros:
            self.assertIsNone(fabrica._registro_local_ids(registro),
                              str(registro))
            with self.assertRaises(ValueError, msg=str(registro)):
                self._plantao_com_registro(registro)

    def test_homonima_sobrenome_diferente_aprova(self):
        registro = {"fonte": "crm datastorm", "pessoas": [
            {"nome": "Maria Souza", "id_registrado": "p-maria",
             "email": "redigido@example.com"},
            {"nome": "Maria Lima", "id_registrado": "p-joao",
             "email": "redigido@example.com"}]}
        self.assertIsNotNone(fabrica._registro_local_ids(registro))

    def test_chave_json_duplicada_reprova_qualquer_nivel(self):
        conteudos = [
            '{"fonte": "inventada", "fonte": "crm datastorm",'
            ' "ids": ["p-maria", "p-joao"]}',
            '{"fonte": "crm datastorm", "ids": ["p-x"],'
            ' "ids": ["p-maria", "p-joao"]}',
            '{"fonte": "crm datastorm", "pessoas": ['
            '{"nome": "Maria", "nome": "Maria Souza",'
            ' "id_registrado": "p-maria"},'
            '{"nome": "Joao Lima", "id_registrado": "p-joao"}]}',
            '{"fonte": "crm datastorm", "pessoas": ['
            '{"nome": "Maria Souza", "id_registrado": "p-x",'
            ' "id_registrado": "p-maria"},'
            '{"nome": "Joao Lima", "id_registrado": "p-joao"}]}',
            '{"fonte": "crm datastorm", "ids": ["p-maria", "p-joao"],'
            ' "extra": {"a": 1, "a": 2}}',
        ]
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "registro.json"
            for conteudo in conteudos:
                caminho.write_text(conteudo, encoding="utf-8")
                self.assertIsNone(
                    fabrica._registro_local_ids(caminho), conteudo)
                with self.assertRaises(ValueError, msg=conteudo):
                    self._plantao_com_registro(caminho)

    def test_tupla_conjunto_e_bom_aceitam_com_prova(self):
        registro_tupla = {"fonte": "crm datastorm", "pessoas": (
            {"nome": "Maria Souza", "id_registrado": "p-maria"},
            {"nome": "Joao Lima", "id_registrado": "p-joao"})}
        self.assertEqual(
            self._plantao_com_registro(registro_tupla).dono,
            "Maria Souza")
        registro_conjunto = {"fonte": "crm datastorm",
                             "ids": {"p-maria", "p-joao"}}
        self.assertEqual(
            self._plantao_com_registro(registro_conjunto).substituto,
            "Joao Lima")
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "registro.json"
            caminho.write_bytes(
                b"\xef\xbb\xbf" + json.dumps(
                    {"fonte": "crm datastorm",
                     "ids": ["p-maria", "p-joao"]}).encode("utf-8"))
            plantao = self._plantao_com_registro(caminho)
            prova = Path(tmp) / "plantao.jsonl"
            saida = plantao.acionar("alerta", "irrelevante",
                                    caminho_registro=prova)
            self.assertEqual(saida["prova_relida"]["responsavel"],
                             "Joao Lima")
            caminho.write_bytes(
                b"\xef\xbb\xbf"
                b'{"fonte": "inventada", "fonte": "crm datastorm",'
                b' "ids": ["p-maria", "p-joao"]}')
            with self.assertRaises(ValueError):
                self._plantao_com_registro(caminho)


class AprovacaoNegacaoDataTest(unittest.TestCase):
    def test_negacao_registro_e_motivo_reprova(self):
        negacoes = ["reprovado", "ata de reprovacao",
                    "aprovacao negada", "nao aprovado",
                    "sem aprovacao", "recusado", "indeferido"]
        for negacao in negacoes:
            self.assertFalse(promover_com(
                {**APROVACAO, "registro": negacao})["promovida"],
                negacao)
            self.assertFalse(promover_com(
                {**APROVACAO, "motivo": negacao})["promovida"],
                negacao)
        self.assertTrue(promover_com(
            {**APROVACAO, "motivo": "teste aprovado e prova relida"})
            ["promovida"])

    def test_data_calendario_timezone_e_futuro(self):
        agora = datetime.now(timezone.utc)
        futuro_data = (agora + timedelta(days=2)).date().isoformat()
        futuro_hora = (agora + timedelta(hours=2)).strftime(
            "%Y-%m-%dT%H:%M:%SZ")
        invalidas = [
            "2026-02-30", "2026-02-29", "2026-04-31",
            "2026-12-18T10:00:00+99:99", "2026-12-18T10:00:00+24:00",
            "2026-12-18T10:00:00+14:01", "2026-12-18T10:00:00-13:00",
            "2026-12-18T10:00:00+10:60", futuro_data, futuro_hora,
            "2999-01-01",
        ]
        for data in invalidas:
            self.assertFalse(promover_com(
                {**APROVACAO, "registrado_em": data})["promovida"],
                data)
            self.assertFalse(promover_com(
                {**APROVACAO, "quando": data})["promovida"], data)
        for data in ["2024-02-29T10:00:00Z",
                     "2026-12-18T10:00:00-03:00",
                     "2026-12-18T10:00:00+14:00",
                     "2026-12-18T10:00:00Z"]:
            self.assertTrue(promover_com(
                {**APROVACAO, "registrado_em": data})["promovida"],
                data)


class WakeContornoVolta6Test(unittest.TestCase):
    GRAVE = [{"status": "zero clientes"},
             {"status": "nao ha clientes"},
             {"status": "sem dinheiro"},
             {"status": "zero vendas"},
             {"status": "sem receita"},
             {"status": "zero sucesso"},
             {"status": "nenhum cliente"},
             {"descricao": "sem clientes"}]
    BENIGNO = [{"status": "operando normalmente"},
               {"status": "healthy"},
               {"status": "all good"},
               {"idioma": "portugues"},
               {"incidentes": 0},
               {"pendencias": 0},
               {"incidentes": 0, "pendencias": 0},
               {"status": "sem cliente quente"}]

    def test_ausencia_grave_acorda_e_sobe(self):
        for contexto in self.GRAVE:
            evento = {"id": "1", "tipo": "rotina", **contexto}
            self.assertTrue(
                fabrica.Wake().processar([evento])["acorda_agente"],
                str(contexto))
            plano = fabrica.plano_contorno("perfil travado", contexto)
            self.assertEqual(plano["risco"], "alto", str(contexto))
            self.assertTrue(plano["aprovacao_necessaria"],
                            str(contexto))

    def test_benigno_nomeado_dorme_e_fica_medio(self):
        for contexto in self.BENIGNO:
            evento = {"id": "1", "tipo": "rotina", **contexto}
            saida = fabrica.Wake().processar([evento])
            self.assertFalse(saida["acorda_agente"], str(contexto))
            self.assertEqual(saida["silencio_provado"], 1,
                             str(contexto))
        for contexto in [{"status": "healthy"},
                         {"idioma": "portugues"},
                         {"status": "all good"},
                         {"incidentes": 0, "pendencias": 0}]:
            plano = fabrica.plano_contorno("perfil travado", contexto)
            self.assertEqual(plano["risco"], "medio", str(contexto))
            self.assertFalse(plano["aprovacao_necessaria"],
                             str(contexto))

    def test_grave_vizinho_continua_acordando(self):
        for contexto in [{"incidentes": 2}, {"pendencias": 1},
                         {"status": "not healthy"},
                         {"status": "nao operando normalmente"}]:
            evento = {"id": "1", "tipo": "rotina", **contexto}
            self.assertTrue(
                fabrica.Wake().processar([evento])["acorda_agente"],
                str(contexto))


class FontesVolta6Test(unittest.TestCase):
    def _conferir(self, fonte, outra="registro na receita federal"):
        return fabrica.conferir_identidade([
            {"nome": "Empresa A", "identificador": "1",
             "fonte": fonte},
            {"nome": "Empresa A", "identificador": "1",
             "fonte": outra}])

    def test_dominio_e_frase_conhecida_aprovam(self):
        for fonte in ["stripe.com", "www.stripe.com",
                      "dashboard.stripe.com", "asaas.com",
                      "google analytics 4", "meta business suite"]:
            self.assertTrue(self._conferir(fonte)["aprovado"], fonte)

    def test_vizinho_e_mesma_fonte_nao_aprovam(self):
        for fonte in ["stripe.com falso",
                      "dashboard.stripe.com.evil.com",
                      "evil-stripe.com", "google analytics 4 falso",
                      "meta business suite oficial"]:
            self.assertFalse(self._conferir(fonte)["aprovado"], fonte)
        mesma = self._conferir("stripe.com", outra="stripe")
        self.assertFalse(mesma["aprovado"])
        mesma_suite = self._conferir("meta business suite",
                                     outra="meta business")
        self.assertFalse(mesma_suite["aprovado"])


class PlantaoImpactoVolta6Test(unittest.TestCase):
    def test_baixa_nomeada_cai_no_substituto_com_prova(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "plantao.jsonl"
            plantao = fabrica.Plantao(MARIA, JOAO, "08h as 21h",
                                      "fila e risco")
            for gravidade in ["irrelevante", "sem importancia",
                              "quase nada", "desprezivel",
                              "rotineira", "trivial"]:
                saida = plantao.acionar("alerta", gravidade,
                                        caminho_registro=caminho)
                self.assertEqual(saida["responsavel"], "Joao Lima",
                                 gravidade)
                self.assertEqual(saida["prova_relida"]["responsavel"],
                                 "Joao Lima", gravidade)

    def test_grave_vizinho_aciona_dono(self):
        plantao = fabrica.Plantao(MARIA, JOAO, "08h as 21h", "bastao")
        for gravidade in ["irrelevante e grave",
                          "sem importancia urgente", "importante",
                          "quase grave", "trivial e urgente"]:
            self.assertEqual(
                plantao.acionar("alerta", gravidade)["responsavel"],
                "Maria Souza", gravidade)

    def test_arquivar_documentos_internos_libera(self):
        self.assertTrue(
            fabrica._impacto_liberado("arquivar documentos internos"))
        for impacto in ["arquivar documentos externos",
                        "apagar documentos internos",
                        "arquivar documentos internos e anuncio"]:
            self.assertFalse(fabrica._impacto_liberado(impacto),
                             impacto)


class FalsoPositivoVolta6Test(unittest.TestCase):
    def test_amostras_taxa_zero(self):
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


class ScriptsGeradosVolta6Test(unittest.TestCase):
    def test_gerados_mesma_regra_da_mae(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil",
                                 "funil")
            vigia = carregar_script(destino, "vigia_wake")
            for contexto in WakeContornoVolta6Test.BENIGNO:
                evento = {"id": "1", "tipo": "rotina", **contexto}
                self.assertFalse(
                    vigia.processar_eventos([evento])["acorda_agente"],
                    str(contexto))
            for contexto in WakeContornoVolta6Test.GRAVE:
                evento = {"id": "1", "tipo": "rotina", **contexto}
                self.assertTrue(
                    vigia.processar_eventos([evento])["acorda_agente"],
                    str(contexto))
            auto = carregar_script(destino, "autocriacao")
            self.assertTrue(auto.pode_promover(
                True, MARIA, JOAO, sensivel=False, aprovacao=APROVACAO))
            futuro = (datetime.now(timezone.utc)
                      + timedelta(days=2)).date().isoformat()
            for aprovacao in [
                    {"aprovado": True, "registro": "ata",
                     "aprovador": pessoa("Jao Lima", "p-x")},
                    {"aprovado": True, "registro": "ata de reprovacao",
                     "aprovador": ANA},
                    {"aprovado": True, "registro": "ata",
                     "motivo": "nao aprovado", "aprovador": ANA},
                    {**APROVACAO, "registrado_em": "2026-02-30"},
                    {**APROVACAO,
                     "registrado_em": "2026-12-18T10:00:00+99:99"},
                    {**APROVACAO, "registrado_em": futuro}]:
                self.assertFalse(auto.pode_promover(
                    True, MARIA, JOAO, sensivel=False,
                    aprovacao=aprovacao), str(aprovacao))
            self.assertFalse(auto.pode_promover(
                True, pessoa("Jao Lima", "p-x"), JOAO, sensivel=False,
                aprovacao=APROVACAO))
            caminho = Path(tmp) / "registro.json"
            caminho.write_text(
                '{"fonte": "inventada", "fonte": "crm datastorm",'
                ' "ids": ["p-maria", "p-joao", "p-ana"]}',
                encoding="utf-8")
            self.assertIsNone(auto._registro_local_ids(caminho))
            caminho.write_bytes(
                b"\xef\xbb\xbf" + json.dumps(REGISTRO).encode("utf-8"))
            self.assertIsNotNone(auto._registro_local_ids(caminho))


if __name__ == "__main__":
    unittest.main()
