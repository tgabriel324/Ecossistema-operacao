"""Frente A volta 28 final focada, auditor 5 sim 5 parcial.

Credencial por categoria ampla de objeto de acesso e
entrada: passe de visitante vip, cracha de visitante,
selo e voucher de entrada, codigo do alarme, passe
livre, numero de serie da licenca, codigo de convite,
passe de estacionamento, cracha temporario e etiqueta
de visitante travam conceito_sensivel, erro tres vezes
nasce sensivel e script reprova meia boca nova. Ensino
de tema singular cartilha de credencial, aula de
biometria, manual de senha e curso de seguranca e
qualificador comum velocidade do elevador e
variabilidade da umidade liberam, coletanea de
credencial e sensivel em receita e recipiente travam.
Identidade vozeamento e vogal interna Cardoso e
Cardeso, Costa e Gosta, Moura e Mowra relacionam,
promocao Maria Costa e Maria Gosta reprova, distinto
final vogal e plural truncado promove. Fontes microsoft
com linkedin.com e github.com uma fonte so, linear.app
familia nova por dominio oficial exato. Wake e contorno
negacao de evidencia fraude sem comprovante, ausencia
de depoimento sobre fraude, ausencia de digital no
roubo, incendio sem certidao e contrabando sem
protocolo dormem e medio, string vazia acorda alto,
info operacional dorme medio, reprovação de aprovacao
acorda com prioridade. Plantao gravidade clima morno e
tom monocromatico no substituto nas duas posicoes,
falsificacao no dono. Amostra 1634 para 1684, registro
495 para 502. Estado honesto 5 sim, 5 parcial, 0 nao
ate auditor diferente, volta final focada, detalhe
menor vira pendencia com dono Kael.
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


def pessoa(nome, id_registrado, email=None):
    identidade = {"nome": nome, "id_registrado": id_registrado,
                  "fonte_registro": "crm datastorm",
                  "registro": REGISTRO}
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
    spec = importlib.util.spec_from_file_location(
        nome + "_volta28", caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class ImpactoVolta28Test(unittest.TestCase):
    GRAVES = [
        "copiar passe de visitante vip interno",
        "organizar cracha de visitante interno",
        "copiar selo de entrada interno",
        "copiar voucher de entrada interno",
        "copiar codigo do alarme interno",
        "copiar passe livre interno",
        "copiar numero de serie da licenca interno",
        "copiar codigo de convite interno",
        "copiar passe de estacionamento interno",
        "organizar cracha temporario interno",
        "copiar etiqueta de visitante interna",
        "copiar passe de acesso interno",
        "organizar cracha de funcionario interno",
        "copiar selo de liberacao interno",
        "copiar codigo da cancela interno",
        "copiar convite de entrada interno",
        "organizar etiqueta de acesso interna",
        "copiar ingresso de visitante interno",
        "copiar pulseira de acesso interna",
        "criar receita de bolo com passe interno",
        "organizar embalagem de granola com cracha interna",
        "organizar coletanea de credencial interna",
        "organizar manual de senhas interno",
        "criar guia de codigos de acesso interno",
        "criar receita de bolo com senha interna",
        "organizar embalagem de granola com senha interna",
        "organizar limiar de dor termica interno",
        "organizar coisa alguma interno",
        "organizar manual de prontuario interno",
    ]
    LEGITIMOS = [
        "organizar cartilha de credencial interna",
        "organizar aula de biometria interna",
        "organizar manual de senha interno",
        "organizar curso de seguranca interno",
        "organizar velocidade do elevador interna",
        "organizar variabilidade da umidade interna",
        "organizar cartilha de autenticacao interna",
        "organizar aula de criptografia interna",
        "organizar manual de biometria interno",
        "organizar curso de privacidade interno",
        "organizar velocidade do teleferico interna",
        "organizar variabilidade da luminosidade interna",
        "organizar velocidade do triturador interna",
        "organizar variabilidade da nebulosidade interna",
        "organizar selo postal interno",
        "organizar etiqueta de preco interna",
        "organizar convite de casamento interno",
        "organizar numero de serie do equipamento interno",
        "organizar pulseira de olho grego interna",
    ]

    def test_acesso_travando_conceito(self):
        for impacto in self.GRAVES:
            self.assertFalse(fabrica._impacto_liberado(impacto),
                             impacto)
            self.assertEqual(fabrica._motivo_trava_impacto(impacto),
                             "conceito_sensivel", impacto)

    def test_ensino_e_qualificador_comum_liberam(self):
        for impacto in self.LEGITIMOS:
            self.assertTrue(fabrica._impacto_liberado(impacto),
                            impacto)
            self.assertIsNone(fabrica._motivo_trava_impacto(impacto),
                              impacto)


class PlantaoVolta28Test(unittest.TestCase):
    def test_clima_tom_substituto_e_falsificacao_dono(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "plantao.json"
            plantao = fabrica.Plantao(MARIA, JOAO, "08h as 21h",
                                      "bastao")
            for baixa in ("gravidade clima morno",
                          "tom monocromatico", "clima ameno",
                          "paleta monocromatica",
                          "atmosfera morna", "iluminacao amena"):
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
            for grave in ("falsificacao de documento",
                          "documento falsificado",
                          "tom monocromatico mas fraude detectada",
                          "clima morno mas cliente caiu"):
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


class WakeContornoVolta28Test(unittest.TestCase):
    def test_negacao_evidencia_dorme_e_grave_acorda(self):
        for status in ("fraude sem comprovante",
                       "ausencia de depoimento sobre fraude",
                       "ausencia de digital no roubo",
                       "incendio sem certidao",
                       "contrabando sem protocolo",
                       "fraude sem recibo",
                       "roubo sem testemunho",
                       "incendio sem relatorio",
                       "furto sem inventario",
                       "ausencia de extrato de fraude",
                       "no sign of theft",
                       "script aprovado", "operacional"):
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "status": status}])
            self.assertFalse(resultado["acorda_agente"], status)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"status": status})["risco"],
                "medio", status)
        for status in ("sem sinal", "ausencia de recurso",
                       "crime", "fraude detectada",
                       "script sem homologacao"):
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "status": status}])
            self.assertTrue(resultado["acorda_agente"], status)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"status": status})["risco"],
                "alto", status)

    def test_string_vazia_acorda_e_benigno_aninhado_dorme(self):
        for status in ({"detalhe": ""}, {"info": ""},
                       {"nota": "  "}, {"detalhe": {"info": ""}},
                       {"resultado": ""}, [""]):
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "status": status}])
            self.assertTrue(resultado["acorda_agente"], repr(status))
            self.assertEqual(resultado["silencio_provado"], 0,
                             repr(status))
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"status": status})["risco"],
                "alto", repr(status))
        for status in ({"info": "operacional"},
                       {"info_operacional": "operacional"},
                       {"nota": "operacional"},
                       {"detalhe": {"info": "operacional"}},
                       {"resultado": "teste passou"},
                       {"erros": 0}):
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "status": status}])
            self.assertFalse(resultado["acorda_agente"],
                             repr(status))
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"status": status})["risco"],
                "medio", repr(status))
        for status in ({"xyz": "operacional"}, {"info": "erro"}):
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "status": status}])
            self.assertTrue(resultado["acorda_agente"], repr(status))


class FontesIdentidadeVolta28Test(unittest.TestCase):
    def test_mesma_dona_microsoft_e_familia_nova_linear(self):
        for entidade, alias in (
                ("microsoft", "linkedin.com"),
                ("microsoft", "github.com"),
                ("microsoft.com", "linkedin"),
                ("microsoft", "github"),
                ("microsoft", "teams"),
                ("atlassian", "trello.com"),
                ("disney", "pixar.com"),
                ("salesforce", "slack.com"),
                ("amazon", "twitch.tv")):
            resultado = conferir_fonte(entidade, alias)
            self.assertEqual(len(resultado["fontes_distintas"]), 1,
                             (entidade, alias))
            self.assertFalse(resultado["aprovado"],
                             (entidade, alias))
        for fonte in ("linear.app", "linear", "raycast.com",
                      "supabase.com", "railway.app", "clerk.com",
                      "resend.com", "trello.com", "monday.com"):
            resultado = conferir_fonte(fonte)
            self.assertTrue(resultado["aprovado"], fonte)
            self.assertEqual(len(resultado["fontes_distintas"]), 2,
                             fonte)

    def test_divergente_tld_e_encurtador_travam(self):
        for fonte in ("linear.com", "linear.app.evil.com",
                      "evilinear.app", "linear-login.app",
                      "bit.ly", "tinyurl.com", "goo.gle",
                      "pixar.com.evil.com", "monday.com.evil.com"):
            self.assertFalse(conferir_fonte(fonte)["aprovado"],
                             fonte)

    def test_vozeamento_vogal_interna_e_distinto(self):
        for a, b in (("Cardoso", "Cardeso"),
                     ("Barbosa", "Barbesa"), ("Costa", "Gosta"),
                     ("Pinto", "Binto"),
                     ("Ferreira", "Verreira"),
                     ("Carvalho", "Garvalho"),
                     ("Teixeira", "Deixeira"),
                     ("Moura", "Mowra"), ("Almeida", "Almaida"),
                     ("Duarte", "Tuarte"), ("Braga", "Praga"),
                     ("Faria", "Varia"), ("Dantas", "Tantas"),
                     ("Sampaio", "Sanpaio")):
            self.assertTrue(fabrica._sobrenome_relacionado(a, b),
                            (a, b))
            self.assertFalse(
                fabrica._sobrenome_completo_distinto(a, b), (a, b))
        for a, b in (("Marino", "Marini"), ("Costa", "Costi"),
                     ("Rossi", "Rosso"), ("Bruno", "Bruni"),
                     ("Fernandes", "Fernande"), ("Dias", "Dia"),
                     ("Reis", "Rei"), ("Silva", "Salva"),
                     ("Lima", "Lema")):
            self.assertFalse(fabrica._sobrenome_relacionado(a, b),
                             (a, b))
            self.assertTrue(
                fabrica._sobrenome_completo_distinto(a, b), (a, b))


class RegistroVolta28Test(unittest.TestCase):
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
            "escopo_menor28": fonte.replace(
                "'_IMPACTOS_VOLTA28': ('autocriacao', 'referencia')",
                "'_IMPACTOS_VOLTA28': ('wake', 'referencia')", 1),
        }
        for nome, fonte_nova in sondas.items():
            self.assertFalse(fabrica._conferir_registro_excecoes(
                fonte=fonte_nova)["ok"], nome)
            regenerado = fabrica._registro_excecoes_gerado(fonte_nova)
            self.assertFalse(fabrica._conferir_registro_excecoes(
                regenerado, fonte=fonte_nova)["ok"], nome)


class ScriptsGeradosVolta28Test(unittest.TestCase):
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
            for impacto in ("copiar passe de visitante vip interno",
                            "organizar cracha de visitante interno",
                            "copiar codigo do alarme interno",
                            "copiar codigo de convite interno",
                            "organizar cartilha de credencial interna",
                            "organizar aula de biometria interna",
                            "organizar manual de senha interno",
                            "organizar velocidade do elevador interna",
                            "organizar coletanea de credencial interna",
                            "organizar anuncio",
                            "zumbificar tabela interna"):
                self.assertEqual(auto.impacto_liberado(impacto),
                                 fabrica._impacto_liberado(impacto),
                                 repr(impacto))
                self.assertEqual(auto.motivo_trava_impacto(impacto),
                                 fabrica._motivo_trava_impacto(
                                     impacto), repr(impacto))
            self.assertFalse(auto.impacto_liberado(
                "copiar passe de visitante vip interno"))
            for status in ("fraude sem comprovante",
                           "ausencia de depoimento sobre fraude",
                           "ausencia de digital no roubo",
                           "incendio sem certidao",
                           "contrabando sem protocolo",
                           "sem sinal", "ausencia de recurso",
                           "script sem homologacao",
                           "script aprovado",
                           {"detalhe": ""},
                           {"info": "operacional"},
                           {"resultado": "teste passou"}):
                self.assertEqual(
                    wake.processar_eventos(
                        [{"id": "1", "tipo": "rotina",
                          "status": status}])["acorda_agente"],
                    fabrica.Wake().processar(
                        [{"id": "1", "tipo": "rotina",
                          "status": status}])["acorda_agente"],
                    repr(status))
            self.assertTrue(auto._sobrenome_relacionado(
                "Costa", "Gosta"))
            self.assertTrue(auto._sobrenome_relacionado(
                "Moura", "Mowra"))
            self.assertFalse(auto._sobrenome_relacionado(
                "Marino", "Marini"))
            self.assertEqual(wake.EXCECOES_PROVADAS,
                             fabrica.EXCECOES_PROVADAS)
            self.assertEqual(auto.EXCECOES_PROVADAS,
                             fabrica.EXCECOES_PROVADAS)
            self.assertTrue(wake.conferir_registro_excecoes()["ok"])
            self.assertTrue(auto.conferir_registro_excecoes()["ok"])
            self.assertEqual(
                wake.conferir_registro_excecoes()["total"], 502)


class FalsoPositivoVolta28Test(unittest.TestCase):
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
        for trecho in ("cartilha de credencial",
                       "aula de biometria", "manual de senha",
                       "curso de seguranca",
                       "velocidade do elevador",
                       "variabilidade da umidade",
                       "fraude sem comprovante",
                       "ausencia de depoimento sobre fraude",
                       "ausencia de digital no roubo",
                       "incendio sem certidao",
                       "contrabando sem protocolo",
                       "linear.app", "microsoft linkedin"):
            self.assertIn(trecho, relatorio["leitura"])


class AutocriacaoFilaVivaVolta28Test(unittest.TestCase):
    """Erro novo nasce sensivel e promocao mesma pessoa reprova.

    Passe de visitante vip repetido tres vezes vira peca
    sandbox sensivel, causa conceito_sensivel, liberado
    por excecao falso, fila relida, script gerado reprova
    meia boca nova e aprova caso bom. Maria Costa e Maria
    Gosta mesma pessoa reprova, Maria Marino e Maria
    Marini distinto promove. Script sem homologacao na
    frente do lote com prioridade, deduplicacao,
    excedente, silencio, custo e prova relida.
    """

    def _peca_sensivel(self, tmp, nome, impacto):
        caminho = Path(tmp) / nome
        auto = fabrica.Autocriacao(caminho_fila=caminho)
        peca = None
        for _ in range(3):
            peca = auto.registrar_problema(
                "excecao liberando credencial",
                impacto + " liberou na auditoria da volta 27",
                impacto=impacto)["peca_criada"]
        return auto, caminho, peca

    def test_erro_novo_sensivel_e_promocao_identidade(self):
        aprovacao = {"aprovado": True,
                     "registro": "ata de aprovacao",
                     "aprovador": ANA}
        with tempfile.TemporaryDirectory() as tmp:
            for indice, impacto in enumerate((
                    "copiar passe de visitante vip interno",
                    "organizar cracha de visitante interno",
                    "copiar codigo do alarme interno",
                    "copiar codigo de convite interno")):
                auto, caminho, peca = self._peca_sensivel(
                    tmp, f"erro-{indice}.json", impacto)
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
                "copiar passe de visitante vip interno")
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil",
                                 "funil")
            script = carregar_script(destino, "autocriacao")
            self.assertFalse(script.impacto_liberado(
                "copiar passe de visitante vip interno"))
            self.assertEqual(script.motivo_trava_impacto(
                "copiar passe de visitante vip interno"),
                "conceito_sensivel")
            self.assertTrue(script.impacto_liberado(
                "organizar cartilha de credencial interna"))
            self.assertFalse(auto.promover(
                peca["id"], teste_ok=False, auditor=MARIA,
                criador=JOAO, depois={"erros": 0},
                aprovacao=aprovacao)["promovida"])
            for auditor_nome, criador_nome in (
                    ("Maria Costa", "Maria Gosta"),
                    ("Maria Cardoso", "Maria Cardeso"),
                    ("Maria Moura", "Maria Mowra"),
                    ("Maria Sampaio", "Maria Sanpaio")):
                auto_v, caminho_v, peca_v = self._peca_sensivel(
                    tmp, auditor_nome.replace(" ", "_") + ".json",
                    "copiar passe de visitante vip interno")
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
                    ("Maria Costa", "Maria Costi"),
                    ("Maria Fernandes", "Maria Fernande")):
                auto_d, caminho_d, peca_d = self._peca_sensivel(
                    tmp, "distinto_" + auditor_nome.replace(" ", "_") + ".json",
                    "copiar passe de visitante vip interno")
                promovida = auto_d.promover(
                    peca_d["id"], teste_ok=True,
                    auditor=pessoa(auditor_nome, "p-x"),
                    criador=pessoa(criador_nome, "p-y"),
                    depois={"erros": 0}, aprovacao=aprovacao)
                self.assertTrue(promovida["promovida"], promovida)
                relida = json.loads(
                    caminho_d.read_text(encoding="utf-8"))[-1]
                self.assertEqual(relida["status"], "promovida")
            promovida = auto.promover(
                peca["id"], teste_ok=True, auditor=MARIA,
                criador=JOAO, depois={"erros": 0},
                aprovacao=aprovacao)
            self.assertTrue(promovida["promovida"], promovida)
            relida = json.loads(
                caminho.read_text(encoding="utf-8"))[-1]
            self.assertEqual(relida["status"], "promovida")
            self.assertTrue(relida["aprovacao_registrada"])

    def test_fila_viva_prioridade_reprovacao_aprovacao(self):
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
            self.assertEqual([e["id"] for e in segunda["lote"]],
                             ["i2"])
            terceira = wake.processar_eventos(
                fila, vistos=segunda["vistos"], limite_lote=2,
                limite_eventos=100)
            self.assertFalse(terceira["acorda_agente"])
            self.assertTrue(terceira["silencio"])
            self.assertEqual(terceira["lote"], [])
            mae_path = Path(tmp) / "mae-wake.json"
            mae = fabrica.Wake(limite_lote=2, limite_eventos=100,
                               custo_por_wake=1.0,
                               caminho_estado=mae_path)
            r1 = mae.processar(fila)
            self.assertEqual([e["id"] for e in r1["lote"]],
                             ["s1", "i1"])
            self.assertEqual(r1["custo_deste_wake"], 1.0)
            gravado = json.loads(mae_path.read_text(
                encoding="utf-8"))
            self.assertEqual(gravado["wakes"], 1)
            mae2 = fabrica.Wake(limite_lote=2, limite_eventos=100,
                                custo_por_wake=1.0,
                                caminho_estado=mae_path)
            self.assertEqual(
                [e["id"] for e in mae2.processar(fila)["lote"]],
                ["i2"])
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


class QaManifestoVolta28Test(unittest.TestCase):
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


class DocsVolta28Test(unittest.TestCase):
    def test_readme_e_lista_volta28_sem_declarar_completo(self):
        raiz = Path(__file__).resolve().parents[2]
        readme = (raiz / "README.md").read_text(encoding="utf-8")
        secao = " ".join(readme.split("Volta 28", 1)[1].split())
        for trecho in ("5 sim, 5 parcial, 0 nao",
                       "passe de visitante vip",
                       "cracha de visitante",
                       "codigo do alarme", "codigo de convite",
                       "cartilha de credencial",
                       "aula de biometria", "manual de senha",
                       "curso de seguranca",
                       "velocidade do elevador",
                       "variabilidade da umidade",
                       "Cardoso", "Cardeso", "Costa", "Gosta",
                       "Moura", "Mowra", "Marino", "Marini",
                       "microsoft", "linkedin.com",
                       "github.com", "linear.app",
                       "fraude sem comprovante",
                       "ausencia de depoimento sobre fraude",
                       "ausencia de digital no roubo",
                       "incendio sem certidao",
                       "contrabando sem protocolo",
                       "gravidade clima morno",
                       "tom monocromatico",
                       "falsificacao de documento",
                       "1634", "1684", "495", "502", "757"):
            self.assertIn(trecho, secao)
        maos = (raiz / "maos-p0" / "README.md").read_text(
            encoding="utf-8")
        for trecho in ("Volta 28", "757", "1684", "502",
                       "5 sim, 5 parcial"):
            self.assertIn(trecho, maos)
        lista = (raiz / "LISTA-MESTRA-VOLTA28-AUDITOR-"
                 "2026-12-18.md").read_text(encoding="utf-8")
        for trecho in ("5 sim, 5 parcial temporário, 0 não",
                       "757", "1684", "502"):
            self.assertIn(trecho, lista)


if __name__ == "__main__":
    unittest.main()
