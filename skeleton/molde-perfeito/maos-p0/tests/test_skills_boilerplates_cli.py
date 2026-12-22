import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from maos_p0 import boilerplates, skills

RAIZ = Path(__file__).resolve().parent.parent
SKILLS_ESPERADAS = {"diagnostico", "identidade", "pdf", "site", "follow-up",
                    "qa", "pesquisa", "oferta", "call", "fechamento", "fechamento-missao"}
BOILERS_ESPERADOS = {"site-premio", "pdf-diagnostico", "oferta", "empresa",
                     "comunidade", "front", "backend", "agente-especialista"}


class TestSkills(unittest.TestCase):
    def test_bom_todas_carregam_com_secoes(self):
        nomes = {s["nome"] for s in skills.listar()}
        self.assertEqual(nomes, SKILLS_ESPERADAS)
        for nome in nomes:
            skill = skills.carregar(nome)
            self.assertIn("## Quando nao usar", skill["conteudo"])

    def test_ruim_fora_do_indice_e_incompleta(self):
        with self.assertRaises(ValueError):
            skills.carregar("skill-inventada")
        validacao = skills.validar_texto_skill("# Skill rasa\n\n## Objetivo\nso isso")
        self.assertFalse(validacao["aprovado"])
        self.assertIn("Travas", validacao["secoes_faltando"])


class TestBoilerplates(unittest.TestCase):
    def test_bom_gera_com_variavel_provada(self):
        tipos = {b["tipo"] for b in boilerplates.listar()}
        self.assertEqual(tipos, BOILERS_ESPERADOS)
        for definicao in boilerplates.listar():
            self.assertTrue(definicao["exemplo_bom"])
            self.assertTrue(definicao["exemplo_ruim"])
            variaveis = {v: {"valor": "provado", "fonte": "fonte real"}
                         for v in definicao["variaveis_obrigatorias"]}
            resultado = boilerplates.gerar(definicao["tipo"], variaveis)
            self.assertEqual(resultado["status"], "gerado", definicao["tipo"])
            self.assertTrue(resultado["checklist"] and resultado["qa"])

    def test_ruim_sem_fonte_recusa_e_fora_do_indice(self):
        resultado = boilerplates.gerar("site-premio", {
            "empresa": {"valor": "Empresa X", "fonte": ""},
        })
        self.assertEqual(resultado["status"], "recusado")
        self.assertTrue(any("sem fonte" in l for l in resultado["lacunas"]))
        with self.assertRaises(ValueError):
            boilerplates.gerar("boilerplate-inventado", {})


class TestCLI(unittest.TestCase):
    def rodar(self, *args):
        return subprocess.run(
            [sys.executable, str(RAIZ / "maos.py"), *args],
            capture_output=True, text=True, timeout=30)

    def test_cli_contexto_bom_e_ruim(self):
        bom = self.rodar("contexto", "--entrada", str(RAIZ / "exemplos/missao-boa.json"))
        self.assertEqual(bom.returncode, 0, bom.stdout + bom.stderr)
        self.assertEqual(json.loads(bom.stdout)["status"], "pronto")
        ruim = self.rodar("contexto", "--entrada", str(RAIZ / "exemplos/missao-ruim.json"))
        self.assertEqual(ruim.returncode, 1)
        self.assertEqual(json.loads(ruim.stdout)["status"], "recusado")

    def test_cli_delegacao_policy_falhas_skills_saude(self):
        delegacao = self.rodar("delegacao", "--entrada",
                               str(RAIZ / "exemplos/contrato-bom.json"))
        self.assertEqual(delegacao.returncode, 0, delegacao.stdout)
        policy = self.rodar("policy", "--entrada",
                            str(RAIZ / "exemplos/proposta-gasto.json"))
        self.assertEqual(policy.returncode, 1)
        self.assertEqual(json.loads(policy.stdout)["decisao"], "pedir_aprovacao")
        falhas = self.rodar("falhas")
        self.assertEqual(falhas.returncode, 0, falhas.stdout)
        self.assertEqual(json.loads(falhas.stdout)["contagem"]["nao"], 0)
        listar = self.rodar("skills", "listar")
        self.assertEqual(len(json.loads(listar.stdout)), 11)
        saude = self.rodar("saude")
        self.assertEqual(saude.returncode, 0)
        self.assertIn("desconhecido", saude.stdout)

    def test_cli_fila_blackboard_gateway_trace(self):
        with tempfile.TemporaryDirectory() as tmp:
            fila_db = str(Path(tmp, "fila.db"))
            enfileirar = self.rodar("fila", "--db", fila_db, "enfileirar",
                                    "--entidade", "lead:1")
            self.assertEqual(enfileirar.returncode, 0, enfileirar.stdout)
            duplicado = self.rodar("fila", "--db", fila_db, "enfileirar",
                                   "--entidade", "lead:1")
            self.assertEqual(duplicado.returncode, 1)
            claim = self.rodar("fila", "--db", fila_db, "claim", "--dono", "agente-a")
            self.assertEqual(json.loads(claim.stdout)["dono"], "agente-a")

            board_db = str(Path(tmp, "board.db"))
            adicionar = self.rodar("blackboard", "--db", board_db, "adicionar",
                                   "--missao", "m1", "--tipo", "objetivo",
                                   "--titulo", "Provar identidade")
            self.assertEqual(adicionar.returncode, 0, adicionar.stdout)
            resumo = self.rodar("blackboard", "--db", board_db, "resumo", "--missao", "m1")
            self.assertEqual(json.loads(resumo.stdout)["total"], 1)

            gateway_db = str(Path(tmp, "gw.db"))
            executar = self.rodar("gateway", "--db", gateway_db, "executar",
                                  "--ferramenta", "ler_arquivo_local",
                                  "--args", '{"caminho": "x.md"}',
                                  "--chave", "k1", "--permissao", "leitura")
            self.assertEqual(json.loads(executar.stdout)["status"], "simulado")
            negado = self.rodar("gateway", "--db", gateway_db, "executar",
                                "--ferramenta", "enviar_whatsapp",
                                "--chave", "k2", "--permissao", "envio")
            self.assertEqual(negado.returncode, 1)

            trace_db = str(Path(tmp, "trace.db"))
            custo = self.rodar("trace", "--db", trace_db, "custo")
            self.assertIsNone(json.loads(custo.stdout)["custo_por_sucesso"])


if __name__ == "__main__":
    unittest.main()
