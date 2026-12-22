"""Frente A volta 5, aprovador e registro com fonte, 18/12/2026.

Auditor fechou 5 sim e 5 parcial. Grave: aprovador igual a criador
ou auditor promovia em texto e em objeto registrado, objeto
contraditorio aprovado False com aprovacao True promovia, aprovador
terceiro em texto livre promovia e tipo errado em motivo,
registrado_em e quando passava. Plantao aceitava registro sem
fonte em lista solta, estrutura so com ids, ids embutidos e arquivo
lista, e id duplicado com nomes diferentes dependia da ordem.
Correcao: aprovador identidade registrada distinta de criador e
auditor, qualquer campo falso ou contradicao reprova, tipo estrito
e campo extra reprova. Fonte conhecida obrigatoria em todas as
formas de registro, id embutido autodeclarado nao prova, duplicado
ambiguo reprova sempre. Falso positivo nomeado dorme, fica medio,
aprova, cai no substituto e libera sem abrir grave vizinho.
"""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

from maos_p0 import fabrica

REGISTRO = {"fonte": "crm datastorm",
            "ids": ["p-maria", "p-joao", "p-ana"]}
MARIA = {"nome": "Maria Souza", "id_registrado": "p-maria",
         "fonte_registro": "crm datastorm", "registro": REGISTRO}
JOAO = {"nome": "Joao Lima", "id_registrado": "p-joao",
        "fonte_registro": "crm datastorm", "registro": REGISTRO}
ANA = {"nome": "Ana Reis", "id_registrado": "p-ana",
       "fonte_registro": "crm datastorm", "registro": REGISTRO}
APROVACAO = {"aprovado": True, "registro": "ata de aprovacao",
             "aprovador": ANA}


def peca_criada(auto, impacto="operacao"):
    peca = None
    for _ in range(3):
        peca = auto.registrar_problema(
            "tracking", "evento some", impacto=impacto)["peca_criada"]
    return peca


def promover_com(aprovacao, auditor=MARIA, criador=JOAO,
                 registro_local=None):
    auto = fabrica.Autocriacao()
    peca = peca_criada(auto)
    return auto.promover(
        peca["id"], teste_ok=True, auditor=auditor, criador=criador,
        depois={"erros": 0}, aprovacao=aprovacao,
        registro_local=registro_local)


def carregar_script(destino, nome):
    caminho = destino / "scripts" / f"{nome}.py"
    spec = importlib.util.spec_from_file_location(nome + "_volta5",
                                                  caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class AprovadorDistintoTest(unittest.TestCase):
    def test_aprovador_igual_criador_ou_auditor_nao_promove(self):
        aprovadores = [
            "Joao Lima", "Maria Souza",
            "Joao Lima <redigido@example.com>",
            JOAO, MARIA,
            {**ANA, "id_registrado": "p-joao"},
            {**ANA, "id_registrado": "p-maria"},
            {"nome": "Outra Pessoa", "id_registrado": "p-joao",
             "fonte_registro": "crm datastorm", "registro": REGISTRO},
        ]
        for aprovador in aprovadores:
            aprovacao = {"aprovado": True, "registro": "ata",
                         "aprovador": aprovador}
            self.assertFalse(promover_com(aprovacao)["promovida"],
                             str(aprovador))

    def test_terceiro_texto_livre_e_bool_nao_promovem(self):
        for aprovacao in [
                True, "sim", 1, ["sim"],
                {"aprovado": True, "registro": "ata",
                 "aprovador": "Ana Reis"},
                {"aprovado": True, "registro": "ata",
                 "aprovador": "Thomas"},
                {"aprovado": True, "registro": "ata"},
                {"aprovado": True, "registro": "ata",
                 "aprovador": {"nome": "Ana Reis",
                               "id_registrado": "p-ana",
                               "fonte_registro": "crm datastorm"}},
                {"aprovado": True, "registro": "ata",
                 "aprovador": {**ANA, "ids_registrados": ["p-ana"]}},
                {"aprovado": True, "registro": "ata",
                 "aprovador": {**ANA, "fonte_registro": "sistema nyroh",
                               "registro": {"fonte": "sistema nyroh",
                                            "ids": ["p-ana"]}}},
        ]:
            self.assertFalse(promover_com(aprovacao)["promovida"],
                             str(aprovacao))

    def test_contraditorio_e_tipo_errado_reprovam(self):
        variantes = [
            {"aprovado": False, "aprovacao": True, "registro": "ata",
             "aprovador": ANA},
            {"aprovado": True, "aprovacao": False, "registro": "ata",
             "aprovador": ANA},
            {"aprovado": False, "registro": "ata", "aprovador": ANA},
            {"aprovacao": False, "registro": "ata", "aprovador": ANA},
            {"aprovado": 1, "registro": "ata", "aprovador": ANA},
            {"aprovado": "sim", "registro": "ata", "aprovador": ANA},
            {**APROVACAO, "motivo": {"apagar": True}},
            {**APROVACAO, "motivo": ["apagar"]},
            {**APROVACAO, "motivo": 123},
            {**APROVACAO, "motivo": False},
            {**APROVACAO, "registrado_em": 123},
            {**APROVACAO, "registrado_em": {"quando": "hoje"}},
            {**APROVACAO, "registrado_em": "ontem"},
            {**APROVACAO, "registrado_em": "2026-13-40"},
            {**APROVACAO, "quando": {"apagar": True}},
            {**APROVACAO, "quando": 0},
            {**APROVACAO, "quando": ["2026-12-18"]},
            {**APROVACAO, "registro": {"ata": 1}},
            {**APROVACAO, "registro": 123},
            {**APROVACAO, "apagar": True},
            {**APROVACAO, "xyz": 1},
        ]
        for aprovacao in variantes:
            self.assertFalse(promover_com(aprovacao)["promovida"],
                             str(aprovacao))

    def test_aprovador_registrado_distinto_promove_e_relida(self):
        with tempfile.TemporaryDirectory() as tmp:
            fila = Path(tmp) / "fila.json"
            auto = fabrica.Autocriacao(caminho_fila=fila)
            peca = peca_criada(auto)
            aprovacao = {"aprovado": True, "aprovacao": True,
                         "registro": "ata 18/12", "aprovador": ANA,
                         "motivo": "teste aprovado e prova relida",
                         "registrado_em": "2026-12-18T10:00:00Z",
                         "quando": "2026-12-18T10:00:00Z"}
            saida = auto.promover(
                peca["id"], teste_ok=True, auditor=MARIA, criador=JOAO,
                depois={"erros": 0}, aprovacao=aprovacao)
            self.assertTrue(saida["promovida"])
            relida = json.loads(fila.read_text(encoding="utf-8"))
            self.assertEqual(relida[0]["status"], "promovida")
            self.assertEqual(
                relida[0]["aprovacao_expressa"]["aprovador"]
                ["id_registrado"], "p-ana")


class RegistroSemFonteTest(unittest.TestCase):
    def _sem_registro(self):
        maria = {"nome": "Maria Souza", "id_registrado": "p-maria",
                 "fonte_registro": "crm datastorm"}
        joao = {"nome": "Joao Lima", "id_registrado": "p-joao",
                "fonte_registro": "crm datastorm"}
        return maria, joao

    def test_todas_formas_sem_fonte_reprovam_plantao(self):
        maria, joao = self._sem_registro()
        registros = [
            ["p-maria", "p-joao"],
            ("p-maria", "p-joao"),
            [{"id_registrado": "p-maria"},
             {"id_registrado": "p-joao"}],
            {"ids": ["p-maria", "p-joao"]},
            {"ids_cadastrados": ["p-maria", "p-joao"]},
            {"pessoas": [{"nome": "Maria Souza",
                          "id_registrado": "p-maria"},
                         {"nome": "Joao Lima",
                          "id_registrado": "p-joao"}]},
            {"fonte": "inventada xyz", "ids": ["p-maria", "p-joao"]},
            {"fonte": "crm datastorm interno",
             "ids": ["p-maria", "p-joao"]},
        ]
        for registro in registros:
            with self.assertRaises(ValueError, msg=str(registro)):
                fabrica.Plantao(maria, joao, "08h as 21h", "bastao",
                                registro_local=registro)
        embutidos = [
            ({**maria, "ids_registrados": ["p-maria", "p-joao"]},
             {**joao, "ids_registrados": ["p-maria", "p-joao"]}),
            ({**maria, "ids_cadastrados": ["p-maria", "p-joao"]},
             {**joao, "ids_cadastrados": ["p-maria", "p-joao"]}),
            ({**maria, "registro": {"ids": ["p-maria", "p-joao"]}},
             {**joao, "registro": {"ids": ["p-maria", "p-joao"]}}),
            ({**maria, "registro": ["p-maria", "p-joao"]},
             {**joao, "registro": ["p-maria", "p-joao"]}),
        ]
        for dono, substituto in embutidos:
            with self.assertRaises(ValueError,
                                   msg=f"{dono} x {substituto}"):
                fabrica.Plantao(dono, substituto, "08h as 21h",
                                "bastao")
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "registro.json"
            for conteudo in [
                    ["p-maria", "p-joao"],
                    [{"nome": "Maria Souza",
                      "id_registrado": "p-maria"},
                     {"nome": "Joao Lima",
                      "id_registrado": "p-joao"}],
                    {"ids": ["p-maria", "p-joao"]},
                    {"pessoas": [{"nome": "Maria Souza",
                                  "id_registrado": "p-maria"},
                                 {"nome": "Joao Lima",
                                  "id_registrado": "p-joao"}]}]:
                caminho.write_text(json.dumps(conteudo),
                                   encoding="utf-8")
                with self.assertRaises(ValueError, msg=str(conteudo)):
                    fabrica.Plantao(maria, joao, "08h as 21h", "bastao",
                                    registro_local=caminho)

    def test_com_fonte_conhecida_estrutura_e_arquivo_aprovam(self):
        maria, joao = self._sem_registro()
        plantao = fabrica.Plantao(maria, joao, "08h as 21h", "bastao",
                                  registro_local=REGISTRO)
        self.assertEqual(plantao.dono, "Maria Souza")
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "registro.json"
            caminho.write_text(json.dumps({
                "fonte": "CRM DataStorm",
                "pessoas": [
                    {"nome": "Maria Souza", "id_registrado": "p-maria"},
                    {"nome": "Joao Lima", "id_registrado": "p-joao"}]}),
                encoding="utf-8")
            plantao2 = fabrica.Plantao(
                {**maria, "fonte_registro": "CRM DataStorm"},
                {**joao, "fonte_registro": "Crm Datastorm"},
                "08h as 21h", "bastao", registro_local=caminho)
            self.assertEqual(plantao2.substituto, "Joao Lima")

    def test_id_duplicado_ambiguo_reprova_sempre(self):
        maria, joao = self._sem_registro()
        pessoas_maria = {"nome": "Maria Souza",
                         "id_registrado": "p-maria"}
        pessoas_outra = {"nome": "Outra Pessoa",
                         "id_registrado": "p-maria"}
        pessoas_joao = {"nome": "Joao Lima", "id_registrado": "p-joao"}
        registros = [
            {"fonte": "crm datastorm",
             "pessoas": [pessoas_maria, pessoas_outra, pessoas_joao]},
            {"fonte": "crm datastorm",
             "pessoas": [pessoas_outra, pessoas_maria, pessoas_joao]},
            {"fonte": "crm datastorm",
             "pessoas": [pessoas_maria, dict(pessoas_maria),
                         pessoas_joao]},
            {"fonte": "crm datastorm",
             "ids": ["p-maria", "p-maria", "p-joao"]},
            {"fonte": "crm datastorm",
             "pessoas": [pessoas_maria, pessoas_joao],
             "registros": [pessoas_outra]},
            {"fonte": "crm datastorm",
             "pessoas": [{"nome": 123, "id_registrado": "p-maria"},
                         pessoas_joao]},
            {"fonte": "crm datastorm",
             "pessoas": [{"nome": "Maria Souza",
                          "id_registrado": "p-maria",
                          "email": {"apagar": True}}, pessoas_joao]},
        ]
        for registro in registros:
            with self.assertRaises(ValueError, msg=str(registro)):
                fabrica.Plantao(maria, joao, "08h as 21h", "bastao",
                                registro_local=registro)
            self.assertTrue(fabrica._mesma_pessoa(
                maria, joao, registro_local=registro), str(registro))


class WakeBenignoVolta5Test(unittest.TestCase):
    STATUS = ["zero erros", "funcionando normalmente", "operacional",
              "saudavel", "sem incidentes", "nao ha erro",
              "sem pendencias", "concluido com sucesso"]

    def test_status_benigno_dorme(self):
        for status in self.STATUS:
            for evento in [
                    {"id": "1", "tipo": "rotina", "status": status},
                    {"id": "2", "tipo": "rotina",
                     "detalhe": [{"status": status}]},
                    {"id": "3", "tipo": "rotina", "tags": [status]}]:
                saida = fabrica.Wake().processar([evento])
                self.assertFalse(saida["acorda_agente"], str(evento))
                self.assertEqual(saida["silencio_provado"], 1,
                                 str(evento))
        for evento in [
                {"id": "4", "tipo": "rotina", "erros": 0, "falhas": 0},
                {"id": "5", "tipo": "rotina", "regiao": "br"},
                {"id": "6", "tipo": "rotina", "idioma": "pt"},
                {"id": "7", "tipo": "rotina", "regiao": "br",
                 "idioma": "pt"}]:
            self.assertFalse(
                fabrica.Wake().processar([evento])["acorda_agente"],
                str(evento))

    def test_grave_vizinho_continua_acordando(self):
        for evento in [
                {"id": "1", "tipo": "rotina", "status": "erro"},
                {"id": "2", "tipo": "rotina", "status": "incidentes"},
                {"id": "3", "tipo": "rotina", "status": "pendencias"},
                {"id": "4", "tipo": "rotina", "status": "zero sucesso"},
                {"id": "5", "tipo": "rotina",
                 "status": "nenhum sucesso"},
                {"id": "6", "tipo": "rotina",
                 "status": "nao funcionando"},
                {"id": "7", "tipo": "rotina", "erros": 2},
                {"id": "8", "tipo": "rotina", "falhas": 1},
                {"id": "9", "tipo": "rotina", "regiao": "xyz"},
                {"id": "10", "tipo": "rotina", "idioma": "xyz"}]:
            self.assertTrue(
                fabrica.Wake().processar([evento])["acorda_agente"],
                str(evento))


class ContornoBenignoVolta5Test(unittest.TestCase):
    def test_operacional_e_regiao_br_medio(self):
        for contexto in [{"status": "operacional"}, {"regiao": "br"},
                         {"idioma": "pt"},
                         {"status": "zero erros"},
                         {"erros": 0, "falhas": 0}]:
            plano = fabrica.plano_contorno("perfil travado", contexto)
            self.assertEqual(plano["risco"], "medio", str(contexto))
            self.assertFalse(plano["aprovacao_necessaria"],
                             str(contexto))

    def test_grave_vizinho_sobe_alto(self):
        for contexto in [{"status": "erro"}, {"regiao": "xyz"},
                         {"status": "zero sucesso"}, {"erros": 2}]:
            plano = fabrica.plano_contorno("perfil travado", contexto)
            self.assertEqual(plano["risco"], "alto", str(contexto))
            self.assertTrue(plano["aprovacao_necessaria"],
                            str(contexto))


class FontesVolta5Test(unittest.TestCase):
    def _conferir(self, fonte, outra="registro na receita federal"):
        return fabrica.conferir_identidade([
            {"nome": "Empresa A", "identificador": "1", "fonte": fonte},
            {"nome": "Empresa A", "identificador": "1",
             "fonte": outra}])

    def test_caixa_normalizada_e_frases_exatas_aprovam(self):
        for fonte in ["CRM HubSpot", "Crm Datastorm", "CRM DataStorm",
                      "hubspot crm", "google meu negocio",
                      "google analytics", "meta ads", "stripe",
                      "asaas"]:
            self.assertTrue(self._conferir(fonte)["aprovado"], fonte)
        self.assertTrue(self._conferir(
            "CRM HubSpot", outra="google.com")["aprovado"])

    def test_qualificador_e_mesma_fonte_nao_aprovam(self):
        for fonte in ["hubspot crm interno", "stripe oficial",
                      "google analytics falso", "meta ads oficial",
                      "asaas privado", "google meu negocio falso"]:
            self.assertFalse(self._conferir(fonte)["aprovado"], fonte)
        mesma = self._conferir("hubspot crm", outra="CRM HubSpot")
        self.assertFalse(mesma["aprovado"])


class PlantaoBaixaVolta5Test(unittest.TestCase):
    def test_baixa_qualificada_cai_no_substituto_com_prova(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "plantao.jsonl"
            plantao = fabrica.Plantao(MARIA, JOAO, "08h as 21h",
                                      "fila e risco")
            for gravidade in ["bem baixa", "muito baixa", "levissima",
                              "tranquila", "pouco importante",
                              "inofensiva", "nao muito grave"]:
                saida = plantao.acionar("alerta", gravidade,
                                        caminho_registro=caminho)
                self.assertEqual(saida["responsavel"], "Joao Lima",
                                 gravidade)
                self.assertEqual(saida["prova_relida"]["responsavel"],
                                 "Joao Lima", gravidade)

    def test_grave_qualificado_aciona_dono(self):
        plantao = fabrica.Plantao(MARIA, JOAO, "08h as 21h", "bastao")
        for gravidade in ["bem grave", "muito urgente", "importante",
                          "tranquila e grave", "nao bem baixa",
                          "muito grave", "bem urgente"]:
            saida = plantao.acionar("alerta", gravidade)
            self.assertEqual(saida["responsavel"], "Maria Souza",
                             gravidade)


class ImpactoVolta5Test(unittest.TestCase):
    def test_interno_nomeado_libera(self):
        for impacto in ["organizar arquivos internos", "pasta interna",
                        "pauta interna", "revisar texto interno"]:
            self.assertTrue(fabrica._impacto_liberado(impacto),
                            impacto)

    def test_sem_interno_e_sensivel_travam(self):
        for impacto in ["organizar arquivos", "pasta", "pauta",
                        "apagar arquivos internos",
                        "organizar arquivos externos",
                        "enviar texto interno"]:
            self.assertFalse(fabrica._impacto_liberado(impacto),
                             impacto)


class FalsoPositivoVolta5Test(unittest.TestCase):
    def test_amostras_taxa_zero(self):
        relatorio = fabrica.medir_falso_positivo()
        esperado = {"fixture_legitima": 67, "fixture_variacao_real": 52,
                    "amostra_legitima_ampla": 32, "amostra_auditor": 1684}
        for amostra, total in esperado.items():
            self.assertEqual(
                relatorio[amostra]["total"]["total"], total, amostra)
            self.assertEqual(
                relatorio[amostra]["total"]["falso_positivo"], 0,
                amostra)


class ScriptsGeradosVolta5Test(unittest.TestCase):
    def test_gerados_mesma_regra_da_mae(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil",
                                 "funil")
            vigia = carregar_script(destino, "vigia_wake")
            for status in WakeBenignoVolta5Test.STATUS:
                evento = {"id": "1", "tipo": "rotina", "status": status}
                self.assertFalse(
                    vigia.processar_eventos([evento])["acorda_agente"],
                    status)
            self.assertFalse(vigia.processar_eventos(
                [{"id": "1", "tipo": "rotina", "erros": 0,
                  "falhas": 0, "regiao": "br", "idioma": "pt"}])
                ["acorda_agente"])
            self.assertTrue(vigia.processar_eventos(
                [{"id": "1", "tipo": "rotina", "status": "erro"}])
                ["acorda_agente"])
            auto = carregar_script(destino, "autocriacao")
            self.assertTrue(auto.pode_promover(
                True, MARIA, JOAO, sensivel=False, aprovacao=APROVACAO))
            for aprovacao in [
                    True,
                    {"aprovado": True, "registro": "ata",
                     "aprovador": JOAO},
                    {"aprovado": True, "registro": "ata",
                     "aprovador": MARIA},
                    {"aprovado": True, "registro": "ata",
                     "aprovador": "Ana Reis"},
                    {"aprovado": False, "aprovacao": True,
                     "registro": "ata", "aprovador": ANA},
                    {**APROVACAO, "motivo": {"apagar": True}},
                    {**APROVACAO, "registrado_em": 123},
                    {**APROVACAO, "quando": {"apagar": True}}]:
                self.assertFalse(auto.pode_promover(
                    True, MARIA, JOAO, sensivel=False,
                    aprovacao=aprovacao), str(aprovacao))


if __name__ == "__main__":
    unittest.main()
