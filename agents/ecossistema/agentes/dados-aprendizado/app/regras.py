"""Regra de dominio de Dados e aprendizado.

Correlaciona nicho, oferta e objecao so com numero que veio no
payload, sempre acompanhado do tamanho da amostra. Amostra minima
de 30 observacoes por celula para qualquer taxa virar sinal ou
aprendizado promovido. Abaixo disso e registro e sinal fraco,
nunca conclusao. Taxa promovida sai com intervalo de Wilson de
95 por cento para nao vender certeza que o dado nao tem.
Prova sem fonte nao promove. Numero impossivel, como fechamento
maior que a amostra, falha fechada.
Evento desconhecido ou payload malformado falha fechada.
"""
import math
from collections import Counter, defaultdict

DESTINOS = {
    'agente.solicitado': 'arquiteto', 'erro.repetido': 'arquiteto',
    'entrega.para_auditar': 'auditor-guardiao',
    'cliente.onboarding_concluido': 'producao-premium',
    'criativo.aprovado': 'gestor-trafego',
    'lead.qualificado': 'gestor-cliente',
    'cliente.respondeu': 'gestor-cliente',
    'cliente.fechou': 'financeiro-cobranca',
    'objecao.repetida': 'funil-oferta', 'mercado.sinal': 'funil-oferta',
    'site.publicado': 'reputacao', 'avaliacao.nova': 'reputacao',
    'pagamento.venceu': 'financeiro-cobranca',
    'pagamento.confirmado': 'suporte-sucesso',
    'cliente.insatisfeito': 'suporte-sucesso',
    'lead.quente': 'dados-aprendizado',
    'risco.cancelamento': 'dados-aprendizado',
    'prova.nova': 'dados-aprendizado',
    'agente.criado': 'operacao-fila', 'entrega.reprovada': 'operacao-fila',
    'gasto.sem_conversao': 'operacao-fila',
    'entrega.aprovada': 'operacao-fila',
    'script.promovido': 'arquiteto',
    'tarefa.atribuida': 'operacao-fila', 'fogo.alerta': 'operacao-fila',
    'aprendizado.promovido': 'funil-oferta',
}

ACOES_QUE_EXIGEM_APROVACAO = {"gastar", "enviar_externo", "apagar",
                              "fechar_negocio"}
AMOSTRA_MINIMA = 30
DIFERENCA_MINIMA_SINAL = 0.10


def _texto(valor):
    return valor.strip() if isinstance(valor, str) else ""


def _inteiro(valor):
    if isinstance(valor, bool) or not isinstance(valor, int):
        return None
    return valor


def _bloqueio(motivo, acao=""):
    resultado = {"decisao": "bloquear_e_acordar_dono", "emite": [],
                 "wake": True, "motivo": motivo}
    if acao:
        resultado["acao"] = acao
    return resultado


def intervalo_wilson(sucessos, total):
    """Intervalo de 95 por cento da taxa, sem fingir precisao."""
    if total <= 0:
        return None
    z = 1.96
    p = sucessos / total
    denominador = 1 + z * z / total
    centro = (p + z * z / (2 * total)) / denominador
    margem = z * math.sqrt(p * (1 - p) / total
                           + z * z / (4 * total * total)) / denominador
    return [round(max(0.0, centro - margem), 4),
            round(min(1.0, centro + margem), 4)]


def correlacionar_celulas(celulas):
    """Celulas agregadas nicho, oferta, objecao, total, eventos.

    Retorna None se malformado. Taxa so existe com amostra minima,
    celula pequena entra na lista marcada insuficiente, sem taxa.
    """
    if not isinstance(celulas, list) or not celulas:
        return None
    resultado, total_geral, eventos_geral = [], 0, 0
    for celula in celulas:
        if not isinstance(celula, dict):
            return None
        total = _inteiro(celula.get("total"))
        eventos = _inteiro(celula.get("eventos"))
        if total is None or eventos is None or total <= 0 \
                or eventos < 0 or eventos > total:
            return None
        chave = {"nicho": _texto(celula.get("nicho")) or "nao_informado",
                 "oferta": _texto(celula.get("oferta")) or "nao_informada",
                 "objecao": _texto(celula.get("objecao"))
                 or "nao_informada"}
        total_geral += total
        eventos_geral += eventos
        suficiente = total >= AMOSTRA_MINIMA
        resultado.append(dict(
            chave, amostra=total, eventos=eventos,
            amostra_suficiente=suficiente,
            taxa=round(eventos / total, 4) if suficiente else None,
            intervalo_95=intervalo_wilson(eventos, total)
            if suficiente else None,
            faltam_para_minimo=max(0, AMOSTRA_MINIMA - total)))
    taxa_base = round(eventos_geral / total_geral, 4) \
        if total_geral >= AMOSTRA_MINIMA else None
    for celula in resultado:
        celula["diferenca_vs_base"] = (
            round(celula["taxa"] - taxa_base, 4)
            if celula["taxa"] is not None and taxa_base is not None
            else None)
    resultado.sort(key=lambda c: (c["taxa"] is None, -(c["taxa"] or 0)))
    return {"celulas": resultado, "amostra_total": total_geral,
            "eventos_total": eventos_geral, "taxa_base": taxa_base,
            "amostra_minima_por_celula": AMOSTRA_MINIMA}


def _celulas_de_registros(registros, campo_evento):
    grupos = defaultdict(lambda: {"total": 0, "eventos": 0})
    for registro in registros:
        if not isinstance(registro, dict) \
                or not isinstance(registro.get(campo_evento), bool):
            return None
        chave = (_texto(registro.get("nicho")),
                 _texto(registro.get("oferta")),
                 _texto(registro.get("objecao"))
                 or _texto(registro.get("motivo")))
        grupos[chave]["total"] += 1
        grupos[chave]["eventos"] += 1 if registro[campo_evento] else 0
    return [{"nicho": n, "oferta": o, "objecao": ob,
             "total": dados["total"], "eventos": dados["eventos"]}
            for (n, o, ob), dados in grupos.items()]


def _lead_quente(payload):
    faltas = [campo for campo in ("nicho", "oferta", "origem")
              if not _texto(payload.get(campo))]
    if faltas:
        return {"decisao": "registrar_lead_incompleto_sem_correlacionar",
                "emite": [], "wake": False, "faltas": faltas,
                "motivo": "sem nicho, oferta e origem nao ha "
                          "correlacao, so registro honesto"}
    return {"decisao": "registrar_origem_e_qualidade_do_lead",
            "emite": [], "wake": False,
            "chave_correlacao": {
                "nicho": _texto(payload.get("nicho")),
                "cidade": _texto(payload.get("cidade"))
                or "nao_informada",
                "oferta": _texto(payload.get("oferta")),
                "origem": _texto(payload.get("origem")),
                "objecao": _texto(payload.get("objecao"))
                or "nao_informada"},
            "qualidade": _texto(payload.get("qualidade"))
            or "nao_informada",
            "motivo": "um lead registra, nao conclui padrao"}


def _prova_nova(payload):
    prova = payload.get("prova", payload)
    if not isinstance(prova, dict):
        return _bloqueio("prova malformada, nao e objeto")
    if not _texto(prova.get("fonte")):
        return {"decisao": "reprovar_prova_sem_fonte", "emite": [],
                "wake": True,
                "motivo": "aprendizado sem fonte e opiniao com numero"}
    amostra = _inteiro(prova.get("amostra"))
    fechamentos = _inteiro(prova.get("fechamentos"))
    if amostra is None or fechamentos is None or amostra <= 0 \
            or fechamentos < 0 or fechamentos > amostra:
        return _bloqueio("amostra ou fechamentos impossiveis, numero "
                         "nao fecha e nada e inventado")
    if amostra < AMOSTRA_MINIMA:
        return {"decisao": "guardar_como_sinal_fraco_sem_promover",
                "emite": [], "wake": False, "amostra": amostra,
                "fechamentos": fechamentos,
                "faltam_para_minimo": AMOSTRA_MINIMA - amostra,
                "motivo": "amostra abaixo do minimo nao vira "
                          "aprendizado promovido"}
    return {"decisao": "promover_prova_para_biblioteca",
            "emite": ["aprendizado.promovido"], "wake": False,
            "nicho": _texto(prova.get("nicho")) or "nao_informado",
            "oferta": _texto(prova.get("oferta")) or "nao_informada",
            "amostra": amostra, "fechamentos": fechamentos,
            "taxa_fechamento": round(fechamentos / amostra, 4),
            "intervalo_95": intervalo_wilson(fechamentos, amostra),
            "fonte": _texto(prova.get("fonte")),
            "motivo": "prova com fonte e amostra minima, taxa sempre "
                      "com n e intervalo"}


def _risco_cancelamento(payload):
    celulas = payload.get("celulas")
    if celulas is None and isinstance(payload.get("registros"), list):
        celulas = _celulas_de_registros(payload["registros"], "cancelou")
        if celulas is None:
            return _bloqueio("registros malformados, cancelou precisa "
                             "ser verdadeiro ou falso")
    if celulas is None:
        motivo = _texto(payload.get("motivo")) \
            or _texto(payload.get("objecao"))
        return {"decisao": "registrar_motivo_de_risco_sem_correlacionar",
                "emite": [], "wake": False, "amostra": 1 if motivo else 0,
                "motivo_risco": motivo or "nao_informado",
                "motivo": "um caso registra, nao correlaciona"}
    analise = correlacionar_celulas(celulas)
    if analise is None:
        return _bloqueio("celulas malformadas ou numero impossivel")
    topo = analise["celulas"][0] if analise["celulas"] else None
    sinal = bool(topo and topo["diferenca_vs_base"] is not None
                 and topo["diferenca_vs_base"] >= DIFERENCA_MINIMA_SINAL)
    if sinal:
        return {"decisao": "correlacionar_motivo_de_risco",
                "emite": ["mercado.sinal"], "wake": False,
                "analise": analise, "celula_critica": topo,
                "motivo": "celula com amostra minima e taxa pelo "
                          "menos 10 pontos acima da base"}
    return {"decisao": "registrar_risco_sem_sinal_confiavel_ainda",
            "emite": [], "wake": False, "analise": analise,
            "motivo": "nenhuma celula com amostra minima se separou "
                      "da base, sinal nao inventado"}


def decidir(evento):
    if not isinstance(evento, dict):
        return _bloqueio("evento malformado, nao e objeto")
    payload = evento.get("payload") or {}
    if not isinstance(payload, dict):
        return _bloqueio("payload malformado, nao e objeto")
    acao = _texto(payload.get("acao_solicitada"))
    if acao in ACOES_QUE_EXIGEM_APROVACAO:
        return _bloqueio(f"acao {acao} exige sim especifico do Thomas "
                         "registrado no nucleo", acao=acao)
    tipo = evento.get("tipo", "")
    if tipo == "lead.quente":
        return _lead_quente(payload)
    if tipo == "prova.nova":
        return _prova_nova(payload)
    if tipo == "risco.cancelamento":
        return _risco_cancelamento(payload)
    return {"decisao": "sem_regra_bloquear_e_acordar_dono", "emite": [],
            "wake": True, "motivo": "evento fora da regra de dominio"}

# DESTINOS_EXTRA_ECOSSISTEMA, coordenador unifica destinos
DESTINOS.update({'reputacao.alerta': 'suporte-sucesso', 'inadimplencia.alerta': 'operacao-fila', 'renovacao.pronta': 'gestor-cliente', 'tarefa.atribuida': 'operacao-fila', 'entrega.aprovada': 'reputacao', 'fogo.alerta': 'operacao-fila', 'script.promovido': 'operacao-fila', 'agente.criado': 'operacao-fila', 'aprendizado.promovido': 'funil-oferta', 'oferta.atualizada': 'gestor-cliente', 'acesso.pendente': 'operacao-fila', 'lead.quente': 'dados-aprendizado', 'risco.cancelamento': 'dados-aprendizado', 'prova.nova': 'dados-aprendizado', 'mercado.sinal': 'funil-oferta', 'criativo.aprovado': 'gestor-trafego', 'pagamento.confirmado': 'suporte-sucesso', 'entrega.reprovada': 'operacao-fila', 'gasto.sem_conversao': 'operacao-fila', 'objecao.repetida': 'funil-oferta'})
