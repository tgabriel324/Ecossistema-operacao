"""Regra de dominio de Operacao e fila.

Calcula SLA, dono, gargalo e fogo a partir dos itens da fila.
Item vencido com cliente esperando, vencido sem dono ou prioridade
fogo vencida e fogo e acorda. Gargalo e o dono que concentra a fila
aberta ou os vencidos. Um item travado nao trava a operacao, ele
ganha dono, substituto e prazo nomeados.
Gasto sem conversao nao pausa nada sozinho, acorda o gestor e pede
aprovacao, dinheiro e decisao do Thomas.
Sem relogio inventado: o instante de referencia vem no payload,
campo agora, em segundos. Sem ele, SLA nao e calculado e isso e dito.
Evento desconhecido ou payload malformado falha fechada.
"""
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
SLA_PADRAO_HORAS = {"fogo": 1, "alta": 4, "normal": 24, "baixa": 72}
HORA = 3600


def _texto(valor):
    return valor.strip() if isinstance(valor, str) else ""


def _numero(valor):
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        return None
    return float(valor)


def _bloqueio(motivo, acao=""):
    resultado = {"decisao": "bloquear_e_acordar_dono", "emite": [],
                 "wake": True, "motivo": motivo}
    if acao:
        resultado["acao"] = acao
    return resultado


def _prazo(item):
    prazo = _numero(item.get("prazo_em"))
    if prazo is not None:
        return prazo
    criado = _numero(item.get("criado_em"))
    sla = _numero(item.get("sla_horas"))
    if sla is None:
        sla = SLA_PADRAO_HORAS.get(_texto(item.get("prioridade")), 24)
    if criado is None or sla <= 0:
        return None
    return criado + sla * HORA


def analisar_fila(itens, agora):
    """Retorna analise ou None se a fila vier malformada."""
    if not isinstance(itens, list) or agora is None:
        return None
    abertos, vencidos, sem_dono, fogo = [], [], [], []
    por_dono, vencidos_por_dono = {}, {}
    proximo_prazo = None
    for item in itens:
        if not isinstance(item, dict):
            return None
        if _texto(item.get("status")) in ("concluido", "cancelado"):
            continue
        prazo = _prazo(item)
        if prazo is None:
            return None
        dono = _texto(item.get("dono"))
        registro = {"id": _texto(item.get("id")) or "sem_id",
                    "dono": dono or "sem_dono",
                    "substituto": _texto(item.get("substituto")),
                    "prazo_em": prazo,
                    "horas_restantes": round((prazo - agora) / HORA, 2),
                    "cliente_esperando":
                        item.get("cliente_esperando") is True,
                    "prioridade": _texto(item.get("prioridade"))
                    or "normal"}
        abertos.append(registro)
        if dono:
            por_dono[dono] = por_dono.get(dono, 0) + 1
        else:
            sem_dono.append(registro["id"])
        if prazo < agora:
            vencidos.append(registro)
            if dono:
                vencidos_por_dono[dono] = \
                    vencidos_por_dono.get(dono, 0) + 1
            if (registro["cliente_esperando"] or not dono
                    or registro["prioridade"] == "fogo"):
                fogo.append(registro["id"])
        elif proximo_prazo is None or prazo < proximo_prazo:
            proximo_prazo = prazo
    gargalo = None
    if por_dono and abertos:
        dono_top = max(por_dono, key=por_dono.get)
        participacao = round(por_dono[dono_top] / len(abertos), 3)
        gargalo = {"dono": dono_top, "itens_abertos": por_dono[dono_top],
                   "participacao_da_fila": participacao,
                   "vencidos": vencidos_por_dono.get(dono_top, 0),
                   "concentra": participacao >= 0.5
                   and por_dono[dono_top] >= 5}
    total = len(abertos)
    return {"itens_abertos": total,
            "vencidos": [v["id"] for v in vencidos],
            "sem_dono": sem_dono, "fogo": fogo, "gargalo": gargalo,
            "sla_cumprido_pct": round(100 * (total - len(vencidos))
                                      / total, 1) if total else None,
            "proximo_prazo_em": proximo_prazo,
            "detalhe_vencidos": vencidos}


def _com_fila(payload, resultado):
    itens = payload.get("itens")
    if itens is None:
        return resultado
    agora = _numero(payload.get("agora"))
    analise = analisar_fila(itens, agora)
    if analise is None:
        return _bloqueio("fila malformada ou sem agora, SLA nao "
                         "inventado")
    resultado = dict(resultado, analise_fila=analise)
    if analise["fogo"]:
        resultado.update(
            decisao="fogo_na_fila_acordar_dono_e_substituto",
            emite=["fogo.alerta", "tarefa.atribuida"], wake=True,
            motivo="item vencido com cliente esperando, sem dono ou "
                   "prioridade fogo")
    elif analise["gargalo"] and analise["gargalo"]["concentra"]:
        resultado.update(
            decisao="gargalo_de_dono_redistribuir_com_substituto",
            emite=["tarefa.atribuida"], wake=bool(analise["vencidos"]),
            motivo="um dono concentra metade ou mais da fila aberta")
    elif analise["sem_dono"]:
        resultado.update(
            decisao="item_sem_dono_atribuir_plantao_com_prazo",
            emite=["tarefa.atribuida"], wake=True,
            motivo="fila sem item sem dono e a metrica da casa")
    return resultado


def _agente_criado(payload):
    dono = _texto(payload.get("dono"))
    agente = _texto(payload.get("agente_id")) or "agente_sem_id"
    if not dono:
        resultado = {"decisao": "registrar_agente_sem_dono_no_plantao",
                     "emite": ["tarefa.atribuida"], "wake": True,
                     "agente_id": agente, "dono": "plantao",
                     "sla_horas": 4,
                     "motivo": "agente novo sem dono unico nao entra "
                               "na operacao solto"}
    else:
        resultado = {"decisao": "registrar_agente_na_fila_e_plantao",
                     "emite": ["tarefa.atribuida"], "wake": False,
                     "agente_id": agente, "dono": dono,
                     "substituto": _texto(payload.get("substituto")),
                     "sla_horas": _numero(payload.get("sla_horas")) or 24,
                     "motivo": "agente registrado com dono e prazo"}
    return _com_fila(payload, resultado)


def _entrega_reprovada(payload):
    dono = _texto(payload.get("dono_correcao")) \
        or _texto(payload.get("construtor"))
    graves = payload.get("furos_graves")
    graves = graves if isinstance(graves, int) \
        and not isinstance(graves, bool) and graves >= 0 else None
    sla = 4 if graves else 24
    resultado = {"decisao": "devolver_para_correcao_com_dono_e_prazo",
                 "emite": ["tarefa.atribuida"], "wake": True,
                 "dono": dono or "plantao_nomear_construtor",
                 "sla_horas": sla, "furos_graves": graves,
                 "motivo": "correcao volta para quem construiu, com "
                           "prazo curto se ha furo grave"}
    if not dono:
        resultado["motivo"] += ", construtor nao nomeado vira fogo "
        resultado["motivo"] += "do plantao"
    return _com_fila(payload, resultado)


def _gasto_sem_conversao(payload):
    gasto = _numero(payload.get("valor_gasto"))
    teto = _numero(payload.get("teto_gasto"))
    conversoes = payload.get("conversoes")
    if gasto is None or gasto < 0 or not isinstance(conversoes, int) \
            or isinstance(conversoes, bool) or conversoes < 0:
        return _bloqueio("gasto ou conversoes ausentes, nao julgo "
                         "dinheiro sem numero real")
    if conversoes > 0:
        return {"decisao": "registrar_gasto_com_conversao_sem_fogo",
                "emite": [], "wake": False, "valor_gasto": gasto,
                "conversoes": conversoes,
                "custo_por_conversao": round(gasto / conversoes, 2),
                "motivo": "houve conversao, evento nao e fogo"}
    if teto is None or teto <= 0:
        return {"decisao": "fogo_gasto_sem_conversao_e_sem_teto",
                "emite": ["fogo.alerta"], "wake": True,
                "valor_gasto": gasto, "conversoes": 0,
                "proximo_passo": "gestor define teto e Thomas aprova "
                                 "pausar ou seguir",
                "motivo": "gastar sem teto e sem conversao e grave "
                          "de dinheiro"}
    if gasto >= teto:
        return {"decisao": "acordar_gestor_e_pedir_aprovacao_para_pausar",
                "emite": ["fogo.alerta"], "wake": True,
                "valor_gasto": gasto, "teto_gasto": teto,
                "conversoes": 0,
                "proximo_passo": "pausa so com sim do Thomas, aqui "
                                 "ninguem pausa conta real",
                "motivo": "teto atingido sem nenhuma conversao"}
    return {"decisao": "vigiar_gasto_abaixo_do_teto_sem_acordar",
            "emite": [], "wake": False, "valor_gasto": gasto,
            "teto_gasto": teto,
            "restante_ate_teto": round(teto - gasto, 2),
            "motivo": "abaixo do teto, vigia barato silencioso"}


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
    if tipo == "agente.criado":
        return _agente_criado(payload)
    if tipo == "entrega.reprovada":
        return _entrega_reprovada(payload)
    if tipo == "gasto.sem_conversao":
        return _gasto_sem_conversao(payload)
    if tipo in ("peca.exemplo_distribuida", "tarefa.atribuida"):
        return {"decisao": "registrar_exemplo_ou_tarefa_na_fila",
                "emite": [], "wake": False,
                "motivo": "exemplo marcado ou tarefa consumida"}
    if tipo == "peca.distribuida":
        return {"decisao": "registrar_peca_distribuida_e_acompanhar", "emite": [], "wake": False,
                "motivo": "evento do bibliotecario consumido, nao cai em sem regra"}
    return {"decisao": "sem_regra_bloquear_e_acordar_dono", "emite": [],
            "wake": True, "motivo": "evento fora da regra de dominio"}

# DESTINOS_EXTRA_ECOSSISTEMA, coordenador unifica destinos
DESTINOS.update({'reputacao.alerta': 'suporte-sucesso', 'inadimplencia.alerta': 'operacao-fila', 'renovacao.pronta': 'gestor-cliente', 'tarefa.atribuida': 'operacao-fila', 'entrega.aprovada': 'reputacao', 'fogo.alerta': 'operacao-fila', 'script.promovido': 'operacao-fila', 'agente.criado': 'operacao-fila', 'aprendizado.promovido': 'funil-oferta', 'oferta.atualizada': 'gestor-cliente', 'acesso.pendente': 'operacao-fila', 'lead.quente': 'dados-aprendizado', 'risco.cancelamento': 'dados-aprendizado', 'prova.nova': 'dados-aprendizado', 'mercado.sinal': 'funil-oferta', 'criativo.aprovado': 'gestor-trafego', 'pagamento.confirmado': 'suporte-sucesso', 'entrega.reprovada': 'operacao-fila', 'gasto.sem_conversao': 'operacao-fila', 'objecao.repetida': 'funil-oferta'})
