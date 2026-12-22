#!/usr/bin/env python3
"""Prova local ponta a ponta do ecossistema, fixture marcada exemplo.

Cliente exemplo de pelicula assina R$ 1.000. Evento anda de casa em
casa pelo nucleo: fechamento aprovado, onboarding, producao, auditor,
trafego bloqueado sem aprovacao de gasto, lead, cliente, dados,
financeiro, suporte, reputacao, funil, operacao e arquiteto.
Nada real e gasto, enviado, apagado ou fechado.
"""
import importlib.util
import json
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "nucleo"))
from nucleo import Nucleo  # noqa: E402


def carregar_agente(agente_id):
    casa = RAIZ / "agentes" / agente_id
    for caminho in [str(RAIZ / "nucleo"), str(casa / "app")]:
        if caminho not in sys.path:
            sys.path.insert(0, caminho)
    for modulo in ["regras", "agente"]:
        sys.modules.pop(modulo, None)
    spec = importlib.util.spec_from_file_location(
        f"agente_{agente_id}", casa / "app" / "agente.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def rodar():
    tmp = tempfile.mkdtemp(prefix="nyroh-e2e-")
    nucleo = Nucleo(Path(tmp) / "nucleo.db")
    nucleo.registrar_cliente("cliente-exemplo", "Pelicula Exemplo BH",
                             {"exemplo": True, "nicho": "pelicula"})
    nucleo.registrar_contrato("contrato-exemplo", "cliente-exemplo",
                              "assinatura-1000", 1000.0)
    trilha = []

    def passo(agente_id, tipo, payload=None):
        evento = {"id": f"e2e-{len(trilha)}-{tipo}", "tipo": tipo,
                  "cliente_id": "cliente-exemplo", "payload": payload or {}}
        resultado = carregar_agente(agente_id).processar(evento, nucleo)
        trilha.append({"agente": agente_id, "evento": tipo,
                       "decisao": resultado["decisao"],
                       "emite": [e["tipo"] for e in resultado.get("emitidos", [])]})
        return resultado

    # Fechamento sem aprovacao bloqueia. Com sim do Thomas, libera.
    bloqueado = passo("financeiro-cobranca", "cliente.fechou")
    assert bloqueado["decisao"] == "bloqueado_aguardando_aprovacao_thomas"
    aprovacao = bloqueado["aprovacao_id"]
    nucleo.decidir_aprovacao(aprovacao, True, "thomas")
    passo("financeiro-cobranca", "cliente.fechou",
          {"aprovacao_id": aprovacao})
    passo("gestor-onboarding", "cliente.fechou")
    passo("gestor-onboarding", "cliente.onboarding_concluido") \
        if False else None
    passo("producao-premium", "cliente.onboarding_concluido")
    passo("auditor-guardiao", "entrega.para_auditar", {"entrega": {
        "construtor": "producao-premium", "auditor": "auditor-guardiao",
        "print": {"presente": True, "comparado_com_referencia": True},
        "imagens": [{"carregou": True, "real": True}],
        "textos_visiveis": ["Exemplo marcado como exemplo"],
        "exemplo_marcado": True, "dado_gravado_e_relido": True,
        "prova_no_lugar_real": True,
        "matriz": [{"item": "casa", "status": "sim",
                    "evidencia": "teste local exemplo"},
                   {"item": "piloto real", "status": "decisao_externa",
                    "dono": "Thomas"}]}})
    # Gasto sem aprovacao bloqueia no trafego.
    gasto = passo("gestor-trafego", "criativo.aprovado", {"tracking_ok": True, "evento_otimizacao": "contato_qualificado", "teto_teste": 300, "custo_maximo_contato_qualificado": 50})
    assert gasto["decisao"] == "bloqueado_aguardando_aprovacao_thomas"
    passo("gestor-cliente", "lead.qualificado")
    passo("dados-aprendizado", "lead.quente", {"nicho": "pelicula", "cidade": "Belo Horizonte", "oferta": "assinatura-1000", "origem": "google", "objecao": "preco", "qualidade": "qualificado"})
    passo("financeiro-cobranca", "pagamento.venceu")
    passo("suporte-sucesso", "cliente.insatisfeito")
    passo("reputacao", "site.publicado")
    passo("funil-oferta", "objecao.repetida", {"objecao": "achei caro", "repeticoes": 5, "prova_disponivel": True, "nicho": "pelicula"})
    passo("operacao-fila", "entrega.reprovada")
    manifesto_peca = json.loads(
        (RAIZ / "agentes" / "bibliotecario-distribuidor" /
         "pecas-exemplo" / "peca-boa.json").read_text(encoding="utf-8"))
    resultado_peca = passo(
        "bibliotecario-distribuidor", "peca.nova",
        {"manifesto": manifesto_peca,
         "base": str(RAIZ / "agentes" / "bibliotecario-distribuidor" /
                     "pecas-exemplo")})
    assert resultado_peca["decisao"] in (
        "peca_distribuida_com_guardiao",
        "peca_exemplo_distribuida_com_guardiao"), resultado_peca
    passo("arquiteto", "erro.repetido", {"erro": "nome arquivo vazando", "ocorrencias": 4, "padrao": "arquivo_vazando", "caso_ruim": "arquivo_vazando na tela", "caso_bom": "tela limpa", "construtor": "frente-a", "auditor": "frente-b"})
    status = nucleo.status()
    assert status["clientes"] == 1 and status["contratos"] == 1
    assert status["decisoes"] >= 12
    saida = {"exemplo": True, "trilha": trilha, "nucleo": status}
    destino = RAIZ / "relatorios" / "e2e-exemplo.json"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(saida, ensure_ascii=False, indent=2),
                       encoding="utf-8")
    print(json.dumps(saida, ensure_ascii=False, indent=2))
    return saida


if __name__ == "__main__":
    rodar()
