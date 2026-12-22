"""Regra de dominio de Producao premium.

Gate executavel do site premio, nao texto solto:
- minimo de 12 secoes;
- foto real do cliente, nunca print, mockup ou banco de imagem
  generico. Unica excecao: zero foto provado nas fontes do cliente;
- logo real do cliente;
- nenhum preco no site do cliente;
- nada generico ou template no que o cliente ve;
- texto sem travessao gigante.

Fluxo: cliente.onboarding_concluido sem payload de entrega abre a
producao com o plano do gate. Com payload {"entrega": {...}} roda o
gate: passou, emite entrega.para_auditar para o Auditor Guardiao;
reprovou, volta para producao com a lista de faltas e acorda o dono.
Evento desconhecido e dado invalido falham fechados.
"""
REGRAS = {'cliente.onboarding_concluido': {'decisao': 'produzir_site_seo_social_com_identidade_real', 'emite': ['entrega.para_auditar'], 'wake': False}}
DESTINOS = {'agente.solicitado': 'arquiteto', 'erro.repetido': 'arquiteto', 'entrega.para_auditar': 'auditor-guardiao', 'cliente.onboarding_concluido': 'producao-premium', 'criativo.aprovado': 'gestor-trafego', 'lead.qualificado': 'gestor-cliente', 'cliente.respondeu': 'gestor-cliente', 'cliente.fechou': 'financeiro-cobranca', 'objecao.repetida': 'funil-oferta', 'mercado.sinal': 'funil-oferta', 'site.publicado': 'reputacao', 'avaliacao.nova': 'reputacao', 'pagamento.venceu': 'financeiro-cobranca', 'pagamento.confirmado': 'suporte-sucesso', 'cliente.insatisfeito': 'suporte-sucesso', 'lead.quente': 'dados-aprendizado', 'risco.cancelamento': 'dados-aprendizado', 'prova.nova': 'dados-aprendizado', 'agente.criado': 'operacao-fila', 'entrega.reprovada': 'operacao-fila', 'gasto.sem_conversao': 'operacao-fila'}

SECOES_MINIMAS = 12
FONTES_FOTO_PROIBIDAS = {"print", "screenshot", "mockup", "banco_generico",
                         "generica", "template", "ia_generica"}


def _numero(valor):
    return isinstance(valor, (int, float)) and not isinstance(valor, bool)


def avaliar_entrega(entrega):
    """Roda o gate. Retorna (faltas, detalhe). Faltas vazia e aprovado."""
    if not isinstance(entrega, dict):
        return ["entrega_nao_e_objeto"], {}
    faltas = []

    secoes = entrega.get("secoes")
    if isinstance(secoes, list):
        total_secoes = len([s for s in secoes if str(s).strip()])
    elif _numero(secoes):
        total_secoes = int(secoes)
    else:
        total_secoes = None
        faltas.append("secoes_nao_informadas")
    if total_secoes is not None and total_secoes < SECOES_MINIMAS:
        faltas.append(
            f"secoes_insuficientes_{total_secoes}_de_{SECOES_MINIMAS}")

    fotos = entrega.get("fotos_reais")
    if _numero(fotos):
        total_fotos = int(fotos)
    elif entrega.get("foto_real") is True:
        total_fotos = 1
    else:
        total_fotos = 0
    fonte_foto = str(entrega.get("fonte_foto", "")).strip().lower()
    if fonte_foto in FONTES_FOTO_PROIBIDAS:
        faltas.append(f"foto_de_fonte_proibida_{fonte_foto}")
    elif total_fotos < 1 and entrega.get("zero_foto_provado") is not True:
        faltas.append("sem_foto_real_e_sem_zero_foto_provado")

    if entrega.get("logo_real") is not True:
        faltas.append("sem_logo_real_do_cliente")
    if entrega.get("preco_no_site") is True or entrega.get("preco"):
        faltas.append("preco_no_site_do_cliente_proibido")
    if entrega.get("generico") is True or entrega.get("template") is True:
        faltas.append("peca_generica_ou_template")
    texto = entrega.get("texto", "")
    if isinstance(texto, str) and "—" in texto:
        faltas.append("travessao_gigante_no_texto")
    if entrega.get("seo_completo") is False:
        faltas.append("seo_incompleto")
    if entrega.get("geo_completo") is False:
        faltas.append("geo_incompleto")

    detalhe = {"secoes": total_secoes, "secoes_minimas": SECOES_MINIMAS,
               "fotos_reais": total_fotos, "fonte_foto": fonte_foto or None,
               "logo_real": entrega.get("logo_real") is True,
               "preco_no_site": bool(entrega.get("preco_no_site")
                                     or entrega.get("preco"))}
    return faltas, detalhe


def decidir(evento):
    regra = REGRAS.get(evento.get("tipo", ""))
    if regra is None:
        return {"decisao": "sem_regra_bloquear_e_acordar_dono",
                "emite": [], "wake": True,
                "motivo": "evento fora da regra de dominio"}
    payload = evento.get("payload") or {}
    if not isinstance(payload, dict):
        return {"decisao": "dado_invalido_bloquear_e_acordar_dono",
                "emite": [], "wake": True,
                "motivo": "payload nao e objeto"}
    if "entrega" not in payload:
        resultado = dict(regra)
        resultado["plano_gate"] = {
            "secoes_minimas": SECOES_MINIMAS,
            "exige": ["foto_real_do_cliente_ou_zero_foto_provado",
                      "logo_real_do_cliente", "sem_preco_no_site",
                      "seo_e_geo_completos", "nada_generico"],
            "publicar_exige": "aprovacao_do_auditor_guardiao"}
        return resultado
    faltas, detalhe = avaliar_entrega(payload.get("entrega"))
    if faltas:
        return {"decisao": "entrega_reprovada_no_gate_voltar_para_producao",
                "emite": [], "wake": True, "faltas": faltas,
                "detalhe": detalhe,
                "motivo": "gate do site premio reprovou, parcial nao "
                          "segue para o auditor nem para o cliente"}
    return {"decisao": "entrega_aprovada_no_gate_enviar_para_auditor",
            "emite": ["entrega.para_auditar"], "wake": False,
            "faltas": [], "detalhe": detalhe,
            "motivo": "gate passou, quem aprova a entrega e o Auditor "
                      "Guardiao com print comparado"}

# DESTINOS_EXTRA_ECOSSISTEMA, coordenador unifica destinos
DESTINOS.update({'reputacao.alerta': 'suporte-sucesso', 'inadimplencia.alerta': 'operacao-fila', 'renovacao.pronta': 'gestor-cliente', 'tarefa.atribuida': 'operacao-fila', 'entrega.aprovada': 'reputacao', 'fogo.alerta': 'operacao-fila', 'script.promovido': 'operacao-fila', 'agente.criado': 'operacao-fila', 'aprendizado.promovido': 'funil-oferta', 'oferta.atualizada': 'gestor-cliente', 'acesso.pendente': 'operacao-fila', 'lead.quente': 'dados-aprendizado', 'risco.cancelamento': 'dados-aprendizado', 'prova.nova': 'dados-aprendizado', 'mercado.sinal': 'funil-oferta', 'criativo.aprovado': 'gestor-trafego', 'pagamento.confirmado': 'suporte-sucesso', 'entrega.reprovada': 'operacao-fila', 'gasto.sem_conversao': 'operacao-fila', 'objecao.repetida': 'funil-oferta'})
