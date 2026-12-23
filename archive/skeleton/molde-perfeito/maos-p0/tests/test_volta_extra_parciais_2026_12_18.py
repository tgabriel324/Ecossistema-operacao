"""Volta extra 18/12/2026: os 8 parciais do esqueleto mae e regressao vizinha.

Cada teste reproduz o furo citado pela auditoria final anterior:
tipo errado em nome ou funcao, limite de eventos do wake sem teto duro,
impacto sensivel mudando depois da peca criada, schema de adaptador sem
tipo, variante de contorno com hifen, fonte repetida com caixa diferente,
bastao minimo invalido e migracao com manifesto parcial incompleto.
"""
import importlib.util
import json
import subprocess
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

RAIZ = Path(__file__).resolve().parents[2]


def qa_aprova(manifesto):
    qa = subprocess.run([sys.executable, str(RAIZ / "qa_gate_molde.py"),
                         "--manifesto", str(manifesto)],
                        capture_output=True, text=True)
    return qa.returncode == 0, qa.stdout + qa.stderr


class GeradorTipoTest(unittest.TestCase):
    def test_nome_e_funcao_com_tipo_errado_reprovam(self):
        with tempfile.TemporaryDirectory() as tmp:
            for nome in [123, None, True, ["Agente"], {"nome": "x"}, "", "   "]:
                with self.assertRaises(ValueError, msg=f"nome={nome!r}"):
                    fabrica.gerar_agente(Path(tmp) / "a", nome, "funil")
            for funcao in [123, ["vender"], {"f": 1}, True, "", "   "]:
                with self.assertRaises(ValueError, msg=f"funcao={funcao!r}"):
                    fabrica.gerar_agente(Path(tmp) / "a", "Agente", "funil", funcao=funcao)
            for tipo in [["funil"], 123, None, "desconhecido"]:
                with self.assertRaises(ValueError, msg=f"tipo={tipo!r}"):
                    fabrica.gerar_agente(Path(tmp) / "a", "Agente", tipo)
            with self.assertRaises(ValueError):
                fabrica.gerar_agente(123, "Agente", "funil")
            self.assertFalse((Path(tmp) / "a").exists())

    def test_manifesto_base_valida_tipos(self):
        for kwargs in [{"nome": 123}, {"nome": "A", "tipo": ["funil"]},
                       {"nome": "A", "funcao": 123}, {"nome": "A", "dono": None},
                       {"nome": "A", "dono": ["Kael"]}]:
            with self.assertRaises(ValueError, msg=str(kwargs)):
                fabrica.manifesto_base(**kwargs)

    def test_agente_bom_gera_e_scripts_gerados_tem_teto_e_trava(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil", "funil",
                                 funcao="Montar funil com prova")
            aprovado, saida = qa_aprova(destino / "manifesto.json")
            self.assertTrue(aprovado, saida)
            spec = importlib.util.spec_from_file_location(
                "vigia_gerado", destino / "scripts/vigia_wake.py")
            vigia = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(vigia)
            eventos = [{"id": str(i), "tipo": "dinheiro"} for i in range(5)]
            resultado = vigia.processar_eventos(eventos, limite_lote=50, limite_eventos=2)
            self.assertEqual(len(resultado["lote"]), 2)
            self.assertEqual(resultado["descartados_por_limite"], 3)
            with self.assertRaises(ValueError):
                vigia.processar_eventos(eventos, limite_lote="2")
            spec = importlib.util.spec_from_file_location(
                "autocriacao_gerada", destino / "scripts/autocriacao.py")
            auto = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(auto)
            self.assertFalse(auto.pode_promover(True, None, "criador"))
            self.assertFalse(auto.pode_promover(True, MARIA_REG, JOAO_REG,
                                                sensivel=True, aprovacao="sim"))
            self.assertTrue(auto.pode_promover(True, MARIA_REG, JOAO_REG,
                                               sensivel=True, aprovacao=APROVACAO))


class WakeTetoDuroTest(unittest.TestCase):
    def test_limite_eventos_e_teto_duro_de_lote_e_pendentes(self):
        wake = fabrica.Wake(limite_lote=50, limite_eventos=2)
        saida = wake.processar([{"id": str(i), "tipo": "dinheiro"} for i in range(5)])
        self.assertEqual(len(saida["lote"]), 2)
        self.assertEqual(saida["descartados_por_limite"], 3)
        self.assertEqual(len(wake.pendentes), 0)
        # Descartado por limite nao marca visto: reenvio pode entrar depois.
        saida = wake.processar([{"id": "4", "tipo": "dinheiro"}])
        self.assertTrue(saida["acorda_agente"])

    def test_lote_mais_pendentes_nunca_passam_do_teto(self):
        wake = fabrica.Wake(limite_lote=1, limite_eventos=3)
        saida = wake.processar([{"id": str(i), "tipo": "risco"} for i in range(10)])
        self.assertEqual(len(saida["lote"]) + len(wake.pendentes), 3)
        self.assertEqual(saida["descartados_por_limite"], 7)
        self.assertEqual(saida["excedentes_para_proximo_lote"], 2)

    def test_tipos_invalidos_reprovam_limpo(self):
        for kwargs in [{"limite_lote": "2"}, {"limite_lote": True}, {"limite_lote": 1.5},
                       {"limite_eventos": 0}, {"limite_eventos": None},
                       {"custo_por_wake": float("nan")}, {"custo_por_wake": float("inf")},
                       {"custo_por_wake": True}, {"janela": "comercial"},
                       {"janela": [8]}, {"janela": [8, 8]}, {"janela": [8, 25]}]:
            with self.assertRaises(ValueError, msg=str(kwargs)):
                fabrica.Wake(**kwargs)
        wake = fabrica.Wake()
        for evento in [{"id": True, "tipo": "dinheiro"}, {"id": "1", "tipo": ["dinheiro"]},
                       {"id": "1", "tipo": "dinheiro", "prioridade": True},
                       {"id": "1", "tipo": "dinheiro", "prioridade": float("nan")}]:
            with self.assertRaises(ValueError, msg=str(evento)):
                wake.processar([evento])

    def test_fora_da_janela_guarda_com_teto_e_acorda_depois(self):
        with tempfile.TemporaryDirectory() as tmp:
            estado = Path(tmp) / "wake.json"
            wake = fabrica.Wake(limite_lote=2, limite_eventos=3, janela=(8, 21),
                                caminho_estado=estado)
            saida = wake.processar([{"id": str(i), "tipo": "dinheiro"} for i in range(6)],
                                   hora=23)
            self.assertTrue(saida["silencio"])
            self.assertEqual(saida["descartados_por_limite"], 3)
            relido = json.loads(estado.read_text(encoding="utf-8"))
            self.assertEqual(len(relido["pendentes"]), 3)
            wake2 = fabrica.Wake(limite_lote=2, limite_eventos=3, janela=(8, 21),
                                 caminho_estado=estado)
            saida = wake2.processar([], hora=9)
            self.assertTrue(saida["acorda_agente"])
            self.assertEqual(len(saida["lote"]), 2)


class AutocriacaoImpactoTest(unittest.TestCase):
    def _peca(self, auto, impacto="operacao"):
        peca = None
        for _ in range(3):
            peca = auto.registrar_problema("tracking", "evento some",
                                           impacto=impacto)["peca_criada"]
        return peca

    def test_impacto_sensivel_depois_da_peca_liga_a_trava(self):
        auto = fabrica.Autocriacao()
        peca = self._peca(auto)
        self.assertTrue(peca["aprovacao_necessaria"])
        auto.registrar_problema("tracking", "evento some", impacto="dinheiro")
        self.assertTrue(auto.fila[0]["aprovacao_necessaria"])
        self.assertEqual(auto.fila[0]["impacto"], "dinheiro")
        sem = auto.promover(peca["id"], teste_ok=True, auditor=MARIA_REG,
                            criador=JOAO_REG, depois={"erros": 0})
        self.assertFalse(sem["promovida"])
        com = auto.promover(peca["id"], teste_ok=True, auditor=MARIA_REG,
                            criador=JOAO_REG, depois={"erros": 0}, aprovacao=APROVACAO)
        self.assertTrue(com["promovida"])

    def test_impacto_sensivel_nao_rebaixa_e_aceita_acento_e_frase(self):
        for impacto in ["preço", "impacto em dinheiro", "promessa ao cliente",
                        "ESCOPO", "custo-alto"]:
            auto = fabrica.Autocriacao()
            peca = self._peca(auto, impacto=impacto)
            self.assertTrue(peca["aprovacao_necessaria"], impacto)
            auto.registrar_problema("tracking", "evento some", impacto="operacao")
            self.assertTrue(auto.fila[0]["aprovacao_necessaria"], impacto)

    def test_trava_liga_em_peca_relida_de_arquivo(self):
        with tempfile.TemporaryDirectory() as tmp:
            fila = Path(tmp) / "fila.json"
            auto = fabrica.Autocriacao(caminho_fila=fila)
            peca = self._peca(auto)
            auto2 = fabrica.Autocriacao(caminho_fila=fila)
            auto2.registrar_problema("tracking", "evento some", impacto="dinheiro")
            relida = json.loads(fila.read_text(encoding="utf-8"))
            self.assertTrue(relida[0]["aprovacao_necessaria"])
            sem = auto2.promover(peca["id"], teste_ok=True, auditor=MARIA_REG,
                                 criador=JOAO_REG, depois={"erros": 0})
            self.assertFalse(sem["promovida"])

    def test_promovida_com_aprovacao_reabre_quando_vira_sensivel(self):
        auto = fabrica.Autocriacao()
        peca = self._peca(auto)
        self.assertTrue(auto.promover(peca["id"], teste_ok=True, auditor=MARIA_REG,
                                      criador=JOAO_REG, depois={"erros": 0},
                                      aprovacao=APROVACAO)["promovida"])
        resultado = auto.registrar_problema("tracking", "evento some", impacto="dinheiro")
        nova = resultado["peca_criada"]
        self.assertIsNotNone(nova)
        self.assertTrue(nova["aprovacao_necessaria"])
        self.assertTrue(nova["reaberta_por_impacto_sensivel"])

    def test_tipos_invalidos_nao_promovem(self):
        auto = fabrica.Autocriacao()
        peca = self._peca(auto)
        for kwargs in [{"auditor": None, "criador": "criador"},
                       {"auditor": "auditor", "criador": 123},
                       {"auditor": "Auditor", "criador": "auditor "}]:
            saida = auto.promover(peca["id"], teste_ok=True, depois={"erros": 0}, **kwargs)
            self.assertFalse(saida["promovida"], str(kwargs))
        self.assertFalse(auto.promover(peca["id"], teste_ok=True, auditor=MARIA_REG,
                                       criador=JOAO_REG,
                                       depois={"erros": True})["promovida"])
        with self.assertRaises(ValueError):
            auto.registrar_problema(["x"], "erro")
        with self.assertRaises(ValueError):
            fabrica.Autocriacao(limite_repeticao="3")


class AdaptadorTipoTest(unittest.TestCase):
    def test_schema_confere_tipo_na_leitura(self):
        ruins = [
            {"campanha": 123, "gasto": 10, "conversoes": 1},
            {"campanha": "", "gasto": 10, "conversoes": 1},
            {"campanha": "c", "gasto": "muito", "conversoes": 1},
            {"campanha": "c", "gasto": -5, "conversoes": 1},
            {"campanha": "c", "gasto": float("nan"), "conversoes": 1},
            {"campanha": "c", "gasto": True, "conversoes": 1},
            {"campanha": "c", "gasto": 10, "conversoes": None},
            {"campanha": "c", "gasto": 10},
        ]
        for registro in ruins:
            with self.assertRaises(ValueError, msg=str(registro)):
                fabrica.AdaptadorFixture("google_ads", [registro])

    def test_schema_confere_tipo_na_escrita_e_nos_outros_adaptadores(self):
        adaptador = fabrica.AdaptadorFixture("google_ads")
        with self.assertRaises(ValueError):
            adaptador.escrever_simulado({"campanha": "c", "gasto": "0", "conversoes": 0})
        with self.assertRaises(ValueError):
            fabrica.AdaptadorFixture("crm", [{"cliente": "A", "etapa": 3,
                                              "proximo_passo": "ligar"}])
        with self.assertRaises(ValueError):
            fabrica.AdaptadorFixture("pagamento", [{"valor": "10", "status": "ok",
                                                    "referencia": "r1"}])
        with self.assertRaises(ValueError):
            fabrica.AdaptadorFixture("planilha", [{"id": ["1"], "status": "ok",
                                                   "fonte": "fixture"}])
        with self.assertRaises(ValueError):
            fabrica.AdaptadorFixture(["google_ads"])
        with self.assertRaises(ValueError):
            fabrica.AdaptadorFixture("google_ads", registros="nao-lista")

    def test_fixture_boa_le_escreve_e_catalogo_expoe_tipos(self):
        adaptador = fabrica.AdaptadorFixture(
            "google_ads", [{"campanha": "teste", "gasto": 10.5, "conversoes": 2}])
        leitura = adaptador.ler()
        self.assertFalse(leitura["conta_real_ligada"])
        self.assertEqual(leitura["schema_tipos"]["gasto"], "numero")
        escrita = adaptador.escrever_simulado({"campanha": "rascunho", "gasto": 0,
                                               "conversoes": 0})
        self.assertFalse(escrita["efeito_externo"])
        catalogo = fabrica.catalogo_adaptadores("trafego")
        google = next(a for a in catalogo["adaptadores"] if a["nome"] == "google_ads")
        self.assertEqual(google["schema_tipos"]["campanha"], "texto")


class ContornoHifenTest(unittest.TestCase):
    def test_variantes_com_hifen_espaco_caixa_e_acento(self):
        casos = {
            "canal-bloqueado": "outro canal",
            "Canal Bloqueado": "outro canal",
            "gastar-dinheiro": "aprovacao especifica",
            "enviar-mensagem": "texto exato",
            "mensagem-externa": "texto exato",
            "fechar-negócio": "aprovacao especifica",
            "apagar-dados": "aprovacao especifica",
        }
        for erro, trecho in casos.items():
            plano = fabrica.plano_contorno(erro)
            self.assertIn(trecho, plano["caminho_alternativo"], erro)
            self.assertEqual(plano["risco"], "alto", erro)
            self.assertTrue(plano["aprovacao_necessaria"], erro)

    def test_sensivel_por_token_e_desconhecido_alto_falha_fechada(self):
        for erro in ["preço alto", "promessa ao cliente", "escopo novo"]:
            plano = fabrica.plano_contorno(erro)
            self.assertTrue(plano["aprovacao_necessaria"], erro)
            self.assertEqual(plano["risco"], "alto", erro)
        # Contrato substituido em 18/12/2026: desconhecido sobe risco e pede aprovacao.
        plano = fabrica.plano_contorno("erro-estranho")
        self.assertEqual(plano["risco"], "alto")
        self.assertTrue(plano["aprovacao_necessaria"])
        for erro in [123, None, "", ["canal"]]:
            with self.assertRaises(ValueError, msg=repr(erro)):
                fabrica.plano_contorno(erro)
        with self.assertRaises(ValueError):
            fabrica.plano_contorno("canal-bloqueado", contexto=["x"])


class FontesIdentidadeTest(unittest.TestCase):
    def test_fonte_repetida_com_caixa_diferente_para_o_item(self):
        for fontes in [("Google", "google"), (" Site Oficial ", "site oficial"),
                       ("GOOGLE", "Google"), ("https://google.com/", "google.com")]:
            resultado = fabrica.conferir_identidade([
                {"nome": "Empresa A", "identificador": "1", "fonte": fontes[0]},
                {"nome": "Empresa A", "identificador": "1", "fonte": fontes[1]}])
            self.assertFalse(resultado["aprovado"], str(fontes))
            self.assertIn("fonte", resultado["divergencias"])

    def test_fontes_distintas_de_verdade_seguem_e_divergencia_para(self):
        resultado = fabrica.conferir_identidade([
            {"nome": "Empresa A", "identificador": "1", "fonte": "Google"},
            {"nome": "empresa a", "identificador": "1", "fonte": "registro na receita federal"}])
        self.assertTrue(resultado["aprovado"])
        self.assertEqual(len(resultado["fontes_distintas"]), 2)
        resultado = fabrica.conferir_identidade([
            {"nome": "Empresa A", "identificador": "1", "fonte": "Google"},
            {"nome": "Empresa B", "identificador": "1", "fonte": "site"}])
        self.assertFalse(resultado["aprovado"])
        self.assertFalse(fabrica.conferir_identidade(
            [{"nome": "A", "identificador": "1", "fonte": "a"},
             {"nome": "A", "identificador": "1", "fonte": "b"}], campos=())["aprovado"])


class PlantaoBastaoTest(unittest.TestCase):
    def test_bastao_minimo_invalido_reprova_na_criacao(self):
        for bastao in [None, 123, 1.5, ["fila"], {"fila": 1}, True, "", "   "]:
            with self.assertRaises(ValueError, msg=repr(bastao)):
                fabrica.Plantao(MARIA_REG, JOAO_REG, "08h as 21h", bastao)

    def test_dono_substituto_e_horario_invalidos(self):
        with self.assertRaises(ValueError):
            fabrica.Plantao("Káel", "kael", "08h as 21h", "fila e risco")
        with self.assertRaises(ValueError):
            fabrica.Plantao(123, "substituto", "08h as 21h", "fila e risco")
        with self.assertRaises(ValueError):
            fabrica.Plantao(MARIA_REG, JOAO_REG, 821, "fila e risco")
        with self.assertRaises(ValueError):
            fabrica.Plantao(MARIA_REG, JOAO_REG, "das 8 as 21", "fila e risco")

    def test_plantao_bom_aciona_com_prova_gravada_e_relida(self):
        with tempfile.TemporaryDirectory() as tmp:
            registro = Path(tmp) / "plantao.jsonl"
            plantao = fabrica.Plantao(MARIA_REG, JOAO_REG, "08h as 21h",
                                      "fila, quente e risco")
            saida = plantao.acionar("gasto fora do teto", caminho_registro=registro)
            self.assertEqual(saida["prova_relida"]["bastao_minimo"], "fila, quente e risco")
            self.assertEqual(saida["responsavel"], "Maria Souza")
            with self.assertRaises(ValueError):
                plantao.acionar(123)
            with self.assertRaises(ValueError):
                plantao.acionar("alerta", gravidade=None)


class MigracaoParcialTest(unittest.TestCase):
    def _origem_parcial(self, tmp, manifesto):
        origem = Path(tmp) / "agente-parcial"
        (origem / "cerebro").mkdir(parents=True)
        (origem / "cerebro/CEREBRO.md").write_text("cerebro especifico do dominio",
                                                   encoding="utf-8")
        (origem / "manifesto.json").write_text(json.dumps(manifesto), encoding="utf-8")
        return origem

    def test_manifesto_parcial_completa_fundo_e_aprova_no_qa(self):
        with tempfile.TemporaryDirectory() as tmp:
            origem = self._origem_parcial(tmp, {
                "identidade": {"nome": "Parcial"}, "tipo_agente": "cliente"})
            copia = Path(tmp) / "copia"
            resultado = fabrica.aplicar_migracao_em_copia(origem, copia)
            self.assertTrue(resultado["cerebro_preservado"])
            self.assertEqual(resultado["manifesto_relido"]["nome"], "Parcial")
            aprovado, saida = qa_aprova(copia / "manifesto.json")
            self.assertTrue(aprovado, saida)
            manifesto = json.loads((copia / "manifesto.json").read_text(encoding="utf-8"))
            self.assertEqual(manifesto["identidade"]["nome"], "Parcial")
            self.assertTrue(manifesto["identidade"]["funcao_unica"])
            self.assertTrue(fabrica.rollback_migracao(copia, resultado["backup"])["restaurado"])
            restaurado = json.loads((copia / "manifesto.json").read_text(encoding="utf-8"))
            self.assertEqual(restaurado, {"identidade": {"nome": "Parcial"},
                                          "tipo_agente": "cliente"})

    def test_secao_com_tipo_errado_e_campo_curto_completam(self):
        with tempfile.TemporaryDirectory() as tmp:
            origem = self._origem_parcial(tmp, {
                "identidade": "texto solto", "tipo_agente": ["cliente"],
                "fabrica": {"gerador": "curto"}, "metricas": ["venda"],
                "regras": [], "cerebro": {"cortex": "cerebro proprio preservado"}})
            copia = Path(tmp) / "copia"
            fabrica.aplicar_migracao_em_copia(origem, copia)
            aprovado, saida = qa_aprova(copia / "manifesto.json")
            self.assertTrue(aprovado, saida)
            manifesto = json.loads((copia / "manifesto.json").read_text(encoding="utf-8"))
            self.assertEqual(manifesto["cerebro"]["cortex"], "cerebro proprio preservado")
            self.assertIn("custo por sucesso", " ".join(manifesto["metricas"]))

    def test_erro_nao_cria_copia_orfa(self):
        with tempfile.TemporaryDirectory() as tmp:
            origem = self._origem_parcial(tmp, ["nao", "dict"])
            copia = Path(tmp) / "copia"
            with self.assertRaises(ValueError):
                fabrica.aplicar_migracao_em_copia(origem, copia)
            self.assertFalse(copia.exists())
            self.assertFalse((Path(tmp) / "copia-backup-pre-migracao").exists())
            with self.assertRaises(ValueError):
                fabrica.aplicar_migracao_em_copia(origem, origem / "dentro")
            with self.assertRaises(ValueError):
                fabrica.aplicar_migracao_em_copia(origem, Path(tmp) / "c2",
                                                  versao_nova="2026-01-01.1")
            with self.assertRaises(ValueError):
                fabrica.aplicar_migracao_em_copia(origem, Path(tmp) / "c3",
                                                  versao_nova=123)
            with self.assertRaises(ValueError):
                fabrica.aplicar_migracao_em_copia(Path(tmp) / "sumiu", Path(tmp) / "c4")


class SimQueNaoReabreTest(unittest.TestCase):
    def test_piloto_e_qualidade_continuam(self):
        piloto = fabrica.avaliar_piloto({"abordados": 1000, "respostas": 20, "vendas": 3,
                                         "erros": 1, "custo_wake": 6, "qualidade": 9})
        self.assertEqual(piloto["decisao"], "escalar")
        qualidade = fabrica.gate_qualidade({"utilidade": 9, "clareza": 9, "confianca": 9,
                                            "desejo": 6, "prova": "print"})
        self.assertFalse(qualidade["aprovado"])


if __name__ == "__main__":
    unittest.main()
