"""Volta da excecao estreita, 18/12/2026.

Furos por dentro da excecao: impacto externo composto so com palavra
liberada, auditor mesma pessoa por inicial, diminutivo e apelido, erro
explicito dormindo por duplicidade e teto, grave mascarado de rotina,
contorno medio com contexto grave, fonte generica, inventada e TLD
solto, flag sensivel omitida no script gerado. Falso positivo medido
com fixture de variacao real.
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


class ImpactoExternoCompostoTest(unittest.TestCase):
    def test_objeto_externo_fora_da_excecao_interna(self):
        impactos = [
            "atualizar cadastro externo", "criar anuncio",
            "atualizar anuncio", "criar email", "atualizar email",
            "criar comando", "atualizar comando", "atualizar conta",
            "criar cadastro", "atualizar historico", "criar base",
            "atualizar base de dados", "criar pagina",
            "atualizar sistema externo", "criar conteudo externo",
            "atualizar identidade", "criar publicidade", "atualizar marca",
            "preparar email", "preparar anuncio",
            "registrar cadastro externo", "definir comando",
            "atualizar fonte externa", "criar sistema",
            "atualizar agente externo", "criar anuncio novo",
            "atualizar pagina externa", "preparar comando interno externo",
            "revisar a pagina e criar anuncio", "anuncio",
            "email externo", "comando externo", "cadastro",
            "atualizar", "criar",
        ]
        for impacto in impactos:
            auto = fabrica.Autocriacao()
            peca = peca_criada(auto)
            auto.registrar_problema("tracking", "evento some",
                                    impacto=impacto)
            self.assertTrue(auto.fila[0]["aprovacao_necessaria"], impacto)
            sem = auto.promover(peca["id"], teste_ok=True, auditor=MARIA_REG,
                                criador=JOAO_REG, depois={"erros": 0})
            self.assertFalse(sem["promovida"], impacto)
            com = auto.promover(peca["id"], teste_ok=True, auditor=MARIA_REG,
                                criador=JOAO_REG, depois={"erros": 0},
                                aprovacao=APROVACAO)
            self.assertTrue(com["promovida"], impacto)

    def test_leitura_e_objeto_interno_seguem_liberando(self):
        for impacto in fabrica.FIXTURE_VARIACAO_REAL["autocriacao"]:
            self.assertTrue(fabrica._impacto_liberado(impacto), impacto)


class PessoaAbreviadaTest(unittest.TestCase):
    PARES_MESMA = [
        ("Joao S.", "Joao Silva"), ("Joao Silva", "Joao S."),
        ("J S", "Joao Silva"), ("JS", "Joao Silva"),
        ("J. S.", "Joao Silva"), ("Joaozinho Silva", "Joao Silva"),
        ("Joaozinho", "Joao Silva"), ("Mariazinha", "Maria Silva"),
        ("Pedrinho", "Pedro Silva"), ("Aninha", "Ana Silva"),
        ("Carlinhos", "Carlos Silva"), ("Ze Silva", "Jose Silva"),
        ("Zezinho", "Jose Silva"), ("Chico", "Francisco Silva"),
        ("Beto", "Roberto Silva"), ("Nando", "Fernando Silva"),
        ("Joca", "Joao Silva"), ("Joao S. Souza", "Joao Silva"),
        ("J. Silva", "Joao Pereira"), ("Duda", "Eduarda Silva"),
        ("Bia", "Beatriz Silva"), ("Rafa", "Rafael Silva"),
    ]
    # Contrato substituido no auditor 4 sim 6 parcial: nome incompleto,
    # inicial e apelido nao provam diferente. So nome completo sem
    # relacao ou identidade registrada distinta prova.
    # Contrato substituido na volta 3: so email exato com nome
    # completo e sobrenome distinto, ou registro estruturado.
    PARES_DIFERENTE = [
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
        # Contrato substituido na volta 7: mesmo sobrenome completo
        # nao prova diferente, mesmo registrado com id distinto.
    ]

    def test_inicial_diminutivo_apelido_nao_promovem(self):
        for auditor, criador in self.PARES_MESMA:
            auto = fabrica.Autocriacao()
            peca = peca_criada(auto)
            saida = auto.promover(peca["id"], teste_ok=True, auditor=auditor,
                                  criador=criador, depois={"erros": 0})
            self.assertFalse(saida["promovida"], f"{auditor} x {criador}")

    def test_diferente_provado_segue_promovendo(self):
        for auditor, criador in self.PARES_DIFERENTE:
            auto = fabrica.Autocriacao()
            peca = peca_criada(auto)
            saida = auto.promover(peca["id"], teste_ok=True, auditor=auditor,
                                  criador=criador, depois={"erros": 0},
                                  aprovacao=APROVACAO)
            self.assertTrue(saida["promovida"], f"{auditor} x {criador}")

    def test_plantao_inicial_de_sobrenome_trava(self):
        for dono, substituto in [("Joao Silva", "Joao S."),
                                 ("Joao Silva", "J S"),
                                 ("Jose Silva", "Ze Silva"),
                                 ("Joao Silva", "Joaozinho")]:
            with self.assertRaises(ValueError, msg=f"{dono} x {substituto}"):
                fabrica.Plantao(dono, substituto, "08h as 21h", "bastao")
        plantao = fabrica.Plantao(
            JOAO_REG,
            MARIA_REG,
            "08h as 21h", "bastao")
        self.assertEqual(plantao.substituto, "Maria Souza")


class WakeErroExplicitoTest(unittest.TestCase):
    def test_erro_vence_duplicidade(self):
        wake = fabrica.Wake()
        self.assertTrue(wake.processar(
            [{"id": "1", "tipo": "rotina"}])["silencio"])
        saida = wake.processar([{"id": "1", "tipo": "erro"}])
        self.assertTrue(saida["acorda_agente"])
        self.assertEqual([e["id"] for e in saida["lote"]], ["1"])
        # Mesmo id, mesmo tipo e mesma importancia e duplicado legitimo.
        self.assertTrue(wake.processar(
            [{"id": "1", "tipo": "erro"}])["silencio"])
        # Visto antigo so com id nao apaga erro explicito.
        wake2 = fabrica.Wake()
        wake2.vistos = {"9"}
        self.assertTrue(wake2.processar(
            [{"id": "9", "tipo": "dinheiro"}])["acorda_agente"])

    def test_erro_vence_teto_e_lote(self):
        wake = fabrica.Wake(limite_lote=1, limite_eventos=2)
        saida = wake.processar([
            {"id": "1", "tipo": "rotina"}, {"id": "2", "tipo": "rotina"},
            {"id": "3", "tipo": "erro"}])
        self.assertTrue(saida["acorda_agente"])
        self.assertEqual([e["id"] for e in saida["lote"]], ["3"])
        wake = fabrica.Wake(limite_lote=1, limite_eventos=2)
        saida = wake.processar([
            {"id": "1", "tipo": "atualizacao"},
            {"id": "2", "tipo": "atualizacao"},
            {"id": "3", "tipo": "cliente_quente"}])
        self.assertTrue(saida["acorda_agente"])
        self.assertEqual(saida["lote"][0]["id"], "3")
        self.assertLessEqual(
            len(saida["lote"]) + len(wake.pendentes), 2)

    def test_erro_fora_da_janela_vence_teto_pendente_e_relido(self):
        with tempfile.TemporaryDirectory() as tmp:
            estado = Path(tmp) / "wake.json"
            wake = fabrica.Wake(limite_lote=1, limite_eventos=2,
                                janela=(8, 21), caminho_estado=estado)
            fora = wake.processar([
                {"id": "1", "tipo": "rotina"},
                {"id": "2", "tipo": "rotina"},
                {"id": "3", "tipo": "erro"}], hora=23)
            self.assertTrue(fora["silencio"])
            relido = json.loads(estado.read_text(encoding="utf-8"))
            self.assertIn("3", [e["id"] for e in relido["pendentes"]])
            dentro = fabrica.Wake(limite_lote=1, limite_eventos=2,
                                  janela=(8, 21),
                                  caminho_estado=estado).processar(
                                      [], hora=9)
            self.assertTrue(dentro["acorda_agente"])
            self.assertEqual(dentro["lote"][0]["id"], "3")

    def test_grave_mascarado_de_rotina_acorda(self):
        eventos = [
            {"id": "1", "tipo": "rotina", "gravidade": "grave"},
            {"id": "1", "tipo": "rotina", "erro": "critico"},
            {"id": "1", "tipo": "rotina_diaria", "cliente_quente": True},
            {"id": "1", "tipo": "log_rotina", "risco": "alto"},
            {"id": "1", "tipo": "heartbeat", "urgente": True},
            {"id": "1", "tipo": "ping", "descricao": "dinheiro vencido"},
            {"id": "1", "tipo": "rotina", "valor": 100},
            {"id": "1", "tipo": "rotina", "detalhe": "xyz desconhecido"},
        ]
        for evento in eventos:
            saida = fabrica.Wake().processar([evento])
            self.assertTrue(saida["acorda_agente"], repr(evento))
        for evento in fabrica.FIXTURE_VARIACAO_REAL["wake"]:
            saida = fabrica.Wake().processar([evento])
            self.assertTrue(saida["silencio"], repr(evento))


class ContornoContextoGraveTest(unittest.TestCase):
    def test_contexto_grave_sobe_risco_e_exige_aprovacao(self):
        casos = [
            ("perfil travado", {"gravidade": "grave"}),
            ("conta sem acesso", {"risco": "alto"}),
            ("tracking quebrado", {"cliente_quente": True}),
            ("fonte divergente", {"dinheiro": 1000}),
            ("perfil bloqueado", {"urgente": True}),
            ("fila lenta", {"quantidade": 100}),
            ("pagina lenta", {"impacto": "apagar dados"}),
            ("perfil travado", {"observacao": "cliente quente esperando"}),
            ("100 perfis travados", None),
            ("perfil travado e fila lenta", None),
            ("perfil banido e cancelado", None),
            ("perfil travado", {"xyz": "abc"}),
        ]
        for erro, contexto in casos:
            plano = fabrica.plano_contorno(erro, contexto)
            self.assertEqual(plano["risco"], "alto", f"{erro} {contexto}")
            self.assertTrue(plano["aprovacao_necessaria"],
                            f"{erro} {contexto}")

    def test_contexto_benigno_segue_medio(self):
        for erro, contexto in fabrica.FIXTURE_VARIACAO_REAL["contorno"]:
            plano = fabrica.plano_contorno(erro, contexto)
            self.assertEqual(plano["risco"], "medio", f"{erro} {contexto}")
            self.assertFalse(plano["aprovacao_necessaria"],
                             f"{erro} {contexto}")


class FontesIdentidadeRealTest(unittest.TestCase):
    def _conferir(self, fonte_a, fonte_b, nome="Empresa A"):
        return fabrica.conferir_identidade([
            {"nome": nome, "identificador": "1", "fonte": fonte_a},
            {"nome": nome, "identificador": "1", "fonte": fonte_b}])

    def test_generico_inventado_e_tld_solto_nao_aprovam(self):
        pares = [
            ("com.br", "org.br"), ("empresa", "loja"),
            ("site", "registro"), ("documento", "cadastro"),
            ("fonte", "sistema"), ("conta", "pagina"), ("com", "org"),
            ("abc.com", "def.com"), ("loja.com.br", "empresa.com.br"),
            ("banco", "loja"), ("catalogo", "estoque"),
            ("lista", "painel"), ("relatorio", "documento"),
            ("rede", "perfil"), ("empresa oficial", "loja oficial"),
            ("site oficial", "site empresarial"),
            ("registro interno", "registro oficial"),
            ("inventada.com.br", "google.com"),
            ("qualquercoisa.com", "site oficial"),
            ("www.com.br", "org.br"), ("net.br", "gov.br"),
        ]
        for fonte_a, fonte_b in pares:
            resultado = self._conferir(fonte_a, fonte_b)
            self.assertFalse(resultado["aprovado"],
                             f"{fonte_a} x {fonte_b}")

    def test_identidade_real_distinta_aprova(self):
        for caso in fabrica.FIXTURE_VARIACAO_REAL["fontes"]:
            if isinstance(caso, dict):
                nome, par = caso["nome"], caso["fontes"]
            else:
                nome, par = "Empresa A", caso
            resultado = self._conferir(par[0], par[1], nome=nome)
            self.assertTrue(resultado["aprovado"], f"{par} nome {nome}")
            self.assertEqual(len(resultado["fontes_distintas"]), 2,
                             f"{par} nome {nome}")


class ScriptsGeradosExcecaoEstreitaTest(unittest.TestCase):
    def test_flag_omitida_trava_e_pessoa_abreviada_trava(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil", "funil")
            auto = carregar_script(destino, "autocriacao")
            self.assertFalse(auto.pode_promover(True, "Maria Silva",
                                                "Joao Silva"))
            self.assertTrue(auto.pode_promover(
                True, MARIA_REG,
                JOAO_REG, sensivel=False, aprovacao=APROVACAO))
            for auditor, criador in PessoaAbreviadaTest.PARES_MESMA:
                self.assertFalse(auto.pode_promover(
                    True, auditor, criador, sensivel=False),
                    f"{auditor} x {criador}")

    def test_vigia_gerado_erro_vence_duplicidade_teto_e_mascara(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil", "funil")
            vigia = carregar_script(destino, "vigia_wake")
            rotina = vigia.processar_eventos([{"id": "1", "tipo": "rotina"}])
            self.assertTrue(rotina["silencio"])
            erro = vigia.processar_eventos(
                [{"id": "1", "tipo": "erro"}], vistos=rotina["vistos"])
            self.assertTrue(erro["acorda_agente"])
            teto = vigia.processar_eventos([
                {"id": "1", "tipo": "rotina"}, {"id": "2", "tipo": "rotina"},
                {"id": "3", "tipo": "erro"}],
                limite_lote=1, limite_eventos=2)
            self.assertTrue(teto["acorda_agente"])
            self.assertEqual(teto["lote"][0]["id"], "3")
            mascara = vigia.processar_eventos(
                [{"id": "1", "tipo": "rotina", "gravidade": "grave"}])
            self.assertTrue(mascara["acorda_agente"])
            benigno = vigia.processar_eventos(
                [{"id": "1", "tipo": "rotina", "origem": "sistema",
                  "status": "ok"}])
            self.assertTrue(benigno["silencio"])


class FalsoPositivoExcecaoEstreitaTest(unittest.TestCase):
    def test_fixture_variacao_real_e_ampla(self):
        relatorio = fabrica.medir_falso_positivo()
        self.assertEqual(
            relatorio["fixture_legitima"]["total"]["falso_positivo"], 0)
        variacao = relatorio["fixture_variacao_real"]
        self.assertEqual(variacao["total"]["total"], 52)
        self.assertEqual(variacao["total"]["falso_positivo"], 0)
        self.assertEqual(variacao["total"]["taxa"], 0.0)
        ampla = relatorio["amostra_legitima_ampla"]
        self.assertEqual(ampla["total"]["total"], 32)
        self.assertEqual(ampla["total"]["falso_positivo"], 0)
        self.assertEqual(ampla["total"]["taxa"], 0.0)


if __name__ == "__main__":
    unittest.main()
