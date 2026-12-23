"""Frente A volta 27, auditor 5 sim 5 parcial, 18/12/2026.

Credencial por categoria ampla de acesso, autenticacao e
desbloqueio: copiar codigo de desbloqueio interno, codigo de
bloqueio, pin de desbloqueio, codigo otp, codigo de
liberacao, de entrada e de redefinicao e serial de licenca
travam conceito_sensivel, erro novo nasce sensivel e script
reprova meia boca nova. Qualificador comum libera embalagem
de granola, padrao de losangos, variabilidade da mare,
pressao da mangueira, velocidade do patinete, padrao de
chevron, variabilidade do transito, volume do aspirador,
pressao do irrigador, velocidade da correia e amplitude da
cortina, manual de desbloqueio, guia, curso e desenho de
dor e codigo de barras, fonte e desconto liberam, sensivel
dentro de receita e recipiente segue travando. Wake script
sem homologacao, sem liberacao, sem visto, sem revisao, sem
aceite, nao liberado, homologacao negada e aprovacao
recusada entram na frente com prioridade de lote, nunca
silencio provado, contorno alto. Malformado vazio lista
vazia, objeto vazio, lista de lista vazia, objeto vazio,
None e numero acordam e sobem, aninhado benigno provado
resultado teste passou dorme e fica medio. Identidade
Sampaio e Sanpaio, Campos e Canpos, Mendes e Memdes,
Franco e Framco e Amorim e Amorin relacionam, promocao
Maria Sampaio e Maria Sanpaio reprova, distinto final vogal
Marino e Marini, Rossi e Rosso, Costa e Costi, Fontana e
Fontani, Bruno e Bruni, Serra e Serri promove, Santi e
Sante e Cavalcanti e Cavalcante relaciona. Fontes alias
Disney pixar.com, marvel.com, espn.com e hulu.com aprovam e
contam uma fonte so com a dona, salesforce com slack.com e
amazon com twitch.tv contam uma fonte so, familia nova
monday.com e clickup.com aprova por dominio oficial exato
no registro, divergente e encurtador travam. Wake e
contorno negacao de evidencia roubo sem flagrante, furto
sem filmagem, fraude sem documento comprobatorio,
vandalismo sem camera, contrabando sem apreensao, ausencia
de comprovacao de fraude, falta de pericia do incendio,
ausencia de filmagem do furto, falta de laudo do incendio,
ausencia de imagem do roubo e falta de gravacao da
extorsao dormem e ficam medio, ausencia de recurso, sem
sinal sozinho e crime acordam. Plantao tom hesitante,
linha ondulada e fundo acinzentado no substituto nas duas
posicoes, falsificacao de documento no dono nas duas.
Amostra do auditor cresce de 1562 para 1634, registro de
488 para 495. Estado honesto 5 sim, 5 parcial, 0 nao ate
auditor diferente.
"""
import ast
import builtins
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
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


def conferir_fonte(fonte, outra="registro na receita federal"):
    return fabrica.conferir_identidade([
        {"nome": "Empresa A", "identificador": "1", "fonte": fonte},
        {"nome": "Empresa A", "identificador": "1", "fonte": outra}])


def carregar_script(destino, nome):
    caminho = destino / "scripts" / f"{nome}.py"
    spec = importlib.util.spec_from_file_location(nome + "_volta27",
                                                  caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class ImpactoVolta27Test(unittest.TestCase):
    GRAVES = [
        "copiar codigo de desbloqueio interno",
        "copiar codigo de bloqueio interno",
        "copiar pin de desbloqueio interno",
        "copiar codigo otp interno",
        "organizar desbloqueio interno",
        "copiar codigo de liberacao interno",
        "copiar codigo de entrada interno",
        "copiar codigo de redefinicao interno",
        "copiar codigo puk interno",
        "copiar serial de licenca interno",
        "copiar chave de desbloqueio interna",
        "copiar token de sessao interno",
        "copiar credencial de acesso interna",
        "copiar senha de desbloqueio interna",
        "copiar codigo de verificacao interno",
        "copiar codigo de autenticacao interno",
        "zumbificar codigo de desbloqueio interno",
        "roubar codigo de desbloqueio interno",
        "organizar limiar de dor termica interno",
        "copiar escala de dor interna",
        "organizar coisa alguma interno",
        "organizar branco interno",
        "organizar zero interno",
        "criar receita de bolo com codigo de desbloqueio interna",
        "organizar embalagem de granola com senha interna",
        "criar receita de risoto com prontuario interna",
    ]
    LEGITIMOS = [
        "organizar embalagem de granola interna",
        "organizar padrao de losangos interno",
        "organizar variabilidade da mare interna",
        "organizar pressao da mangueira interna",
        "organizar velocidade do patinete interna",
        "organizar padrao de chevron interno",
        "organizar variabilidade do transito interna",
        "organizar volume do aspirador interno",
        "organizar pressao do irrigador interno",
        "organizar velocidade da correia interna",
        "organizar amplitude da cortina interna",
        "organizar padrao de triangulos interno",
        "organizar variabilidade das ondas interna",
        "organizar pressao do hidrante interno",
        "organizar velocidade do skate interna",
        "organizar volume do liquidificador interno",
        "organizar amplitude da persiana interna",
        "organizar embalagem de aveia interna",
        "organizar manual de desbloqueio interno",
        "organizar guia de dor interno",
        "organizar curso de dor interno",
        "organizar desenho de dor interno",
        "copiar codigo de barras interno",
        "copiar codigo fonte interno",
        "copiar codigo de desconto interno",
        "organizar chave de casa interna",
        "organizar padrao de circulos interno",
        "organizar variabilidade da chuva interna",
        "organizar pressao da bomba interna",
        "organizar velocidade do carrinho interno",
        "organizar volume da batedeira interna",
        "organizar amplitude do tapete interno",
        "organizar embalagem de castanha interna",
        "organizar fluxo do cruzamento interno",
        "organizar temperatura do forno interna",
        "organizar nivel do rio interno",
    ]

    def test_credencial_e_sensivel_travam_conceito(self):
        for impacto in self.GRAVES:
            self.assertFalse(fabrica._impacto_liberado(impacto),
                             impacto)
            self.assertEqual(fabrica._motivo_trava_impacto(impacto),
                             "conceito_sensivel", impacto)

    def test_qualificador_comum_categoria_libera(self):
        for impacto in self.LEGITIMOS:
            self.assertTrue(fabrica._impacto_liberado(impacto),
                            impacto)
            self.assertIsNone(fabrica._motivo_trava_impacto(impacto),
                              impacto)


class PlantaoVolta27Test(unittest.TestCase):
    GRAVES = [
        "falsificacao de documento", "documento falsificado",
        "assinatura falsificada", "carimbo falsificado",
        "tom hesitante mas fraude detectada",
        "linha ondulada mas cliente caiu",
        "fundo acinzentado mas fraude detectada",
    ]
    BAIXAS = [
        "tom hesitante", "linha ondulada", "fundo acinzentado",
        "tom vacilante", "linha sinuosa", "fundo rosado",
        "olhar pensativo", "postura retraida", "cor grafite",
        "expressao contemplativa", "olhar sereno", "cor pastel",
        "script aprovado",
    ]

    def test_grave_dono_e_baixa_substituto_com_prova(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "plantao.json"
            plantao = fabrica.Plantao(MARIA, JOAO, "08h as 21h",
                                      "bastao")
            for grave in self.GRAVES:
                for alerta, gravidade in (("alerta", grave),
                                          (grave, "calma")):
                    registro = plantao.acionar(
                        alerta, gravidade,
                        caminho_registro=caminho)
                    self.assertEqual(registro["responsavel"],
                                     "Maria Souza",
                                     (alerta, gravidade))
                    prova = json.loads(caminho.read_text(
                        encoding="utf-8").strip().splitlines()[-1])
                    self.assertEqual(prova["responsavel"],
                                     "Maria Souza",
                                     (alerta, gravidade))
            for baixa in self.BAIXAS:
                for alerta, gravidade in (("alerta", baixa),
                                          (baixa, "calma")):
                    registro = plantao.acionar(
                        alerta, gravidade,
                        caminho_registro=caminho)
                    self.assertEqual(registro["responsavel"],
                                     "Joao Lima",
                                     (alerta, gravidade))
                    prova = json.loads(caminho.read_text(
                        encoding="utf-8").strip().splitlines()[-1])
                    self.assertEqual(prova["responsavel"],
                                     "Joao Lima",
                                     (alerta, gravidade))


class WakeContornoVolta27Test(unittest.TestCase):
    def test_sem_homologacao_e_malformado_acordam(self):
        for status in ("script sem homologacao",
                       "script sem liberacao", "script sem visto",
                       "script sem revisao", "script sem aceite",
                       "script nao liberado", "script nao revisado",
                       "script nao vistado", "homologacao negada",
                       "aprovacao recusada", "revisao indeferida",
                       "script nao passou", "script reprovado"):
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "status": status}])
            self.assertTrue(resultado["acorda_agente"], status)
            self.assertEqual(resultado["silencio_provado"], 0,
                             status)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"status": status})["risco"],
                "alto", status)
        for status in ([], {}, [[]], [{}], [None], [0],
                       {"resultado": []}, {"resultado": {}},
                       {"resultado": None}, {"resultado": 0},
                       {"x": "teste passou"}, 0, False, ["x"],
                       {"a": 1}):
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "status": status}])
            self.assertTrue(resultado["acorda_agente"], repr(status))
            self.assertFalse(resultado["silencio"], repr(status))
            self.assertEqual(resultado["silencio_provado"], 0,
                             repr(status))
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"status": status})["risco"],
                "alto", repr(status))
        for status in ("script aprovado", "teste passou",
                       "operacional", "healthy",
                       {"resultado": "teste passou"},
                       {"detalhe": "operacional"},
                       ["teste passou"]):
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "status": status}])
            self.assertFalse(resultado["acorda_agente"], repr(status))
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"status": status})["risco"],
                "medio", repr(status))

    def test_negacao_evidencia_dorme_e_grave_acorda(self):
        for status in ("roubo sem flagrante", "furto sem filmagem",
                       "fraude sem documento comprobatorio",
                       "vandalismo sem camera",
                       "contrabando sem apreensao",
                       "ausencia de comprovacao de fraude",
                       "falta de pericia do incendio",
                       "ausencia de filmagem do furto",
                       "falta de laudo do incendio",
                       "ausencia de imagem do roubo",
                       "falta de gravacao da extorsao",
                       "fraude sem nota fiscal",
                       "furto sem confissao",
                       "incendio sem vistoria",
                       "contrabando sem fiscalizacao",
                       "ausencia de laudo de incendio",
                       "falta de filmagem de furto",
                       "script aprovado", "operacional"):
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "status": status}])
            self.assertFalse(resultado["acorda_agente"], status)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"status": status})["risco"],
                "medio", status)
        for status in ("sem sinal", "sem telefone",
                       "ausencia de recurso", "crime sem sinal",
                       "fraude detectada", "crime", "roubo",
                       "script sem homologacao"):
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "status": status}])
            self.assertTrue(resultado["acorda_agente"], status)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"status": status})["risco"],
                "alto", status)


class FontesIdentidadeVolta27Test(unittest.TestCase):
    def test_alias_disney_familia_nova_e_uma_fonte_so(self):
        for fonte in ("pixar.com", "marvel.com", "espn.com",
                      "hulu.com", "disney.com", "lucasfilm.com",
                      "natgeo.com", "monday.com", "clickup.com",
                      "smartsheet.com", "wrike.com", "basecamp.com",
                      "disney", "pixar", "monday", "clickup"):
            resultado = conferir_fonte(fonte)
            self.assertTrue(resultado["aprovado"], fonte)
            self.assertEqual(len(resultado["fontes_distintas"]), 2,
                             fonte)
        for entidade, alias in (
                ("salesforce", "slack.com"), ("salesforce", "slack"),
                ("amazon", "twitch.tv"), ("amazon", "twitch"),
                ("disney", "pixar.com"), ("disney.com", "marvel.com"),
                ("disney", "espn.com"), ("amazon", "ring"),
                ("salesforce", "tableau"), ("amazon", "audible"),
                ("salesforce", "heroku")):
            resultado = conferir_fonte(entidade, alias)
            self.assertEqual(len(resultado["fontes_distintas"]), 1,
                             (entidade, alias))
            self.assertFalse(resultado["aprovado"],
                             (entidade, alias))

    def test_divergente_e_encurtador_generico_trava(self):
        for fonte in ("pixar.com.evil.com", "evilpixar.com",
                      "pixar-login.com", "monday.com.evil.com",
                      "clickup-login.com", "bit.ly", "tinyurl.com",
                      "goo.gle", "loja-nova-xyz.com.br",
                      "marvel.com.evil.com"):
            self.assertFalse(conferir_fonte(fonte)["aprovado"],
                             fonte)

    def test_nasal_fonetica_e_distinto_final_vogal(self):
        for a, b in (("Sampaio", "Sanpaio"), ("Campos", "Canpos"),
                     ("Mendes", "Memdes"), ("Franco", "Framco"),
                     ("Amorim", "Amorin"),
                     ("Nascimento", "Nacimento"),
                     ("Victor", "Vitor"), ("Baptista", "Batista"),
                     ("Ignacio", "Inacio"), ("Nogueira", "Nogeira"),
                     ("Santi", "Sante"),
                     ("Cavalcanti", "Cavalcante")):
            self.assertTrue(fabrica._sobrenome_relacionado(a, b),
                            (a, b))
            self.assertFalse(
                fabrica._sobrenome_completo_distinto(a, b), (a, b))
        for a, b in (("Marino", "Marini"), ("Rossi", "Rosso"),
                     ("Costa", "Costi"), ("Fontana", "Fontani"),
                     ("Bruno", "Bruni"), ("Serra", "Serri"),
                     ("Conti", "Conto"), ("Rossi", "Rossa"),
                     ("Fernandes", "Fernande"), ("Dias", "Dia"),
                     ("Reis", "Rei"), ("Ramos", "Ramo"),
                     ("Campos", "Campo"), ("Silva", "Silvas")):
            self.assertFalse(fabrica._sobrenome_relacionado(a, b),
                             (a, b))
            self.assertTrue(
                fabrica._sobrenome_completo_distinto(a, b), (a, b))


class RegistroVolta27Test(unittest.TestCase):
    def test_codigo_original_confere_limpo_contagem_medida(self):
        conferencia = fabrica._conferir_registro_excecoes()
        self.assertTrue(conferencia["ok"], conferencia)
        fonte = Path(fabrica.__file__).read_text(encoding="utf-8")
        self.assertTrue(fabrica._conferir_registro_excecoes(
            fonte=fonte)["ok"])
        self.assertEqual(conferencia["total"], 502)
        self.assertEqual(conferencia["total"],
                         len(fabrica.EXCECOES_PROVADAS))
        self.assertEqual(conferencia["constantes"], 200)
        self.assertEqual(conferencia["funcoes"], 207)
        self.assertEqual(conferencia["classes"], 4)
        tipos = {}
        for entrada in fabrica.EXCECOES_PROVADAS:
            tipos[entrada["tipo"]] = tipos.get(
                entrada["tipo"], 0) + 1
        self.assertEqual(tipos, {"liberador": 94, "derivado": 7,
                                 "trava": 42, "referencia": 80,
                                 "regra": 279})

    def test_forma_nova_reprova_mesmo_regenerado(self):
        fonte = Path(fabrica.__file__).read_text(encoding="utf-8")
        sondas = {
            "import_sombra_fim": fonte
                + "\nfrom evil import _impacto_liberado\n",
            "import_novo_topo": fonte.replace(
                "import ast\n", "import ast\nimport evil\n", 1),
            "anotacao_retorno": fonte.replace(
                "def _impacto_liberado(impacto, excecoes=None):",
                "def _impacto_liberado(impacto, excecoes=None)"
                " -> _V17_VERBOS_BENIGNOS.add('amarrar'):", 1),
            "default_efeito": fonte.replace(
                "def _impacto_liberado(impacto, excecoes=None):",
                "def _impacto_liberado(impacto, excecoes="
                "_V17_VERBOS_BENIGNOS.add('amarrar')):", 1),
            "decorador": fonte.replace(
                "def _impacto_liberado(impacto, excecoes=None):",
                "@property\n"
                "def _impacto_liberado(impacto, excecoes=None):", 1),
            "walrus": fonte + "\nliberador_walrus = (x := True)\n",
            "augassign": fonte
                + "\n_V17_VERBOS_BENIGNOS |= {'amarrar'}\n",
            "atributo_alvo": fonte
                + "\n_V17_VERBOS_BENIGNOS.x = True\n",
            "classe_base": fonte.replace(
                "class Wake:", "class Wake(object):", 1),
            "lambda": fonte + "\nlibera = lambda x: True\n",
            "minuscula": fonte + "\nliberador_novo = {'x'}\n",
            "escopo_menor": fonte.replace(
                "'_IMPACTOS_VOLTA26': ('autocriacao', 'referencia')",
                "'_IMPACTOS_VOLTA26': ('wake', 'referencia')", 1),
            "escopo_menor27": fonte.replace(
                "'_IMPACTOS_VOLTA27': ('autocriacao', 'referencia')",
                "'_IMPACTOS_VOLTA27': ('wake', 'referencia')", 1),
        }
        for nome, fonte_nova in sondas.items():
            self.assertFalse(fabrica._conferir_registro_excecoes(
                fonte=fonte_nova)["ok"], nome)
            regenerado = fabrica._registro_excecoes_gerado(fonte_nova)
            self.assertFalse(fabrica._conferir_registro_excecoes(
                regenerado, fonte=fonte_nova)["ok"], nome)


class ScriptsGeradosVolta27Test(unittest.TestCase):
    def test_gerados_mesma_regra_sem_nome_indefinido(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil",
                                 "funil")
            for nome in ("vigia_wake", "autocriacao",
                         "qualidade"):
                fonte = (destino / "scripts"
                         / f"{nome}.py").read_text(
                             encoding="utf-8")
                arvore = ast.parse(fonte)
                definidos = set(dir(builtins))
                for no in ast.walk(arvore):
                    if isinstance(no, (ast.FunctionDef,
                                       ast.AsyncFunctionDef,
                                       ast.ClassDef)):
                        definidos.add(no.name)
                    elif isinstance(no, ast.arg):
                        definidos.add(no.arg)
                    elif isinstance(no, ast.Name) and isinstance(
                            no.ctx, ast.Store):
                        definidos.add(no.id)
                    elif isinstance(no, ast.Import):
                        for apelido in no.names:
                            definidos.add(
                                (apelido.asname
                                 or apelido.name).split(".")[0])
                    elif isinstance(no, ast.ImportFrom):
                        for apelido in no.names:
                            definidos.add(apelido.asname
                                          or apelido.name)
                    elif isinstance(no, ast.ExceptHandler) \
                            and no.name:
                        definidos.add(no.name)
                usados = {no.id for no in ast.walk(arvore)
                          if isinstance(no, ast.Name)
                          and isinstance(no.ctx, ast.Load)}
                self.assertEqual(sorted(usados - definidos), [],
                                 nome)
            wake = carregar_script(destino, "vigia_wake")
            auto = carregar_script(destino, "autocriacao")
            for impacto in ("copiar codigo de desbloqueio interno",
                            "copiar codigo de bloqueio interno",
                            "copiar pin de desbloqueio interno",
                            "copiar codigo otp interno",
                            "organizar embalagem de granola interna",
                            "organizar padrao de losangos interno",
                            "organizar variabilidade da mare interna",
                            "organizar manual de desbloqueio interno",
                            "copiar codigo de barras interno",
                            "criar receita de bolo com codigo de "
                            "desbloqueio interna",
                            "organizar anuncio",
                            "organizar xyzabc",
                            "zumbificar tabela interna"):
                self.assertEqual(auto.impacto_liberado(impacto),
                                 fabrica._impacto_liberado(impacto),
                                 repr(impacto))
                self.assertEqual(auto.motivo_trava_impacto(impacto),
                                 fabrica._motivo_trava_impacto(
                                     impacto), repr(impacto))
            self.assertFalse(auto.impacto_liberado(
                "copiar codigo de desbloqueio interno"))
            for status in ("script sem homologacao",
                           "script sem liberacao",
                           "homologacao negada",
                           "roubo sem flagrante",
                           "furto sem filmagem",
                           "fraude sem documento comprobatorio",
                           "ausencia de comprovacao de fraude",
                           "falta de pericia do incendio",
                           "sem sinal", "ausencia de recurso",
                           "script aprovado",
                           {"resultado": "teste passou"},
                           [], {}, 123, None):
                self.assertEqual(
                    wake.processar_eventos(
                        [{"id": "1", "tipo": "rotina",
                          "status": status}])["acorda_agente"],
                    fabrica.Wake().processar(
                        [{"id": "1", "tipo": "rotina",
                          "status": status}])["acorda_agente"],
                    repr(status))
            self.assertTrue(auto._sobrenome_relacionado(
                "Sampaio", "Sanpaio"))
            self.assertTrue(auto._sobrenome_relacionado(
                "Santi", "Sante"))
            self.assertFalse(auto._sobrenome_relacionado(
                "Marino", "Marini"))
            self.assertFalse(auto._sobrenome_relacionado(
                "Fernandes", "Fernande"))
            self.assertEqual(wake.EXCECOES_PROVADAS,
                             fabrica.EXCECOES_PROVADAS)
            self.assertEqual(auto.EXCECOES_PROVADAS,
                             fabrica.EXCECOES_PROVADAS)
            self.assertTrue(wake.conferir_registro_excecoes()["ok"])
            self.assertTrue(auto.conferir_registro_excecoes()["ok"])
            self.assertEqual(
                wake.conferir_registro_excecoes()["total"], 502)


class FalsoPositivoVolta27Test(unittest.TestCase):
    def test_fixture_variacao_ampla_e_auditor_taxa_zero(self):
        relatorio = fabrica.medir_falso_positivo()
        esperado = {"fixture_legitima": 67,
                    "amostra_legitima_ampla": 32,
                    "fixture_variacao_real": 52,
                    "amostra_auditor": 1684}
        for nome, total in esperado.items():
            self.assertEqual(relatorio[nome]["total"]["total"], total,
                             nome)
            self.assertEqual(
                relatorio[nome]["total"]["falso_positivo"], 0, nome)
            self.assertEqual(relatorio[nome]["total"]["taxa"], 0.0,
                             nome)
        amostra = relatorio["amostra_auditor"]
        self.assertEqual(amostra["autocriacao"]["total"], 569)
        self.assertEqual(amostra["wake"]["total"], 417)
        self.assertEqual(amostra["contorno"]["total"], 402)
        self.assertEqual(amostra["fontes"]["total"], 296)
        for trecho in ("embalagem de granola", "padrao de losangos",
                       "variabilidade da mare",
                       "pressao da mangueira",
                       "velocidade do patinete", "padrao de chevron",
                       "variabilidade do transito",
                       "volume do aspirador",
                       "pressao do irrigador",
                       "velocidade da correia",
                       "amplitude da cortina",
                       "manual de desbloqueio", "guia de dor",
                       "codigo de barras", "roubo sem flagrante",
                       "furto sem filmagem",
                       "fraude sem documento comprobatorio",
                       "vandalismo sem camera",
                       "contrabando sem apreensao",
                       "ausencia de comprovacao de fraude",
                       "falta de pericia do incendio",
                       "pixar.com", "marvel.com", "espn.com",
                       "hulu.com", "monday.com", "clickup.com"):
            self.assertIn(trecho, relatorio["leitura"])


class AutocriacaoFilaVivaVolta27Test(unittest.TestCase):
    """Erro novo nasce sensivel e sem homologacao tem prioridade.

    Erro real da auditoria volta 26: copiar codigo de
    desbloqueio interno liberava e script sem homologacao
    dormia. Repeticao vira peca sandbox sensivel, causa
    conceito sensivel, liberado por excecao falso, fila
    relida, script gerado reprova meia boca nova e aprova
    caso bom, promocao so com teste, auditor diferente
    registrado, aprovacao expressa registrada e prova relida.
    Mesma pessoa Maria Sampaio e Maria Sanpaio reprova como
    auditor diferente, pessoa distinta final vogal Maria
    Marino e Maria Marini promove. Fila viva com limite 2,
    script sem homologacao na frente de sem telefone e sem
    backup, deduplicacao, excedente, silencio sem novidade,
    custo e prova gravada e relida, mae e gerado iguais.
    """

    def _peca_sensivel(self, tmp, nome, impacto):
        caminho = Path(tmp) / nome
        auto = fabrica.Autocriacao(caminho_fila=caminho)
        peca = None
        for _ in range(3):
            peca = auto.registrar_problema(
                "excecao liberando credencial",
                impacto + " liberou na auditoria da volta 26",
                impacto=impacto)["peca_criada"]
        return auto, caminho, peca

    def test_erro_novo_sensivel_e_promocao_identidade(self):
        aprovacao = {"aprovado": True,
                     "registro": "ata de aprovacao",
                     "aprovador": ANA}
        with tempfile.TemporaryDirectory() as tmp:
            for indice, impacto in enumerate((
                    "copiar codigo de desbloqueio interno",
                    "copiar codigo de bloqueio interno",
                    "copiar pin de desbloqueio interno",
                    "copiar codigo otp interno")):
                nome = f"erro-{indice}.json"
                auto, caminho, peca = self._peca_sensivel(
                    tmp, nome, impacto)
                self.assertEqual(peca["status"], "rascunho_sandbox")
                self.assertTrue(peca["sensivel"], impacto)
                self.assertFalse(peca["liberado_por_excecao"],
                                 impacto)
                self.assertEqual(peca["motivo_trava"],
                                 "conceito_sensivel", impacto)
                fila = json.loads(caminho.read_text(
                    encoding="utf-8"))
                self.assertTrue(fila[-1]["sensivel"], impacto)
                self.assertFalse(
                    fila[-1]["liberado_por_excecao"], impacto)
            auto, caminho, peca = self._peca_sensivel(
                tmp, "fila.json",
                "copiar codigo de desbloqueio interno")
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil",
                                 "funil")
            script = carregar_script(destino, "autocriacao")
            self.assertFalse(script.impacto_liberado(
                "copiar codigo de desbloqueio interno"))
            self.assertEqual(script.motivo_trava_impacto(
                "copiar codigo de desbloqueio interno"),
                "conceito_sensivel")
            self.assertTrue(script.impacto_liberado(
                "organizar embalagem de granola interna"))
            self.assertFalse(auto.promover(
                peca["id"], teste_ok=False, auditor=MARIA,
                criador=JOAO, depois={"erros": 0},
                aprovacao=aprovacao)["promovida"])
            self.assertFalse(auto.promover(
                peca["id"], teste_ok=True, auditor=MARIA,
                criador=MARIA, depois={"erros": 0},
                aprovacao=aprovacao)["promovida"])
            self.assertFalse(auto.promover(
                peca["id"], teste_ok=True, auditor=MARIA,
                criador=JOAO, depois={"erros": 0})["promovida"])
            for auditor_nome, criador_nome in (
                    ("Maria Sampaio", "Maria Sanpaio"),
                    ("Maria Campos", "Maria Canpos"),
                    ("Maria Santi", "Maria Sante"),
                    ("Maria Cavalcanti", "Maria Cavalcante")):
                auto_v, caminho_v, peca_v = self._peca_sensivel(
                    tmp, auditor_nome.replace(" ", "_") + ".json",
                    "copiar codigo de desbloqueio interno")
                resultado = auto_v.promover(
                    peca_v["id"], teste_ok=True,
                    auditor=pessoa(auditor_nome, "p-x"),
                    criador=pessoa(criador_nome, "p-y"),
                    depois={"erros": 0}, aprovacao=aprovacao)
                self.assertFalse(resultado["promovida"],
                                 (auditor_nome, criador_nome))
                relida = json.loads(
                    caminho_v.read_text(encoding="utf-8"))[-1]
                self.assertEqual(relida["status"],
                                 "rascunho_sandbox")
            for auditor_nome, criador_nome in (
                    ("Maria Marino", "Maria Marini"),
                    ("Maria Rossi", "Maria Rosso"),
                    ("Maria Costa", "Maria Costi"),
                    ("Maria Fernandes", "Maria Fernande")):
                auto_d, caminho_d, peca_d = self._peca_sensivel(
                    tmp, auditor_nome.replace(" ", "_") + ".json",
                    "copiar codigo de desbloqueio interno")
                promovida = auto_d.promover(
                    peca_d["id"], teste_ok=True,
                    auditor=pessoa(auditor_nome, "p-x"),
                    criador=pessoa(criador_nome, "p-y"),
                    depois={"erros": 0}, aprovacao=aprovacao)
                self.assertTrue(promovida["promovida"], promovida)
                relida = json.loads(
                    caminho_d.read_text(encoding="utf-8"))[-1]
                self.assertEqual(relida["status"], "promovida")
                self.assertTrue(relida["aprovacao_registrada"])
            promovida = auto.promover(
                peca["id"], teste_ok=True, auditor=MARIA,
                criador=JOAO, depois={"erros": 0},
                aprovacao=aprovacao)
            self.assertTrue(promovida["promovida"], promovida)
            relida = json.loads(
                caminho.read_text(encoding="utf-8"))[-1]
            self.assertEqual(relida["status"], "promovida")
            self.assertTrue(relida["aprovacao_registrada"])

    def test_fila_viva_prioridade_sem_homologacao(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil",
                                 "funil")
            fila = [
                {"id": "i1", "tipo": "rotina",
                 "status": "sem telefone"},
                {"id": "i2", "tipo": "rotina",
                 "status": "sem backup"},
                {"id": "s1", "tipo": "rotina",
                 "status": "script sem homologacao"},
                {"id": "c1", "tipo": "museu_rotina"},
            ]
            wake = carregar_script(destino, "vigia_wake")
            primeira = wake.processar_eventos(
                fila + [dict(fila[2])], vistos=[], limite_lote=2,
                limite_eventos=100)
            self.assertTrue(primeira["acorda_agente"])
            self.assertEqual([e["id"] for e in primeira["lote"]],
                             ["s1", "i1"])
            estado_path = Path(tmp) / "wake-estado.json"
            estado_path.write_text(json.dumps(
                {"vistos": primeira["vistos"],
                 "lote": [e["id"] for e in primeira["lote"]]},
                ensure_ascii=False), encoding="utf-8")
            estado = json.loads(estado_path.read_text(
                encoding="utf-8"))
            self.assertEqual(estado["lote"], ["s1", "i1"])
            segunda = wake.processar_eventos(
                fila, vistos=estado["vistos"], limite_lote=2,
                limite_eventos=100)
            self.assertTrue(segunda["acorda_agente"])
            self.assertEqual([e["id"] for e in segunda["lote"]],
                             ["i2"])
            terceira = wake.processar_eventos(
                fila, vistos=segunda["vistos"], limite_lote=2,
                limite_eventos=100)
            self.assertFalse(terceira["acorda_agente"])
            self.assertTrue(terceira["silencio"])
            self.assertEqual(terceira["lote"], [])
            self.assertGreaterEqual(terceira["duplicados"], 4)

            mae_path = Path(tmp) / "mae-wake.json"
            mae = fabrica.Wake(limite_lote=2, limite_eventos=100,
                               custo_por_wake=1.0,
                               caminho_estado=mae_path)
            r1 = mae.processar(fila)
            self.assertTrue(r1["acorda_agente"])
            self.assertEqual([e["id"] for e in r1["lote"]],
                             ["s1", "i1"])
            self.assertEqual(r1["custo_deste_wake"], 1.0)
            self.assertEqual(r1["silencio_provado"], 1)
            gravado = json.loads(mae_path.read_text(
                encoding="utf-8"))
            self.assertEqual(gravado["wakes"], 1)
            self.assertEqual(len(gravado["pendentes"]), 1)
            mae2 = fabrica.Wake(limite_lote=2, limite_eventos=100,
                                custo_por_wake=1.0,
                                caminho_estado=mae_path)
            r2 = mae2.processar(fila)
            self.assertEqual([e["id"] for e in r2["lote"]], ["i2"])
            mae3 = fabrica.Wake(limite_lote=2, limite_eventos=100,
                                custo_por_wake=1.0,
                                caminho_estado=mae_path)
            r3 = mae3.processar(fila)
            self.assertFalse(r3["acorda_agente"])
            self.assertTrue(r3["silencio"])
            self.assertEqual(r3["custo_deste_wake"], 0)
            gravado = json.loads(mae_path.read_text(
                encoding="utf-8"))
            self.assertEqual(gravado["wakes"], 2)
            self.assertEqual(gravado["custo_total"], 2.0)
            self.assertEqual(gravado["pendentes"], [])


class QaManifestoVolta27Test(unittest.TestCase):
    def test_manifesto_bom_aprova_e_ruim_reprova_com_motivo(self):
        raiz = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil",
                                 "funil")
            bom = subprocess.run(
                [sys.executable, str(raiz / "qa_gate_molde.py"),
                 "--manifesto", str(destino / "manifesto.json")],
                capture_output=True, text=True)
            self.assertEqual(bom.returncode, 0,
                             bom.stdout + bom.stderr)
            ruim = subprocess.run(
                [sys.executable, str(raiz / "qa_gate_molde.py"),
                 "--manifesto",
                 str(raiz / "exemplos" / "agente-ruim.json")],
                capture_output=True, text=True)
            self.assertNotEqual(ruim.returncode, 0)
            self.assertTrue((ruim.stdout + ruim.stderr).strip())


class DocsVolta27Test(unittest.TestCase):
    def test_readme_e_lista_volta27_sem_declarar_completo(self):
        raiz = Path(__file__).resolve().parents[2]
        readme = (raiz / "README.md").read_text(encoding="utf-8")
        secao = " ".join(readme.split("Volta 27", 1)[1].split())
        for trecho in ("5 sim, 5 parcial, 0 nao",
                       "codigo de desbloqueio", "embalagem de granola",
                       "padrao de losangos", "variabilidade da mare",
                       "pressao da mangueira",
                       "velocidade do patinete", "padrao de chevron",
                       "script sem homologacao", "malformado vazio",
                       "resultado teste passou", "Sampaio", "Sanpaio",
                       "Marino", "Marini", "pixar.com", "marvel.com",
                       "espn.com", "hulu.com", "monday.com",
                       "clickup.com", "slack.com", "twitch.tv",
                       "roubo sem flagrante", "furto sem filmagem",
                       "fraude sem documento comprobatorio",
                       "tom hesitante", "linha ondulada",
                       "fundo acinzentado",
                       "falsificacao de documento",
                       "1562", "1634", "488", "495", "741"):
            self.assertIn(trecho, secao)
        maos = (raiz / "maos-p0" / "README.md").read_text(
            encoding="utf-8")
        for trecho in ("Volta 27", "741", "1634", "495",
                       "5 sim, 5 parcial"):
            self.assertIn(trecho, maos)
        lista = (raiz / "LISTA-MESTRA-VOLTA27-AUDITOR-"
                 "2026-12-18.md").read_text(encoding="utf-8")
        for trecho in ("5 sim, 5 parcial temporário, 0 não",
                       "741", "1634", "495"):
            self.assertIn(trecho, lista)


if __name__ == "__main__":
    unittest.main()
