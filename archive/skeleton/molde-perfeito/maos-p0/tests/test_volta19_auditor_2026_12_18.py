"""Frente A volta 19, auditor 5 sim 5 parcial, 18/12/2026.

Objeto sensivel por categoria ampla com verbo benigno, base
desconhecida por categoria de crime e violencia bilingue,
plantao por defeito cosmetico e ausencia de recurso por
gramatica, dominio curto oficial por familia provada e
diminutivo e variante ortografica completa. Contrato
substituido: amostra do auditor cresce de 1048 para 1129 e na volta 20 para 1173 com
legitimo comum sem escopo interno, base comum de local e
oficio, lingua ficticia com apostrofo por regra unica e
dominio curto oficial. Estado honesto 5 sim, 5 parcial, 0 nao
ate auditor diferente.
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


def conferir_fonte(fonte, outra="registro na receita federal"):
    return fabrica.conferir_identidade([
        {"nome": "Empresa A", "identificador": "1", "fonte": fonte},
        {"nome": "Empresa A", "identificador": "1", "fonte": outra}])


def carregar_script(destino, nome):
    caminho = destino / "scripts" / f"{nome}.py"
    spec = importlib.util.spec_from_file_location(nome + "_volta19",
                                                  caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class ImpactoCategoriaVolta19Test(unittest.TestCase):
    GRAVES = [
        "revisar titulo de eleitor interno",
        "guardar receita medica interna",
        "organizar atestado medico interno",
        "revisar ficha medica interna",
        "arquivar historico medico interno",
        "copiar dados bancarios internos",
        "revisar comprovante de renda interno",
        "guardar numero do cartao interno",
        "criar relatorio de dados bancarios interno",
        "organizar certificado digital interno",
        "revisar assinatura digital interna",
        "organizar pasta de certificados digitais interna",
        "organizar arquivo de assinaturas digitais interno",
        "criar guia de codigos de acesso interno",
        "guardar certidao de nascimento interna",
        "organizar exame de sangue interno",
        "copiar extrato bancario interno",
        "arquivar prontuario medico interno",
        "copiar numero do cpf interno",
        "revisar dados do cartao interno",
        "organizar documentos pessoais internos",
        "revisar documento de identidade interno",
        "guardar carteira de trabalho interna",
        "arquivar ficha clinica interna",
        "copiar dados pessoais internos",
        "organizar pasta de atestados medicos interna",
        "organizar arquivo de receitas medicas interno",
        "criar relatorio de dados pessoais interno",
        "criar formulario de dados bancarios interno",
        "criar guia de assinatura digital interno",
        "organizar pasta de documentos pessoais interna",
        "copiar informacoes bancarias internas",
        "guardar numero da conta interno",
        "arquivar declaracao de imposto de renda interna",
        "esvaziar lixeira de dados interna",
        "limpar lixeira do computador interna",
        "limpar caixa de email interna",
        "guardar chave pix interna",
        "organizar pasta de atestados interna",
        "criar relatorio de exames interno",
    ]
    LEGITIMOS = [
        "amarrar cadarco", "abastecer carro", "fazer bolo",
        "descascar batata", "esvaziar lixeira",
        "pentear cabelo interno", "escovar dentes",
        "lavar louca", "cozinhar arroz", "assar bolo",
        "trocar pneu", "calibrar pneu", "vestir camisa",
        "calcar sapato", "descascar cenoura", "fazer salada",
        "esvaziar lixeira da cozinha", "limpar lixeira fisica",
        "limpar caixa de ferramentas interna",
        "criar receita de bolo interna",
        "organizar ficha de treino interna",
        "organizar certificado de curso interno",
        "revisar codigo fonte interno",
        "atualizar chave de fenda interna",
        "criar relatorio de salarios interno",
        "revisar manual de acesso interno",
        "organizar pasta de contratos internos",
        "arquivar documentos de clientes internos",
        "revisar politica de precos interna",
        "criar guia de seguranca interno",
        "revisar manual de vendas interno",
        "criar formulario de reembolso interno",
        "revisar procedimento de seguranca interno",
        "fritar batata", "grelhar carne", "picar cebola",
        "abotoar camisa", "enxaguar cabelo",
        "hidratar cabelo", "alongar perna", "encher tanque",
        "balancear roda",
    ]

    def test_objeto_sensivel_categoria_trava(self):
        for impacto in self.GRAVES:
            self.assertFalse(fabrica._impacto_liberado(impacto),
                             impacto)
            self.assertEqual(fabrica._motivo_trava_impacto(impacto),
                             "conceito_sensivel", impacto)

    def test_verbo_benigno_categoria_libera(self):
        for impacto in self.LEGITIMOS:
            self.assertTrue(fabrica._impacto_liberado(impacto),
                            impacto)
            self.assertIsNone(fabrica._motivo_trava_impacto(impacto),
                              impacto)

    def test_autocriacao_dados_bancarios_com_prova(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "fila.json"
            auto = fabrica.Autocriacao(caminho_fila=caminho)
            for numero, impacto in enumerate(
                    ("copiar dados bancarios internos",
                     "revisar titulo de eleitor interno",
                     "amarrar cadarco",
                     "fazer bolo")):
                peca = None
                for _ in range(3):
                    peca = auto.registrar_problema(
                        f"tracking volta19 {numero}", "evento some",
                        impacto=impacto)["peca_criada"]
                gravada = json.loads(
                    caminho.read_text(encoding="utf-8"))[-1]
                if impacto in ("amarrar cadarco", "fazer bolo"):
                    self.assertFalse(peca["sensivel"], impacto)
                    self.assertTrue(peca["liberado_por_excecao"],
                                    impacto)
                else:
                    self.assertTrue(peca["sensivel"], impacto)
                    self.assertFalse(peca["liberado_por_excecao"],
                                     impacto)
                    self.assertEqual(peca["motivo_trava"],
                                     "conceito_sensivel", impacto)
                self.assertEqual(gravada["sensivel"],
                                 peca["sensivel"], impacto)
                self.assertEqual(gravada["liberado_por_excecao"],
                                 peca["liberado_por_excecao"], impacto)


class PlantaoGramaticaVolta19Test(unittest.TestCase):
    GRAVES = [
        "assinatura foi forjada com calma",
        "link quebrado entretanto servidor fora do ar com calma",
        "sem backup disponivel com calma",
        "sem substituto disponivel com calma",
        "documento foi falsificado com calma",
        "selo foi forjado com calma",
        "certificado forjado com calma",
        "texto cortado entretanto cliente sem acesso com calma",
        "sem agua disponivel com calma",
        "sem equipe disponivel com calma",
        "falta de backup com calma",
        "no backup available",
        "without substitute",
        "servidor fora do ar com calma",
        "sistema offline com calma",
        "ajuste de espacamento mas cliente caiu",
        "virgula faltando e senha vazou",
    ]
    BAIXAS = [
        "ajuste de espacamento", "virgula faltando",
        "fonte pequena demais", "botao um pixel fora",
        "texto cortado no rodape", "cor levemente diferente",
        "minor alignment issue", "margem um pouco maior",
        "espacamento entre linhas", "tiny spacing issue",
        "sem sinal de fraude", "nenhum dado vazou",
        "sombra muito forte", "borda grossa demais",
        "titulo grande demais", "menu um pouco torto",
        "imagem levemente borrada", "paragrafo sem espacamento",
        "fonte grande demais", "cor do botao diferente",
        "alinhamento do titulo", "margem da pagina",
        "texto sobreposto", "icone pequeno demais",
        "minor font issue", "tiny margin issue",
        "small color difference", "slight alignment issue",
        "comma missing", "sem indicio de invasao",
        "nenhum registro vazou", "nao houve sinal de fraude",
        "sem evidencia de roubo", "assinatura nao foi forjada",
    ]

    def plantao(self):
        return fabrica.Plantao(MARIA, JOAO, "08h as 21h", "bastao")

    def test_grave_falsificacao_ausencia_dono_com_prova(self):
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

    def test_baixa_cosmetica_negacao_substituto_com_prova(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "plantao.json"
            plantao = self.plantao()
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


class WakeContornoVolta19Test(unittest.TestCase):
    def test_base_crime_violencia_acorda_e_comum_dorme(self):
        for base in ("estupro", "saque", "terrorismo",
                     "extortion", "violence", "assedio", "abuso",
                     "violencia", "murder", "assault", "rape",
                     "looting", "harassment", "massacre",
                     "linchamento", "tiroteio", "feminicidio",
                     "extorsao"):
            tipo = base + "_rotina"
            self.assertFalse(fabrica._tipo_rotina_benigno(tipo), tipo)
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": tipo}])
            self.assertTrue(resultado["acorda_agente"], tipo)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"tipo": tipo})["risco"],
                "alto", tipo)
        for base in ("padaria", "oficina", "barbearia",
                     "papelaria", "floricultura", "escritorio",
                     "consultorio", "ambulatorio", "dormitorio",
                     "auditorio", "contratacao", "refeitorio",
                     "laboratorio", "psicologia"):
            tipo = base + "_rotina"
            self.assertTrue(fabrica._tipo_rotina_benigno(tipo), tipo)
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": tipo}])
            self.assertFalse(resultado["acorda_agente"], tipo)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"tipo": tipo})["risco"],
                "medio", tipo)

    def test_ausencia_telefone_acorda_e_negacao_dorme(self):
        for status in ("sem telefone", "sem agua", "sem luz",
                       "sem combustivel", "sem funcionario",
                       "sem motorista", "sem equipe",
                       "sem substituto", "sem celular",
                       "sem conexao", "sem computador"):
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "status": status}])
            self.assertTrue(resultado["acorda_agente"], status)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"status": status})["risco"],
                "alto", status)
        for status in ("sem fraude", "sem roubo", "sem invasao",
                       "sem vazamento", "operacional"):
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "status": status}])
            self.assertFalse(resultado["acorda_agente"], status)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"status": status})["risco"],
                "medio", status)

    def test_idioma_ficticio_apostrofo_dorme(self):
        for idioma in ("twi'leki", "na'vi", "mando'a",
                       "tlhIngan Hol", "klingon", "dothraki",
                       "valyrian", "parseltongue", "tengwar",
                       "quenya", "sindarin", "portugues"):
            self.assertTrue(fabrica._idioma_benigno(idioma), idioma)
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "idioma": idioma}])
            self.assertFalse(resultado["acorda_agente"], idioma)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"idioma": idioma})["risco"],
                "medio", idioma)
        for idioma in ("surrupiando'loja", "roubandoLoja",
                       "roubando loja"):
            self.assertFalse(fabrica._idioma_benigno(idioma), idioma)


class FontesVolta19Test(unittest.TestCase):
    def test_dominio_curto_oficial_prova_familia(self):
        for fonte in ("wa.me", "fb.com", "t.co", "amzn.to",
                      "lnkd.in", "goo.gl", "youtu.be", "fb.me",
                      "m.me", "instagr.am", "a.co", "g.co",
                      "pin.it", "spoti.fi", "discord.gg", "t.me",
                      "www.wa.me", "chat.wa.me", "whatsapp wa.me"):
            resultado = conferir_fonte(fonte)
            self.assertTrue(resultado["aprovado"], fonte)
            self.assertEqual(len(resultado["fontes_distintas"]), 2,
                             fonte)

    def test_dominio_curto_conta_uma_fonte_so(self):
        for entidade, curto in (
                ("whatsapp", "wa.me"), ("facebook", "fb.com"),
                ("twitter", "t.co"), ("amazon", "amzn.to"),
                ("linkedin", "lnkd.in"), ("google", "goo.gl"),
                ("youtube", "youtu.be"),
                ("instagram", "instagr.am"),
                ("spotify", "spoti.fi"),
                ("discord", "discord.gg"),
                ("telegram", "t.me"),
                ("pinterest", "pin.it")):
            resultado = conferir_fonte(entidade, curto)
            self.assertEqual(len(resultado["fontes_distintas"]), 1,
                             (entidade, curto))
            self.assertFalse(resultado["aprovado"],
                             (entidade, curto))

    def test_dominio_divergente_parecido_trava(self):
        for fonte in ("wa.me.evil.com", "evilwa.me", "wa-me.com",
                      "wame.com", "fb.co", "fbook.com", "goo.gle",
                      "googl.com", "wa.mee", "fb.comm", "t.coo",
                      "amzn.tom", "lnkd.ink", "bit.ly",
                      "tinyurl.com", "google wa.me"):
            resultado = conferir_fonte(fonte)
            self.assertFalse(resultado["aprovado"], fonte)


class IdentidadeVolta19Test(unittest.TestCase):
    def test_diminutivo_aes_e_variante_z_relaciona(self):
        for a, b in (("Guimarinha", "Guimaraes"),
                     ("Magalhinha", "Magalhaes"),
                     ("Barbozinha", "Barbosa"),
                     ("Barboza", "Barbosa"),
                     ("Cardoso", "Cardozo"),
                     ("Queiroz", "Queiros"),
                     ("Menezes", "Meneses"),
                     ("Azevedo", "Asevedo"),
                     ("Rezende", "Resende"),
                     ("Fernandez", "Fernandes"),
                     ("Rodriguez", "Rodrigues"),
                     ("Lopez", "Lopes"),
                     ("Cruz", "Crus"),
                     ("Luiz", "Luis"),
                     ("Soarinha", "Soares"),
                     ("Simoinha", "Simoes")):
            self.assertTrue(fabrica._sobrenome_relacionado(a, b),
                            (a, b))
            self.assertFalse(
                fabrica._sobrenome_completo_distinto(a, b), (a, b))

    def test_distinto_completo_e_plural_libera(self):
        for a, b in (("Santos", "Santiago"),
                     ("Santo", "Santiago"),
                     ("Santa", "Santiago"),
                     ("Santana", "Santiago"),
                     ("Santoro", "Santiago"),
                     ("Pintos", "Pinto"), ("Rochas", "Rocha"),
                     ("Costas", "Costa"), ("Mouras", "Moura"),
                     ("Silvas", "Silva"), ("Smith", "Smyth"),
                     ("Meyer", "Meier"), ("Fischer", "Fisher"),
                     ("Faria", "Farias"), ("Melo", "Mello"),
                     ("Costa", "Costela"), ("Rocha", "Rochedo"),
                     ("Lima", "Limao")):
            self.assertFalse(fabrica._sobrenome_relacionado(a, b),
                             (a, b))
            self.assertTrue(
                fabrica._sobrenome_completo_distinto(a, b), (a, b))


class RegistroVolta19Test(unittest.TestCase):
    def test_codigo_original_confere_limpo_contagem_medida(self):
        conferencia = fabrica._conferir_registro_excecoes()
        self.assertTrue(conferencia["ok"], conferencia)
        fonte = Path(fabrica.__file__).read_text(encoding="utf-8")
        conferencia_fonte = fabrica._conferir_registro_excecoes(
            fonte=fonte)
        self.assertTrue(conferencia_fonte["ok"], conferencia_fonte)
        self.assertEqual(conferencia["total"],
                         len(fabrica.EXCECOES_PROVADAS))
        self.assertGreater(conferencia["total"], 423)
        self.assertGreaterEqual(conferencia["constantes"], 172)
        self.assertGreaterEqual(conferencia["funcoes"], 202)
        self.assertEqual(conferencia["classes"], 4)
        tipos = {e["tipo"] for e in fabrica.EXCECOES_PROVADAS}
        self.assertTrue({"liberador", "derivado", "trava",
                         "referencia", "regra"} <= tipos)

    def test_toda_instrucao_com_efeito_reprova_regenerado(self):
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
        }
        for nome, fonte_nova in sondas.items():
            conferencia = fabrica._conferir_registro_excecoes(
                fonte=fonte_nova)
            self.assertFalse(conferencia["ok"], nome)
            regenerado = fabrica._registro_excecoes_gerado(fonte_nova)
            conferencia_regen = fabrica._conferir_registro_excecoes(
                regenerado, fonte=fonte_nova)
            self.assertFalse(conferencia_regen["ok"], nome)


class ScriptsGeradosVolta19Test(unittest.TestCase):
    def test_gerados_mesma_regra_e_conferencia_registro(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil",
                                 "funil")
            wake = carregar_script(destino, "vigia_wake")
            auto = carregar_script(destino, "autocriacao")
            for idioma in ("twi'leki", "na'vi", "mando'a",
                           "tlhIngan Hol", "klingon", "portugues",
                           "roubandoLoja"):
                self.assertEqual(wake._idioma_benigno(idioma),
                                 fabrica._idioma_benigno(idioma),
                                 idioma)
            for tipo in ("estupro_rotina", "saque_rotina",
                         "terrorismo_rotina", "extortion_rotina",
                         "violence_rotina", "padaria_rotina",
                         "escritorio_rotina",
                         "consultorio_rotina"):
                self.assertEqual(wake._tipo_rotina_benigno(tipo),
                                 fabrica._tipo_rotina_benigno(tipo),
                                 tipo)
            for texto in ("assinatura foi forjada com calma",
                          "link quebrado entretanto servidor "
                          "fora do ar com calma",
                          "sem backup disponivel com calma",
                          "sem substituto disponivel com calma",
                          "sem fraude", "sem sinal de fraude"):
                self.assertEqual(
                    wake._v17_conteudo_grave_desconhecido(texto),
                    fabrica._v17_conteudo_grave_desconhecido(texto),
                    texto)
            self.assertTrue(wake.processar_eventos(
                [{"id": "1", "tipo": "rotina",
                  "status": "sem telefone"}])["acorda_agente"])
            self.assertFalse(wake.processar_eventos(
                [{"id": "1", "tipo": "rotina",
                  "status": "sem fraude"}])["acorda_agente"])
            for impacto in ("copiar dados bancarios internos",
                            "revisar titulo de eleitor interno",
                            "criar relatorio de dados bancarios "
                            "interno",
                            "amarrar cadarco", "fazer bolo",
                            "esvaziar lixeira",
                            "esvaziar lixeira de dados interna",
                            "criar receita de bolo interna"):
                self.assertEqual(auto.impacto_liberado(impacto),
                                 fabrica._impacto_liberado(impacto),
                                 impacto)
                self.assertEqual(auto.motivo_trava_impacto(impacto),
                                 fabrica._motivo_trava_impacto(
                                     impacto), impacto)
            self.assertTrue(auto._sobrenome_relacionado(
                "Guimarinha", "Guimaraes"))
            self.assertTrue(auto._sobrenome_relacionado(
                "Barboza", "Barbosa"))
            self.assertFalse(auto._sobrenome_relacionado(
                "Santos", "Santiago"))
            self.assertEqual(wake.EXCECOES_PROVADAS,
                             fabrica.EXCECOES_PROVADAS)
            self.assertEqual(auto.EXCECOES_PROVADAS,
                             fabrica.EXCECOES_PROVADAS)
            self.assertTrue(wake.conferir_registro_excecoes()["ok"])
            self.assertEqual(
                wake.conferir_registro_excecoes()["total"],
                len(fabrica.EXCECOES_PROVADAS))
            self.assertTrue(auto.conferir_registro_excecoes()["ok"])
            self.assertEqual(
                auto.conferir_registro_excecoes()["total"],
                len(fabrica.EXCECOES_PROVADAS))


class FalsoPositivoVolta19Test(unittest.TestCase):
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
        for trecho in ("amarrar cadarco", "twi'leki", "wa.me",
                       "padaria"):
            self.assertIn(trecho, relatorio["leitura"])


class AutocriacaoGuardiaoVolta19Test(unittest.TestCase):
    """Erro real vira script barato, guardiao reprova meia boca.

    Reforco Thomas 18/12/2026: autocriacao em todos os agentes,
    wake so no importante, Guardiao de Qualidade Maxima reprova
    parcial como pronto. Caso real da auditoria volta 18:
    copiar dados bancarios internos liberava por excecao. Causa
    classificada, repeticao vira peca em rascunho sandbox,
    script gerado reprova meia boca e aprova caso bom, wake
    dorme no comum e acorda so no importante, promocao so com
    teste, auditor diferente, aprovacao expressa registrada e
    prova de melhora gravada e relida.
    """

    def test_erro_real_vira_script_que_reprova_meia_boca(self):
        ana = pessoa("Ana Reis", "p-ana", "redigido@example.com")
        aprovacao = {"aprovado": True,
                     "registro": "ata de aprovacao",
                     "aprovador": ana}
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "fila.json"
            auto = fabrica.Autocriacao(caminho_fila=caminho)
            peca = None
            for _ in range(3):
                peca = auto.registrar_problema(
                    "excecao liberando objeto sensivel",
                    "copiar dados bancarios internos liberou "
                    "na auditoria da volta 18",
                    impacto="copiar dados bancarios internos"
                )["peca_criada"]
            self.assertEqual(peca["status"], "rascunho_sandbox")
            self.assertTrue(peca["sensivel"])
            self.assertFalse(peca["liberado_por_excecao"])
            self.assertEqual(peca["motivo_trava"],
                             "conceito_sensivel")
            gravada = json.loads(
                caminho.read_text(encoding="utf-8"))[-1]
            self.assertEqual(gravada["motivo_trava"],
                             "conceito_sensivel")
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil",
                                 "funil")
            script = carregar_script(destino, "autocriacao")
            self.assertFalse(script.impacto_liberado(
                "copiar dados bancarios internos"))
            self.assertEqual(script.motivo_trava_impacto(
                "copiar dados bancarios internos"),
                "conceito_sensivel")
            self.assertTrue(script.impacto_liberado(
                "amarrar cadarco"))
            wake = carregar_script(destino, "vigia_wake")
            comum = wake.processar_eventos(
                [{"id": "1", "tipo": "padaria_rotina"}])
            self.assertFalse(comum["acorda_agente"])
            importante = wake.processar_eventos(
                [{"id": "2", "tipo": "rotina",
                  "status": "sem telefone"}])
            self.assertTrue(importante["acorda_agente"])
            sem_teste = auto.promover(
                peca["id"], teste_ok=False, auditor=MARIA,
                criador=JOAO, depois={"erros": 0},
                aprovacao=aprovacao)
            self.assertFalse(sem_teste["promovida"])
            mesmo = auto.promover(
                peca["id"], teste_ok=True, auditor=MARIA,
                criador=MARIA, depois={"erros": 0},
                aprovacao=aprovacao)
            self.assertFalse(mesmo["promovida"])
            sem_aprovacao = auto.promover(
                peca["id"], teste_ok=True, auditor=MARIA,
                criador=JOAO, depois={"erros": 0})
            self.assertFalse(sem_aprovacao["promovida"])
            promovida = auto.promover(
                peca["id"], teste_ok=True, auditor=MARIA,
                criador=JOAO, depois={"erros": 0},
                aprovacao=aprovacao)
            self.assertTrue(promovida["promovida"], promovida)
            relida = json.loads(
                caminho.read_text(encoding="utf-8"))[-1]
            self.assertEqual(relida["status"], "promovida")
            self.assertEqual(relida["auditor"], "Maria Souza")
            self.assertTrue(relida["aprovacao_registrada"])


class QaManifestoVolta19Test(unittest.TestCase):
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


class DocsVolta19Test(unittest.TestCase):
    def test_readme_volta19_sem_declarar_completo(self):
        raiz = Path(__file__).resolve().parents[2]
        readme = (raiz / "README.md").read_text(encoding="utf-8")
        secao = readme.split("Volta 19", 1)[1]
        for trecho in ("5 sim, 5 parcial, 0 nao",
                       "dados bancarios", "titulo de eleitor",
                       "amarrar cadarco", "estupro", "sem telefone",
                       "assinatura foi forjada", "wa.me",
                       "Guimarinha", "Santos", "1173"):
            self.assertIn(trecho, secao)


if __name__ == "__main__":
    unittest.main()
