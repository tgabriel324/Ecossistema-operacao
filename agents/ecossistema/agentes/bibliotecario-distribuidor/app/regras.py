"""Regra de dominio do Bibliotecario distribuidor de pecas.

Noite organiza o boilerplate, script vigia e classifica, este
agente julga conflito e risco, arquiteto instala em candidato,
Guardiao aprova com teste, print, dado relido e auditor diferente,
rollback guarda a versao anterior. Distribuicao comum nao acorda
agente. Wake so em conflito, risco alto, peca sem destino ou peca
barrada. Evento desconhecido falha fechada.
"""
import distribuidor
import re
from datetime import datetime, timezone

DESTINOS = {
    "peca.distribuida": "operacao-fila",
    "peca.exemplo_distribuida": "operacao-fila",
    "peca.barrada": "auditor-guardiao",
    "peca.conflito": "bibliotecario-distribuidor",
    "tarefa.atribuida": "operacao-fila",
    "boilerplate.atualizado": "bibliotecario-distribuidor",
    "peca.nova": "bibliotecario-distribuidor",
    "distribuicao.rollback": "operacao-fila",
    "entrega.aprovada": "operacao-fila",
    "entrega.reprovada": "operacao-fila",
    "tarefa.atribuida": "operacao-fila",
    "fogo.alerta": "operacao-fila",
    "script.promovido": "arquiteto",
    "agente.criado": "operacao-fila",
    "aprendizado.promovido": "funil-oferta",
    "oferta.atualizada": "gestor-cliente",
    "acesso.pendente": "operacao-fila",
    "lead.quente": "dados-aprendizado",
    "risco.cancelamento": "dados-aprendizado",
    "prova.nova": "dados-aprendizado",
    "mercado.sinal": "funil-oferta",
    "criativo.aprovado": "gestor-trafego",
    "pagamento.confirmado": "suporte-sucesso",
    "gasto.sem_conversao": "operacao-fila",
    "objecao.repetida": "funil-oferta",
    "reputacao.alerta": "suporte-sucesso",
    "inadimplencia.alerta": "operacao-fila",
    "renovacao.pronta": "gestor-cliente",
}
ACOES_QUE_EXIGEM_APROVACAO = {"gastar", "enviar_externo", "apagar",
                              "fechar_negocio"}


def _bloqueio(motivo, acao=""):
    resultado = {"decisao": "bloquear_e_acordar_dono", "emite": [],
                 "wake": True, "motivo": motivo}
    if acao:
        resultado["acao"] = acao
    return resultado


def _peca_nova(payload):
    manifesto = payload.get("manifesto") or payload
    if not isinstance(manifesto, dict):
        return {"decisao": "julgar_destino_da_peca",
                "emite": ["peca.conflito"], "wake": True,
                "risco": "alto", "motivo": "manifesto malformado"}
    for campo, chave in (("peca_id", "id"), ("id", "id"),
                         ("versao", "versao"), ("hash", "hash_conteudo"),
                         ("hash_conteudo", "hash_conteudo"),
                         ("titulo", "titulo"), ("conteudo", "conteudo"),
                         ("destinos", "destinos"), ("risco", "risco"),
                         ("exemplo", "exemplo"),
                         ("construtor", "construtor"),
                         ("auditor", "auditor")):
        if campo in payload and payload.get(campo) != manifesto.get(chave):
            return {"decisao": "julgar_conflito_de_versao",
                    "emite": ["peca.conflito"], "wake": True,
                    "risco": "alto",
                    "motivo": "payload diverge do manifesto"}
    titulo = str(manifesto.get("titulo", ""))
    conteudo = str(manifesto.get("conteudo", ""))
    classe = distribuidor.classificar(titulo, conteudo)
    destinos_brutos = manifesto.get("destinos")
    if "destinos" in manifesto and (not destinos_brutos or
            not isinstance(
            destinos_brutos, list) or any(
            not isinstance(d, str) or
            d not in distribuidor.AGENTES_CONHECIDOS
            for d in destinos_brutos)):
        return {"decisao": "julgar_destino_da_peca",
                "emite": ["peca.conflito"], "wake": True,
                "risco": "alto",
                "motivo": "destinos malformados, falha fechada"}
    destinos = [d for d in (destinos_brutos or classe["destinos"])
                if d in distribuidor.AGENTES_CONHECIDOS]
    risco, _c = distribuidor.risco_final(manifesto)
    if not destinos:
        return {"decisao": "julgar_destino_da_peca", "emite": ["peca.conflito"],
                "wake": True, "risco": risco,
                "motivo": "peca sem agente destino conhecido, "
                          "bibliotecario julga antes de distribuir"}
    if risco == "alto" and not payload.get("aprovacao_id"):
        return {"decisao": "barrar_risco_alto_sem_sim_do_thomas",
                "emite": ["peca.barrada"], "wake": True, "risco": risco,
                "destinos": destinos,
                "motivo": "risco alto exige aprovacao registrada no "
                          "nucleo vinculada a peca, versao e hash"}
    if payload.get("conflito"):
        return {"decisao": "julgar_conflito_de_versao",
                "emite": ["peca.conflito"], "wake": True, "risco": risco,
                "destinos": destinos,
                "motivo": "mesma peca e versao com conteudo diferente"}
    return {"decisao": "distribuir_para_candidato_com_guardiao",
            "emite": ["peca.distribuida"], "wake": False, "risco": risco,
            "destinos": destinos,
            "plano": ["arquiteto instala em candidato separado",
                      "Guardiao confere teste, print e dado relido",
                      "auditor diferente do construtor aprova",
                      "ponteiro de versao promove, anterior guardada",
                      "rollback pronto se piorar"],
            "motivo": "distribuicao comum por script, sem wake"}


def decidir(evento):
    if not isinstance(evento, dict):
        return _bloqueio("evento malformado, nao e objeto")
    payload = evento.get("payload") or {}
    if not isinstance(payload, dict):
        return _bloqueio("payload malformado, nao e objeto")
    # Acao em qualquer chave recursiva falha fechada: payload,
    # manifesto, topo do evento, pedido, instrucao, comando.
    def _acoes(valor, chave=""):
        achadas = []
        chave_camel = re.sub(r"(?<=[a-z])(?=[A-Z])", "_", str(chave))
        chave_camel = re.sub(r"\d+", "", chave_camel)
        chave_norm = distribuidor._norm_fechado(
            chave_camel).replace("-", "_")
        tokens = {re.sub(r"i+$", "", t) if t not in ("missao","missoes") else t for t in
                  chave_norm.replace("-", "_").split("_")}
        chaves_acao = {"acao", "action", "operacao", "comando",
                       "instrucao", "instrucoes", "executar", "ordem",
                       "task", "job", "request", "fazer", "tarefa", "tarefas", "missao", "missoes", "faca", "acoes", "comandos", "operacoes", "ordens", "exec", "executar", "actions", "commands", "instructions", "tasks", "execucao", "execucoes", "command", "instruction", "pedidos", "solicitacoes", "solicitacao", "requisicao", "requisicoes", "cmd", "act", "directive", "directives"}
        chave_compacta = re.sub(r"[^a-z0-9]", "", chave_norm)
        if chave_norm == "pedido" or tokens & chaves_acao or \
                chave_compacta in chaves_acao:
            if tokens & {"tarefa", "tarefas", "missao", "missoes"} and \
                    isinstance(valor, (dict, list)):
                pass
            elif isinstance(valor, (list, tuple)) and not any(
                    isinstance(x, str) and x.strip() for x in
                    distribuidor._achatar_valores(valor)):
                pass
            elif valor not in ("", None, False, [], {}):
                achadas.append(str(valor))
        if isinstance(valor, dict):
            for k, v in valor.items():
                achadas.extend(_acoes(v, str(k)))
        elif isinstance(valor, list):
            for v in valor:
                achadas.extend(_acoes(v, chave))
        return achadas
    acoes = _acoes(payload) + _acoes(evento)
    # Chave de acao vazia ou tipo de evento nao conta; valor de
    # acao presente sempre exige julgamento e sim do Thomas.
    acoes = [a for a in acoes if a and a != evento.get("tipo")]
    if acoes:
        return _bloqueio("acao solicitada exige sim especifico do "
                         "Thomas registrado no nucleo", acao="gastar")
    tipo = evento.get("tipo", "")
    if tipo == "boilerplate.atualizado" and "novidades" in payload:
        novidades = payload["novidades"]
        if novidades == []:
            return {"decisao": "sem_novidade_silencio", "emite": [],
                    "wake": False, "novidades": 0, "tarefas": [],
                    "motivo": "vigia sem novidade, silencio"}
        if not isinstance(novidades, list):
            return _bloqueio("novidades do vigia malformadas")
        tarefas = []
        wake = False
        for novidade in novidades:
            if not isinstance(novidade, dict) or not novidade:
                wake = True
                novidade = {}
            destinos_brutos_nov = novidade.get("destinos")
            if "destinos" in novidade and (not destinos_brutos_nov or
                    not isinstance(destinos_brutos_nov, list) or
                    any(not isinstance(d, str) or
                        d not in distribuidor.AGENTES_CONHECIDOS
                        for d in destinos_brutos_nov)):
                wake = True
            destinos = [d for d in (destinos_brutos_nov or [])
                        if isinstance(d, str) and
                        d in distribuidor.AGENTES_CONHECIDOS] \
                if isinstance(destinos_brutos_nov, list) else []
            titulo = novidade.get("titulo")
            if not isinstance(titulo, str) or \
                    distribuidor.contem_segredo(titulo):
                titulo = "secao com titulo redigido pelo Guardiao"
                wake = True
            classe = distribuidor.classificar(titulo, titulo)
            if titulo == "secao com titulo redigido pelo Guardiao":
                destinos = []
                classe = {"destinos": [], "risco": "alto"}
            elif classe["destinos"]:
                destinos = classe["destinos"]
            risco = novidade.get("risco")
            if risco not in ("baixo", "medio", "alto"):
                risco = "alto"
                wake = True
            ordem = {"baixo": 0, "medio": 1, "alto": 2}
            if ordem[classe["risco"]] > ordem[risco]:
                risco = classe["risco"]
                wake = True
            tipo_novidade = novidade.get("tipo")
            if tipo_novidade not in ("nova", "alterada", "removida"):
                tipo_novidade = "alterada"
                wake = True
            if tipo_novidade == "removida":
                risco = "alto"
                wake = True
            hash_novidade = str(novidade.get("hash", ""))
            if not __import__("re").fullmatch(
                    r"[0-9a-f]{64}", hash_novidade):
                hash_novidade = ""
                wake = True
            # Tarefa recebida nunca passa como veio: reconstrói com
            # titulo redigido, destino conhecido, dono e prazo futuro.
            tarefa = distribuidor._tarefa_vigia(
                titulo, tipo_novidade, destinos, risco, hash_novidade)
            recebida = novidade.get("tarefa")
            if isinstance(recebida, dict):
                prazo = recebida.get("prazo")
                try:
                    prazo_dt = datetime.fromisoformat(str(prazo))
                    if prazo_dt.tzinfo is None:
                        prazo_dt = prazo_dt.replace(tzinfo=timezone.utc)
                    teto = datetime.now(timezone.utc) + \
                        __import__("datetime").timedelta(
                            hours=24 if risco == "alto" else 168)
                    if datetime.now(timezone.utc) < prazo_dt <= teto:
                        tarefa["prazo"] = prazo_dt.isoformat()
                    else:
                        wake = True
                except (TypeError, ValueError):
                    wake = True
                if recebida.get("destino") not in \
                        distribuidor.AGENTES_CONHECIDOS or \
                        recebida.get("risco") not in (
                            "baixo", "medio", "alto") or \
                        not recebida.get("titulo") or \
                        distribuidor.contem_segredo(
                            str(recebida.get("titulo", ""))):
                    wake = True
            elif recebida is not None:
                wake = True
            if novidade.get("wake") or risco == "alto" or not destinos:
                wake = True
            tarefas.append(tarefa)
        return {"decisao": "novidade_registrada_aguardando_peca_com_prova",
                "emite": ["tarefa.atribuida"], "wake": wake,
                "novidades": len(novidades), "tarefas": tarefas,
                "payload_evento": {"tarefas": tarefas,
                                   "novidades": len(novidades)},
                "motivo": "vigia achou novidade, bibliotecario monta "
                          "peca com teste print e auditor antes de "
                          "distribuir, nada distribui sem prova"}
    if tipo in ("peca.nova", "boilerplate.atualizado"):
        return _peca_nova(payload)
    if tipo == "peca.conflito":
        return {"decisao": "julgar_conflito_de_versao", "emite": [],
                "wake": True,
                "motivo": "conflito acorda bibliotecario, script nao decide"}
    if tipo == "distribuicao.rollback":
        if payload.get("agente") not in (
                list(distribuidor.AGENTES_CONHECIDOS) + ["todos", None, ""]) or \
                not distribuidor.SLUG.match(str(payload.get("peca_id", ""))):
            return _bloqueio("rollback sem agente e peca validos")
        return {"decisao": "voltar_versao_anterior_guardada",
                "emite": ["peca.distribuida"], "wake": False,
                "motivo": "rollback por ponteiro, anterior nunca apagada"}
    return {"decisao": "sem_regra_bloquear_e_acordar_dono", "emite": [],
            "wake": True, "motivo": "evento fora da regra de dominio"}
