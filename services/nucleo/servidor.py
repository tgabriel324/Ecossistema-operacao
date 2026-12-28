#!/usr/bin/env python3
"""Servidor do nucleo Nyroh.

Poe o nyroh_core (preco, atendimento, trafego, cerebros) e as 13 casas
de agentes atras de uma porta so, para o app usar. So biblioteca padrao.

Atende apenas nesta maquina e so com a chave combinada com o app
(NYROH_NUCLEO_SEGREDO). Um pedido por vez: o banco tem um dono so.
"""
from __future__ import annotations

import dataclasses
import hashlib
import hmac
import importlib.util
import json
import os
import sys
import threading
import time
from datetime import datetime, timezone
from enum import Enum
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
ECO = RAIZ / "agents" / "ecossistema"
sys.path[:0] = [str(RAIZ / "packages" / "nyroh-core" / "src"),
                str(ECO / "nucleo")]

from nucleo import Nucleo  # noqa: E402
from nyroh_core import entrega  # noqa: E402
from nyroh_core.fonte_supervisor import Cerebros, fonte_padrao  # noqa: E402
import rotas  # noqa: E402

MAX_CORPO = 256 * 1024
MAX_PASSOS = 200


class Recusa(Exception):
    def __init__(self, status, mensagem):
        super().__init__(mensagem)
        self.status = status


def simples(valor):
    """Resultado do core em JSON puro."""
    if isinstance(valor, Enum):
        return valor.value
    if hasattr(valor, "como_dict"):
        return simples(valor.como_dict())
    if dataclasses.is_dataclass(valor) and not isinstance(valor, type):
        return simples(dataclasses.asdict(valor))
    if isinstance(valor, dict):
        return {str(k): simples(v) for k, v in valor.items()}
    if isinstance(valor, (list, tuple, set, frozenset)):
        return [simples(v) for v in valor]
    if isinstance(valor, datetime):
        return valor.isoformat()
    return valor


def texto(corpo, campo, maximo=4000, obrigatorio=True):
    valor = corpo.get(campo)
    if valor is None and not obrigatorio:
        return None
    if not isinstance(valor, str) or not valor.strip() or len(valor) > maximo:
        raise Recusa(400, f"campo {campo} ausente ou invalido")
    return valor


def carregar_casas():
    casas = {}
    for pasta in sorted((ECO / "agentes").iterdir()):
        if not (pasta / "agent.json").exists():
            continue
        # As casas usam os mesmos nomes de modulo. Cada uma carrega a sua.
        for nome in ("regras", "agente", "distribuidor"):
            sys.modules.pop(nome, None)
        sys.path.insert(0, str(pasta / "app"))
        spec = importlib.util.spec_from_file_location(
            f"casa_{pasta.name.replace('-', '_')}", pasta / "app" / "agente.py")
        modulo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modulo)
        sys.path.remove(str(pasta / "app"))
        casas[pasta.name] = modulo
    return casas


class Servico:
    def __init__(self, dados):
        self.dados = Path(dados)
        self.dados.mkdir(parents=True, exist_ok=True)
        os.environ["NYROH_DADOS_AGENTES"] = str(self.dados / "agentes")
        self.nucleo = Nucleo(self.dados / "nucleo.db")
        self.casas = carregar_casas()
        self.fonte = fonte_padrao()

    # ---- leitura ----
    def saude(self, _):
        return {"ok": True, "agentes": sorted(self.casas),
                "fonte_versao": self.fonte.atual().versao}

    def ler_fonte(self, _):
        f = self.fonte.atual()
        return {"versao": f.versao, "hash": f.hash(),
                "mensal_centavos": f.oferta_centavos,
                "unico_centavos": f.downsell_centavos,
                "sla_minutos": f.sla_minutos["lead_quente_para_closer"],
                "fidelidade_meses": f.fidelidade_meses,
                "suporte_inicio_hora": f.suporte_inicio_hora,
                "suporte_fim_hora": f.suporte_fim_hora}

    def estado(self, _):
        return {"nucleo": self.nucleo.status(),
                "parados": self.nucleo.parados(),
                "rotas": rotas.ROTAS}

    # ---- eventos ----
    def eventos(self, corpo):
        lote = corpo.get("eventos")
        if not isinstance(lote, list) or not 1 <= len(lote) <= 50:
            raise Recusa(400, "mande de 1 a 50 eventos")
        raizes = []
        for e in lote:
            if not isinstance(e, dict):
                raise Recusa(400, "evento invalido")
            ident, tipo = texto(e, "id", 120), texto(e, "tipo", 80)
            payload = e.get("payload") or {}
            if tipo not in rotas.ROTAS:
                raise Recusa(400, f"nenhuma casa ouve {tipo}")
            if not isinstance(payload, dict) or "aprovacao_id" in payload:
                raise Recusa(400, "payload invalido")
            self.nucleo.publicar_para_todos(
                tipo, "app", str(e.get("cliente_id") or ""), payload, ident)
            raizes.append(ident)
        self.rodar_fila()
        return self.nucleo.resultado_de(raizes)

    def rodar_fila(self):
        """Leva cada evento ate o fim da cadeia, com teto de passos."""
        passos = 0
        while passos < MAX_PASSOS:
            pendentes = [(c, e) for c in self.casas
                         for e in self.nucleo.pendentes_lote(c, 20)]
            if not pendentes:
                return
            for casa, evento in pendentes:
                passos += 1
                try:
                    self.casas[casa].processar(evento, self.nucleo)
                    self.nucleo.consumir(evento["id"], casa)
                except Exception as erro:
                    self.nucleo.falhar(evento["id"], erro)

    def decidir_aprovacao(self, corpo):
        if corpo.get("papel") != "thomas":
            raise Recusa(403, "so Thomas aprova o que muda o mundo")
        if not isinstance(corpo.get("aprovado"), bool):
            raise Recusa(400, "diga se foi aprovado")
        aprovacao_id = texto(corpo, "aprovacao_id", 80)
        try:
            pedido = self.nucleo.decidir_aprovacao(
                aprovacao_id, corpo["aprovado"], "thomas")
        except KeyError:
            raise Recusa(404, "aprovacao nao existe") from None
        except ValueError as erro:
            raise Recusa(409, str(erro)) from None
        evento = pedido.get("evento")
        if not corpo["aprovado"] or not evento or \
                pedido["agente"] not in self.casas:
            return {"decisoes": [], "pedidos": [], "avisos": []}
        # O mesmo evento volta para a mesma casa, agora com o sim. O id
        # sai da aprovacao: repetir este pedido nao executa duas vezes.
        raiz = f"sim-{aprovacao_id}"
        self.nucleo.publicar(
            evento["tipo"], "thomas", pedido["agente"],
            evento.get("cliente_id", ""),
            {**(evento.get("payload") or {}), "aprovacao_id": aprovacao_id},
            raiz, raiz=raiz)
        self.rodar_fila()
        return self.nucleo.resultado_de([raiz])

    # ---- decisoes sem estado ----
    def classificar(self, corpo):
        ultima = texto(corpo, "ultima_mensagem_em", 40)
        try:
            quando = datetime.fromisoformat(ultima.replace("Z", "+00:00"))
        except ValueError:
            raise Recusa(400, "data invalida") from None
        agora = datetime.now(timezone.utc)
        mensagem = texto(corpo, "texto")
        c = entrega.classificar_whatsapp(mensagem, quando, agora)
        return {"classificacao": simples(c),
                "opt_out": bool(entrega.detectar_opt_out(mensagem))}

    def trafego(self, corpo):
        try:
            m = entrega.MetricasCampanha(**(corpo.get("metricas") or {}))
            d = entrega.motor_decisao_trafego(m, corpo.get("cpl_maximo_centavos"))
        except (TypeError, ValueError) as erro:
            raise Recusa(400, str(erro)) from None
        return simples(d)

    def resolver_cerebro(self, corpo):
        """Mae, nicho e cliente na precedencia do core. Preco e regra
        protegida so saem da mae: tentativa abaixo volta como conflito."""
        nicho = texto(corpo, "nicho_id", 80)
        cliente = texto(corpo, "cliente_id", 80)
        c = Cerebros()
        c.semear_da_fonte(self.fonte)
        chaves = set()
        for camada in ("mae", "nicho", "cliente"):
            entradas = corpo.get(camada) or {}
            if not isinstance(entradas, dict) or len(entradas) > 80:
                raise Recusa(400, f"camada {camada} invalida")
            for chave, valor in entradas.items():
                try:
                    c.definir(camada, chave, valor, 1, f"app:{camada}",
                              nicho_id=nicho if camada != "mae" else None,
                              cliente_id=cliente if camada == "cliente" else None)
                except (ValueError, PermissionError) as erro:
                    if camada == "mae":
                        raise Recusa(400, str(erro)) from None
                chaves.add(chave)
        chaves |= {"oferta_centavos", "downsell_centavos"}
        valores, conflitos = {}, []
        for chave in sorted(chaves):
            r = c.resolver(chave, nicho_id=nicho, cliente_id=cliente)
            conflitos += [{"chave": chave, **k} for k in r["conflitos"]
                          if k.get("tipo") != "sobrescrita_por_precedencia"]
            if r["encontrado"]:
                valores[chave] = {"valor": r["valor"], "camada": r["camada"]}
        return simples({"valores": valores, "conflitos": conflitos})

    def backup(self, _):
        nome = datetime.now(timezone.utc).strftime("nucleo-%Y%m%dT%H%M%S.db")
        return self.nucleo.backup(self.dados / "backups" / nome)


ROTAS_HTTP = {
    ("GET", "/saude"): "saude", ("GET", "/fonte"): "ler_fonte",
    ("GET", "/estado"): "estado", ("POST", "/eventos"): "eventos",
    ("POST", "/aprovacoes/decidir"): "decidir_aprovacao",
    ("POST", "/whatsapp/classificar"): "classificar",
    ("POST", "/trafego/decidir"): "trafego",
    ("POST", "/cerebro/resolver"): "resolver_cerebro",
    ("POST", "/backup"): "backup",
}


def criar_servidor(servico, chave, porta=0):
    esperado = hashlib.sha256(chave.encode()).digest()

    class Porta(BaseHTTPRequestHandler):
        timeout = 10
        server_version = "nyroh-nucleo"
        sys_version = ""

        def _responde(self, status, corpo):
            dados = json.dumps(corpo, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("content-type", "application/json; charset=utf-8")
            self.send_header("content-length", str(len(dados)))
            self.send_header("connection", "close")
            self.end_headers()
            self.wfile.write(dados)

        def _atende(self):
            dado = hashlib.sha256(
                self.headers.get("x-nyroh-chave", "").encode()).digest()
            if not hmac.compare_digest(dado, esperado):
                return self._responde(401, {"erro": "chave invalida"})
            nome = ROTAS_HTTP.get((self.command, self.path))
            if not nome:
                return self._responde(404, {"erro": "rota inexistente"})
            try:
                tamanho = int(self.headers.get("content-length") or 0)
                if not 0 <= tamanho <= MAX_CORPO:
                    raise Recusa(413, "corpo grande demais")
                corpo = json.loads(self.rfile.read(tamanho) or b"{}")
                if not isinstance(corpo, dict):
                    raise Recusa(400, "corpo precisa ser objeto")
                self._responde(200, getattr(servico, nome)(corpo))
            except Recusa as r:
                self._responde(r.status, {"erro": str(r)})
            except json.JSONDecodeError:
                self._responde(400, {"erro": "JSON invalido"})
            except Exception as erro:
                print(f"{time.strftime('%F %T')} {self.path}: "
                      f"{type(erro).__name__}: {erro}", file=sys.stderr)
                self._responde(500, {"erro": "falha interna do nucleo"})

        do_GET = do_POST = _atende

        def log_message(self, *_):
            pass

    return HTTPServer(("127.0.0.1", porta), Porta)


def main():
    chave = os.environ.get("NYROH_NUCLEO_SEGREDO", "").strip()
    if len(chave) < 32:
        raise SystemExit("NYROH_NUCLEO_SEGREDO precisa de 32 caracteres ou mais")
    dados = os.environ.get("NYROH_NUCLEO_DADOS") or RAIZ / "data" / "nucleo"
    servico = Servico(dados)
    servidor = criar_servidor(
        servico, chave, int(os.environ.get("NYROH_NUCLEO_PORTA", "3100")))
    print(f"nucleo pronto na porta {servidor.server_port} com "
          f"{len(servico.casas)} casas", flush=True)
    if os.environ.get("NYROH_NUCLEO_FILHO") == "1":
        # Aberto pelo app: se ele cair, a entrada fecha e o nucleo sai junto.
        def esperar_pai():
            sys.stdin.buffer.read()
            servidor.shutdown()
        threading.Thread(target=esperar_pai, daemon=True).start()
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        servidor.server_close()
        servico.nucleo.fechar()


if __name__ == "__main__":
    main()
