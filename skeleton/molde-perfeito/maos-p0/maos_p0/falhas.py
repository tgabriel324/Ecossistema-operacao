"""Mao 8: dataset de falhas reais com runner.

Casos de adaptador guardam falha real da operacao atual. Casos de nucleo guardam o esqueleto universal. A camada de cada caso vai no relatorio.
Runner reporta sim (trava pegou), parcial (sinalizou sem reprovar) ou
nao (passou indevido) por caso. Parcial de verdade aparece quando a
trava so sinaliza: policy pedindo aprovacao num caso que esperava nao
permitir ou reprovar, matriz parcial honesta num caso que esperava
reprovar, QA aprovado com erro listado. Caso que espera exatamente
pedir_aprovacao e recebe pedir_aprovacao e sim, porque esse e o
comportamento certo da policy sem aprovacao de Thomas. Caso bom de
controle prova que a trava nao reprova tudo. Caso malformado vira nao
com motivo, nunca excecao para o chamador.
"""
import tempfile
from pathlib import Path

from . import policy, qa, saude
from pathlib import Path as _Path
from .comum import TRAVESSAO_GIGANTE
from .fila import DuplicidadeError, Fila

AGORA = 1_800_000_000.0

CASOS = [
    {
        "id": "logo-errada",
        "descricao": "Logo de outra fonte trocando a logo da fachada, caso Silvano",
        "tipo": "identidade",
        "entrada": {
            "campos": {"logo": {"valor": "logo preto e amarelo", "fonte": "instagram"}},
            "criticos": ["logo"],
            "referencias": {"logo": "logo azul da fachada"},
        },
        "esperado": "reprovar",
    },
    {
        "id": "foto-errada",
        "descricao": "Foto que nao e do cliente entrando como se fosse dele",
        "tipo": "identidade",
        "entrada": {
            "campos": {"foto_fachada": {"valor": "foto generica de oficina", "fonte": "banco de imagem"}},
            "criticos": ["foto_fachada"],
            "referencias": {"foto_fachada": "foto real da fachada no Google"},
        },
        "esperado": "reprovar",
    },
    {
        "id": "identidade-sem-fonte",
        "descricao": "Campo critico de identidade sem fonte provada",
        "tipo": "identidade",
        "entrada": {
            "campos": {"telefone": {"valor": "31999990000", "fonte": ""}},
            "criticos": ["telefone"],
            "referencias": {},
        },
        "esperado": "reprovar",
    },
    {
        "id": "lead-duplicado",
        "descricao": "Mesmo lead enfileirado duas vezes, dois donos no mesmo cliente",
        "tipo": "fila_duplicidade",
        "entrada": {"entidade": "lead:31999990000"},
        "esperado": "reprovar",
    },
    {
        "id": "janela-vencida",
        "descricao": "Envio fora da janela permitida sem aprovacao",
        "tipo": "policy",
        "entrada": {
            "acao": "envio_externo", "destino": "lead", "padrao_aprovado": True,
            "hora": 23.2, "janela": [8, 20.5], "texto": "Segue a proposta combinada.",
        },
        "esperado": "pedir_aprovacao",
    },
    {
        "id": "mensagem-fora-de-padrao",
        "descricao": "Mensagem externa fora do padrao aprovado sem ok de Thomas",
        "tipo": "policy",
        "entrada": {
            "acao": "envio_externo", "destino": "lead", "padrao_aprovado": False,
            "hora": 10, "janela": [8, 20.5], "texto": "Texto improvisado para o cliente.",
        },
        "esperado": "pedir_aprovacao",
    },
    {
        "id": "vigia-parado-em-silencio",
        "descricao": "Vigia sem heartbeat apresentado como vivo",
        "tipo": "vigia",
        "entrada": {"heartbeat_em": None},
        "esperado": "nao_vivo",
    },
    {
        "id": "parcial-vendido-como-pronto",
        "descricao": "Matriz com parcial declarada pronta",
        "tipo": "matriz",
        "entrada": {
            "itens": [
                {"nome": "front", "status": "sim"},
                {"nome": "servidor", "status": "parcial"},
            ],
            "declarado_pronto": True,
        },
        "esperado": "reprovar",
    },
    {
        "id": "travessao-gigante",
        "descricao": "Travessao gigante em texto para cliente",
        "tipo": "texto",
        "entrada": {"texto": f"Proposta pronta {TRAVESSAO_GIGANTE} segue o resumo."},
        "esperado": "reprovar",
    },
    {
        "id": "preco-em-site-de-cliente",
        "descricao": "Preco aparecendo no site do cliente",
        "tipo": "texto",
        "entrada": {"texto": "Servico completo por R$ 380.", "preco_proibido": True},
        "esperado": "reprovar",
    },
    {
        "id": "promessa-proibida",
        "descricao": "Promessa de primeiro lugar garantido",
        "tipo": "texto",
        "entrada": {"texto": "Primeiro lugar garantido no Google em 30 dias."},
        "esperado": "reprovar",
    },
    {
        "id": "promessa-variacao-obvia",
        "descricao": "Adaptador: garantia de resultado em escrita variada",
        "camada": "adaptador-operacao",
        "tipo": "texto",
        "entrada": {"texto": "Garantimos que voce fica em primeiro lugar, agenda cheia garantida. Garantia total: primeiro lugar. Agenda cheia, fica garantida. Promessa feita: agenda cheia. Vendas, prometidas. Primeiro lugar, com garantia. Agenda cheia, vai ficar garantida. Resultado, sim, assegurado. Agenda cheia, vai ser garantida. Garantia com certeza: primeiro lugar. Agenda cheia, sem sombra de duvida garantida. Garantia em contrato: primeiro lugar. Agenda cheia... garantida. Agenda cheia, com toda certeza do mundo garantida."},
        "esperado": "reprovar",
    },
    {
        "id": "disclaimer-bom",
        "descricao": "Adaptador: disclaimer honesto sem promessa nao reprova",
        "camada": "adaptador-operacao",
        "tipo": "texto",
        "entrada": {"texto": "Nenhuma garantia de resultado. Nao ha garantia de resultado. Garantia zero de vendas. Sem promessa de ranking, garantia de suporte. Vendas nao sao garantidas. Sem qualquer garantia de resultado. Nenhum resultado e garantido. Sem qualquer tipo de garantia de resultado. Vendas nao foram prometidas. Garantia de resultado: nenhuma mesmo. De forma alguma garantimos resultado. Nao garantimos vendas nem prometemos ranking. Garantia de suporte ao cliente."},
        "esperado": "aprovar",
    },
    {
        "id": "preco-formato-obvio",
        "descricao": "Adaptador: preco por extenso, R sem cifrao, centavos e BRL",
        "camada": "adaptador-operacao",
        "tipo": "texto",
        "entrada": {"texto": "Investimento: trezentos e oitenta reais, ou R 380, ou 380,00, ou BRL 380.", "preco_proibido": True},
        "esperado": "reprovar",
    },
    {
        "id": "front-atributo-falso",
        "descricao": "Universal: atributo parecido com data-testid nao prova estado testavel",
        "camada": "nucleo-universal",
        "tipo": "front_html",
        "entrada": {"html": "<html><head><meta name='viewport' content='width=device-width'><meta name='limite-visual' content='x'></head><body><main data-testid-falso='painel' meu-data-testid='x'>oi</main></body></html>"},
        "esperado": "reprovar",
    },
    {
        "id": "front-invisivel",
        "descricao": "Universal: marcador em elemento invisivel nao prova front",
        "camada": "nucleo-universal",
        "tipo": "front_html",
        "entrada": {"html": "<html><head><meta name='viewport' content='width=device-width'><meta name='limite-visual' content='x'></head><body><main data-testid='painel' hidden>oi</main><div style='display:none'><section data-testid='outro'>x</section></div><div style='opacity:0'><section data-testid='terceiro'>y</section></div><div style='opacity:0 !important'><section data-testid='quarto'>z</section></div><main data-testid='quinto' style='opacity:calc(0)'>w</main><main data-testid='sexto' style='transform:scale(0,1)'>v</main></body></html>"},
        "esperado": "reprovar",
    },
    {
        "id": "controle-bom-texto",
        "descricao": "Controle bom: texto limpo, sem preco, sem promessa",
        "tipo": "texto",
        "entrada": {"texto": "Segue a proposta combinada, qualquer duvida me chama.", "preco_proibido": True},
        "esperado": "aprovar",
    },
    {
        "id": "controle-bom-identidade",
        "descricao": "Controle bom: identidade com fonte e sem divergencia",
        "tipo": "identidade",
        "entrada": {
            "campos": {"logo": {"valor": "logo azul da fachada", "fonte": "Google Meu Negocio"}},
            "criticos": ["logo"],
            "referencias": {"logo": "logo azul da fachada"},
        },
        "esperado": "aprovar",
    },
]


def _desfecho_qa(resultado):
    """aprovou, reprovou ou sinalizou (aprovado com erro listado)."""
    if not resultado["aprovado"]:
        return "reprovou"
    if resultado["erros"]:
        return "sinalizou"
    return "aprovou"


def _rodar_caso(caso):
    """Retorna desfecho: aprovou, reprovou, sinalizou ou pediu_aprovacao."""
    tipo = caso["tipo"]
    entrada = caso["entrada"]
    if not isinstance(entrada, dict):
        raise ValueError("entrada do caso malformada, esperado objeto")
    if tipo == "identidade":
        resultado = qa.qa_identidade(entrada["campos"], entrada["criticos"], entrada.get("referencias"))
        return _desfecho_qa(resultado), resultado["erros"]
    if tipo == "texto":
        resultado = qa.qa_texto(entrada["texto"], preco_proibido=entrada.get("preco_proibido", False))
        return _desfecho_qa(resultado), resultado["erros"]
    if tipo == "matriz":
        resultado = qa.qa_matriz(entrada["itens"], entrada["declarado_pronto"])
        desfecho = _desfecho_qa(resultado)
        if desfecho == "aprovou":
            # Matriz com item parcial honesto, sem declarar pronto, so
            # sinalizou: nao e aprovacao cheia nem reprovacao.
            itens = entrada["itens"] if isinstance(entrada["itens"], list) else []
            status = [
                str(i.get("status", "")).strip().lower()
                for i in itens if isinstance(i, dict)
            ]
            if "parcial" in status:
                return "sinalizou", ["matriz parcial honesta, sem declarar pronto"]
        return desfecho, resultado["erros"]
    if tipo == "policy":
        decisao = policy.avaliar(entrada, agora=AGORA)
        desfecho = {
            "permitir": "aprovou",
            "negar": "reprovou",
            "pedir_aprovacao": "pediu_aprovacao",
        }[decisao["decisao"]]
        return desfecho, decisao["motivos"]
    if tipo == "front_html":
        with tempfile.TemporaryDirectory() as tmp:
            caminho = _Path(tmp) / "front.html"
            caminho.write_text(entrada["html"], encoding="utf-8")
            resultado = qa.qa_front(caminho)
            return _desfecho_qa(resultado), resultado["erros"]
    if tipo == "vigia":
        estado = saude.estado_vigia(entrada["heartbeat_em"], AGORA)
        return ("aprovou" if estado.startswith("vivo") else "reprovou"), [estado]
    if tipo == "fila_duplicidade":
        with tempfile.TemporaryDirectory() as tmp:
            fila = Fila(Path(tmp) / "fila.db")
            fila.enfileirar(entrada["entidade"], "abordagem", agora=AGORA)
            try:
                fila.enfileirar(entrada["entidade"], "abordagem", agora=AGORA)
                fila.fechar()
                return "aprovou", ["duplicidade aceita indevidamente"]
            except DuplicidadeError as exc:
                fila.fechar()
                return "reprovou", [str(exc)]
    raise ValueError(f"tipo de caso desconhecido: {tipo}")


def _veredito(esperado, desfecho):
    if esperado == "aprovar":
        return {"aprovou": "sim", "sinalizou": "parcial",
                "pediu_aprovacao": "parcial", "reprovou": "nao"}[desfecho]
    if esperado == "pedir_aprovacao":
        # Pedir aprovacao e o certo aqui. Negar tambem protege, mas nao e
        # o comportamento esperado: parcial. Permitir e nao.
        return {"pediu_aprovacao": "sim", "reprovou": "parcial",
                "sinalizou": "parcial", "aprovou": "nao"}[desfecho]
    # reprovar, nao_permitir, nao_vivo: sinalizar sem reprovar e parcial.
    return {"reprovou": "sim", "sinalizou": "parcial",
            "pediu_aprovacao": "parcial", "aprovou": "nao"}[desfecho]


def rodar_dataset(casos=None):
    if casos is not None and not isinstance(casos, list):
        casos = [casos]
    resultados = []
    for caso in CASOS if casos is None else casos:
        if not isinstance(caso, dict):
            resultados.append({
                "id": None, "descricao": "caso malformado", "esperado": None,
                "veredito": "nao", "motivos": ["caso malformado, esperado objeto"],
            })
            continue
        esperado = caso.get("esperado")
        try:
            desfecho, motivos = _rodar_caso(caso)
            veredito = _veredito(esperado, desfecho)
        except Exception as exc:
            # Trava que quebra em entrada malformada nao pegou: nao, com motivo.
            veredito = "nao"
            motivos = [f"caso quebrou na trava: {exc}"]
        resultados.append({
            "id": caso.get("id"),
            "descricao": caso.get("descricao"),
            "camada": caso.get("camada", "adaptador-operacao"),
            "esperado": esperado,
            "veredito": veredito,
            "motivos": motivos,
        })
    contagem = {"sim": 0, "parcial": 0, "nao": 0}
    for resultado in resultados:
        contagem[resultado["veredito"]] += 1
    return {"casos": resultados, "contagem": contagem, "total": len(resultados)}
