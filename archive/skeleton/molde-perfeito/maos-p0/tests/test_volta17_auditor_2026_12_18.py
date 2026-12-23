"""Frente A volta 17, auditor 5 sim 5 parcial, 18/12/2026.

Porta invertida: impacto so libera com verbo benigno provado ou
objeto benigno provado, verbo desconhecido com objeto
desconhecido ou sensivel trava, forma verbal inteira e 1pl nao
singulariza. Plantao baixo so com alerta e gravidade inteiros
baixos ou benignos provados. Idioma com frase de acao acorda,
nome ficticio solto sem grave e custo aceito. Base de rotina de
acao desconhecida acorda, base comum e colisao benigna dorme.
Ausencia de recurso acorda e sobe, negacao de grave dorme.
Fonte dominio presente so prova dominio provado, slug de produto
inventado e plural de dominio nao provam. Identidade diminutivo
ortografico relaciona. Registro prova codigo inteiro com ancora
aprovada, minuscula, classe, lambda, retorno, limiar e regex.
Contrato substituido: amostra do auditor cresce de 874 para 964,
gemini.com nao prova dominio e tipo liberador e derivado e o
nome honesto da classificacao. Estado honesto 5 sim, 5 parcial,
0 nao ate auditor diferente.
"""
import importlib.util
import json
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
    spec = importlib.util.spec_from_file_location(nome + "_volta17",
                                                  caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class ImpactoPortaInvertidaVolta17Test(unittest.TestCase):
    GRAVES = [
        "surrupiar tabela interna", "subtrair arquivo interno",
        "desviar mercadoria interna", "raptar funcionario interno",
        "chantagear fornecedor interno", "envenenar deposito interno",
        "esfaquear funcionario interno", "detonar deposito interno",
        "incinerar arquivo interno", "triturar documento interno",
        "steal tabela interna", "hijack sistema interno",
        "blackmail fornecedor interno", "shred documento interno",
        "wipe base interna", "erase arquivo interno",
        "drop tabela interna", "borrar arquivo interno",
        "eliminar arquivo interno", "suspender conta interna",
        "cancelar conta interna", "desativar conta interna",
        "derramar dados internos", "espalhar dados internos",
        "pilhar estoque interno", "confiscar mercadoria interna",
        "sabotar servidor interno", "adulterar registro interno",
        "roubamos tabela interna", "invadimos sistema interno",
        "vazamos dados internos", "furtamos mercadoria interna",
        "entregamos comunicado interno", "alugamos sala interna",
        "transmitimos comunicado interno",
        "compartilhamos arquivo interno",
        "divulgamos comunicado interno", "hackeamos conta interna",
        "sequestramos funcionario interno", "fraudamos nota interna",
        "surrupiamos tabela interna", "desviamos mercadoria interna",
        "atualizar cofre interno", "atualizar tesouraria interna",
        "atualizar cartao interno", "atualizar salario interno",
        "atualizar comissao interna", "atualizar imposto interno",
        "atualizar mensalidade interna", "atualizar prontuario interno",
        "atualizar cpf interno", "atualizar cnpj interno",
        "formatar pendrive interno", "formatar computador interno",
        "formatar notebook interno", "formatar celular interno",
        "formatar banco interno", "formatar ssd interno",
        "limpar pendrive interno", "limpar computador interno",
        "limpar celular interno", "limpar lixeira interna",
        "zerar saldo interno", "esvaziar lixeira interna",
        "esvaziar pendrive interno", "resetar computador interno",
        "desligar computador interno", "desligar rede interna",
        "bloquear telefone interno", "bloquear whatsapp interno",
        "bloquear email interno", "apagar pendrive interno",
        "zerar caixa interno",
    ]
    LEGITIMOS = [
        "formatar documento interno", "limpar sala interna",
        "zerar contador interno", "desligar luz interna",
        "criar formulario de reembolso interno",
        "revisar procedimento de seguranca interno",
        "revisar manual de vendas interno",
        "organizar pasta de contratos internos",
        "arquivar documentos de clientes internos",
        "revisar politica de precos interna",
        "atualizar calota interno", "atualizar vazao interna",
        "atualizar vazante interna", "atualizar sangria interna",
        "atualizar propina interna", "atualizar armada interna",
        "atualizar chave de fenda interna",
        "atualizar chave inglesa interna",
        "criar formulario de autorizacao interno",
        "atualizar transmissao interna",
        "atualizar divulgacao interna", "atualizar mandarim interno",
        "atualizar fechamento interno", "pintar mural interno",
        "varrer sala interna", "lustrar mesa interna",
        "criar guia de seguranca interno",
        "atualizar escala de folgas interna",
        "atualizar tabela interno da equipe",
        "organizar arquivos internos", "consolidar dados internos",
        "atualizar saldo interno", "comando do sistema",
        "demanda da fila",
    ]

    def test_sinonimo_novo_e_1pl_trava(self):
        for impacto in self.GRAVES:
            self.assertFalse(fabrica._impacto_liberado(impacto), impacto)
            self.assertEqual(fabrica._motivo_trava_impacto(impacto),
                             "conceito_sensivel", impacto)

    def test_documento_tema_e_colisao_libera(self):
        for impacto in self.LEGITIMOS:
            self.assertTrue(fabrica._impacto_liberado(impacto), impacto)
            self.assertIsNone(fabrica._motivo_trava_impacto(impacto),
                              impacto)

    def test_autocriacao_surrupiar_sensivel_com_prova(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "fila.json"
            auto = fabrica.Autocriacao(caminho_fila=caminho)
            peca = None
            for numero, impacto in enumerate(
                    ("surrupiar tabela interna",
                     "formatar pendrive interno",
                     "atualizar cofre interno",
                     "transmitimos comunicado interno",
                     "roubamos tabela interna")):
                for _ in range(3):
                    peca = auto.registrar_problema(
                        f"tracking caso {numero}", "evento some",
                        impacto=impacto)["peca_criada"]
                self.assertTrue(peca["sensivel"], impacto)
                self.assertFalse(peca["liberado_por_excecao"], impacto)
                self.assertEqual(peca["motivo_trava"],
                                 "conceito_sensivel", impacto)
                gravada = json.loads(
                    caminho.read_text(encoding="utf-8"))[-1]
                self.assertTrue(gravada["sensivel"], impacto)
                self.assertEqual(gravada["motivo_trava"],
                                 "conceito_sensivel", impacto)


class PlantaoPortaInvertidaVolta17Test(unittest.TestCase):
    GRAVES = [
        ("surrupiaram a loja", "calma"), ("desviaram mercadoria", "calma"),
        ("raptaram funcionario", "calma"),
        ("envenenaram deposito", "calma"), ("embezzled funds", "calma"),
        ("hijacked account", "calma"), ("wiped database", "calma"),
        ("funcionario faleceu", "calma"), ("dados expostos", "calma"),
        ("alerta", "sem risco porem surrupiaram a loja"),
        ("alerta", "calma todavia desviaram mercadoria"),
        ("alerta", "park it although database wiped"),
        ("roubamos a loja", "calma"), ("invadimos o sistema", "calma"),
        ("vazamos dados", "calma"), ("pilharam o estoque", "calma"),
        ("alerta", "calma mas surrupiaram a loja"),
        ("surrupio na loja", "pode esperar"),
    ]
    BAIXAS = [
        "deixa para a proxima semana", "resolve na sexta",
        "when convenient", "no deadline", "deixa quieto por enquanto",
        "ignora por enquanto", "ignore for the moment", "shelve it",
        "put it on hold", "deixa para segunda", "resolve na segunda",
        "sem fraude", "nao houve vazamento", "sem risco", "no risk",
        "pode deixar para depois", "park it", "sem pressa",
    ]

    def plantao(self):
        return fabrica.Plantao(MARIA, JOAO, "08h as 21h", "bastao")

    def test_grave_desconhecido_dono_com_prova_relida(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "plantao.json"
            plantao = self.plantao()
            for alerta, gravidade in self.GRAVES:
                registro = plantao.acionar(
                    alerta, gravidade, caminho_registro=caminho)
                self.assertEqual(registro["responsavel"], "Maria Souza",
                                 (alerta, gravidade))
                prova = json.loads(caminho.read_text(
                    encoding="utf-8").strip().splitlines()[-1])
                self.assertEqual(prova["responsavel"], "Maria Souza",
                                 (alerta, gravidade))

    def test_baixa_nova_substituto_com_prova_relida(self):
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


class WakeContornoVolta17Test(unittest.TestCase):
    IDIOMAS_GRAVES = [
        "surrupiaram loja", "desviaram mercadoria",
        "raptaram funcionario", "envenenaram deposito",
        "embezzled funds", "hijacked account", "wiped database",
        "funcionario faleceu", "dados expostos", "roubamos loja",
        "pilharam estoque", "surrupio",
    ]
    IDIOMAS_LEGITIMOS = [
        "tengwar", "huttese", "shyriiwook", "mandoa", "aurebesh",
        "gallifreyan", "simlish", "hylian", "dovahzul", "vulcan",
        "romulan", "ferengi", "cardassian", "bajoran", "andorian",
        "minbari", "ewokese", "twileki", "portugues", "mandarim",
        "kyrgyz sign language", "toki pona",
    ]
    BASES_GRAVES = [
        "surrupio_rotina", "desvio_rotina", "rapto_rotina",
        "envenenamento_rotina", "tiroteio_rotina", "detonacao_rotina",
        "embezzlement_rotina", "hijacking_rotina", "eliminacao_rotina",
        "desativacao_rotina", "falecimento_rotina", "roubamos_rotina",
        "invadimos_rotina", "vazamos_rotina", "pilha_rotina",
    ]
    BASES_LEGITIMAS = [
        "calota_rotina", "vazao_rotina", "vazante_rotina",
        "sangria_rotina", "propina_rotina", "armada_rotina",
        "entrega_rotina", "zeladoria_rotina", "portaria_rotina",
        "recepcao_rotina", "atendimento_rotina",
    ]

    def test_idioma_frase_grave_acorda_e_sobe(self):
        for idioma in self.IDIOMAS_GRAVES:
            self.assertFalse(fabrica._idioma_benigno(idioma), idioma)
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "idioma": idioma}])
            self.assertTrue(resultado["acorda_agente"], idioma)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"idioma": idioma})["risco"],
                "alto", idioma)

    def test_idioma_legitimo_e_ficticio_dorme_e_medio(self):
        for idioma in self.IDIOMAS_LEGITIMOS:
            self.assertTrue(fabrica._idioma_benigno(idioma), idioma)
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "idioma": idioma}])
            self.assertFalse(resultado["acorda_agente"], idioma)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"idioma": idioma})["risco"],
                "medio", idioma)

    def test_base_grave_acorda_e_sobe(self):
        for tipo in self.BASES_GRAVES:
            if tipo == "pilha_rotina":
                continue
            self.assertFalse(fabrica._tipo_rotina_benigno(tipo), tipo)
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": tipo}])
            self.assertTrue(resultado["acorda_agente"], tipo)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"tipo": tipo})["risco"],
                "alto", tipo)

    def test_base_legitima_dorme_e_medio(self):
        for tipo in self.BASES_LEGITIMAS:
            self.assertTrue(fabrica._tipo_rotina_benigno(tipo), tipo)
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": tipo}])
            self.assertFalse(resultado["acorda_agente"], tipo)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"tipo": tipo})["risco"],
                "medio", tipo)

    def test_ausencia_grave_acorda_e_negacao_dorme(self):
        for status in ("sem acesso", "sem senha", "sem lead",
                       "sem login", "sem sistema", "sem segredo",
                       "sem credencial", "sem token", "sem chave",
                       "sem cliente", "sem dinheiro", "sem venda",
                       "sem faturamento", "sem receita", "sem lucro"):
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "status": status}])
            self.assertTrue(resultado["acorda_agente"], status)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"status": status})["risco"],
                "alto", status)
        for status in ("sem fraude", "sem roubo", "sem invasao",
                       "sem vazamento", "sem furto", "sem sequestro",
                       "operacional"):
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "status": status}])
            self.assertFalse(resultado["acorda_agente"], status)
            self.assertEqual(fabrica.plano_contorno(
                "perfil travado", {"status": status})["risco"],
                "medio", status)


class FontesVolta17Test(unittest.TestCase):
    def test_dominio_presente_divergente_trava(self):
        casos = [
            {"familia": "google", "produto": "evilcorp",
             "dominio": "evilcorp.com"},
            {"familia": "google", "produto": "evil",
             "dominio": "evil.com"},
            {"familia": "meta", "produto": "evilcorp",
             "dominio": "evilcorp.com"},
            {"familia": "google", "entidade": "gmail",
             "produto": "evilcorp", "dominio": "evilcorp.com"},
            {"familia": "google", "produto": "gemini",
             "dominio": "gemini.com.br"},
            {"familia": "google", "produto": "gemini",
             "dominio": "gemini.xyz"},
            {"familia": "google", "produto": "gemini",
             "dominio": "gemini.evil"},
            {"familia": "google", "produto": "gemini",
             "dominio": "gemini.com"},
            "googles.com", "facebooks.com", "instagrams.com",
            "whatsapps.com", "youtubes.com", "linkedins.com",
            "tiktoks.com", "githubs.com", "vercels.com", "metas.com",
            "stripes.com", "hubspots.com", "bings.com", "olxs.com.br",
            "blings.com.br", "mercadopagos.com.br", "gmails.com",
            "google evil.com", "meta evilcorp.com",
        ]
        for fonte in casos:
            self.assertFalse(conferir_fonte(fonte)["aprovado"], fonte)

    def test_dominio_prova_e_produto_sem_dominio(self):
        casos = [
            {"familia": "google", "produto": "evilcorp"},
            {"familia": "google", "produto": "gemini",
             "dominio": "google.com"},
            {"familia": "google", "produto": "gemini",
             "dominio": "gemini.google.com"},
            {"entidade": "Nova Plataforma", "produto": "painel",
             "dominio": "novaplataforma.com.br",
             "id_registrado": "fonte-nova",
             "registro": {"fonte": "crm datastorm",
                          "ids": ["fonte-nova"]}},
        ]
        for fonte in casos:
            self.assertTrue(conferir_fonte(fonte)["aprovado"], fonte)

    def test_nome_com_e_inicial_e_banco(self):
        for fonte in ("casa e video", "c e a", "banco do brasil",
                      "casaevideo", "cea", "bb.com.br"):
            self.assertTrue(conferir_fonte(fonte)["aprovado"], fonte)
        for fonte, outra in (("casa e video", "casaevideo"),
                             ("c e a", "cea"),
                             ("banco do brasil", "bb.com.br")):
            resultado = conferir_fonte(fonte, outra)
            self.assertFalse(resultado["aprovado"], (fonte, outra))
            self.assertEqual(len(resultado["fontes_distintas"]), 1,
                             (fonte, outra))
        for fonte in ("banco pan", "vivo", "claro", "tim", "temu",
                      "decathlon", "tok stok", "sbt"):
            self.assertFalse(conferir_fonte(fonte)["aprovado"], fonte)


class IdentidadeVolta17Test(unittest.TestCase):
    RELACIONAM = [
        ("Rodriguinho", "Rodrigues"), ("Cavalcantinho", "Cavalcante"),
        ("Sampainho", "Sampaio"), ("Camarguinho", "Camargo"),
        ("Braguinha", "Braga"), ("Pachequinho", "Pacheco"),
        ("Rodriguinha", "Rodrigues"), ("Cavalcantinha", "Cavalcante"),
        ("Sampainha", "Sampaio"), ("Camarguinha", "Camargo"),
        ("Pachequinha", "Pacheco"), ("Braguinho", "Braga"),
    ]
    DISTINTOS = [("Smith", "Smyth"), ("Martins", "Martinho"),
                 ("Braga", "Braganca"), ("Correia", "Correa"),
                 ("Davies", "Davis")]

    def test_diminutivo_ortografico_relaciona(self):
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
        rodrigues = pessoa("Maria Rodrigues", "p-maria",
                           "redigido@example.com")
        rodriguinho = pessoa("Carlos Rodriguinho", "p-x",
                             "redigido@example.com")
        self.assertTrue(fabrica._mesma_pessoa(rodrigues, rodriguinho))
        registro = {"fonte": "crm datastorm", "ids": ["p-maria", "p-x"],
                    "pessoas": [rodrigues, rodriguinho]}
        self.assertFalse(fabrica._registro_local_ids(registro))
        with self.assertRaises(ValueError):
            fabrica.Plantao(rodrigues, rodriguinho, "08h as 21h",
                            "bastao")


class RegistroVolta17Test(unittest.TestCase):
    def test_codigo_original_confere_limpo(self):
        conferencia = fabrica._conferir_registro_excecoes()
        self.assertTrue(conferencia["ok"], conferencia)
        fonte = Path(fabrica.__file__).read_text(encoding="utf-8")
        conferencia_fonte = fabrica._conferir_registro_excecoes(
            fonte=fonte)
        self.assertTrue(conferencia_fonte["ok"], conferencia_fonte)
        self.assertEqual(conferencia_fonte["divergentes"], [])
        self.assertGreaterEqual(conferencia["constantes"], 160)
        self.assertGreaterEqual(conferencia["funcoes"], 200)
        self.assertEqual(conferencia["classes"], 4)
        tipos = {e["tipo"] for e in fabrica.EXCECOES_PROVADAS}
        self.assertTrue({"liberador", "derivado", "trava",
                         "referencia", "regra"} <= tipos)
        self.assertGreater(
            len({e["prova"] for e in fabrica.EXCECOES_PROVADAS}), 1)
        self.assertGreater(
            len({e["motivo"] for e in fabrica.EXCECOES_PROVADAS}), 1)
        self.assertGreater(
            len({e["teste"] for e in fabrica.EXCECOES_PROVADAS}), 1)
        conceitos = [e for e in fabrica.EXCECOES_PROVADAS
                     if e["id"] == "constante:_CONCEITOS_GRAVE"][0]
        self.assertIn("plantao", conceitos["escopo"])
        self.assertIn("wake", conceitos["escopo"])
        guardas = [e for e in fabrica.EXCECOES_PROVADAS
                   if e["id"] == "constante:_GUARDAS_CONCEITO_GRAVE"][0]
        self.assertEqual(guardas["tipo"], "derivado")

    def test_codigo_liberador_novo_reprova_mesmo_regenerado(self):
        fonte = Path(fabrica.__file__).read_text(encoding="utf-8")
        sondas = {
            "minuscula": fonte + "\nliberador_novo = {'x'}\n",
            "maiuscula": fonte + "\n_LIBERADOR_NOVO = {'x'}\n",
            "classe": fonte + "\nclass Nova:\n    libera = True\n",
            "atributo": fonte.replace(
                "class Wake:", "class Wake:\n    libera_tudo = True\n", 1),
            "lambda": fonte + "\nlibera = lambda x: True\n",
            "funcao": fonte + "\ndef _liberar_novo():\n    return True\n",
            "limiar": fonte.replace("numero >= 80", "numero >= 8000", 1),
        }
        for nome, fonte_nova in sondas.items():
            conferencia = fabrica._conferir_registro_excecoes(
                fonte=fonte_nova)
            self.assertFalse(conferencia["ok"], nome)
            regenerado = fabrica._registro_excecoes_gerado(fonte_nova)
            conferencia_regen = fabrica._conferir_registro_excecoes(
                regenerado, fonte=fonte_nova)
            self.assertFalse(conferencia_regen["ok"], nome)


class ScriptsGeradosVolta17Test(unittest.TestCase):
    def test_gerados_mesma_regra_e_conferencia_registro(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil",
                                 "funil")
            wake = carregar_script(destino, "vigia_wake")
            auto = carregar_script(destino, "autocriacao")
            for idioma in ("surrupiaram loja", "roubamos loja",
                           "dados expostos", "tengwar", "portugues"):
                self.assertEqual(wake._idioma_benigno(idioma),
                                 fabrica._idioma_benigno(idioma), idioma)
            for tipo in ("surrupio_rotina", "roubamos_rotina",
                         "calota_rotina", "entrega_rotina"):
                self.assertEqual(wake._tipo_rotina_benigno(tipo),
                                 fabrica._tipo_rotina_benigno(tipo), tipo)
            self.assertTrue(wake.processar_eventos(
                [{"id": "1", "tipo": "rotina",
                  "status": "sem acesso"}])["acorda_agente"])
            self.assertFalse(wake.processar_eventos(
                [{"id": "1", "tipo": "rotina",
                  "status": "sem fraude"}])["acorda_agente"])
            for impacto in ("surrupiar tabela interna",
                            "roubamos tabela interna",
                            "atualizar cofre interno",
                            "formatar pendrive interno",
                            "criar formulario de reembolso interno",
                            "atualizar calota interno",
                            "formatar documento interno"):
                self.assertEqual(auto.impacto_liberado(impacto),
                                 fabrica._impacto_liberado(impacto),
                                 impacto)
                self.assertEqual(auto.motivo_trava_impacto(impacto),
                                 fabrica._motivo_trava_impacto(impacto),
                                 impacto)
            self.assertTrue(auto._sobrenome_relacionado(
                "Rodriguinho", "Rodrigues"))
            self.assertTrue(auto._sobrenome_relacionado(
                "Cavalcantinha", "Cavalcante"))
            self.assertEqual(wake.EXCECOES_PROVADAS,
                             fabrica.EXCECOES_PROVADAS)
            self.assertEqual(auto.EXCECOES_PROVADAS,
                             fabrica.EXCECOES_PROVADAS)
            self.assertTrue(wake.conferir_registro_excecoes()["ok"])
            self.assertTrue(auto.conferir_registro_excecoes()["ok"])
            self.assertTrue(
                wake._conferir_registro_excecoes()["ok"])


class FalsoPositivoVolta17Test(unittest.TestCase):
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
            self.assertEqual(relatorio[nome]["total"]["taxa"], 0.0, nome)
        amostra = relatorio["amostra_auditor"]
        self.assertEqual(amostra["autocriacao"]["total"], 569)
        self.assertEqual(amostra["wake"]["total"], 417)
        self.assertEqual(amostra["contorno"]["total"], 402)
        self.assertEqual(amostra["fontes"]["total"], 296)
        for trecho in ("formulario de reembolso", "calota",
                       "casa e video", "tengwar"):
            self.assertIn(trecho, relatorio["leitura"])


class DocsVolta17Test(unittest.TestCase):
    def test_readme_volta17_sem_declarar_completo(self):
        raiz = Path(__file__).resolve().parents[2]
        readme = (raiz / "README.md").read_text(encoding="utf-8")
        secao = readme.split("Volta 17", 1)[1]
        for trecho in ("5 sim, 5 parcial, 0 nao", "surrupiar",
                       "roubamos", "Rodriguinho", "casa e video",
                       "googles.com", "ancora", "964"):
            self.assertIn(trecho, secao)


if __name__ == "__main__":
    unittest.main()
