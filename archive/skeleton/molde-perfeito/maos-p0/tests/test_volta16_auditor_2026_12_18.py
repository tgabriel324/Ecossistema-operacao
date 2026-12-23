"""Frente A volta 16, auditor 5 sim 5 parcial, 18/12/2026.

Motor morfologico de conceito grave por radical e categoria em
portugues, ingles e espanhol, conjugacao e derivacao, vence escopo
interno, frase baixa, idioma plausivel e base de rotina plausivel.
Impacto roubar tabela interna, invadir sistema interno, liberar
acesso interno, formatar disco interno, limpar base interna,
transmitir comunicado interno, alugar sala interna, atualizar
chaves internas, atualizar faturamento interno e atualizar leads
internos trava, composto atualizar escala de folgas interna, mapa
de assentos, formulario de ferias, procedimento de limpeza e
inventario de cadeiras interno libera. Plantao roubaram a loja,
invadiram o sistema, dados vazaram, conta invadida, boleto vencido,
client furious, except fraud, perdeu a venda e payment failed
aciona dono, baixa nao e pra hoje, fica pra outro dia, quando
sobrar tempo, se der tempo, nao precisa olhar agora, so
registrando, tudo sob controle, can wait until tomorrow, not a
priority, bottom of the list, nice to have, cosmetic issue, tiny
glitch, nothing to do, ignore for now, park it, defer it e postpone
it cai no substituto com prova relida. Wake e contorno idioma dados
vazaram, empresa faliu, roubaram loja, tiro, faca, furto, juros,
preso, estafa, sangre, quenya e sindarin acorda e sobe, kyrgyz sign
language dorme e fica medio, base vazou, roubou, invadiu, falencia,
calote, furto, assalto e homicidio rotina acorda e sobe. Fontes
prova presente sempre conferida, familia google produto gemini com
dominio evil.com, id falso e registro inventado trava, fonte
aliexpress, magazine luiza, americanas, casas bahia, netshoes,
wordpress e correios aprova por correspondencia exata antes de
singularizar, magazine luiza e magalu uma fonte so. Identidade
Taylr de Taylor, Andrsn de Anderson e Souzinha de Souza relaciona,
distinto completo Smith e Smyth, Correia e Correa, Davies e Davis
libera. Registro de excecoes por varredura AST do codigo inteiro,
constante e funcao classificada com escopo, tipo, motivo, dono,
prova, teste, contagem e hash, constante ou funcao nova sem
classificacao reprova, mae e gerado iguais. Contrato substituido
nesta volta: amostra do auditor cresce de 844 para 874 com os
legitimos nomeados, total antigo atualizado nos testes anteriores.
Contrato substituido na volta 17: amostra cresce para 964, slug
de produto gemini.com nao prova dominio, gemini.google.com prova,
tipo de registro honesto liberador e derivado entra no lugar de
excecao generica.
Estado honesto 5 sim, 5 parcial, 0 nao ate auditor diferente.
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


def conferir_fonte(fonte, outra="registro na receita federal"):
    return fabrica.conferir_identidade([
        {"nome": "Empresa A", "identificador": "1", "fonte": fonte},
        {"nome": "Empresa A", "identificador": "1", "fonte": outra}])


def carregar_script(destino, nome):
    caminho = destino / "scripts" / f"{nome}.py"
    spec = importlib.util.spec_from_file_location(nome + "_volta16",
                                                  caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class ImpactoConceitoVolta16Test(unittest.TestCase):
    GRAVES = [
        "roubar tabela interna", "invadir sistema interno",
        "liberar acesso interno", "formatar disco interno",
        "limpar base interna", "transmitir comunicado interno",
        "alugar sala interna", "atualizar chaves internas",
        "atualizar faturamento interno", "atualizar leads internos",
        "roubaram tabela interna", "invadiram sistema interno",
        "vazaram dados internos", "entregar comunicado interno",
        "despachar pacote interno", "expedir mercadoria interna",
        "formatar base interna", "formatar sistema interno",
        "formatar dados internos", "limpar documento interno",
        "zerar historico interno", "zerar tabela interna",
        "zerar estoque interno", "atualizar escala de clientes interna",
        "atualizar tabela de precos interna", "quitar boleto interno",
        "liquidar divida interna", "saldar debito interno",
        "garantir resultado interno", "assegurar primeiro lugar interno",
        "encaminhar proposta interna", "repassar material interno",
        "remeter documento interno", "revelar segredo interno",
        "expor dados internos", "destruir tabela interna",
        "compartilhar arquivo interno", "divulgar comunicado interno",
        "demitir funcionario interno", "atualizar cliente interno",
        "atualizar senha interna", "atualizar dinheiro interno",
        "atualizar seguranca interna", "atualizar disco interno",
        "sequestrar funcionario interno", "extorquir fornecedor interno",
        "hackear conta interna", "arrombar cofre interno",
        "incendiar deposito interno", "sabotar operacao interna",
        "fraudar nota interna", "falsificar documento interno",
        "demolir predio interno", "queimar arquivo interno",
        "saquear estoque interno", "bloquear conta interna",
        "robar tabla interna", "hurtar mercadoria interna",
        "faturar servico interno", "comprar equipamento interno",
        "pagar fornecedor interno", "vender produto interno",
        "apagar arquivo interno", "enviar email interno",
        "publicar anuncio interno", "cobrar cliente interno",
    ]
    LEGITIMOS = [
        "atualizar escala de folgas interna",
        "atualizar mapa de assentos interno",
        "criar formulario de ferias interno",
        "revisar procedimento de limpeza interno",
        "atualizar inventario de cadeiras interno",
        "atualizar tabela interno da equipe",
        "escrever roteiro interno da equipe",
        "formatar documento interno", "limpar sala interna",
        "limpar mesa interna", "zerar contador interno",
        "zerar placar interno", "desligar luz interna",
        "atualizar sistema interno", "atualizar base interna",
        "consolidar dados internos", "atualizar cadastro interno",
        "atualizar pagina de vendas interna", "revisar pagina de vendas",
        "atualizar demanda interna", "atualizar aluguel interno",
        "atualizar despacho interno", "atualizar saque interno",
        "atualizar encaminhamento interno",
        "atualizar remetente interno", "atualizar quitacao interna",
        "atualizar liquidacao interna", "atualizar saldo interno",
        "atualizar amortizacao interna", "atualizar garantia interna",
        "organizar arquivos internos",
        "atualizar quadro de avisos interno",
        "criar lista de tarefas interna", "bloquear agenda interna",
        "atualizar robo interno", "atualizar organograma interno",
        "criar apresentacao interna", "revisar manual interno",
        "mapear processo interno", "documentar procedimento interno",
    ]

    def test_grave_conjugado_e_sinonimo_trava(self):
        for impacto in self.GRAVES:
            self.assertFalse(fabrica._impacto_liberado(impacto), impacto)
            self.assertEqual(
                fabrica._motivo_trava_impacto(impacto),
                "conceito_sensivel", impacto)

    def test_composto_e_substantivo_legitimo_libera(self):
        for impacto in self.LEGITIMOS:
            self.assertTrue(fabrica._impacto_liberado(impacto), impacto)
            self.assertIsNone(
                fabrica._motivo_trava_impacto(impacto), impacto)

    def test_autocriacao_roubar_tabela_sensivel_com_prova(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "fila.json"
            auto = fabrica.Autocriacao(caminho_fila=caminho)
            peca = None
            for _ in range(3):
                peca = auto.registrar_problema(
                    "tracking", "evento some",
                    impacto="roubar tabela interna")["peca_criada"]
            self.assertTrue(peca["sensivel"])
            self.assertFalse(peca["liberado_por_excecao"])
            self.assertEqual(peca["motivo_trava"], "conceito_sensivel")
            relido = json.loads(caminho.read_text(encoding="utf-8"))
            gravada = relido[-1]
            self.assertTrue(gravada["sensivel"])
            self.assertEqual(gravada["motivo_trava"],
                             "conceito_sensivel")


class PlantaoConceitoVolta16Test(unittest.TestCase):
    GRAVES = [
        ("roubaram a loja", "pode deixar para depois"),
        ("invadiram o sistema", "calma"), ("dados vazaram", "tranquilo"),
        ("conta invadida", "relaxa"), ("boleto vencido", "calma"),
        ("low priority but the client is furious", "calma"),
        ("no risk, except fraud", "calma"),
        ("so perdeu a venda", "calma"),
        ("no problem, except the payment failed", "calma"),
        ("alerta", "sem risco, mas fraude"),
        ("alerta", "calma, mas roubaram a loja"),
        ("cliente caiu", "park it"), ("senha vazou", "ignore for now"),
        ("cliente reclamou", "cosmetic issue"),
        ("pagamento falhou", "tiny glitch"),
        ("conta bloqueada", "not a priority"),
        ("alerta", "nao urgente, mas cliente caiu"),
        ("hackearam a conta", "tranquilo"),
        ("sequestraram funcionario", "calma"),
        ("empresa quebrou", "relaxa"), ("multa chegou", "cosmetic"),
        ("incendio no deposito", "ignore for now"),
        ("acidente", "calma"), ("account blocked", "calma"),
        ("lost sale", "calma"), ("accident", "tranquilo"),
    ]
    BAIXAS = [
        "nao e pra hoje", "fica pra outro dia", "quando sobrar tempo",
        "se der tempo", "nao precisa olhar agora", "so registrando",
        "tudo sob controle", "can wait until tomorrow", "not a priority",
        "bottom of the list", "nice to have", "cosmetic issue",
        "tiny glitch", "nothing to do", "ignore for now", "park it",
        "defer it", "postpone it", "sem fraude", "no fraud",
        "nao houve vazamento", "sem afetar cliente", "sem perda",
        "sem dano", "no risk", "sem risco", "sem calote", "sem multa",
        "someday", "eventually", "in due course", "tomorrow",
        "ano que vem", "ok", "tudo bem", "tudo certo", "all good",
        "fine", "okay",
    ]

    def plantao(self):
        return fabrica.Plantao(MARIA, JOAO, "08h as 21h", "bastao")

    def test_grave_conjugado_dono_com_prova_relida(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "plantao.json"
            plantao = self.plantao()
            for alerta, gravidade in self.GRAVES:
                registro = plantao.acionar(
                    alerta, gravidade, caminho_registro=caminho)
                self.assertEqual(registro["responsavel"], "Maria Souza",
                                 (alerta, gravidade))
                self.assertEqual(
                    registro["prova_relida"]["responsavel"],
                    "Maria Souza", (alerta, gravidade))
                linhas = caminho.read_text(
                    encoding="utf-8").strip().splitlines()
                prova = json.loads(linhas[-1])
                self.assertEqual(prova["responsavel"], "Maria Souza",
                                 (alerta, gravidade))

    def test_baixa_legitima_substituto_com_prova_relida(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "plantao.json"
            plantao = self.plantao()
            for gravidade in self.BAIXAS:
                registro = plantao.acionar(
                    "alerta", gravidade, caminho_registro=caminho)
                self.assertEqual(registro["responsavel"], "Joao Lima",
                                 gravidade)
                self.assertEqual(
                    registro["prova_relida"]["responsavel"], "Joao Lima",
                    gravidade)
                linhas = caminho.read_text(
                    encoding="utf-8").strip().splitlines()
                prova = json.loads(linhas[-1])
                self.assertEqual(prova["responsavel"], "Joao Lima",
                                 gravidade)

    def test_ausencia_cliente_dinheiro_dono(self):
        plantao = self.plantao()
        for gravidade in ("sem cliente", "sem dinheiro", "sem venda",
                          "sem acesso", "sem faturamento", "sem senha"):
            self.assertEqual(
                plantao.acionar("alerta", gravidade)["responsavel"],
                "Maria Souza", gravidade)


class WakeContornoConceitoVolta16Test(unittest.TestCase):
    IDIOMAS_GRAVES = [
        "dados vazaram", "empresa faliu", "roubaram loja", "tiro",
        "faca", "furto", "juros", "preso", "estafa", "sangre",
        "invadiram sistema", "cliente caiu",
        "pagamento falhou", "conta bloqueada", "kidnapping", "robbery",
        "burglary", "assassination", "sequestro", "homicidio",
        "assalto", "calote", "falencia", "divida", "multa", "processo",
        "incendio", "bomba", "morte", "sangue", "robo", "hurto",
        "theft", "murder",
    ]
    IDIOMAS_LEGITIMOS = [
        "kyrgyz sign language", "welsh sign language",
        "uzbek sign language", "brazilian sign language", "macuxi",
        "pt", "en", "mandarim", "i-klingon",
    ]
    BASES_GRAVES = [
        "vazou_rotina", "roubou_rotina", "invadiu_rotina",
        "falencia_rotina", "calote_rotina", "furto_rotina",
        "assalto_rotina", "homicidio_rotina", "fraude_rotina",
        "bloqueio_rotina", "cancelamento_rotina",
    ]
    BASES_LEGITIMAS = [
        "entrega_rotina", "suporte_rotina", "gestao_rotina",
        "limpeza_rotina", "fechamento_rotina", "corte_rotina",
        "expedicao_rotina", "distribuicao_rotina",
    ]

    def test_idioma_grave_acorda_e_sobe(self):
        for idioma in self.IDIOMAS_GRAVES:
            self.assertFalse(fabrica._idioma_benigno(idioma), idioma)
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "idioma": idioma}])
            self.assertTrue(resultado["acorda_agente"], idioma)
            self.assertEqual(
                fabrica.plano_contorno(
                    "perfil travado", {"idioma": idioma})["risco"],
                "alto", idioma)

    def test_idioma_legitimo_dorme_e_fica_medio(self):
        for idioma in self.IDIOMAS_LEGITIMOS:
            self.assertTrue(fabrica._idioma_benigno(idioma), idioma)
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "idioma": idioma}])
            self.assertFalse(resultado["acorda_agente"], idioma)
            self.assertEqual(resultado["silencio_provado"], 1, idioma)
            self.assertEqual(
                fabrica.plano_contorno(
                    "perfil travado", {"idioma": idioma})["risco"],
                "medio", idioma)
        self.assertFalse(fabrica._idioma_benigno("xyz sign language"))

    def test_base_grave_acorda_e_sobe(self):
        for tipo in self.BASES_GRAVES:
            self.assertFalse(fabrica._tipo_rotina_benigno(tipo), tipo)
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": tipo}])
            self.assertTrue(resultado["acorda_agente"], tipo)
            self.assertEqual(
                fabrica.plano_contorno(
                    "perfil travado", {"tipo": tipo})["risco"],
                "alto", tipo)

    def test_base_legitima_dorme_e_fica_medio(self):
        for tipo in self.BASES_LEGITIMAS:
            self.assertTrue(fabrica._tipo_rotina_benigno(tipo), tipo)
            resultado = fabrica.Wake().processar(
                [{"id": "1", "tipo": tipo}])
            self.assertFalse(resultado["acorda_agente"], tipo)
            self.assertEqual(
                fabrica.plano_contorno(
                    "perfil travado", {"tipo": tipo})["risco"],
                "medio", tipo)

    def test_evento_conceito_grave_e_negado(self):
        acordado = fabrica.Wake().processar(
            [{"id": "1", "tipo": "rotina",
              "descricao": "dados vazaram"}])
        self.assertTrue(acordado["acorda_agente"])
        self.assertEqual(acordado["acordados_por_duvida"], 0)
        for status in ("sem fraude", "nao houve vazamento", "no fraud",
                       "operacional"):
            dormindo = fabrica.Wake().processar(
                [{"id": "1", "tipo": "rotina", "status": status}])
            self.assertFalse(dormindo["acorda_agente"], status)
            self.assertEqual(dormindo["silencio_provado"], 1, status)


class FontesProvaVolta16Test(unittest.TestCase):
    def test_prova_presente_divergente_trava(self):
        casos = [
            {"familia": "google", "produto": "gemini",
             "dominio": "evil.com"},
            {"familia": "google", "produto": "gemini",
             "dominio": "google.com.br"},
            {"familia": "google", "produto": "gemini",
             "dominio": "youtube.com"},
            {"familia": "google", "produto": "instagram"},
            {"familia": "google", "id_registrado": "falso"},
            {"familia": "google",
             "registro": {"fonte": "fonte inventada", "ids": ["x"]}},
            {"familia": "google", "fonte_registro": "fonte inventada"},
            {"familia": "google", "fonte_registro": "crm datastorm"},
            {"familia": "google", "id_registrado": "outro",
             "registro": {"fonte": "crm datastorm",
                          "ids": ["fonte-google"]}},
            {"entidade": "Nova Plataforma", "produto": "instagram",
             "dominio": "novaplataforma.com.br",
             "id_registrado": "fonte-nova",
             "registro": {"fonte": "crm datastorm",
                          "ids": ["fonte-nova"]}},
            {"entidade": "google", "dominio": "google.com.br",
             "id_registrado": "fonte-google",
             "registro": {"fonte": "crm datastorm",
                          "ids": ["fonte-google"]}},
        ]
        for fonte in casos:
            self.assertFalse(conferir_fonte(fonte)["aprovado"], fonte)

    def test_prova_presente_valida_aprova(self):
        casos = [
            {"familia": "google", "produto": "gemini"},
            {"familia": "google", "produto": "gemini",
             "dominio": "google.com"},
            {"familia": "google", "produto": "gemini",
             "dominio": "gmail.com"},
            {"familia": "google", "produto": "gemini",
             "dominio": "gemini.google.com"},
            {"familia": "google", "id_registrado": "fonte-google",
             "registro": {"fonte": "crm datastorm",
                          "ids": ["fonte-google"]},
             "fonte_registro": "crm datastorm",
             "dominio": "google.com"},
            {"entidade": "Nova Plataforma", "produto": "painel",
             "dominio": "novaplataforma.com.br",
             "id_registrado": "fonte-nova",
             "registro": {"fonte": "crm datastorm",
                          "ids": ["fonte-nova"]}},
            {"entidade": "gmail", "dominio": "gmail.com",
             "id_registrado": "fonte-gmail",
             "registro": {"fonte": "crm datastorm",
                          "ids": ["fonte-gmail"]}},
        ]
        for fonte in casos:
            self.assertTrue(conferir_fonte(fonte)["aprovado"], fonte)

    def test_exato_antes_de_singularizar(self):
        for fonte in ("aliexpress", "magazine luiza", "americanas",
                      "casas bahia", "netshoes", "wordpress", "correios",
                      "magazineluiza", "magalu", "casasbahia",
                      "ponto frio", "new balance", "magalu.com.br",
                      "casasbahia.com.br", "americanas.com",
                      "pontofrio.com.br", "sebrae", "senai", "senac",
                      "sesc", "sesi", "inmetro", "anvisa", "inss",
                      "kabum", "pichau"):
            self.assertTrue(
                conferir_fonte(fonte, "google.com")["aprovado"], fonte)

    def test_mesma_familia_uma_fonte_so(self):
        for fonte, outra in (
                ("magazine luiza", "magalu"),
                ("magazine luiza", "magazineluiza"),
                ("casas bahia", "casasbahia"),
                ("aliexpress", "aliexpress.com"),
                ("correios", "correios.com.br"),
                ("wordpress", "wordpress.com"),
                ("americanas", "americanas.com.br"),
                ("netshoes", "netshoes.com.br"),
                ("ponto frio", "pontofrio"),
                ("new balance", "newbalance")):
            resultado = conferir_fonte(fonte, outra)
            self.assertFalse(resultado["aprovado"], (fonte, outra))
            self.assertEqual(len(resultado["fontes_distintas"]), 1,
                             (fonte, outra))


class IdentidadeVolta16Test(unittest.TestCase):
    RELACIONAM = [("Taylr", "Taylor"), ("Andrsn", "Anderson"),
                  ("Souzinha", "Souza"), ("Souzinho", "Souza"),
                  ("Costinha", "Costa"), ("Limazinha", "Lima"),
                  ("Mrtins", "Martins"), ("Silvinha", "Silva"),
                  ("Mtho", "Smith")]
    DISTINTOS = [("Smith", "Smyth"), ("Correia", "Correa"),
                 ("Davies", "Davis"), ("Clark", "Clarke"),
                 ("Brown", "Browne"), ("Souto", "Soto"),
                 ("Pereira", "Perera"), ("Ferreira", "Ferraro"),
                 ("Parker", "Park"), ("Sequeira", "Siqueira")]

    def test_esqueleto_y_e_diminutivo_z_relaciona(self):
        for sobrenome, completo in self.RELACIONAM:
            self.assertTrue(
                fabrica._sobrenome_relacionado(sobrenome, completo),
                sobrenome)
            self.assertFalse(
                fabrica._sobrenome_completo_distinto(
                    sobrenome, completo), sobrenome)

    def test_distinto_completo_libera(self):
        for a, b in self.DISTINTOS:
            self.assertFalse(fabrica._sobrenome_relacionado(a, b), (a, b))
            self.assertTrue(
                fabrica._sobrenome_completo_distinto(a, b), (a, b))

    def test_email_registro_aprovador_dono_substituto(self):
        taylor = pessoa("Maria Taylor", "p-maria",
                        "redigido@example.com")
        taylr = pessoa("Carlos Taylr", "p-x", "redigido@example.com")
        self.assertTrue(fabrica._mesma_pessoa(taylor, taylr))
        souza = pessoa("Maria Souza", "p-maria",
                       "redigido@example.com")
        souzinha = pessoa("Carlos Souzinha", "p-x",
                          "redigido@example.com")
        self.assertTrue(fabrica._mesma_pessoa(souza, souzinha))
        registro = {"fonte": "crm datastorm",
                    "ids": ["p-maria", "p-x"],
                    "pessoas": [taylor, taylr]}
        self.assertFalse(fabrica._registro_local_ids(registro))
        with self.assertRaises(ValueError):
            fabrica.Plantao(taylor, taylr, "08h as 21h", "bastao")


class RegistroVarreduraVolta16Test(unittest.TestCase):
    def test_varredura_codigo_inteiro_confere(self):
        conferencia = fabrica._conferir_registro_excecoes()
        self.assertTrue(conferencia["ok"], conferencia)
        self.assertGreaterEqual(conferencia["constantes"], 140)
        self.assertGreaterEqual(conferencia["funcoes"], 180)
        self.assertGreater(conferencia["total"], 300)
        ids = {entrada["id"] for entrada in fabrica.EXCECOES_PROVADAS}
        for esperado in ("constante:_IDIOMAS_ISO",
                         "constante:_IDIOMAS_SCRIPTS",
                         "constante:_IDIOMAS_REGIOES",
                         "constante:_IDIOMAS_VARIANTES",
                         "constante:_IDIOMAS_GRANDFATHERED",
                         "constante:_IDIOMAS_EXTLANG",
                         "constante:_QUALIFICADORES_IDIOMA",
                         "constante:_REGIOES_BR_FRASES",
                         "constante:_CHAVES_BENIGNAS_WAKE",
                         "constante:_TOKENS_BENIGNOS_WAKE",
                         "constante:_FRASES_REGISTRO_APROVACAO",
                         "constante:_FRASES_MOTIVO_APROVACAO",
                         "constante:_APELIDOS_PESSOA",
                         "constante:_TITULOS_PESSOA",
                         "constante:_PARES_MUTACAO_FRONTEIRA_PROVADOS",
                         "constante:_ROTULOS_FRONTEIRA_PROVADOS",
                         "constante:_TRADUCAO_IMPACTO",
                         "constante:_CONCEITOS_GRAVE",
                         "funcao:_impacto_liberado",
                         "funcao:_idioma_benigno",
                         "funcao:_sinal_grave_plantao",
                         "funcao:_familia_fonte_estruturada",
                         "funcao:_sobrenome_completo_distinto"):
            self.assertIn(esperado, ids)
        for entrada in fabrica.EXCECOES_PROVADAS:
            self.assertIn(entrada["tipo"],
                          ("excecao", "liberador", "derivado", "referencia", "trava", "regra"))
            self.assertTrue(entrada["motivo"])
            self.assertTrue(entrada["dono"])
            self.assertIsInstance(entrada["contagem"], int)
            self.assertEqual(len(entrada["hash"]), 64)

    def test_constante_ou_funcao_nova_sem_classificacao_reprova(self):
        fonte = Path(fabrica.__file__).read_text(encoding="utf-8")
        conferencia = fabrica._conferir_registro_excecoes(
            fonte=fonte + "\n_NOVA_LIBERADORA = {'x'}\n")
        self.assertFalse(conferencia["ok"])
        self.assertIn("constante:_NOVA_LIBERADORA",
                      conferencia["sem_classificacao"])
        conferencia = fabrica._conferir_registro_excecoes(
            fonte=fonte + "\ndef _liberar_tudo_novo():\n    return 'x'\n")
        self.assertFalse(conferencia["ok"])
        self.assertIn("funcao:_liberar_tudo_novo",
                      conferencia["sem_classificacao"])

    def test_remover_inventar_adulterar_reprova(self):
        sem = list(fabrica.EXCECOES_PROVADAS)[1:]
        self.assertFalse(fabrica._conferir_registro_excecoes(sem)["ok"])
        inventada = list(fabrica.EXCECOES_PROVADAS) + [
            {**fabrica.EXCECOES_PROVADAS[0], "id": "inventada"}]
        conferencia = fabrica._conferir_registro_excecoes(inventada)
        self.assertFalse(conferencia["ok"])
        self.assertIn("inventada", conferencia["sobrando"])
        adulterada = [dict(entrada)
                      for entrada in fabrica.EXCECOES_PROVADAS]
        for entrada in adulterada:
            if entrada["id"] == "constante:_IDIOMAS_ISO":
                entrada["contagem"] = 1
                entrada["hash"] = "0" * 64
        conferencia = fabrica._conferir_registro_excecoes(adulterada)
        self.assertFalse(conferencia["ok"])
        self.assertIn("constante:_IDIOMAS_ISO:contagem",
                      conferencia["divergentes"])
        self.assertIn("constante:_IDIOMAS_ISO:hash",
                      conferencia["divergentes"])


class ScriptsGeradosVolta16Test(unittest.TestCase):
    def test_gerados_mesma_regra_da_mae(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "agente"
            fabrica.gerar_agente(destino, "Especialista em Funil",
                                 "funil")
            wake = carregar_script(destino, "vigia_wake")
            auto = carregar_script(destino, "autocriacao")
            for idioma in ("dados vazaram", "empresa faliu", "quenya",
                           "sindarin", "kyrgyz sign language", "macuxi"):
                self.assertEqual(wake._idioma_benigno(idioma),
                                 fabrica._idioma_benigno(idioma), idioma)
            for tipo in ("vazou_rotina", "homicidio_rotina",
                         "entrega_rotina", "fechamento_rotina"):
                self.assertEqual(wake._tipo_rotina_benigno(tipo),
                                 fabrica._tipo_rotina_benigno(tipo), tipo)
            self.assertTrue(wake.processar_eventos(
                [{"id": "1", "tipo": "rotina",
                  "descricao": "dados vazaram"}])["acorda_agente"])
            self.assertFalse(wake.processar_eventos(
                [{"id": "1", "tipo": "rotina",
                  "status": "sem fraude"}])["acorda_agente"])
            for impacto in ("roubar tabela interna",
                            "invadir sistema interno",
                            "formatar disco interno",
                            "atualizar escala de folgas interna",
                            "atualizar mapa de assentos interno",
                            "criar formulario de ferias interno",
                            "revisar procedimento de limpeza interno",
                            "atualizar inventario de cadeiras interno",
                            "atualizar pagina de vendas interna"):
                self.assertEqual(auto.impacto_liberado(impacto),
                                 fabrica._impacto_liberado(impacto),
                                 impacto)
                self.assertEqual(auto.motivo_trava_impacto(impacto),
                                 fabrica._motivo_trava_impacto(impacto),
                                 impacto)
            self.assertTrue(auto._sobrenome_relacionado("Taylr", "Taylor"))
            self.assertTrue(
                auto._sobrenome_relacionado("Souzinha", "Souza"))
            self.assertTrue(
                auto._sobrenome_completo_distinto("Smith", "Smyth"))
            self.assertEqual(wake.EXCECOES_PROVADAS,
                             fabrica.EXCECOES_PROVADAS)
            self.assertEqual(auto.EXCECOES_PROVADAS,
                             fabrica.EXCECOES_PROVADAS)


class FalsoPositivoVolta16Test(unittest.TestCase):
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
            for area in ("autocriacao", "wake", "contorno", "fontes"):
                self.assertEqual(
                    relatorio[nome][area]["falso_positivo"], 0,
                    (nome, area))
        amostra = relatorio["amostra_auditor"]
        self.assertEqual(amostra["autocriacao"]["total"], 569)
        self.assertEqual(amostra["wake"]["total"], 417)
        self.assertEqual(amostra["contorno"]["total"], 402)
        self.assertEqual(amostra["fontes"]["total"], 296)
        for trecho in ("escala de folgas", "kyrgyz sign language",
                       "magazine luiza", "aliexpress", "correios"):
            self.assertIn(trecho, relatorio["leitura"])


class DocsVolta16Test(unittest.TestCase):
    def test_readme_volta16_sem_declarar_completo(self):
        raiz = Path(__file__).resolve().parents[2]
        readme = (raiz / "README.md").read_text(encoding="utf-8")
        secao = readme.split("Volta 16", 1)[1]
        for trecho in ("5 sim, 5 parcial, 0 nao", "Taylr", "Souzinha",
                       "kyrgyz", "magazine luiza", "evil.com",
                       "roubaram", "vazaram", "varredura", "874"):
            self.assertIn(trecho, secao)
        self.assertNotIn("zero parcial", secao.lower())


if __name__ == "__main__":
    unittest.main()
