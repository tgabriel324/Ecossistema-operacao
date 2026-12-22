"""Regra de dominio do Arquiteto de agentes.

Valida a especificacao de um agente novo antes de gerar casa.
Reprova sem dono, sem limite, sem metrica, sem missao, sem eventos,
com teto acima de 3 voltas ou com auditor igual ao construtor.
Erro repetido so vira script barato com repeticao provada, caso
ruim reprovado, caso bom aprovado e auditor diferente.
Evento desconhecido ou payload malformado falha fechada.
Acao que muda o mundo propaga o campo acao para o nucleo exigir
aprovacao registrada do Thomas, nunca libera por conta propria.
"""
import re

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
    # Completados nesta volta: antes o destino saia vazio.
    'entrega.aprovada': 'operacao-fila',
    'script.promovido': 'arquiteto',
    'tarefa.atribuida': 'operacao-fila', 'fogo.alerta': 'operacao-fila',
    'aprendizado.promovido': 'funil-oferta',
}

ACOES_QUE_EXIGEM_APROVACAO = {"gastar", "enviar_externo", "apagar",
                              "fechar_negocio"}
TETO_MAXIMO_VOLTAS = 3
REPETICOES_MINIMAS_SCRIPT = 3
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
EVENTO = re.compile(r"^[a-z0-9_]+(\.[a-z0-9_]+)+$")


def _texto(valor):
    return valor.strip() if isinstance(valor, str) else ""


def _lista_texto(valor):
    if not isinstance(valor, list):
        return None
    if any(not isinstance(v, str) or not v.strip() for v in valor):
        return None
    return [v.strip() for v in valor]


def _bloqueio(motivo, acao=""):
    resultado = {"decisao": "bloquear_e_acordar_dono", "emite": [],
                 "wake": True, "motivo": motivo}
    if acao:
        resultado["acao"] = acao
    return resultado


def _validar_especificacao(spec):
    graves, leves = [], []
    if not isinstance(spec, dict) or not spec:
        return ["especificacao_ausente"], leves, 0
    if not SLUG.match(_texto(spec.get("id"))):
        graves.append("id_ausente_ou_fora_do_padrao_slug")
    if len(_texto(spec.get("nome"))) < 3:
        graves.append("nome_ausente")
    if len(_texto(spec.get("missao"))) < 20:
        graves.append("missao_ausente_ou_vaga_menos_de_20_caracteres")
    if not _texto(spec.get("dono")):
        graves.append("sem_dono_unico")
    if not _texto(spec.get("metrica")):
        graves.append("sem_metrica")
    limite = spec.get("limite")
    if not isinstance(limite, dict) or not limite:
        graves.append("sem_limite")
    else:
        voltas = limite.get("teto_voltas")
        if (not isinstance(voltas, int) or isinstance(voltas, bool)
                or voltas < 1 or voltas > TETO_MAXIMO_VOLTAS):
            graves.append("teto_voltas_ausente_ou_acima_de_3")
        gasto = limite.get("gasto_maximo")
        if (not isinstance(gasto, (int, float))
                or isinstance(gasto, bool) or gasto < 0):
            graves.append("limite_sem_gasto_maximo_numerico")
        elif gasto > 0 and not _texto(spec.get("aprovacao_id")):
            graves.append("gasto_maximo_positivo_sem_aprovacao_thomas")
        if _texto(limite.get("wake")) not in ("so_fogo", "so_importante"):
            leves.append("limite_sem_politica_de_wake_so_no_importante")
    for campo in ("consome", "emite"):
        eventos = _lista_texto(spec.get(campo))
        if not eventos:
            graves.append(f"sem_eventos_em_{campo}")
        elif any(not EVENTO.match(e) for e in eventos):
            graves.append(f"evento_malformado_em_{campo}")
    construtor = _texto(spec.get("construtor")) or _texto(spec.get("dono"))
    auditor = _texto(spec.get("auditor"))
    if not auditor:
        graves.append("sem_auditor_diferente_nomeado")
    elif auditor == construtor:
        graves.append("auditor_igual_ao_construtor")
    existentes = _lista_texto(spec.get("agentes_existentes")) or []
    if _texto(spec.get("id")) and _texto(spec.get("id")) in existentes:
        graves.append("id_duplicado_no_ecossistema")
    if spec.get("falha_fechada") is not True:
        graves.append("falha_fechada_nao_declarada")
    if not _lista_texto(spec.get("pecas_existentes")):
        leves.append("sem_peca_existente_reutilizada_por_referencia")
    if not _texto(spec.get("acao_front")):
        leves.append("sem_uma_acao_do_front")
    if not _texto(spec.get("teste_previsto")):
        leves.append("sem_teste_previsto_nomeado")
    pontos = max(0, 100 - 20 * len(graves) - 5 * len(leves))
    return graves, leves, pontos


def _agente_solicitado(payload):
    spec = payload.get("especificacao", payload)
    graves, leves, pontos = _validar_especificacao(spec)
    if graves:
        return {"decisao": "reprovar_especificacao_sem_criar_agente",
                "emite": [], "wake": True, "pontos": pontos,
                "faltas_graves": graves, "faltas_leves": leves,
                "proximo_passo": "dono da especificacao corrige o grave "
                                 "primeiro e reenvia, casa nao nasce",
                "motivo": "agente sem dono, limite ou metrica vira "
                          "trabalho sem governo"}
    return {"decisao": "gerar_casa_do_esqueleto",
            "emite": ["agente.criado"], "wake": True, "pontos": pontos,
            "faltas_graves": [], "faltas_leves": leves,
            "pendencias_com_dono": [
                {"pendencia": leve, "dono": _texto(spec.get("dono"))}
                for leve in leves],
            "plano": ["casa propria com front, banco, fila e script",
                      "regra de dominio executavel com teste",
                      "evento pelo nucleo gravado e relido",
                      "auditoria de agente diferente antes de pronto"],
            "motivo": "especificacao com dono, limite, metrica e "
                      "auditor diferente"}


def _erro_repetido(payload):
    ocorrencias = payload.get("ocorrencias")
    if (not isinstance(ocorrencias, int)
            or isinstance(ocorrencias, bool) or ocorrencias < 0):
        return _bloqueio("ocorrencias ausente ou invalida, nao invento "
                         "repeticao")
    if ocorrencias < REPETICOES_MINIMAS_SCRIPT:
        return {"decisao": "registrar_e_aguardar_repeticao_provada",
                "emite": [], "wake": False, "ocorrencias": ocorrencias,
                "faltam": REPETICOES_MINIMAS_SCRIPT - ocorrencias,
                "motivo": "erro unico nao vira script, vira registro"}
    construtor = _texto(payload.get("construtor"))
    auditor = _texto(payload.get("auditor"))
    padrao = _texto(payload.get("padrao"))
    caso_ruim = payload.get("caso_ruim")
    caso_bom = payload.get("caso_bom")
    faltas = []
    if not construtor or not auditor or construtor == auditor:
        faltas.append("auditor_ausente_ou_igual_ao_construtor")
    if not padrao or not isinstance(caso_ruim, str) \
            or not isinstance(caso_bom, str):
        faltas.append("sem_padrao_caso_ruim_e_caso_bom")
    else:
        try:
            if not re.search(padrao, caso_ruim):
                faltas.append("script_nao_reprova_caso_ruim")
            if re.search(padrao, caso_bom):
                faltas.append("script_reprova_caso_bom")
        except re.error:
            faltas.append("padrao_invalido")
    if faltas:
        return {"decisao": "reprovar_promocao_de_script", "emite": [],
                "wake": True, "faltas_graves": faltas,
                "motivo": "autocriacao sem prova e sem auditor diferente "
                          "nao promove"}
    return {"decisao": "transformar_erro_em_script_barato",
            "emite": ["script.promovido"], "wake": False,
            "ocorrencias": ocorrencias,
            "registro": {"erro": _texto(payload.get("erro")),
                         "construtor": construtor, "auditor": auditor,
                         "revogavel": True},
            "motivo": "repeticao provada com caso ruim reprovado e "
                      "caso bom aprovado"}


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
    if tipo == "agente.solicitado":
        return _agente_solicitado(payload)
    if tipo == "erro.repetido":
        return _erro_repetido(payload)
    return {"decisao": "sem_regra_bloquear_e_acordar_dono", "emite": [],
            "wake": True, "motivo": "evento fora da regra de dominio"}

# DESTINOS_EXTRA_ECOSSISTEMA, coordenador unifica destinos
DESTINOS.update({'reputacao.alerta': 'suporte-sucesso', 'inadimplencia.alerta': 'operacao-fila', 'renovacao.pronta': 'gestor-cliente', 'tarefa.atribuida': 'operacao-fila', 'entrega.aprovada': 'reputacao', 'fogo.alerta': 'operacao-fila', 'script.promovido': 'operacao-fila', 'agente.criado': 'operacao-fila', 'aprendizado.promovido': 'funil-oferta', 'oferta.atualizada': 'gestor-cliente', 'acesso.pendente': 'operacao-fila', 'lead.quente': 'dados-aprendizado', 'risco.cancelamento': 'dados-aprendizado', 'prova.nova': 'dados-aprendizado', 'mercado.sinal': 'funil-oferta', 'criativo.aprovado': 'gestor-trafego', 'pagamento.confirmado': 'suporte-sucesso', 'entrega.reprovada': 'operacao-fila', 'gasto.sem_conversao': 'operacao-fila', 'objecao.repetida': 'funil-oferta'})
