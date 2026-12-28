"""Regra de dominio de Reputacao.

Conta executavel de nota e governo anti fraude:
- quantas avaliacoes reais de 5 estrelas faltam para a nota alvo,
  pela formula da media, sem inventar numero;
- pedido de avaliacao igual para todo cliente atendido. Review
  gating, segurar nota menor que 4 fora do Google, incentivo por
  nota e avaliacao comprada ou falsa sao bloqueados na hora;
- avaliacao nova: 4 e 5 estrelas viram prova, 1 a 3 acordam o dono
  e pedem resposta com cuidado, sem esconder e sem trocar beneficio
  por apagar avaliacao;
- nenhuma promessa de primeiro lugar, nota minima ou citacao em IA.

Evento desconhecido e dado invalido falham fechados.
"""
import math

REGRAS = {'avaliacao.nova': {'decisao': 'responder_avaliacao_com_cuidado', 'emite': [], 'wake': True}, 'site.publicado': {'decisao': 'arrumar_google_e_pedir_avaliacao_real', 'emite': [], 'wake': False}, 'venda.registrada': {'decisao': 'preparar_pedido_de_avaliacao_apos_entrega', 'emite': [], 'wake': False}}
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "nucleo"))
from rotas import DESTINOS  # noqa: E402,F401  rota unica do ecossistema

NOTA_ALVO_PADRAO = 4.8
PRATICAS_PROIBIDAS = {
    "review_gating": "segurar avaliacao baixa fora do Google e proibido",
    "filtrar_insatisfeitos": "pedido de avaliacao filtrado por "
                             "satisfacao e review gating",
    "segurar_nota_menor_que_4": "blindar nota menor que 4 e proibido",
    "incentivo_por_nota": "beneficio em troca de nota alta e proibido",
    "avaliacao_comprada": "avaliacao comprada e falsa",
    "avaliacao_falsa": "avaliacao falsa e proibida",
    "trocar_beneficio_por_apagar": "trocar beneficio por apagar "
                                   "avaliacao e proibido",
}


def _numero(valor):
    return isinstance(valor, (int, float)) and not isinstance(valor, bool)


def quantas_cinco_estrelas(nota_atual, total_avaliacoes, nota_alvo):
    """Menor x tal que (nota*total + 5x) / (total + x) >= nota_alvo.

    Retorna 0 se ja esta na alvo, None se a alvo e impossivel so com
    avaliacao 5, por exemplo alvo 5,0 com nota atual menor que 5.
    """
    if nota_atual >= nota_alvo:
        return 0
    if nota_alvo >= 5:
        return None
    faltam = (nota_alvo * total_avaliacoes
              - nota_atual * total_avaliacoes) / (5 - nota_alvo)
    return max(0, math.ceil(faltam - 1e-9))


def _pratica_proibida(payload):
    for chave, motivo in PRATICAS_PROIBIDAS.items():
        if payload.get(chave) is True:
            return chave, motivo
    return None, None


def _bloqueio_pratica(chave, motivo):
    return {"decisao": "bloquear_pratica_proibida_de_reputacao",
            "emite": ["reputacao.alerta"], "wake": True,
            "pratica": chave, "motivo": motivo}


def _invalido(motivo):
    return {"decisao": "dado_invalido_bloquear_e_acordar_dono",
            "emite": [], "wake": True, "motivo": motivo}


def _site_publicado(payload):
    nota = payload.get("nota_atual")
    total = payload.get("total_avaliacoes")
    alvo = payload.get("nota_alvo", NOTA_ALVO_PADRAO)
    if nota is None and total is None:
        resultado = dict(REGRAS["site.publicado"])
        resultado["plano"] = {
            "pedido": "avaliacao real pedida igual a todo cliente "
                      "atendido, sem filtro de satisfacao",
            "sem_nota_no_payload": "conta de nota espera nota_atual e "
                                   "total_avaliacoes reais do Google"}
        return resultado
    if not _numero(nota) or not 0 <= nota <= 5:
        return _invalido("nota_atual fora de 0 a 5")
    if not _numero(total) or total < 0 or int(total) != total:
        return _invalido("total_avaliacoes invalido")
    if not _numero(alvo) or not 0 < alvo <= 5:
        return _invalido("nota_alvo fora de 0 a 5")
    faltam = quantas_cinco_estrelas(float(nota), int(total), float(alvo))
    plano = {"nota_atual": float(nota), "total_avaliacoes": int(total),
             "nota_alvo": float(alvo),
             "faltam_avaliacoes_5_estrelas": faltam,
             "pedido": "avaliacao real pedida igual a todo cliente "
                       "atendido, sem filtro de satisfacao",
             "promessa": "nenhuma, nota e posicao nao se garantem"}
    if faltam is None:
        return {"decisao": "nota_alvo_impossivel_redefinir_com_o_dono",
                "emite": ["reputacao.alerta"], "wake": True,
                "plano": plano,
                "motivo": "alvo so alcancavel sem nenhuma nota menor "
                          "que 5 na historia, redefinir alvo honesto"}
    if faltam == 0:
        return {"decisao": "nota_na_alvo_manter_volume_real",
                "emite": ["prova.nova"], "wake": False, "plano": plano}
    return {"decisao": "arrumar_google_e_pedir_avaliacao_real",
            "emite": [], "wake": False, "plano": plano,
            "motivo": "prova nova so emite quando avaliacao real "
                      "chegar, nao no plano"}


def _avaliacao_nova(payload):
    estrelas = payload.get("estrelas")
    if estrelas is None:
        resultado = dict(REGRAS["avaliacao.nova"])
        resultado["motivo"] = ("avaliacao sem estrelas no payload, "
                               "responder com cuidado e conferir")
        return resultado
    if not _numero(estrelas) or int(estrelas) != estrelas \
            or not 1 <= estrelas <= 5:
        return _invalido("estrelas fora de 1 a 5")
    estrelas = int(estrelas)
    if estrelas >= 4:
        return {"decisao": "agradecer_e_registrar_prova_real",
                "emite": ["prova.nova"], "wake": False,
                "estrelas": estrelas}
    return {"decisao": "responder_avaliacao_baixa_com_cuidado",
            "emite": ["reputacao.alerta"], "wake": True,
            "estrelas": estrelas,
            "regra_resposta": "assumir, resolver fora do Google, nunca "
                              "esconder, nunca trocar beneficio por "
                              "apagar"}


def _venda_registrada(payload):
    if payload.get("opt_out") is True:
        return {"decisao": "nao_pedir_avaliacao_a_quem_pediu_para_parar",
                "emite": [], "wake": False,
                "motivo": "a pessoa pediu para nao receber mensagem"}
    resultado = dict(REGRAS["venda.registrada"])
    resultado["plano"] = {
        "quando": "so depois do servico entregue",
        "pedido": "mesmo texto para todo cliente atendido, sem filtro "
                  "de satisfacao e sem beneficio em troca"}
    resultado["motivo"] = "venda fechada, pedir avaliacao sincera " \
                          "depois da entrega"
    return resultado


def decidir(evento):
    tipo = evento.get("tipo", "")
    if tipo not in REGRAS:
        return {"decisao": "sem_regra_bloquear_e_acordar_dono",
                "emite": [], "wake": True,
                "motivo": "evento fora da regra de dominio"}
    payload = evento.get("payload") or {}
    if not isinstance(payload, dict):
        return _invalido("payload nao e objeto")
    chave, motivo = _pratica_proibida(payload)
    if chave:
        return _bloqueio_pratica(chave, motivo)
    if tipo == "site.publicado":
        return _site_publicado(payload)
    if tipo == "venda.registrada":
        return _venda_registrada(payload)
    return _avaliacao_nova(payload)
