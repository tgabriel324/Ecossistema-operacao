"""Regra de dominio do Gestor de trafego.

Base: ~/workspace/custom-skills/gestor-trafego-cerebro/ e
~/workspace/gestor-trafego-agente/. Principios executaveis:
- Tracking provado antes de midia. Sem tracking, nao testa criativo.
- Matematica antes de criativo: teto de teste e custo maximo por
  contato qualificado sao obrigatorios para qualquer gasto.
- Matar, manter ou escalar pelo custo por contato qualificado
  confirmado no CRM, nunca por clique ou contato curioso.
- Gastar sempre exige aprovacao especifica do Thomas: toda decisao
  que gasta carrega acao "gastar" e o runtime bloqueia sem o sim.
  Pausar ou matar nao gasta, entao nao carrega acao, e a direcao
  segura de proteger dinheiro.
- Google local Search primeiro, Meta com diversidade real de
  conceito, native recusado para servico local pequeno.
- Evento desconhecido ou payload malformado falha fechada.

Payload esperado (campos opcionais, ausencia vira lacuna declarada,
nunca numero inventado):
  cliente.onboarding_concluido: canal, nicho_local (bool),
    tracking_ok (bool), evento_otimizacao, teto_teste,
    custo_maximo_contato_qualificado
  criativo.aprovado: os mesmos, mais gasto, contatos_qualificados,
    crm_confirmado (bool), frequencia, ctr_variacao_pct
"""
import unicodedata

DESTINOS = {'agente.solicitado': 'arquiteto', 'erro.repetido': 'arquiteto', 'entrega.para_auditar': 'auditor-guardiao', 'cliente.onboarding_concluido': 'producao-premium', 'criativo.aprovado': 'gestor-trafego', 'lead.qualificado': 'gestor-cliente', 'cliente.respondeu': 'gestor-cliente', 'cliente.fechou': 'financeiro-cobranca', 'objecao.repetida': 'funil-oferta', 'mercado.sinal': 'funil-oferta', 'site.publicado': 'reputacao', 'avaliacao.nova': 'reputacao', 'pagamento.venceu': 'financeiro-cobranca', 'pagamento.confirmado': 'suporte-sucesso', 'cliente.insatisfeito': 'suporte-sucesso', 'lead.quente': 'dados-aprendizado', 'risco.cancelamento': 'dados-aprendizado', 'prova.nova': 'dados-aprendizado', 'agente.criado': 'operacao-fila', 'entrega.reprovada': 'operacao-fila', 'gasto.sem_conversao': 'operacao-fila', 'acesso.pendente': 'operacao-fila', 'oferta.atualizada': 'gestor-cliente'}

MIN_QUALIFICADOS_ESCALA = 3
FATOR_MORTE = 1.5
FREQUENCIA_FADIGA = 3.5
QUEDA_CTR_FADIGA_PCT = -30.0


def _payload(evento):
    if not isinstance(evento, dict):
        return None
    payload = evento.get("payload")
    if payload is None:
        payload = {}
    return payload if isinstance(payload, dict) else None


def _num(payload, campo):
    valor = payload.get(campo)
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        return None
    return float(valor)


def _texto(valor):
    if not isinstance(valor, str):
        return ""
    sem_acento = unicodedata.normalize("NFKD", valor)
    sem_acento = "".join(c for c in sem_acento
                         if not unicodedata.combining(c))
    return sem_acento.strip().lower()


def _lacunas_matematica(payload):
    faltando = []
    teto = _num(payload, "teto_teste")
    if teto is None or teto <= 0:
        faltando.append("teto_teste")
    custo_max = _num(payload, "custo_maximo_contato_qualificado")
    if custo_max is None or custo_max <= 0:
        faltando.append("custo_maximo_contato_qualificado")
    return faltando


def _tracking_ok(payload):
    return payload.get("tracking_ok") is True and bool(
        _texto(payload.get("evento_otimizacao")))


def _onboarding(payload):
    canal = _texto(payload.get("canal"))
    if canal in ("native", "taboola", "outbrain") and \
            payload.get("nicho_local") is not False:
        return {"decisao": "recusar_native_para_servico_local_pequeno",
                "emite": [], "wake": True,
                "motivo": "native e canal de escala nacional provada, "
                          "nao de servico local pequeno",
                "proximo_passo": "comecar por Google local Search, "
                                 "Meta com conceito diverso depois"}
    if not _tracking_ok(payload):
        return {"decisao": "preparar_tracking_antes_de_midia",
                "emite": [], "wake": True,
                "motivo": "sem evento de otimizacao provado a "
                          "plataforma otimiza para curioso",
                "faltando": ["tracking_ok", "evento_otimizacao"],
                "proximo_passo": "provar evento de contato qualificado "
                                 "ou venda devolvida do CRM"}
    faltando = _lacunas_matematica(payload)
    if faltando:
        return {"decisao": "coletar_matematica_antes_de_campanha",
                "emite": [], "wake": True, "faltando": faltando,
                "motivo": "sem teto e custo maximo nao existe regra "
                          "de matar, manter ou escalar",
                "proximo_passo": "calcular LTGP, CAC maximo e custo "
                                 "maximo por contato qualificado"}
    return {"decisao": "preparar_campanha_pausada_para_aprovacao",
            "acao": "gastar", "emite": [], "wake": True,
            "exige_aprovacao_thomas": True,
            "canal_recomendado": canal or "google_search_local",
            "motivo": "campanha nasce pausada, gasto so com sim "
                      "especifico de valor, canal e publico",
            "proximo_passo": "Thomas aprova valor, canal e publico "
                             "antes de qualquer gasto"}


def _criativo(payload):
    gasto = _num(payload, "gasto")
    qualificados = _num(payload, "contatos_qualificados")
    custo_max = _num(payload, "custo_maximo_contato_qualificado")
    teto = _num(payload, "teto_teste")

    if gasto is not None and gasto > 0 and not _tracking_ok(payload):
        return {"decisao": "pausar_e_corrigir_tracking",
                "emite": ["gasto.sem_conversao"], "wake": True,
                "motivo": "gasto sem tracking provado nao ensina "
                          "nada e nao escala",
                "calculo": {"gasto": gasto},
                "proximo_passo": "pausar, provar evento no CRM, "
                                 "retomar so com aprovacao"}

    faltando = _lacunas_matematica(payload)
    if not _tracking_ok(payload):
        faltando = ["tracking_ok", "evento_otimizacao"] + faltando
    if faltando:
        return {"decisao": "bloquear_teste_sem_tracking_ou_matematica",
                "emite": [], "wake": True, "faltando": faltando,
                "motivo": "teste sem teto, custo maximo ou tracking "
                          "e gasto no escuro",
                "proximo_passo": "completar lacunas antes de testar"}

    if gasto is None:
        return {"decisao": "testar_criativo_com_teto",
                "acao": "gastar", "emite": [], "wake": False,
                "exige_aprovacao_thomas": True,
                "calculo": {"teto_teste": teto,
                            "custo_maximo_contato_qualificado": custo_max},
                "motivo": "uma variavel por vez, regra de corte "
                          "pre-registrada",
                "proximo_passo": "rodar ate o teto ou ate amostra "
                                 "de contatos qualificados"}

    if gasto < 0 or (qualificados is not None and qualificados < 0):
        return {"decisao": "dado_invalido_bloquear_e_acordar_dono",
                "emite": [], "wake": True,
                "motivo": "gasto ou contato negativo nao e dado, "
                          "e erro de coleta"}

    qualificados = int(qualificados or 0)
    custo = round(gasto / qualificados, 2) if qualificados else None
    calculo = {"gasto": gasto, "contatos_qualificados": qualificados,
               "custo_por_contato_qualificado": custo,
               "custo_maximo_contato_qualificado": custo_max,
               "teto_teste": teto}

    if qualificados == 0 and gasto >= teto:
        return {"decisao": "matar_criativo_sem_contato_qualificado",
                "emite": ["gasto.sem_conversao"], "wake": True,
                "calculo": calculo,
                "motivo": "teto de teste gasto e zero contato "
                          "qualificado, contato curioso nao conta",
                "proximo_passo": "matar, registrar aprendizado, "
                                 "testar conceito novo de verdade"}

    if qualificados == 0:
        return {"decisao": "manter_teste_ate_o_teto",
                "acao": "gastar", "emite": [], "wake": False,
                "exige_aprovacao_thomas": True, "calculo": calculo,
                "motivo": "ainda dentro do teto, amostra nao "
                          "fechou, nao matar por ansiedade",
                "proximo_passo": "reler ao bater o teto"}

    if custo > custo_max * FATOR_MORTE and \
            qualificados >= MIN_QUALIFICADOS_ESCALA:
        return {"decisao": "matar_criativo_custo_acima_do_limite",
                "emite": ["gasto.sem_conversao"], "wake": True,
                "calculo": calculo,
                "motivo": "custo por contato qualificado acima de "
                          "1,5x o maximo com amostra fechada",
                "proximo_passo": "matar e levar objecao e angulo "
                                 "para funil e oferta"}

    frequencia = _num(payload, "frequencia")
    ctr = _num(payload, "ctr_variacao_pct")
    if frequencia is not None and ctr is not None and \
            frequencia >= FREQUENCIA_FADIGA and \
            ctr <= QUEDA_CTR_FADIGA_PCT:
        return {"decisao": "trocar_conceito_por_fadiga",
                "emite": ["lead.qualificado"], "wake": True,
                "calculo": calculo,
                "motivo": "frequencia alta com CTR caindo, publico "
                          "ja viu e cansou",
                "proximo_passo": "produzir conceito diverso real, "
                                 "nao variacao do mesmo ensaio"}

    if custo <= custo_max and qualificados >= MIN_QUALIFICADOS_ESCALA:
        if payload.get("crm_confirmado") is not True:
            return {"decisao": "segurar_escala_sem_confirmacao_crm",
                    "emite": ["lead.qualificado"], "wake": True,
                    "calculo": calculo,
                    "motivo": "CRM e fonte de verdade de dinheiro, "
                              "plataforma otimiza e nao confirma",
                    "proximo_passo": "confirmar qualidade no CRM "
                                     "antes de escalar"}
        return {"decisao": "escalar_com_aprovacao_thomas",
                "acao": "gastar", "emite": ["lead.qualificado"],
                "wake": True, "exige_aprovacao_thomas": True,
                "calculo": calculo,
                "motivo": "custo dentro do maximo, amostra fechada "
                          "e CRM confirmando",
                "proximo_passo": "Thomas aprova novo teto antes "
                                 "de subir verba"}

    if custo <= custo_max * FATOR_MORTE:
        return {"decisao": "manter_criativo_e_coletar_amostra",
                "acao": "gastar", "emite": ["lead.qualificado"],
                "wake": False, "exige_aprovacao_thomas": True,
                "calculo": calculo,
                "motivo": "custo aceitavel ou amostra ainda "
                          "pequena para escalar ou matar",
                "proximo_passo": "manter ate amostra de escala "
                                 "ou teto de teste"}

    return {"decisao": "matar_criativo_custo_acima_do_limite",
            "emite": ["gasto.sem_conversao"], "wake": True,
            "calculo": calculo,
            "motivo": "custo por contato qualificado acima do "
                      "limite de morte",
            "proximo_passo": "matar e registrar aprendizado"}


def decidir(evento):
    payload = _payload(evento)
    if payload is None:
        return {"decisao": "sem_regra_bloquear_e_acordar_dono",
                "emite": [], "wake": True,
                "motivo": "evento malformado, falha fechada"}
    tipo = evento.get("tipo", "")
    if tipo == "cliente.onboarding_concluido":
        return _onboarding(payload)
    if tipo == "criativo.aprovado":
        return _criativo(payload)
    return {"decisao": "sem_regra_bloquear_e_acordar_dono",
            "emite": [], "wake": True,
            "motivo": "evento fora da regra de dominio"}

# DESTINOS_EXTRA_ECOSSISTEMA, coordenador unifica destinos
DESTINOS.update({'reputacao.alerta': 'suporte-sucesso', 'inadimplencia.alerta': 'operacao-fila', 'renovacao.pronta': 'gestor-cliente', 'tarefa.atribuida': 'operacao-fila', 'entrega.aprovada': 'reputacao', 'fogo.alerta': 'operacao-fila', 'script.promovido': 'operacao-fila', 'agente.criado': 'operacao-fila', 'aprendizado.promovido': 'funil-oferta', 'oferta.atualizada': 'gestor-cliente', 'acesso.pendente': 'operacao-fila', 'lead.quente': 'dados-aprendizado', 'risco.cancelamento': 'dados-aprendizado', 'prova.nova': 'dados-aprendizado', 'mercado.sinal': 'funil-oferta', 'criativo.aprovado': 'gestor-trafego', 'pagamento.confirmado': 'suporte-sucesso', 'entrega.reprovada': 'operacao-fila', 'gasto.sem_conversao': 'operacao-fila', 'objecao.repetida': 'funil-oferta'})
