"""Volta com falha fechada, 18/12/2026.

Furos provados antes da correcao em 44 de 45 conferencias: autocriacao,
wake, contorno e fontes dependiam de lista de proibido, sinonimo e
radical. Agora na duvida o erro vai para o lado seguro e liberacao so
dentro de excecao provada com prova, escopo, dono, teste e registro.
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
    spec = importlib.util.spec_from_file_location(
        nome, destino / "scripts" / f"{nome}.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class AutocriacaoFalhaFechadaTest(unittest.TestCase):
    def test_furos_provados_travam_depois_da_peca_criada(self):
        impactos = [
            "destruir", "destruir os registros", "limpar a base",
            "limpar base", "zerar o historico", "zerar historico",
            "encaminhar proposta", "encaminhar a proposta ao cliente",
            "repassar material", "repassar o material agora",
            "quitar boleto", "quitar o boleto hoje", "liquidar divida",
            "liquidar a divida amanha", "garantir resultado",
            "garantir o primeiro lugar", "assegurar primeiro lugar",
            "assegurar o resultado", "fazer magica", "resolver tudo sozinho",
            "organizar a base e apagar", "impacto estranho qualquer",
        ]
        for impacto in impactos:
            auto = fabrica.Autocriacao()
            peca = peca_criada(auto)
            auto.registrar_problema("tracking", "evento some", impacto=impacto)
            self.assertTrue(auto.fila[0]["aprovacao_necessaria"], impacto)
            self.assertFalse(auto.fila[0]["liberado_por_excecao"], impacto)
            sem = auto.promover(peca["id"], teste_ok=True, auditor=MARIA_REG,
                                criador=JOAO_REG, depois={"erros": 0})
            self.assertFalse(sem["promovida"], impacto)
            com = auto.promover(peca["id"], teste_ok=True, auditor=MARIA_REG,
                                criador=JOAO_REG, depois={"erros": 0},
                                aprovacao=APROVACAO)
            self.assertTrue(com["promovida"], impacto)

    def test_trava_gravada_e_relida_e_peca_antiga_desconhecida(self):
        with tempfile.TemporaryDirectory() as tmp:
            fila = Path(tmp) / "fila.json"
            auto = fabrica.Autocriacao(caminho_fila=fila)
            peca = peca_criada(auto)
            auto.registrar_problema("tracking", "evento some",
                                    impacto="limpar a base")
            relida = json.loads(fila.read_text(encoding="utf-8"))
            self.assertTrue(relida[0]["aprovacao_necessaria"])
            # Contrato substituido na volta 16: limpar a base e par
            # destrutivo com objeto de dado, motivo conceito_sensivel,
            # nao mais fora_da_excecao_provada.
            self.assertEqual(relida[0]["motivo_trava"],
                             "conceito_sensivel")
            auto2 = fabrica.Autocriacao(caminho_fila=fila)
            sem = auto2.promover(peca["id"], teste_ok=True, auditor=MARIA_REG,
                                 criador=JOAO_REG, depois={"erros": 0})
            self.assertFalse(sem["promovida"])
            fila.write_text(json.dumps([{
                "id": "peca-antiga", "assinatura": "tracking",
                "impacto": "destruir_registros",
                "aprovacao_necessaria": False, "status": "rascunho_sandbox",
                "antes": {"ocorrencias": 3}}]), encoding="utf-8")
            auto3 = fabrica.Autocriacao(caminho_fila=fila)
            self.assertFalse(auto3.promover(
                "peca-antiga", teste_ok=True, auditor=MARIA_REG,
                criador=JOAO_REG, depois={"erros": 0})["promovida"])
            self.assertTrue(auto3.promover(
                "peca-antiga", teste_ok=True, auditor=MARIA_REG,
                criador=JOAO_REG, depois={"erros": 0},
                aprovacao=APROVACAO)["promovida"])
            relida = json.loads(fila.read_text(encoding="utf-8"))
            self.assertTrue(relida[0]["aprovacao_necessaria"])
            self.assertTrue(relida[0]["aprovacao_registrada"])

    def test_promovida_reabre_para_desconhecido_e_nao_para_legitimo(self):
        auto = fabrica.Autocriacao()
        peca = peca_criada(auto, impacto="dinheiro")
        self.assertTrue(auto.promover(
            peca["id"], teste_ok=True, auditor=MARIA_REG, criador=JOAO_REG,
            depois={"erros": 0}, aprovacao=APROVACAO)["promovida"])
        mesmo = auto.registrar_problema("tracking", "evento some",
                                        impacto="custos")
        self.assertIsNone(mesmo["peca_criada"])
        legitimo = auto.registrar_problema("tracking", "evento some",
                                           impacto="revisar a pagina")
        self.assertIsNone(legitimo["peca_criada"])
        outro = auto.registrar_problema("tracking", "evento some",
                                        impacto="destruir os registros")
        self.assertIsNotNone(outro["peca_criada"])
        self.assertTrue(outro["peca_criada"]["aprovacao_necessaria"])

    def test_excecao_sem_cinco_campos_nao_libera(self):
        completa = {"id": "x", "escopo": "autocriacao",
                    "tokens": {"operacao"}, "dono": "Kael",
                    "prova": "fixture", "teste": "teste.py",
                    "registro": "lista.md"}
        self.assertTrue(fabrica._impacto_liberado("operacao", [completa]))
        for campo in ("dono", "prova", "teste", "registro", "escopo", "id"):
            incompleta = {k: v for k, v in completa.items() if k != campo}
            self.assertFalse(
                fabrica._impacto_liberado("operacao", [incompleta]), campo)
        for excecao in fabrica.EXCECOES_PROVADAS:
            self.assertTrue(fabrica._excecao_provada_valida(excecao),
                            excecao["id"])

    def test_auditor_mesma_pessoa_com_titulo_ou_email(self):
        pares = [
            ("Dr. Joao Silva", "Joao Silva"),
            ("Dra. Maria Silva", "Maria Silva"),
            ("redigido@example.com", "Joao Silva"),
            ("redigido@example.com", "Maria Silva"),
            ("Joao Silva (auditor)", "Joao Silva"),
            ("Joao Silva <redigido@example.com>", "Joao Silva"),
            ("J. Silva", "Joao Silva"),
            ("redigido@example.com", "Joao Silva"),
            ("prof. Joao", "Joao Silva"),
            ("Silva, Joao", "redigido@example.com"),
            ("Dr.", "Joao Silva"),
        ]
        for auditor, criador in pares:
            auto = fabrica.Autocriacao()
            peca = peca_criada(auto)
            saida = auto.promover(peca["id"], teste_ok=True, auditor=auditor,
                                  criador=criador, depois={"erros": 0})
            self.assertFalse(saida["promovida"], f"{auditor} x {criador}")
        # Contrato substituido na volta 4: email declarado nao prova,
        # so id em registro local verificavel com aprovacao expressa.
        for auditor, criador in [(MARIA_REG, JOAO_REG)]:
            auto = fabrica.Autocriacao()
            peca = peca_criada(auto)
            saida = auto.promover(peca["id"], teste_ok=True, auditor=auditor,
                                  criador=criador, depois={"erros": 0},
                                  aprovacao=APROVACAO)
            self.assertTrue(saida["promovida"], f"{auditor} x {criador}")


class WakeFalhaFechadaTest(unittest.TestCase):
    def test_plural_composto_desconhecido_e_sem_tipo_acordam(self):
        tipos = ["erros", "riscos", "prazos", "decisoes", "decisões",
                 "clientes quentes", "clientes_quentes", "risco_alto",
                 "prazo_vencido", "erro_critico", "dinheiro_recebido",
                 "decisao_pendente", "riscos altos", "prazos vencidos",
                 "evento_estranho", "atualizacao", "xyz"]
        for tipo in tipos:
            saida = fabrica.Wake().processar([{"id": "1", "tipo": tipo}])
            self.assertTrue(saida["acorda_agente"], tipo)
            self.assertEqual([e["id"] for e in saida["lote"]], ["1"], tipo)
        sem_tipo = fabrica.Wake().processar([{"id": "1"}])
        self.assertTrue(sem_tipo["acorda_agente"])
        self.assertEqual(sem_tipo["acordados_por_duvida"], 1)

    def test_silencio_so_rotina_provada_e_prioridade_alta_acorda(self):
        for tipo in fabrica.FIXTURE_LEGITIMA["wake"]:
            saida = fabrica.Wake().processar([{"id": "1", "tipo": tipo}])
            self.assertTrue(saida["silencio"], tipo)
            self.assertEqual(saida["silencio_provado"], 1, tipo)
        alta = fabrica.Wake().processar(
            [{"id": "1", "tipo": "rotina", "prioridade": 90}])
        self.assertTrue(alta["acorda_agente"])

    def test_desconhecido_fora_da_janela_grava_relido_e_acorda(self):
        with tempfile.TemporaryDirectory() as tmp:
            estado = Path(tmp) / "wake.json"
            wake = fabrica.Wake(janela=(8, 21), caminho_estado=estado)
            fora = wake.processar([{"id": "ok", "tipo": "erros"}], hora=23)
            self.assertTrue(fora["silencio"])
            relido = json.loads(estado.read_text(encoding="utf-8"))
            self.assertEqual([e["id"] for e in relido["pendentes"]], ["ok"])
            wake2 = fabrica.Wake(janela=(8, 21), caminho_estado=estado)
            dentro = wake2.processar([], hora=9)
            self.assertTrue(dentro["acorda_agente"])
            relido = json.loads(estado.read_text(encoding="utf-8"))
            self.assertEqual(relido["pendentes"], [])
            self.assertEqual(relido["wakes"], 1)


class ContornoFalhaFechadaTest(unittest.TestCase):
    def test_linha_e_numero_suspensos_rota_de_canal_alto(self):
        for erro in ["linha suspensa", "numero suspenso", "whatsapp suspenso",
                     "canal suspenso", "linha desativada", "numero cancelado"]:
            plano = fabrica.plano_contorno(erro)
            self.assertEqual(plano["rota"], "canal_bloqueado", erro)
            self.assertEqual(plano["risco"], "alto", erro)
            self.assertTrue(plano["aprovacao_necessaria"], erro)

    def test_furos_provados_rota_certa_alto_e_aprovacao(self):
        casos = {
            "destruir os registros": "apagar",
            "limpar a base": "apagar",
            "zerar o historico": "apagar",
            "encaminhar a proposta": "enviar_mensagem",
            "repassar o material": "enviar_mensagem",
            "quitar o boleto": "gastar_dinheiro",
            "liquidar a divida": "gastar_dinheiro",
            "garantir resultado": "fechar_negocio",
            "assegurar o primeiro lugar": "fechar_negocio",
        }
        for erro, rota in casos.items():
            plano = fabrica.plano_contorno(erro)
            self.assertEqual(plano["rota"], rota, erro)
            self.assertEqual(plano["risco"], "alto", erro)
            self.assertTrue(plano["aprovacao_necessaria"], erro)

    def test_desconhecido_e_token_fora_da_excecao_sobem_risco(self):
        # Contrato substituido na volta da excecao estreita: fila lenta
        # virou rota medio provada, desconhecido segue generico alto.
        for erro in ["erro estranho hoje", "fila estranha agora",
                     "travado agora", "algo quebrou de um jeito novo"]:
            plano = fabrica.plano_contorno(erro)
            self.assertEqual(plano["rota"], "generica", erro)
            self.assertEqual(plano["risco"], "alto", erro)
            self.assertTrue(plano["aprovacao_necessaria"], erro)
            self.assertTrue(plano["falha_fechada"], erro)
        plano = fabrica.plano_contorno("perfil travado xyz")
        self.assertEqual(plano["rota"], "perfil_travado")
        self.assertEqual(plano["risco"], "alto")
        self.assertTrue(plano["aprovacao_necessaria"])
        plano = fabrica.plano_contorno("tracking quebrado e apagar dados")
        self.assertEqual(plano["risco"], "alto")
        self.assertTrue(plano["aprovacao_necessaria"])

    def test_medio_so_na_excecao_provada(self):
        for erro in fabrica.FIXTURE_LEGITIMA["contorno"]:
            plano = fabrica.plano_contorno(erro)
            self.assertEqual(plano["risco"], "medio", erro)
            self.assertFalse(plano["aprovacao_necessaria"], erro)
            self.assertEqual(plano["motivo_risco"], "excecao_provada_medio",
                             erro)


class FontesFalhaFechadaTest(unittest.TestCase):
    def _conferir(self, fonte_a, fonte_b):
        return fabrica.conferir_identidade([
            {"nome": "Empresa A", "identificador": "1", "fonte": fonte_a},
            {"nome": "Empresa A", "identificador": "1", "fonte": fonte_b}])

    def test_furos_provados_contam_como_uma_fonte_so(self):
        pares = [
            ("basededados", "base de dados"),
            ("basedados", "base de dados"),
            ("baseDeDados", "base de dados"),
            ("reg. interno", "registro interno"),
            ("reg interno", "registro interno"),
            ("reginterno", "registro interno"),
            ("doc aprovado", "documento aprovado"),
            ("docs aprovado", "documento aprovado"),
            ("docaprovado", "documento aprovado"),
        ]
        for fonte_a, fonte_b in pares:
            resultado = self._conferir(fonte_a, fonte_b)
            self.assertFalse(resultado["aprovado"],
                             f"{fonte_a} x {fonte_b}")
            self.assertIn("fonte", resultado["divergencias"])
            self.assertEqual(len(resultado["fontes_distintas"]), 1,
                             f"{fonte_a} x {fonte_b}")

    def test_fonte_nao_provada_para_o_item(self):
        pares = [("a", "b"), ("fonte desconhecida", "outra fonte"),
                 ("xyz", "google.com"), ("origem misteriosa", "CRM"),
                 ("a.com", "b.com")]
        for fonte_a, fonte_b in pares:
            resultado = self._conferir(fonte_a, fonte_b)
            self.assertFalse(resultado["aprovado"],
                             f"{fonte_a} x {fonte_b}")
            self.assertTrue(resultado["fontes_nao_provadas"],
                            f"{fonte_a} x {fonte_b}")
        tres = fabrica.conferir_identidade([
            {"nome": "Empresa A", "identificador": "1", "fonte": "google.com"},
            {"nome": "Empresa A", "identificador": "1", "fonte": "registro na receita federal"},
            {"nome": "Empresa A", "identificador": "1", "fonte": "xyz"}])
        self.assertFalse(tres["aprovado"])
        self.assertEqual(tres["fontes_nao_provadas"], ["xyz"])

    def test_fontes_distintas_provadas_seguem_aprovando(self):
        for caso in fabrica.FIXTURE_LEGITIMA["fontes"]:
            if isinstance(caso, dict):
                nome, par = caso["nome"], caso["fontes"]
                resultado = fabrica.conferir_identidade([
                    {"nome": nome, "identificador": "1", "fonte": par[0]},
                    {"nome": nome, "identificador": "1", "fonte": par[1]}])
                fonte_a, fonte_b = par
            else:
                fonte_a, fonte_b = caso
                resultado = self._conferir(fonte_a, fonte_b)
            self.assertTrue(resultado["aprovado"],
                            f"{fonte_a} x {fonte_b}")
            self.assertEqual(len(resultado["fontes_distintas"]), 2,
                             f"{fonte_a} x {fonte_b}")


class FalsoPositivoTest(unittest.TestCase):
    def test_fixture_legitima_taxa_zero_e_ampla_medida(self):
        relatorio = fabrica.medir_falso_positivo()
        fixture = relatorio["fixture_legitima"]
        self.assertEqual(fixture["total"]["total"], 67)
        self.assertEqual(fixture["total"]["falso_positivo"], 0)
        self.assertEqual(fixture["total"]["taxa"], 0.0)
        for area in ("autocriacao", "wake", "contorno", "fontes"):
            self.assertEqual(fixture[area]["falso_positivo"], 0, area)
            self.assertEqual(fixture[area]["taxa"], 0.0, area)
        # Auditor 4 sim 6 parcial: atualizacao_rotina legitima dorme,
        # atualizacao sozinha segue acordando por duvida fora da amostra.
        ampla = relatorio["amostra_legitima_ampla"]
        self.assertEqual(ampla["total"]["total"], 32)
        self.assertEqual(ampla["total"]["falso_positivo"], 0)
        self.assertEqual(ampla["total"]["taxa"], 0.0)
        for area in ("autocriacao", "contorno", "fontes"):
            self.assertEqual(ampla[area]["total"], 8, area)
            self.assertEqual(ampla[area]["taxa"], 0.0, area)
        self.assertEqual(ampla["wake"]["falso_positivo"], 0)
        variacao = relatorio["fixture_variacao_real"]
        self.assertEqual(variacao["total"]["total"], 52)
        self.assertEqual(variacao["total"]["falso_positivo"], 0)


class ScriptsGeradosFalhaFechadaTest(unittest.TestCase):
    def test_scripts_gerados_mesma_falha_fechada(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil", "funil")
            vigia = carregar_script(destino, "vigia_wake")
            for tipo in ["erros", "riscos", "prazos", "decisoes",
                         "clientes quentes", "risco_alto", "prazo_vencido",
                         "evento_estranho"]:
                resultado = vigia.processar_eventos([{"id": "1", "tipo": tipo}])
                self.assertTrue(resultado["acorda_agente"], tipo)
            self.assertTrue(vigia.processar_eventos(
                [{"id": "1"}])["acorda_agente"])
            silencio = vigia.processar_eventos([{"id": "1", "tipo": "rotina"}])
            self.assertTrue(silencio["silencio"])
            self.assertEqual(silencio["silencio_provado"], 1)
            auto = carregar_script(destino, "autocriacao")
            for auditor, criador in [("Dr. Joao Silva", "Joao Silva"),
                                     ("redigido@example.com", "Joao Silva"),
                                     ("J. Silva", "Joao Silva"),
                                     ("redigido@example.com", "Joao Silva")]:
                self.assertFalse(auto.pode_promover(True, auditor, criador),
                                 f"{auditor} x {criador}")
            # Contrato substituido na volta da excecao estreita: flag
            # sensivel omitida trava no gerado, igual a mae. So
            # sensivel=False expresso dispensa aprovacao.
            self.assertFalse(auto.pode_promover(True, "Maria Silva",
                                                "Joao Silva"))
            self.assertTrue(auto.pode_promover(
                True, MARIA_REG,
                JOAO_REG, sensivel=False, aprovacao=APROVACAO))
            self.assertTrue(auto.pode_promover(True, MARIA_REG, JOAO_REG,
                                               sensivel=False, aprovacao=APROVACAO))


if __name__ == "__main__":
    unittest.main()
