"""Regra de dominio do Gestor de cliente.

Base: ~/workspace/custom-skills/gestor-cliente-cerebro/ e
~/workspace/gestor-cliente/. Principios executaveis:
- Classifica o sinal real da conversa: preco, caro, vou pensar,
  objecao, aceite, como funciona, sem interesse, pergunta se e
  humano. Resumo nunca vira citacao, texto do cliente entra como
  veio no payload e nao e reescrito como fala dele.
- Prepara rascunho personalizado e nunca envia: toda decisao
  carrega enviar=False e exige_aprovacao_para_enviar=True. Enviar
  externo, dar desconto e fechar negocio sao do Thomas.
- Gestor digital honesto, nunca afirma ser humano.
- Follow-up pelo sinal, com respiro, sem cobranca. Depois das
  20h30 agenda para o dia seguinte. Janela de 24h fechada vira
  lista de ligacao do Thomas, sem texto livre fora da janela.
- Quente de preco, caro ou vou pensar sai do texto para audio
  curto do Thomas convidando para call de 10 minutos com dois
  horarios, padrao aprovado por Thomas.
- Objecao repetida 3 vezes ou mais emite objecao.repetida para
  funil e oferta transformar em copy.
- Sem consentimento nao aborda. Sem interesse encerra e respeita.
- Evento desconhecido ou payload malformado falha fechada.

Payload esperado (campos opcionais, ausencia vira lacuna):
  lead.qualificado: nome, empresa, sinal, consentimento (bool),
    horas_desde_ultima_mensagem, hora_atual (0 a 23.99)
  cliente.respondeu: texto, nome, empresa, repeticoes_objecao,
    horas_desde_ultima_mensagem, hora_atual
"""
import unicodedata

DESTINOS = {'agente.solicitado': 'arquiteto', 'erro.repetido': 'arquiteto', 'entrega.para_auditar': 'auditor-guardiao', 'cliente.onboarding_concluido': 'producao-premium', 'criativo.aprovado': 'gestor-trafego', 'lead.qualificado': 'gestor-cliente', 'cliente.respondeu': 'gestor-cliente', 'cliente.fechou': 'financeiro-cobranca', 'objecao.repetida': 'funil-oferta', 'mercado.sinal': 'funil-oferta', 'site.publicado': 'reputacao', 'avaliacao.nova': 'reputacao', 'pagamento.venceu': 'financeiro-cobranca', 'pagamento.confirmado': 'suporte-sucesso', 'cliente.insatisfeito': 'suporte-sucesso', 'lead.quente': 'dados-aprendizado', 'risco.cancelamento': 'dados-aprendizado', 'prova.nova': 'dados-aprendizado', 'agente.criado': 'operacao-fila', 'entrega.reprovada': 'operacao-fila', 'gasto.sem_conversao': 'operacao-fila', 'acesso.pendente': 'operacao-fila', 'oferta.atualizada': 'gestor-cliente'}

REPETICOES_PARA_FUNIL = 3
HORA_LIMITE_ENVIO = 20.5
JANELA_HORAS = 24.0

SINAIS = (
    ("sem_interesse", ("nao quero", "nao tenho interesse",
                       "para de mandar", "pare de mandar",
                       "remover meu numero", "sair da lista",
                       "nao me chama")),
    ("humano", ("voce e robo", "voce e um robo", "e humano",
                "falar com uma pessoa", "falar com humano",
                "atendimento humano")),
    ("aceite", ("quero fechar", "vamos fechar", "fechou",
                "aceito", "manda a proposta", "manda proposta",
                "quero comecar", "pode mandar o contrato")),
    ("desconto", ("desconto", "faz por menos", "abaixa o preco",
                  "mais barato")),
    ("caro", ("muito caro", "ta caro", "esta caro", "caro demais",
              "sem dinheiro", "nao tenho esse valor")),
    ("preco", ("quanto custa", "qual o preco", "qual o valor",
               "quanto e", "preco", "valor mensal")),
    ("vou_pensar", ("vou pensar", "preciso pensar",
                    "vou analisar", "depois eu vejo",
                    "me chama depois", "mais tarde")),
    ("como_funciona", ("como funciona", "como melhorar",
                       "como voces fazem", "o que esta incluso",
                       "o que inclui")),
    ("objecao", ("ja tenho", "ja faco", "nao confio",
                 "nao tenho tempo", "meu socio", "minha esposa",
                 "meu marido", "agora nao", "sem tempo")),
)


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


def _normalizar(valor):
    if not isinstance(valor, str):
        return ""
    sem_acento = unicodedata.normalize("NFKD", valor)
    sem_acento = "".join(c for c in sem_acento
                         if not unicodedata.combining(c))
    return sem_acento.strip().lower()


def classificar(texto):
    limpo = _normalizar(texto)
    if not limpo:
        return "sem_texto"
    for sinal, termos in SINAIS:
        if any(termo in limpo for termo in termos):
            return sinal
    return "conversa_aberta"


def _base(sinal, decisao, emite, wake, motivo, proximo_passo,
          rascunho=None, extra=None):
    resultado = {"decisao": decisao, "emite": emite, "wake": wake,
                 "sinal": sinal, "enviar": False,
                 "exige_aprovacao_para_enviar": True,
                 "motivo": motivo, "proximo_passo": proximo_passo}
    if rascunho is not None:
        resultado["rascunho"] = rascunho
    if extra:
        resultado.update(extra)
    return resultado


def _nome_empresa(payload):
    nome = payload.get("nome") if isinstance(
        payload.get("nome"), str) else ""
    empresa = payload.get("empresa") if isinstance(
        payload.get("empresa"), str) else ""
    return nome.strip(), empresa.strip()


def _saudacao(nome):
    return f"Ola, {nome}. " if nome else "Ola. "


def _fora_de_hora(payload):
    hora = _num(payload, "hora_atual")
    return hora is not None and (hora >= HORA_LIMITE_ENVIO or hora < 8)


def _janela_fechada(payload):
    horas = _num(payload, "horas_desde_ultima_mensagem")
    return horas is not None and horas > JANELA_HORAS


def _lead(payload):
    nome, empresa = _nome_empresa(payload)
    if payload.get("consentimento") is False:
        return _base("sem_consentimento",
                     "nao_abordar_sem_consentimento", [], True,
                     "sem consentimento registrado nao existe "
                     "abordagem, nem rascunho para envio",
                     "registrar lacuna de consentimento e nao "
                     "abordar")
    if _janela_fechada(payload):
        return _base("janela_fechada",
                     "janela_fechada_lista_de_ligacao_thomas",
                     ["lead.quente"], True,
                     "passou de 24h da ultima mensagem do cliente, "
                     "texto livre fora da janela nao sai",
                     "Thomas liga com contexto, ou template "
                     "aprovado por ele")
    faltando = [c for c, v in (("nome", nome), ("empresa", empresa))
                if not v]
    sinal_real = payload.get("sinal") if isinstance(
        payload.get("sinal"), str) else ""
    rascunho = (_saudacao(nome) +
                "Sou o gestor digital da operacao do Thomas, "
                "supervisionado por ele. ")
    if empresa and sinal_real:
        rascunho += (f"Vi {sinal_real.strip()} na {empresa} e "
                     "preparei um caminho curto para transformar "
                     "isso em cliente. Posso te mostrar em 10 "
                     "minutos?")
    elif empresa:
        rascunho += (f"Preparei um caminho curto para a {empresa} "
                     "receber mais cliente pelo Google e pelas "
                     "redes. Posso te mostrar em 10 minutos?")
    else:
        rascunho += ("Preparei um caminho curto para voce receber "
                     "mais cliente. Posso te mostrar em 10 "
                     "minutos?")
    decisao = "preparar_primeira_resposta_rascunho"
    if _fora_de_hora(payload):
        decisao = "rascunho_pronto_agendar_proximo_dia_util"
    return _base("lead_qualificado", decisao, ["lead.quente"], True,
                 "primeira resposta em ate 5 minutos em horario "
                 "comercial, rascunho aguardando aprovacao",
                 "Thomas aprova texto exato, destinatario e "
                 "horario antes de enviar",
                 rascunho=rascunho,
                 extra={"faltando_personalizacao": faltando})


def _respondeu(payload):
    nome, empresa = _nome_empresa(payload)
    texto = payload.get("texto")
    sinal = classificar(texto)
    repeticoes = _num(payload, "repeticoes_objecao") or 0
    emite_funil = (["objecao.repetida"]
                   if repeticoes >= REPETICOES_PARA_FUNIL else [])

    if sinal == "sem_texto":
        return _base(sinal, "sem_texto_pedir_contexto_sem_inventar",
                     [], True,
                     "resposta sem texto nao se classifica e nao "
                     "se inventa fala de cliente",
                     "ler a conversa real na fonte antes de "
                     "preparar qualquer rascunho")
    if sinal == "sem_interesse":
        return _base(sinal, "encerrar_respeitando_sem_interesse",
                     [], False,
                     "sem interesse encerra, insistir queima a "
                     "marca e o numero",
                     "registrar opt-out no CRM e nao abordar de "
                     "novo sem ele chamar",
                     rascunho=_saudacao(nome) +
                     "Entendido, obrigado pelo retorno. Nao te "
                     "chamo mais por aqui. Se um dia precisar, "
                     "estou a disposicao.")
    if _janela_fechada(payload) and sinal != "aceite":
        return _base(sinal, "janela_fechada_lista_de_ligacao_thomas",
                     ["lead.quente"] + emite_funil, True,
                     "janela de 24h fechada, follow-up por texto "
                     "livre nao sai",
                     "Thomas liga com o sinal classificado e o "
                     "contexto da conversa")
    if sinal == "humano":
        return _base(sinal, "responder_verdade_gestor_digital",
                     [], True,
                     "gestor digital honesto, nunca afirma ser "
                     "humano",
                     "oferecer Thomas e seguir ajudando",
                     rascunho=_saudacao(nome) +
                     "Sou o gestor digital da operacao do Thomas, "
                     "trabalho supervisionado por ele e consigo "
                     "adiantar quase tudo por aqui. Se preferir, "
                     "chamo o Thomas para falar com voce.")
    if sinal == "aceite":
        return _base(sinal, "preparar_fechamento_para_thomas",
                     [], True,
                     "aceite nao fecha sozinho, fechar negocio "
                     "exige sim especifico do Thomas",
                     "Thomas confirma escopo, valor e contrato "
                     "antes de emitir cliente.fechou",
                     rascunho=_saudacao(nome) +
                     "Otimo. Vou deixar tudo pronto com o Thomas "
                     "para confirmar escopo e valor com voce e "
                     "comecarmos sem enrolacao.",
                     extra={"exige_aprovacao_thomas": True})
    if sinal == "desconto":
        return _base(sinal, "desconto_so_com_thomas",
                     emite_funil, True,
                     "desconto, preco fora do padrao e prazo sao "
                     "decisao do Thomas, nunca do gestor",
                     "levar pedido exato ao Thomas, sem prometer "
                     "nada ao cliente",
                     rascunho=_saudacao(nome) +
                     "Entendi. Valor e condicao quem confirma e o "
                     "Thomas, vou levar seu pedido para ele e te "
                     "trago a resposta certa, sem promessa no "
                     "escuro.",
                     extra={"exige_aprovacao_thomas": True})
    if sinal in ("preco", "caro"):
        return _base(sinal, "quente_de_preco_audio_thomas_call_10min",
                     emite_funil, True,
                     "quente de preco sai do texto para audio "
                     "curto do Thomas com nome, empresa e sinal",
                     "Thomas grava audio convidando para call de "
                     "10 minutos com dois horarios",
                     rascunho=_saudacao(nome) +
                     "Boa pergunta. Para nao te passar numero "
                     "solto sem contexto, o Thomas te explica em "
                     "10 minutos o que entra, o que nao entra e "
                     "o valor fechado. Qual horario fica melhor "
                     "para voce?",
                     extra={"formato": "audio_thomas",
                            "empresa": empresa})
    if sinal == "vou_pensar":
        decisao = "followup_leve_com_respiro_sem_cobranca"
        if _fora_de_hora(payload):
            decisao = "followup_agendado_proximo_dia_util"
        return _base(sinal, decisao, emite_funil, False,
                     "follow-up pelo sinal, leve, sem cobranca, "
                     "respeitando o mais tarde dele",
                     "agendar retorno no prazo que ele pediu, "
                     "sem passar de 24h da ultima mensagem dele",
                     rascunho=_saudacao(nome) +
                     "Perfeito, pensa com calma. Se ajudar, te "
                     "mando um resumo curto do que entra e do "
                     "valor, para voce decidir sem pressao.")
    if sinal == "como_funciona":
        return _base(sinal, "explicar_como_funciona_sem_promessa",
                     emite_funil, True,
                     "explicar mecanismo sem prometer primeiro "
                     "lugar, nota ou citacao em IA",
                     "responder a duvida mostrada e convidar "
                     "para call curta",
                     rascunho=_saudacao(nome) +
                     "Funciona assim, a gente arruma sua presenca "
                     "para o Google confiar e indicar, site com "
                     "SEO, Google Meu Negocio, redes e anuncio "
                     "com tracking, tudo medido no CRM. Sem "
                     "promessa magica, com numero na mesa. Te "
                     "mostro em 10 minutos?")
    if sinal == "objecao":
        return _base(sinal, "responder_objecao_com_fato_e_prova",
                     emite_funil, True,
                     "objecao se responde com fato conferido e "
                     "prova quando existe, nunca com pressao",
                     "preparar resposta a duvida mostrada e "
                     "registrar objecao para funil e oferta",
                     rascunho=_saudacao(nome) +
                     "Faz sentido sua duvida. Posso te mostrar "
                     "com calma o que muda na pratica para a "
                     + (empresa or "sua empresa") +
                     ", sem compromisso, e voce decide com o "
                     "numero na frente?")
    return _base(sinal, "classificar_sinal_e_preparar_followup",
                 emite_funil, True,
                 "conversa aberta, responder a duvida mostrada "
                 "sem inventar fato",
                 "ler ficha viva e ultima conversa antes de "
                 "aprovar o rascunho",
                 rascunho=_saudacao(nome) +
                 "Recebido. Vou conferir com calma e ja te "
                 "trago a resposta certa.")


def decidir(evento):
    payload = _payload(evento)
    if payload is None:
        return {"decisao": "sem_regra_bloquear_e_acordar_dono",
                "emite": [], "wake": True, "enviar": False,
                "motivo": "evento malformado, falha fechada"}
    tipo = evento.get("tipo", "")
    if tipo == "lead.qualificado":
        return _lead(payload)
    if tipo == "cliente.respondeu":
        return _respondeu(payload)
    return {"decisao": "sem_regra_bloquear_e_acordar_dono",
            "emite": [], "wake": True, "enviar": False,
            "motivo": "evento fora da regra de dominio"}

# DESTINOS_EXTRA_ECOSSISTEMA, coordenador unifica destinos
DESTINOS.update({'reputacao.alerta': 'suporte-sucesso', 'inadimplencia.alerta': 'operacao-fila', 'renovacao.pronta': 'gestor-cliente', 'tarefa.atribuida': 'operacao-fila', 'entrega.aprovada': 'reputacao', 'fogo.alerta': 'operacao-fila', 'script.promovido': 'operacao-fila', 'agente.criado': 'operacao-fila', 'aprendizado.promovido': 'funil-oferta', 'oferta.atualizada': 'gestor-cliente', 'acesso.pendente': 'operacao-fila', 'lead.quente': 'dados-aprendizado', 'risco.cancelamento': 'dados-aprendizado', 'prova.nova': 'dados-aprendizado', 'mercado.sinal': 'funil-oferta', 'criativo.aprovado': 'gestor-trafego', 'pagamento.confirmado': 'suporte-sucesso', 'entrega.reprovada': 'operacao-fila', 'gasto.sem_conversao': 'operacao-fila', 'objecao.repetida': 'funil-oferta'})
