"""Gravar e reler dinheiro nao muda nada, e registro adulterado nao entra."""

import json
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from nyroh_core import dinheiro as d  # noqa: E402

DIA = date(2026, 12, 27)
LINHA = d.LinhaPlacar("cli-1", 100_000, 80_000, 2, "resposta lenta",
                      "responder em 5 min", "Raphael", DIA)
DIVERGENCIA = d.Divergencia("pix-1", "valor", "100000", "90000")
EXEMPLOS = [
    LINHA,
    d.LinhaPlacar("cli-2", 0, 0, 0, "nenhum", "nenhuma", "Luiz", None),
    d.HealthResultado(72, "atencao", "uso", "reativar uso", "caindo", -8),
    d.HealthResultado(90, "saudavel", "uso", "manter", "sem historico", None),
    d.LancamentoExtrato("pix-1", 100_000, d.MetodoPagamento.PIX, DIA),
    DIVERGENCIA,
    d.ResultadoReconciliacao(("pix-2",), (DIVERGENCIA,), ("pix-3",), ()),
]


class IdaEVolta(unittest.TestCase):
    def test_passa_por_json_e_volta_igual(self):
        for objeto in EXEMPLOS:
            with self.subTest(type(objeto).__name__):
                gravado = json.loads(json.dumps(objeto.to_dict()))
                self.assertEqual(type(objeto).from_dict(gravado), objeto)

    def test_campo_faltando_ou_sobrando_recusa(self):
        for objeto in EXEMPLOS:
            with self.subTest(type(objeto).__name__):
                dados = objeto.to_dict()
                faltando = dict(list(dados.items())[1:])
                for ruim in (faltando, {**dados, "extra": 1}, None, []):
                    with self.assertRaises((ValueError, TypeError)):
                        type(objeto).from_dict(ruim)

    def test_dinheiro_e_so_inteiro_de_centavos(self):
        for objeto, campo in ((LINHA, "realizado_centavos"), (EXEMPLOS[4], "valor_centavos"), (EXEMPLOS[2], "delta")):
            for ruim in (1000.5, "1000", True):
                with self.subTest(campo=campo, ruim=ruim):
                    with self.assertRaises((ValueError, TypeError)):
                        type(objeto).from_dict({**objeto.to_dict(), campo: ruim})

    def test_reconciliacao_so_fecha_sem_pendencia(self):
        self.assertFalse(EXEMPLOS[-1].fechou)
        self.assertTrue(d.ResultadoReconciliacao(("pix-1",), (), (), ()).fechou)

    def test_divergencia_do_placar_exige_valores_diferentes(self):
        div = d.DivergenciaPlacar("cli-1", "2026-12", 100_000, 90_000)
        res = d.ResultadoReconciliacaoPlacar((div,), (), 90_000, 100_000)
        self.assertEqual(res.to_dict()["divergencias"][0]["encontrado_centavos"], 90_000)
        self.assertFalse(res.to_dict()["fechou"])
        self.assertTrue(d.ResultadoReconciliacaoPlacar((), (), 1, 1).fechou)
        with self.assertRaises(ValueError):
            d.DivergenciaPlacar("cli-1", "2026-12", 1, 1)

    def test_evento_do_placar_incoerente_recusa(self):
        reg = d.RegistroPlacar("cli-1", "pelicula", "meta_ads", d.Periodo.mes(2026, 12),
                               100_000, 0, "resposta lenta", "responder", "Raphael", DIA)
        chave = reg.chave_natural
        for args in ((0, "adicionado", chave, None, reg, None, None),
                     (1, "inventado", chave, None, reg, None, None),
                     (1, "adicionado", chave, reg, reg, None, None),
                     (1, "atualizado", chave, None, reg, "Ana", "correcao"),
                     (1, "adicionado", ("x", "y", "z", "w"), None, reg, None, None)):
            with self.subTest(args[:2]):
                with self.assertRaises(ValueError):
                    d.EventoPlacar(*args, DIA)


if __name__ == "__main__":
    unittest.main()
