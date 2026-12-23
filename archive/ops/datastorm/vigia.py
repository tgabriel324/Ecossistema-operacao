#!/usr/bin/env python3
"""Vigia leve do pipeline DataStorm.

Leitura sem IA: consulta a API do DataStorm com Bearer token, compara com o
estado anterior, atualiza o registro do funil e so gera alerta quando houver
sinal relevante: novo "sim" de responsavel, pedido para mandar a proposta,
ou resposta de cliente que ja recebeu PDF.

A chave nunca fica em arquivo: vem da variavel de ambiente DATASTORM_API_KEY,
que deve ser injetada pelo cofre do ambiente na hora de rodar.

Uso:
  DATASTORM_API_KEY=... python3 vigia.py          # rodada normal
  python3 vigia.py --status                       # diz se esta pronto ou o que falta
  python3 vigia.py --simular arquivo.json         # testa a classificacao sem API

Saida: imprime JSON. {"sinal": false} significa silencio, nada novo.
{"sinal": true, "alertas": [...]} significa avisar o Thomas.
"""
import json
import os
import re
import sys
import urllib.request
import urllib.error
from datetime import datetime, timezone

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REGISTRO = os.path.join(BASE_DIR, "registro-pipeline.json")
ESTADO = os.path.join(BASE_DIR, "vigia-estado.json")
LOG = os.path.join(BASE_DIR, "vigia.log")
API_BASE = os.environ.get("DATASTORM_API_BASE", "https://appdatastorm.com")

# Endpoints candidatos de leitura de conversas. A tela de APIs do DataStorm
# lista endpoints de disparos, contatos, chat, BMs e campanhas com Bearer.
# O caminho exato do chat precisa ser confirmado na documentacao da tela de
# APIs ao criar a chave; ajuste DATASTORM_CHAT_PATH se for diferente.
CHAT_PATHS = [
    os.environ.get("DATASTORM_CHAT_PATH", ""),
    "/api/chat/conversations",
    "/api/conversations",
    "/api/chat",
]

SIM_RE = re.compile(r"^\s*sim[,.!]?\s*(sou eu)?\s*[.!]?\s*$", re.IGNORECASE)
PEDE_RE = re.compile(
    r"\b(manda|pode mandar|pode enviar|envia|quero|manda ai|manda aí)\b",
    re.IGNORECASE,
)
RECUSA_RE = re.compile(
    r"(sem interesse|nao tenho interesse|não tenho interesse|nao queremos|"
    r"não queremos|bloquear|investimentos cortados)",
    re.IGNORECASE,
)


def agora():
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def log(msg):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"{agora()} {msg}\n")


def carregar(path, padrao):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return padrao


def salvar(path, dados):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


def buscar_conversas(api_key):
    """Tenta os caminhos de chat conhecidos. Devolve (lista, caminho) ou levanta."""
    erros = []
    for path in [p for p in CHAT_PATHS if p]:
        url = API_BASE.rstrip("/") + path
        req = urllib.request.Request(
            url,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Accept": "application/json",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                dados = json.loads(resp.read().decode("utf-8"))
            if isinstance(dados, dict):
                for chave in ("conversations", "data", "items", "results", "chat"):
                    if isinstance(dados.get(chave), list):
                        return dados[chave], path
                return [dados], path
            if isinstance(dados, list):
                return dados, path
        except urllib.error.HTTPError as e:
            erros.append(f"{path} HTTP {e.code}")
            if e.code in (401, 403):
                raise RuntimeError(
                    "API recusou a chave (HTTP %s). Confira a chave no cofre." % e.code
                )
        except Exception as e:  # rede, JSON, timeout
            erros.append(f"{path} {type(e).__name__}")
    raise RuntimeError(
        "Nenhum caminho de chat respondeu: " + ", ".join(erros)
        + ". Confirme o endpoint exato na tela Configuracoes, APIs do DataStorm "
        "e defina DATASTORM_CHAT_PATH."
    )


def texto_da_conversa(conv):
    """Extrai nome e ultima mensagem do cliente de formatos variados da API."""
    nome = (
        conv.get("name") or conv.get("contact_name") or conv.get("empresa")
        or conv.get("nome") or conv.get("phone") or conv.get("telefone")
        or "desconhecido"
    )
    ultima = (
        conv.get("last_message") or conv.get("ultima_mensagem")
        or conv.get("lastMessage") or conv.get("preview") or ""
    )
    if isinstance(ultima, dict):
        ultima = ultima.get("text") or ultima.get("body") or ""
    horario = (
        conv.get("last_message_at") or conv.get("updated_at")
        or conv.get("ultima_mensagem_em") or ""
    )
    cid = str(conv.get("id") or conv.get("conversation_id") or nome)
    return cid, str(nome), str(ultima).strip(), str(horario)


def classificar(nome, ultima, registro):
    """Devolve (tipo_alerta, etapa_sugerida) ou (None, None)."""
    lead = next(
        (l for l in registro.get("leads", [])
         if nome.lower() in l.get("empresa", "").lower()
         or l.get("empresa", "").lower() in nome.lower()),
        None,
    )
    etapa_atual = lead.get("etapa") if lead else None
    if RECUSA_RE.search(ultima):
        return ("recusa", "encerrado_sem_interesse")
    if etapa_atual == "pdf_enviado" and ultima:
        return ("respondeu_ao_pdf", "respondeu_ao_pdf_aguardando_thomas")
    if PEDE_RE.search(ultima) and etapa_atual in (
        "proposta_enviada", "fila_b", "novo_sim", None,
    ):
        return ("pediu_para_mandar", "fila_a")
    if SIM_RE.match(ultima) and etapa_atual in (None, "novo_sim"):
        return ("novo_sim", "fila_b")
    return (None, None)


def processar(conversas):
    registro = carregar(REGISTRO, {"leads": []})
    estado = carregar(ESTADO, {"vistos": {}})
    vistos = estado.setdefault("vistos", {})
    alertas = []
    for conv in conversas:
        cid, nome, ultima, horario = texto_da_conversa(conv)
        if not ultima:
            continue
        marca = f"{horario}|{ultima}"
        if vistos.get(cid) == marca:
            continue
        primeira_vez = cid not in vistos
        vistos[cid] = marca
        tipo, etapa = classificar(nome, ultima, registro)
        if not tipo:
            continue
        # Na primeira rodada com API, tudo parece novo. So alerta de verdade
        # para resposta ao PDF e pedido de proposta, que sao urgentes.
        if primeira_vez and tipo == "novo_sim":
            tipo = "novo_sim_primeira_leitura"
        alertas.append({
            "tipo": tipo,
            "empresa": nome,
            "ultima_mensagem_cliente": ultima,
            "horario": horario or agora(),
            "etapa_sugerida": etapa,
        })
        # Atualiza ou cria o lead no registro.
        lead = next(
            (l for l in registro["leads"]
             if nome.lower() in l.get("empresa", "").lower()),
            None,
        )
        if lead is None:
            lead = {"empresa": nome, "certeza": "detectado_pelo_vigia",
                    "historico": []}
            registro["leads"].append(lead)
        lead["etapa"] = etapa
        lead["ultima_mensagem_cliente"] = ultima
        lead.setdefault("historico", []).append({
            "quando": horario or agora(),
            "evento": f"Vigia detectou {tipo}: {ultima}",
        })
        if tipo == "respondeu_ao_pdf":
            lead["proximo_passo"] = (
                "Thomas assume a conversa agora, com resumo. Nada automatico."
            )
        elif tipo == "pediu_para_mandar":
            lead["proximo_passo"] = "Produzir PDF fila A, prioridade maxima."
        elif tipo.startswith("novo_sim"):
            lead["proximo_passo"] = (
                "Preparar mensagem de proposta forte fila B, enviar so com "
                "aprovacao do Thomas."
            )
    estado["ultima_rodada"] = agora()
    salvar(ESTADO, estado)
    if alertas:
        registro["atualizado_em"] = agora()
        salvar(REGISTRO, registro)
    return alertas


def main():
    if "--status" in sys.argv:
        tem_chave = bool(os.environ.get("DATASTORM_API_KEY"))
        estado = carregar(ESTADO, {})
        print(json.dumps({
            "pronto": tem_chave,
            "tem_chave_no_ambiente": tem_chave,
            "ultima_rodada": estado.get("ultima_rodada"),
            "falta": None if tem_chave else (
                "Criar chave de API no DataStorm em Configuracoes, APIs, "
                "guardar no cofre e injetar como DATASTORM_API_KEY. "
                "Confirmar o endpoint de chat na documentacao da tela e, "
                "se preciso, definir DATASTORM_CHAT_PATH."
            ),
        }, ensure_ascii=False))
        return 0
    if "--simular" in sys.argv:
        caminho = sys.argv[sys.argv.index("--simular") + 1]
        conversas = carregar(caminho, [])
        if isinstance(conversas, dict):
            conversas = conversas.get("conversations", [])
        alertas = processar(conversas)
        print(json.dumps({"sinal": bool(alertas), "alertas": alertas,
                          "simulacao": True}, ensure_ascii=False))
        return 0
    api_key = os.environ.get("DATASTORM_API_KEY", "")
    if not api_key:
        log("sem DATASTORM_API_KEY no ambiente, rodada silenciosa")
        print(json.dumps({"sinal": False, "motivo": "sem_chave"}))
        return 0
    try:
        conversas, path = buscar_conversas(api_key)
    except RuntimeError as e:
        log(f"erro de API: {e}")
        print(json.dumps({"sinal": False, "erro": str(e)}, ensure_ascii=False))
        return 0
    alertas = processar(conversas)
    log(f"rodada ok via {path}, {len(conversas)} conversas, "
        f"{len(alertas)} alertas")
    print(json.dumps({"sinal": bool(alertas), "alertas": alertas},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
