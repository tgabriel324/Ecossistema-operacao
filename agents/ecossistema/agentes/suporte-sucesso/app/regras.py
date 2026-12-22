"""Regra de dominio de Suporte e sucesso.

Score de risco de cancelamento executavel, com peso declarado por
sinal, faixa, dono e prazo de recuperacao:
- pediu cancelamento, nota de satisfacao baixa, reclamacao,
  pagamento atrasado, entrega atrasada, silencio e uso baixo somam;
- cliente.insatisfeito ja entra com pontos, porque insatisfacao
  declarada nunca e risco baixo;
- risco alto ou critico acorda o dono e emite risco.cancelamento;
- pagamento confirmado com risco baixo e renovacao perto emite
  renovacao.pronta. Check-in de resultado no resto;
- recuperacao sempre com dono nomeado e prazo em horas. Desconto,
  cancelamento e qualquer fechamento sao decisao do Thomas, o
  agente prepara e nao promete.

Evento desconhecido e dado invalido falham fechados, sem score
inventado.
"""
REGRAS = {'cliente.insatisfeito': {'decisao': 'abrir_recuperacao_com_dono_e_prazo', 'emite': ['risco.cancelamento'], 'wake': True}, 'pagamento.confirmado': {'decisao': 'agendar_checkin_de_resultado', 'emite': [], 'wake': False}}
DESTINOS = {'agente.solicitado': 'arquiteto', 'erro.repetido': 'arquiteto', 'entrega.para_auditar': 'auditor-guardiao', 'cliente.onboarding_concluido': 'producao-premium', 'criativo.aprovado': 'gestor-trafego', 'lead.qualificado': 'gestor-cliente', 'cliente.respondeu': 'gestor-cliente', 'cliente.fechou': 'financeiro-cobranca', 'objecao.repetida': 'funil-oferta', 'mercado.sinal': 'funil-oferta', 'site.publicado': 'reputacao', 'avaliacao.nova': 'reputacao', 'pagamento.venceu': 'financeiro-cobranca', 'pagamento.confirmado': 'suporte-sucesso', 'cliente.insatisfeito': 'suporte-sucesso', 'lead.quente': 'dados-aprendizado', 'risco.cancelamento': 'dados-aprendizado', 'prova.nova': 'dados-aprendizado', 'agente.criado': 'operacao-fila', 'entrega.reprovada': 'operacao-fila', 'gasto.sem_conversao': 'operacao-fila'}

PESOS = {
    "insatisfacao_declarada": 25,
    "pediu_cancelamento": 40,
    "uso_baixo": 10,
    "por_reclamacao": 10,          # teto de 3 reclamacoes
    "pagamento_atrasado_ate_7d": 10,
    "pagamento_atrasado_mais_7d": 20,
    "entrega_atrasada_ate_3d": 10,
    "entrega_atrasada_mais_3d": 20,
    "silencio_ate_7d": 5,
    "silencio_mais_7d": 15,
    "nota_ate_4": 25,
    "nota_5_a_6": 15,
    "nota_7_a_8": 5,
}
FAIXAS = [(85, "critico", "thomas", 24),
          (60, "alto", "thomas", 48),
          (30, "medio", "suporte-sucesso", 168),
          (0, "baixo", "suporte-sucesso", 720)]


def _numero(valor):
    return isinstance(valor, (int, float)) and not isinstance(valor, bool)


def _invalido(motivo):
    return {"decisao": "dado_invalido_bloquear_e_acordar_dono",
            "emite": [], "wake": True, "motivo": motivo}


def score_risco(payload, insatisfeito=False):
    """Retorna (score 0 a 100, sinais) ou (None, motivo)."""
    sinais = {}
    if insatisfeito:
        sinais["insatisfacao_declarada"] = PESOS["insatisfacao_declarada"]
    if payload.get("pediu_cancelamento") is True:
        sinais["pediu_cancelamento"] = PESOS["pediu_cancelamento"]
    if payload.get("uso_baixo") is True:
        sinais["uso_baixo"] = PESOS["uso_baixo"]

    reclamacoes = payload.get("reclamacoes", 0)
    if not _numero(reclamacoes) or reclamacoes < 0:
        return None, "reclamacoes invalido"
    if reclamacoes:
        sinais["reclamacoes"] = PESOS["por_reclamacao"] * min(
            int(reclamacoes), 3)

    for campo, ate, mais, chave in (
            ("pagamento_atrasado_dias", "pagamento_atrasado_ate_7d",
             "pagamento_atrasado_mais_7d", "pagamento_atrasado"),
            ("entrega_atrasada_dias", "entrega_atrasada_ate_3d",
             "entrega_atrasada_mais_3d", "entrega_atrasada"),
            ("dias_sem_resposta", "silencio_ate_7d",
             "silencio_mais_7d", "silencio")):
        dias = payload.get(campo, 0)
        if not _numero(dias) or dias < 0:
            return None, f"{campo} invalido"
        limite = 3 if campo == "entrega_atrasada_dias" else 7
        if dias > limite:
            sinais[chave] = PESOS[mais]
        elif dias > 0:
            sinais[chave] = PESOS[ate]

    nota = payload.get("nota_satisfacao")
    if nota is not None:
        if not _numero(nota) or not 0 <= nota <= 10:
            return None, "nota_satisfacao fora de 0 a 10"
        if nota <= 4:
            sinais["nota_satisfacao"] = PESOS["nota_ate_4"]
        elif nota <= 6:
            sinais["nota_satisfacao"] = PESOS["nota_5_a_6"]
        elif nota <= 8:
            sinais["nota_satisfacao"] = PESOS["nota_7_a_8"]
    return min(100, sum(sinais.values())), sinais


def _faixa(score):
    for minimo, nome, dono, prazo_horas in FAIXAS:
        if score >= minimo:
            return nome, dono, prazo_horas
    return FAIXAS[-1][1:]  # pragma: no cover


def decidir(evento):
    tipo = evento.get("tipo", "")
    if tipo not in REGRAS:
        return {"decisao": "sem_regra_bloquear_e_acordar_dono",
                "emite": [], "wake": True,
                "motivo": "evento fora da regra de dominio"}
    payload = evento.get("payload") or {}
    if not isinstance(payload, dict):
        return _invalido("payload nao e objeto")
    score, sinais = score_risco(
        payload, insatisfeito=(tipo == "cliente.insatisfeito"))
    if score is None:
        return _invalido(sinais)
    faixa, dono, prazo_horas = _faixa(score)
    detalhe = {"score_risco": score, "faixa": faixa, "sinais": sinais,
               "dono": dono, "prazo_horas": prazo_horas}

    if faixa in ("alto", "critico"):
        return {"decisao": "abrir_recuperacao_com_dono_e_prazo",
                "emite": ["risco.cancelamento"], "wake": True,
                **detalhe,
                "plano": "contato do dono dentro do prazo, ouvir, "
                         "corrigir a causa, desconto ou cancelamento "
                         "so com decisao do Thomas"}
    if faixa == "medio":
        return {"decisao": "abrir_recuperacao_com_dono_e_prazo",
                "emite": ["risco.cancelamento"], "wake": False,
                **detalhe,
                "plano": "check-in de resultado e correcao da causa "
                         "dentro do prazo, sem acordar o Thomas"}
    if tipo == "cliente.insatisfeito":
        detalhe = {**detalhe, "dono": "suporte-sucesso",
                   "prazo_horas": 168}
        return {"decisao": "abrir_recuperacao_com_dono_e_prazo",
                "emite": ["risco.cancelamento"], "wake": False,
                **detalhe,
                "plano": "insatisfacao declarada abre recuperacao "
                         "mesmo com score baixo, ouvir e corrigir a "
                         "causa dentro do prazo"}
    renovacao = payload.get("renovacao_em_dias")
    if tipo == "pagamento.confirmado" and _numero(renovacao) \
            and 0 <= renovacao <= 15:
        return {"decisao": "renovacao_pronta_para_o_dono",
                "emite": ["renovacao.pronta"], "wake": False, **detalhe,
                "plano": "cliente saudavel e renovacao perto, preparar "
                         "proposta e pedido de indicacao"}
    return {"decisao": "agendar_checkin_de_resultado",
            "emite": [], "wake": False, **detalhe,
            "plano": "mostrar resultado do mes e proximo passo"}

# DESTINOS_EXTRA_ECOSSISTEMA, coordenador unifica destinos
DESTINOS.update({'reputacao.alerta': 'suporte-sucesso', 'inadimplencia.alerta': 'operacao-fila', 'renovacao.pronta': 'gestor-cliente', 'tarefa.atribuida': 'operacao-fila', 'entrega.aprovada': 'reputacao', 'fogo.alerta': 'operacao-fila', 'script.promovido': 'operacao-fila', 'agente.criado': 'operacao-fila', 'aprendizado.promovido': 'funil-oferta', 'oferta.atualizada': 'gestor-cliente', 'acesso.pendente': 'operacao-fila', 'lead.quente': 'dados-aprendizado', 'risco.cancelamento': 'dados-aprendizado', 'prova.nova': 'dados-aprendizado', 'mercado.sinal': 'funil-oferta', 'criativo.aprovado': 'gestor-trafego', 'pagamento.confirmado': 'suporte-sucesso', 'entrega.reprovada': 'operacao-fila', 'gasto.sem_conversao': 'operacao-fila', 'objecao.repetida': 'funil-oferta'})
