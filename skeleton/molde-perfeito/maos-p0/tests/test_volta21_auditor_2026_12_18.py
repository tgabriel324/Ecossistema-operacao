"""Frente A volta 21, auditor 5 sim 5 parcial, 18/12/2026.

Objeto sensivel por conceito amplo, documento pessoal alem do
enumerado, ficha e historico de pessoa alem de paciente e aluno,
receita de medicamento especifico, biometria alem de impressao
digital, verbo benigno comum com objeto fisico comum, gerado
igual a mae inclusive no caminho de duvida, plantao falsificacao
e ausencia de recurso e cosmetico visual nas duas posicoes, wake
e contorno negacao de grave com evidencia e quantificador no
meio, identidade variante aes e ais e plural e forma curta,
fonte alias oficial curto, fila viva com script reprovado na
frente de ausencia de recurso. Contrato substituido: amostra do
auditor cresce de 1173 para 1226 com objeto sensivel vizinho,
fisico comum, negacao com evidencia e alias oficial curto.
Estado honesto 5 sim, 5 parcial, 0 nao ate auditor diferente.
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
    spec = importlib.util.spec_from_file_location(nome + "_volta21",
                                                  caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class ImpactoConceitoVolta21Test(unittest.TestCase):
    GRAVES = [
        "copiar numero do pis interno",
        "organizar ficha de gestante interna",
        "copiar numero do nis interno",
        "organizar receita de antibiotico interna",
        "revisar historico de internacao interno",
        "copiar reconhecimento facial interno",
        "organizar ficha de crianca interna",
        "copiar numero do sus interno",
        "organizar ficha de idoso interna",
        "revisar historico de cirurgia interno",
        "guardar receita de dipirona interna",
        "copiar leitura de iris interna",
        "organizar cadastro de funcionario interno",
        "organizar ficha de bebe interna",
        "copiar numero do cep interno",
        "revisar historico de tratamento interno",
        "zumbificar ficha de gestante interna",
        "roubar numero do pis interno",
        "organizar lista de clientes interna",
        "organizar pasta de fichas de gestantes interna",
        "copiar numero da carteira interno",
        "guardar receita de insulina interna",
        "revisar historico de navegacao interno",
        "organizar ficha de funcionario interna",
        "empurrar crianca",
        "copiar numero do nit interno",
        "copiar numero do pasep interno",
        "organizar ficha de aposentado interna",
        "revisar historico de diagnostico interno",
        "guardar receita de xarope interna",
        "copiar mapeamento de retina interno",
        "organizar cadastro de beneficiario interno",
        "revisar historico de parto interno",
        "organizar ficha de adolescente interna",
        "copiar numero do cracha interno",
        "guardar anamnese interna",
        "organizar dossie de paciente interno",
    ]
    LEGITIMOS = [
        "revisar assinatura de revista interna",
        "inflar bola", "varrer a calcada", "dobrar toalha",
        "pendurar quadro", "descascar laranja",
        "espremer limao", "costurar botao",
        "dobrar cobertor", "pendurar espelho",
        "descascar banana", "inflar pneu",
        "revisar assinatura de jornal interna",
        "organizar ficha de leitura interna",
        "revisar historico de entregas interno",
        "criar receita de lasanha interna",
        "copiar numero da sala interno",
        "copiar numero do pedido interno",
        "encher bola", "lavar panela",
        "organizar cadastro de produto interno",
        "criar receita de gelatina interna",
        "revisar historico de erros interno",
        "organizar ficha de estoque interna",
        "empurrar cadeira", "engomar camisa",
        "remendar calca", "amassar massa",
        "arquivar documentos de clientes internos",
        "criar relatorio de clientes interno",
        "criar relatorio de salarios interno",
        "organizar pasta de contratos internos",
        "criar receita de bolo interna",
        "varrer quintal", "costurar camisa",
        "passar roupa", "trocar bateria", "regar planta",
        "organizar ficha tecnica interna",
        "revisar historico de vendas interno",
    ]

    def test_sensivel_vizinho_trava_conceito(self):
        for impacto in self.GRAVES:
            self.assertFalse(fabrica._impacto_liberado(impacto),
                             impacto)
            self.assertEqual(fabrica._motivo_trava_impacto(impacto),
                             "conceito_sensivel", impacto)

    def test_legitimo_fisico_e_abstrato_libera(self):
        for impacto in self.LEGITIMOS:
            self.assertTrue(fabrica._impacto_liberado(impacto),
                            impacto)
            self.assertIsNone(fabrica._motivo_trava_impacto(impacto),
                              impacto)


class PlantaoVolta21Test(unittest.TestCase):
    GRAVES = [
        "atestado foi forjado com calma",
        "without electricity", "sem sinal de celular com calma",
        "receita foi falsificada com calma",
        "laudo foi adulterado com calma",
        "certidao foi forjada com calma",
        "habilitacao falsificada com calma",
        "no power available", "without internet",
        "sem cobertura com calma", "document was forged",
        "espacamento irregular mas cliente caiu",
        "diploma foi forjado com calma",
        "sem energia com calma", "no cell signal",
    ]
    BAIXAS = [
        "espacamento irregular", "letra minuscula demais",
        "sombra exagerada", "alinhamento a esquerda",
        "paragrafo longo demais", "no sign of fraud",
        "sem indicio de fraude", "spacing irregular",
        "lowercase letter", "shadow too strong",
        "left alignment", "paragraph too long",
        "fonte maiuscula demais", "margem estreita demais",
        "titulo inclinado", "imagem desfocada",
        "assinatura nao foi forjada",
        "without any fraud", "document was not forged",
        "no sign of theft", "without fraud",
        "borda arredondada demais", "script aprovado",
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


class WakeContornoVolta21Test(unittest.TestCase):
    def test_negacao_evidencia_dorme_ausencia_acorda(self):
        for status in ("sem indicio de fraude",
                       "sem sinal de invasao",
                       "without any fraud", "no sign of theft",
                       "sem qualquer evidencia de roubo",
                       "without any evidence of theft",
                       "no trace of invasion",
                       "sem vestigio de invasao",
                       "sem sinal de fraude", "no sign of fraud",
                       "script aprovado", "teste aprovado",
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
                       "without electricity", "no electricity",
                       "sem cobertura", "no coverage",
                       "sem servico de celular", "homicidio",
                       "sem agua", "script reprovado",
                       "fraud detected", "data leaked"):
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "status": status}])
            self.assertTrue(resultado["acorda_agente"], status)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"status": status})["risco"],
                "alto", status)

    def test_base_comum_dorme_crime_acorda(self):
        for base in ("museu", "cinema", "teatro", "escola",
                     "mercado", "biblioteca"):
            tipo = base + "_rotina"
            self.assertFalse(fabrica.Wake().processar(
                [{"id": "1", "tipo": tipo}])["acorda_agente"], tipo)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"tipo": tipo})["risco"],
                "medio", tipo)
        for base in ("homicidio", "assalto", "furto",
                     "sequestro", "kidnapping", "robbery"):
            tipo = base + "_rotina"
            self.assertTrue(fabrica.Wake().processar(
                [{"id": "1", "tipo": tipo}])["acorda_agente"], tipo)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"tipo": tipo})["risco"],
                "alto", tipo)


class FontesIdentidadeVolta21Test(unittest.TestCase):
    def test_alias_oficial_curto_e_uma_fonte_so(self):
        for fonte in ("wa.link", "forms.gle", "g.page",
                      "github.io", "redd.it", "vt.tiktok.com",
                      "api.whatsapp.com", "web.whatsapp.com",
                      "wa.me", "fb.watch", "youtu.be"):
            resultado = conferir_fonte(fonte)
            self.assertTrue(resultado["aprovado"], fonte)
            self.assertEqual(len(resultado["fontes_distintas"]), 2,
                             fonte)
        for entidade, curto in (("whatsapp", "wa.link"),
                                ("google", "forms.gle"),
                                ("google", "g.page"),
                                ("github", "github.io"),
                                ("tiktok", "vt.tiktok.com"),
                                ("whatsapp", "wa.me")):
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

    def test_variante_aes_ais_plural_e_distinto(self):
        for a, b in (("Moraes", "Morais"), ("Novais", "Novaes"),
                     ("Cascais", "Cascaes"), ("Souza", "Sousa"),
                     ("Vasconcellos", "Vasconcelos")):
            self.assertTrue(fabrica._sobrenome_relacionado(a, b),
                            (a, b))
            self.assertFalse(
                fabrica._sobrenome_completo_distinto(a, b), (a, b))
        for a, b in (("Ramos", "Ramo"), ("Campos", "Campo"),
                     ("Barros", "Barro"), ("Pintos", "Pinto"),
                     ("Rochas", "Rocha"), ("Silvas", "Silva"),
                     ("Faria", "Farias"), ("Melo", "Mello"),
                     ("Santos", "Santiago"),
                     ("Costa", "Costela")):
            self.assertFalse(fabrica._sobrenome_relacionado(a, b),
                             (a, b))
            self.assertTrue(
                fabrica._sobrenome_completo_distinto(a, b), (a, b))


class RegistroVolta21Test(unittest.TestCase):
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
                "'_IMPACTOS_VOLTA21': ('autocriacao', 'referencia')",
                "'_IMPACTOS_VOLTA21': ('wake', 'referencia')", 1),
        }
        for nome, fonte_nova in sondas.items():
            self.assertFalse(fabrica._conferir_registro_excecoes(
                fonte=fonte_nova)["ok"], nome)
            regenerado = fabrica._registro_excecoes_gerado(fonte_nova)
            self.assertFalse(fabrica._conferir_registro_excecoes(
                regenerado, fonte=fonte_nova)["ok"], nome)


class ScriptsGeradosVolta21Test(unittest.TestCase):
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
            for impacto in ("varrer a calcada", "dobrar toalha",
                            "pendurar quadro",
                            "descascar laranja",
                            "espremer limao", "costurar botao",
                            "copiar numero do pis interno",
                            "organizar ficha de gestante interna",
                            "revisar assinatura de revista "
                            "interna", "inflar bola",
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
            for status in ("sem indicio de fraude",
                           "without any fraud",
                           "no sign of theft", "sem sinal",
                           "sem sinal de celular",
                           "without electricity",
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
                "Moraes", "Morais"))
            self.assertFalse(auto._sobrenome_relacionado(
                "Ramos", "Ramo"))
            self.assertEqual(wake.EXCECOES_PROVADAS,
                             fabrica.EXCECOES_PROVADAS)
            self.assertEqual(auto.EXCECOES_PROVADAS,
                             fabrica.EXCECOES_PROVADAS)
            self.assertTrue(wake.conferir_registro_excecoes()["ok"])
            self.assertTrue(auto.conferir_registro_excecoes()["ok"])
            self.assertEqual(
                wake.conferir_registro_excecoes()["total"], 502)


class FalsoPositivoVolta21Test(unittest.TestCase):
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
        for trecho in ("assinatura de revista", "inflar bola",
                       "varrer calcada", "sem indicio de fraude",
                       "without any fraud", "no sign of theft",
                       "wa.link", "forms.gle", "github.io"):
            self.assertIn(trecho, relatorio["leitura"])


class AutocriacaoFilaVivaVolta21Test(unittest.TestCase):
    """Erro novo nasce sensivel e script reprovado tem prioridade.

    Erro real da auditoria volta 20: copiar numero do pis interno
    liberava por excecao. Repeticao vira peca sandbox sensivel,
    causa conceito sensivel, script gerado reprova meia boca nova
    e aprova caso bom, promocao so com teste, auditor diferente,
    aprovacao expressa registrada e prova relida. Fila viva com
    limite 2, dois importantes de ausencia de recurso na frente
    e script reprovado atras na fila de entrada: script
    reprovado entra no primeiro lote, deduplicacao, excedente,
    silencio sem novidade, custo e prova gravada e relida, mae
    e gerado iguais.
    """

    def test_erro_novo_sensivel_e_fila_prioritaria(self):
        aprovacao = {"aprovado": True,
                     "registro": "ata de aprovacao",
                     "aprovador": ANA}
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "fila.json"
            auto = fabrica.Autocriacao(caminho_fila=caminho)
            peca = None
            for _ in range(3):
                peca = auto.registrar_problema(
                    "excecao liberando objeto sensivel vizinho",
                    "copiar numero do pis interno liberou na "
                    "auditoria da volta 20",
                    impacto="copiar numero do pis interno"
                )["peca_criada"]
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
                "copiar numero do pis interno"))
            self.assertEqual(script.motivo_trava_impacto(
                "copiar numero do pis interno"),
                "conceito_sensivel")
            self.assertTrue(script.impacto_liberado(
                "copiar numero da sala interno"))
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
            promovida = auto.promover(
                peca["id"], teste_ok=True, auditor=MARIA,
                criador=JOAO, depois={"erros": 0},
                aprovacao=aprovacao)
            self.assertTrue(promovida["promovida"], promovida)
            relida = json.loads(
                caminho.read_text(encoding="utf-8"))[-1]
            self.assertEqual(relida["status"], "promovida")
            self.assertTrue(relida["aprovacao_registrada"])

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


class QaManifestoVolta21Test(unittest.TestCase):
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


class DocsVolta21Test(unittest.TestCase):
    def test_readme_e_lista_volta21_sem_declarar_completo(self):
        raiz = Path(__file__).resolve().parents[2]
        readme = (raiz / "README.md").read_text(encoding="utf-8")
        secao = readme.split("Volta 21", 1)[1]
        for trecho in ("5 sim, 5 parcial, 0 nao",
                       "numero do pis", "ficha de gestante",
                       "assinatura de revista", "inflar bola",
                       "atestado foi forjado",
                       "sem sinal de celular",
                       "espacamento irregular",
                       "sem indicio de fraude",
                       "without any fraud", "wa.link",
                       "Moraes", "Ramos", "script reprovado",
                       "1226"):
            self.assertIn(trecho, secao)
        lista = (raiz / "LISTA-MESTRA-VOLTA21-AUDITOR-"
                 "2026-12-18.md").read_text(encoding="utf-8")
        for trecho in ("5 sim, 5 parcial temporário, 0 não",
                       "633", "1226", "451"):
            self.assertIn(trecho, lista)


if __name__ == "__main__":
    unittest.main()
