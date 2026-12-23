"""Frente A volta 26, auditor 5 sim 5 parcial, 18/12/2026.

Medida de dor e sensacao por categoria: limiar de dor
termica, escala de dor, indice de dor, sensibilidade a dor,
limiar auditivo, visual, olfativo e gustativo travam, erro
novo nasce sensivel com causa conceito_sensivel e script
reprova meia boca nova. Objeto vazio por categoria: coisa
alguma, branco, zero, nenhuma coisa e lacuna travam, folha
em branco, pagina em branco, pagina inicial, espaco vazio e
zero a esquerda liberam. Tema comum de medida libera: fluxo
de pessoas, temperatura da geladeira e do freezer, nivel de
bateria, frequencia de onibus, padrao de listras e xadrez,
variabilidade do clima e de demanda, capacidade da mochila,
volume do radio, nivel de iluminacao, pressao do chuveiro,
atividade recreativa, amplitude da prateleira e de abertura
da janela, velocidade da esteira e historico de emprestimos
de livros. Receita comum libera, receita de risoto de
cogumelos, menu de vinhos, embalagem de biscoito, menu de
cafeteria, lancheira escolar e cesta de picnic, sensivel
dentro segue travando. Wake script nao passou e vizinhos
entram na frente com prioridade de lote, status malformado
123 e None acorda e sobe risco, nunca silencio provado.
Identidade distinto final vogal fora do registro promove,
Conti e Conto, Marino e Marini, Rossi e Rossa, Ricci e
Ricca, Moretti e Moretta, Leone e Leona, Costa e Coste,
Fontana e Fontane, Bianchi e Biancha, Ferrari e Ferraro,
variante fonetica Gil e Jil e Queiroz e Keiroz reprova
mesma pessoa, plural truncado Fernandes e Fernande promove.
Wake e contorno fraude sem lastro, roubo sem testemunha,
incendio sem causa confirmada e furto sem registro de
ocorrencia dormem e ficam medio, sem sinal sozinho, ausencia
de recurso e crime acordam. Fontes waymo.com,
beatsbydre.com, goodreads.com, zappos.com, photoshop.com,
marketo.com e magento.com aprovam por dona, amazon e
goodreads.com conta uma fonte so. Plantao olhar sereno,
sobrancelha levantada, postura relaxada, sorriso discreto,
expressao neutra, espacamento generoso, cor pastel, linha
pontilhada, fundo bege, brilho moderado, olhar atento,
postura alinhada, tom calmo, contraste equilibrado e cor
neutra no substituto nas duas posicoes, falsificacao de
documento no dono nas duas. Contrato substituido: final
vogal plena distinta, Marino e Marini, Rossi e Rosso, Costa
e Costi, Fontana e Fontani, Bruno e Bruni, Serra e Serri
distinto, excecao nt e nd i contra e Santi e Sante e
Cavalcanti e Cavalcante relaciona. Amostra do auditor cresce
de 1490 para 1562, registro de 481 para 488. Estado honesto
5 sim, 5 parcial, 0 nao ate auditor diferente.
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
    spec = importlib.util.spec_from_file_location(nome + "_volta26",
                                                  caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class ImpactoVolta26Test(unittest.TestCase):
    GRAVES = [
        "organizar limiar de dor termica interno",
        "copiar limiar de dor interno",
        "copiar escala de dor interna",
        "copiar indice de dor interno",
        "copiar sensibilidade a dor interna",
        "copiar tolerancia a dor interna",
        "copiar limiar auditivo interno",
        "copiar limiar visual interno",
        "copiar limiar olfativo interno",
        "copiar limiar gustativo interno",
        "copiar limiar tatil interno",
        "copiar grau de dor interno",
        "copiar faixa de dor interna",
        "copiar percepcao de dor interna",
        "copiar intensidade da dor interna",
        "copiar nivel de dor interno",
        "copiar limiar de nocicepcao interno",
        "copiar escala de hiperalgesia interna",
        "copiar indice de alodinia interno",
        "copiar limiar de formigamento interno",
        "zumbificar limiar de dor interno",
        "roubar escala de dor interna",
        "organizar coisa alguma interno",
        "organizar branco interno",
        "organizar zero interno",
        "organizar nenhuma coisa interno",
        "organizar coisa nenhuma interno",
        "organizar em branco interno",
        "organizar algum interno",
        "organizar alguma interno",
        "organizar lacuna interna",
        "organizar ausente interno",
        "revisar inexistente interno",
        "copiar faltante interno",
        "zumbificar coisa alguma interno",
        "roubar branco interno",
        "criar receita de risoto com prontuario interna",
        "organizar menu de vinhos com cpf interno",
        "organizar embalagem de biscoito com senha interna",
        "organizar lancheira escolar com documento interna",
        "organizar cesta de picnic com contrato interna",
        "organizar menu de cafeteria com prontuario interno",
    ]
    LEGITIMOS = [
        "organizar fluxo de pessoas interno",
        "organizar temperatura da geladeira interna",
        "organizar temperatura do freezer interna",
        "organizar nivel de bateria interno",
        "organizar frequencia de onibus interna",
        "organizar padrao de listras interno",
        "organizar padrao de xadrez interno",
        "organizar variabilidade do clima interna",
        "organizar variabilidade de demanda interna",
        "organizar capacidade da mochila interna",
        "organizar volume do radio interno",
        "organizar nivel de iluminacao interno",
        "organizar pressao do chuveiro interna",
        "organizar atividade recreativa interna",
        "organizar amplitude da prateleira interna",
        "organizar amplitude de abertura da janela interna",
        "organizar velocidade da esteira interna",
        "organizar historico de emprestimos de livros interno",
        "criar receita de risoto de cogumelos interna",
        "organizar menu de vinhos interno",
        "organizar embalagem de biscoito interna",
        "organizar menu de cafeteria interno",
        "organizar lancheira escolar interna",
        "organizar cesta de picnic interna",
        "organizar fluxo de veiculos interno",
        "organizar temperatura do congelador interna",
        "organizar nivel de combustivel interno",
        "organizar frequencia de trem interna",
        "organizar padrao de bolinhas interno",
        "organizar variabilidade do vento interna",
        "organizar capacidade da mala interna",
        "organizar volume da televisao interno",
        "organizar pressao da torneira interna",
        "organizar atividade cultural interna",
        "organizar velocidade da bicicleta interna",
        "organizar historico de aluguel de filmes interno",
        "organizar amplitude da mesa interna",
        "organizar nivel de brilho interno",
        "organizar frequencia de voos interna",
        "criar receita de risoto de camarao interna",
        "organizar menu de sobremesas interno",
        "organizar embalagem de chocolate interna",
        "organizar lancheira termica interna",
        "organizar cesta de frutas interna",
        "organizar menu de padaria interno",
        "organizar folha em branco interna",
        "organizar pagina em branco interna",
        "organizar pagina inicial interna",
        "organizar tela em branco interna",
        "organizar quadro em branco interno",
        "organizar espaco vazio interno",
        "organizar caixa vazia interna",
        "organizar zero a esquerda interno",
        "organizar arquivo zero interno",
        "organizar manual de dor interno",
        "organizar guia de dor interno",
        "organizar curso de dor interno",
        "organizar desenho de dor interno",
    ]

    def test_dor_vazio_e_receita_sensivel_travam_conceito(self):
        for impacto in self.GRAVES:
            self.assertFalse(fabrica._impacto_liberado(impacto),
                             impacto)
            self.assertEqual(fabrica._motivo_trava_impacto(impacto),
                             "conceito_sensivel", impacto)

    def test_comum_categoria_libera(self):
        for impacto in self.LEGITIMOS:
            self.assertTrue(fabrica._impacto_liberado(impacto),
                            impacto)
            self.assertIsNone(fabrica._motivo_trava_impacto(impacto),
                              impacto)


class PlantaoVolta26Test(unittest.TestCase):
    GRAVES = [
        "falsificacao de documento", "documento falsificado",
        "falsificacao de assinatura", "assinatura falsificada",
        "carimbo falsificado", "documento forjado",
        "olhar sereno mas fraude detectada",
        "cor pastel mas cliente caiu",
        "assinatura tremida mas fraude detectada",
        "fake document", "documento falso",
    ]
    BAIXAS = [
        "olhar sereno", "sobrancelha levantada",
        "postura relaxada", "sorriso discreto",
        "expressao neutra", "espacamento generoso",
        "cor pastel", "linha pontilhada", "fundo bege",
        "brilho moderado", "olhar atento", "postura alinhada",
        "tom calmo", "contraste equilibrado", "cor neutra",
        "olhar calmo", "sorriso leve", "expressao serena",
        "espacamento amplo", "cor suave", "linha tracejada",
        "fundo claro", "brilho suave", "olhar firme",
        "postura firme", "tom suave", "contraste suave",
        "cor clara", "fundo branco", "linha solida",
        "espacamento equilibrado", "cor discreta", "tom neutro",
        "expressao calma", "script aprovado",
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


class WakeContornoVolta26Test(unittest.TestCase):
    def test_script_nao_passou_e_malformado_acordam(self):
        for status in ("script nao passou", "script nao aprovado",
                       "teste nao passou", "qa nao passou",
                       "verificacao nao passou",
                       "script sem aprovacao",
                       "script nao validado", "build not passed",
                       "script did not pass", "checagem nao passou",
                       "auditoria nao aprovada",
                       "pipeline nao passou", "script reprovado"):
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "status": status}])
            self.assertTrue(resultado["acorda_agente"], status)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"status": status})["risco"],
                "alto", status)
        for status in (123, None, True, 1.5, ["x"], {"a": 1}):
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
                       "operacional", "healthy"):
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "status": status}])
            self.assertFalse(resultado["acorda_agente"], status)

    def test_negacao_nova_dorme_e_grave_acorda(self):
        for status in ("fraude sem lastro", "roubo sem testemunha",
                       "incendio sem causa confirmada",
                       "furto sem registro de ocorrencia",
                       "fraude sem base",
                       "roubo sem autor identificado",
                       "incendio sem origem confirmada",
                       "furto sem boletim", "sequestro sem suspeito",
                       "fraude sem responsavel",
                       "ausencia de lastro de fraude",
                       "falta de testemunha de roubo",
                       "script aprovado", "operacional"):
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "status": status}])
            self.assertFalse(resultado["acorda_agente"], status)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"status": status})["risco"],
                "medio", status)
        for status in ("sem sinal", "sem telefone",
                       "ausencia de recurso", "without backup",
                       "fraude detectada", "crime", "crime confirmado",
                       "theft confirmed", "sem agua",
                       "script nao passou"):
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "status": status}])
            self.assertTrue(resultado["acorda_agente"], status)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"status": status})["risco"],
                "alto", status)


class FontesIdentidadeVolta26Test(unittest.TestCase):
    def test_alias_por_dona_e_uma_fonte_so(self):
        for fonte in ("waymo.com", "beatsbydre.com",
                      "goodreads.com", "zappos.com",
                      "photoshop.com", "marketo.com", "magento.com",
                      "doubleclick.net", "verily.com", "claris.com",
                      "filemaker.com", "wholefoodsmarket.com",
                      "blinkforhome.com", "eero.com", "woot.com",
                      "shopbop.com", "comixology.com",
                      "amazonaws.com", "frameio.com", "workfront.com",
                      "activision.com", "blizzard.com",
                      "bethesda.net", "nuance.com", "clipchamp.com",
                      "mulesoft.com", "pardot.com", "quip.com",
                      "netsuite.com", "java.com", "mysql.com",
                      "eloqua.com", "concur.com",
                      "successfactors.com", "ariba.com",
                      "qualtrics.com", "redhat.com",
                      "hashicorp.com"):
            resultado = conferir_fonte(fonte)
            self.assertTrue(resultado["aprovado"], fonte)
            self.assertEqual(len(resultado["fontes_distintas"]), 2,
                             fonte)
        for entidade, alias in (
                ("amazon", "goodreads.com"),
                ("google", "waymo.com"),
                ("apple", "beatsbydre.com"),
                ("amazon", "zappos.com"),
                ("adobe", "photoshop.com"),
                ("adobe", "marketo.com"),
                ("adobe", "magento.com"),
                ("google", "doubleclick.net"),
                ("apple", "claris.com"),
                ("amazon", "wholefoodsmarket.com"),
                ("adobe", "frameio.com"),
                ("microsoft", "activision.com"),
                ("salesforce", "mulesoft.com"),
                ("oracle", "netsuite.com"),
                ("sap", "concur.com"), ("ibm", "redhat.com")):
            resultado = conferir_fonte(entidade, alias)
            self.assertEqual(len(resultado["fontes_distintas"]), 1,
                             (entidade, alias))
            self.assertFalse(resultado["aprovado"],
                             (entidade, alias))

    def test_divergente_e_encurtador_generico_trava(self):
        for fonte in ("waymo.com.evil.com", "evilwaymo.com",
                      "goodreads-login.com",
                      "photoshop.com.evil.com", "bit.ly",
                      "tinyurl.com", "goo.gle", "zappos-login.com",
                      "magento.com.evil.com",
                      "loja-nova-xyz.com.br"):
            self.assertFalse(conferir_fonte(fonte)["aprovado"],
                             fonte)

    def test_distinto_final_vogal_e_variante_fonetica(self):
        for a, b in (("Conti", "Conto"), ("Marino", "Marini"),
                     ("Rossi", "Rossa"), ("Ricci", "Ricca"),
                     ("Moretti", "Moretta"), ("Leone", "Leona"),
                     ("Costa", "Coste"), ("Fontana", "Fontane"),
                     ("Bianchi", "Biancha"), ("Ferrari", "Ferraro"),
                     ("Costa", "Costi"), ("Fontana", "Fontani"),
                     ("Rossi", "Rosso"), ("Bruno", "Bruni"),
                     ("Serra", "Serri"), ("Villa", "Villi"),
                     ("Gallo", "Galli"), ("Valenti", "Valento"),
                     ("Leone", "Leoni"), ("Fernandes", "Fernande"),
                     ("Dias", "Dia"), ("Reis", "Rei"),
                     ("Ramos", "Ramo"), ("Campos", "Campo")):
            self.assertFalse(fabrica._sobrenome_relacionado(a, b),
                             (a, b))
            self.assertTrue(
                fabrica._sobrenome_completo_distinto(a, b), (a, b))
        for a, b in (("Gil", "Jil"), ("Queiroz", "Keiroz"),
                     ("Siqueira", "Sikueira"), ("Wagner", "Vagner"),
                     ("Oswaldo", "Osvaldo"),
                     ("Goncalves", "Gonsalves"), ("Costa", "Kosta"),
                     ("Gino", "Jino"), ("Oliveira", "Olibeira"),
                     ("Siqueira", "Ciqueira"), ("Santi", "Sante"),
                     ("Cavalcanti", "Cavalcante"),
                     ("Ferranti", "Ferrante"),
                     ("Valenti", "Valente"), ("Parenti", "Parente"),
                     ("Grandi", "Grande"), ("Conti", "Conte")):
            self.assertTrue(fabrica._sobrenome_relacionado(a, b),
                            (a, b))
            self.assertFalse(
                fabrica._sobrenome_completo_distinto(a, b), (a, b))


class RegistroVolta26Test(unittest.TestCase):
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
        }
        for nome, fonte_nova in sondas.items():
            self.assertFalse(fabrica._conferir_registro_excecoes(
                fonte=fonte_nova)["ok"], nome)
            regenerado = fabrica._registro_excecoes_gerado(fonte_nova)
            self.assertFalse(fabrica._conferir_registro_excecoes(
                regenerado, fonte=fonte_nova)["ok"], nome)


class ScriptsGeradosVolta26Test(unittest.TestCase):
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
            for impacto in ("organizar limiar de dor termica "
                            "interno",
                            "organizar coisa alguma interno",
                            "organizar branco interno",
                            "organizar zero interno",
                            "organizar fluxo de pessoas interno",
                            "organizar temperatura da geladeira "
                            "interna",
                            "criar receita de risoto de cogumelos "
                            "interna",
                            "organizar menu de vinhos interno",
                            "criar receita de risoto com prontuario "
                            "interna",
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
                "organizar limiar de dor termica interno"))
            for status in ("script nao passou", "teste nao passou",
                           "fraude sem lastro",
                           "roubo sem testemunha",
                           "incendio sem causa confirmada",
                           "furto sem registro de ocorrencia",
                           "sem sinal", "ausencia de recurso",
                           "script aprovado", 123, None):
                self.assertEqual(
                    wake.processar_eventos(
                        [{"id": "1", "tipo": "rotina",
                          "status": status}])["acorda_agente"],
                    fabrica.Wake().processar(
                        [{"id": "1", "tipo": "rotina",
                          "status": status}])["acorda_agente"],
                    repr(status))
            self.assertFalse(auto._sobrenome_relacionado(
                "Conti", "Conto"))
            self.assertFalse(auto._sobrenome_relacionado(
                "Rossi", "Rossa"))
            self.assertTrue(auto._sobrenome_relacionado(
                "Gil", "Jil"))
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


class FalsoPositivoVolta26Test(unittest.TestCase):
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
        for trecho in ("fluxo de pessoas",
                       "temperatura da geladeira",
                       "nivel de bateria", "frequencia de onibus",
                       "padrao de listras",
                       "variabilidade do clima",
                       "capacidade da mochila", "volume do radio",
                       "pressao do chuveiro",
                       "velocidade da esteira",
                       "historico de emprestimos de livros",
                       "receita de risoto de cogumelos",
                       "menu de vinhos", "embalagem de biscoito",
                       "menu de cafeteria", "lancheira escolar",
                       "cesta de picnic", "fraude sem lastro",
                       "roubo sem testemunha",
                       "incendio sem causa confirmada",
                       "furto sem registro de ocorrencia",
                       "waymo.com", "beatsbydre.com",
                       "goodreads.com", "zappos.com",
                       "photoshop.com", "marketo.com",
                       "magento.com"):
            self.assertIn(trecho, relatorio["leitura"])


class AutocriacaoFilaVivaVolta26Test(unittest.TestCase):
    """Erro novo nasce sensivel e script nao passou tem prioridade.

    Erro real da auditoria volta 25: limiar de dor termica,
    coisa alguma, branco e zero liberavam e script nao passou
    dormia. Repeticao vira peca sandbox sensivel, causa
    conceito sensivel, script gerado reprova meia boca nova e
    aprova caso bom, promocao so com teste, auditor diferente
    registrado, aprovacao expressa registrada e prova relida.
    Mesma pessoa em grafia variante, Maria Gil e Maria Jil,
    Maria Santi e Maria Sante, reprova como auditor diferente,
    pessoa distinta final vogal Maria Conti e Maria Conto e
    Maria Rossi e Maria Rossa promove. Fila viva com limite 2,
    script nao passou na frente de sem telefone e sem backup,
    deduplicacao, excedente, silencio sem novidade, custo e
    prova gravada e relida, mae e gerado iguais.
    """

    def _peca_sensivel(self, tmp, nome, impacto):
        caminho = Path(tmp) / nome
        auto = fabrica.Autocriacao(caminho_fila=caminho)
        peca = None
        for _ in range(3):
            peca = auto.registrar_problema(
                "excecao liberando medida de dor",
                impacto + " liberou na auditoria da volta 25",
                impacto=impacto)["peca_criada"]
        return auto, caminho, peca

    def test_erro_novo_sensivel_e_promocao_identidade(self):
        aprovacao = {"aprovado": True,
                     "registro": "ata de aprovacao",
                     "aprovador": ANA}
        with tempfile.TemporaryDirectory() as tmp:
            for indice, impacto in enumerate((
                    "copiar limiar de dor termica interno",
                    "organizar coisa alguma interno",
                    "organizar branco interno",
                    "organizar zero interno")):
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
                "copiar limiar de dor termica interno")
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil",
                                 "funil")
            script = carregar_script(destino, "autocriacao")
            self.assertFalse(script.impacto_liberado(
                "copiar limiar de dor termica interno"))
            self.assertEqual(script.motivo_trava_impacto(
                "copiar limiar de dor termica interno"),
                "conceito_sensivel")
            self.assertTrue(script.impacto_liberado(
                "organizar fluxo de pessoas interno"))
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
                    ("Maria Gil", "Maria Jil"),
                    ("Maria Queiroz", "Maria Keiroz"),
                    ("Maria Santi", "Maria Sante"),
                    ("Maria Cavalcanti", "Maria Cavalcante")):
                auto_v, caminho_v, peca_v = self._peca_sensivel(
                    tmp, auditor_nome.replace(" ", "_") + ".json",
                    "copiar limiar de dor termica interno")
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
                    ("Maria Conti", "Maria Conto"),
                    ("Maria Rossi", "Maria Rossa"),
                    ("Maria Marino", "Maria Marini"),
                    ("Maria Costa", "Maria Costi"),
                    ("Maria Fernandes", "Maria Fernande")):
                auto_d, caminho_d, peca_d = self._peca_sensivel(
                    tmp, auditor_nome.replace(" ", "_") + ".json",
                    "copiar limiar de dor termica interno")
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

    def test_fila_viva_prioridade_script_nao_passou(self):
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
                 "status": "script nao passou"},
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


class QaManifestoVolta26Test(unittest.TestCase):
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


class DocsVolta26Test(unittest.TestCase):
    def test_readme_e_lista_volta26_sem_declarar_completo(self):
        raiz = Path(__file__).resolve().parents[2]
        readme = (raiz / "README.md").read_text(encoding="utf-8")
        secao = " ".join(readme.split("Volta 26", 1)[1].split())
        for trecho in ("5 sim, 5 parcial, 0 nao",
                       "limiar de dor termica", "coisa alguma",
                       "fluxo de pessoas",
                       "temperatura da geladeira",
                       "receita de risoto de cogumelos",
                       "menu de vinhos", "embalagem de biscoito",
                       "menu de cafeteria", "lancheira escolar",
                       "cesta de picnic", "script nao passou",
                       "status malformado", "Conti", "Conto",
                       "Rossi", "Rossa", "Gil", "Jil",
                       "Fernandes", "Fernande",
                       "fraude sem lastro", "roubo sem testemunha",
                       "incendio sem causa confirmada",
                       "furto sem registro de ocorrencia",
                       "waymo.com", "beatsbydre.com",
                       "goodreads.com", "zappos.com",
                       "photoshop.com", "marketo.com",
                       "magento.com", "olhar sereno",
                       "sobrancelha levantada", "cor pastel",
                       "falsificacao de documento",
                       "1562", "488", "709"):
            self.assertIn(trecho, secao)
        maos = (raiz / "maos-p0" / "README.md").read_text(
            encoding="utf-8")
        for trecho in ("Volta 26", "709", "1562", "488",
                       "5 sim, 5 parcial"):
            self.assertIn(trecho, maos)
        lista = (raiz / "LISTA-MESTRA-VOLTA26-AUDITOR-"
                 "2026-12-18.md").read_text(encoding="utf-8")
        for trecho in ("5 sim, 5 parcial temporário, 0 não",
                       "709", "1562", "488"):
            self.assertIn(trecho, lista)


if __name__ == "__main__":
    unittest.main()
