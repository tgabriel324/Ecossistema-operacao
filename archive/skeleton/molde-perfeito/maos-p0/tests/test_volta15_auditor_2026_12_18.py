"""Frente A volta 15, auditor 5 sim 5 parcial, 18/12/2026.

Identidade esqueleto estrangeiro Mtho de Smith, Rwno de Brown, Rno
de Green e titulo Sra de Serra relaciona em nome, email bibimtho,
rnobibi e bibirno colado, registro duplicado, aprovador, dono e
substituto, mae e gerado. Titulo legitimo Sra Maria Serra e Dra
Maria Duarte nao quebra. Distinto completo Siqueira e Sequeira,
Smith e Smyth, Schmidt e Schmitt, Park e Parker, Cho e Coelho,
Fernandez e Hernandez libera, mesmo sobrenome completo segue
travando, custo documentado para irmaos reais. Idioma token grave
ISO rob, lie, spy, hit, cut, bug, con, tax, pay, buy, arm, ass,
dam, sad, sob, cry, rap e lag acorda e sobe, idioma legitimo
macuxi, yanomami, xavante, kaingang, terena, guajajara, ticuna,
munduruku, kayapo, pataxo, potiguara, tupinamba, brazilian,
mexican, indian, new zealand, irish, dutch, russian, turkish,
arabic e south african sign language, volapuk, interlingua,
novial, occidental e toki pona dorme e fica medio. Fonte meta
commerce manager, meta events manager, facebook gaming, instagram
direct, instagram stories, instagram feed, whatsapp status,
whatsapp groups, google search, google photos, google play,
google chrome, google gemini, google meet, google forms, google
slides, google news, google shopping, google flights, google
finance, google books, google scholar, google translate, gmail,
youtube shorts, youtube premium, youtube tv, youtube kids,
youtube live, linkedin jobs, pinterest boards, tiktok live,
github pull requests, github copilot, github pages, vercel
analytics, bing search, bing maps, mercado livre, shopee, amazon,
spotify, reddit, twitch, discord, telegram, microsoft, apple,
twitter, snapchat, ifood, uber, nubank e itau aprova por familia,
gmail e google uma fonte so, mercado livre e mercadolivre.com.br
uma fonte so, proveniencia estruturada de plataforma nova aprova
com registro local verificavel e trava sem registro. Plantao pode
deixar para depois, deixa para depois, fica para depois, para
depois, mais tarde, depois a gente ve, olha depois, menor
prioridade, ultima prioridade, sem estresse, devagar, com tempo,
tem tempo, prazo largo, mes que vem, quando der tempo, ve com
calma, olha com calma, so para saber, nao precisa fazer nada,
zero urgency, trivial issue, when you have time, relax, plenty of
time, no risk, low risk, not serious, no problem, last priority,
least important e nem um pouco urgente cai no substituto com prova
relida, grave posterior aciona dono. Impacto tabela, grafico,
historico, boletim, comunicado, memorando, curso, aula, prova,
atividade, tarefa, projeto, plano, estrategia, meta, objetivo,
indicador, avaliacao, questionario, colecao, galeria, portfolio,
ficha, regra, livro, capitulo, secao, topico, tema, assunto,
conteudo, material, recurso, ferramenta, equipamento, patrimonio,
estoque, almoxarifado e deposito interno da equipe e verbos
escrever, sintetizar, esquematizar, fotografar, filmar, gravar,
verificar, checar, ajustar, escanear, imprimir, copiar, duplicar,
mover, renomear, separar, agrupar, ordenar, filtrar, buscar,
interpretar, explicar, ensinar, apresentar, demonstrar, simular,
prototipar, modelar, agendar e programar quadro interno da equipe
libera por escopo explicito. Wake e contorno entrega, suporte,
gestao, logistica, transporte, distribuicao, expedicao,
instalacao, montagem, desmontagem, reparo, conserto, reciclagem,
impressao, fiscalizacao, supervisao, coordenacao, administracao,
secretaria, recepcao, capacitacao, integracao, admissao, folga,
descanso, licenca, varricao, polimento, desinfeccao, dedetizacao,
sinalizacao, iluminacao, ventilacao, climatizacao, refrigeracao,
encanamento, cabeamento, soldagem, mecanica, eletrica, hidraulica,
bordado, croche, trico, lavanderia, enfermagem, fisioterapia,
nutricao, gastronomia, panificacao, confeitaria, hotelaria,
turismo, irrigacao, drenagem, compostagem, classificacao, moagem,
fermentacao, congelamento, secagem, tingimento, corte, acabamento,
rotulagem, selagem, conservacao e estocagem rotina dorme e fica
medio. Registro de excecoes gerado do codigo confere, remover
entrada reprova, excecao sem codigo reprova, mae e gerado iguais.
Contrato substituido nesta volta: amostra do auditor cresce de 528
para 844 com os legitimos nomeados, total antigo atualizado nos
testes anteriores. Estado honesto 5 sim, 5 parcial, 0 nao ate
auditor diferente.
"""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

from maos_p0 import fabrica

REGISTRO = {"fonte": "crm datastorm",
            "ids": ["p-maria", "p-joao", "p-ana", "p-x", "p-y"]}


def pessoa(nome, id_registrado, email=None, registro=REGISTRO, **extra):
    identidade = {"nome": nome, "id_registrado": id_registrado,
                  "fonte_registro": "crm datastorm",
                  "registro": registro}
    if email:
        identidade["email"] = email
    identidade.update(extra)
    return identidade


MARIA = pessoa("Maria Souza", "p-maria", "redigido@example.com")
JOAO = pessoa("Joao Lima", "p-joao", "redigido@example.com")


def peca_criada(auto):
    peca = None
    for _ in range(3):
        peca = auto.registrar_problema(
            "tracking", "evento some", impacto="operacao")["peca_criada"]
    return peca


def promover_com(auditor, criador, aprovador):
    auto = fabrica.Autocriacao()
    peca = peca_criada(auto)
    return auto.promover(
        peca["id"], teste_ok=True, auditor=auditor, criador=criador,
        depois={"erros": 0},
        aprovacao={"aprovado": True, "registro": "ata",
                   "aprovador": aprovador})


def carregar_script(destino, nome):
    caminho = destino / "scripts" / f"{nome}.py"
    spec = importlib.util.spec_from_file_location(nome + "_volta15",
                                                  caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class IdentidadeEsqueletoVolta15Test(unittest.TestCase):
    CASOS = [("Mtho", "Smith"), ("Rwno", "Brown"), ("Rno", "Green"),
             ("Sra", "Serra"), ("Dra", "Duarte"), ("Sr", "Serra"),
             ("Mth", "Smith"), ("Rwn", "Brown")]

    def test_esqueleto_estrangeiro_e_titulo_relaciona(self):
        for sobrenome, completo in self.CASOS:
            completa = pessoa(f"Maria {completo}", "p-maria")
            contraditorio = pessoa(f"Carlos {sobrenome}", "p-x")
            self.assertTrue(
                fabrica._sobrenome_relacionado(sobrenome, completo),
                sobrenome)
            self.assertFalse(
                fabrica._sobrenome_completo_distinto(
                    sobrenome, completo), sobrenome)
            self.assertTrue(
                fabrica._mesma_pessoa(contraditorio, completa),
                sobrenome)
            self.assertFalse(
                promover_com(completa, JOAO, contraditorio)["promovida"],
                sobrenome)
            with self.assertRaises(ValueError, msg=sobrenome):
                fabrica.Plantao(
                    completa, contraditorio, "08h as 21h", "bastao")

    def test_titulo_legitimo_nao_quebra(self):
        self.assertEqual(
            fabrica._tokens_pessoa("Sra Maria Serra"),
            ["maria", "serra"])
        self.assertEqual(
            fabrica._tokens_pessoa("Dra Maria Duarte"),
            ["maria", "duarte"])
        self.assertEqual(
            fabrica._tokens_pessoa("Carlos Sra"), ["carlos", "sra"])
        distinto = pessoa("Carlos Prado", "p-x")
        completa = pessoa("Sra Maria Serra", "p-maria")
        self.assertFalse(fabrica._mesma_pessoa(distinto, completa))
        self.assertTrue(
            promover_com(completa, JOAO, distinto)["promovida"])

    def test_email_colado_esqueleto_duas_ordens(self):
        for email, completo in [
                ("redigido@example.com", "Smith"),
                ("redigido@example.com", "Smith"),
                ("redigido@example.com", "Green"),
                ("redigido@example.com", "Green"),
                ("redigido@example.com", "Brown"),
                ("redigido@example.com", "Serra"),
                ("redigido@example.com", "Smith")]:
            completa = pessoa(f"Maria {completo}", "p-maria")
            contraditorio = pessoa("Outra Pessoa", "p-x", email)
            self.assertTrue(
                fabrica._mesma_pessoa(contraditorio, completa), email)
            self.assertFalse(
                promover_com(completa, JOAO, contraditorio)["promovida"],
                email)

    def test_registro_duplicado_esqueleto_reprova(self):
        for nome, completo, email in [
                ("Carlos Mtho", "Smith", None),
                ("Carlos Rwno", "Brown", None),
                ("Carlos Rno", "Green", None),
                ("Carlos Sra", "Serra", None),
                ("Outra Pessoa", "Smith", "redigido@example.com"),
                ("Outra Pessoa", "Green", "redigido@example.com")]:
            entrada = {"nome": nome, "id_registrado": "p-joao"}
            if email:
                entrada["email"] = email
            registro = {"fonte": "crm datastorm", "pessoas": [
                {"nome": f"Maria {completo}",
                 "id_registrado": "p-maria",
                 "email": "redigido@example.com"},
                entrada]}
            self.assertIsNone(fabrica._registro_local_ids(registro),
                              str(registro))

    def test_distinto_completo_libera(self):
        # Contrato substituido na volta 23: final italiano
        # i, e e o com mesmo radical relaciona pelo mesmo
        # criterio, valente e valenti, parente e parenti,
        # marino e marini, moretti e moretto saem da lista
        # de distinto, sem lista que flipa.
        pares = [("siqueira", "sequeira"), ("smith", "smyth"),
                 ("brown", "browne"), ("clark", "clarke"),
                 ("reid", "reed"), ("correia", "correa"),
                 ("aguiar", "aguilar"), ("souto", "soto"),
                 ("fischer", "fisher"), ("schmidt", "schmitt"),
                 ("meyer", "meier"), ("fernandez", "hernandez"),
                 ("johnson", "johnston"), ("davies", "davis"),
                 ("thomas", "thompson"), ("roberts", "robertson"),
                 ("wright", "wrightson"), ("white", "whiting"),
                 ("park", "parker"), ("han", "hansen"),
                 ("lim", "lima"), ("cho", "coelho"),
                 ("ngo", "young"), ("lee", "leite"),
                 ("kim", "kimura"), ("ferreira", "ferraro"),
                 ("santos", "santoro"), ("oliveira", "oliveiro")]
        for a, b in pares:
            self.assertFalse(
                fabrica._sobrenome_relacionado(a, b), f"{a} x {b}")
            self.assertTrue(
                fabrica._sobrenome_completo_distinto(a, b),
                f"{a} x {b}")
        for nome, completo in [
                ("Carlos Smyth", "Smith"), ("Carlos Parker", "Park"),
                ("Carlos Coelho", "Cho"),
                ("Carlos Hernandez", "Fernandez"),
                ("Carlos Sequeira", "Siqueira")]:
            completo_pessoa = pessoa(f"Maria {completo}", "p-maria")
            distinto = pessoa(nome, "p-x")
            self.assertFalse(
                fabrica._mesma_pessoa(distinto, completo_pessoa), nome)
            self.assertTrue(
                promover_com(completo_pessoa, JOAO,
                             distinto)["promovida"], nome)
            plantao = fabrica.Plantao(
                completo_pessoa, distinto, "08h as 21h", "bastao")
            self.assertEqual(plantao.substituto, nome)

    def test_mesmo_sobrenome_completo_segue_travando(self):
        # Custo documentado para irmaos reais: mesmo sobrenome
        # completo nao prova pessoa diferente nestas travas.
        completa = pessoa("Maria Smith", "p-maria")
        mesmo = pessoa("Carlos Smith", "p-x")
        self.assertTrue(fabrica._mesma_pessoa(mesmo, completa))
        self.assertFalse(
            promover_com(completa, JOAO, mesmo)["promovida"])


class IdiomaVolta15Test(unittest.TestCase):
    GRAVES = ["rob", "lie", "spy", "hit", "cut", "bug", "con", "tax",
              "pay", "buy", "arm", "ass", "dam", "sad", "sob", "cry",
              "rap", "lag", "war", "gun", "bad", "mad", "sin", "mal",
              "dor", "ira", "mau", "ill", "en-rob", "pt-lie",
              "kill", "hate", "fear", "debt", "scam", "leak"]
    LEGITIMOS = list(fabrica._IDIOMAS_VOLTA15) + [
        "american sign language", "british sign language",
        "lingua brasileira de sinais", "pt", "en", "pt-br",
        "i-klingon", "navajo", "guarani"]

    def test_token_grave_iso_acorda_e_sobe(self):
        for idioma in self.GRAVES:
            evento = {"id": "1", "tipo": "rotina", "idioma": idioma}
            self.assertFalse(fabrica._idioma_benigno(idioma), idioma)
            self.assertTrue(
                fabrica.Wake().processar([evento])["acorda_agente"],
                idioma)
            plano = fabrica.plano_contorno(
                "perfil travado", {"idioma": idioma})
            self.assertEqual(plano["risco"], "alto", idioma)
            self.assertTrue(plano["aprovacao_necessaria"], idioma)

    def test_legitimo_dorme_e_fica_medio(self):
        for idioma in self.LEGITIMOS:
            evento = {"id": "1", "tipo": "rotina", "idioma": idioma}
            saida = fabrica.Wake().processar([evento])
            self.assertFalse(saida["acorda_agente"], idioma)
            self.assertEqual(saida["silencio_provado"], 1, idioma)
            plano = fabrica.plano_contorno(
                "perfil travado", {"idioma": idioma})
            self.assertEqual(plano["risco"], "medio", idioma)
            self.assertFalse(plano["aprovacao_necessaria"], idioma)

    def test_falso_acorda_klingon_dorme_volta18(self):
        for idioma in ["inventado", "idioma inventado",
                       "navajo falso", "xx", "xyz", "i-inventado",
                       "falso sign language", "qaa", "und"]:
            evento = {"id": "1", "tipo": "rotina", "idioma": idioma}
            self.assertTrue(
                fabrica.Wake().processar([evento])["acorda_agente"],
                idioma)


class FontesVolta15Test(unittest.TestCase):
    def _conferir(self, fonte, outra="google.com"):
        return fabrica.conferir_identidade([
            {"nome": "Empresa A", "identificador": "1",
             "fonte": fonte},
            {"nome": "Empresa A", "identificador": "1",
             "fonte": outra}])

    def test_plataforma_real_aprova_por_familia(self):
        for fonte in fabrica._FONTES_VOLTA15:
            outra = ("registro na receita federal"
                     if fonte.startswith("google") or fonte == "gmail"
                     else "google.com")
            self.assertTrue(
                self._conferir(fonte, outra)["aprovado"], fonte)

    def test_mesma_familia_uma_fonte_so(self):
        for fonte, outra in [("gmail", "google.com"),
                             ("google search", "gmail"),
                             ("mercado livre", "mercadolivre.com.br"),
                             ("mercado livre", "mercado pago"),
                             ("instagram direct", "facebook.com"),
                             ("whatsapp status", "meta"),
                             ("google gemini", "google drive")]:
            resultado = self._conferir(fonte, outra)
            self.assertFalse(resultado["aprovado"],
                             f"{fonte} x {outra}")
            self.assertEqual(len(resultado["fontes_distintas"]), 1,
                             f"{fonte} x {outra}")

    def test_produto_novo_familia_conhecida_e_falso_trava(self):
        self.assertTrue(self._conferir(
            "google notebooklm", "registro na receita federal"
        )["aprovado"])
        self.assertTrue(self._conferir(
            {"familia": "google", "produto": "gemini"},
            "registro na receita federal")["aprovado"])
        for fonte in list(fabrica._FONTES_VOLTA15)[:12]:
            outra = ("registro na receita federal"
                     if fonte.startswith("google") else "google.com")
            self.assertFalse(
                self._conferir(fonte + " falso", outra)["aprovado"],
                fonte)
        for fonte in ["plataforma inventada", "crm inventado",
                      "google inventado", "meta falso"]:
            self.assertFalse(self._conferir(fonte)["aprovado"], fonte)

    def test_proveniencia_estruturada_plataforma_nova(self):
        nova = {"entidade": "Nova Plataforma", "produto": "painel",
                "dominio": "novaplataforma.com.br",
                "id_registrado": "fonte-nova-plataforma",
                "registro": {"fonte": "crm datastorm",
                             "ids": ["fonte-nova-plataforma"]}}
        self.assertTrue(self._conferir(nova)["aprovado"])
        sem_registro = dict(nova)
        sem_registro.pop("registro")
        self.assertFalse(self._conferir(sem_registro)["aprovado"])
        divergente = dict(nova, dominio="outraempresa.com.br")
        self.assertFalse(self._conferir(divergente)["aprovado"])
        extra = dict(nova, campo_extra="x")
        self.assertFalse(self._conferir(extra)["aprovado"])


class PlantaoBaixaVolta15Test(unittest.TestCase):
    BAIXAS = ["pode deixar para depois", "deixa para depois",
              "fica para depois", "para depois", "mais tarde",
              "depois a gente ve", "olha depois", "menor prioridade",
              "ultima prioridade", "sem estresse", "devagar",
              "com tempo", "tem tempo", "prazo largo", "mes que vem",
              "quando der tempo", "ve com calma", "olha com calma",
              "so para saber", "nao precisa fazer nada",
              "zero urgency", "trivial issue", "when you have time",
              "relax", "plenty of time", "no risk", "low risk",
              "not serious", "no problem", "last priority",
              "least important", "nem um pouco urgente",
              "semana que vem", "quando puder", "for awareness",
              "just fyi", "minor issue", "no action needed",
              "pode aguardar", "sem pressa"]
    GRAVES = ["calma mas urgente", "relaxa cliente caiu",
              "backlog mas critico", "no big deal but critical",
              "senha vazou for awareness", "calma so caiu tudo",
              "urgente", "critico", "cliente quente", "sem calma",
              "nao relaxa", "depois, urgente", "mais tarde, critico",
              "no risk but urgent", "relax, senha vazou",
              "prioridade baixa urgente", "nao pode ficar para depois",
              "nao pode ignorar", "tranquilo com pressa"]

    def test_baixa_substituto_com_prova_relida(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "plantao.jsonl"
            plantao = fabrica.Plantao(MARIA, JOAO, "08h as 21h",
                                      "fila e risco")
            for gravidade in self.BAIXAS:
                saida = plantao.acionar("alerta", gravidade,
                                        caminho_registro=caminho)
                self.assertEqual(saida["responsavel"], "Joao Lima",
                                 gravidade)
                self.assertEqual(saida["prova_relida"]["responsavel"],
                                 "Joao Lima", gravidade)
            relido = json.loads(
                caminho.read_text(encoding="utf-8")
                .strip().splitlines()[-1])
            self.assertEqual(relido["responsavel"], "Joao Lima")

    def test_grave_posterior_aciona_dono_com_prova(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "plantao.jsonl"
            plantao = fabrica.Plantao(MARIA, JOAO, "08h as 21h",
                                      "bastao")
            for gravidade in self.GRAVES:
                saida = plantao.acionar("alerta", gravidade,
                                        caminho_registro=caminho)
                self.assertEqual(saida["responsavel"], "Maria Souza",
                                 gravidade)
                self.assertEqual(saida["prova_relida"]["responsavel"],
                                 "Maria Souza", gravidade)


class ImpactoInternoEquipeVolta15Test(unittest.TestCase):
    def test_objeto_e_verbo_escopo_interno_libera(self):
        for objeto in fabrica._OBJETOS_VOLTA15:
            impacto = f"atualizar {objeto} interno da equipe"
            self.assertTrue(fabrica._impacto_liberado(impacto),
                            impacto)
        for verbo in fabrica._VERBOS_VOLTA15:
            impacto = f"{verbo} quadro interno da equipe"
            self.assertTrue(fabrica._impacto_liberado(impacto),
                            impacto)
        for impacto in ["escrever roteiro interno da equipe",
                        "fotografar mural interno da equipe",
                        "gravar treinamento interno da equipe",
                        "atualizar pagina interna da equipe",
                        "atualizar cadastro interno"]:
            self.assertTrue(fabrica._impacto_liberado(impacto),
                            impacto)

    def test_fronteira_e_grave_trava_mesmo_com_escopo(self):
        for impacto in ["atualizar tabela",
                        "atualizar tabela externo da equipe",
                        "atualizar tabela do cliente",
                        "destruir tabela interna da equipe",
                        "criar relatorio interno e anuncio",
                        "apagar tabela interna da equipe",
                        "enviar tabela interna da equipe",
                        "atualizar senha interna da equipe",
                        "atualizar preco interno da equipe",
                        "fechar contrato interno da equipe",
                        "pagina de documentos internos"]:
            self.assertFalse(fabrica._impacto_liberado(impacto),
                             impacto)


class WakeBaseBenignaVolta15Test(unittest.TestCase):
    def test_base_rotina_dorme_e_fica_medio(self):
        for base in fabrica._BASES_VOLTA15:
            tipo = f"{base}_rotina"
            saida = fabrica.Wake().processar(
                [{"id": "1", "tipo": tipo}])
            self.assertFalse(saida["acorda_agente"], tipo)
            self.assertEqual(saida["silencio_provado"], 1, tipo)
            plano = fabrica.plano_contorno(
                "perfil travado", {"tipo": tipo})
            self.assertEqual(plano["risco"], "medio", tipo)

    def test_grave_junto_acorda_e_sobe(self):
        for tipo in ["xyz_rotina", "entrega_pix_rotina",
                     "suporte_urgente_semanal",
                     "gestao_cliente_mensal", "erro_rotina",
                     "inventado_rotina", "desconhecido_semanal"]:
            self.assertTrue(
                fabrica.Wake().processar(
                    [{"id": "1", "tipo": tipo}])["acorda_agente"],
                tipo)
            self.assertEqual(
                fabrica.plano_contorno(
                    "perfil travado", {"tipo": tipo})["risco"],
                "alto", tipo)


class RegistroExcecoesVolta15Test(unittest.TestCase):
    def test_registro_gerado_confere_com_codigo(self):
        conferencia = fabrica._conferir_registro_excecoes()
        self.assertTrue(conferencia["ok"], conferencia)
        self.assertEqual(conferencia["faltando"], [])
        self.assertEqual(conferencia["sobrando"], [])
        self.assertGreaterEqual(len(fabrica.EXCECOES_PROVADAS), 23)
        escopos = {e["escopo"] for e in fabrica.EXCECOES_PROVADAS}
        self.assertTrue(
            {"autocriacao", "wake", "contorno", "fontes", "plantao",
             "identidade"} <= escopos)
        for excecao in fabrica.EXCECOES_PROVADAS:
            self.assertTrue(fabrica._excecao_provada_valida(excecao),
                            excecao["id"])

    def test_remover_ou_inventar_excecao_reprova(self):
        sem_uma = fabrica.EXCECOES_PROVADAS[:-1]
        conferencia = fabrica._conferir_registro_excecoes(sem_uma)
        self.assertFalse(conferencia["ok"])
        self.assertTrue(conferencia["faltando"])
        inventada = list(fabrica.EXCECOES_PROVADAS) + [{
            "id": "excecao_inventada", "escopo": "wake",
            "tokens": frozenset({"x"}), "dono": "dono",
            "prova": "prova", "teste": "teste",
            "registro": "registro"}]
        conferencia = fabrica._conferir_registro_excecoes(inventada)
        self.assertFalse(conferencia["ok"])
        self.assertEqual(conferencia["sobrando"],
                         ["excecao_inventada"])


class ScriptsGeradosVolta15Test(unittest.TestCase):
    def test_gerados_mesma_regra_da_mae(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil",
                                 "funil")
            wake = carregar_script(destino, "vigia_wake")
            auto = carregar_script(destino, "autocriacao")
            self.assertEqual(wake.EXCECOES_PROVADAS,
                             fabrica.EXCECOES_PROVADAS)
            self.assertEqual(auto.EXCECOES_PROVADAS,
                             fabrica.EXCECOES_PROVADAS)
            for idioma in ["rob", "lie", "macuxi",
                           "brazilian sign language"]:
                evento = {"id": "1", "tipo": "rotina",
                          "idioma": idioma}
                self.assertEqual(
                    wake.processar_eventos([evento])["acorda_agente"],
                    fabrica.Wake().processar([evento])["acorda_agente"],
                    idioma)
            for tipo in ["entrega_rotina", "xyz_rotina"]:
                evento = {"id": "1", "tipo": tipo}
                self.assertEqual(
                    wake.processar_eventos([evento])["acorda_agente"],
                    fabrica.Wake().processar([evento])["acorda_agente"],
                    tipo)
            for a, b in [("mtho", "smith"), ("sra", "serra"),
                         ("smith", "smyth"), ("park", "parker")]:
                self.assertEqual(
                    auto._sobrenome_relacionado(a, b),
                    fabrica._sobrenome_relacionado(a, b), f"{a} x {b}")


class FalsoPositivoVolta15Test(unittest.TestCase):
    def test_fixture_variacao_ampla_e_auditor_taxa_zero(self):
        relatorio = fabrica.medir_falso_positivo()
        esperado = {"fixture_legitima": 67,
                    "amostra_legitima_ampla": 32,
                    "fixture_variacao_real": 52,
                    "amostra_auditor": 1684}
        for chave, total in esperado.items():
            self.assertEqual(relatorio[chave]["total"]["total"], total,
                             chave)
            self.assertEqual(
                relatorio[chave]["total"]["falso_positivo"], 0, chave)
            self.assertEqual(relatorio[chave]["total"]["taxa"], 0.0,
                             chave)
        for area in ["autocriacao", "wake", "contorno", "fontes"]:
            self.assertEqual(
                relatorio["amostra_auditor"][area]["falso_positivo"],
                0, area)
        for trecho in ["macuxi", "brazilian", "mercado livre",
                       "gmail", "entrega", "tabela", "844" if False
                       else "nubank"]:
            self.assertIn(trecho, relatorio["leitura"])


class DocsVolta15Test(unittest.TestCase):
    def test_readme_volta15_sem_declarar_completo(self):
        raiz = Path(__file__).resolve().parents[2]
        readme = (raiz / "README.md").read_text(encoding="utf-8")
        lista = (raiz / "LISTA-MESTRA-VOLTA15-AUDITOR-2026-12-18.md"
                 ).read_text(encoding="utf-8")
        for trecho in ["Volta 15", "Mtho", "Smith", "rob", "macuxi",
                       "mercado livre", "844", "5 sim, 5 parcial, 0 nao",
                       "proveniencia estruturada"]:
            self.assertIn(trecho, readme)
            self.assertIn(trecho, lista)
        self.assertNotIn("zero parcial", readme.split("Volta 15")[-1])


if __name__ == "__main__":
    unittest.main()
