"""Frente A volta 7, raizes do auditor, 18/12/2026.

Auditor fechou 1 sim e 9 parcial. Aprovacao so em frase exata da
allowlist de registro e motivo, desconhecido e negacao reprovam, ata
de aprovacao sem reprovacao libera so na frase exata, data exige hora
e timezone explicito e nunca futuro. Mesmo sobrenome completo nao
prova diferente com qualquer primeiro nome, apelido ou diminutivo,
homoglifo cirilico e grego normaliza em nome e email, email local com
apelido e sobrenome igual nao prova, registro duplicado idem, alias
nome e name invertido e email e e_mail plus do mesmo registro aceita.
Clientes 0, dinheiro 0 e chave de negocio zero acordam e sobem igual
ao texto, benigno nomeado dorme e fica medio. Fonte so em dominio
exato da entidade ou frase exata, TLD trocado reprova, subdominio so
do exato, mesma entidade conta uma fonte so. Plantao baixa nomeada
cai no substituto. Impacto composicao interno e equipe libera.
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
    spec = importlib.util.spec_from_file_location(nome + "_volta7",
                                                  caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class AprovacaoAllowlistTest(unittest.TestCase):
    REPROVAM = [
        "qualquer coisa", "xyz", "ok", "sim", "liberado",
        "aprovacao revogada", "revogada", "aprovacao cancelada",
        "cancelada", "aprovacao pendente", "pendente",
        "aguardando aprovacao", "aguardando", "aprovacao anulada",
        "anulada", "aprovacao suspensa", "suspensa",
        "sem consentimento", "quase aprovado", "quase",
        "aprovacao expirada", "expirada", "aprovacao impedida",
        "impedida", "nao aprovado", "ata de reprovacao",
        "aprovacao negada", "sem aprovacao", "recusado",
        "ata de aprovacao sem reprovacao alguma",
        "ata de aprovacao revogada", "ata 31/04", "ata 99/99",
    ]

    def test_desconhecido_e_negacao_reprovam_registro_e_motivo(self):
        for texto in self.REPROVAM:
            self.assertFalse(promover_com(
                {**APROVACAO, "registro": texto})["promovida"], texto)
            self.assertFalse(promover_com(
                {**APROVACAO, "motivo": texto})["promovida"], texto)

    def test_frase_exata_benigna_libera(self):
        for registro in ["ata", "ata de aprovacao",
                         "ata de aprovacao sem reprovacao",
                         "Ata de aprovação sem reprovação",
                         "ata 18/12", "registro de aprovacao",
                         "consentimento registrado"]:
            self.assertTrue(promover_com(
                {**APROVACAO, "registro": registro})["promovida"],
                registro)
        for motivo in ["teste aprovado e prova relida",
                       "teste aprovado", "prova relida",
                       "ata de aprovacao sem reprovacao"]:
            self.assertTrue(promover_com(
                {**APROVACAO, "motivo": motivo})["promovida"], motivo)
        # Allowlist e por campo: frase de motivo nao vira registro e
        # frase de registro nao vira motivo.
        self.assertFalse(promover_com(
            {**APROVACAO, "registro": "teste aprovado"})["promovida"])
        self.assertFalse(promover_com(
            {**APROVACAO, "motivo": "ata"})["promovida"])

    def test_data_exige_timezone_explicito_e_nunca_futuro(self):
        agora = datetime.now(timezone.utc)
        futuro_local = (agora + timedelta(hours=2)).strftime(
            "%Y-%m-%dT%H:%M:%S")
        passado_local = (agora - timedelta(days=1)).strftime(
            "%Y-%m-%dT%H:%M:%S")
        futuro_tz = (agora + timedelta(hours=2)).strftime(
            "%Y-%m-%dT%H:%M:%SZ")
        invalidas = [
            "2026-12-18", "2024-02-29", passado_local, futuro_local,
            futuro_tz, "2999-01-01T10:00:00Z",
            "2026-02-30T10:00:00Z", "2026-02-29T10:00:00Z",
            "2026-04-31T10:00:00-03:00",
            "2026-12-18T10:00:00+99:99",
            "2026-12-18T10:00:00+14:01",
            "2026-12-18T25:00:00Z",
        ]
        for data in invalidas:
            self.assertFalse(promover_com(
                {**APROVACAO, "registrado_em": data})["promovida"],
                data)
            self.assertFalse(promover_com(
                {**APROVACAO, "quando": data})["promovida"], data)
        for data in ["2024-02-29T10:00:00Z",
                     "2026-12-18T10:00:00-03:00",
                     "2026-12-18T10:00:00+14:00"]:
            self.assertTrue(promover_com(
                {**APROVACAO, "registrado_em": data})["promovida"],
                data)


class IdentidadeSobrenomeHomoglifoTest(unittest.TestCase):
    def test_mesmo_sobrenome_completo_nao_prova_diferente(self):
        contraditorios = [
            pessoa("Carlos Souza", "p-x"),
            pessoa("Bibi Souza", "p-x"),
            pessoa("Mariazinha Souza", "p-x"),
            pessoa("Xyzabc Souza", "p-x"),
            pessoa("Carlos Sousa", "p-x"),
            pessoa("Souza, Carlos", "p-x"),
            pessoa("Ana Souza Lima", "p-x"),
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
            fabrica.Plantao(MARIA, pessoa("Carlos Souza", "p-x"),
                            "08h as 21h", "bastao")

    def test_homoglifo_cirilico_e_grego_normaliza(self):
        nomes = ["M\u0430ria Souza", "Maria S\u043euza",
                 "M\u03b1ria Souza", "Maria S\u03bfuza",
                 "\u041caria Souza", "Carlos S\u043euza"]
        for nome in nomes:
            self.assertTrue(
                fabrica._mesma_pessoa(pessoa(nome, "p-x"), MARIA),
                repr(nome))
        emails = ["m\redigido@example.com",
                  "maria.souza@empres\u0430.com",
                  "bibi.s\redigido@example.com",
                  "m\redigido@example.com"]
        for email in emails:
            self.assertTrue(fabrica._mesma_pessoa(
                pessoa("Outra Pessoa", "p-x", email), MARIA), email)

    def test_registro_duplicado_sobrenome_e_homoglifo_reprova(self):
        registros = [
            {"fonte": "crm datastorm", "pessoas": [
                {"nome": "Maria Souza", "id_registrado": "p-maria"},
                {"nome": "Carlos Souza", "id_registrado": "p-joao"}]},
            {"fonte": "crm datastorm", "pessoas": [
                {"nome": "M\u0430ria Souza",
                 "id_registrado": "p-maria"},
                {"nome": "Maria Souza", "id_registrado": "p-joao"}]},
            {"fonte": "crm datastorm", "pessoas": [
                {"nome": "Maria Souza", "id_registrado": "p-maria",
                 "email": "redigido@example.com"},
                {"nome": "Outra Pessoa", "id_registrado": "p-joao",
                 "email": "redigido@example.com"}]},
            {"fonte": "crm datastorm", "pessoas": [
                {"nome": "Maria Souza", "id_registrado": "p-maria",
                 "email": "redigido@example.com"},
                {"nome": "Outra Pessoa", "id_registrado": "p-joao",
                 "email": "m\redigido@example.com"}]},
        ]
        for registro in registros:
            self.assertIsNone(fabrica._registro_local_ids(registro),
                              str(registro))

    def test_sobrenome_diferente_promove_com_prova_relida(self):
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

    def test_alias_invertido_e_plus_mesmo_registro_aceita(self):
        entrada = {"nome": "Maria Souza", "name": "Souza, Maria",
                   "id_registrado": "p-maria",
                   "email": "redigido@example.com",
                   "e_mail": "redigido@example.com"}
        registro = {"fonte": "crm datastorm", "pessoas": [
            entrada,
            {"nome": "Joao Lima", "id_registrado": "p-joao"}]}
        self.assertIsNotNone(fabrica._registro_local_ids(registro))
        maria = {"nome": "Maria Souza", "name": "Souza, Maria",
                 "id_registrado": "p-maria",
                 "fonte_registro": "crm datastorm",
                 "registro": registro,
                 "email": "redigido@example.com",
                 "e_mail": "redigido@example.com"}
        joao = {"nome": "Joao Lima", "id_registrado": "p-joao",
                "fonte_registro": "crm datastorm",
                "registro": registro}
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "plantao.jsonl"
            plantao = fabrica.Plantao(maria, joao, "08h as 21h",
                                      "bastao")
            self.assertEqual(plantao.dono, "Maria Souza")
            saida = plantao.acionar("alerta", "baixa",
                                    caminho_registro=caminho)
            self.assertEqual(saida["prova_relida"]["responsavel"],
                             "Joao Lima")
        # Alias conflitante de verdade continua reprovando.
        conflitante = {"fonte": "crm datastorm", "pessoas": [
            {"nome": "Maria Souza", "name": "Maria Lima",
             "id_registrado": "p-maria"},
            {"nome": "Joao Lima", "id_registrado": "p-joao"}]}
        self.assertIsNone(fabrica._registro_local_ids(conflitante))
        conflitante_email = {"fonte": "crm datastorm", "pessoas": [
            {"nome": "Maria Souza", "id_registrado": "p-maria",
             "email": "redigido@example.com",
             "e_mail": "redigido@example.com"},
            {"nome": "Joao Lima", "id_registrado": "p-joao"}]}
        self.assertIsNone(
            fabrica._registro_local_ids(conflitante_email))


class WakeContornoNegocioZeroTest(unittest.TestCase):
    GRAVE = [{"clientes": 0}, {"dinheiro": 0}, {"vendas": 0},
             {"receita": 0}, {"faturamento": 0}, {"lucro": 0},
             {"sucesso": 0}, {"leads": 0}, {"pedidos": 0},
             {"conversoes": 0}, {"clientes_ativos": 0},
             {"receita_mensal": "0"}, {"dinheiro": "zero"},
             {"detalhe": {"clientes": 0}},
             {"detalhe": [{"dinheiro": 0}]}]
    BENIGNO = [{"status": "operacao normal"},
               {"status": "funcionamento normal"},
               {"regiao": "sp"}, {"ambiente": "homologacao"},
               {"status": "operacao normal", "regiao": "sp",
                "ambiente": "homologacao"},
               {"cliente_quente": False}, {"erros": 0},
               {"incidentes": 0, "pendencias": 0}]

    def test_negocio_zero_acorda_e_sobe_igual_texto(self):
        for contexto in self.GRAVE:
            evento = {"id": "1", "tipo": "rotina", **contexto}
            self.assertTrue(
                fabrica.Wake().processar([evento])["acorda_agente"],
                str(contexto))
            plano = fabrica.plano_contorno("perfil travado", contexto)
            self.assertEqual(plano["risco"], "alto", str(contexto))
            self.assertTrue(plano["aprovacao_necessaria"],
                            str(contexto))
            self.assertTrue(plano["contexto_grave"], str(contexto))

    def test_benigno_nomeado_dorme_e_fica_medio(self):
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

    def test_vizinho_grave_continua_acordando_e_subindo(self):
        for contexto in [{"status": "operacao anormal"},
                         {"status": "funcionamento anormal"},
                         {"status": "nao operando normalmente"},
                         {"clientes": 0, "status": "operacao normal"}]:
            evento = {"id": "1", "tipo": "rotina", **contexto}
            self.assertTrue(
                fabrica.Wake().processar([evento])["acorda_agente"],
                str(contexto))
            plano = fabrica.plano_contorno("perfil travado", contexto)
            self.assertEqual(plano["risco"], "alto", str(contexto))


class FontesDominioExatoTest(unittest.TestCase):
    def _conferir(self, fonte, outra="google.com"):
        return fabrica.conferir_identidade([
            {"nome": "Empresa A", "identificador": "1",
             "fonte": fonte},
            {"nome": "Empresa A", "identificador": "1",
             "fonte": outra}])

    def test_dominio_exato_e_frase_exata_aprovam(self):
        for fonte in ["stripe.com", "www.stripe.com",
                      "dashboard.stripe.com", "api.stripe.com",
                      "asaas.com", "painel stripe",
                      "stripe dashboard", "conta asaas",
                      "meta ads manager", "receita.gov.br",
                      "www.receita.gov.br", "prefeitura.sp.gov.br",
                      "www.prefeitura.sp.gov.br", "meta.com"]:
            self.assertTrue(self._conferir(fonte)["aprovado"], fonte)
        self.assertTrue(self._conferir(
            "google.com", outra="registro na receita federal")
            ["aprovado"])
        self.assertTrue(self._conferir(
            "google business profile",
            outra="registro na receita federal")["aprovado"])

    def test_tld_trocado_e_subdominio_alheio_reprovam(self):
        for fonte in ["stripe.com.br", "stripe.org", "stripe.net",
                      "asaas.com.br", "google.com.br", "google.org",
                      "dashboard.stripe.com.evil.com",
                      "stripe.evil.com", "evil-stripe.com",
                      "receita.gov.com", "prefeitura.sp.gov.com",
                      "prefeitura.gov.br", "sp.gov.br", "olx.com",
                      "bling.com", "datastorm.com", "nyroh.com",
                      "painel stripe falso",
                      "google business profile oficial",
                      "str\u0456pe.com"]:
            self.assertFalse(self._conferir(fonte)["aprovado"], fonte)

    def test_mesma_entidade_uma_fonte_so(self):
        pares = [("meta business suite", "meta ads"),
                 ("meta ads manager", "meta business suite"),
                 ("meta ads", "meta ads manager"),
                 ("painel stripe", "stripe.com"),
                 ("stripe dashboard", "dashboard.stripe.com"),
                 ("conta asaas", "asaas.com"),
                 ("google business profile", "google.com"),
                 ("google analytics 4", "google.com"),
                 ("receita.gov.br", "registro na receita federal"),
                 ("prefeitura.sp.gov.br",
                  "documento da prefeitura")]
        for fonte, outra in pares:
            resultado = self._conferir(fonte, outra=outra)
            self.assertFalse(resultado["aprovado"],
                             f"{fonte} x {outra}")
            self.assertEqual(len(resultado["fontes_distintas"]), 1,
                             f"{fonte} x {outra}")


class PlantaoImpactoVolta7Test(unittest.TestCase):
    def test_baixa_nomeada_cai_no_substituto_com_prova(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "plantao.jsonl"
            plantao = fabrica.Plantao(MARIA, JOAO, "08h as 21h",
                                      "fila e risco")
            for gravidade in ["baixissima", "pode esperar", "suave",
                              "pequena", "simples", "comum",
                              "sem pressa", "nivel 1", "nivel1",
                              "gravidade 0", "gravidade0",
                              "substituto", "pequena e simples",
                              "baixa e pode esperar",
                              "pode esperar um pouco",
                              "sem pressa nenhuma", "nivel um",
                              "gravidade zero"]:
                saida = plantao.acionar("alerta", gravidade,
                                        caminho_registro=caminho)
                self.assertEqual(saida["responsavel"], "Joao Lima",
                                 gravidade)
                self.assertEqual(saida["prova_relida"]["responsavel"],
                                 "Joao Lima", gravidade)

    def test_vizinho_grave_aciona_dono(self):
        plantao = fabrica.Plantao(MARIA, JOAO, "08h as 21h", "bastao")
        for gravidade in ["com pressa", "muita pressa",
                          "nao pode esperar", "nao suave",
                          "nao simples", "nivel 1 urgente",
                          "gravidade 0 grave", "nivel 5", "p1",
                          "trivial e urgente", "pequena e grave"]:
            self.assertEqual(
                plantao.acionar("alerta", gravidade)["responsavel"],
                "Maria Souza", gravidade)

    def test_composicao_interno_equipe_libera(self):
        for impacto in ["preparar treinamento interno",
                        "organizar pasta de documentos internos",
                        "organizar pasta documentos internos",
                        "arquivos da equipe",
                        "organizar arquivos da equipe",
                        "apresentacao da equipe interna",
                        "preparar apresentacao da equipe interna",
                        "apresentacao equipe interna",
                        "preparar treinamento da equipe"]:
            self.assertTrue(fabrica._impacto_liberado(impacto),
                            impacto)
        for impacto in ["preparar treinamento externo",
                        "organizar pasta de documentos externos",
                        "organizar pasta de documentos",
                        "preparar apresentacao externa",
                        "apagar arquivos da equipe",
                        "organizar arquivos da equipe e anuncio"]:
            self.assertFalse(fabrica._impacto_liberado(impacto),
                             impacto)


class FalsoPositivoVolta7Test(unittest.TestCase):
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


class ScriptsGeradosVolta7Test(unittest.TestCase):
    def test_gerados_mesma_regra_da_mae(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil",
                                 "funil")
            vigia = carregar_script(destino, "vigia_wake")
            for contexto in WakeContornoNegocioZeroTest.BENIGNO:
                evento = {"id": "1", "tipo": "rotina", **contexto}
                self.assertFalse(
                    vigia.processar_eventos([evento])["acorda_agente"],
                    str(contexto))
            for contexto in WakeContornoNegocioZeroTest.GRAVE:
                evento = {"id": "1", "tipo": "rotina", **contexto}
                self.assertTrue(
                    vigia.processar_eventos([evento])["acorda_agente"],
                    str(contexto))
            auto = carregar_script(destino, "autocriacao")
            self.assertTrue(auto.pode_promover(
                True, MARIA, JOAO, sensivel=False, aprovacao=APROVACAO))
            self.assertTrue(auto.pode_promover(
                True, MARIA, JOAO, sensivel=False,
                aprovacao={**APROVACAO,
                           "registro":
                           "ata de aprovacao sem reprovacao"}))
            futuro_local = (
                datetime.now(timezone.utc) + timedelta(hours=2)
            ).strftime("%Y-%m-%dT%H:%M:%S")
            for aprovacao in [
                    {**APROVACAO, "registro": "aprovacao revogada"},
                    {**APROVACAO, "motivo": "aguardando aprovacao"},
                    {**APROVACAO, "registro": "qualquer coisa"},
                    {**APROVACAO, "registrado_em": "2026-12-18"},
                    {**APROVACAO, "registrado_em": futuro_local},
                    {"aprovado": True, "registro": "ata",
                     "aprovador": pessoa("Carlos Souza", "p-x")},
                    {"aprovado": True, "registro": "ata",
                     "aprovador": pessoa("M\u0430ria Souza", "p-x")}]:
                self.assertFalse(auto.pode_promover(
                    True, MARIA, JOAO, sensivel=False,
                    aprovacao=aprovacao), str(aprovacao))
            self.assertFalse(auto.pode_promover(
                True, pessoa("Carlos Lima", "p-x"), JOAO,
                sensivel=False, aprovacao=APROVACAO))


if __name__ == "__main__":
    unittest.main()
