"""Furos vizinhos 18/12/2026: autocriacao, wake, contorno e fontes.

Cada teste reproduz o furo citado pelo coordenador e variantes vizinhas:
acento, plural, caixa alta, hifen, www, subdominio e frase natural com
palavra extra. Persistencia prova dado gravado e relido.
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


def peca_criada(auto, assinatura="tracking"):
    peca = None
    for _ in range(3):
        peca = auto.registrar_problema(assinatura, "evento some",
                                       impacto="operacao")["peca_criada"]
    return peca


class AutocriacaoFuroVizinhoTest(unittest.TestCase):
    def test_impacto_sensivel_depois_da_peca_trava_todas_as_variantes(self):
        variantes = [
            "apagar dados", "APAGAR DADOS", "apagar-dados", "apagando registros",
            "excluir dados", "enviar mensagem", "ENVIAR MENSAGEM",
            "enviar mensagens", "mandando mensagem", "fechar negocio",
            "fechar negócio hoje", "fechando negócios", "gasto alto",
            "gastos altos", "custos", "custos altos", "preços", "promessas",
            "escopos", "clientes", "pagamento atrasado", "publicar post",
            "dados apagados", "mensagem enviada", "negocio fechado",
            "apagarDados", "enviarMensagem", "fecharNegocio", "gastoAlto",
        ]
        for impacto in variantes:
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

    def test_impacto_nao_sensivel_promove_com_aprovacao_expressa(self):
        for impacto in ["operacao", "qualidade", "tracking", "erro interno",
                        "pagina quebrada", "relatorio interno",
                        "organizacao da fila"]:
            auto = fabrica.Autocriacao()
            peca = peca_criada(auto)
            auto.registrar_problema("tracking", "evento some", impacto=impacto)
            self.assertTrue(auto.fila[0]["aprovacao_necessaria"], impacto)
            saida = auto.promover(peca["id"], teste_ok=True, auditor=MARIA_REG,
                                  criador=JOAO_REG, depois={"erros": 0},
                                  aprovacao=APROVACAO)
            self.assertTrue(saida["promovida"], impacto)

    def test_trava_gravada_e_relida_de_arquivo(self):
        with tempfile.TemporaryDirectory() as tmp:
            fila = Path(tmp) / "fila.json"
            auto = fabrica.Autocriacao(caminho_fila=fila)
            peca = peca_criada(auto)
            auto.registrar_problema("tracking", "evento some", impacto="custos")
            relida = json.loads(fila.read_text(encoding="utf-8"))
            self.assertTrue(relida[0]["aprovacao_necessaria"])
            self.assertEqual(relida[0]["impacto"], "custos")
            auto2 = fabrica.Autocriacao(caminho_fila=fila)
            sem = auto2.promover(peca["id"], teste_ok=True, auditor=MARIA_REG,
                                 criador=JOAO_REG, depois={"erros": 0})
            self.assertFalse(sem["promovida"])

    def test_peca_antiga_com_flag_errada_e_impacto_sensivel_nao_promove(self):
        with tempfile.TemporaryDirectory() as tmp:
            fila = Path(tmp) / "fila.json"
            fila.write_text(json.dumps([{
                "id": "peca-antiga", "assinatura": "tracking",
                "impacto": "apagar_dados", "aprovacao_necessaria": False,
                "status": "rascunho_sandbox", "antes": {"ocorrencias": 3}}]),
                encoding="utf-8")
            auto = fabrica.Autocriacao(caminho_fila=fila)
            sem = auto.promover("peca-antiga", teste_ok=True, auditor=MARIA_REG,
                                criador=JOAO_REG, depois={"erros": 0})
            self.assertFalse(sem["promovida"])
            com = auto.promover("peca-antiga", teste_ok=True, auditor=MARIA_REG,
                                criador=JOAO_REG, depois={"erros": 0},
                                aprovacao=APROVACAO)
            self.assertTrue(com["promovida"])

    def test_auditor_com_acento_e_mesma_pessoa_do_criador(self):
        auto = fabrica.Autocriacao()
        peca = peca_criada(auto)
        for auditor, criador in [("João", "Joao"), ("JOÃO", "joao"),
                                 ("João Silva", "joao  silva"),
                                 ("João-Silva", "Joao Silva")]:
            saida = auto.promover(peca["id"], teste_ok=True, auditor=auditor,
                                  criador=criador, depois={"erros": 0})
            self.assertFalse(saida["promovida"], f"{auditor} contra {criador}")

    def test_script_gerado_reprova_auditor_com_acento(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil", "funil")
            spec = importlib.util.spec_from_file_location(
                "autocriacao_gerada", destino / "scripts/autocriacao.py")
            auto = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(auto)
            for auditor, criador in [("João", "Joao"), ("JOÃO", "joao"),
                                     ("João Silva", "joao  silva"),
                                     ("João-Silva", "Joao Silva")]:
                self.assertFalse(auto.pode_promover(True, auditor, criador),
                                 f"{auditor} contra {criador}")
            # Flag omitida trava desde a volta da excecao estreita.
            self.assertFalse(auto.pode_promover(True, JOAO_REG, MARIA_REG))
            self.assertTrue(auto.pode_promover(True, JOAO_REG, MARIA_REG,
                                               sensivel=False, aprovacao=APROVACAO))
            self.assertFalse(auto.pode_promover(True, JOAO_REG, MARIA_REG,
                                                sensivel=True, aprovacao=False))
            self.assertTrue(auto.pode_promover(True, JOAO_REG, MARIA_REG,
                                               sensivel=True, aprovacao=APROVACAO))


class WakeFuroVizinhoTest(unittest.TestCase):
    INVALIDOS = [
        {"id": True, "tipo": "dinheiro"},
        {"id": "", "tipo": "dinheiro"},
        {"id": ["x"], "tipo": "dinheiro"},
        {"id": "x", "tipo": 123},
        {"id": "x", "tipo": "dinheiro", "prioridade": "alta"},
        {"id": "x", "tipo": "dinheiro", "valor": float("nan")},
        "nao-objeto",
        None,
    ]

    def test_invalido_fora_da_janela_nao_grava_e_valido_atras_acorda(self):
        for invalido in self.INVALIDOS:
            with tempfile.TemporaryDirectory() as tmp:
                estado = Path(tmp) / "wake.json"
                wake = fabrica.Wake(janela=(8, 21), caminho_estado=estado)
                saida = wake.processar(
                    [invalido, {"id": "ok", "tipo": "dinheiro"}], hora=23)
                self.assertTrue(saida["silencio"], repr(invalido))
                self.assertEqual(saida["descartados_invalidos"], 1, repr(invalido))
                relido = json.loads(estado.read_text(encoding="utf-8"))
                self.assertEqual([e["id"] for e in relido["pendentes"]], ["ok"],
                                 repr(invalido))
                wake2 = fabrica.Wake(janela=(8, 21), caminho_estado=estado)
                saida = wake2.processar([], hora=9)
                self.assertTrue(saida["acorda_agente"], repr(invalido))
                self.assertEqual([e["id"] for e in saida["lote"]], ["ok"],
                                 repr(invalido))

    def test_invalido_fora_da_janela_nao_ocupa_o_teto(self):
        wake = fabrica.Wake(limite_eventos=1, janela=(8, 21))
        saida = wake.processar([{"id": True, "tipo": "dinheiro"},
                                {"id": "ok", "tipo": "dinheiro"}], hora=23)
        self.assertEqual(saida["descartados_invalidos"], 1)
        self.assertEqual(saida["descartados_por_limite"], 0)
        self.assertEqual([e["id"] for e in wake.pendentes], ["ok"])
        self.assertTrue(wake.processar([], hora=9)["acorda_agente"])

    def test_estado_envenenado_antigo_e_limpo_e_valido_acorda(self):
        with tempfile.TemporaryDirectory() as tmp:
            estado = Path(tmp) / "wake.json"
            estado.write_text(json.dumps({
                "vistos": [True, "ja-visto"],
                "pendentes": [{"id": True, "tipo": "dinheiro"},
                              {"id": "ok", "tipo": "dinheiro"}],
                "custo_total": 0, "wakes": 0}), encoding="utf-8")
            wake = fabrica.Wake(janela=(8, 21), caminho_estado=estado)
            self.assertEqual([e["id"] for e in wake.pendentes], ["ok"])
            relido = json.loads(estado.read_text(encoding="utf-8"))
            self.assertEqual([e["id"] for e in relido["pendentes"]], ["ok"])
            self.assertEqual(relido["vistos"], ["ja-visto"])
            saida = wake.processar([], hora=9)
            self.assertTrue(saida["acorda_agente"])
            self.assertEqual(saida["descartados_invalidos"], 2)
            self.assertFalse(wake.processar([], hora=10)["acorda_agente"])

    def test_pendente_invalido_em_memoria_nao_trava_a_fila(self):
        wake = fabrica.Wake(janela=(8, 21))
        wake.pendentes = [{"id": True, "tipo": "dinheiro"},
                          {"id": "ok", "tipo": "risco"}]
        saida = wake.processar([], hora=9)
        self.assertTrue(saida["acorda_agente"])
        self.assertEqual(saida["descartados_invalidos"], 1)
        self.assertEqual(wake.pendentes, [])
        self.assertFalse(wake.processar([], hora=10)["acorda_agente"])

    def test_invalido_novo_dentro_da_janela_levanta_e_fila_segue_limpa(self):
        with tempfile.TemporaryDirectory() as tmp:
            estado = Path(tmp) / "wake.json"
            wake = fabrica.Wake(janela=(8, 21), caminho_estado=estado)
            wake.processar([{"id": "ok", "tipo": "dinheiro"}], hora=23)
            with self.assertRaises(ValueError):
                wake.processar([{"id": True, "tipo": "dinheiro"}], hora=9)
            relido = json.loads(estado.read_text(encoding="utf-8"))
            self.assertEqual([e["id"] for e in relido["pendentes"]], ["ok"])
            saida = wake.processar([], hora=10)
            self.assertTrue(saida["acorda_agente"])
            self.assertEqual([e["id"] for e in saida["lote"]], ["ok"])

    def test_fora_da_janela_so_invalido_nao_trava_depois(self):
        wake = fabrica.Wake(janela=(8, 21))
        saida = wake.processar([{"id": True, "tipo": "dinheiro"}], hora=23)
        self.assertTrue(saida["silencio"])
        self.assertEqual(wake.pendentes, [])
        self.assertFalse(wake.processar([], hora=9)["acorda_agente"])
        saida = wake.processar([{"id": "ok", "tipo": "prazo"}], hora=9)
        self.assertTrue(saida["acorda_agente"])


class ContornoFraseNaturalTest(unittest.TestCase):
    def test_frase_natural_sensivel_rota_certa_risco_alto_e_aprovacao(self):
        casos = {
            "fechar negocio hoje": ("fechar_negocio", "aprovacao especifica"),
            "Fechar Negócio Hoje": ("fechar_negocio", "aprovacao especifica"),
            "fechando negócios amanhã": ("fechar_negocio", "aprovacao especifica"),
            "preciso fechar o contrato hoje": ("fechar_negocio", "aprovacao especifica"),
            "canal bloqueado agora": ("canal_bloqueado", "outro canal"),
            "o canal foi bloqueado": ("canal_bloqueado", "outro canal"),
            "CANAL-BLOQUEADO de novo": ("canal_bloqueado", "outro canal"),
            "bloqueio do canal hoje": ("canal_bloqueado", "outro canal"),
            "enviar mensagem para o cliente agora": ("enviar_mensagem", "texto exato"),
            "mandando mensagens hoje": ("enviar_mensagem", "texto exato"),
            "mensagem externa agora": ("enviar_mensagem", "texto exato"),
            "apagar dados antigos": ("apagar", "aprovacao especifica"),
            "apagando registros agora": ("apagar", "aprovacao especifica"),
            "excluir arquivos hoje": ("apagar", "aprovacao especifica"),
            "gasto alto no mes": ("gastar_dinheiro", "aprovacao especifica"),
            "custos subindo agora": ("gastar_dinheiro", "aprovacao especifica"),
            "gastar dinheiro com anuncio hoje": ("gastar_dinheiro", "aprovacao especifica"),
            "dados apagados ontem": ("apagar", "aprovacao especifica"),
            "negocio fechado hoje": ("fechar_negocio", "aprovacao especifica"),
            "canais bloqueados": ("canal_bloqueado", "outro canal"),
        }
        for erro, (rota, trecho) in casos.items():
            plano = fabrica.plano_contorno(erro)
            self.assertEqual(plano["rota"], rota, erro)
            self.assertIn(trecho, plano["caminho_alternativo"], erro)
            self.assertEqual(plano["risco"], "alto", erro)
            self.assertTrue(plano["aprovacao_necessaria"], erro)

    def test_frase_natural_nao_sensivel_rota_certa_sem_aprovacao(self):
        casos = {
            "perfil travado de novo": ("perfil_travado", "reclassificar"),
            "conta sem acesso ao painel": ("conta_sem_acesso", "fixture"),
            "acesso negado na conta": ("conta_sem_acesso", "fixture"),
            "tracking quebrado no site": ("tracking_quebrado", "medicao"),
            "fonte divergente no cadastro": ("fonte_divergente", "parar no item"),
            "divergencia de fonte": ("fonte_divergente", "parar no item"),
        }
        for erro, (rota, trecho) in casos.items():
            plano = fabrica.plano_contorno(erro)
            self.assertEqual(plano["rota"], rota, erro)
            self.assertIn(trecho, plano["caminho_alternativo"], erro)
            self.assertEqual(plano["risco"], "medio", erro)
            self.assertFalse(plano["aprovacao_necessaria"], erro)

    def test_desconhecido_generico_alto_com_aprovacao_falha_fechada(self):
        # Contrato substituido em 18/12/2026: desconhecido sobe risco e pede aprovacao.
        # Fila lenta virou rota medio provada na excecao estreita.
        for erro in ["erro estranho hoje", "fila estranha agora"]:
            plano = fabrica.plano_contorno(erro)
            self.assertEqual(plano["rota"], "generica", erro)
            self.assertIn("isolar item", plano["caminho_alternativo"], erro)
            self.assertEqual(plano["risco"], "alto", erro)
            self.assertTrue(plano["aprovacao_necessaria"], erro)


class FontesFuroVizinhoTest(unittest.TestCase):
    def _conferir(self, fonte_a, fonte_b):
        return fabrica.conferir_identidade([
            {"nome": "Empresa A", "identificador": "1", "fonte": fonte_a},
            {"nome": "Empresa A", "identificador": "1", "fonte": fonte_b}])

    def test_mesma_fonte_com_www_subdominio_hifen_caixa_acento_e_plural(self):
        pares = [
            ("www.google.com", "google.com"),
            ("https://www.google.com/busca", "google.com"),
            ("maps.google.com", "google.com"),
            ("www.google.com", "Google"),
            ("GOOGLE.COM.BR", "google.com"),
            ("blog.empresa.com.br", "empresa.com.br"),
            ("empresa.com.br", "www.empresa.com.br"),
            ("redigido@example.com", "empresa.com"),
            ("google.com:443", "google.com"),
            ("google.com.", "www.google.com"),
            ("site-oficial", "site oficial"),
            ("SITE_OFICIAL", "site oficial"),
            ("sites oficiais", "site oficial"),
            ("síte-oficial", "site oficial"),
            ("Google Maps", "maps.google.com"),
            ("site oficial", "site"),
        ]
        for fonte_a, fonte_b in pares:
            resultado = self._conferir(fonte_a, fonte_b)
            self.assertFalse(resultado["aprovado"], f"{fonte_a} contra {fonte_b}")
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
        ]
        for fonte_a, fonte_b in pares:
            resultado = self._conferir(fonte_a, fonte_b)
            self.assertTrue(resultado["aprovado"], f"{fonte_a} contra {fonte_b}")
            self.assertEqual(len(resultado["fontes_distintas"]), 2,
                             f"{fonte_a} contra {fonte_b}")


if __name__ == "__main__":
    unittest.main()
