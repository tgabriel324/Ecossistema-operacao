"""Regra de dominio do Gestor de onboarding.

Base: ~/workspace/gestor-onboarding/. Principios executaveis:
- Link guiado um passo por vez, 8 passos na peca existente,
  checklist de ativos aqui: dominio, Google, BM da Meta, pagina
  e Instagram, WhatsApp, conta de anuncio, pixel e tag.
- Acesso oficial sem senha. Senha ou codigo de verificacao
  oferecido e recusado, nunca registrado, nunca ecoado.
- Cliente continua dono do ativo, BM inclusive. Titularidade na
  Nyroh ou no Thomas reprova e pede correcao.
- Parceiro ou admin operacional e o padrao. Admin total so com
  contrato, autorizacao registrada e plano de devolucao.
- Recebido exige evidencia conferida. Sem evidencia, continua
  pendente, parcial nunca vira concluido.
- Onboarding concluido em 48h e a metrica. Passou de 48h com
  pendencia, escala com dono e proximo passo.
- Evento desconhecido ou payload malformado falha fechada.

Payload esperado em cliente.fechou (campos opcionais):
  acessos: dict ativo -> {status: pendente|recebido|recusado|
    revogado, evidencia: bool, metodo: parceiro_oficial|
    admin_operacional|admin_total|senha, dono: cliente|nyroh}
  horas_desde_fechamento, contrato (bool),
  autorizacao_registrada (bool), plano_devolucao (bool)
Qualquer chave chamada senha ou codigo_verificacao com valor
preenchido, em qualquer nivel do payload, dispara a recusa.
O valor nunca entra na decisao.
"""
DESTINOS = {'agente.solicitado': 'arquiteto', 'erro.repetido': 'arquiteto', 'entrega.para_auditar': 'auditor-guardiao', 'cliente.onboarding_concluido': 'producao-premium', 'criativo.aprovado': 'gestor-trafego', 'lead.qualificado': 'gestor-cliente', 'cliente.respondeu': 'gestor-cliente', 'cliente.fechou': 'financeiro-cobranca', 'objecao.repetida': 'funil-oferta', 'mercado.sinal': 'funil-oferta', 'site.publicado': 'reputacao', 'avaliacao.nova': 'reputacao', 'pagamento.venceu': 'financeiro-cobranca', 'pagamento.confirmado': 'suporte-sucesso', 'cliente.insatisfeito': 'suporte-sucesso', 'lead.quente': 'dados-aprendizado', 'risco.cancelamento': 'dados-aprendizado', 'prova.nova': 'dados-aprendizado', 'agente.criado': 'operacao-fila', 'entrega.reprovada': 'operacao-fila', 'gasto.sem_conversao': 'operacao-fila', 'acesso.pendente': 'operacao-fila', 'oferta.atualizada': 'gestor-cliente'}

ATIVOS_OBRIGATORIOS = (
    "dominio",
    "google",
    "bm_meta",
    "pagina_instagram",
    "whatsapp",
    "conta_anuncio",
    "pixel_tag",
)
ROTULOS = {
    "dominio": "dominio da empresa",
    "google": "Google, perfil e conta",
    "bm_meta": "BM da Meta, cliente dono",
    "pagina_instagram": "pagina e Instagram",
    "whatsapp": "WhatsApp oficial",
    "conta_anuncio": "conta de anuncio",
    "pixel_tag": "pixel, tag e codigo",
}
PRAZO_HORAS = 48.0
CHAVES_PROIBIDAS = ("senha", "password", "codigo_verificacao",
                    "codigo_de_verificacao", "token_cliente")


def _payload(evento):
    if not isinstance(evento, dict):
        return None
    payload = evento.get("payload")
    if payload is None:
        payload = {}
    return payload if isinstance(payload, dict) else None


def _chave_de_segredo(chave):
    # Variacao de nome nao vira porta: senha_cliente, senhaDaBM e
    # codigo_de_verificacao contam. Declaracao de ausencia nao
    # conta: sem_senha e nao_tem_senha sao o caminho certo.
    limpa = chave.strip().lower().replace("-", "_")
    if "sem_senha" in limpa or "nao_tem_senha" in limpa or \
            limpa.startswith(("sem_", "nao_", "nunca_")):
        return False
    if "senha" in limpa or "password" in limpa:
        return True
    if "verificacao" in limpa and "codigo" in limpa:
        return True
    return limpa in CHAVES_PROIBIDAS


def _tem_segredo(valor):
    if isinstance(valor, dict):
        for chave, item in valor.items():
            if isinstance(chave, str) and _chave_de_segredo(chave) \
                    and item not in (None, "", False):
                return True
            if _tem_segredo(item):
                return True
    elif isinstance(valor, (list, tuple)):
        return any(_tem_segredo(item) for item in valor)
    return False


def _num(payload, campo):
    valor = payload.get(campo)
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        return None
    return float(valor)


def _checklist(payload):
    acessos = payload.get("acessos")
    if not isinstance(acessos, dict):
        acessos = {}
    itens = []
    for ativo in ATIVOS_OBRIGATORIOS:
        dado = acessos.get(ativo)
        if not isinstance(dado, dict):
            dado = {}
        status = dado.get("status")
        if status not in ("pendente", "recebido", "recusado",
                          "revogado"):
            status = "pendente"
        evidencia = dado.get("evidencia") is True
        pronto = status == "recebido" and evidencia
        itens.append({
            "ativo": ativo,
            "rotulo": ROTULOS[ativo],
            "status": status,
            "evidencia_conferida": evidencia,
            "pronto": pronto,
            "metodo": dado.get("metodo") if isinstance(
                dado.get("metodo"), str) else "",
            "dono": dado.get("dono") if isinstance(
                dado.get("dono"), str) else "",
        })
    return itens


def _fechou(payload):
    if _tem_segredo(payload):
        return {"decisao": "recusar_senha_e_pedir_acesso_oficial",
                "emite": ["acesso.pendente"], "wake": True,
                "motivo": "senha e codigo de verificacao nunca "
                          "sao pedidos, aceitos ou registrados",
                "proximo_passo": "orientar acesso oficial de "
                                 "parceiro, cliente dono do ativo, "
                                 "revogavel a qualquer hora"}

    itens = _checklist(payload)

    metodo_senha = [i["ativo"] for i in itens
                    if i["metodo"].strip().lower() == "senha"]
    if metodo_senha:
        return {"decisao": "recusar_senha_e_pedir_acesso_oficial",
                "emite": ["acesso.pendente"], "wake": True,
                "ativos": metodo_senha,
                "motivo": "metodo senha recusado em qualquer ativo",
                "proximo_passo": "trocar para pedido oficial de "
                                 "parceiro em cada ativo"}

    dono_errado = [i["ativo"] for i in itens
                   if i["dono"].strip().lower() in
                   ("nyroh", "thomas", "agencia")]
    if dono_errado:
        return {"decisao": "corrigir_titularidade_cliente_dono",
                "emite": ["acesso.pendente"], "wake": True,
                "ativos": dono_errado, "checklist": itens,
                "motivo": "cliente e dono da BM e dos ativos, "
                          "Nyroh entra como parceira revogavel",
                "proximo_passo": "transferir titularidade para o "
                                 "cliente e conceder acesso de "
                                 "parceiro a Nyroh"}

    admin_total = [i["ativo"] for i in itens
                   if i["metodo"].strip().lower() == "admin_total"]
    if admin_total and not (payload.get("contrato") is True and
                            payload.get("autorizacao_registrada")
                            is True and
                            payload.get("plano_devolucao") is True):
        return {"decisao": "recusar_admin_total_sem_excecao_formal",
                "emite": ["acesso.pendente"], "wake": True,
                "ativos": admin_total, "checklist": itens,
                "motivo": "admin total nao e padrao, so excecao "
                          "com contrato, autorizacao registrada "
                          "e plano de devolucao",
                "proximo_passo": "usar parceiro ou admin "
                                 "operacional, ou formalizar a "
                                 "excecao com Thomas"}

    prontos = [i for i in itens if i["pronto"]]
    progresso = {"prontos": len(prontos),
                 "total": len(itens)}

    if len(prontos) == len(itens):
        return {"decisao": "onboarding_concluido_com_evidencia",
                "emite": ["cliente.onboarding_concluido"],
                "wake": True, "checklist": itens,
                "progresso": progresso,
                "motivo": "todos os ativos recebidos com "
                          "evidencia conferida e cliente dono",
                "proximo_passo": "liberar producao premium e "
                                 "gestor de trafego pelo nucleo"}

    recusados = [i["ativo"] for i in itens
                 if i["status"] in ("recusado", "revogado")]
    sem_evidencia = [i["ativo"] for i in itens
                     if i["status"] == "recebido"
                     and not i["evidencia_conferida"]]
    proximo = next(i for i in itens if not i["pronto"])
    horas = _num(payload, "horas_desde_fechamento")
    atrasado = horas is not None and horas > PRAZO_HORAS

    if recusados:
        decisao = "acesso_recusado_ou_revogado_escalar_com_dono"
        motivo = ("acesso recusado ou revogado nao se contorna "
                  "com senha nem conta emprestada")
        passo = ("entender motivo com o cliente e refazer o "
                 "pedido oficial, dono Thomas se travar")
    elif atrasado:
        decisao = "onboarding_atrasado_mais_de_48h_escalar"
        motivo = ("metrica e concluir em 48h, pendencia parada "
                  "acorda dono")
        passo = ("chamar cliente no passo pendente, um passo "
                 "por vez, sem burocracia enorme")
    elif sem_evidencia and len(sem_evidencia) + len(prontos) == \
            len(itens):
        decisao = "conferir_evidencia_antes_de_concluir"
        motivo = ("recebido sem evidencia conferida nao conta "
                  "como pronto, parcial nunca vira concluido")
        passo = "conferir ativo na fonte e registrar evidencia"
    else:
        decisao = "abrir_link_guiado_de_acessos"
        motivo = ("link guiado um passo por vez, acesso oficial "
                  "sem senha, cliente dono do ativo")
        passo = ("guiar o proximo passo pendente e registrar "
                 "pedido oficial com status")

    return {"decisao": decisao, "emite": ["acesso.pendente"],
            "wake": True, "checklist": itens,
            "progresso": progresso,
            "proximo_ativo": proximo["ativo"],
            "proximo_rotulo": proximo["rotulo"],
            "recusados_ou_revogados": recusados,
            "recebidos_sem_evidencia": sem_evidencia,
            "atrasado_48h": atrasado,
            "motivo": motivo, "proximo_passo": passo}


def decidir(evento):
    payload = _payload(evento)
    if payload is None:
        return {"decisao": "sem_regra_bloquear_e_acordar_dono",
                "emite": [], "wake": True,
                "motivo": "evento malformado, falha fechada"}
    if evento.get("tipo", "") == "cliente.fechou":
        return _fechou(payload)
    return {"decisao": "sem_regra_bloquear_e_acordar_dono",
            "emite": [], "wake": True,
            "motivo": "evento fora da regra de dominio"}

# DESTINOS_EXTRA_ECOSSISTEMA, coordenador unifica destinos
DESTINOS.update({'reputacao.alerta': 'suporte-sucesso', 'inadimplencia.alerta': 'operacao-fila', 'renovacao.pronta': 'gestor-cliente', 'tarefa.atribuida': 'operacao-fila', 'entrega.aprovada': 'reputacao', 'fogo.alerta': 'operacao-fila', 'script.promovido': 'operacao-fila', 'agente.criado': 'operacao-fila', 'aprendizado.promovido': 'funil-oferta', 'oferta.atualizada': 'gestor-cliente', 'acesso.pendente': 'operacao-fila', 'lead.quente': 'dados-aprendizado', 'risco.cancelamento': 'dados-aprendizado', 'prova.nova': 'dados-aprendizado', 'mercado.sinal': 'funil-oferta', 'criativo.aprovado': 'gestor-trafego', 'pagamento.confirmado': 'suporte-sucesso', 'entrega.reprovada': 'operacao-fila', 'gasto.sem_conversao': 'operacao-fila', 'objecao.repetida': 'funil-oferta'})
