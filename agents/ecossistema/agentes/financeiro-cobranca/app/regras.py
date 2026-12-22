"""Regra de dominio de Financeiro e cobranca.

Dinheiro executavel, nao texto solto:
- margem por cliente da assinatura: receita mensal menos horas
  humanas, ferramentas e imposto estimado. Verba de anuncio e paga
  direto pelo cliente a plataforma, nao entra na margem da Nyroh;
- cliente.fechou sempre carrega acao fechar_negocio, entao o nucleo
  bloqueia sem aprovacao registrada do Thomas. Margem negativa ou
  fina acorda o dono antes de qualquer contrato;
- regua de cobranca por dias de atraso, do lembrete leve a
  inadimplencia grave. Preparar nao e enviar: envio externo e
  suspensao exigem aprovacao do Thomas;
- Kael prepara valor, recebedor e chave. O clique no dinheiro e
  sempre do Thomas.

Evento desconhecido e dado invalido falham fechados.
"""
REGRAS = {'cliente.fechou': {'acao': 'fechar_negocio', 'decisao': 'gerar_contrato_e_cobranca_para_aprovacao', 'emite': [], 'wake': True}, 'pagamento.venceu': {'decisao': 'preparar_lembrete_de_cobranca', 'emite': ['inadimplencia.alerta'], 'wake': True}}
DESTINOS = {'agente.solicitado': 'arquiteto', 'erro.repetido': 'arquiteto', 'entrega.para_auditar': 'auditor-guardiao', 'cliente.onboarding_concluido': 'producao-premium', 'criativo.aprovado': 'gestor-trafego', 'lead.qualificado': 'gestor-cliente', 'cliente.respondeu': 'gestor-cliente', 'cliente.fechou': 'financeiro-cobranca', 'objecao.repetida': 'funil-oferta', 'mercado.sinal': 'funil-oferta', 'site.publicado': 'reputacao', 'avaliacao.nova': 'reputacao', 'pagamento.venceu': 'financeiro-cobranca', 'pagamento.confirmado': 'suporte-sucesso', 'cliente.insatisfeito': 'suporte-sucesso', 'lead.quente': 'dados-aprendizado', 'risco.cancelamento': 'dados-aprendizado', 'prova.nova': 'dados-aprendizado', 'agente.criado': 'operacao-fila', 'entrega.reprovada': 'operacao-fila', 'gasto.sem_conversao': 'operacao-fila'}

VALOR_ASSINATURA = 1000.0
VALOR_DOWNSELL = 380.0
MARGEM_MINIMA_PCT = 30.0


def _numero(valor):
    return isinstance(valor, (int, float)) and not isinstance(valor, bool)


def _invalido(motivo):
    return {"decisao": "dado_invalido_bloquear_e_acordar_dono",
            "emite": [], "wake": True, "motivo": motivo}


def margem_por_cliente(payload):
    """Retorna dict da margem ou None se faltar dado de custo.

    Payload: valor_mensal, horas_humanas_mes, custo_hora,
    custo_ferramentas_mes, imposto_pct. Custo ausente nao vira zero
    inventado: sem os tres custos, margem fica nao calculada.
    """
    receita = payload.get("valor_mensal", VALOR_ASSINATURA)
    if not _numero(receita) or receita <= 0:
        return "invalida"
    horas = payload.get("horas_humanas_mes")
    custo_hora = payload.get("custo_hora")
    ferramentas = payload.get("custo_ferramentas_mes")
    imposto_pct = payload.get("imposto_pct", 0)
    if horas is None or custo_hora is None or ferramentas is None:
        return None
    for valor in (horas, custo_hora, ferramentas, imposto_pct):
        if not _numero(valor) or valor < 0:
            return "invalida"
    if imposto_pct > 100:
        return "invalida"
    custo_humano = horas * custo_hora
    imposto = receita * imposto_pct / 100.0
    custo_total = custo_humano + ferramentas + imposto
    margem = receita - custo_total
    return {"receita_mensal": round(float(receita), 2),
            "custo_humano": round(float(custo_humano), 2),
            "custo_ferramentas": round(float(ferramentas), 2),
            "imposto_estimado": round(float(imposto), 2),
            "custo_total": round(float(custo_total), 2),
            "margem_rs": round(float(margem), 2),
            "margem_pct": round(margem / receita * 100.0, 1),
            "verba_anuncio": "fora da margem, cliente paga direto a "
                             "plataforma"}


def _cliente_fechou(payload):
    margem = margem_por_cliente(payload)
    if margem == "invalida":
        resultado = _invalido("valor ou custo invalido no fechamento")
        resultado["acao"] = "fechar_negocio"
        return resultado
    base = {"acao": "fechar_negocio", "emite": [], "wake": True,
            "preparar": ["contrato", "cobranca", "valor_recebedor_e_chave"],
            "clique_no_dinheiro": "Thomas"}
    if margem is None:
        base["decisao"] = "gerar_contrato_e_cobranca_para_aprovacao"
        base["margem"] = None
        base["motivo"] = ("margem nao calculada, falta custo real. "
                          "Nao inventar custo para fechar")
        return base
    base["margem"] = margem
    if margem["margem_rs"] < 0:
        base["decisao"] = "alerta_prejuizo_antes_de_fechar"
        base["motivo"] = ("cliente da prejuizo na conta atual, Thomas "
                          "decide preco, escopo ou nao fechar")
    elif margem["margem_pct"] < MARGEM_MINIMA_PCT:
        base["decisao"] = "alerta_margem_fina_antes_de_fechar"
        base["motivo"] = (f"margem abaixo de {MARGEM_MINIMA_PCT:.0f}%, "
                          "conferir escopo e horas antes de fechar")
    else:
        base["decisao"] = "gerar_contrato_e_cobranca_para_aprovacao"
        base["motivo"] = "margem saudavel, contrato espera o sim do Thomas"
    return base


def _pagamento_venceu(payload):
    dias = payload.get("dias_atraso", 0)
    valor = payload.get("valor_mensal", VALOR_ASSINATURA)
    if not _numero(dias) or dias < 0 or int(dias) != dias:
        return _invalido("dias_atraso invalido")
    if not _numero(valor) or valor <= 0:
        return _invalido("valor da cobranca invalido")
    dias = int(dias)
    comum = {"dias_atraso": dias, "valor": round(float(valor), 2),
             "envio": "preparar nao e enviar, envio externo exige "
                      "aprovacao do Thomas"}
    if dias == 0:
        return {"decisao": "preparar_lembrete_leve_do_vencimento",
                "emite": [], "wake": False, **comum}
    if dias <= 3:
        return {"decisao": "preparar_lembrete_de_cobranca",
                "emite": ["inadimplencia.alerta"], "wake": False, **comum}
    if dias <= 7:
        return {"decisao": "preparar_cobranca_firme_e_avisar_dono",
                "emite": ["inadimplencia.alerta"], "wake": True, **comum}
    if dias <= 15:
        return {"decisao": "inadimplencia_risco_preparar_ligacao_do_dono",
                "emite": ["inadimplencia.alerta"], "wake": True, **comum,
                "proximo_passo": "ligacao do Thomas com contexto, sem "
                                 "texto livre fora da janela"}
    return {"decisao": "inadimplencia_grave_propor_suspensao_ao_thomas",
            "emite": ["inadimplencia.alerta"], "wake": True,
            "acao": "fechar_negocio", **comum,
            "motivo": "suspender servico e decisao do Thomas, agente "
                      "so prepara a proposta"}


def decidir(evento):
    tipo = evento.get("tipo", "")
    if tipo not in REGRAS:
        return {"decisao": "sem_regra_bloquear_e_acordar_dono",
                "emite": [], "wake": True,
                "motivo": "evento fora da regra de dominio"}
    payload = evento.get("payload") or {}
    if not isinstance(payload, dict):
        return _invalido("payload nao e objeto")
    if tipo == "cliente.fechou":
        return _cliente_fechou(payload)
    return _pagamento_venceu(payload)

# DESTINOS_EXTRA_ECOSSISTEMA, coordenador unifica destinos
DESTINOS.update({'reputacao.alerta': 'suporte-sucesso', 'inadimplencia.alerta': 'operacao-fila', 'renovacao.pronta': 'gestor-cliente', 'tarefa.atribuida': 'operacao-fila', 'entrega.aprovada': 'reputacao', 'fogo.alerta': 'operacao-fila', 'script.promovido': 'operacao-fila', 'agente.criado': 'operacao-fila', 'aprendizado.promovido': 'funil-oferta', 'oferta.atualizada': 'gestor-cliente', 'acesso.pendente': 'operacao-fila', 'lead.quente': 'dados-aprendizado', 'risco.cancelamento': 'dados-aprendizado', 'prova.nova': 'dados-aprendizado', 'mercado.sinal': 'funil-oferta', 'criativo.aprovado': 'gestor-trafego', 'pagamento.confirmado': 'suporte-sucesso', 'entrega.reprovada': 'operacao-fila', 'gasto.sem_conversao': 'operacao-fila', 'objecao.repetida': 'funil-oferta'})
