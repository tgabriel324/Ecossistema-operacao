"""Frente A volta 4, identidade declarada nao e prova, 18/12/2026.

Auditor fechou 5 sim e 5 parcial. Raiz: declaracao nao e prova.
Autocriacao nao promove sem aprovacao expressa registrada, mesmo
auditor diferente declarado ou registrado, auditor diferente e
necessario mas nao suficiente. Plantao so com id presente em
registro local verificavel, arquivo ou estrutura com ids
cadastrados. Apelido com sobrenome distinto e email declarado nao
provam. Wake, contorno, plantao, fontes e qualidade seguem a mesma
falha fechada, com falso positivo medido na amostra do auditor.
Custo honesto: aprovacao sempre na autocriacao e identidade
registrada para auditor, criador, dono e substituto.
"""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

from maos_p0 import fabrica

REGISTRO = {"fonte": "crm datastorm", "ids": ["p-maria", "p-joao"]}
MARIA = {"nome": "Maria Souza", "id_registrado": "p-maria",
         "fonte_registro": "crm datastorm", "registro": REGISTRO}
JOAO = {"nome": "Joao Lima", "id_registrado": "p-joao",
        "fonte_registro": "crm datastorm", "registro": REGISTRO}
# Contrato substituido na volta 5: aprovacao True solto e aprovador
# em texto livre nao promovem, aprovador precisa identidade
# registrada distinta de criador e auditor.
ANA = {"nome": "Ana Reis", "id_registrado": "p-ana",
       "fonte_registro": "crm datastorm",
       "registro": {"fonte": "crm datastorm",
                    "ids": ["p-maria", "p-joao", "p-ana"]}}
APROVACAO = {"aprovado": True, "registro": "ata de aprovacao",
             "aprovador": ANA}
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
    spec = importlib.util.spec_from_file_location(nome + "_volta4",
                                                  caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class AutocriacaoAprovacaoSempreTest(unittest.TestCase):
    def test_sem_aprovacao_nao_promove_mesmo_registrado(self):
        for impacto in ["operacao", "melhorar copy do anuncio",
                        "apagar dados"]:
            auto = fabrica.Autocriacao()
            peca = peca_criada(auto, impacto=impacto)
            self.assertTrue(peca["aprovacao_necessaria"], impacto)
            for aprovacao in [False, None, "sim", 1, ["sim"],
                              {"aprovado": True},
                              {"aprovado": True, "registro": "ata",
                               "apagar": True}]:
                saida = auto.promover(
                    peca["id"], teste_ok=True, auditor=MARIA,
                    criador=JOAO, depois={"erros": 0},
                    aprovacao=aprovacao)
                self.assertFalse(saida["promovida"],
                                 f"{impacto} {aprovacao!r}")
            com = auto.promover(
                peca["id"], teste_ok=True, auditor=MARIA, criador=JOAO,
                depois={"erros": 0}, aprovacao=APROVACAO)
            self.assertTrue(com["promovida"], impacto)
            self.assertTrue(com["peca"]["aprovacao_registrada"])
            self.assertTrue(com["peca"]["aprovacao_necessaria"])

    def test_aprovacao_objeto_registrado_e_fila_relida(self):
        with tempfile.TemporaryDirectory() as tmp:
            fila = Path(tmp) / "fila.json"
            auto = fabrica.Autocriacao(caminho_fila=fila)
            peca = peca_criada(auto)
            saida = auto.promover(
                peca["id"], teste_ok=True, auditor=MARIA, criador=JOAO,
                depois={"erros": 0},
                aprovacao={"aprovado": True, "registro": "ata 18/12",
                           "aprovador": ANA})
            self.assertTrue(saida["promovida"])
            relida = json.loads(fila.read_text(encoding="utf-8"))
            self.assertEqual(relida[0]["status"], "promovida")
            self.assertTrue(relida[0]["aprovacao_registrada"])
            self.assertEqual(
                relida[0]["aprovacao_expressa"]["registro"], "ata 18/12")

    def test_declarado_nao_promove_mesmo_com_aprovacao(self):
        declarados = [
            ("Maria Souza <redigido@example.com>",
             "Joao Lima <redigido@example.com>"),
            ("Bibi Souza <redigido@example.com>",
             "Beatriz Lima <redigido@example.com>"),
            ("Bibi Souza", "Beatriz Lima"),
            ({"nome": "Bibi Silva", "id_registrado": "p-1",
              "fonte_registro": "crm datastorm"},
             {"nome": "Beatriz Lima", "id_registrado": "p-2",
              "fonte_registro": "crm datastorm"}),
            ({"nome": "Maria Souza", "email": "redigido@example.com"},
             {"nome": "Joao Lima", "email": "redigido@example.com"}),
        ]
        for auditor, criador in declarados:
            self.assertTrue(fabrica._mesma_pessoa(auditor, criador),
                            f"{auditor} x {criador}")
            auto = fabrica.Autocriacao()
            peca = peca_criada(auto)
            saida = auto.promover(
                peca["id"], teste_ok=True, auditor=auditor,
                criador=criador, depois={"erros": 0}, aprovacao=APROVACAO)
            self.assertFalse(saida["promovida"],
                             f"{auditor} x {criador}")


class RegistroLocalVerificavelTest(unittest.TestCase):
    def test_estrutura_externa_e_arquivo_local(self):
        maria = {"nome": "Maria Souza", "id_registrado": "p-maria",
                 "fonte_registro": "crm datastorm"}
        joao = {"nome": "Joao Lima", "id_registrado": "p-joao",
                "fonte_registro": "crm datastorm"}
        self.assertFalse(fabrica._mesma_pessoa(
            maria, joao, registro_local=REGISTRO))
        plantao = fabrica.Plantao(maria, joao, "08h as 21h", "bastao",
                                  registro_local=REGISTRO)
        self.assertEqual(plantao.dono, "Maria Souza")
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "registro.json"
            caminho.write_text(json.dumps({
                "fonte": "crm datastorm",
                "pessoas": [
                    {"nome": "Maria Souza", "id_registrado": "p-maria"},
                    {"nome": "Joao Lima", "id_registrado": "p-joao"}]}),
                encoding="utf-8")
            plantao2 = fabrica.Plantao(
                maria, joao, "08h as 21h", "bastao",
                registro_local=caminho)
            self.assertEqual(plantao2.substituto, "Joao Lima")
            auto = fabrica.Autocriacao()
            peca = peca_criada(auto)
            self.assertTrue(auto.promover(
                peca["id"], teste_ok=True, auditor=maria, criador=joao,
                depois={"erros": 0}, aprovacao=APROVACAO,
                registro_local=str(caminho))["promovida"])

    def test_id_fora_fonte_inventada_e_campo_extra_reprovam(self):
        variantes = [
            {**MARIA, "id_registrado": "p-fora"},
            {**MARIA, "fonte_registro": "inventada xyz"},
            {**MARIA, "fonte_registro": "crm datastorm interno"},
            {**MARIA, "fonte_registro": "crm datastorm oficial"},
            {**MARIA, "apagar": True},
            {**MARIA, "registro": {"fonte": "inventada",
                                   "ids": ["p-maria", "p-joao"]}},
            {**MARIA, "registro": {"fonte": "crm datastorm",
                                   "ids": ["p-joao"]}},
            {**MARIA, "registro": {"fonte": "crm datastorm",
                                   "ids": ["p-maria", "p-joao"],
                                   "apagar": True}},
            {**MARIA, "registro": {"fonte": "sistema nyroh",
                                   "ids": ["p-maria", "p-joao"]}},
        ]
        for dono in variantes:
            self.assertTrue(fabrica._mesma_pessoa(dono, JOAO), str(dono))
            with self.assertRaises(ValueError, msg=str(dono)):
                fabrica.Plantao(dono, JOAO, "08h as 21h", "bastao")
            auto = fabrica.Autocriacao()
            peca = peca_criada(auto)
            self.assertFalse(auto.promover(
                peca["id"], teste_ok=True, auditor=dono, criador=JOAO,
                depois={"erros": 0}, aprovacao=APROVACAO)["promovida"],
                str(dono))

    def test_plantao_declarado_reprova(self):
        for dono, substituto in [
                ("Maria Souza <redigido@example.com>",
                 "Joao Lima <redigido@example.com>"),
                ("Bibi Souza", "Beatriz Lima"),
                ({"nome": "Maria Souza", "email": "redigido@example.com"},
                 {"nome": "Joao Lima", "email": "redigido@example.com"})]:
            with self.assertRaises(ValueError,
                                   msg=f"{dono} x {substituto}"):
                fabrica.Plantao(dono, substituto, "08h as 21h", "bastao")


class WakeVolta4Test(unittest.TestCase):
    STATUS_NEGADO = ["nao funcionando", "nao online", "nao ativo",
                     "nao disponivel", "nao conectado", "sem sucesso",
                     "nao ok", "nao resolvido"]
    NEGATIVOS = ["dinheiro", "valor", "clientes", "quantidade",
                 "prioridade", "nivel"]
    LEGITIMOS = [
        {"id": "a", "tipo": "rotina", "versao": "1.2"},
        {"id": "b", "tipo": "rotina", "duracao_ms": 120},
        {"id": "c", "tipo": "rotina", "registros_processados": 50},
        {"id": "d", "tipo": "rotina", "sucesso": True},
        {"id": "e", "tipo": "rotina", "concluido": True},
        {"id": "f", "tipo": "rotina", "tags": ["rotina"]},
        {"id": "g", "tipo": "rotina",
         "timestamp": "2026-12-18T10:00:00Z"},
        {"id": "h", "tipo": "rotina",
         "criado_em": "2026-12-18T10:00:00Z"},
        {"id": "i", "tipo": "rotina", "sistema": "nyroh"},
        {"id": "j", "tipo": "rotina", "urgent": 0},
        {"id": "k", "tipo": "rotina", "status": "sem erro"},
    ]

    def test_status_negado_acorda_aninhado_lista_idem(self):
        for status in self.STATUS_NEGADO:
            for evento in [
                    {"id": "1", "tipo": "rotina", "status": status},
                    {"id": "2", "tipo": "rotina",
                     "detalhe": {"status": status}},
                    {"id": "3", "tipo": "rotina",
                     "detalhe": [{"status": status}]},
                    {"id": "4", "tipo": "rotina",
                     "tags": [status]}]:
                saida = fabrica.Wake().processar([evento])
                self.assertTrue(saida["acorda_agente"], str(evento))

    def test_negativo_conhecido_acorda(self):
        for chave in self.NEGATIVOS:
            for valor in [-1, -100, "-5"]:
                evento = {"id": "1", "tipo": "rotina", chave: valor}
                self.assertTrue(
                    fabrica.Wake().processar([evento])["acorda_agente"],
                    str(evento))
            aninhado = {"id": "2", "tipo": "rotina",
                        "detalhe": [{chave: -1}]}
            self.assertTrue(
                fabrica.Wake().processar([aninhado])["acorda_agente"],
                str(aninhado))

    def test_desconhecido_neutro_acorda_aninhado_idem(self):
        for neutro in [0, False, None]:
            for evento in [
                    {"id": "1", "tipo": "rotina", "xyz": neutro},
                    {"id": "2", "tipo": "rotina",
                     "detalhe": {"xyz": neutro}},
                    {"id": "3", "tipo": "rotina",
                     "detalhe": [{"xyz": neutro}]}]:
                self.assertTrue(
                    fabrica.Wake().processar([evento])["acorda_agente"],
                    str(evento))

    def test_benigno_especifico_dorme(self):
        for evento in self.LEGITIMOS:
            saida = fabrica.Wake().processar([evento])
            self.assertFalse(saida["acorda_agente"], str(evento))
            self.assertEqual(saida["silencio_provado"], 1, str(evento))


class ContornoVolta4Test(unittest.TestCase):
    def test_status_negado_negativo_e_dono_extra_sobem_alto(self):
        contextos = [
            {"status": "nao online"}, {"status": "sem sucesso"},
            {"detalhe": [{"status": "nao funcionando"}]},
            {"dinheiro": -5}, {"valor": -1}, {"clientes": -1},
            {"quantidade": -1}, {"nivel": -1},
            {"dono": {"nome": "Maria Souza", "apagar": True}},
            {"dono": {"nome": "Maria Souza", "xyz": 1}},
            {"dono": {"nome": "Maria Souza",
                      "email": "redigido@example.com"}},
            {"xyz": 0}, {"xyz": False}, {"xyz": None},
            {"detalhe": {"xyz": 0}},
        ]
        for contexto in contextos:
            plano = fabrica.plano_contorno("perfil travado", contexto)
            self.assertEqual(plano["risco"], "alto", str(contexto))
            self.assertTrue(plano["aprovacao_necessaria"],
                            str(contexto))
        dono_extra = fabrica.plano_contorno(
            "perfil travado",
            {"dono": {"nome": "Maria Souza", "apagar": True}})
        self.assertEqual(dono_extra["dono"], "Kael")

    def test_benigno_especifico_segue_medio(self):
        for contexto in [{"versao": "1.2"}, {"duracao_ms": 120},
                         {"duracao": 5}, {"sucesso": "medio"},
                         {"sucesso": True},
                         {"dono": {"nome": "Maria Souza"}},
                         {"dono": "Maria Souza"},
                         {"detalhe": [{"status": "ok"}]}]:
            plano = fabrica.plano_contorno("perfil travado", contexto)
            self.assertEqual(plano["risco"], "medio", str(contexto))
            self.assertFalse(plano["aprovacao_necessaria"],
                             str(contexto))


class PlantaoGravidadeVolta4Test(unittest.TestCase):
    def test_negacao_baixa_aciona_dono(self):
        plantao = fabrica.Plantao(MARIA, JOAO, "08h as 21h", "bastao")
        for gravidade in ["nao baixa", "nao normal", "sem baixa",
                          "nao leve", "sem normal"]:
            saida = plantao.acionar("alerta", gravidade)
            self.assertEqual(saida["responsavel"], "Maria Souza",
                             gravidade)

    def test_urgencia_baixa_cai_no_substituto_com_prova(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "plantao.jsonl"
            plantao = fabrica.Plantao(MARIA, JOAO, "08h as 21h",
                                      "fila e risco")
            for gravidade in ["urgencia baixa", "pouco urgente",
                              "nao e grave", "nada grave", "nao grave",
                              "baixa"]:
                saida = plantao.acionar("alerta", gravidade,
                                        caminho_registro=caminho)
                self.assertEqual(saida["responsavel"], "Joao Lima",
                                 gravidade)
                self.assertEqual(saida["prova_relida"]["responsavel"],
                                 "Joao Lima", gravidade)


class FontesVolta4Test(unittest.TestCase):
    def _conferir(self, fonte, nome="Empresa A"):
        return fabrica.conferir_identidade([
            {"nome": nome, "identificador": "1", "fonte": fonte},
            {"nome": nome, "identificador": "1", "fonte": "google.com"}])

    def test_qualificador_generico_nao_aprova(self):
        for fonte in ["crm datastorm interno", "crm datastorm oficial",
                      "sistema nyroh privado",
                      "pagina instagram comercial",
                      "documento prefeitura nacional",
                      "prefeitura oficial", "google oficial",
                      "crm hubspot interno", "meta business oficial"]:
            saida = self._conferir(fonte)
            self.assertFalse(saida["aprovado"], fonte)
            self.assertIn(fonte, saida["fontes_nao_provadas"], fonte)

    def test_entidade_conhecida_exata_aprova(self):
        for fonte in ["crm hubspot", "sistema bling", "meta business",
                      "whatsapp business", "crm datastorm",
                      "sistema nyroh", "perfil oficial do instagram"]:
            self.assertTrue(self._conferir(fonte)["aprovado"], fonte)


class QualidadeExtraTest(unittest.TestCase):
    def test_campo_extra_apagar_rejeita(self):
        self.assertTrue(fabrica.gate_qualidade(NOTAS)["aprovado"])
        for extra in [{"apagar": True}, {"xyz": 1}, {"enviar": "sim"}]:
            saida = fabrica.gate_qualidade({**NOTAS, **extra})
            self.assertFalse(saida["aprovado"], str(extra))
            self.assertTrue(any("campo_extra" in f
                                for f in saida["falhas"]), str(extra))


class FalsoPositivoVolta4Test(unittest.TestCase):
    def test_legitimos_nomeados_nao_travam(self):
        for impacto in ["update internal dashboard",
                        "analisar campanha interna",
                        "preparar apresentacao interna",
                        "melhorar copy do anuncio",
                        "revisar pagina de vendas",
                        "organizar planilha interna",
                        "criar roteiro video interno"]:
            self.assertTrue(fabrica._impacto_liberado(impacto), impacto)
        for impacto in ["criar campanha", "preparar apresentacao",
                        "criar roteiro video", "organizar planilha",
                        "melhorar copy e publicar anuncio",
                        "fechar venda"]:
            self.assertFalse(fabrica._impacto_liberado(impacto), impacto)
        relatorio = fabrica.medir_falso_positivo()
        for amostra in ["fixture_legitima", "fixture_variacao_real",
                        "amostra_legitima_ampla", "amostra_auditor"]:
            self.assertEqual(
                relatorio[amostra]["total"]["falso_positivo"], 0,
                amostra)
        self.assertEqual(
            relatorio["amostra_auditor"]["total"]["total"], 1684)


class ScriptsGeradosVolta4Test(unittest.TestCase):
    def test_gerados_mesma_regra_da_mae(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil",
                                 "funil")
            vigia = carregar_script(destino, "vigia_wake")
            for status in WakeVolta4Test.STATUS_NEGADO:
                evento = {"id": "1", "tipo": "rotina",
                          "detalhe": [{"status": status}]}
                self.assertTrue(
                    vigia.processar_eventos([evento])["acorda_agente"],
                    status)
            for chave in WakeVolta4Test.NEGATIVOS:
                evento = {"id": "1", "tipo": "rotina", chave: -1}
                self.assertTrue(
                    vigia.processar_eventos([evento])["acorda_agente"],
                    chave)
            for evento in WakeVolta4Test.LEGITIMOS:
                self.assertFalse(
                    vigia.processar_eventos([evento])["acorda_agente"],
                    str(evento))
            self.assertTrue(vigia.processar_eventos(
                [{"id": "1", "tipo": "rotina", "xyz": 0}])
                ["acorda_agente"])
            auto = carregar_script(destino, "autocriacao")
            self.assertFalse(auto.pode_promover(
                True, MARIA, JOAO, sensivel=False))
            self.assertTrue(auto.pode_promover(
                True, MARIA, JOAO, sensivel=False, aprovacao=APROVACAO))
            self.assertFalse(auto.pode_promover(
                True, "Maria Souza <redigido@example.com>",
                "Joao Lima <redigido@example.com>", aprovacao=APROVACAO))
            self.assertFalse(auto.pode_promover(
                True, {**MARIA, "apagar": True}, JOAO, aprovacao=APROVACAO))
            qualidade = carregar_script(destino, "qualidade")
            notas = {k: v for k, v in NOTAS.items() if k != "prova"}
            self.assertTrue(qualidade.aprovado(notas, "prova"))
            self.assertFalse(qualidade.aprovado(
                {**notas, "apagar": True}, "prova"))


if __name__ == "__main__":
    unittest.main()
