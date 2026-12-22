"""Regra de dominio de Funil e oferta.

Base: Vektor como cerebro de trabalho, benchmarking em camadas
com capa real, boilerplate vencedor Nyroh e guardiao da base boa.
Principios executaveis:
- Objecao repetida vira copy e script so com repeticao de
  verdade, 3 ou mais. Um caso isolado se registra e observa,
  nao muda a oferta por ansiedade.
- Copy responde a objecao com mecanismo e escopo, nunca com
  promessa garantida, numero inventado, depoimento inventado ou
  prova que nao existe. Sem prova, declara lacuna.
- Preco nao baixa por copy. Objecao de preco vira copy de valor
  e escopo, mudanca de preco e decisao do Thomas.
- Benchmarking em camadas com capa real por no: anuncio, pagina,
  oferta e prova. Sem capa real, nome de arquivo vazando ou
  camada invisivel, benchmarking fica incompleto e nenhum
  criativo e aprovado em cima dele. Parcial nunca vira pronto.
- Claim garantido reprova na hora.
- Evento desconhecido ou payload malformado falha fechada.

Payload esperado (campos opcionais, ausencia vira lacuna):
  objecao.repetida: objecao, repeticoes, nicho, etapa_funil,
    prova_disponivel (bool)
  mercado.sinal: nicho, concorrentes, lista de {nome, capa_url,
    capa_real (bool), camadas: {anuncio, pagina, oferta, prova}},
    angulo, copy_proposta
"""
import unicodedata

DESTINOS = {'agente.solicitado': 'arquiteto', 'erro.repetido': 'arquiteto', 'entrega.para_auditar': 'auditor-guardiao', 'cliente.onboarding_concluido': 'producao-premium', 'criativo.aprovado': 'gestor-trafego', 'lead.qualificado': 'gestor-cliente', 'cliente.respondeu': 'gestor-cliente', 'cliente.fechou': 'financeiro-cobranca', 'objecao.repetida': 'funil-oferta', 'mercado.sinal': 'funil-oferta', 'site.publicado': 'reputacao', 'avaliacao.nova': 'reputacao', 'pagamento.venceu': 'financeiro-cobranca', 'pagamento.confirmado': 'suporte-sucesso', 'cliente.insatisfeito': 'suporte-sucesso', 'lead.quente': 'dados-aprendizado', 'risco.cancelamento': 'dados-aprendizado', 'prova.nova': 'dados-aprendizado', 'agente.criado': 'operacao-fila', 'entrega.reprovada': 'operacao-fila', 'gasto.sem_conversao': 'operacao-fila', 'acesso.pendente': 'operacao-fila', 'oferta.atualizada': 'gestor-cliente'}

REPETICOES_MINIMAS = 3
CAMADAS_OBRIGATORIAS = ("anuncio", "pagina", "oferta", "prova")
CLAIMS_PROIBIDOS = ("primeiro lugar garantido", "resultado garantido",
                    "garantimos clientes", "nota garantida",
                    "avaliacao garantida", "citacao garantida",
                    "100% garantido", "sem risco nenhum")

RESPOSTAS = (
    ("preco", ("caro", "preco", "valor", "sem dinheiro",
               "desconto"),
     "Mostrar escopo fechado e o que sai se tirar peca, sem "
     "baixar preco por copy",
     "O valor e fechado porque o escopo e fechado, site, SEO, "
     "redes, anuncio e CRM trabalhando juntos, sem fidelidade "
     "minima. Se nao fizer sentido, voce sai, sem multa "
     "escondida."),
    ("tempo", ("tempo", "corrido", "sem tempo"),
     "Mostrar que a operacao roda sem o dono virar operador",
     "Voce aprova o importante e ve o numero, a operacao roda "
     "do nosso lado e so te chama em lead quente, preco e "
     "objecao."),
    ("confianca", ("confio", "golpe", "ja paguei", "decepcao"),
     "Prova real e contrato claro antes de promessa",
     "Sem promessa magica, contrato claro, numero na mesa toda "
     "semana e voce dono dos seus ativos, podendo revogar "
     "acesso quando quiser."),
    ("ja_tem", ("ja tenho", "ja faco", "meu sobrinho", "agencia"),
     "Comparar sistema conectado com peca solta",
     "Peca solta nao conversa, aqui anuncio, pagina, conversa "
     "e CRM sao um sistema so, medido no mesmo lugar, para "
     "saber o que vira cliente."),
    ("pensar", ("pensar", "analisar", "depois"),
     "Resumo curto e prazo dele respeitado",
     "Pensa com calma, te deixo o resumo curto do que entra e "
     "do valor, e volto no prazo que voce pedir."),
)


def _payload(evento):
    if not isinstance(evento, dict):
        return None
    payload = evento.get("payload")
    if payload is None:
        payload = {}
    return payload if isinstance(payload, dict) else None


def _normalizar(valor):
    if not isinstance(valor, str):
        return ""
    sem_acento = unicodedata.normalize("NFKD", valor)
    sem_acento = "".join(c for c in sem_acento
                         if not unicodedata.combining(c))
    return sem_acento.strip().lower()


def _num(payload, campo):
    valor = payload.get(campo)
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        return None
    return float(valor)


def _claim_proibido(texto):
    limpo = _normalizar(texto)
    return [c for c in CLAIMS_PROIBIDOS if c in limpo]


def _objecao(payload):
    texto = payload.get("objecao")
    limpo = _normalizar(texto)
    repeticoes = _num(payload, "repeticoes")
    if not limpo:
        return {"decisao": "objecao_sem_texto_bloquear_sem_inventar",
                "emite": [], "wake": True,
                "motivo": "objecao sem texto real nao vira copy, "
                          "seria inventar fala de cliente",
                "proximo_passo": "trazer objecao exata registrada "
                                 "na conversa, com contagem"}
    if repeticoes is None or repeticoes < REPETICOES_MINIMAS:
        return {"decisao": "registrar_objecao_e_observar",
                "emite": [], "wake": False,
                "repeticoes": int(repeticoes or 0),
                "motivo": "menos de 3 repeticoes nao muda copy "
                          "nem oferta, um caso nao e padrao",
                "proximo_passo": "contar repeticao por nicho e "
                                 "etapa, voltar com 3 ou mais"}
    classe = "geral"
    angulo = "Responder a duvida mostrada com mecanismo e escopo"
    script = ("Te mostro com calma o que entra, o que nao entra "
              "e o numero que a gente acompanha, sem promessa "
              "magica.")
    for nome, termos, ang, scr in RESPOSTAS:
        if any(termo in limpo for termo in termos):
            classe, angulo, script = nome, ang, scr
            break
    lacunas = []
    if payload.get("prova_disponivel") is not True:
        lacunas.append("prova_real_para_esta_objecao")
    resultado = {
        "decisao": "atualizar_copy_e_script_da_objecao",
        "emite": ["oferta.atualizada"], "wake": False,
        "classe_objecao": classe,
        "repeticoes": int(repeticoes),
        "nicho": payload.get("nicho") if isinstance(
            payload.get("nicho"), str) else "",
        "etapa_funil": payload.get("etapa_funil") if isinstance(
            payload.get("etapa_funil"), str) else "",
        "angulo_copy": angulo,
        "script_resposta": script,
        "onde_entra": "pagina, proposta e script do gestor de "
                      "cliente, mesma resposta em todo canal",
        "lacunas": lacunas,
        "motivo": "objecao repetida de verdade vira copy, "
                  "script e teste, nao opiniao solta",
        "proximo_passo": "auditor diferente confere copy sem "
                         "claim garantido antes de publicar",
        "teste_ab": {"hipotese": "responder esta objecao antes "
                                 "do preco aumenta call marcada",
                     "metrica": "conversao por etapa do funil"},
    }
    if classe == "preco":
        resultado["preco"] = ("nao baixar por copy, mudanca de "
                              "preco exige sim do Thomas")
        resultado["exige_aprovacao_thomas_para_preco"] = True
    if lacunas:
        resultado["prova"] = ("nao inventar depoimento, numero "
                              "ou prova, coletar prova real")
    return resultado


def _capa_real(concorrente):
    if concorrente.get("capa_real") is not True:
        return False
    url = concorrente.get("capa_url")
    if not isinstance(url, str) or not url.strip():
        return False
    limpa = url.strip().lower()
    if not limpa.startswith(("http://", "https://", "/")):
        return False
    nome = limpa.rsplit("/", 1)[-1]
    if nome in ("", "capa.png", "imagem.png", "foto.png",
                "placeholder.png", "mockup.png"):
        return False
    return True


def _mercado(payload):
    claims = _claim_proibido(payload.get("copy_proposta"))
    if claims:
        return {"decisao": "reprovar_copy_com_claim_garantido",
                "emite": [], "wake": True, "claims": claims,
                "motivo": "nunca prometer primeiro lugar, nota, "
                          "avaliacao, citacao em IA ou resultado "
                          "garantido",
                "proximo_passo": "reescrever com mecanismo, "
                                 "escopo e prova real"}
    concorrentes = payload.get("concorrentes")
    if not isinstance(concorrentes, list) or not concorrentes:
        return {"decisao": "benchmarking_sem_concorrente_nao_aprova",
                "emite": [], "wake": False,
                "motivo": "sem concorrente real nao existe "
                          "benchmarking, so opiniao",
                "faltando": ["concorrentes_reais_com_capa"],
                "proximo_passo": "coletar concorrentes do nicho "
                                 "com capa real por no"}
    avaliados = []
    incompletos = []
    for item in concorrentes:
        if not isinstance(item, dict):
            incompletos.append("concorrente_malformado")
            continue
        nome = item.get("nome") if isinstance(
            item.get("nome"), str) else ""
        camadas = item.get("camadas")
        if not isinstance(camadas, dict):
            camadas = {}
        faltam_camadas = [c for c in CAMADAS_OBRIGATORIAS
                          if not camadas.get(c)]
        capa = _capa_real(item)
        completo = bool(nome.strip()) and capa and not faltam_camadas
        avaliados.append({"nome": nome, "capa_real": capa,
                          "camadas_presentes": [
                              c for c in CAMADAS_OBRIGATORIAS
                              if camadas.get(c)],
                          "camadas_faltando": faltam_camadas,
                          "completo": completo})
        if not completo:
            incompletos.append(nome or "sem_nome")
    completos = [a for a in avaliados if a["completo"]]
    if not completos:
        return {"decisao": "benchmarking_incompleto_sem_capa_ou_camada",
                "emite": [], "wake": True,
                "concorrentes": avaliados,
                "incompletos": incompletos,
                "motivo": "capa real e camadas anuncio, pagina, "
                          "oferta e prova sao obrigatorias, nome "
                          "de arquivo vazando e camada invisivel "
                          "reprovam",
                "proximo_passo": "completar capa real e camadas "
                                 "antes de aprovar criativo"}
    angulo = payload.get("angulo")
    if not isinstance(angulo, str) or not angulo.strip():
        return {"decisao": "benchmarking_pronto_falta_angulo",
                "emite": [], "wake": False,
                "concorrentes": avaliados,
                "completos": len(completos),
                "motivo": "benchmarking em camadas pronto, mas "
                          "criativo sem angulo proprio copia "
                          "concorrente",
                "proximo_passo": "definir angulo diverso real do "
                                 "nicho antes de aprovar criativo"}
    return {"decisao": "montar_benchmarking_em_camadas",
            "emite": ["criativo.aprovado"], "wake": False,
            "concorrentes": avaliados,
            "completos": len(completos),
            "incompletos": incompletos,
            "angulo": angulo.strip(),
            "camadas": list(CAMADAS_OBRIGATORIAS),
            "motivo": "benchmarking com capa real e camadas "
                      "navegaveis, angulo proprio definido",
            "proximo_passo": "gestor de trafego testa com teto "
                             "e aprovacao do Thomas para gastar"}


def decidir(evento):
    payload = _payload(evento)
    if payload is None:
        return {"decisao": "sem_regra_bloquear_e_acordar_dono",
                "emite": [], "wake": True,
                "motivo": "evento malformado, falha fechada"}
    tipo = evento.get("tipo", "")
    if tipo == "objecao.repetida":
        return _objecao(payload)
    if tipo == "mercado.sinal":
        return _mercado(payload)
    return {"decisao": "sem_regra_bloquear_e_acordar_dono",
            "emite": [], "wake": True,
            "motivo": "evento fora da regra de dominio"}

# DESTINOS_EXTRA_ECOSSISTEMA, coordenador unifica destinos
DESTINOS.update({'reputacao.alerta': 'suporte-sucesso', 'inadimplencia.alerta': 'operacao-fila', 'renovacao.pronta': 'gestor-cliente', 'tarefa.atribuida': 'operacao-fila', 'entrega.aprovada': 'reputacao', 'fogo.alerta': 'operacao-fila', 'script.promovido': 'operacao-fila', 'agente.criado': 'operacao-fila', 'aprendizado.promovido': 'funil-oferta', 'oferta.atualizada': 'gestor-cliente', 'acesso.pendente': 'operacao-fila', 'lead.quente': 'dados-aprendizado', 'risco.cancelamento': 'dados-aprendizado', 'prova.nova': 'dados-aprendizado', 'mercado.sinal': 'funil-oferta', 'criativo.aprovado': 'gestor-trafego', 'pagamento.confirmado': 'suporte-sucesso', 'entrega.reprovada': 'operacao-fila', 'gasto.sem_conversao': 'operacao-fila', 'objecao.repetida': 'funil-oferta'})
