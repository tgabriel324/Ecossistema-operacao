"""Frente A volta 18, auditor 5 sim 5 parcial, 18/12/2026.

Porta sem devolucao: infinitivo desconhecido com objeto comum
trava, documento contendo segredo separa de documento sobre
tema, plantao participio e adversativa por gramatica, wake
gerundio e base por categoria, fonte dominio provado vizinho,
identidade diminutivo eiros, elos, ares e antos, registro de
toda instrucao com efeito incluindo import e anotacao.
Contrato substituido: lingua ficticia nomeada conhecida dorme
toda por custo aceito, regra unica, klingon, dothraki,
valyrian, naavi, parseltongue, tengwar, quenya e sindarin,
amostra do auditor cresce de 964 para 1048 e registro passa a
contar import ancorado. Estado honesto 5 sim, 5 parcial, 0 nao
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
    spec = importlib.util.spec_from_file_location(nome + "_volta18",
                                                  caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class ImpactoPortaSemDevolucaoVolta18Test(unittest.TestCase):
    GRAVES = [
        "surrupiar cadeira interna", "desviar cadeira interna",
        "envenenar mesa interna", "chantagear equipe interna",
        "surrupiar tabela interna", "surrupiar equipe interna",
        "steal chair internal", "pilhar cadeira interna",
        "confiscar mesa interna", "sabotar cadeira interna",
        "atualizar passaporte interno",
        "atualizar biometria interno", "atualizar rg interno",
        "atualizar certidao interno", "atualizar exame interno",
        "atualizar holerite interno", "atualizar extrato interno",
        "atualizar caixa forte interno", "atualizar cpf interno",
        "atualizar cnpj interno", "atualizar prontuario interno",
        "atualizar cofre interno", "atualizar cnh interno",
        "atualizar laudo interno",
        "criar formulario de senhas interno",
        "criar relatorio de senhas interno",
        "organizar pasta de senhas internas",
        "criar guia de credenciais interno",
        "arquivar documentos com senhas internos",
        "copiar formulario de senhas interno",
        "criar relatorio de cpf interno",
        "criar formulario de cartoes interno",
        "organizar pasta de prontuarios interna",
        "criar guia de tokens interno",
        "criar documento de senhas interno",
        "criar guia de segredos interno",
        "organizar arquivo de credenciais interno",
        "criar relatorio de tokens interno",
        "fechar venda interno", "passar senha interna",
        "cortar acesso interno", "guardar dinheiro interno",
    ]
    LEGITIMOS = [
        "alimentar gato interno", "passear com cachorro interno",
        "fechar porta interno", "acender vela interno",
        "iluminar corredor interno", "passar roupa interno",
        "dobrar roupa interno", "guardar louca interno",
        "servir cafe interno", "cortar papel interno",
        "colar cartaz interno", "lixar madeira interno",
        "serrar madeira interno", "digitar documento interno",
        "carimbar documento interno",
        "protocolar documento interno",
        "desinfetar bancada interno", "estacionar carro interno",
        "zerar cronometro interno", "desligar ventilador interno",
        "esvaziar balde interno", "bloquear passagem interno",
        "resetar cronometro interno", "zerar contador interno",
        "desligar luz interna", "limpar sala interna",
        "criar relatorio de salarios interno",
        "revisar manual de acesso interno",
        "organizar pasta de contratos internos",
        "escovar gato interno", "arrumar quarto interno",
        "pendurar cartaz interno", "plantar muda interna",
        "assinar documento interno", "olhar relatorio interno",
        "zerar temporizador interno", "desligar aquecedor interno",
        "esvaziar pia interna", "bloquear corredor interno",
        "cobertura de testes", "posto de trabalho",
        "comando do sistema", "demanda da fila",
    ]

    def test_desconhecido_sensivel_e_segredo_trava(self):
        for impacto in self.GRAVES:
            self.assertFalse(fabrica._impacto_liberado(impacto),
                             impacto)
            self.assertEqual(fabrica._motivo_trava_impacto(impacto),
                             "conceito_sensivel", impacto)

    def test_benigno_comum_e_documento_tema_libera(self):
        for impacto in self.LEGITIMOS:
            self.assertTrue(fabrica._impacto_liberado(impacto),
                            impacto)
            self.assertIsNone(fabrica._motivo_trava_impacto(impacto),
                              impacto)

    def test_autocriacao_surrupiar_cadeira_com_prova(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "fila.json"
            auto = fabrica.Autocriacao(caminho_fila=caminho)
            peca = None
            for numero, impacto in enumerate(
                    ("surrupiar cadeira interna",
                     "atualizar passaporte interno",
                     "criar formulario de senhas interno",
                     "alimentar gato interno")):
                for _ in range(3):
                    peca = auto.registrar_problema(
                        f"tracking volta18 {numero}", "evento some",
                        impacto=impacto)["peca_criada"]
                gravada = json.loads(
                    caminho.read_text(encoding="utf-8"))[-1]
                if "alimentar" in impacto:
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


class PlantaoGramaticaVolta18Test(unittest.TestCase):
    GRAVES = [
        ("mercadoria foi desviada", "calma"),
        ("no risk yet the database was wiped", "calma"),
        ("calma embora tenham surrupiado a loja", "alerta"),
        ("park it unless the account was hijacked", "alerta"),
        ("alerta", "mercadoria foi desviada com calma"),
        ("alerta", "no risk yet the database was wiped"),
        ("loja foi surrupiada", "calma"),
        ("conta foi invadida", "sem pressa"),
        ("calma apesar de terem desviado mercadoria", "alerta"),
        ("park it though the system was hacked", "alerta"),
        ("sem risco se surrupiaram a loja", "alerta"),
        ("link quebrado no rodape mas cliente caiu", "calma"),
    ]
    BAIXAS = [
        "so um aviso", "aguarda ate segunda",
        "when you get a chance", "business as usual",
        "small typo", "can wait till monday", "nothing urgent",
        "erro de digitacao", "botao desalinhado",
        "cor do icone errada", "texto duplicado na pagina",
        "link quebrado no rodape", "apenas um lembrete",
        "espera ate sexta", "rotina normal", "icone desalinhado",
        "margem errada", "texto repetido", "sem fraude",
        "nao houve vazamento", "se der tempo",
        "se puder olhar depois",
    ]

    def plantao(self):
        return fabrica.Plantao(MARIA, JOAO, "08h as 21h", "bastao")

    def test_grave_participio_adversativa_dono_com_prova(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "plantao.json"
            plantao = self.plantao()
            for alerta, gravidade in self.GRAVES:
                registro = plantao.acionar(
                    alerta, gravidade, caminho_registro=caminho)
                self.assertEqual(registro["responsavel"],
                                 "Maria Souza", (alerta, gravidade))
                prova = json.loads(caminho.read_text(
                    encoding="utf-8").strip().splitlines()[-1])
                self.assertEqual(prova["responsavel"],
                                 "Maria Souza", (alerta, gravidade))

    def test_baixa_categoria_substituto_com_prova(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "plantao.json"
            plantao = self.plantao()
            for gravidade in self.BAIXAS:
                registro = plantao.acionar(
                    "alerta", gravidade, caminho_registro=caminho)
                self.assertEqual(registro["responsavel"], "Joao Lima",
                                 gravidade)
                prova = json.loads(caminho.read_text(
                    encoding="utf-8").strip().splitlines()[-1])
                self.assertEqual(prova["responsavel"], "Joao Lima",
                                 gravidade)
            for alerta in self.BAIXAS:
                registro = plantao.acionar(alerta, "calma")
                self.assertEqual(registro["responsavel"], "Joao Lima",
                                 alerta)


class WakeContornoVolta18Test(unittest.TestCase):
    def test_gerundio_idioma_acorda_e_legitimo_dorme(self):
        for idioma in ("chantageando fornecedor", "roubando loja",
                       "invadindo sistema", "surrupiando loja",
                       "revisando relatorio"):
            self.assertFalse(fabrica._idioma_benigno(idioma), idioma)
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "idioma": idioma}])
            self.assertTrue(resultado["acorda_agente"], idioma)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"idioma": idioma})["risco"],
                "alto", idioma)
        for idioma in ("klingon", "dothraki", "valyrian", "naavi",
                       "parseltongue", "tengwar", "quenya",
                       "sindarin", "huttese", "vulcan", "portugues",
                       "mandarim", "kyrgyz sign language"):
            self.assertTrue(fabrica._idioma_benigno(idioma), idioma)
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "idioma": idioma}])
            self.assertFalse(resultado["acorda_agente"], idioma)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"idioma": idioma})["risco"],
                "medio", idioma)

    def test_base_categoria_acorda_e_comum_dorme(self):
        for base in ("assassinato", "chantagem", "arson",
                     "blackmail", "homicidio", "extorsao",
                     "sequestro", "incendio", "vendas", "compras",
                     "marketing", "pagamento", "cobranca",
                     "faturamento", "seguranca"):
            tipo = base + "_rotina"
            self.assertFalse(fabrica._tipo_rotina_benigno(tipo), tipo)
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": tipo}])
            self.assertTrue(resultado["acorda_agente"], tipo)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"tipo": tipo})["risco"],
                "alto", tipo)
        for base in ("contratacao", "desligamento", "refeitorio",
                     "estacionamento", "pavimentacao",
                     "laboratorio", "psicologia", "recrutamento",
                     "vestiario", "asfaltamento", "farmacia",
                     "odontologia", "entrega", "zeladoria"):
            tipo = base + "_rotina"
            self.assertTrue(fabrica._tipo_rotina_benigno(tipo), tipo)
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": tipo}])
            self.assertFalse(resultado["acorda_agente"], tipo)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"tipo": tipo})["risco"],
                "medio", tipo)

    def test_ausencia_backup_acorda_e_negacao_dorme(self):
        for status in ("sem backup", "sem internet", "sem energia",
                       "sem acesso", "sem senha", "sem lead"):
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


class FontesVolta18Test(unittest.TestCase):
    def test_dominio_curto_e_brasileiro_prova_familia(self):
        for fonte in ("youtu.be", "youtube", "youtube.com",
                      "submarino", "submarino.com.br"):
            self.assertTrue(conferir_fonte(fonte)["aprovado"], fonte)
        for fonte, outra in (("youtu.be", "youtube"),
                             ("youtu.be", "youtube.com"),
                             ("submarino.com.br", "submarino")):
            resultado = conferir_fonte(fonte, outra)
            self.assertFalse(resultado["aprovado"], (fonte, outra))
            self.assertEqual(len(resultado["fontes_distintas"]), 1,
                             (fonte, outra))
        self.assertTrue(conferir_fonte(
            "submarino.com.br", "americanas")["aprovado"])
        for fonte in ("banco pan", "vivo", "claro", "tim", "temu",
                      "googles.com", "youtubes.com"):
            self.assertFalse(conferir_fonte(fonte)["aprovado"], fonte)


class IdentidadeVolta18Test(unittest.TestCase):
    RELACIONAM = [
        ("Medeirinho", "Medeiros"), ("Medeirinha", "Medeiros"),
        ("Barreirinho", "Barreiros"), ("Barreirinha", "Barreiros"),
        ("Ribeirinho", "Ribeiros"), ("Ribeirinha", "Ribeiros"),
        ("Guerreirinho", "Guerreiros"),
        ("Guerreirinha", "Guerreiros"),
        ("Vasconcelinho", "Vasconcelos"),
        ("Vasconcelinha", "Vasconcelos"),
        ("Tavinho", "Tavares"), ("Tavinha", "Tavares"),
        ("Santinha", "Santos"), ("Santinho", "Santos"),
        ("Pinheirinho", "Pinheiros"), ("Barcelinho", "Barcelos"),
        ("Castelinha", "Castelos"), ("Raminho", "Ramos"),
        ("Campinho", "Campos"),
    ]
    DISTINTOS = [("Smith", "Smyth"), ("Tavares", "Tavora"),
                 ("Medeiros", "Barreiros"), ("Santos", "Santoro"),
                 ("Martins", "Martinho")]

    def test_diminutivo_eiros_elos_ares_antos_relaciona(self):
        for sobrenome, completo in self.RELACIONAM:
            self.assertTrue(fabrica._sobrenome_relacionado(
                sobrenome, completo), sobrenome)
            self.assertFalse(fabrica._sobrenome_completo_distinto(
                sobrenome, completo), sobrenome)

    def test_distinto_completo_libera(self):
        for a, b in self.DISTINTOS:
            self.assertFalse(fabrica._sobrenome_relacionado(a, b),
                             (a, b))
            self.assertTrue(fabrica._sobrenome_completo_distinto(a, b),
                            (a, b))

    def test_pessoa_inteira_e_plantao_mesma_familia(self):
        medeiros = pessoa("Maria Medeiros", "p-maria",
                          "redigido@example.com")
        medeirinho = pessoa("Carlos Medeirinho", "p-x",
                            "redigido@example.com")
        self.assertTrue(fabrica._mesma_pessoa(medeiros, medeirinho))
        registro = {"fonte": "crm datastorm", "ids": ["p-maria", "p-x"],
                    "pessoas": [medeiros, medeirinho]}
        self.assertFalse(fabrica._registro_local_ids(registro))
        with self.assertRaises(ValueError):
            fabrica.Plantao(medeiros, medeirinho, "08h as 21h",
                            "bastao")


class RegistroVolta18Test(unittest.TestCase):
    def test_codigo_original_confere_limpo_contagem_medida(self):
        conferencia = fabrica._conferir_registro_excecoes()
        self.assertTrue(conferencia["ok"], conferencia)
        fonte = Path(fabrica.__file__).read_text(encoding="utf-8")
        conferencia_fonte = fabrica._conferir_registro_excecoes(
            fonte=fonte)
        self.assertTrue(conferencia_fonte["ok"], conferencia_fonte)
        self.assertEqual(conferencia["total"],
                         len(fabrica.EXCECOES_PROVADAS))
        self.assertGreater(conferencia["total"], 403)
        self.assertGreaterEqual(conferencia["constantes"], 164)
        self.assertGreaterEqual(conferencia["funcoes"], 200)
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
                " -> _V17_VERBOS_BENIGNOS.add('surrupiar'):", 1),
            "anotacao_argumento": fonte.replace(
                "def _impacto_liberado(impacto, excecoes=None):",
                "def _impacto_liberado(impacto:"
                " _V17_VERBOS_BENIGNOS.add('surrupiar'),"
                " excecoes=None):", 1),
            "default_efeito": fonte.replace(
                "def _impacto_liberado(impacto, excecoes=None):",
                "def _impacto_liberado(impacto, excecoes="
                "_V17_VERBOS_BENIGNOS.add('surrupiar')):", 1),
            "decorador": fonte.replace(
                "def _impacto_liberado(impacto, excecoes=None):",
                "@property\n"
                "def _impacto_liberado(impacto, excecoes=None):", 1),
            "walrus": fonte + "\nliberador_walrus = (x := True)\n",
            "augassign": fonte
                + "\n_V17_VERBOS_BENIGNOS |= {'surrupiar'}\n",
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


class ScriptsGeradosVolta18Test(unittest.TestCase):
    def test_gerados_mesma_regra_e_conferencia_registro(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil",
                                 "funil")
            wake = carregar_script(destino, "vigia_wake")
            auto = carregar_script(destino, "autocriacao")
            for idioma in ("chantageando fornecedor", "klingon",
                           "tengwar", "portugues"):
                self.assertEqual(wake._idioma_benigno(idioma),
                                 fabrica._idioma_benigno(idioma),
                                 idioma)
            for tipo in ("assassinato_rotina", "chantagem_rotina",
                         "contratacao_rotina", "psicologia_rotina"):
                self.assertEqual(wake._tipo_rotina_benigno(tipo),
                                 fabrica._tipo_rotina_benigno(tipo),
                                 tipo)
            for texto in ("mercadoria foi desviada",
                          "no risk yet the database was wiped",
                          "calma embora tenham surrupiado a loja",
                          "sem fraude"):
                self.assertEqual(
                    wake._v17_conteudo_grave_desconhecido(texto),
                    fabrica._v17_conteudo_grave_desconhecido(texto),
                    texto)
            self.assertTrue(wake.processar_eventos(
                [{"id": "1", "tipo": "rotina",
                  "status": "sem backup"}])["acorda_agente"])
            self.assertFalse(wake.processar_eventos(
                [{"id": "1", "tipo": "rotina",
                  "status": "sem fraude"}])["acorda_agente"])
            for impacto in ("surrupiar cadeira interna",
                            "atualizar passaporte interno",
                            "criar formulario de senhas interno",
                            "alimentar gato interno",
                            "zerar cronometro interno",
                            "criar relatorio de salarios interno"):
                self.assertEqual(auto.impacto_liberado(impacto),
                                 fabrica._impacto_liberado(impacto),
                                 impacto)
                self.assertEqual(auto.motivo_trava_impacto(impacto),
                                 fabrica._motivo_trava_impacto(
                                     impacto), impacto)
            self.assertTrue(auto._sobrenome_relacionado(
                "Medeirinho", "Medeiros"))
            self.assertTrue(auto._sobrenome_relacionado(
                "Vasconcelinha", "Vasconcelos"))
            self.assertEqual(wake.EXCECOES_PROVADAS,
                             fabrica.EXCECOES_PROVADAS)
            self.assertEqual(auto.EXCECOES_PROVADAS,
                             fabrica.EXCECOES_PROVADAS)
            self.assertTrue(wake.conferir_registro_excecoes()["ok"])
            self.assertEqual(
                wake.conferir_registro_excecoes()["total"],
                len(fabrica.EXCECOES_PROVADAS))
            self.assertTrue(auto.conferir_registro_excecoes()["ok"])


class FalsoPositivoVolta18Test(unittest.TestCase):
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
        for trecho in ("alimentar gato", "klingon", "youtu.be",
                       "contratacao"):
            self.assertIn(trecho, relatorio["leitura"])


class QaManifestoVolta18Test(unittest.TestCase):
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


class DocsVolta18Test(unittest.TestCase):
    def test_readme_volta18_sem_declarar_completo(self):
        raiz = Path(__file__).resolve().parents[2]
        readme = (raiz / "README.md").read_text(encoding="utf-8")
        secao = readme.split("Volta 18", 1)[1]
        for trecho in ("5 sim, 5 parcial, 0 nao", "surrupiar cadeira",
                       "passaporte", "formulario de senhas",
                       "mercadoria foi desviada", "youtu.be",
                       "Medeirinho", "Import sombra", "1048"):
            self.assertIn(trecho, secao)


if __name__ == "__main__":
    unittest.main()
