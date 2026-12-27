"""Para onde foi cada pasta que virou historico. Um lugar so."""
import pathlib

RAIZ = pathlib.Path(__file__).resolve().parents[1]
TRAFEGO = "packages/gestor-trafego-construido/"
MAPA = [
    ("skeleton/", "archive/skeleton/"),
    ("ops/", "archive/ops/"),
    ("agents/ecossistema/nivel-mercado/", "archive/agents_ecossistema_nivel-mercado/"),
    (TRAFEGO + "tests/frente-b-volta", "archive/gestor-trafego-voltas/frente-b-volta"),
    (TRAFEGO + "bruto/", "archive/gestor-trafego-bruto/"),
    (TRAFEGO + "docs/", "archive/gestor-trafego-listas/"),
]


def achar(rel: str) -> tuple[pathlib.Path, bool]:
    """Caminho atual do arquivo e se ele esta no historico."""
    direto = RAIZ / rel
    if direto.exists():
        return direto, False
    for antes, depois in MAPA:
        if rel.startswith(antes):
            novo = RAIZ / (depois + rel[len(antes):])
            if novo.exists():
                return novo, True
    return direto, False
