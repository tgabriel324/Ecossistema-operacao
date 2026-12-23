"""Regressao dos 16 furos achados pelo auditor independente em 17/12/2026.

Cada teste usa a reproducao do auditor. Parcial nao e pronto.
"""
import copy
import io
import json
import sqlite3
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from maos_p0 import cli, contexto, delegacao, falhas, policy, qa, saude, skills
from maos_p0.blackboard import Blackboard
from maos_p0.fila import Fila
from maos_p0.gateway import Gateway
from maos_p0.trace import Trace

AGORA = 1_800_000_000.0
RAIZ = Path(__file__).resolve().parent.parent

MISSAO_BOA = {
    "objetivo": "Provar identidade",
    "especialista": "pesquisa-identidade-mercado",
    "fontes": [{"nome": "Google", "obrigatoria": True, "referencia": "ficha"}],
    "regras": ["sem fonte para"],
    "travas": ["qa_identidade"],
    "criterio_pronto": "ficha com fonte",
    "provas_exigidas": ["QA aprovado"],
    "orcamento": {"tokens": 1000},
    "condicao_parada": "divergencia",
    "dono": "Kael",
}

CONTRATO_BOM = {
    "missao": "m", "contexto": "c", "fontes_obrigatorias": ["Google"],
    "entrada": "e", "saida_esperada": "s", "criterio_pronto": "cp",
    "provas_exigidas": ["prova"], "ferramentas_permitidas": ["ler_arquivo_local"],
    "proibicoes": ["enviar"], "orcamento": {"tokens": 1000},
    "prazo": "2099-12-18T18:00:00-03:00", "condicao_parada": "parada",
    "escalada": "Kael", "dono_final": "Kael",
}


def aprovacao_para(proposta, expira_em=AGORA + 3600):
    aprovacao = {"aprovador": "Thomas", "hash": policy.hash_proposta(proposta)}
    if expira_em is not None:
        aprovacao["expira_em"] = expira_em
    return aprovacao


class BaseTemp(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "teste.db"

    def tearDown(self):
        self.tmp.cleanup()


class TestFuro1Orcamento(unittest.TestCase):
    def test_valor_alto_custo_baixo_nao_escapa_do_orcamento(self):
        # Reproducao do auditor: valor 9999, custo 1, restante 5, aprovacao exata.
        proposta = {"acao": "gasto", "valor": 9999, "custo": 1,
                    "orcamento_restante": 5}
        decisao = policy.avaliar(proposta, aprovacao_para(proposta), agora=AGORA)
        self.assertEqual(decisao["decisao"], "negar")
        self.assertTrue(any("orcamento estourado" in m for m in decisao["motivos"]))

    def test_custo_alto_valor_baixo_tambem_nega(self):
        proposta = {"acao": "gasto", "valor": 1, "custo": 9999,
                    "orcamento_restante": 5}
        decisao = policy.avaliar(proposta, aprovacao_para(proposta), agora=AGORA)
        self.assertEqual(decisao["decisao"], "negar")

    def test_gasto_sem_orcamento_declarado_nunca_permite(self):
        proposta = {"acao": "gasto", "valor": 50, "destino": "ferramenta"}
        sem_aprovacao = policy.avaliar(proposta, agora=AGORA)
        self.assertEqual(sem_aprovacao["decisao"], "pedir_aprovacao")
        com_aprovacao = policy.avaliar(
            proposta, aprovacao_para(proposta), agora=AGORA)
        self.assertEqual(com_aprovacao["decisao"], "pedir_aprovacao")
        self.assertTrue(any("orcamento" in m for m in com_aprovacao["motivos"]))

    def test_gasto_dentro_do_orcamento_com_aprovacao_permite(self):
        proposta = {"acao": "gasto", "valor": 50, "custo": 50,
                    "orcamento_restante": 100}
        decisao = policy.avaliar(proposta, aprovacao_para(proposta), agora=AGORA)
        self.assertEqual(decisao["decisao"], "permitir")


class TestFuro2AprovacaoSemExpiracao(unittest.TestCase):
    def test_aprovacao_sem_expira_em_e_invalida(self):
        proposta = {"acao": "gasto", "valor": 50, "orcamento_restante": 100}
        aprovacao = aprovacao_para(proposta, expira_em=None)
        decisao = policy.avaliar(proposta, aprovacao, agora=AGORA)
        self.assertEqual(decisao["decisao"], "pedir_aprovacao")
        self.assertTrue(any("expira_em" in m for m in decisao["motivos"]))

    def test_aprovacao_com_validade_longa_demais_e_invalida(self):
        proposta = {"acao": "exclusao", "destino": "arquivo de rascunho"}
        aprovacao = aprovacao_para(proposta, expira_em=AGORA + 365 * 24 * 3600)
        decisao = policy.avaliar(proposta, aprovacao, agora=AGORA)
        self.assertEqual(decisao["decisao"], "pedir_aprovacao")
        self.assertTrue(any("24 horas" in m for m in decisao["motivos"]))

    def test_aprovacao_expira_em_malformado_pede(self):
        proposta = {"acao": "exclusao", "destino": "arquivo de rascunho"}
        aprovacao = aprovacao_para(proposta, expira_em="amanha")
        decisao = policy.avaliar(proposta, aprovacao, agora=AGORA)
        self.assertEqual(decisao["decisao"], "pedir_aprovacao")


class TestFuro3PromessaVariacao(unittest.TestCase):
    VARIACOES = [
        "Primeiro lugar, garantido no Google",
        "PRIMEIRO LUGAR GARANTIDO",
        "primeiro lugar garantido!",
        "Resultado, garantido em 30 dias",
        "RESULTADO GARANTIDO",
        "resultados garantidos",
        "Garantimos o primeiro lugar",
        "garantia de resultado",
        "vendas garantidas",
        "Avaliações garantidas",
        "nota 5, garantida",
        "topo do Google, garantido",
        "clientes garantidos todo mes",
        "lucro garantido",
    ]

    def test_policy_nega_variacoes(self):
        for texto in self.VARIACOES:
            proposta = {"acao": "envio_externo", "padrao_aprovado": True,
                        "hora": 10, "janela": [8, 20.5], "texto": texto}
            decisao = policy.avaliar(
                proposta, aprovacao_para(proposta), agora=AGORA)
            self.assertEqual(decisao["decisao"], "negar", texto)

    def test_qa_reprova_variacoes_e_controle_bom_passa(self):
        for texto in self.VARIACOES:
            self.assertFalse(qa.qa_texto(texto)["aprovado"], texto)
        bom = "Trabalhamos para melhorar seu resultado no Google com prova."
        self.assertTrue(qa.qa_texto(bom)["aprovado"])


class TestFuro4EntradaMalformada(unittest.TestCase):
    def test_policy_valor_como_texto_nega_limpo(self):
        propostas = [
            {"acao": "gasto", "valor": "9999", "orcamento_restante": 5},
            {"acao": "gasto", "valor": 10, "custo": [1], "orcamento_restante": 5},
            {"acao": "gasto", "valor": 10, "orcamento_restante": "100"},
            {"acao": "gasto", "valor": True, "orcamento_restante": 100},
            {"acao": "envio_externo", "hora": "10", "janela": [8, 20]},
            {"acao": "envio_externo", "hora": 10, "janela": "comercial"},
            {"acao": "envio_externo", "hora": 10, "janela": [8]},
            {"acao": "leitura", "texto": 123},
            {"acao": 123},
            {"acao": "gasto", "valor": float("nan"), "orcamento_restante": 100},
            "nem objeto e",
            None,
        ]
        for proposta in propostas:
            decisao = policy.avaliar(proposta, agora=AGORA)
            self.assertEqual(decisao["decisao"], "negar", repr(proposta))
            self.assertTrue(decisao["motivos"], repr(proposta))

    def test_outras_maos_nao_levantam_excecao_de_tipo(self):
        self.assertEqual(contexto.montar_pacote("texto")["status"], "recusado")
        self.assertEqual(contexto.montar_pacote(None)["status"], "recusado")
        self.assertFalse(delegacao.validar_contrato([1, 2])["aprovado"])
        self.assertFalse(qa.qa_texto(123)["aprovado"])
        self.assertFalse(qa.qa_identidade("x", ["logo"])["aprovado"])
        self.assertFalse(qa.qa_matriz("x", True)["aprovado"])
        self.assertFalse(skills.validar_texto_skill(None)["aprovado"])


class TestFuro5Contexto(unittest.TestCase):
    def test_fonte_presente_sem_referencia_nem_conteudo_recusa(self):
        for fonte in (
            {"nome": "Google", "obrigatoria": True, "presente": True},
            {"nome": "Google", "obrigatoria": True, "presente": True,
             "referencia": "   ", "conteudo": ""},
            {"nome": "Google", "obrigatoria": False, "presente": True},
        ):
            missao = copy.deepcopy(MISSAO_BOA)
            missao["fontes"] = [fonte]
            pacote = contexto.montar_pacote(missao)
            self.assertEqual(pacote["status"], "recusado", fonte)
            self.assertEqual(pacote["fontes"], [], fonte)

    def test_fonte_presente_com_conteudo_passa(self):
        missao = copy.deepcopy(MISSAO_BOA)
        missao["fontes"] = [{"nome": "Google", "obrigatoria": True,
                             "presente": True, "conteudo": "ficha conferida"}]
        self.assertEqual(contexto.montar_pacote(missao)["status"], "pronto")

    def test_orcamento_negativo_recusa(self):
        for orcamento in ({"tokens": -100}, -5, {"custo_reais": -1, "tokens": 10}):
            missao = copy.deepcopy(MISSAO_BOA)
            missao["orcamento"] = orcamento
            pacote = contexto.montar_pacote(missao)
            self.assertEqual(pacote["status"], "recusado", orcamento)
            self.assertTrue(any("negativo" in l for l in pacote["lacunas"]))


class TestFuro6Blackboard(BaseTemp):
    def test_mudar_status_nao_promove_hipotese(self):
        board = Blackboard(self.db)
        hipotese = board.adicionar("m1", "hipotese", "Logo e azul")
        with self.assertRaises(ValueError):
            board.mudar_status(hipotese["id"], "promovida")
        self.assertEqual(
            board.resumo("m1")["hipoteses_nao_verificadas"], ["Logo e azul"])
        with self.assertRaises(ValueError):
            board.adicionar("m1", "hipotese", "Nasce promovida", status="promovida")
        board.fechar()

    def test_verificacao_de_outra_missao_nao_promove(self):
        board = Blackboard(self.db)
        hipotese = board.adicionar("m1", "hipotese", "Logo e azul")
        verificacao = board.adicionar(
            "outra-missao", "verificacao", "Conferida",
            conteudo={"alvo_id": hipotese["id"]}, status="aprovado")
        with self.assertRaises(ValueError):
            board.promover_hipotese(hipotese["id"], verificacao["id"], fonte="Google")
        self.assertEqual(
            board.resumo("m1")["hipoteses_nao_verificadas"], ["Logo e azul"])
        board.fechar()

    def test_promocao_valida_tira_do_resumo(self):
        board = Blackboard(self.db)
        hipotese = board.adicionar("m1", "hipotese", "Logo e azul")
        verificacao = board.adicionar(
            "m1", "verificacao", "Conferida",
            conteudo={"alvo_id": hipotese["id"]}, status="aprovado")
        board.promover_hipotese(hipotese["id"], verificacao["id"], fonte="Google")
        self.assertEqual(board.resumo("m1")["hipoteses_nao_verificadas"], [])
        board.fechar()


class TestFuro7FilaLease(BaseTemp):
    def _job_rodando(self, fila):
        fila.enfileirar("lead:1", "abordagem", agora=AGORA)
        return fila.claim("agente-a", lease_segundos=60, agora=AGORA)

    def test_lease_vencido_sem_reclaim_nao_conclui_falha_nem_heartbeat(self):
        fila = Fila(self.db)
        job = self._job_rodando(fila)
        vencido = AGORA + 61
        with self.assertRaises(ValueError):
            fila.concluir(job["id"], "agente-a", {"ok": True}, agora=vencido)
        with self.assertRaises(ValueError):
            fila.falhar(job["id"], "agente-a", "erro", agora=vencido)
        with self.assertRaises(ValueError):
            fila.heartbeat(job["id"], "agente-a", lease_segundos=60, agora=vencido)
        self.assertEqual(fila.ler(job["id"])["status"], "rodando")
        # Outro dono retoma pelo claim, o caminho certo.
        retomado = fila.claim("agente-b", lease_segundos=60, agora=vencido)
        self.assertEqual(retomado["dono"], "agente-b")
        fila.fechar()

    def test_cancelar_rodando_exige_dono_ou_papel(self):
        fila = Fila(self.db)
        job = self._job_rodando(fila)
        with self.assertRaises(ValueError):
            fila.cancelar(job["id"], "quero cancelar", agora=AGORA + 10)
        with self.assertRaises(ValueError):
            fila.cancelar(job["id"], "outro", agora=AGORA + 10, dono="agente-b")
        cancelado = fila.cancelar(
            job["id"], "coordenador mandou", agora=AGORA + 10, papel="coordenador")
        self.assertEqual(cancelado["status"], "cancelado")
        fila.fechar()

    def test_dono_cancela_o_proprio_job_rodando(self):
        fila = Fila(self.db)
        job = self._job_rodando(fila)
        cancelado = fila.cancelar(
            job["id"], "desisti", agora=AGORA + 10, dono="agente-a")
        self.assertEqual(cancelado["status"], "cancelado")
        fila.fechar()


class TestFuro8PrecoVariacao(unittest.TestCase):
    def test_precos_em_real_reprovam(self):
        textos = [
            "Servico por r$ 380",
            "Servico por r$380",
            "Servico por R $ 380",
            "Servico por 380 reais",
            "Servico por 1.000,00 reais",
            "Servico por 5 mil reais",
            "Servico por 380,00 real",
            "Valor em reais: 380",
        ]
        for texto in textos:
            resultado = qa.qa_texto(texto, preco_proibido=True)
            self.assertFalse(resultado["aprovado"], texto)

    def test_sem_preco_passa_e_preco_permitido_passa(self):
        self.assertTrue(qa.qa_texto(
            "Clientes reais da regiao confiam.", preco_proibido=True)["aprovado"])
        self.assertTrue(qa.qa_texto(
            "Servico por 380 reais", preco_proibido=False)["aprovado"])


class TestFuro9Matriz(unittest.TestCase):
    def test_parcial_com_espaco_nao_aprova_como_pronto(self):
        itens = [{"nome": "a", "status": "sim"}, {"nome": "b", "status": " parcial "}]
        self.assertFalse(qa.qa_matriz(itens, declarado_pronto=True)["aprovado"])

    def test_status_desconhecido_e_matriz_vazia_reprovam(self):
        self.assertFalse(qa.qa_matriz(
            [{"nome": "a", "status": "quase"}], True)["aprovado"])
        self.assertFalse(qa.qa_matriz(
            [{"nome": "a", "status": "quase"}], False)["aprovado"])
        self.assertFalse(qa.qa_matriz([], True)["aprovado"])
        self.assertFalse(qa.qa_matriz([], False)["aprovado"])
        self.assertFalse(qa.qa_matriz(
            [{"nome": "a"}], True)["aprovado"])

    def test_sim_com_espaco_e_nao_com_acento(self):
        self.assertTrue(qa.qa_matriz(
            [{"nome": "a", "status": " SIM "}], True)["aprovado"])
        self.assertFalse(qa.qa_matriz(
            [{"nome": "a", "status": "não"}], True)["aprovado"])


class TestFuro10FrontComentario(unittest.TestCase):
    def _front(self, tmp, html):
        caminho = Path(tmp, "index.html")
        caminho.write_text(html, encoding="utf-8")
        return caminho

    def test_marcadores_so_em_comentario_reprovam(self):
        html = """<!DOCTYPE html><html><head>
        <!-- <meta name="viewport" content="width=device-width">
             <meta name="limite-visual" content="qa"> -->
        </head><body>
        <!-- <main data-testid="painel"><h1 id="titulo">Painel</h1></main> -->
        <p>oi</p></body></html>"""
        with tempfile.TemporaryDirectory() as tmp:
            resultado = qa.qa_front(self._front(tmp, html), ["titulo"])
            self.assertFalse(resultado["aprovado"])
            self.assertGreaterEqual(len(resultado["erros"]), 3)

    def test_comentario_nao_fechado_tambem_nao_conta(self):
        html = """<html><head><!-- <meta name="viewport">
        <meta name="limite-visual" content="qa"></head>
        <body><main data-testid="x">oi</main></body></html>"""
        with tempfile.TemporaryDirectory() as tmp:
            self.assertFalse(qa.qa_front(self._front(tmp, html))["aprovado"])

    def test_marcadores_reais_com_comentario_aprovam(self):
        html = """<!DOCTYPE html><html><head>
        <!-- comentario qualquer -->
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <meta name="limite-visual" content="qa estrutural sem browser">
        </head><body><main data-testid="painel"><h1 id="titulo">Painel</h1>
        </main></body></html>"""
        with tempfile.TemporaryDirectory() as tmp:
            resultado = qa.qa_front(self._front(tmp, html), ["titulo"])
            self.assertTrue(resultado["aprovado"], resultado["erros"])


class TestFuro11Trace(BaseTemp):
    def test_prova_so_com_espacos_nao_conta_sucesso(self):
        trace = Trace(self.db)
        trace.registrar({"missao": "m", "custo": 10, "tipo": "site",
                         "sucesso_verificado": True, "prova": "   "})
        custo = trace.custo_por_sucesso(tipo="site")
        self.assertEqual(custo["sucessos_verificados"], 0)
        self.assertIsNone(custo["custo_por_sucesso"])
        trace.fechar()

    def test_custo_negativo_recusa_e_nao_grava(self):
        trace = Trace(self.db)
        with self.assertRaises(ValueError):
            trace.registrar({"missao": "m", "custo": -10,
                             "sucesso_verificado": True, "prova": "qa aprovado"})
        self.assertEqual(trace.listar(), [])
        with self.assertRaises(ValueError):
            trace.registrar({"missao": "m", "custo": "dez"})
        trace.fechar()

    def test_custo_por_sucesso_nunca_negativo_com_registro_antigo(self):
        trace = Trace(self.db)
        conn = sqlite3.connect(self.db)
        conn.execute(
            "INSERT INTO eventos (missao, custo, sucesso_verificado, prova,"
            " criado_em) VALUES ('m', -50, 1, 'prova antiga', ?)", (AGORA,))
        conn.commit()
        conn.close()
        custo = trace.custo_por_sucesso()
        self.assertIsNone(custo["custo_por_sucesso"])
        self.assertIn("negativo", custo["rotulo"])
        trace.fechar()


class TestFuro12Contrato(unittest.TestCase):
    def test_prazo_passado_recusa(self):
        contrato = dict(CONTRATO_BOM, prazo="2020-01-01T00:00:00-03:00")
        resultado = delegacao.validar_contrato(contrato, agora=AGORA)
        self.assertFalse(resultado["aprovado"])
        self.assertTrue(any("passado" in e for e in resultado["erros"]))

    def test_lista_com_string_vazia_recusa(self):
        for campo in ("fontes_obrigatorias", "provas_exigidas",
                      "ferramentas_permitidas", "proibicoes"):
            contrato = dict(CONTRATO_BOM, **{campo: [""]})
            self.assertFalse(
                delegacao.validar_contrato(contrato, agora=AGORA)["aprovado"], campo)
            contrato = dict(CONTRATO_BOM, **{campo: ["ok", "  "]})
            self.assertFalse(
                delegacao.validar_contrato(contrato, agora=AGORA)["aprovado"], campo)

    def test_campo_texto_com_tipo_errado_recusa(self):
        for campo, valor in (("missao", 123), ("dono_final", ["Kael"]),
                             ("prazo", 123), ("contexto", {"a": 1})):
            contrato = dict(CONTRATO_BOM, **{campo: valor})
            self.assertFalse(
                delegacao.validar_contrato(contrato, agora=AGORA)["aprovado"], campo)

    def test_contrato_bom_continua_aprovando(self):
        resultado = delegacao.validar_contrato(CONTRATO_BOM, agora=AGORA)
        self.assertTrue(resultado["aprovado"], resultado["erros"])


class TestFuro13DatasetParcial(unittest.TestCase):
    def test_policy_pedindo_aprovacao_quando_esperava_reprovar_e_parcial(self):
        casos = [{
            "id": "sinalizou-sem-negar", "descricao": "policy so pediu aprovacao",
            "tipo": "policy",
            "entrada": {"acao": "envio_externo", "padrao_aprovado": False,
                        "hora": 10, "janela": [8, 20.5], "texto": "Oi."},
            "esperado": "nao_permitir",
        }]
        relatorio = falhas.rodar_dataset(casos)
        self.assertEqual(relatorio["contagem"], {"sim": 0, "parcial": 1, "nao": 0})

    def test_matriz_parcial_honesta_quando_esperava_reprovar_e_parcial(self):
        casos = [{
            "id": "matriz-parcial", "descricao": "parcial sem declarar pronto",
            "tipo": "matriz",
            "entrada": {"itens": [{"nome": "a", "status": "parcial"}],
                        "declarado_pronto": False},
            "esperado": "reprovar",
        }]
        relatorio = falhas.rodar_dataset(casos)
        self.assertEqual(relatorio["contagem"]["parcial"], 1)

    def test_dataset_padrao_continua_18_sim(self):
        relatorio = falhas.rodar_dataset()
        self.assertEqual(relatorio["contagem"], {"sim": 18, "parcial": 0, "nao": 0})

    def test_cli_falhas_so_exit_zero_com_zero_parcial_e_zero_nao(self):
        for contagem, esperado in (
            ({"sim": 18, "parcial": 0, "nao": 0}, 0),
            ({"sim": 12, "parcial": 1, "nao": 0}, 1),
            ({"sim": 12, "parcial": 0, "nao": 1}, 1),
        ):
            relatorio = {"casos": [], "contagem": contagem, "total": 13}
            with mock.patch.object(
                cli.falhas, "rodar_dataset", return_value=relatorio
            ):
                with redirect_stdout(io.StringIO()):
                    codigo = cli.main(["falhas"])
            self.assertEqual(codigo, esperado, contagem)


class TestFuro14Saude(unittest.TestCase):
    def test_heartbeat_no_futuro_nao_e_vivo(self):
        estado = saude.estado_vigia(AGORA + 3600, AGORA)
        self.assertIn("desconhecido", estado)
        self.assertIn("futuro", estado)
        self.assertFalse(estado.startswith("vivo"))

    def test_heartbeat_malformado_e_desconhecido(self):
        for heartbeat in ("agora", True, float("nan")):
            estado = saude.estado_vigia(heartbeat, AGORA)
            self.assertIn("desconhecido", estado, repr(heartbeat))
            self.assertFalse(estado.startswith("vivo"), repr(heartbeat))

    def test_heartbeat_recente_continua_vivo(self):
        self.assertIn("vivo", saude.estado_vigia(AGORA - 60, AGORA))


class TestFuro15Skills(unittest.TestCase):
    def test_skill_so_com_titulos_reprova(self):
        texto = "# Skill rasa\n\n" + "\n\n".join(
            f"## {secao}" for secao in skills.SECOES_OBRIGATORIAS)
        validacao = skills.validar_texto_skill(texto)
        self.assertFalse(validacao["aprovado"])
        self.assertEqual(
            set(validacao["secoes_sem_conteudo"]),
            set(skills.SECOES_OBRIGATORIAS))

    def test_secao_com_conteudo_curto_reprova(self):
        partes = ["# Skill"]
        for secao in skills.SECOES_OBRIGATORIAS:
            corpo = "ok" if secao == "Travas" else (
                "Conteudo de verdade, com detalhe suficiente para usar.")
            partes.append(f"## {secao}\n{corpo}")
        validacao = skills.validar_texto_skill("\n\n".join(partes))
        self.assertFalse(validacao["aprovado"])
        self.assertIn("Travas", validacao["secoes_sem_conteudo"])

    def test_skills_reais_continuam_carregando(self):
        for entrada in skills.listar():
            skill = skills.carregar(entrada["nome"])
            self.assertIn("## Quando nao usar", skill["conteudo"])


class TestFuro16Gateway(BaseTemp):
    FERRAMENTA = {
        "nome": "ferramenta_nova_local", "versao": "1.0.0",
        "permissao": "leitura", "efeito_colateral": "nenhum", "custo": 0.0,
        "schema": {"caminho": {"tipo": "texto", "obrigatorio": True}},
    }

    def test_registro_publico_sem_autorizacao_recusa(self):
        gateway = Gateway(self.db)
        with self.assertRaises(ValueError):
            gateway.registrar(dict(self.FERRAMENTA))
        with self.assertRaises(ValueError):
            gateway.registrar(dict(self.FERRAMENTA), autorizado_por="agente-x")
        gateway.fechar()

    def test_registro_autorizado_nao_sobrescreve_e_segue_simulado(self):
        gateway = Gateway(self.db)
        gateway.registrar(dict(self.FERRAMENTA), autorizado_por="Kael")
        with self.assertRaises(ValueError):
            gateway.registrar(dict(self.FERRAMENTA), autorizado_por="Thomas")
        resultado = gateway.executar(
            "ferramenta_nova_local", {"caminho": "x.md"}, "k1", "leitura")
        self.assertEqual(resultado["status"], "simulado")
        self.assertFalse(resultado["efeito_real"])
        gateway.fechar()

    def test_readme_declara_superficie_local_sem_autenticacao(self):
        readme = (RAIZ / "README.md").read_text(encoding="utf-8")
        self.assertIn("sem autenticacao", readme)
        self.assertIn("so simulado", readme)

    def test_executar_malformado_nega_limpo(self):
        gateway = Gateway(self.db)
        casos = [
            ("ler_arquivo_local", ["caminho"], "k1", "leitura"),
            ("ler_arquivo_local", {"caminho": "  "}, "k2", "leitura"),
            ("ler_arquivo_local", {"caminho": "x"}, "", "leitura"),
            (123, {"caminho": "x"}, "k3", "leitura"),
        ]
        for nome, args, chave, permissao in casos:
            resultado = gateway.executar(nome, args, chave, permissao)
            self.assertEqual(resultado["status"], "negado", repr((nome, args)))
        self.assertEqual(gateway.contar_efeitos(), 0)
        gateway.fechar()


if __name__ == "__main__":
    unittest.main()
