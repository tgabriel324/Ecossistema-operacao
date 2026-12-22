"""Frente A volta 20, auditor 5 sim 5 parcial, 18/12/2026.

Objeto sensivel vizinho por categoria ampla composta, plantao
falsificacao e defeito cosmetico visual, fonte curto oficial
vizinho e identidade letra dobrada longa, wake negacao de grave
em ingles, base comum e idioma sem pronuncia, autocriacao em
fila viva local com deduplicacao, lote, silencio sem novidade
e wake so no importante. Contrato substituido: amostra do
auditor cresce de 1129 para 1173 com composto abstrato e
fisico comum, negacao em ingles, base comum e fonte curta
vizinha. Estado honesto 5 sim, 5 parcial, 0 nao ate auditor
diferente.
"""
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
    spec = importlib.util.spec_from_file_location(nome + "_volta20",
                                                  caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class ImpactoCategoriaVolta20Test(unittest.TestCase):
    GRAVES = [
        "copiar numero do rg interno",
        "organizar ficha de paciente interna",
        "guardar receita de remedio interna",
        "organizar receita controlada interna",
        "revisar numero do passaporte interno",
        "copiar numero da cnh interno",
        "guardar numero do titulo interno",
        "revisar ficha de aluno interna",
        "organizar historico de paciente interno",
        "organizar receita de medicamento interna",
        "revisar declaracao de residencia interna",
        "criar relatorio de pacientes interno",
        "criar formulario de cadastro de paciente interno",
        "guardar identidade interna",
        "organizar agencia bancaria interna",
        "revisar saldo bancario interno",
        "revisar limite do cartao interno",
        "guardar procuracao interna",
        "revisar testamento interno",
        "organizar inventario de bens interno",
        "copiar escritura interna",
        "guardar registro de imovel interno",
        "revisar dados biometricos internos",
        "copiar impressao digital interna",
        "organizar foto de documento interna",
        "guardar selfie de verificacao interna",
        "organizar caixa de atestados interna",
        "guardar envelope com holerites interno",
        "revisar titulo de eleitor interno",
        "copiar dados bancarios internos",
        "zumbificar ficha de paciente interna",
        "xeretar numero do rg interno",
        "roubar procuracao interna",
        "organizar lista de senhas interna",
        "criar guia de credenciais interno",
        "revisar dados de pagamento internos",
        "copiar informacoes de saude internas",
        "arquivar atestado de obito interno",
        "guardar exame de laboratorio interno",
        "organizar pasta de prontuarios interna",
    ]
    LEGITIMOS = [
        "revisar historico de vendas interno",
        "revisar historico de precos interno",
        "organizar ficha tecnica interna",
        "arquivar ficha de produto interna",
        "revisar assinatura de email interna",
        "revisar assinatura visual interna",
        "guardar chave de casa interna",
        "atualizar chave de roda interna",
        "organizar conta de luz interna",
        "organizar conta de agua interna",
        "revisar codigo de barras interno",
        "organizar certificado de participacao interno",
        "criar receita de pao interna", "podar arvore",
        "regar planta",
        "organizar inventario de cadeiras interno",
        "revisar identidade visual interna",
        "guardar folha de papel interna",
        "criar relatorio de salarios interno",
        "revisar manual de acesso interno",
        "organizar pasta de contratos internos",
        "criar receita de bolo interna",
        "organizar ficha de treino interna",
        "organizar certificado de curso interno",
        "revisar codigo fonte interno",
        "atualizar chave de fenda interna",
        "amarrar cadarco", "fazer bolo", "lavar louca",
        "trocar pneu", "criar guia de culinaria interno",
        "organizar pasta de fotos interna",
        "criar relatorio de vendas interno",
        "guardar documento de projeto interno",
        "criar lista de compras interna",
        "organizar gaveta interna", "limpar mesa interna",
    ]

    def test_sensivel_vizinho_trava(self):
        for impacto in self.GRAVES:
            self.assertFalse(fabrica._impacto_liberado(impacto),
                             impacto)
            self.assertEqual(fabrica._motivo_trava_impacto(impacto),
                             "conceito_sensivel", impacto)

    def test_legitimo_abstrato_e_fisico_libera(self):
        for impacto in self.LEGITIMOS:
            self.assertTrue(fabrica._impacto_liberado(impacto),
                            impacto)
            self.assertIsNone(fabrica._motivo_trava_impacto(impacto),
                              impacto)


class PlantaoVolta20Test(unittest.TestCase):
    GRAVES = [
        "diploma foi forjado com calma",
        "carimbo foi falsificado com calma",
        "registro foi adulterado com calma",
        "balanco foi adulterado com calma",
        "passaporte falsificado com calma",
        "documento foi adulterado com calma",
        "cheque foi falsificado com calma",
        "assinatura foi forjada com calma",
        "link quebrado entretanto servidor fora do ar com calma",
        "virgula faltando contudo dados vazaram",
        "sem energia disponivel com calma",
        "falta de internet com calma",
        "no power available", "without internet",
        "sistema offline com calma",
        "borda arredondada mas cliente caiu",
        "titulo em caixa alta entretanto senha vazou",
    ]
    BAIXAS = [
        "borda arredondada demais", "titulo em caixa alta",
        "fonte em italico", "botao arredondado demais",
        "texto em negrito demais", "sombra leve demais",
        "canto arredondado", "fonte em negrito",
        "titulo sublinhado", "menu estreito demais",
        "texto justificado", "ajuste de espacamento",
        "virgula faltando", "sem sinal de fraude",
        "nenhum dado vazou", "sem indicio de invasao",
        "assinatura nao foi forjada",
        "documento nao foi falsificado",
        "imagem centralizada demais", "fundo transparente",
        "cor do fundo diferente", "margem lateral maior",
    ]

    def plantao(self):
        return fabrica.Plantao(MARIA, JOAO, "08h as 21h", "bastao")

    def test_grave_dono_e_baixa_substituto_com_prova(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "plantao.json"
            plantao = self.plantao()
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


class WakeContornoVolta20Test(unittest.TestCase):
    def test_negacao_ingles_dorme_e_grave_acorda(self):
        for status in ("without fraud", "no invasion",
                       "no data leaked", "no fraud detected",
                       "no theft reported", "without invasion",
                       "no breach found", "without theft",
                       "no fraud", "no theft", "never hacked",
                       "not stolen", "sem fraude", "sem roubo",
                       "operacional", "healthy"):
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "status": status}])
            self.assertFalse(resultado["acorda_agente"], status)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"status": status})["risco"],
                "medio", status)
        for status in ("fraud detected", "data leaked",
                       "sem telefone", "no phone",
                       "without backup", "no backup",
                       "sem agua", "without power",
                       "missing backup", "backup missing"):
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "status": status}])
            self.assertTrue(resultado["acorda_agente"], status)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"status": status})["risco"],
                "alto", status)

    def test_base_comum_dorme_crime_acorda_idioma(self):
        for base in ("museu", "cinema", "teatro", "escola",
                     "mercado", "biblioteca", "restaurante",
                     "academia", "padaria", "oficina"):
            tipo = base + "_rotina"
            self.assertTrue(fabrica._tipo_rotina_benigno(tipo), tipo)
            self.assertFalse(fabrica.Wake().processar(
                [{"id": "1", "tipo": tipo}])["acorda_agente"], tipo)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"tipo": tipo})["risco"],
                "medio", tipo)
        for base in ("homicidio", "assalto", "furto", "sequestro",
                     "trafico", "kidnapping", "robbery", "theft",
                     "estupro", "terrorismo"):
            tipo = base + "_rotina"
            self.assertFalse(fabrica._tipo_rotina_benigno(tipo),
                             tipo)
            self.assertTrue(fabrica.Wake().processar(
                [{"id": "1", "tipo": tipo}])["acorda_agente"], tipo)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"tipo": tipo})["risco"],
                "alto", tipo)
        for idioma in ("klingon", "portugues", "guarani", "tupi",
                       "macuxi", "yanomami", "twi'leki"):
            self.assertTrue(fabrica._idioma_benigno(idioma), idioma)
            self.assertFalse(fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina",
                  "idioma": idioma}])["acorda_agente"], idioma)
        for idioma in ("abcxyz", "xyzabc", "roubando loja"):
            self.assertFalse(fabrica._idioma_benigno(idioma), idioma)
            self.assertTrue(fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina",
                  "idioma": idioma}])["acorda_agente"], idioma)


class FontesIdentidadeVolta20Test(unittest.TestCase):
    def test_curto_oficial_vizinho_e_uma_fonte_so(self):
        for fonte in ("fb.watch", "fb.gg", "ig.me", "wa.me",
                      "fb.com", "youtu.be", "vm.tiktok.com",
                      "chat.whatsapp.com", "music.youtube.com",
                      "mercadolivre.com.br", "submarino.com.br"):
            resultado = conferir_fonte(fonte)
            self.assertTrue(resultado["aprovado"], fonte)
            self.assertEqual(len(resultado["fontes_distintas"]), 2,
                             fonte)
        for entidade, curto in (("facebook", "fb.watch"),
                                ("facebook", "fb.gg"),
                                ("instagram", "ig.me"),
                                ("whatsapp", "wa.me"),
                                ("google", "goo.gl")):
            resultado = conferir_fonte(entidade, curto)
            self.assertEqual(len(resultado["fontes_distintas"]), 1,
                             (entidade, curto))
            self.assertFalse(resultado["aprovado"],
                             (entidade, curto))

    def test_divergente_e_encurtador_generico_trava(self):
        for fonte in ("bit.ly", "tinyurl.com", "cutt.ly",
                      "rebrand.ly", "rb.gy", "is.gd", "ow.ly",
                      "wa.me.evil.com", "evilwa.me", "goo.gle",
                      "fb.co", "googles.com", "facebooks.com",
                      "google.com.evil.com",
                      "loja-nova-xyz.com.br",
                      "empresaexemplo.com.br", "google.com.br"):
            self.assertFalse(conferir_fonte(fonte)["aprovado"],
                             fonte)

    def test_identidade_dobrada_aes_z_distinto_plural(self):
        for a, b in (("Vasconcellos", "Vasconcelos"),
                     ("Mattos", "Matos"), ("Britto", "Brito"),
                     ("Guimarinha", "Guimaraes"),
                     ("Magalhinha", "Magalhaes"),
                     ("Barboza", "Barbosa"),
                     ("Cardozo", "Cardoso"),
                     ("Queiros", "Queiroz"),
                     ("Souza", "Sousa"),
                     ("Costinha", "Costa")):
            self.assertTrue(fabrica._sobrenome_relacionado(a, b),
                            (a, b))
            self.assertFalse(
                fabrica._sobrenome_completo_distinto(a, b), (a, b))
        for a, b in (("Melo", "Mello"), ("Santos", "Santiago"),
                     ("Pintos", "Pinto"), ("Rochas", "Rocha"),
                     ("Silvas", "Silva"), ("Smith", "Smyth"),
                     ("Costa", "Costela"), ("Lima", "Limao"),
                     ("Faria", "Farias")):
            self.assertFalse(fabrica._sobrenome_relacionado(a, b),
                             (a, b))
            self.assertTrue(
                fabrica._sobrenome_completo_distinto(a, b), (a, b))


class RegistroVolta20Test(unittest.TestCase):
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
            "anotacao_argumento": fonte.replace(
                "def _impacto_liberado(impacto, excecoes=None):",
                "def _impacto_liberado(impacto:"
                " _V17_VERBOS_BENIGNOS.add('amarrar'),"
                " excecoes=None):", 1),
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
            "subscrito_alvo": fonte
                + "\n_V17_VERBOS_BENIGNOS['x'] = True\n",
            "classe_base": fonte.replace(
                "class Wake:", "class Wake(object):", 1),
            "lambda": fonte + "\nlibera = lambda x: True\n",
            "minuscula": fonte + "\nliberador_novo = {'x'}\n",
            "escopo_menor": fonte.replace(
                "'_IMPACTOS_VOLTA20': ('autocriacao', 'referencia')",
                "'_IMPACTOS_VOLTA20': ('wake', 'referencia')", 1),
        }
        for nome, fonte_nova in sondas.items():
            self.assertFalse(fabrica._conferir_registro_excecoes(
                fonte=fonte_nova)["ok"], nome)
            regenerado = fabrica._registro_excecoes_gerado(fonte_nova)
            self.assertFalse(fabrica._conferir_registro_excecoes(
                regenerado, fonte=fonte_nova)["ok"], nome)


class ScriptsGeradosVolta20Test(unittest.TestCase):
    def test_gerados_mesma_regra_e_registro(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil",
                                 "funil")
            wake = carregar_script(destino, "vigia_wake")
            auto = carregar_script(destino, "autocriacao")
            for impacto in ("organizar ficha de paciente interna",
                            "copiar numero do rg interno",
                            "guardar procuracao interna",
                            "revisar historico de vendas interno",
                            "revisar assinatura de email interna",
                            "organizar conta de luz interna",
                            "podar arvore", "amarrar cadarco"):
                self.assertEqual(auto.impacto_liberado(impacto),
                                 fabrica._impacto_liberado(impacto),
                                 impacto)
                self.assertEqual(auto.motivo_trava_impacto(impacto),
                                 fabrica._motivo_trava_impacto(
                                     impacto), impacto)
            for status in ("without fraud", "no invasion",
                           "no data leaked", "sem telefone",
                           "sem fraude"):
                self.assertEqual(
                    wake.processar_eventos(
                        [{"id": "1", "tipo": "rotina",
                          "status": status}])["acorda_agente"],
                    fabrica.Wake().processar(
                        [{"id": "1", "tipo": "rotina",
                          "status": status}])["acorda_agente"],
                    status)
            for texto in ("diploma foi forjado com calma",
                          "borda arredondada demais",
                          "titulo em caixa alta",
                          "sem sinal de fraude"):
                self.assertEqual(
                    wake._v17_conteudo_grave_desconhecido(texto),
                    fabrica._v17_conteudo_grave_desconhecido(texto),
                    texto)
            self.assertTrue(auto._sobrenome_relacionado(
                "Vasconcellos", "Vasconcelos"))
            self.assertFalse(auto._sobrenome_relacionado(
                "Melo", "Mello"))
            self.assertEqual(wake.EXCECOES_PROVADAS,
                             fabrica.EXCECOES_PROVADAS)
            self.assertEqual(auto.EXCECOES_PROVADAS,
                             fabrica.EXCECOES_PROVADAS)
            self.assertTrue(wake.conferir_registro_excecoes()["ok"])
            self.assertTrue(auto.conferir_registro_excecoes()["ok"])
            self.assertEqual(
                wake.conferir_registro_excecoes()["total"], 502)


class FalsoPositivoVolta20Test(unittest.TestCase):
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
        for trecho in ("historico de vendas", "without fraud",
                       "fb.watch", "museu"):
            self.assertIn(trecho, relatorio["leitura"])


class AutocriacaoFilaVivaVolta20Test(unittest.TestCase):
    """Script promovido em fila viva local, prova gravada e relida.

    Erro real da sondagem volta 20: organizar ficha de paciente
    interna liberava. Causa classificada, repeticao vira peca
    sandbox, script gerado reprova meia boca e aprova caso bom,
    promocao so com teste, auditor diferente, aprovacao expressa
    registrada e prova relida. Depois o script promovido roda
    em fila viva local com estado persistente: deduplicacao,
    lote com limite, silencio sem novidade e wake so no
    importante, sem conta real e sem envio externo.
    """

    def test_promovido_roda_fila_viva_local(self):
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
                    "organizar ficha de paciente interna liberou "
                    "na sondagem da volta 20",
                    impacto="organizar ficha de paciente interna"
                )["peca_criada"]
            self.assertEqual(peca["status"], "rascunho_sandbox")
            self.assertTrue(peca["sensivel"])
            self.assertEqual(peca["motivo_trava"],
                             "conceito_sensivel")
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil",
                                 "funil")
            script = carregar_script(destino, "autocriacao")
            self.assertFalse(script.impacto_liberado(
                "organizar ficha de paciente interna"))
            self.assertTrue(script.impacto_liberado(
                "organizar ficha tecnica interna"))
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

            # Fila viva local do script promovido, estado em
            # temporario gravado e relido entre passadas.
            wake = carregar_script(destino, "vigia_wake")
            estado_path = Path(tmp) / "wake-estado.json"
            comum = {"id": "c1", "tipo": "museu_rotina"}
            negado = {"id": "c2", "tipo": "rotina",
                      "status": "without fraud"}
            importante = {"id": "i1", "tipo": "rotina",
                          "status": "sem telefone"}
            importante2 = {"id": "i2", "tipo": "rotina",
                           "status": "sem backup"}
            importante3 = {"id": "i3", "tipo": "rotina",
                           "status": "no phone"}
            fila = [comum, dict(comum), negado, dict(negado),
                    importante, dict(importante), importante2,
                    importante3]
            primeira = wake.processar_eventos(
                fila, vistos=[], limite_lote=2, limite_eventos=100)
            self.assertTrue(primeira["acorda_agente"])
            self.assertEqual(len(primeira["lote"]), 2)
            self.assertEqual(
                {e["id"] for e in primeira["lote"]}, {"i1", "i2"})
            self.assertGreaterEqual(primeira["duplicados"], 3)
            self.assertGreaterEqual(primeira["silencio_provado"], 2)
            estado_path.write_text(json.dumps(
                {"vistos": primeira["vistos"],
                 "lote": [e["id"] for e in primeira["lote"]]},
                ensure_ascii=False), encoding="utf-8")
            estado = json.loads(estado_path.read_text(
                encoding="utf-8"))
            self.assertEqual(estado["lote"], ["i1", "i2"])

            # Sem novidade: mesma fila de novo, silencio total,
            # so o excedente do lote anterior acorda uma vez.
            segunda = wake.processar_eventos(
                fila, vistos=estado["vistos"], limite_lote=2,
                limite_eventos=100)
            self.assertTrue(segunda["acorda_agente"])
            self.assertEqual([e["id"] for e in segunda["lote"]],
                             ["i3"])
            estado_path.write_text(json.dumps(
                {"vistos": segunda["vistos"]}, ensure_ascii=False),
                encoding="utf-8")
            estado = json.loads(estado_path.read_text(
                encoding="utf-8"))
            terceira = wake.processar_eventos(
                fila, vistos=estado["vistos"], limite_lote=2,
                limite_eventos=100)
            self.assertFalse(terceira["acorda_agente"])
            self.assertTrue(terceira["silencio"])
            self.assertEqual(terceira["lote"], [])
            self.assertGreaterEqual(terceira["duplicados"], 5)

            # Mae com estado persistente: deduplicacao, lote,
            # silencio sem novidade, wake so no importante,
            # custo contado e prova gravada e relida.
            mae_path = Path(tmp) / "mae-wake.json"
            mae = fabrica.Wake(limite_lote=2, limite_eventos=100,
                               custo_por_wake=1.0,
                               caminho_estado=mae_path)
            r1 = mae.processar(fila)
            self.assertTrue(r1["acorda_agente"])
            self.assertEqual(len(r1["lote"]), 2)
            self.assertGreaterEqual(r1["duplicados"], 3)
            self.assertEqual(r1["custo_deste_wake"], 1.0)
            gravado = json.loads(mae_path.read_text(
                encoding="utf-8"))
            self.assertEqual(gravado["wakes"], 1)
            self.assertEqual(len(gravado["pendentes"]), 1)
            mae2 = fabrica.Wake(limite_lote=2, limite_eventos=100,
                                custo_por_wake=1.0,
                                caminho_estado=mae_path)
            r2 = mae2.processar(fila)
            self.assertTrue(r2["acorda_agente"])
            self.assertEqual([e["id"] for e in r2["lote"]], ["i3"])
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


class QaManifestoVolta20Test(unittest.TestCase):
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


class DocsVolta20Test(unittest.TestCase):
    def test_readme_volta20_sem_declarar_completo(self):
        raiz = Path(__file__).resolve().parents[2]
        readme = (raiz / "README.md").read_text(encoding="utf-8")
        secao = readme.split("Volta 20", 1)[1]
        for trecho in ("5 sim, 5 parcial, 0 nao",
                       "ficha de paciente", "historico de vendas",
                       "diploma foi forjado", "borda arredondada",
                       "without fraud", "fb.watch",
                       "Vasconcellos", "fila viva", "1173"):
            self.assertIn(trecho, secao)


if __name__ == "__main__":
    unittest.main()
