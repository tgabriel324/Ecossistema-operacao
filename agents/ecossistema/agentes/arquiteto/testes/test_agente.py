import json
import sys
import tempfile
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CASA.parent.parent / "nucleo"))
sys.path.insert(0, str(CASA / "app"))
sys.path.insert(0, str(CASA / "scripts"))
from nucleo import Nucleo  # noqa: E402
import agente  # noqa: E402
import autocriacao  # noqa: E402
import vigia  # noqa: E402

AGENTE = json.loads((CASA / "agent.json").read_text(encoding="utf-8"))


def test_evento_conhecido_decide_e_grava():
    with tempfile.TemporaryDirectory() as tmp:
        nucleo = Nucleo(Path(tmp) / "nucleo.db")
        tipo = AGENTE["consome"][0]
        evento = {"id": "teste-1", "tipo": tipo, "cliente_id": "exemplo",
                  "payload": {}}
        resultado = agente.processar(evento, nucleo)
        assert resultado["decisao"]
        assert agente.status()["decisoes"] >= 1


def test_evento_desconhecido_falha_fechada():
    with tempfile.TemporaryDirectory() as tmp:
        nucleo = Nucleo(Path(tmp) / "nucleo.db")
        evento = {"id": "teste-2", "tipo": "desconhecido.total",
                  "cliente_id": "exemplo", "payload": {}}
        resultado = agente.processar(evento, nucleo)
        assert resultado["decisao"] == "sem_regra_bloquear_e_acordar_dono"
        assert resultado["wake"] is True


def test_autocriacao_exige_auditor_diferente():
    ruim = autocriacao.promover("erro x", "arquivo_vazando",
                                 "arquivo_vazando na tela", "tela limpa",
                                 "construtor", "construtor")
    assert ruim["promovido"] is False


def test_vigia_silencioso_sem_novidade():
    resultado = vigia.vigiar()
    assert "wake" in resultado
