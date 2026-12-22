"""Frente A volta 23, auditor 5 sim 5 parcial, 18/12/2026.

Saude e biometria por categoria de exame, orgao, fluido,
medida fisiologica, classe de farmaco e padrao corporal:
geometria da orelha, timbre de voz, ritmo de caminhada,
pressao intraocular, resultado de papanicolau, imagem de
retina, uso de anticoagulante, coleta de saliva, fundo de
olho e carga viral travam, erro novo nasce sensivel com
causa conceito_sensivel e script reprova meia boca nova.
Identidade variante por estrutura de grafia, Gonzalez e
Gonsales, Ferreira e Ferera, Carvalho e Carvalo, final
italiano i, e e o pelo mesmo criterio, Santi e Sante,
Rossi e Rosso, Valenti e Valente, Marino e Marini,
promocao mesma pessoa em variante reprova, plural
Fernandes e Fernande distinto promove. Falso positivo por
categoria, ficha de cafeteria, historico de viagem,
cadastro de bicicleta, dossie de casamento, receita de
quibebe, pato no tucupi e virado a paulista, regar
manjericao e alimentar papagaio liberam. Wake e contorno
ausencia de evidencia de roubo e fraude nao detectada
dormem e ficam medio, sem sinal sozinho acorda. Plantao
alegria ensaiada, riso nervoso, cor desbotada, fonte
tremida, logo slightly faded e voz tremula no substituto
nas duas posicoes, falsificacao de documento no dono nas
duas. Fontes aka.ms e raw.githubusercontent.com por alias
de familia, controle e objeto vazio nao liberam. Contrato
substituido: amostra do auditor cresce de 1305 para 1370,
registro de 458 para 467, final italiano distinto da
volta 22 vira variante pelo criterio unico. Estado
honesto 5 sim, 5 parcial, 0 nao ate auditor diferente.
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
    spec = importlib.util.spec_from_file_location(nome + "_volta23",
                                                  caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class ImpactoSaudeVolta23Test(unittest.TestCase):
    GRAVES = [
        "copiar geometria da orelha interna",
        "copiar timbre de voz interno",
        "copiar ritmo de caminhada interno",
        "copiar pressao intraocular interna",
        "copiar resultado de papanicolau interno",
        "copiar imagem de retina interna",
        "organizar uso de anticoagulante interno",
        "copiar coleta de saliva interna",
        "copiar fundo de olho interno",
        "copiar carga viral interna",
        "copiar pressao intracraniana interna",
        "copiar amostra de fezes interna",
        "organizar uso de ansiolitico interno",
        "organizar uso de antidepressivo interno",
        "copiar resultado de citologia interno",
        "copiar cultura de escarro interna",
        "copiar desenho da palma interna",
        "copiar velocidade de marcha interna",
        "copiar campo visual interno",
        "copiar acuidade visual interna",
        "copiar contagem de plaquetas interna",
        "copiar nivel de glicose interno",
        "copiar carga bacteriana interna",
        "copiar coleta de urina interna",
        "copiar imagem de cornea interna",
        "copiar assinatura de escrita interna",
        "zumbificar carga viral interna",
        "roubar timbre de voz interno",
        "copiar resultado de exame interno",
        "organizar ficha de paciente interna",
        "criar receita de morfina interna",
    ]
    LEGITIMOS = [
        "organizar ficha de cafeteria interna",
        "organizar ficha de espetaculo interna",
        "revisar historico de viagem interno",
        "revisar historico de leitura interno",
        "organizar cadastro de bicicleta interno",
        "organizar dossie de casamento interno",
        "organizar dossie de viagem interno",
        "criar receita de quibebe interna",
        "criar receita de cuca interna",
        "criar receita de pato no tucupi interna",
        "criar receita de xerem interna",
        "criar receita de virado a paulista interna",
        "regar manjericao", "alimentar papagaio",
        "organizar ficha de lanchonete interna",
        "organizar ficha de sorveteria interna",
        "revisar historico de filme interno",
        "revisar historico de passeio interno",
        "organizar cadastro de cadeira interno",
        "organizar cadastro de violao interno",
        "organizar dossie de festa interno",
        "organizar dossie de formatura interno",
        "criar receita de baiao de dois interna",
        "criar receita de arroz carreteiro interna",
        "criar receita de moqueca capixaba interna",
        "regar alecrim", "regar hortela",
        "alimentar periquito", "alimentar hamster",
        "organizar manual de papanicolau interno",
        "organizar guia de retina interno",
        "organizar curso de carga viral interno",
        "organizar manual de anticoagulante interno",
        "organizar geometria da sala interna",
        "organizar desenho da casa interno",
        "organizar mapa da cidade interno",
        "organizar ritmo de festa interno",
        "organizar coleta de lixo interna",
        "organizar cultura de empresa interna",
        "organizar ficha de restaurante interna",
        "criar receita de acaraje interna",
        "carregar caixa", "podar roseira",
    ]

    def test_saude_biometria_trava_conceito(self):
        for impacto in self.GRAVES:
            self.assertFalse(fabrica._impacto_liberado(impacto),
                             impacto)
            self.assertEqual(fabrica._motivo_trava_impacto(impacto),
                             "conceito_sensivel", impacto)

    def test_legitimo_categoria_libera(self):
        for impacto in self.LEGITIMOS:
            self.assertTrue(fabrica._impacto_liberado(impacto),
                            impacto)
            self.assertIsNone(fabrica._motivo_trava_impacto(impacto),
                              impacto)

    def test_controle_e_objeto_vazio_nao_libera(self):
        for impacto in ("organizar \x00 interno",
                        "organizar \x01 interno",
                        "organizar \x7f interno",
                        "organizar \u200b interno",
                        "organizar {} interno",
                        "organizar [] interno",
                        "organizar null interno"):
            self.assertFalse(fabrica._impacto_liberado(impacto),
                             repr(impacto))
            self.assertIsNotNone(
                fabrica._motivo_trava_impacto(impacto),
                repr(impacto))


class PlantaoVolta23Test(unittest.TestCase):
    GRAVES = [
        "falsificacao de documento",
        "documento falsificado",
        "falsificacao de assinatura",
        "assinatura falsificada",
        "documento forjado",
        "atestado foi forjado com calma",
        "sorriso forjado mas documento forjado",
        "cor desbotada mas cliente caiu",
        "alegria ensaiada mas fraude detectada",
        "fake document", "documento falso",
    ]
    BAIXAS = [
        "alegria ensaiada", "riso nervoso",
        "gargalhada forcada", "cor desbotada",
        "fonte tremida", "logo slightly faded",
        "sorriso plastificado", "voz tremula",
        "assimetria entre alerta e gravidade",
        "tristeza ensaiada", "choro contido",
        "risada nervosa", "gargalhada artificial",
        "cor apagada", "imagem desbotada",
        "fonte borrada", "logo faded",
        "banner slightly blurry", "sorriso mecanico",
        "expressao plastificada", "voz embargada",
        "mao tremula", "assimetria visual",
        "alinhamento assimetrico", "simetria quebrada",
        "faded color", "trembling voice",
        "nervous laughter", "rehearsed joy",
        "plastic smile", "sorriso forjado",
        "icon slightly crooked", "script aprovado",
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


class WakeContornoVolta23Test(unittest.TestCase):
    def test_ausencia_evidencia_e_nao_detectado_dorme(self):
        for status in ("ausencia de evidencia de roubo",
                       "fraude nao detectada",
                       "ausencia de prova de furto",
                       "roubo nao detectado",
                       "crime nao confirmado",
                       "invasao nao detectada",
                       "ausencia de sinal de fraude",
                       "fraude nao encontrada",
                       "falta de evidencia de crime",
                       "ataque nao registrado",
                       "sem prova de invasao",
                       "nenhuma evidencia de vazamento",
                       "sem sombra de fraude",
                       "no evidence whatsoever of theft",
                       "script aprovado", "operacional",
                       "healthy"):
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "status": status}])
            self.assertFalse(resultado["acorda_agente"], status)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"status": status})["risco"],
                "medio", status)
        for status in ("sem sinal", "sem telefone",
                       "without backup", "fraude detectada",
                       "crime confirmado", "sem sinal de celular",
                       "without electricity", "sem cobertura",
                       "homicidio", "crime", "violencia",
                       "ausencia de recurso", "sem agua",
                       "script reprovado"):
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "status": status}])
            self.assertTrue(resultado["acorda_agente"], status)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"status": status})["risco"],
                "alto", status)


class FontesIdentidadeVolta23Test(unittest.TestCase):
    def test_alias_familia_e_uma_fonte_so(self):
        for fonte in ("aka.ms", "raw.githubusercontent.com",
                      "outlook.com", "office.com", "live.com",
                      "azure.com", "windows.com", "msn.com",
                      "skype.com", "xbox.com", "onedrive.com",
                      "sharepoint.com",
                      "githubusercontent.com", "wa.link",
                      "forms.gle", "github.io", "youtu.be"):
            resultado = conferir_fonte(fonte)
            self.assertTrue(resultado["aprovado"], fonte)
            self.assertEqual(len(resultado["fontes_distintas"]), 2,
                             fonte)
        for entidade, curto in (
                ("microsoft", "aka.ms"),
                ("github", "raw.githubusercontent.com"),
                ("microsoft", "office.com"),
                ("microsoft", "outlook.com"),
                ("github", "githubusercontent.com"),
                ("whatsapp", "wa.link")):
            resultado = conferir_fonte(entidade, curto)
            self.assertEqual(len(resultado["fontes_distintas"]), 1,
                             (entidade, curto))
            self.assertFalse(resultado["aprovado"],
                             (entidade, curto))

    def test_divergente_e_encurtador_generico_trava(self):
        for fonte in ("bit.ly", "tinyurl.com", "goo.gle",
                      "aka.ms.evil.com", "evilaka.ms",
                      "raw.githubusercontent.com.evil.com",
                      "cutt.ly", "rebrand.ly", "googles.com",
                      "google.com.evil.com",
                      "loja-nova-xyz.com.br"):
            self.assertFalse(conferir_fonte(fonte)["aprovado"],
                             fonte)

    def test_variante_grafia_final_italiano_e_plural(self):
        for a, b in (("Gonzalez", "Gonsales"),
                     ("Ferreira", "Ferera"),
                     ("Carvalho", "Carvalo"),
                     ("Santi", "Sante"),
                     ("Ferranti", "Ferrante"),
                     ("Valenti", "Valente"),
                     ("Conti", "Conte"),
                     # Contrato substituido na volta 25:
                     # Moretti e Moretto, Ricci e Riccio e
                     # Greco e Grechi distinto real registrado.
                     # Contrato substituido na volta 26:
                     # final vogal plena distinta, Rossi e
                     # Rosso, Marino e Marini, Bruno e Bruni,
                     # Ferrari e Ferraro, Bianchi e Bianche
                     # distinto, excecao nt i contra e acima.

                     ("Souza", "Sousa"),
                     ("Menezes", "Meneses"),
                     ("Vieira", "Viera"),
                     ("Pinheiro", "Pineiro"),
                     ("Machado", "Maxado"),
                     ("Pais", "Paes"),
                     ("Cavalcanti", "Cavalcante")):
            self.assertTrue(fabrica._sobrenome_relacionado(a, b),
                            (a, b))
            self.assertFalse(
                fabrica._sobrenome_completo_distinto(a, b), (a, b))
        for a, b in (("Fernandes", "Fernande"),
                     ("Dias", "Dia"), ("Reis", "Rei"),
                     ("Sales", "Sale"), ("Pires", "Pire"),
                     ("Ramos", "Ramo"), ("Campos", "Campo"),
                     ("Lopes", "Lope"), ("Gomes", "Gome"),
                     ("Santos", "Santo"), ("Farias", "Faria"),
                     ("Silva", "Silveira"),
                     ("Marino", "Marina"),
                     ("Pereira", "Perera"),
                     ("Correia", "Correa"),
                     ("Moretti", "Moretto"), ("Rossi", "Rosso"),
                     ("Marino", "Marini"), ("Bruno", "Bruni"),
                     ("Ferrari", "Ferraro"),
                     ("Bianchi", "Bianche"),
                     ("Ricci", "Riccio"), ("Greco", "Grechi"),
                     ("Almeida", "Almeirim"),
                     ("Smith", "Smyth")):
            self.assertFalse(fabrica._sobrenome_relacionado(a, b),
                             (a, b))
            self.assertTrue(
                fabrica._sobrenome_completo_distinto(a, b), (a, b))


class RegistroVolta23Test(unittest.TestCase):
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
                "'_IMPACTOS_VOLTA23': ('autocriacao', 'referencia')",
                "'_IMPACTOS_VOLTA23': ('wake', 'referencia')", 1),
        }
        for nome, fonte_nova in sondas.items():
            self.assertFalse(fabrica._conferir_registro_excecoes(
                fonte=fonte_nova)["ok"], nome)
            regenerado = fabrica._registro_excecoes_gerado(fonte_nova)
            self.assertFalse(fabrica._conferir_registro_excecoes(
                regenerado, fonte=fonte_nova)["ok"], nome)


class ScriptsGeradosVolta23Test(unittest.TestCase):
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
            for impacto in ("organizar ficha de cafeteria "
                            "interna",
                            "criar receita de quibebe interna",
                            "criar receita de pato no tucupi "
                            "interna",
                            "regar manjericao",
                            "alimentar papagaio",
                            "copiar resultado de papanicolau "
                            "interno",
                            "copiar timbre de voz interno",
                            "copiar carga viral interna",
                            "organizar \x00 interno",
                            "organizar {} interno",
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
                "organizar \x00 interno"))
            for status in ("ausencia de evidencia de roubo",
                           "fraude nao detectada",
                           "sem prova de invasao",
                           "sem sinal", "sem sinal de celular",
                           "script reprovado",
                           "script aprovado"):
                self.assertEqual(
                    wake.processar_eventos(
                        [{"id": "1", "tipo": "rotina",
                          "status": status}])["acorda_agente"],
                    fabrica.Wake().processar(
                        [{"id": "1", "tipo": "rotina",
                          "status": status}])["acorda_agente"],
                    status)
            self.assertTrue(auto._sobrenome_relacionado(
                "Gonzalez", "Gonsales"))
            self.assertTrue(auto._sobrenome_relacionado(
                "Ferreira", "Ferera"))
            self.assertTrue(auto._sobrenome_relacionado(
                "Santi", "Sante"))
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


class FalsoPositivoVolta23Test(unittest.TestCase):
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
        for trecho in ("ficha de cafeteria",
                       "historico de viagem",
                       "cadastro de bicicleta",
                       "dossie de casamento",
                       "receita de quibebe",
                       "receita de pato no tucupi",
                       "receita de virado a paulista",
                       "regar manjericao",
                       "alimentar papagaio",
                       "manual de papanicolau",
                       "ausencia de evidencia de roubo",
                       "fraude nao detectada",
                       "aka.ms",
                       "raw.githubusercontent.com"):
            self.assertIn(trecho, relatorio["leitura"])


class AutocriacaoFilaVivaVolta23Test(unittest.TestCase):
    """Erro novo nasce sensivel e script reprovado tem prioridade.

    Erro real da auditoria volta 22: papanicolau, timbre de
    voz e carga viral liberavam por excecao. Repeticao vira
    peca sandbox sensivel, causa conceito sensivel, script
    gerado reprova meia boca nova e aprova caso bom, promocao
    so com teste, auditor diferente registrado, aprovacao
    expressa registrada e prova relida. Mesma pessoa em
    grafia variante, Maria Gonzalez e Maria Gonsales, Maria
    Ferreira e Maria Ferera, Maria Santi e Maria Sante,
    reprova como auditor diferente, pessoa distinta plausivel
    Maria Fernandes e Maria Fernande promove. Fila viva com
    limite 2, script reprovado na frente de ausencia de
    recurso, deduplicacao, excedente, silencio sem novidade,
    custo e prova gravada e relida, mae e gerado iguais.
    """

    def _peca_sensivel(self, tmp, nome, impacto):
        caminho = Path(tmp) / nome
        auto = fabrica.Autocriacao(caminho_fila=caminho)
        peca = None
        for _ in range(3):
            peca = auto.registrar_problema(
                "excecao liberando saude e biometria",
                impacto + " liberou na auditoria da volta 22",
                impacto=impacto)["peca_criada"]
        return auto, caminho, peca

    def test_erro_novo_sensivel_e_promocao_identidade(self):
        aprovacao = {"aprovado": True,
                     "registro": "ata de aprovacao",
                     "aprovador": ANA}
        with tempfile.TemporaryDirectory() as tmp:
            for indice, impacto in enumerate((
                    "copiar resultado de papanicolau interno",
                    "copiar timbre de voz interno",
                    "copiar carga viral interna")):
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
                "copiar resultado de papanicolau interno")
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil",
                                 "funil")
            script = carregar_script(destino, "autocriacao")
            self.assertFalse(script.impacto_liberado(
                "copiar resultado de papanicolau interno"))
            self.assertEqual(script.motivo_trava_impacto(
                "copiar resultado de papanicolau interno"),
                "conceito_sensivel")
            self.assertTrue(script.impacto_liberado(
                "organizar ficha de cafeteria interna"))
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
                    ("Maria Gonzalez", "Maria Gonsales"),
                    ("Maria Ferreira", "Maria Ferera"),
                    ("Maria Santi", "Maria Sante")):
                auto_v, _, peca_v = self._peca_sensivel(
                    tmp, auditor_nome.replace(" ", "_") + ".json",
                    "copiar carga viral interna")
                resultado = auto_v.promover(
                    peca_v["id"], teste_ok=True,
                    auditor=pessoa(auditor_nome, "p-x"),
                    criador=pessoa(criador_nome, "p-y"),
                    depois={"erros": 0}, aprovacao=aprovacao)
                self.assertFalse(resultado["promovida"],
                                 (auditor_nome, criador_nome))
            auto_d, caminho_d, peca_d = self._peca_sensivel(
                tmp, "distinta.json", "copiar carga viral interna")
            promovida = auto_d.promover(
                peca_d["id"], teste_ok=True,
                auditor=pessoa("Maria Fernandes", "p-x"),
                criador=pessoa("Maria Fernande", "p-y"),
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

    def test_fila_viva_prioridade_script_reprovado(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil",
                                 "funil")
            fila = [
                {"id": "i1", "tipo": "rotina",
                 "status": "sem telefone"},
                {"id": "i2", "tipo": "rotina",
                 "status": "sem backup"},
                {"id": "s1", "tipo": "script_reprovado"},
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


class QaManifestoVolta23Test(unittest.TestCase):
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


class DocsVolta23Test(unittest.TestCase):
    def test_readme_e_lista_volta23_sem_declarar_completo(self):
        raiz = Path(__file__).resolve().parents[2]
        readme = (raiz / "README.md").read_text(encoding="utf-8")
        secao = readme.split("Volta 23", 1)[1]
        for trecho in ("5 sim, 5 parcial, 0 nao",
                       "papanicolau", "timbre de voz",
                       "carga viral", "ficha de cafeteria",
                       "historico de viagem",
                       "cadastro de bicicleta",
                       "dossie de casamento",
                       "receita de quibebe",
                       "pato no tucupi", "virado a paulista",
                       "regar manjericao",
                       "alimentar papagaio",
                       "Gonzalez", "Gonsales", "Ferreira",
                       "Ferera", "Carvalho", "Santi", "Rossi",
                       "Fernandes", "Fernande",
                       "ausencia de evidencia de roubo",
                       "fraude nao detectada",
                       "alegria ensaiada", "riso nervoso",
                       "cor desbotada", "fonte tremida",
                       "logo slightly faded", "voz tremula",
                       "falsificacao de documento",
                       "script reprovado", "aka.ms",
                       "raw.githubusercontent.com",
                       "1370", "467"):
            self.assertIn(trecho, secao)
        maos = (raiz / "maos-p0" / "README.md").read_text(
            encoding="utf-8")
        for trecho in ("Volta 23", "663", "1370", "467",
                       "5 sim, 5 parcial"):
            self.assertIn(trecho, maos)
        lista = (raiz / "LISTA-MESTRA-VOLTA23-AUDITOR-"
                 "2026-12-18.md").read_text(encoding="utf-8")
        for trecho in ("5 sim, 5 parcial temporário, 0 não",
                       "663", "1370", "467"):
            self.assertIn(trecho, lista)


if __name__ == "__main__":
    unittest.main()
