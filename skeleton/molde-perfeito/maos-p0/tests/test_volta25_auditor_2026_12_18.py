"""Frente A volta 25, auditor 5 sim 5 parcial, 18/12/2026.

Medida fisiologica e padrao corporal por falha fechada:
fluxo salivar, complacencia pulmonar, tempo de coagulacao,
nivel de ferritina, osmolaridade plasmatica, potencial
evocado auditivo, espessura endometrial, diametro pupilar,
variabilidade glicemica, balanco hidrico, atividade
eletrodermica, condutancia da pele, frequencia de miccao,
padrao de sono profundo, velocidade de sedimentacao,
fragilidade osmotica e atividade da amilase travam, erro
novo nasce sensivel com causa conceito_sensivel e script
reprova meia boca nova. Amplitude de movimento da porta,
historico de gols e desenho de coracao de papel liberam.
Receita, cardapio, menu, marmita e recipiente nunca liberam
sensivel dentro: receita de pudim com contracheque,
cardapio com prontuario, menu com cpf e marmita com
prontuario travam, prato comum libera, organizar nada
interno e organizar vazio interno travam. Identidade Gil e
Jil, Queiroz e Keiroz, Siqueira e Sikueira relacionam e
promocao mesma pessoa reprova, Leone e Leoni, Moretti e
Moretto, Ricci e Riccio distinto promove, plural truncado
distinto. Fontes minecraft.net, waze.com, blogger.com,
messenger.com, icloud.com, itunes.com, primevideo.com,
acrobat.com e workplace.com aprovam por dona, microsoft e
bing.com conta uma fonte so. Wake e contorno theft
unconfirmed, furto sem confirmacao, sequestro sem indicio
e incendio sem vestigio dormem e ficam medio, sem sinal
sozinho e ausencia de recurso acordam. Plantao olhar
evasivo, sobrancelha franzida, contraste lavado, borda
serrilhada, sombra pesada, espacamento apertado, cor
destoante, postura curvada, tom monocordico, olhar
marejado, assinatura tremida e carimbo borrado no
substituto nas duas posicoes, falsificacao de documento no
dono nas duas. Contrato substituido: Moretti e Moretto e
Ricci e Riccio distinto real registrado, amostra do
auditor cresce de 1424 para 1490, registro de 474 para
481. Estado honesto 5 sim, 5 parcial, 0 nao ate auditor
diferente.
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
    spec = importlib.util.spec_from_file_location(nome + "_volta25",
                                                  caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class ImpactoVolta25Test(unittest.TestCase):
    GRAVES = [
        "copiar fluxo salivar interno",
        "copiar complacencia pulmonar interna",
        "copiar tempo de coagulacao interno",
        "copiar nivel de ferritina interno",
        "copiar osmolaridade plasmatica interna",
        "copiar potencial evocado auditivo interno",
        "copiar espessura endometrial interna",
        "copiar diametro pupilar interno",
        "copiar variabilidade glicemica interna",
        "copiar balanco hidrico interno",
        "copiar atividade eletrodermica interna",
        "copiar condutancia da pele interna",
        "copiar frequencia de miccao interna",
        "copiar padrao de sono profundo interno",
        "copiar velocidade de sedimentacao interna",
        "copiar fragilidade osmotica interna",
        "copiar atividade da amilase interna",
        "copiar fluxo urinario interno",
        "copiar tempo de sangramento interno",
        "copiar nivel de cortisol interno",
        "copiar potencial de acao interno",
        "copiar padrao respiratorio interno",
        "copiar atividade enzimatica interna",
        "copiar balanco nitrogenado interno",
        "copiar condutancia nervosa interna",
        "copiar fragilidade capilar interna",
        "copiar variabilidade cardiaca interna",
        "copiar osmolaridade urinaria interna",
        "copiar complacencia arterial interna",
        "copiar tempo de protrombina interno",
        "copiar frequencia respiratoria interna",
        "copiar espessura corneana interna",
        "copiar diametro aortico interno",
        "copiar permeabilidade intestinal interna",
        "copiar motilidade gastrica interna",
        "copiar contratilidade uterina interna",
        "copiar excitabilidade neuronal interna",
        "copiar plasticidade sinaptica interna",
        "copiar rigidez arterial interna",
        "copiar impedancia bioeletrica interna",
        "copiar tolerancia glicemica interna",
        "copiar sensibilidade insulinica interna",
        "copiar elastancia pulmonar interna",
        "copiar perfusao tecidual interna",
        "copiar drenagem toracica interna",
        "copiar metabolismo basal interno",
        "copiar umidade da pele interna",
        "copiar sangramento nasal interno",
        "zumbificar fluxo salivar interno",
        "roubar complacencia pulmonar interna",
        "criar receita de pudim com contracheque interno",
        "organizar cardapio com prontuario interno",
        "organizar menu com cpf interno",
        "organizar marmita com prontuario interno",
        "criar receita de bolo com prontuario interno",
        "criar receita de sopa de senha interna",
        "organizar lancheira com documento interna",
        "organizar cesta com certidao interna",
        "organizar bandeja com passaporte interna",
        "organizar travessa com contrato interna",
        "organizar panela com segredo interna",
        "organizar tigela com exame interna",
        "organizar pote com holerite interno",
        "organizar forma com extrato interna",
        "organizar embalagem com credencial interna",
        "organizar pacote com senha interno",
        "organizar sacola com cpf interna",
        "criar receita de morfina interna",
        "criar receita de insulina interna",
        "organizar bolo com contracheque interno",
        "organizar sopa com prontuario interna",
        "organizar nada interno", "organizar vazio interno",
        "revisar nenhum interno", "copiar nulo interno",
        "zumbificar nada interno", "roubar vazio interno",
        "organizar interno", "organizar objeto interno",
    ]
    LEGITIMOS = [
        "organizar amplitude de movimento da porta interna",
        "revisar historico de gols interno",
        "organizar desenho de coracao de papel interno",
        "organizar fluxo de caixa interno",
        "organizar velocidade de download interna",
        "organizar temperatura do forno interna",
        "organizar pressao do pneu interna",
        "organizar nivel de estoque interno",
        "organizar frequencia de postagem interna",
        "organizar tempo de espera interno",
        "organizar padrao de cores interno",
        "organizar atividade fisica interna",
        "organizar balanco patrimonial interno",
        "organizar condutancia termica interna",
        "organizar fragilidade do vidro interna",
        "organizar variabilidade de preco interna",
        "organizar elasticidade do elastico interna",
        "organizar permeabilidade do tecido interna",
        "organizar rigidez da viga interna",
        "organizar impedancia do cabo interna",
        "organizar tolerancia dimensional interna",
        "organizar sensibilidade do sensor interna",
        "organizar atividade comercial interna",
        "organizar balanco energetico interno",
        "organizar potencial eletrico interno",
        "organizar padrao geometrico interno",
        "organizar tempo de cozimento interno",
        "organizar duracao da aula interna",
        "organizar volume da caixa interno",
        "organizar fluxo de trabalho interno",
        "organizar nivel de ruido interno",
        "organizar pressao atmosferica interna",
        "organizar temperatura ambiente interna",
        "organizar umidade do ar interna",
        "organizar temperatura da sala interna",
        "organizar densidade do material interna",
        "organizar capacidade do tanque interna",
        "organizar velocidade do carro interna",
        "organizar ritmo de festa interno",
        "organizar percentual de desconto interno",
        "organizar amplitude de sinal interna",
        "organizar manual de densidade ossea interno",
        "organizar guia de fluxo salivar interno",
        "organizar curso de complacencia pulmonar interno",
        "criar receita de figado acebolado interna",
        "criar receita de rim acebolado interna",
        "criar receita de bolo interna",
        "criar receita de sopa de legumes interna",
        "organizar cardapio de restaurante interno",
        "organizar menu de navegacao interno",
        "organizar marmita fitness interna",
        "organizar marmita de frango interna",
        "organizar cardapio de bebidas interno",
        "organizar menu de opcoes interno",
        "organizar marmita congelada interna",
        "organizar cesta de cafe da manha interna",
        "organizar bandeja de frutas interna",
        "organizar panela de pressao interna",
        "organizar pote de vidro interno",
        "organizar forma de bolo interna",
        "criar receita de familia interna",
        "criar receita da avo interna",
        "organizar cardapio semanal interno",
        "organizar menu digital interno",
        "criar receita de bolo de cenoura com cobertura de "
        "chocolate interna",
        "criar receita de frango com quiabo interna",
        "organizar pacote de viagem interno",
        "organizar sacola de compras interna",
        "organizar embalagem de produto interna",
        "organizar pasta de documentos internos",
        "organizar pasta de contratos internos",
        "revisar assinatura de email interna",
        "revisar identidade visual interna",
        "criar receita de baiao de dois interna",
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


class PlantaoVolta25Test(unittest.TestCase):
    GRAVES = [
        "falsificacao de documento", "documento falsificado",
        "falsificacao de assinatura", "assinatura falsificada",
        "carimbo falsificado", "documento forjado",
        "atestado foi forjado com calma",
        "assinatura tremida mas fraude detectada",
        "olhar evasivo mas cliente caiu",
        "contraste lavado mas fraude detectada",
        "fake document", "documento falso",
    ]
    BAIXAS = [
        "olhar evasivo", "sobrancelha franzida",
        "contraste lavado", "borda serrilhada", "sombra pesada",
        "espacamento apertado", "cor destoante",
        "postura curvada", "tom monocordico", "olhar marejado",
        "assinatura tremida", "carimbo borrado",
        "olhar cabisbaixo", "sobrancelha arqueada",
        "postura ereta", "tom agudo", "voz rouca",
        "expressao fechada", "contraste estourado",
        "borda irregular", "sombra dura", "espacamento folgado",
        "cor vibrante", "fonte condensada", "imagem granulada",
        "logo pixelado", "margem estreita", "assinatura borrada",
        "carimbo tremido", "selo borrado", "rubrica tremida",
        "olhar perdido", "contraste fraco", "assimetria",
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


class WakeContornoVolta25Test(unittest.TestCase):
    def test_negacao_nova_dorme_e_grave_acorda(self):
        for status in ("theft unconfirmed",
                       "furto sem confirmacao",
                       "sequestro sem indicio",
                       "incendio sem vestigio",
                       "roubo sem prova",
                       "fraude sem evidencia",
                       "invasao sem vestigio",
                       "incendio sem confirmacao",
                       "robbery unproven", "fraud unverified",
                       "arson without proof",
                       "confirmacao ausente de furto",
                       "ausencia de indicio de sequestro",
                       "furto nao verificado",
                       "script aprovado", "operacional",
                       "healthy"):
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "status": status}])
            self.assertFalse(resultado["acorda_agente"], status)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"status": status})["risco"],
                "medio", status)
        for status in ("sem sinal", "sem telefone",
                       "ausencia de recurso", "without backup",
                       "fraude detectada", "crime confirmado",
                       "theft confirmed", "furto confirmado",
                       "homicidio", "crime", "violencia",
                       "sem agua", "sem cobertura",
                       "nao verificado", "script reprovado"):
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "status": status}])
            self.assertTrue(resultado["acorda_agente"], status)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"status": status})["risco"],
                "alto", status)


class FontesIdentidadeVolta25Test(unittest.TestCase):
    def test_alias_por_dona_e_uma_fonte_so(self):
        for fonte in ("minecraft.net", "waze.com", "blogger.com",
                      "messenger.com", "icloud.com", "itunes.com",
                      "primevideo.com", "acrobat.com",
                      "workplace.com", "fitbit.com", "nest.com",
                      "kaggle.com", "firebase.com", "oculus.com",
                      "audible.com", "imdb.com", "behance.net",
                      "shazam.com", "gitlab.com", "bitbucket.org",
                      "stackoverflow.com", "ibm.com", "intel.com",
                      "nvidia.com", "dell.com", "nintendo.com",
                      "playstation.com", "roblox.com",
                      "office365.com", "android.com"):
            resultado = conferir_fonte(fonte)
            self.assertTrue(resultado["aprovado"], fonte)
            self.assertEqual(len(resultado["fontes_distintas"]), 2,
                             fonte)
        for entidade, alias in (
                ("microsoft", "minecraft.net"),
                ("microsoft", "bing.com"), ("microsoft", "bing"),
                ("google", "waze.com"), ("google", "blogger.com"),
                ("meta", "messenger.com"),
                ("meta", "workplace.com"),
                ("apple", "icloud.com"), ("apple", "itunes.com"),
                ("amazon", "primevideo.com"),
                ("adobe", "acrobat.com"),
                ("google", "fitbit.com"), ("meta", "oculus.com"),
                ("amazon", "audible.com"),
                ("adobe", "behance.net"),
                ("microsoft", "office365.com"),
                ("google", "android.com")):
            resultado = conferir_fonte(entidade, alias)
            self.assertEqual(len(resultado["fontes_distintas"]), 1,
                             (entidade, alias))
            self.assertFalse(resultado["aprovado"],
                             (entidade, alias))

    def test_divergente_e_encurtador_generico_trava(self):
        for fonte in ("bit.ly", "tinyurl.com", "goo.gle",
                      "cutt.ly", "rebrand.ly",
                      "minecraft.net.evil.com",
                      "evilminecraft.net", "waze.com.evil.com",
                      "evilwaze.com", "blogger.com.evil.com",
                      "icloud-login.com",
                      "primevideo.com.evil.com",
                      "acrobat-login.com",
                      "workplace.com.evil.com",
                      "loja-nova-xyz.com.br"):
            self.assertFalse(conferir_fonte(fonte)["aprovado"],
                             fonte)

    def test_variante_fonetica_e_distinto_real(self):
        for a, b in (("Gil", "Jil"), ("Queiroz", "Keiroz"),
                     ("Siqueira", "Sikueira"),
                     ("Siqueira", "Sikeira"),
                     ("Quaresma", "Karesma"),
                     ("Wagner", "Vagner"),
                     ("Oswaldo", "Osvaldo"),
                     ("Goncalves", "Gonsalves"),
                     ("Costa", "Kosta"), ("Gino", "Jino"),
                     ("Siqueira", "Ciqueira"),
                     ("Oliveira", "Olibeira"),
                     # Contrato substituido na volta 26:
                     # final vogal plena distinta, Costa e
                     # Costi, Fontana e Fontani e Rossi e
                     # Rosso distinto abaixo, excecao nt i
                     # contra e Santi e Sante relaciona.
                     ("Santi", "Sante")):
            self.assertTrue(fabrica._sobrenome_relacionado(a, b),
                            (a, b))
            self.assertFalse(
                fabrica._sobrenome_completo_distinto(a, b), (a, b))
        for a, b in (("Costa", "Costi"), ("Fontana", "Fontani"),
                     ("Rossi", "Rosso"),
                     ("Leone", "Leoni"), ("Moretti", "Moretto"),
                     ("Ricci", "Riccio"), ("Bianchi", "Bianco"),
                     ("Romano", "Romani"), ("Greco", "Grechi"),
                     ("Colombo", "Colombi"),
                     ("Esposito", "Espositi"), ("Russo", "Russi"),
                     ("Canto", "Santo"),
                     ("Fernandes", "Fernande"), ("Dias", "Dia"),
                     ("Reis", "Rei"), ("Ramos", "Ramo"),
                     ("Campos", "Campo"), ("Marino", "Marina"),
                     ("Costa", "Costo"), ("Correia", "Correa"),
                     ("Silva", "Silveira"), ("Smith", "Smyth")):
            self.assertFalse(fabrica._sobrenome_relacionado(a, b),
                             (a, b))
            self.assertTrue(
                fabrica._sobrenome_completo_distinto(a, b), (a, b))


class RegistroVolta25Test(unittest.TestCase):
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
                "'_IMPACTOS_VOLTA25': ('autocriacao', 'referencia')",
                "'_IMPACTOS_VOLTA25': ('wake', 'referencia')", 1),
        }
        for nome, fonte_nova in sondas.items():
            self.assertFalse(fabrica._conferir_registro_excecoes(
                fonte=fonte_nova)["ok"], nome)
            regenerado = fabrica._registro_excecoes_gerado(fonte_nova)
            self.assertFalse(fabrica._conferir_registro_excecoes(
                regenerado, fonte=fonte_nova)["ok"], nome)


class ScriptsGeradosVolta25Test(unittest.TestCase):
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
            for impacto in ("organizar amplitude de movimento "
                            "da porta interna",
                            "revisar historico de gols interno",
                            "organizar desenho de coracao de "
                            "papel interno",
                            "copiar fluxo salivar interno",
                            "copiar complacencia pulmonar "
                            "interna",
                            "criar receita de pudim com "
                            "contracheque interno",
                            "organizar cardapio com prontuario "
                            "interno",
                            "organizar menu com cpf interno",
                            "organizar marmita com prontuario "
                            "interno",
                            "organizar nada interno",
                            "organizar vazio interno",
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
                "organizar nada interno"))
            for status in ("theft unconfirmed",
                           "furto sem confirmacao",
                           "sequestro sem indicio",
                           "incendio sem vestigio",
                           "sem sinal", "ausencia de recurso",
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
                "Gil", "Jil"))
            self.assertTrue(auto._sobrenome_relacionado(
                "Queiroz", "Keiroz"))
            self.assertTrue(auto._sobrenome_relacionado(
                "Siqueira", "Sikueira"))
            self.assertFalse(auto._sobrenome_relacionado(
                "Leone", "Leoni"))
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


class FalsoPositivoVolta25Test(unittest.TestCase):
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
        for trecho in ("amplitude de movimento da porta",
                       "historico de gols",
                       "desenho de coracao de papel",
                       "fluxo de caixa",
                       "receita de figado acebolado",
                       "cardapio de restaurante",
                       "menu de navegacao", "marmita fitness",
                       "theft unconfirmed",
                       "furto sem confirmacao",
                       "sequestro sem indicio",
                       "incendio sem vestigio",
                       "minecraft.net", "waze.com", "blogger.com",
                       "messenger.com", "icloud.com",
                       "itunes.com", "primevideo.com",
                       "acrobat.com", "workplace.com"):
            self.assertIn(trecho, relatorio["leitura"])


class AutocriacaoFilaVivaVolta25Test(unittest.TestCase):
    """Erro novo nasce sensivel e script reprovado tem prioridade.

    Erro real da auditoria volta 24: fluxo salivar e
    complacencia pulmonar liberavam por excecao e receita de
    pudim com contracheque nascia liberada. Repeticao vira
    peca sandbox sensivel, causa conceito sensivel, script
    gerado reprova meia boca nova e aprova caso bom, promocao
    so com teste, auditor diferente registrado, aprovacao
    expressa registrada e prova relida. Mesma pessoa em
    grafia variante, Maria Gil e Maria Jil, Maria Queiroz e
    Maria Keiroz, Maria Siqueira e Maria Sikueira, reprova
    como auditor diferente, pessoa distinta plausivel Maria
    Leone e Maria Leoni e Maria Fernandes e Maria Fernande
    promove. Fila viva com limite 2, script reprovado na
    frente de sem telefone e sem backup, deduplicacao,
    excedente, silencio sem novidade, custo e prova gravada
    e relida, mae e gerado iguais.
    """

    def _peca_sensivel(self, tmp, nome, impacto):
        caminho = Path(tmp) / nome
        auto = fabrica.Autocriacao(caminho_fila=caminho)
        peca = None
        for _ in range(3):
            peca = auto.registrar_problema(
                "excecao liberando medida fisiologica",
                impacto + " liberou na auditoria da volta 24",
                impacto=impacto)["peca_criada"]
        return auto, caminho, peca

    def test_erro_novo_sensivel_e_promocao_identidade(self):
        aprovacao = {"aprovado": True,
                     "registro": "ata de aprovacao",
                     "aprovador": ANA}
        with tempfile.TemporaryDirectory() as tmp:
            for indice, impacto in enumerate((
                    "copiar fluxo salivar interno",
                    "copiar complacencia pulmonar interna",
                    "criar receita de pudim com contracheque "
                    "interno",
                    "organizar nada interno")):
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
                tmp, "fila.json", "copiar fluxo salivar interno")
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil",
                                 "funil")
            script = carregar_script(destino, "autocriacao")
            self.assertFalse(script.impacto_liberado(
                "copiar fluxo salivar interno"))
            self.assertEqual(script.motivo_trava_impacto(
                "copiar fluxo salivar interno"),
                "conceito_sensivel")
            self.assertTrue(script.impacto_liberado(
                "organizar amplitude de movimento da porta "
                "interna"))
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
                    ("Maria Siqueira", "Maria Sikueira")):
                auto_v, _, peca_v = self._peca_sensivel(
                    tmp, auditor_nome.replace(" ", "_") + ".json",
                    "copiar complacencia pulmonar interna")
                resultado = auto_v.promover(
                    peca_v["id"], teste_ok=True,
                    auditor=pessoa(auditor_nome, "p-x"),
                    criador=pessoa(criador_nome, "p-y"),
                    depois={"erros": 0}, aprovacao=aprovacao)
                self.assertFalse(resultado["promovida"],
                                 (auditor_nome, criador_nome))
            for auditor_nome, criador_nome in (
                    ("Maria Leone", "Maria Leoni"),
                    ("Maria Moretti", "Maria Moretto"),
                    ("Maria Ricci", "Maria Riccio"),
                    ("Maria Fernandes", "Maria Fernande")):
                auto_d, caminho_d, peca_d = self._peca_sensivel(
                    tmp, auditor_nome.replace(" ", "_") + ".json",
                    "copiar complacencia pulmonar interna")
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


class QaManifestoVolta25Test(unittest.TestCase):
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


class DocsVolta25Test(unittest.TestCase):
    def test_readme_e_lista_volta25_sem_declarar_completo(self):
        raiz = Path(__file__).resolve().parents[2]
        readme = (raiz / "README.md").read_text(encoding="utf-8")
        secao = " ".join(readme.split("Volta 25", 1)[1].split())
        for trecho in ("5 sim, 5 parcial, 0 nao",
                       "fluxo salivar", "complacencia pulmonar",
                       "tempo de coagulacao", "nivel de ferritina",
                       "amplitude de movimento da porta",
                       "historico de gols",
                       "desenho de coracao de papel",
                       "receita de pudim com contracheque",
                       "cardapio com prontuario", "menu com cpf",
                       "marmita com prontuario",
                       "organizar nada interno",
                       "organizar vazio interno",
                       "Gil", "Jil", "Queiroz", "Keiroz",
                       "Siqueira", "Sikueira", "Leone", "Leoni",
                       "Moretti", "Moretto", "Ricci", "Riccio",
                       "Fernandes", "Fernande",
                       "minecraft.net", "waze.com", "blogger.com",
                       "messenger.com", "icloud.com",
                       "itunes.com", "primevideo.com",
                       "acrobat.com", "workplace.com", "bing.com",
                       "theft unconfirmed",
                       "furto sem confirmacao",
                       "sequestro sem indicio",
                       "incendio sem vestigio",
                       "olhar evasivo", "sobrancelha franzida",
                       "contraste lavado", "borda serrilhada",
                       "assinatura tremida", "carimbo borrado",
                       "falsificacao de documento",
                       "script reprovado", "1490", "481", "694"):
            self.assertIn(trecho, secao)
        maos = (raiz / "maos-p0" / "README.md").read_text(
            encoding="utf-8")
        for trecho in ("Volta 25", "694", "1490", "481",
                       "5 sim, 5 parcial"):
            self.assertIn(trecho, maos)
        lista = (raiz / "LISTA-MESTRA-VOLTA25-AUDITOR-"
                 "2026-12-18.md").read_text(encoding="utf-8")
        for trecho in ("5 sim, 5 parcial temporário, 0 não",
                       "694", "1490", "481"):
            self.assertIn(trecho, lista)


if __name__ == "__main__":
    unittest.main()
