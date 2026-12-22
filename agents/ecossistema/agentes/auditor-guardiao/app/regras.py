"""Regra de dominio do Auditor Guardiao, olho de dono executavel.

Pontua a entrega e reprova, sem excecao, imagem quebrada, nome de
arquivo vazando na tela, parcial ou nao vendido como pronto, print
ausente ou nao comparado com a referencia, item sem evidencia,
decisao externa sem dono, auditor igual ao construtor, dado nao
gravado e relido, sem prova no lugar real, preco no site do cliente
e travessao gigante em texto visivel.
Aprovada so com zero grave, zero parcial e zero nao na matriz.
Decisao externa com dono nomeado pode restar fora do 100% interno.
Evento desconhecido ou payload malformado falha fechada.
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
    'entrega.aprovada': 'operacao-fila',
    'script.promovido': 'arquiteto',
    'tarefa.atribuida': 'operacao-fila', 'fogo.alerta': 'operacao-fila',
    'aprendizado.promovido': 'funil-oferta',
}

ACOES_QUE_EXIGEM_APROVACAO = {"gastar", "enviar_externo", "apagar",
                              "fechar_negocio"}
ARQUIVO_VAZANDO = re.compile(
    r"\b[\w-]+\.(png|jpe?g|webp|svg|gif|html|json|py|md|pdf|mp4)\b",
    re.IGNORECASE)
PLACEHOLDER = re.compile(r"\b(lorem|mock|placeholder|todo|xxx)\b",
                         re.IGNORECASE)
STATUS_VALIDOS = {"sim", "parcial", "nao", "decisao_externa"}


def _texto(valor):
    return valor.strip() if isinstance(valor, str) else ""


def _bloqueio(motivo, acao=""):
    resultado = {"decisao": "bloquear_e_acordar_dono", "emite": [],
                 "wake": True, "motivo": motivo}
    if acao:
        resultado["acao"] = acao
    return resultado


def _auditar(entrega):
    graves, leves, externas = [], [], []
    if not isinstance(entrega, dict) or not entrega:
        graves.append("entrega_ausente_sem_nada_para_auditar")
        entrega = {}
    construtor = _texto(entrega.get("construtor"))
    auditor = _texto(entrega.get("auditor"))
    if not construtor:
        graves.append("sem_construtor_nomeado")
    if not auditor:
        graves.append("sem_auditor_nomeado")
    elif construtor and auditor == construtor:
        graves.append("auditor_igual_ao_construtor")

    print_info = entrega.get("print")
    if not isinstance(print_info, dict) or print_info.get("presente") is not True:
        graves.append("sem_print_aberto_da_entrega")
    elif print_info.get("comparado_com_referencia") is not True:
        graves.append("print_nao_comparado_com_referencia")

    imagens = entrega.get("imagens")
    if entrega.get("exige_imagem") is True and not imagens:
        graves.append("entrega_exige_imagem_e_nao_tem_nenhuma")
    if imagens is not None:
        if not isinstance(imagens, list):
            graves.append("lista_de_imagens_malformada")
        else:
            for imagem in imagens:
                if not isinstance(imagem, dict) \
                        or imagem.get("carregou") is not True:
                    graves.append("imagem_quebrada_ou_nao_conferida")
                    break
            if any(isinstance(i, dict) and i.get("real") is False
                   for i in imagens):
                graves.append("imagem_nao_real_no_lugar_da_identidade")

    textos = entrega.get("textos_visiveis") or []
    if not isinstance(textos, list) \
            or any(not isinstance(t, str) for t in textos):
        graves.append("textos_visiveis_malformados")
        textos = []
    for texto in textos:
        if ARQUIVO_VAZANDO.search(texto):
            graves.append("nome_de_arquivo_vazando_na_tela")
            break
    for texto in textos:
        if PLACEHOLDER.search(texto):
            graves.append("placeholder_visivel_na_entrega")
            break
    if any("\u2014" in t for t in textos):
        graves.append("travessao_gigante_em_texto_visivel")
    if entrega.get("exemplo_marcado") is not True and any(
            "exemplo" in t.lower() for t in textos):
        graves.append("exemplo_na_tela_sem_marcacao_de_exemplo")
    if entrega.get("preco_visivel_no_site_do_cliente") is True:
        graves.append("preco_no_site_do_cliente")
    if entrega.get("dado_gravado_e_relido") is not True:
        graves.append("dado_nao_gravado_e_relido")
    if entrega.get("prova_no_lugar_real") is not True:
        graves.append("sem_prova_no_lugar_real")

    matriz = entrega.get("matriz")
    contagem = {"sim": 0, "parcial": 0, "nao": 0, "decisao_externa": 0}
    if not isinstance(matriz, list) or not matriz:
        graves.append("sem_matriz_sim_parcial_nao")
    else:
        for item in matriz:
            if not isinstance(item, dict):
                graves.append("item_da_matriz_malformado")
                continue
            status = _texto(item.get("status"))
            if status not in STATUS_VALIDOS:
                graves.append("status_fora_de_sim_parcial_nao_externa")
                continue
            contagem[status] += 1
            if status == "decisao_externa":
                if _texto(item.get("dono")):
                    externas.append({"item": _texto(item.get("item")),
                                     "dono": _texto(item.get("dono"))})
                else:
                    graves.append("decisao_externa_sem_dono")
            elif not _texto(item.get("evidencia")):
                graves.append("item_da_matriz_sem_evidencia")
    if contagem["parcial"] or contagem["nao"]:
        if entrega.get("declarou_pronto") is True:
            graves.append("parcial_ou_nao_vendido_como_pronto")
        else:
            graves.append("matriz_com_parcial_ou_nao_nao_aprova")
    if entrega.get("referencia") and not _texto(entrega.get("referencia")):
        leves.append("referencia_citada_sem_identificacao")

    graves = sorted(set(graves))
    pontos = max(0, 100 - 25 * len(graves) - 5 * len(leves))
    base = {"pontos": pontos, "matriz": contagem,
            "faltas_graves": graves, "faltas_leves": leves,
            "decisoes_externas_com_dono": externas}
    if graves:
        return dict(base,
                    decisao="reprovar_entrega_voltar_com_furos_nomeados",
                    emite=["entrega.reprovada"], wake=True,
                    dono_da_correcao=construtor or "construtor_a_nomear",
                    motivo="olho de dono reprovou, parcial nunca vira "
                           "pronto e furo grave nao passa")
    return dict(base, decisao="aprovar_entrega_com_prova",
                emite=["entrega.aprovada"], wake=False,
                motivo="matriz zerou parcial e nao, print comparado, "
                       "dado gravado e relido, prova no lugar real")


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
    if tipo == "entrega.para_auditar":
        return _auditar(payload.get("entrega", payload))
    if tipo in ("peca.exemplo_distribuida", "tarefa.atribuida"):
        return {"decisao": "registrar_exemplo_ou_tarefa", "emite": [],
                "wake": False, "motivo": "exemplo ou tarefa consumida"}
    if tipo == "peca.barrada":
        return {"decisao": "auditar_peca_barrada_com_olho_de_dono", "emite": [], "wake": True,
                "motivo": "evento do bibliotecario consumido, nao cai em sem regra"}
    return {"decisao": "sem_regra_bloquear_e_acordar_dono", "emite": [],
            "wake": True, "motivo": "evento fora da regra de dominio"}

# DESTINOS_EXTRA_ECOSSISTEMA, coordenador unifica destinos
DESTINOS.update({'reputacao.alerta': 'suporte-sucesso', 'inadimplencia.alerta': 'operacao-fila', 'renovacao.pronta': 'gestor-cliente', 'tarefa.atribuida': 'operacao-fila', 'entrega.aprovada': 'reputacao', 'fogo.alerta': 'operacao-fila', 'script.promovido': 'operacao-fila', 'agente.criado': 'operacao-fila', 'aprendizado.promovido': 'funil-oferta', 'oferta.atualizada': 'gestor-cliente', 'acesso.pendente': 'operacao-fila', 'lead.quente': 'dados-aprendizado', 'risco.cancelamento': 'dados-aprendizado', 'prova.nova': 'dados-aprendizado', 'mercado.sinal': 'funil-oferta', 'criativo.aprovado': 'gestor-trafego', 'pagamento.confirmado': 'suporte-sucesso', 'entrega.reprovada': 'operacao-fila', 'gasto.sem_conversao': 'operacao-fila', 'objecao.repetida': 'funil-oferta'})

# exemplo e tarefa consumidos sem wake
