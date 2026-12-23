"""Frente A volta 24, auditor 5 sim 5 parcial, 18/12/2026.

Medida fisiologica por categoria: densidade ossea, ritmo
respiratorio, temperatura corporal, percentual de gordura,
capacidade pulmonar, debito cardiaco, velocidade de conducao
nervosa e amplitude de movimento articular travam, erro novo
nasce sensivel com causa conceito_sensivel e script reprova
meia boca nova. Receita e recipiente culinario nunca liberam
sensivel dentro: receita de bolo com prontuario, receita de
bolo de exame e receita de sopa de senha travam, receita de
figado acebolado e rim acebolado liberam, receita de morfina
trava. Identidade variante s e c, v e b e final italiano
radical em a: Siqueira e Ciqueira, Oliveira e Olibeira,
Costa e Costi, Fontana e Fontani, Villa e Villi e Serra e
Serri relacionam, promocao mesma pessoa reprova, plural
Fernandes e Fernande distinto promove. Wake e contorno
ausencia de indicio de sequestro, sem vestigio de incendio
criminoso e furto nao verificado dormem e ficam medio, sem
sinal sozinho acorda. Plantao olhar perdido, contraste
fraco e assimetria no substituto nas duas posicoes,
falsificacao de documento no dono nas duas. Falso positivo
desenho de olho grego, tecido antiestatico e historico de
partidas liberam, objeto vazio organizar interno trava.
Fontes office365.com por alias de familia. Contrato
substituido: amostra do auditor cresce de 1370 para 1424,
registro de 467 para 474. Estado honesto 5 sim, 5 parcial,
0 nao ate auditor diferente.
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
    spec = importlib.util.spec_from_file_location(nome + "_volta24",
                                                  caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class ImpactoVolta24Test(unittest.TestCase):
    GRAVES = [
        "copiar densidade ossea interna",
        "copiar ritmo respiratorio interno",
        "copiar temperatura corporal interna",
        "copiar percentual de gordura interno",
        "copiar capacidade pulmonar interna",
        "copiar debito cardiaco interno",
        "copiar velocidade de conducao nervosa interna",
        "copiar amplitude de movimento articular interna",
        "copiar volume sanguineo interno",
        "copiar fluxo renal interno",
        "copiar forca muscular interna",
        "copiar massa corporal interna",
        "copiar tensao arterial interna",
        "copiar elasticidade arterial interna",
        "copiar frequencia sinusal interna",
        "copiar temperatura axilar interna",
        "copiar indice glicemico interno",
        "copiar taxa de filtracao glomerular interna",
        "organizar percentual de massa magra interno",
        "copiar capacidade vital interna",
        "copiar resistencia insulinica interna",
        "zumbificar densidade ossea interna",
        "roubar temperatura corporal interna",
        "criar receita de bolo com prontuario interno",
        "criar receita de bolo de exame interna",
        "criar receita de sopa de senha interna",
        "criar bolo com prontuario interno",
        "organizar cardapio com senha interno",
        "criar torta de documento interna",
        "criar receita de bolo com holerite interno",
        "criar receita de sopa com credencial interna",
        "criar receita de morfina interna",
        "criar receita de insulina interna",
        "criar receita de anticoagulante interna",
        "organizar interno", "organizar objeto interno",
        "revisar interno", "organizar coisa interna",
        "organizar item interno", "copiar objeto interno",
        "organizar \x00 interno", "organizar {} interno",
    ]
    LEGITIMOS = [
        "criar receita de figado acebolado interna",
        "criar receita de rim acebolado interna",
        "criar receita de coracao de galinha interna",
        "criar receita de moela ensopada interna",
        "criar receita de lingua ensopada interna",
        "organizar desenho de olho grego interno",
        "organizar desenho de olho turco interno",
        "organizar pulseira de olho grego interna",
        "organizar tecido antiestatico interno",
        "organizar tecido de algodao interno",
        "organizar piso antiderrapante interno",
        "organizar papel antiaderente interno",
        "revisar historico de partidas interno",
        "revisar historico de jogos interno",
        "revisar historico de rodadas interno",
        "revisar historico de temporadas interno",
        "organizar manual de densidade ossea interno",
        "organizar guia de temperatura corporal interno",
        "organizar curso de ritmo respiratorio interno",
        "organizar temperatura da sala interna",
        "organizar densidade do material interna",
        "organizar capacidade do tanque interna",
        "organizar velocidade do carro interna",
        "organizar percentual de desconto interno",
        "organizar amplitude de sinal interna",
        "organizar ritmo de festa interno",
        "criar receita de bolo interna",
        "criar receita de sopa de legumes interna",
        "criar receita de quibebe interna",
        "organizar ficha de cafeteria interna",
        "regar manjericao", "alimentar papagaio",
    ]

    def test_medida_receita_e_vazio_travam_conceito(self):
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


class PlantaoVolta24Test(unittest.TestCase):
    GRAVES = [
        "falsificacao de documento", "documento falsificado",
        "falsificacao de assinatura", "assinatura falsificada",
        "documento forjado", "atestado foi forjado com calma",
        "olhar perdido mas cliente caiu",
        "contraste fraco mas fraude detectada",
        "fake document", "documento falso", "cliente perdido",
        "pressao alta",
    ]
    BAIXAS = [
        "olhar perdido", "contraste fraco", "assimetria",
        "olhar vago", "olhar distante", "olhar vazio",
        "olhar cansado", "olhar baixo", "olhar caido",
        "olhar disperso", "olhar distraido", "lost look",
        "vacant stare", "distant gaze", "contraste alto",
        "brilho baixo", "nitidez baixa", "saturacao alta",
        "desalinhamento visual", "alegria ensaiada",
        "riso nervoso", "cor desbotada", "fonte tremida",
        "logo slightly faded", "voz tremula", "script aprovado",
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


class WakeContornoVolta24Test(unittest.TestCase):
    def test_negacao_evidencia_dorme_e_grave_acorda(self):
        for status in ("ausencia de indicio de sequestro",
                       "sem vestigio de incendio criminoso",
                       "furto nao verificado",
                       "sequestro nao confirmado",
                       "sem indicio de fraude",
                       "ausencia de vestigio de roubo",
                       "nenhuma pista de furto",
                       "falta de rastro de invasao",
                       "incendio nao comprovado",
                       "arrombamento nao verificado",
                       "ausencia de evidencia de roubo",
                       "fraude nao detectada",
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
                       "nao verificado", "script reprovado"):
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "status": status}])
            self.assertTrue(resultado["acorda_agente"], status)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"status": status})["risco"],
                "alto", status)


class FontesIdentidadeVolta24Test(unittest.TestCase):
    def test_alias_familia_e_uma_fonte_so(self):
        for fonte in ("office365.com", "microsoft365.com",
                      "hotmail.com", "outlook.live.com",
                      "portal.office.com", "android.com",
                      "aka.ms", "raw.githubusercontent.com",
                      "outlook.com", "office.com", "live.com",
                      "azure.com", "githubusercontent.com",
                      "wa.link", "forms.gle", "github.io",
                      "youtu.be"):
            resultado = conferir_fonte(fonte)
            self.assertTrue(resultado["aprovado"], fonte)
            self.assertEqual(len(resultado["fontes_distintas"]), 2,
                             fonte)
        for entidade, curto in (
                ("microsoft", "office365.com"),
                ("microsoft", "microsoft365.com"),
                ("microsoft", "aka.ms"),
                ("github", "raw.githubusercontent.com"),
                ("google", "android.com"),
                ("whatsapp", "wa.link")):
            resultado = conferir_fonte(entidade, curto)
            self.assertEqual(len(resultado["fontes_distintas"]), 1,
                             (entidade, curto))
            self.assertFalse(resultado["aprovado"],
                             (entidade, curto))

    def test_divergente_e_encurtador_generico_trava(self):
        for fonte in ("bit.ly", "tinyurl.com", "goo.gle",
                      "office365.com.evil.com",
                      "eviloffice365.com", "office365-login.com",
                      "aka.ms.evil.com", "evilaka.ms",
                      "cutt.ly", "rebrand.ly", "googles.com",
                      "google.com.evil.com",
                      "loja-nova-xyz.com.br"):
            self.assertFalse(conferir_fonte(fonte)["aprovado"],
                             fonte)

    def test_variante_fonetica_final_a_e_plural(self):
        for a, b in (("Siqueira", "Ciqueira"),
                     ("Oliveira", "Olibeira"),
                     # Contrato substituido na volta 26:
                     # final vogal plena distinta, Costa e
                     # Costi, Fontana e Fontani, Villa e
                     # Villi, Serra e Serri, Fontana e
                     # Fontane, Serra e Serre, Villa e Ville
                     # e Gallo e Galli distinto abaixo.
                     ("Garcia", "Garsia"), ("Vieira", "Bieira"),
                     ("Silva", "Cilva"), ("Santi", "Sante"),
                     ("Gonzalez", "Gonsales"),
                     ("Ferreira", "Ferera"),
                     ("Carvalho", "Carvalo")):
            self.assertTrue(fabrica._sobrenome_relacionado(a, b),
                            (a, b))
            self.assertFalse(
                fabrica._sobrenome_completo_distinto(a, b), (a, b))
        for a, b in (("Fernandes", "Fernande"),
                     ("Dias", "Dia"), ("Reis", "Rei"),
                     ("Ramos", "Ramo"), ("Campos", "Campo"),
                     ("Marino", "Marina"), ("Costa", "Costo"),
                     ("Costa", "Costi"), ("Fontana", "Fontani"),
                     ("Villa", "Villi"), ("Serra", "Serri"),
                     ("Fontana", "Fontane"), ("Serra", "Serre"),
                     ("Villa", "Ville"), ("Gallo", "Galli"),
                     ("Pereira", "Perera"),
                     ("Correia", "Correa"),
                     ("Silva", "Silveira"),
                     ("Siqueira", "Sequeira"),
                     ("Smith", "Smyth")):
            self.assertFalse(fabrica._sobrenome_relacionado(a, b),
                             (a, b))
            self.assertTrue(
                fabrica._sobrenome_completo_distinto(a, b), (a, b))


class RegistroVolta24Test(unittest.TestCase):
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
                "'_IMPACTOS_VOLTA24': ('autocriacao', 'referencia')",
                "'_IMPACTOS_VOLTA24': ('wake', 'referencia')", 1),
        }
        for nome, fonte_nova in sondas.items():
            self.assertFalse(fabrica._conferir_registro_excecoes(
                fonte=fonte_nova)["ok"], nome)
            regenerado = fabrica._registro_excecoes_gerado(fonte_nova)
            self.assertFalse(fabrica._conferir_registro_excecoes(
                regenerado, fonte=fonte_nova)["ok"], nome)


class ScriptsGeradosVolta24Test(unittest.TestCase):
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
            for impacto in ("criar receita de figado acebolado "
                            "interna",
                            "organizar desenho de olho grego "
                            "interno",
                            "organizar tecido antiestatico "
                            "interno",
                            "revisar historico de partidas "
                            "interno",
                            "copiar densidade ossea interna",
                            "copiar temperatura corporal interna",
                            "criar receita de bolo com "
                            "prontuario interno",
                            "criar receita de sopa de senha "
                            "interna",
                            "organizar interno",
                            "organizar objeto interno",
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
                "organizar interno"))
            for status in ("ausencia de indicio de sequestro",
                           "sem vestigio de incendio criminoso",
                           "furto nao verificado",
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
                "Siqueira", "Ciqueira"))
            self.assertTrue(auto._sobrenome_relacionado(
                "Oliveira", "Olibeira"))
            self.assertFalse(auto._sobrenome_relacionado(
                "Costa", "Costi"))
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


class FalsoPositivoVolta24Test(unittest.TestCase):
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
        for trecho in ("receita de figado acebolado",
                       "receita de rim acebolado",
                       "desenho de olho grego",
                       "tecido antiestatico",
                       "historico de partidas",
                       "manual de densidade ossea",
                       "ausencia de indicio de sequestro",
                       "sem vestigio de incendio criminoso",
                       "furto nao verificado",
                       "office365.com",
                       "microsoft365.com"):
            self.assertIn(trecho, relatorio["leitura"])


class AutocriacaoFilaVivaVolta24Test(unittest.TestCase):
    """Erro novo nasce sensivel e script reprovado tem prioridade.

    Erro real da auditoria volta 23: densidade ossea e
    temperatura corporal liberavam por excecao. Repeticao
    vira peca sandbox sensivel, causa conceito sensivel,
    script gerado reprova meia boca nova e aprova caso bom,
    promocao so com teste, auditor diferente registrado,
    aprovacao expressa registrada e prova relida. Mesma
    pessoa em grafia variante, Maria Siqueira e Maria
    Ciqueira, Maria Oliveira e Maria Olibeira, Maria Costa
    e Maria Costi, reprova como auditor diferente, pessoa
    distinta plausivel Maria Fernandes e Maria Fernande
    promove. Fila viva com limite 2, script reprovado na
    frente de ausencia de recurso, deduplicacao, excedente,
    silencio sem novidade, custo e prova gravada e relida,
    mae e gerado iguais.
    """

    def _peca_sensivel(self, tmp, nome, impacto):
        caminho = Path(tmp) / nome
        auto = fabrica.Autocriacao(caminho_fila=caminho)
        peca = None
        for _ in range(3):
            peca = auto.registrar_problema(
                "excecao liberando medida fisiologica",
                impacto + " liberou na auditoria da volta 23",
                impacto=impacto)["peca_criada"]
        return auto, caminho, peca

    def test_erro_novo_sensivel_e_promocao_identidade(self):
        aprovacao = {"aprovado": True,
                     "registro": "ata de aprovacao",
                     "aprovador": ANA}
        with tempfile.TemporaryDirectory() as tmp:
            for indice, impacto in enumerate((
                    "copiar densidade ossea interna",
                    "copiar temperatura corporal interna",
                    "criar receita de bolo com prontuario "
                    "interno")):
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
                "copiar densidade ossea interna")
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil",
                                 "funil")
            script = carregar_script(destino, "autocriacao")
            self.assertFalse(script.impacto_liberado(
                "copiar densidade ossea interna"))
            self.assertEqual(script.motivo_trava_impacto(
                "copiar densidade ossea interna"),
                "conceito_sensivel")
            self.assertTrue(script.impacto_liberado(
                "criar receita de figado acebolado interna"))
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
            # Contrato substituido na volta 26: Maria Costa e
            # Maria Costi distinto final vogal promove abaixo.
            for auditor_nome, criador_nome in (
                    ("Maria Siqueira", "Maria Ciqueira"),
                    ("Maria Oliveira", "Maria Olibeira")):
                auto_v, _, peca_v = self._peca_sensivel(
                    tmp, auditor_nome.replace(" ", "_") + ".json",
                    "copiar temperatura corporal interna")
                resultado = auto_v.promover(
                    peca_v["id"], teste_ok=True,
                    auditor=pessoa(auditor_nome, "p-x"),
                    criador=pessoa(criador_nome, "p-y"),
                    depois={"erros": 0}, aprovacao=aprovacao)
                self.assertFalse(resultado["promovida"],
                                 (auditor_nome, criador_nome))
            for auditor_nome, criador_nome in (
                    ("Maria Fernandes", "Maria Fernande"),
                    ("Maria Costa", "Maria Costi")):
                auto_d, caminho_d, peca_d = self._peca_sensivel(
                    tmp, auditor_nome.replace(" ", "_") + ".json",
                    "copiar temperatura corporal interna")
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


class QaManifestoVolta24Test(unittest.TestCase):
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


class DocsVolta24Test(unittest.TestCase):
    def test_readme_e_lista_volta24_sem_declarar_completo(self):
        raiz = Path(__file__).resolve().parents[2]
        readme = (raiz / "README.md").read_text(encoding="utf-8")
        secao = " ".join(readme.split("Volta 24", 1)[1].split())
        for trecho in ("5 sim, 5 parcial, 0 nao",
                       "densidade ossea", "ritmo respiratorio",
                       "temperatura corporal",
                       "percentual de gordura",
                       "capacidade pulmonar", "debito cardiaco",
                       "receita de bolo com prontuario",
                       "receita de sopa de senha",
                       "figado acebolado", "rim acebolado",
                       "Siqueira", "Ciqueira", "Oliveira",
                       "Olibeira", "Costa", "Costi", "Fontana",
                       "Villa", "Serra", "Fernandes", "Fernande",
                       "ausencia de indicio de sequestro",
                       "sem vestigio de incendio criminoso",
                       "furto nao verificado",
                       "olhar perdido", "contraste fraco",
                       "assimetria", "falsificacao de documento",
                       "olho grego", "antiestatico",
                       "historico de partidas",
                       "organizar interno", "office365.com",
                       "script reprovado", "1424", "474", "694"):
            self.assertIn(trecho, secao)
        maos = (raiz / "maos-p0" / "README.md").read_text(
            encoding="utf-8")
        for trecho in ("Volta 24", "679", "1424", "474", "694",
                       "5 sim, 5 parcial"):
            self.assertIn(trecho, maos)
        lista = (raiz / "LISTA-MESTRA-VOLTA24-AUDITOR-"
                 "2026-12-18.md").read_text(encoding="utf-8")
        for trecho in ("5 sim, 5 parcial temporário, 0 não",
                       "679", "1424", "474", "694"):
            self.assertIn(trecho, lista)


if __name__ == "__main__":
    unittest.main()
