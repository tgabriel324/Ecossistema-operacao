import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from maos_p0 import contexto, delegacao, policy

AGORA = 1_800_000_000.0

MISSAO_BOA = {
    "objetivo": "Provar identidade",
    "especialista": "pesquisa-identidade-mercado",
    "fontes": [{"nome": "Google", "obrigatoria": True, "referencia": "ficha"}],
    "regras": ["sem fonte para"],
    "travas": ["qa_identidade"],
    "decisoes": ["Google primeiro"],
    "erros_antigos": ["logo errada"],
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
    "prazo": "2027-12-18T18:00:00-03:00", "condicao_parada": "parada",
    "escalada": "Kael", "dono_final": "Kael",
}


class TestContexto(unittest.TestCase):
    def test_bom_pacote_pronto(self):
        pacote = contexto.montar_pacote(MISSAO_BOA)
        self.assertEqual(pacote["status"], "pronto")
        self.assertEqual(pacote["lacunas"], [])
        self.assertEqual(pacote["fontes"][0]["nome"], "Google")
        self.assertEqual(pacote["dono"], "Kael")

    def test_ruim_fonte_obrigatoria_faltando_recusa(self):
        missao = copy.deepcopy(MISSAO_BOA)
        missao["fontes"] = [{"nome": "Google", "obrigatoria": True, "presente": False}]
        pacote = contexto.montar_pacote(missao)
        self.assertEqual(pacote["status"], "recusado")
        self.assertTrue(any("fonte obrigatoria faltando" in l for l in pacote["lacunas"]))
        self.assertEqual(pacote["fontes"], [])

    def test_ruim_campo_vazio_e_orcamento_estourado(self):
        missao = copy.deepcopy(MISSAO_BOA)
        missao["dono"] = ""
        pacote = contexto.montar_pacote(missao, max_chars=50)
        self.assertEqual(pacote["status"], "recusado")
        self.assertTrue(any("dono" in l for l in pacote["lacunas"]))
        self.assertTrue(any("orcamento de contexto" in l for l in pacote["lacunas"]))


class TestDelegacao(unittest.TestCase):
    def test_bom_aprova_com_hash(self):
        resultado = delegacao.validar_contrato(CONTRATO_BOM)
        self.assertTrue(resultado["aprovado"])
        self.assertEqual(len(resultado["hash"]), 64)

    def test_ruim_cada_campo_faltando_reprova(self):
        for campo in CONTRATO_BOM:
            contrato = {k: v for k, v in CONTRATO_BOM.items() if k != campo}
            resultado = delegacao.validar_contrato(contrato)
            self.assertFalse(resultado["aprovado"], campo)

    def test_ruim_prazo_invalido_e_orcamento_zero(self):
        contrato = dict(CONTRATO_BOM, prazo="amanha", orcamento={"tokens": 0})
        resultado = delegacao.validar_contrato(contrato)
        self.assertFalse(resultado["aprovado"])
        self.assertEqual(len(resultado["erros"]), 2)


class TestPolicy(unittest.TestCase):
    def test_bom_leitura_e_envio_padrao_permitidos(self):
        self.assertEqual(policy.avaliar({"acao": "leitura"}, agora=AGORA)["decisao"], "permitir")
        envio = {"acao": "envio_externo", "padrao_aprovado": True, "hora": 10,
                 "janela": [8, 20.5], "texto": "Segue a proposta."}
        self.assertEqual(policy.avaliar(envio, agora=AGORA)["decisao"], "permitir")

    def test_sensivel_sem_aprovacao_pede(self):
        for acao in ("gasto", "exclusao", "fechamento"):
            decisao = policy.avaliar({"acao": acao, "valor": 10}, agora=AGORA)
            self.assertEqual(decisao["decisao"], "pedir_aprovacao", acao)

    def test_aprovacao_hash_exato_permite_e_mudanca_invalida(self):
        proposta = {"acao": "gasto", "valor": 50, "destino": "ferramenta",
                    "orcamento_restante": 100}
        aprovacao = {"aprovador": "Thomas", "hash": policy.hash_proposta(proposta),
                     "expira_em": AGORA + 3600}
        self.assertEqual(
            policy.avaliar(proposta, aprovacao, agora=AGORA)["decisao"], "permitir")
        mudada = dict(proposta, valor=60)
        self.assertEqual(
            policy.avaliar(mudada, aprovacao, agora=AGORA)["decisao"], "pedir_aprovacao")

    def test_burla_aprovador_errado_e_expirada(self):
        proposta = {"acao": "gasto", "valor": 50}
        h = policy.hash_proposta(proposta)
        for aprovacao in (
            {"aprovador": "Kael", "hash": h},
            {"aprovador": "Thomas", "hash": h, "expira_em": AGORA - 1},
            {"aprovador": "Thomas", "hash": "0" * 64},
        ):
            self.assertEqual(
                policy.avaliar(proposta, aprovacao, agora=AGORA)["decisao"],
                "pedir_aprovacao")

    def test_negar_promessa_orcamento_acao_desconhecida(self):
        proposta = {"acao": "envio_externo", "padrao_aprovado": True,
                    "texto": "Primeiro lugar garantido no Google"}
        aprovacao = {"aprovador": "Thomas", "hash": policy.hash_proposta(proposta)}
        self.assertEqual(
            policy.avaliar(proposta, aprovacao, agora=AGORA)["decisao"], "negar")
        estourado = {"acao": "gasto", "custo": 200, "orcamento_restante": 100}
        aprovacao2 = {"aprovador": "Thomas", "hash": policy.hash_proposta(estourado)}
        self.assertEqual(
            policy.avaliar(estourado, aprovacao2, agora=AGORA)["decisao"], "negar")
        self.assertEqual(
            policy.avaliar({"acao": "apagar_tudo"}, agora=AGORA)["decisao"], "negar")

    def test_destino_novo_dado_pessoal_fora_janela_pedem(self):
        casos = [
            {"acao": "envio_externo", "padrao_aprovado": True, "destino_novo": True},
            {"acao": "envio_externo", "padrao_aprovado": True, "contem_dado_pessoal": True},
            {"acao": "envio_externo", "padrao_aprovado": True, "hora": 23,
             "janela": [8, 20.5]},
        ]
        for proposta in casos:
            self.assertEqual(
                policy.avaliar(proposta, agora=AGORA)["decisao"], "pedir_aprovacao")


if __name__ == "__main__":
    unittest.main()
