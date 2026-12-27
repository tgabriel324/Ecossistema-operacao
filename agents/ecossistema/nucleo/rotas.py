"""Rota unica dos eventos do ecossistema.

Quem recebe cada evento sai do campo "consome" do agent.json de cada
casa. Nao existe outra tabela: para uma casa passar a ouvir um evento,
basta declarar la. Um evento pode acordar varias casas.

Evento que nenhuma casa consome vai para o painel, onde uma pessoa ve.
Nada some em silencio.
"""
import json
from pathlib import Path

CASAS = Path(__file__).resolve().parent.parent / "agentes"
PAINEL = "painel-thomas"


def ler_rotas(casas=CASAS):
    rotas = {}
    for arquivo in sorted(Path(casas).glob("*/agent.json")):
        agente = json.loads(arquivo.read_text(encoding="utf-8"))
        for tipo in agente.get("consome", []):
            rotas.setdefault(tipo, []).append(agente["id"])
    return rotas


ROTAS = ler_rotas()


def destinos(tipo):
    return list(ROTAS.get(tipo) or [PAINEL])


class _Destinos(dict):
    """Leitura antiga, um destino por tipo. Quem publica usa destinos()."""

    def __missing__(self, tipo):
        return destinos(tipo)[0]

    def get(self, tipo, padrao=None):
        return destinos(tipo)[0]


DESTINOS = _Destinos({tipo: casas[0] for tipo, casas in ROTAS.items()})
