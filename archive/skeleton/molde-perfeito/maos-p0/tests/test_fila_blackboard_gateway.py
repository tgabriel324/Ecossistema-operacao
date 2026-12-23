import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from maos_p0.blackboard import Blackboard
from maos_p0.fila import DuplicidadeError, Fila
from maos_p0.gateway import Gateway

AGORA = 1_800_000_000.0


class BaseTemp(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "teste.db"

    def tearDown(self):
        self.tmp.cleanup()


class TestFila(BaseTemp):
    def test_bom_fluxo_claim_heartbeat_concluir_relido(self):
        fila = Fila(self.db)
        job = fila.enfileirar("lead:1", "abordagem", prioridade=5, agora=AGORA)
        fila.enfileirar("lead:2", "abordagem", prioridade=1, agora=AGORA)
        pego = fila.claim("agente-a", lease_segundos=60, agora=AGORA)
        self.assertEqual(pego["id"], job["id"])  # prioridade maior primeiro
        renovado = fila.heartbeat(pego["id"], "agente-a", lease_segundos=60, agora=AGORA + 50)
        self.assertEqual(renovado["lease_expira"], AGORA + 110)
        concluido = fila.concluir(pego["id"], "agente-a", {"ok": True}, agora=AGORA + 60)
        self.assertEqual(concluido["status"], "concluido")
        self.assertEqual(fila.ler(pego["id"])["resultado"], {"ok": True})
        fila.fechar()

    def test_duplicidade_dono_unico_por_entidade(self):
        fila = Fila(self.db)
        fila.enfileirar("lead:1", "abordagem", agora=AGORA)
        with self.assertRaises(DuplicidadeError):
            fila.enfileirar("lead:1", "abordagem", agora=AGORA)
        fila.fechar()

    def test_claim_atomico_segunda_conexao_nao_pega_o_mesmo(self):
        fila_a, fila_b = Fila(self.db), Fila(self.db)
        fila_a.enfileirar("lead:1", "abordagem", agora=AGORA)
        self.assertIsNotNone(fila_a.claim("a", agora=AGORA))
        self.assertIsNone(fila_b.claim("b", agora=AGORA))
        fila_a.fechar(); fila_b.fechar()

    def test_lease_expirado_outro_dono_pega_heartbeat_segura(self):
        fila = Fila(self.db)
        fila.enfileirar("lead:1", "abordagem", agora=AGORA)
        job = fila.claim("a", lease_segundos=60, agora=AGORA)
        fila.heartbeat(job["id"], "a", lease_segundos=60, agora=AGORA + 50)
        self.assertIsNone(fila.claim("b", agora=AGORA + 100))  # lease renovado segura
        retomado = fila.claim("b", agora=AGORA + 200)  # lease vencido, retoma
        self.assertEqual(retomado["dono"], "b")
        with self.assertRaises(ValueError):
            fila.concluir(job["id"], "a", agora=AGORA + 201)  # dono antigo nao conclui
        fila.fechar()

    def test_dead_letter_apos_tentativas_e_cancelamento(self):
        fila = Fila(self.db)
        fila.enfileirar("lead:1", "abordagem", max_tentativas=2, agora=AGORA)
        for i in range(2):
            job = fila.claim("a", agora=AGORA + i)
            resultado = fila.falhar(job["id"], "a", "erro repetido", agora=AGORA + i)
        self.assertEqual(resultado["status"], "dead")
        self.assertEqual(resultado["tentativas"], 2)
        outro = fila.enfileirar("lead:2", "abordagem", agora=AGORA)
        self.assertEqual(fila.cancelar(outro["id"], "sem interesse")["status"], "cancelado")
        # entidade liberada depois de dead ou cancelado pode voltar
        fila.enfileirar("lead:1", "abordagem", agora=AGORA)
        fila.fechar()


class TestBlackboard(BaseTemp):
    def test_bom_tipos_resumo_e_promocao_com_verificacao(self):
        board = Blackboard(self.db)
        board.adicionar("m1", "objetivo", "Provar identidade", autor="kael")
        hipotese = board.adicionar("m1", "hipotese", "Logo e azul", autor="agente")
        verificacao = board.adicionar(
            "m1", "verificacao", "Logo conferida na fachada",
            conteudo={"alvo_id": hipotese["id"]}, status="aprovado", autor="auditor")
        fato = board.promover_hipotese(hipotese["id"], verificacao["id"],
                                       fonte="Google Meu Negocio")
        self.assertEqual(fato["tipo"], "fato")
        self.assertEqual(board.ler(hipotese["id"])["status"], "promovida")
        resumo = board.resumo("m1")
        self.assertEqual(resumo["por_tipo"]["fato"], 1)
        board.fechar()

    def test_ruim_hipotese_sem_verificacao_nao_vira_fato(self):
        board = Blackboard(self.db)
        hipotese = board.adicionar("m1", "hipotese", "Cliente vai fechar")
        with self.assertRaises(ValueError):
            board.promover_hipotese(hipotese["id"], 999, fonte="achismo")
        reprovada = board.adicionar(
            "m1", "verificacao", "Conferiu e nao bate",
            conteudo={"alvo_id": hipotese["id"]}, status="reprovado")
        with self.assertRaises(ValueError):
            board.promover_hipotese(hipotese["id"], reprovada["id"], fonte="x")
        board.fechar()

    def test_ruim_fato_sem_fonte_e_tipo_fora_do_quadro(self):
        board = Blackboard(self.db)
        with self.assertRaises(ValueError):
            board.adicionar("m1", "fato", "Fato inventado")
        with self.assertRaises(ValueError):
            board.adicionar("m1", "fofoca", "Tipo livre nao entra")
        board.adicionar("m1", "bloqueio", "Sem foto provada")
        self.assertEqual(board.resumo("m1")["bloqueios_abertos"], ["Sem foto provada"])
        board.fechar()


class TestGateway(BaseTemp):
    def test_bom_simulado_idempotente_sem_duplicar_efeito(self):
        gateway = Gateway(self.db)
        args = {"caminho": "rascunho.md", "conteudo": "texto"}
        um = gateway.executar("gravar_rascunho_local", args, "missao1:etapa1", "rascunho")
        dois = gateway.executar("gravar_rascunho_local", args, "missao1:etapa1", "rascunho")
        self.assertEqual(um["status"], "simulado")
        self.assertFalse(um["efeito_real"])
        self.assertTrue(dois["duplicado"])
        self.assertEqual(gateway.contar_efeitos(), 1)
        gateway.fechar()

    def test_ruim_fora_catalogo_permissao_schema_e_chave_reusada(self):
        gateway = Gateway(self.db)
        self.assertEqual(
            gateway.executar("enviar_whatsapp", {}, "k1", "envio")["status"], "negado")
        self.assertEqual(
            gateway.executar("ler_arquivo_local", {"caminho": "x"}, "k2", "admin")["status"],
            "negado")
        self.assertEqual(
            gateway.executar("ler_arquivo_local", {}, "k3", "leitura")["status"], "negado")
        self.assertEqual(
            gateway.executar("ler_arquivo_local", {"caminho": 123}, "k4", "leitura")["status"],
            "negado")
        gateway.executar("ler_arquivo_local", {"caminho": "a"}, "k5", "leitura")
        conflito = gateway.executar("ler_arquivo_local", {"caminho": "b"}, "k5", "leitura")
        self.assertEqual(conflito["status"], "negado")
        self.assertEqual(gateway.contar_efeitos(), 1)
        gateway.fechar()


if __name__ == "__main__":
    unittest.main()
