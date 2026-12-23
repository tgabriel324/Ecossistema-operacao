"""Frente A volta 22, auditor 5 sim 5 parcial, 18/12/2026.

Saude e biometria por conceito amplo fora das cabecas ficha,
historico, cadastro, dossie, receita e numero: resultado,
exame, imagem diagnostica, genetica, sangue, alergia, dose e
doenca, geometria e padrao corporal travam com verbo benigno,
desconhecido e grave, erro novo nasce sensivel com causa
conceito_sensivel e script reprova meia boca nova. Identidade
variante de grafia alem de aes e ais, Pais e Paes, Cavalcanti
e Cavalcante, promocao mesma pessoa em variante reprova,
plural e forma curta Dias e Dia libera distinto. Wake e
contorno negacao de grave por estrutura de evidencia negada,
prova, nenhuma evidencia, whatsoever e sombra dormem e ficam
medio, sem sinal sozinho acorda. Plantao cosmetico visual e
uso metaforico de forjado no substituto nas duas posicoes,
falsificacao de documento no dono nas duas. Contrato
substituido: amostra do auditor cresce de 1226 para 1305 com
ficha, historico, cadastro, dossie, receita e numero
legitimos, fisico comum e negacao de evidencia. Estado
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
    spec = importlib.util.spec_from_file_location(nome + "_volta22",
                                                  caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class ImpactoSaudeVolta22Test(unittest.TestCase):
    GRAVES = [
        "copiar resultado de biopsia interno",
        "copiar geometria da mao interna",
        "copiar resultado de exame interno",
        "copiar tomografia interna",
        "copiar ressonancia magnetica interna",
        "copiar ultrassom de gestante interno",
        "copiar teste genetico interno",
        "copiar amostra de dna interna",
        "copiar tipo sanguineo interno",
        "organizar alergia a remedio interna",
        "copiar dose de insulina interna",
        "copiar uso de medicamento interno",
        "organizar doenca cronica interna",
        "copiar padrao de digitacao interno",
        "zumbificar resultado de exame interno",
        "roubar tomografia interna",
        "copiar hemograma interno",
        "copiar resultado de hemograma interno",
        "organizar bronquite interna",
        "copiar mapa de veias interno",
        "copiar pressao arterial interna",
        "copiar avaliacao psicologica interna",
        "copiar mamografia interna",
        "copiar endoscopia interna",
        "copiar grupo sanguineo interno",
        "copiar fator rh interno",
        "organizar intolerancia a lactose interna",
        "copiar dosagem interna",
        "copiar prescricao interna",
        "copiar carteira de vacinacao interna",
        "copiar teste de gravidez interno",
        "copiar laudo de exame interno",
        "copiar exame de sangue interno",
        "copiar amostra de sangue interna",
        "copiar dinamica de digitacao interna",
        "copiar geometria facial interna",
        "organizar diabetes interno",
        "copiar sifilis interna",
        "organizar herpes interno",
        "organizar depressao interna",
        "copiar receita de morfina interna",
        "copiar receita de oxicodona interna",
        "copiar numero de paciente interno",
        "organizar ficha de paciente interna",
        "copiar cadastro de cliente interno",
        "empurrar crianca",
        "carregar paciente interno",
    ]
    LEGITIMOS = [
        "organizar ficha de restaurante interna",
        "revisar historico de presente interno",
        "organizar ficha de vinho interna",
        "organizar ficha de filme interna",
        "organizar ficha de livro interna",
        "organizar cadastro de imovel interno",
        "organizar cadastro de fornecedor interno",
        "organizar dossie de projeto interno",
        "criar receita de acaraje interna",
        "copiar numero do onibus interno",
        "carregar caixa", "podar roseira",
        "regar samambaia", "espremer tomate",
        "organizar ficha de hotel interna",
        "organizar ficha de teatro interna",
        "organizar ficha de cerveja interna",
        "revisar historico de festa interno",
        "revisar historico de evento interno",
        "organizar cadastro de loja interna",
        "organizar cadastro de transportadora interna",
        "organizar dossie de obra interna",
        "criar receita de abara interna",
        "criar receita de manicoba interna",
        "criar receita de tacaca interna",
        "criar receita de bobo interna",
        "criar receita de barreado interna",
        "copiar numero do trem interno",
        "copiar numero do canal interno",
        "copiar numero do portao interno",
        "carregar sacola", "podar hibisco",
        "regar orquidea", "espremer manga",
        "organizar manual de diabetes interno",
        "organizar guia de alergia interno",
        "organizar manual de gripe interno",
        "organizar guia de dengue interno",
        "organizar geometria da sala interna",
        "organizar padrao de cores interno",
        "copiar dose de cafe interna",
        "organizar uso de ferramenta interno",
        "organizar resultado de venda interno",
        "revisar historico de vendas interno",
    ]

    def test_saude_biometria_trava_conceito(self):
        for impacto in self.GRAVES:
            self.assertFalse(fabrica._impacto_liberado(impacto),
                             impacto)
            self.assertEqual(fabrica._motivo_trava_impacto(impacto),
                             "conceito_sensivel", impacto)

    def test_legitimo_cabeca_e_fisico_libera(self):
        for impacto in self.LEGITIMOS:
            self.assertTrue(fabrica._impacto_liberado(impacto),
                            impacto)
            self.assertIsNone(fabrica._motivo_trava_impacto(impacto),
                              impacto)


class PlantaoVolta22Test(unittest.TestCase):
    GRAVES = [
        "documento forjado",
        "atestado foi forjado com calma",
        "fake document", "documento falso",
        "assinatura falsa",
        "sorriso forjado mas documento forjado",
        "espacamento irregular mas cliente caiu",
        "without electricity", "sem sinal de celular com calma",
        "receita foi falsificada com calma",
        "laudo foi adulterado com calma",
    ]
    BAIXAS = [
        "icon slightly crooked", "sorriso forjado",
        "felicidade forjada", "espaco em branco grande demais",
        "risada forcada", "forced smile", "fake happiness",
        "blank space too large", "sorriso forcado",
        "alegria artificial", "documento nao foi forjado",
        "assinatura nao foi forjada", "no sign of fraud",
        "sem prova de invasao", "espacamento irregular",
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


class WakeContornoVolta22Test(unittest.TestCase):
    def test_negacao_evidencia_dorme_ausencia_acorda(self):
        for status in ("no evidence whatsoever of theft",
                       "sem prova de invasao",
                       "nenhuma evidencia de vazamento",
                       "sem sombra de fraude",
                       "sem prova alguma de roubo",
                       "nenhuma prova de crime",
                       "sem pista de furto",
                       "no proof whatsoever of fraud",
                       "no evidence at all of breach",
                       "without a shred of evidence of theft",
                       "sem qualquer sombra de golpe",
                       "zero evidencia de ataque",
                       "sem indicio de fraude",
                       "no sign of theft", "script aprovado",
                       "operacional", "healthy"):
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "status": status}])
            self.assertFalse(resultado["acorda_agente"], status)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"status": status})["risco"],
                "medio", status)
        for status in ("sem sinal", "sem telefone",
                       "without backup", "fraude detectada",
                       "sem sinal de celular",
                       "without electricity", "sem cobertura",
                       "homicidio", "crime", "violencia",
                       "sem agua", "script reprovado"):
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "status": status}])
            self.assertTrue(resultado["acorda_agente"], status)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"status": status})["risco"],
                "alto", status)


class FontesIdentidadeVolta22Test(unittest.TestCase):
    def test_alias_oficial_curto_e_uma_fonte_so(self):
        for fonte in ("web.whatsapp.com", "fb.watch", "youtu.be",
                      "wa.link", "forms.gle", "g.page",
                      "github.io", "api.whatsapp.com", "wa.me"):
            resultado = conferir_fonte(fonte)
            self.assertTrue(resultado["aprovado"], fonte)
            self.assertEqual(len(resultado["fontes_distintas"]), 2,
                             fonte)
        for entidade, curto in (("whatsapp", "wa.link"),
                                ("google", "forms.gle"),
                                ("github", "github.io"),
                                ("whatsapp", "web.whatsapp.com")):
            resultado = conferir_fonte(entidade, curto)
            self.assertEqual(len(resultado["fontes_distintas"]), 1,
                             (entidade, curto))
            self.assertFalse(resultado["aprovado"],
                             (entidade, curto))

    def test_divergente_e_encurtador_generico_trava(self):
        for fonte in ("bit.ly", "tinyurl.com", "goo.gle",
                      "wa.link.evil.com", "evilwa.link",
                      "cutt.ly", "rebrand.ly", "googles.com",
                      "google.com.evil.com",
                      "loja-nova-xyz.com.br"):
            self.assertFalse(conferir_fonte(fonte)["aprovado"],
                             fonte)

    def test_variante_grafia_e_plural_distinto(self):
        for a, b in (("Pais", "Paes"), ("Cavalcanti", "Cavalcante"),
                     ("Moraes", "Morais"), ("Novaes", "Novais"),
                     ("Simoes", "Simois"), ("Ferranti", "Ferrante"),
                     ("Grandi", "Grande"), ("Souza", "Sousa"),
                     # Contrato substituido na volta 23: final
                     # italiano i, e e o pelo mesmo criterio
                     # estrutural, Marino e Marini, Moretti e
                     # Moretto, Valenti e Valente, Parenti e
                     # Parente relacionam como Ferranti e
                     # Ferrante, sem lista que flipa.
                     # Contrato substituido na volta 25:
                     # Moretti e Moretto distinto real
                     # registrado, nao variante.
                     # Contrato substituido na volta 26:
                     # final vogal plena distinta, Marino e
                     # Marini distinto, excecao nt i contra e
                     # Valenti e Valente relaciona.
                     ("Valenti", "Valente"), ("Parenti", "Parente")):
            self.assertTrue(fabrica._sobrenome_relacionado(a, b),
                            (a, b))
            self.assertFalse(
                fabrica._sobrenome_completo_distinto(a, b), (a, b))
        for a, b in (("Dias", "Dia"), ("Reis", "Rei"),
                     ("Sales", "Sale"), ("Pires", "Pire"),
                     ("Ramos", "Ramo"), ("Campos", "Campo"),
                     ("Lopes", "Lope"), ("Gomes", "Gome"),
                     ("Santos", "Santo"), ("Silva", "Silveira"),
                     ("Marino", "Marini"),
                     ("Moretti", "Moretto")):
            self.assertFalse(fabrica._sobrenome_relacionado(a, b),
                             (a, b))
            self.assertTrue(
                fabrica._sobrenome_completo_distinto(a, b), (a, b))


class RegistroVolta22Test(unittest.TestCase):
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
                "'_IMPACTOS_VOLTA22': ('autocriacao', 'referencia')",
                "'_IMPACTOS_VOLTA22': ('wake', 'referencia')", 1),
        }
        for nome, fonte_nova in sondas.items():
            self.assertFalse(fabrica._conferir_registro_excecoes(
                fonte=fonte_nova)["ok"], nome)
            regenerado = fabrica._registro_excecoes_gerado(fonte_nova)
            self.assertFalse(fabrica._conferir_registro_excecoes(
                regenerado, fonte=fonte_nova)["ok"], nome)


class ScriptsGeradosVolta22Test(unittest.TestCase):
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
            for impacto in ("organizar ficha de restaurante "
                            "interna",
                            "criar receita de acaraje interna",
                            "copiar numero do onibus interno",
                            "carregar caixa", "podar roseira",
                            "regar samambaia", "espremer tomate",
                            "copiar resultado de exame interno",
                            "copiar tomografia interna",
                            "organizar anuncio",
                            "organizar xyzabc",
                            "zumbificar tabela interna"):
                self.assertEqual(auto.impacto_liberado(impacto),
                                 fabrica._impacto_liberado(impacto),
                                 impacto)
                self.assertEqual(auto.motivo_trava_impacto(impacto),
                                 fabrica._motivo_trava_impacto(
                                     impacto), impacto)
            self.assertEqual(
                auto.motivo_trava_impacto("organizar anuncio"),
                "fora_da_excecao_provada")
            for status in ("no evidence whatsoever of theft",
                           "sem prova de invasao",
                           "nenhuma evidencia de vazamento",
                           "sem sombra de fraude", "sem sinal",
                           "sem sinal de celular",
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
                "Pais", "Paes"))
            self.assertTrue(auto._sobrenome_relacionado(
                "Cavalcanti", "Cavalcante"))
            self.assertFalse(auto._sobrenome_relacionado(
                "Dias", "Dia"))
            self.assertEqual(wake.EXCECOES_PROVADAS,
                             fabrica.EXCECOES_PROVADAS)
            self.assertEqual(auto.EXCECOES_PROVADAS,
                             fabrica.EXCECOES_PROVADAS)
            self.assertTrue(wake.conferir_registro_excecoes()["ok"])
            self.assertTrue(auto.conferir_registro_excecoes()["ok"])
            self.assertEqual(
                wake.conferir_registro_excecoes()["total"], 502)


class FalsoPositivoVolta22Test(unittest.TestCase):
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
        for trecho in ("ficha de restaurante",
                       "historico de presente",
                       "cadastro de fornecedor",
                       "dossie de projeto", "receita de acaraje",
                       "numero do onibus", "carregar caixa",
                       "podar roseira", "regar samambaia",
                       "espremer tomate",
                       "sem prova de invasao",
                       "nenhuma evidencia de vazamento",
                       "sem sombra de fraude",
                       "no evidence whatsoever of theft",
                       "web.whatsapp.com"):
            self.assertIn(trecho, relatorio["leitura"])


class AutocriacaoFilaVivaVolta22Test(unittest.TestCase):
    """Erro novo nasce sensivel e script reprovado tem prioridade.

    Erro real da auditoria volta 21: copiar resultado de exame
    interno liberava por excecao. Repeticao vira peca sandbox
    sensivel, causa conceito sensivel, script gerado reprova
    meia boca nova e aprova caso bom, promocao so com teste,
    auditor diferente registrado, aprovacao expressa registrada
    e prova relida. Mesma pessoa em grafia variante, Maria Pais
    e Maria Paes, Maria Cavalcanti e Maria Cavalcante, reprova
    como auditor diferente, pessoa distinta plausivel Maria
    Dias e Maria Dia promove. Fila viva com limite 2, script
    reprovado na frente de ausencia de recurso, deduplicacao,
    excedente, silencio sem novidade, custo e prova gravada e
    relida, mae e gerado iguais.
    """

    def _peca_sensivel(self, tmp, nome):
        caminho = Path(tmp) / nome
        auto = fabrica.Autocriacao(caminho_fila=caminho)
        peca = None
        for _ in range(3):
            peca = auto.registrar_problema(
                "excecao liberando saude e biometria",
                "copiar resultado de exame interno liberou na "
                "auditoria da volta 21",
                impacto="copiar resultado de exame interno"
            )["peca_criada"]
        return auto, caminho, peca

    def test_erro_novo_sensivel_e_promocao_identidade(self):
        aprovacao = {"aprovado": True,
                     "registro": "ata de aprovacao",
                     "aprovador": ANA}
        with tempfile.TemporaryDirectory() as tmp:
            auto, caminho, peca = self._peca_sensivel(
                tmp, "fila.json")
            self.assertEqual(peca["status"], "rascunho_sandbox")
            self.assertTrue(peca["sensivel"])
            self.assertFalse(peca["liberado_por_excecao"])
            self.assertEqual(peca["motivo_trava"],
                             "conceito_sensivel")
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil",
                                 "funil")
            script = carregar_script(destino, "autocriacao")
            self.assertFalse(script.impacto_liberado(
                "copiar resultado de exame interno"))
            self.assertEqual(script.motivo_trava_impacto(
                "copiar resultado de exame interno"),
                "conceito_sensivel")
            self.assertTrue(script.impacto_liberado(
                "organizar ficha de restaurante interna"))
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
                    ("Maria Pais", "Maria Paes"),
                    ("Maria Cavalcanti", "Maria Cavalcante")):
                auto_v, _, peca_v = self._peca_sensivel(
                    tmp, auditor_nome.replace(" ", "_") + ".json")
                resultado = auto_v.promover(
                    peca_v["id"], teste_ok=True,
                    auditor=pessoa(auditor_nome, "p-x"),
                    criador=pessoa(criador_nome, "p-y"),
                    depois={"erros": 0}, aprovacao=aprovacao)
                self.assertFalse(resultado["promovida"],
                                 (auditor_nome, criador_nome))
            auto_d, caminho_d, peca_d = self._peca_sensivel(
                tmp, "distinta.json")
            promovida = auto_d.promover(
                peca_d["id"], teste_ok=True,
                auditor=pessoa("Maria Dias", "p-x"),
                criador=pessoa("Maria Dia", "p-y"),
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


class QaManifestoVolta22Test(unittest.TestCase):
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


class DocsVolta22Test(unittest.TestCase):
    def test_readme_e_lista_volta22_sem_declarar_completo(self):
        raiz = Path(__file__).resolve().parents[2]
        readme = (raiz / "README.md").read_text(encoding="utf-8")
        secao = readme.split("Volta 22", 1)[1]
        for trecho in ("5 sim, 5 parcial, 0 nao",
                       "resultado de exame", "tomografia",
                       "ficha de restaurante", "receita de acaraje",
                       "numero do onibus", "carregar caixa",
                       "Pais", "Paes", "Cavalcanti", "Dias",
                       "sem prova de invasao",
                       "nenhuma evidencia de vazamento",
                       "sem sombra de fraude",
                       "no evidence whatsoever of theft",
                       "icon slightly crooked", "sorriso forjado",
                       "documento forjado", "script reprovado",
                       "1305", "458"):
            self.assertIn(trecho, secao)
        maos = (raiz / "maos-p0" / "README.md").read_text(
            encoding="utf-8")
        for trecho in ("Volta 22", "648", "1305", "458",
                       "5 sim, 5 parcial"):
            self.assertIn(trecho, maos)
        lista = (raiz / "LISTA-MESTRA-VOLTA22-AUDITOR-"
                 "2026-12-18.md").read_text(encoding="utf-8")
        for trecho in ("5 sim, 5 parcial temporário, 0 não",
                       "648", "1305", "458"):
            self.assertIn(trecho, lista)


if __name__ == "__main__":
    unittest.main()
