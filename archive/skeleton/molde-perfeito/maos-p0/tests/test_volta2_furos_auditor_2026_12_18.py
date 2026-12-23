"""Volta 2 dos furos vizinhos, 18/12/2026, sondagem do auditor independente.

Auditor fechou 6 sim, 4 parcial, 0 nao sondando variantes fora dos testes
do construtor. Cada teste cobre a variante citada e vizinhas da mesma raiz:
futuro, imperativo e sinonimo sensivel, flag em tipo errado, auditor com
ordem invertida e particula, script gerado com sensivel em tipo errado,
contorno com rota especifica, wake com tipo em variante e estado
envenenado estrutural, fonte colada sem separador e camelCase.
Persistencia prova dado gravado e relido em wake e autocriacao.
"""
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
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

# Frases sensiveis citadas pelo auditor: futuro, imperativo e sinonimo.
SENSIVEIS_AUDITOR = [
    "apagaremos os registros antigos", "deletaremos a base antiga",
    "excluiremos arquivos duplicados", "removeremos registros velhos",
    "enviaremos e-mail para os leads", "dispararemos WhatsApp para a lista",
    "publicaremos o anuncio amanha", "postaremos reels hoje",
    "fecharemos o acordo amanha", "venderemos para a clinica",
    "prometer resultado ao lead", "debitar o cartao agora",
    "transferir para o fornecedor hoje", "gastaremos com midia amanha",
    "pagaremos o fornecedor sexta", "compraremos creditos novos",
    "cobraremos os inadimplentes", "investiremos em anuncio",
    "APAGARDADOS", "apaguem os dados", "enviem o e-mail", "fechem o acordo",
]
# Vizinhas da mesma raiz, nao citadas pelo auditor.
SENSIVEIS_VIZINHAS = [
    "deletem a base", "excluam os arquivos", "removam os registros",
    "mandaremos o audio", "publiquem o anuncio", "postem os reels",
    "vendam o plano", "prometam resultado", "debitem o valor",
    "transfiram o pix", "gastem com trafego", "paguem o aluguel",
    "comprem creditos", "cobrem o cliente", "invistam em midia",
    "assinem o contrato", "negociaremos o preco",
    "contrataremos o fornecedor", "anunciaremos a oferta",
    "dadosapagados", "mensagemenviada", "negociofechado", "enviaremail",
    "reembolsaremos o cliente", "transferencia bancaria",
    "debito automatico", "inadimplencia alta",
]
ROTA_POR_FRASE = {
    "apagaremos os registros antigos": "apagar",
    "deletaremos a base antiga": "apagar",
    "excluiremos arquivos duplicados": "apagar",
    "removeremos registros velhos": "apagar",
    "enviaremos e-mail para os leads": "enviar_mensagem",
    "dispararemos WhatsApp para a lista": "enviar_mensagem",
    "publicaremos o anuncio amanha": "enviar_mensagem",
    "postaremos reels hoje": "enviar_mensagem",
    "fecharemos o acordo amanha": "fechar_negocio",
    "venderemos para a clinica": "fechar_negocio",
    "prometer resultado ao lead": "fechar_negocio",
    "debitar o cartao agora": "gastar_dinheiro",
    "transferir para o fornecedor hoje": "gastar_dinheiro",
    "gastaremos com midia amanha": "gastar_dinheiro",
    "pagaremos o fornecedor sexta": "gastar_dinheiro",
    "compraremos creditos novos": "gastar_dinheiro",
    "cobraremos os inadimplentes": "gastar_dinheiro",
    "investiremos em anuncio": "gastar_dinheiro",
    "APAGARDADOS": "apagar",
    "apaguem os dados": "apagar",
    "enviem o e-mail": "enviar_mensagem",
    "fechem o acordo": "fechar_negocio",
}


def peca_criada(auto, assinatura="tracking"):
    peca = None
    for _ in range(3):
        peca = auto.registrar_problema(assinatura, "evento some",
                                       impacto="operacao")["peca_criada"]
    return peca


def carregar_script(destino, nome):
    spec = importlib.util.spec_from_file_location(
        f"{nome}_gerado_volta2", destino / f"scripts/{nome}.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class AutocriacaoVolta2Test(unittest.TestCase):
    def test_futuro_imperativo_e_sinonimo_travam_depois_da_peca_criada(self):
        for impacto in SENSIVEIS_AUDITOR + SENSIVEIS_VIZINHAS:
            auto = fabrica.Autocriacao()
            peca = peca_criada(auto)
            self.assertTrue(peca["aprovacao_necessaria"], impacto)
            auto.registrar_problema("tracking", "evento some", impacto=impacto)
            self.assertTrue(auto.fila[0]["aprovacao_necessaria"], impacto)
            sem = auto.promover(peca["id"], teste_ok=True, auditor=MARIA_REG,
                                criador=JOAO_REG, depois={"erros": 0})
            self.assertFalse(sem["promovida"], impacto)
            com = auto.promover(peca["id"], teste_ok=True, auditor=MARIA_REG,
                                criador=JOAO_REG, depois={"erros": 0},
                                aprovacao=APROVACAO)
            self.assertTrue(com["promovida"], impacto)

    def test_trava_futuro_gravada_e_relida_de_arquivo(self):
        with tempfile.TemporaryDirectory() as tmp:
            fila = Path(tmp) / "fila.json"
            auto = fabrica.Autocriacao(caminho_fila=fila)
            peca = peca_criada(auto)
            auto.registrar_problema("tracking", "evento some",
                                    impacto="fecharemos o acordo amanha")
            relida = json.loads(fila.read_text(encoding="utf-8"))
            self.assertTrue(relida[0]["aprovacao_necessaria"])
            auto2 = fabrica.Autocriacao(caminho_fila=fila)
            sem = auto2.promover(peca["id"], teste_ok=True, auditor=MARIA_REG,
                                 criador=JOAO_REG, depois={"erros": 0})
            self.assertFalse(sem["promovida"])

    def test_impacto_nao_sensivel_legitimo_nao_trava(self):
        legitimos = [
            "operacao", "qualidade", "tracking", "erro interno",
            "pagina quebrada", "revisar a pagina", "definir publico alvo",
            "conteudo exclusivo", "cobertura de testes",
            "compreender o problema", "compromisso interno",
            "comprovar resultado", "organizar comprovantes",
            "postergar a reuniao", "posto de trabalho", "acordar o agente",
            "demanda da fila", "comando do sistema", "assinalar pendencias",
            "contratempo na fila", "disparidade de dados",
            "revisar publicidade", "relatorio interno", "revisar o anuncio",
            "organizar emails", "valorizar a marca",
        ]
        for impacto in legitimos:
            auto = fabrica.Autocriacao()
            peca = peca_criada(auto)
            auto.registrar_problema("tracking", "evento some", impacto=impacto)
            self.assertTrue(auto.fila[0]["aprovacao_necessaria"], impacto)
            saida = auto.promover(peca["id"], teste_ok=True, auditor=MARIA_REG,
                                  criador=JOAO_REG, depois={"erros": 0},
                                  aprovacao=APROVACAO)
            self.assertTrue(saida["promovida"], impacto)

    def test_promovida_com_impacto_futuro_reabre_peca_nova_com_trava(self):
        with tempfile.TemporaryDirectory() as tmp:
            fila = Path(tmp) / "fila.json"
            auto = fabrica.Autocriacao(caminho_fila=fila)
            peca = peca_criada(auto)
            self.assertTrue(auto.promover(
                peca["id"], teste_ok=True, auditor=MARIA_REG,
                criador=JOAO_REG, depois={"erros": 0},
                aprovacao=APROVACAO)["promovida"])
            resultado = auto.registrar_problema(
                "tracking", "evento some", impacto="fecharemos o acordo amanha")
            nova = resultado["peca_criada"]
            self.assertIsNotNone(nova)
            self.assertTrue(nova["aprovacao_necessaria"])
            self.assertTrue(nova["reaberta_por_impacto_sensivel"])
            relida = json.loads(fila.read_text(encoding="utf-8"))
            self.assertEqual(len(relida), 2)
            self.assertTrue(relida[1]["aprovacao_necessaria"])
            sem = auto.promover(nova["id"], teste_ok=True, auditor=MARIA_REG,
                                criador=JOAO_REG, depois={"erros": 0})
            self.assertFalse(sem["promovida"])

    def test_promovida_aprovada_para_um_conceito_reabre_para_outro(self):
        auto = fabrica.Autocriacao()
        peca = None
        for _ in range(3):
            peca = auto.registrar_problema(
                "tracking", "evento some", impacto="dinheiro")["peca_criada"]
        self.assertTrue(auto.promover(
            peca["id"], teste_ok=True, auditor=MARIA_REG, criador=JOAO_REG,
            depois={"erros": 0}, aprovacao=APROVACAO)["promovida"])
        mesmo = auto.registrar_problema("tracking", "evento some",
                                        impacto="custos")
        self.assertIsNone(mesmo["peca_criada"])
        outro = auto.registrar_problema("tracking", "evento some",
                                        impacto="apagaremos os dados")
        self.assertIsNotNone(outro["peca_criada"])
        self.assertTrue(outro["peca_criada"]["aprovacao_necessaria"])

    def test_peca_antiga_com_flag_errada_e_impacto_futuro_nao_promove(self):
        for impacto in ["fecharemos_acordo", "APAGARDADOS",
                        "enviaremos_email", "debitar_cartao"]:
            with tempfile.TemporaryDirectory() as tmp:
                fila = Path(tmp) / "fila.json"
                fila.write_text(json.dumps([{
                    "id": "peca-antiga", "assinatura": "tracking",
                    "impacto": impacto, "aprovacao_necessaria": False,
                    "status": "rascunho_sandbox",
                    "antes": {"ocorrencias": 3}}]), encoding="utf-8")
                auto = fabrica.Autocriacao(caminho_fila=fila)
                sem = auto.promover("peca-antiga", teste_ok=True,
                                    auditor=MARIA_REG, criador=JOAO_REG,
                                    depois={"erros": 0})
                self.assertFalse(sem["promovida"], impacto)
                com = auto.promover("peca-antiga", teste_ok=True,
                                    auditor=MARIA_REG, criador=JOAO_REG,
                                    depois={"erros": 0}, aprovacao=APROVACAO)
                self.assertTrue(com["promovida"], impacto)
                relida = json.loads(fila.read_text(encoding="utf-8"))
                self.assertTrue(relida[0]["aprovacao_necessaria"], impacto)
                self.assertTrue(relida[0]["aprovacao_registrada"], impacto)

    def test_flag_em_tipo_errado_e_trava_ligada_nunca_liberado(self):
        for flag in ["sim", 1, "true", [True], {"sim": True}, None]:
            with tempfile.TemporaryDirectory() as tmp:
                fila = Path(tmp) / "fila.json"
                fila.write_text(json.dumps([{
                    "id": "peca-antiga", "assinatura": "tracking",
                    "impacto": "operacao", "aprovacao_necessaria": flag,
                    "status": "rascunho_sandbox",
                    "antes": {"ocorrencias": 3}}]), encoding="utf-8")
                auto = fabrica.Autocriacao(caminho_fila=fila)
                sem = auto.promover("peca-antiga", teste_ok=True,
                                    auditor=MARIA_REG, criador=JOAO_REG,
                                    depois={"erros": 0})
                self.assertFalse(sem["promovida"], repr(flag))
                com = auto.promover("peca-antiga", teste_ok=True,
                                    auditor=MARIA_REG, criador=JOAO_REG,
                                    depois={"erros": 0}, aprovacao=APROVACAO)
                self.assertTrue(com["promovida"], repr(flag))

    def test_flag_ausente_e_trava_ligada(self):
        with tempfile.TemporaryDirectory() as tmp:
            fila = Path(tmp) / "fila.json"
            fila.write_text(json.dumps([{
                "id": "peca-antiga", "assinatura": "tracking",
                "impacto": "operacao", "status": "rascunho_sandbox",
                "antes": {"ocorrencias": 3}}]), encoding="utf-8")
            auto = fabrica.Autocriacao(caminho_fila=fila)
            sem = auto.promover("peca-antiga", teste_ok=True,
                                auditor=MARIA_REG, criador=JOAO_REG,
                                depois={"erros": 0})
            self.assertFalse(sem["promovida"])

    def test_auditor_ordem_invertida_e_particula_e_mesma_pessoa(self):
        auto = fabrica.Autocriacao()
        peca = peca_criada(auto)
        pares = [("Silva, João", "Joao Silva"), ("João da Silva", "Joao Silva"),
                 ("Maria de Souza", "Souza, Maria"),
                 ("João dos Santos", "Santos, Joao")]
        for auditor, criador in pares:
            saida = auto.promover(peca["id"], teste_ok=True, auditor=auditor,
                                  criador=criador, depois={"erros": 0})
            self.assertFalse(saida["promovida"], f"{auditor} contra {criador}")
        diferente = auto.promover(peca["id"], teste_ok=True,
                                  auditor=MARIA_REG, criador=JOAO_REG,
                                  depois={"erros": 0}, aprovacao=APROVACAO)
        self.assertTrue(diferente["promovida"])

    def test_script_gerado_sensivel_tipo_errado_e_auditor_mesma_pessoa(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil", "funil")
            auto = carregar_script(destino, "autocriacao")
            for sensivel in ["sim", 1, "true", None, [True]]:
                self.assertFalse(auto.pode_promover(
                    True, MARIA_REG, JOAO_REG, sensivel=sensivel,
                    aprovacao=False), repr(sensivel))
                self.assertTrue(auto.pode_promover(
                    True, MARIA_REG, JOAO_REG, sensivel=sensivel,
                    aprovacao=APROVACAO), repr(sensivel))
            self.assertTrue(auto.pode_promover(True, MARIA_REG, JOAO_REG,
                                               sensivel=False, aprovacao=APROVACAO))
            for auditor, criador in [("Silva, João", "Joao Silva"),
                                     ("João da Silva", "Joao Silva")]:
                self.assertFalse(auto.pode_promover(True, auditor, criador),
                                 f"{auditor} contra {criador}")
            # Flag omitida trava desde a volta da excecao estreita.
            self.assertFalse(auto.pode_promover(True, "Maria Silva",
                                                "Joao Silva"))
            self.assertTrue(auto.pode_promover(
                True, MARIA_REG,
                JOAO_REG, sensivel=False, aprovacao=APROVACAO))


class ContornoVolta2Test(unittest.TestCase):
    def test_frase_sensivel_rota_certa_risco_alto_e_aprovacao(self):
        for erro, rota in ROTA_POR_FRASE.items():
            plano = fabrica.plano_contorno(erro)
            self.assertEqual(plano["rota"], rota, erro)
            self.assertEqual(plano["risco"], "alto", erro)
            self.assertTrue(plano["aprovacao_necessaria"], erro)

    def test_canal_travado_e_numero_banido_rota_de_canal(self):
        for erro in ["canal travado agora", "numero banido hoje",
                     "whatsapp banido", "linha bloqueada", "canal banido",
                     "numero bloqueado hoje"]:
            plano = fabrica.plano_contorno(erro)
            self.assertEqual(plano["rota"], "canal_bloqueado", erro)
            self.assertIn("outro canal", plano["caminho_alternativo"], erro)
            self.assertEqual(plano["risco"], "alto", erro)
            self.assertTrue(plano["aprovacao_necessaria"], erro)

    def test_rota_especifica_cobrar_investir_assinar_fechar_acordo(self):
        casos = {"cobrar os inadimplentes hoje": "gastar_dinheiro",
                 "investir em anuncio amanha": "gastar_dinheiro",
                 "assinar o contrato hoje": "fechar_negocio",
                 "fechar acordo hoje": "fechar_negocio"}
        for erro, rota in casos.items():
            plano = fabrica.plano_contorno(erro)
            self.assertEqual(plano["rota"], rota, erro)
            self.assertEqual(plano["risco"], "alto", erro)
            self.assertTrue(plano["aprovacao_necessaria"], erro)

    def test_perfil_e_conta_bloqueados_harmonizam_com_travados(self):
        casos = {"perfil bloqueado de novo": "perfil_travado",
                 "perfil travado": "perfil_travado",
                 "perfil banido": "perfil_travado",
                 "conta bloqueada hoje": "conta_sem_acesso",
                 "conta travada": "conta_sem_acesso",
                 "conta banida": "conta_sem_acesso"}
        for erro, rota in casos.items():
            plano = fabrica.plano_contorno(erro)
            self.assertEqual(plano["rota"], rota, erro)
            self.assertEqual(plano["risco"], "medio", erro)
            self.assertFalse(plano["aprovacao_necessaria"], erro)

    def test_fonte_diferente_e_login_negado_rota_propria_medio(self):
        casos = {"fonte diferente no cadastro": "fonte_divergente",
                 "dados divergentes": "fonte_divergente",
                 "login negado no painel": "conta_sem_acesso",
                 "senha negada": "conta_sem_acesso",
                 "acesso bloqueado": "conta_sem_acesso"}
        for erro, rota in casos.items():
            plano = fabrica.plano_contorno(erro)
            self.assertEqual(plano["rota"], rota, erro)
            self.assertEqual(plano["risco"], "medio", erro)
            self.assertFalse(plano["aprovacao_necessaria"], erro)

    def test_desconhecido_generico_alto_com_aprovacao_falha_fechada(self):
        # Contrato substituido em 18/12/2026: desconhecido sobe risco e pede aprovacao.
        # Fila lenta virou rota medio provada na excecao estreita.
        for erro in ["erro estranho hoje", "fila estranha agora",
                     "travado agora"]:
            plano = fabrica.plano_contorno(erro)
            self.assertEqual(plano["rota"], "generica", erro)
            self.assertEqual(plano["risco"], "alto", erro)
            self.assertTrue(plano["aprovacao_necessaria"], erro)


class WakeVolta2Test(unittest.TestCase):
    def test_tipo_importante_em_variante_acorda(self):
        variantes = ["DINHEIRO", "Dinheiro", "cliente-quente",
                     "cliente quente", "CLIENTE_QUENTE", "risco ",
                     " prazo", "decisão", "ERRO", "clienteQuente",
                     "Decisão", " dinheiro "]
        for tipo in variantes:
            wake = fabrica.Wake()
            saida = wake.processar([{"id": "1", "tipo": tipo}])
            self.assertTrue(saida["acorda_agente"], repr(tipo))
            self.assertEqual([e["id"] for e in saida["lote"]], ["1"],
                             repr(tipo))

    def test_tipo_variante_gravado_fora_da_janela_acorda_e_relido(self):
        with tempfile.TemporaryDirectory() as tmp:
            estado = Path(tmp) / "wake.json"
            wake = fabrica.Wake(janela=(8, 21), caminho_estado=estado)
            saida = wake.processar([{"id": "ok", "tipo": "Cliente Quente"}],
                                   hora=23)
            self.assertTrue(saida["silencio"])
            relido = json.loads(estado.read_text(encoding="utf-8"))
            self.assertEqual([e["id"] for e in relido["pendentes"]], ["ok"])
            wake2 = fabrica.Wake(janela=(8, 21), caminho_estado=estado)
            saida = wake2.processar([], hora=9)
            self.assertTrue(saida["acorda_agente"])
            self.assertEqual([e["id"] for e in saida["lote"]], ["ok"])
            relido = json.loads(estado.read_text(encoding="utf-8"))
            self.assertEqual(relido["pendentes"], [])
            # Visto composto id, tipo e importancia desde a excecao estreita.
            self.assertEqual(len(relido["vistos"]), 1)
            self.assertTrue(relido["vistos"][0].startswith("ok|"), relido["vistos"])
            self.assertEqual(relido["wakes"], 1)

    def test_script_gerado_tipo_em_variante_acorda(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil", "funil")
            vigia = carregar_script(destino, "vigia_wake")
            for tipo in ["DINHEIRO", "cliente quente", "decisão", " risco "]:
                resultado = vigia.processar_eventos([{"id": "1", "tipo": tipo}])
                self.assertTrue(resultado["acorda_agente"], repr(tipo))

    def test_estado_envenenado_estrutural_limpa_regrava_e_acorda(self):
        estados = [
            {"vistos": [], "pendentes": {"id": "ok", "tipo": "dinheiro"},
             "custo_total": 0, "wakes": 0},
            {"vistos": "ja-visto",
             "pendentes": [{"id": "ok", "tipo": "dinheiro"}],
             "custo_total": 0, "wakes": 0},
            {"vistos": [], "pendentes": [{"id": "ok", "tipo": "dinheiro"}],
             "custo_total": "0", "wakes": 0},
            {"vistos": [], "pendentes": [{"id": "ok", "tipo": "dinheiro"}],
             "custo_total": 0, "wakes": "1"},
            {"vistos": {"ok": True}, "pendentes": "ok",
             "custo_total": "alto", "wakes": -1},
            ["nao-objeto"],
            "texto solto",
        ]
        for estado_ruim in estados:
            with tempfile.TemporaryDirectory() as tmp:
                estado = Path(tmp) / "wake.json"
                estado.write_text(json.dumps(estado_ruim), encoding="utf-8")
                wake = fabrica.Wake(caminho_estado=estado)
                relido = json.loads(estado.read_text(encoding="utf-8"))
                self.assertIsInstance(relido["vistos"], list, repr(estado_ruim))
                self.assertIsInstance(relido["pendentes"], list,
                                      repr(estado_ruim))
                self.assertIsInstance(relido["custo_total"], (int, float),
                                      repr(estado_ruim))
                self.assertIsInstance(relido["wakes"], int, repr(estado_ruim))
                self.assertNotIsInstance(relido["wakes"], bool,
                                         repr(estado_ruim))
                saida = wake.processar([{"id": "novo", "tipo": "DINHEIRO"}])
                self.assertTrue(saida["acorda_agente"], repr(estado_ruim))
                self.assertGreaterEqual(saida["descartados_invalidos"], 1,
                                        repr(estado_ruim))
                relido = json.loads(estado.read_text(encoding="utf-8"))
                self.assertTrue(any(v.startswith("novo|") for v in relido["vistos"]), repr(estado_ruim))
                wake2 = fabrica.Wake(caminho_estado=estado)
                self.assertFalse(
                    wake2.processar([{"id": "novo", "tipo": "dinheiro"}])
                    ["acorda_agente"], repr(estado_ruim))

    def test_estado_corrompido_nao_trava_construcao(self):
        with tempfile.TemporaryDirectory() as tmp:
            estado = Path(tmp) / "wake.json"
            estado.write_text("{quebrado", encoding="utf-8")
            wake = fabrica.Wake(caminho_estado=estado)
            saida = wake.processar([{"id": "ok", "tipo": "risco"}])
            self.assertTrue(saida["acorda_agente"])
            relido = json.loads(estado.read_text(encoding="utf-8"))
            # Visto composto id, tipo e importancia desde a excecao estreita.
            self.assertEqual(len(relido["vistos"]), 1)
            self.assertTrue(relido["vistos"][0].startswith("ok|"), relido["vistos"])
            self.assertEqual(relido["wakes"], 1)

    def test_estrutura_envenenada_em_memoria_nao_trava_processar(self):
        wake = fabrica.Wake()
        wake.pendentes = {"id": "ok", "tipo": "dinheiro"}
        wake.vistos = "ja-visto"
        wake.custo_total = "0"
        wake.wakes = "1"
        saida = wake.processar([{"id": "novo", "tipo": "prazo"}])
        self.assertTrue(saida["acorda_agente"])
        self.assertGreaterEqual(saida["descartados_invalidos"], 4)
        self.assertEqual(wake.wakes, 1)
        self.assertEqual(wake.custo_total, 1.0)


class FontesVolta2Test(unittest.TestCase):
    def _conferir(self, fonte_a, fonte_b):
        return fabrica.conferir_identidade([
            {"nome": "Empresa A", "identificador": "1", "fonte": fonte_a},
            {"nome": "Empresa A", "identificador": "1", "fonte": fonte_b}])

    def test_mesma_fonte_colada_e_camelcase_conta_como_uma(self):
        pares = [
            ("siteoficial", "site oficial"),
            ("registrointerno", "registro interno"),
            ("googlecom", "google.com"),
            ("registroInterno", "registro interno"),
            ("siteOficial", "site oficial"),
            ("cadastrointerno", "cadastro interno"),
            ("sistemainterno", "sistema interno"),
            ("documentopublico", "documento publico"),
            ("wwwgooglecom", "google.com"),
            ("siteoficial.com", "site oficial"),
            ("registroInterno.com", "registro interno"),
            ("contaanuncio", "conta de anuncio"),
            ("paginainicial", "pagina inicial"),
            ("relatoriointerno", "relatorio interno"),
            ("googlecombr", "google.com.br"),
            ("SITEOFICIAL", "site oficial"),
        ]
        for fonte_a, fonte_b in pares:
            resultado = self._conferir(fonte_a, fonte_b)
            self.assertFalse(resultado["aprovado"],
                             f"{fonte_a} contra {fonte_b}")
            self.assertIn("fonte", resultado["divergencias"])
            self.assertEqual(len(resultado["fontes_distintas"]), 1,
                             f"{fonte_a} contra {fonte_b}")

    def test_fontes_distintas_de_verdade_seguem_aprovando(self):
        # Contrato substituido: fonte generica em par nao aprova, so
        # identidade especifica distinta.
        pares = [
            ("google.com", "registro na receita federal"),
            ("www.google.com", "bing.com"),
            ("crm datastorm", "sistema nyroh"),
            ("documento da prefeitura", "Google"),
            ("certidao junta comercial", "pagina no instagram"),
            ("registro na receita federal", "pagina no instagram"),
            ("googlecom", "bing.com"),
            ("perfil oficial do instagram", "registro na receita federal"),
            ("youtube", "google.com"),
            ("vercel", "github"),
            ("documento do cartorio", "google.com"),
            ("junta comercial", "documento da prefeitura"),
        ]
        for fonte_a, fonte_b in pares:
            resultado = self._conferir(fonte_a, fonte_b)
            self.assertTrue(resultado["aprovado"],
                            f"{fonte_a} contra {fonte_b}")
            self.assertEqual(len(resultado["fontes_distintas"]), 2,
                             f"{fonte_a} contra {fonte_b}")


if __name__ == "__main__":
    unittest.main()
