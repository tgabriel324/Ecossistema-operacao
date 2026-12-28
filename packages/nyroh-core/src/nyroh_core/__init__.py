"""Núcleo executável Nyroh, sem agente na base.

Módulos e classes principais acessíveis pelo pacote, com import
preguiçoso: importar ``nyroh_core`` não carrega camada nenhuma, e
``nyroh_core.fonte_padrao`` é o mesmo registro único que os módulos
leem, sem cópia nova por acesso.
"""

from importlib import import_module as _import_module

__all__ = [
    "fonte_supervisor", "entrega", "dinheiro", "nucleo", "integracao",
    "FonteUnica", "FonteRegistry", "Cerebros", "Supervisor",
    "fonte_padrao", "reiniciar_fonte_padrao",
    "EstadoEcossistema", "ContextoAcesso",
]
__version__ = "0.1.0"

_MODULOS = {"fonte_supervisor", "entrega", "dinheiro", "nucleo",
            "integracao"}
_ATRIBUTOS = {
    "FonteUnica": "fonte_supervisor",
    "FonteRegistry": "fonte_supervisor",
    "Cerebros": "fonte_supervisor",
    "Supervisor": "fonte_supervisor",
    "fonte_padrao": "fonte_supervisor",
    "reiniciar_fonte_padrao": "fonte_supervisor",
    "EstadoEcossistema": "integracao",
    "ContextoAcesso": "integracao",
}


def __getattr__(nome: str):
    if nome in _MODULOS:
        return _import_module(f".{nome}", __name__)
    if nome in _ATRIBUTOS:
        modulo = _import_module(f".{_ATRIBUTOS[nome]}", __name__)
        return getattr(modulo, nome)
    raise AttributeError(f"modulo nyroh_core sem atributo {nome!r}")


def __dir__() -> list[str]:
    return sorted(__all__)
