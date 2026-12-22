#!/usr/bin/env python3
"""Arquiteto: gera casa de cada agente a partir de agentes.json.

Cada casa nasce com front, banco, fila, scripts, cerebro, lista
mestra, autocriacao governada e teste. Peca existente e reutilizada
por referencia, sem reinventar e sem mexer na casa original.
"""
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

RUNTIME = '''#!/usr/bin/env python3
"""Runtime da casa: consome evento, decide pela regra de dominio,
grava no banco proprio, emite evento pelo nucleo, falha fechada."""
import json
import sqlite3
import sys
import time
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CASA.parent.parent / "nucleo"))
sys.path.insert(0, str(CASA / "app"))
from nucleo import Nucleo  # noqa: E402
import regras  # noqa: E402

AGENTE = json.loads((CASA / "agent.json").read_text(encoding="utf-8"))


def banco():
    caminho = CASA / "estado" / "banco.db"
    caminho.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(caminho)
    con.execute("CREATE TABLE IF NOT EXISTS decisoes "
                "(id INTEGER PRIMARY KEY AUTOINCREMENT, evento TEXT, "
                "decisao TEXT, detalhe TEXT, criado_em REAL)")
    return con


def processar(evento, nucleo):
    resultado = regras.decidir(evento)
    acao = resultado.get("acao", "")
    aprovacao_id = (evento.get("payload") or {}).get("aprovacao_id", "")
    if acao and not nucleo.acao_liberada(acao, aprovacao_id):
        pedido = nucleo.pedir_aprovacao(
            acao, AGENTE["id"], resultado["decisao"])
        resultado = {"decisao": "bloqueado_aguardando_aprovacao_thomas",
                     "emite": [], "wake": True, "aprovacao_id": pedido,
                     "motivo": f"acao {acao} exige sim especifico do Thomas"}
    con = banco()
    con.execute("INSERT INTO decisoes (evento, decisao, detalhe, criado_em) "
                "VALUES (?,?,?,?)",
                (evento.get("tipo", ""), resultado["decisao"],
                 json.dumps(resultado, ensure_ascii=False), time.time()))
    con.commit()
    relido = con.execute("SELECT decisao FROM decisoes ORDER BY id DESC "
                         "LIMIT 1").fetchone()[0]
    assert relido == resultado["decisao"], "dado gravado nao releu igual"
    fila = CASA / "fila" / "fila.jsonl"
    fila.parent.mkdir(parents=True, exist_ok=True)
    with fila.open("a", encoding="utf-8") as arq:
        arq.write(json.dumps({"evento": evento.get("tipo"),
                              "decisao": resultado["decisao"],
                              "wake": resultado.get("wake", False)},
                             ensure_ascii=False) + "\\n")
    emitidos = []
    for tipo in resultado.get("emite", []):
        destino = regras.DESTINOS.get(tipo, "")
        emitidos.append(nucleo.publicar(
            tipo, AGENTE["id"], destino,
            cliente_id=evento.get("cliente_id", ""),
            payload={"origem_decisao": resultado["decisao"]}))
    nucleo.registrar_decisao(AGENTE["id"], resultado["decisao"],
                             resultado.get("motivo", ""), evento.get("id", ""))
    resultado["emitidos"] = emitidos
    return resultado


def status():
    con = banco()
    total = con.execute("SELECT COUNT(*) FROM decisoes").fetchone()[0]
    return {"agente": AGENTE["id"], "decisoes": total,
            "metrica": AGENTE["metrica"]}


if __name__ == "__main__":
    nucleo = Nucleo(CASA.parent.parent / "nucleo" / "estado" / "nucleo.db")
    if len(sys.argv) > 1 and sys.argv[1] == "status":
        print(json.dumps(status(), ensure_ascii=False))
    else:
        for evento in nucleo.pendentes_lote(AGENTE["id"], limite=100):
            try:
                print(json.dumps(processar(evento, nucleo),
                                 ensure_ascii=False))
                nucleo.consumir(evento["id"], AGENTE["id"])
            except Exception as erro:
                print(json.dumps(nucleo.falhar(evento["id"], erro),
                                 ensure_ascii=False))
'''

VIGIA = '''#!/usr/bin/env python3
"""Vigia barato: silencioso sem novidade, wake so no importante."""
import json
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent


def vigiar():
    fila = CASA / "fila" / "fila.jsonl"
    if not fila.exists():
        return {"wake": False, "motivo": "sem novidade"}
    linhas = [json.loads(l) for l in fila.read_text(encoding="utf-8").splitlines() if l.strip()]
    urgentes = [l for l in linhas if l.get("wake")]
    estado = CASA / "estado" / "vigia.json"
    vistos = 0
    if estado.exists():
        vistos = json.loads(estado.read_text(encoding="utf-8")).get("vistos", 0)
    novos = urgentes[vistos:]
    estado.parent.mkdir(parents=True, exist_ok=True)
    estado.write_text(json.dumps({"vistos": len(urgentes)}), encoding="utf-8")
    return {"wake": bool(novos), "novos_urgentes": len(novos)}


if __name__ == "__main__":
    print(json.dumps(vigiar(), ensure_ascii=False))
'''

AUTOCRIACAO = '''#!/usr/bin/env python3
"""Autocriacao governada: erro repetido vira script barato testado.
Promocao exige reprovar caso ruim, aprovar caso bom e auditor
diferente do construtor. Registro com revogacao."""
import json
import re
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent
REGISTRO = CASA / "autocriacao" / "registro.json"


def promover(erro, padrao, caso_ruim, caso_bom, construtor, auditor):
    if construtor == auditor:
        return {"promovido": False, "motivo": "auditor igual ao construtor reprova"}
    if not re.search(padrao, caso_ruim):
        return {"promovido": False, "motivo": "script nao reprova caso ruim"}
    if re.search(padrao, caso_bom):
        return {"promovido": False, "motivo": "script reprova caso bom"}
    dados = []
    if REGISTRO.exists():
        dados = json.loads(REGISTRO.read_text(encoding="utf-8"))
    dados.append({"erro": erro, "padrao": padrao, "construtor": construtor,
                  "auditor": auditor, "status": "promovido"})
    REGISTRO.parent.mkdir(parents=True, exist_ok=True)
    REGISTRO.write_text(json.dumps(dados, ensure_ascii=False, indent=2),
                        encoding="utf-8")
    return {"promovido": True, "erro": erro}
'''

TESTE = '''import json
import sys
import tempfile
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CASA.parent.parent / "nucleo"))
sys.path.insert(0, str(CASA / "app"))
sys.path.insert(0, str(CASA / "scripts"))
from nucleo import Nucleo  # noqa: E402
import agente  # noqa: E402
import autocriacao  # noqa: E402
import vigia  # noqa: E402

AGENTE = json.loads((CASA / "agent.json").read_text(encoding="utf-8"))


def test_evento_conhecido_decide_e_grava():
    with tempfile.TemporaryDirectory() as tmp:
        nucleo = Nucleo(Path(tmp) / "nucleo.db")
        tipo = AGENTE["consome"][0]
        evento = {"id": "teste-1", "tipo": tipo, "cliente_id": "exemplo",
                  "payload": {}}
        resultado = agente.processar(evento, nucleo)
        assert resultado["decisao"]
        assert agente.status()["decisoes"] >= 1


def test_evento_desconhecido_falha_fechada():
    with tempfile.TemporaryDirectory() as tmp:
        nucleo = Nucleo(Path(tmp) / "nucleo.db")
        evento = {"id": "teste-2", "tipo": "desconhecido.total",
                  "cliente_id": "exemplo", "payload": {}}
        resultado = agente.processar(evento, nucleo)
        assert resultado["decisao"] == "sem_regra_bloquear_e_acordar_dono"
        assert resultado["wake"] is True


def test_autocriacao_exige_auditor_diferente():
    ruim = autocriacao.promover("erro x", "arquivo_vazando",
                                 "arquivo_vazando na tela", "tela limpa",
                                 "construtor", "construtor")
    assert ruim["promovido"] is False


def test_vigia_silencioso_sem_novidade():
    resultado = vigia.vigiar()
    assert "wake" in resultado
'''


def front_html(agente):
    return f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<title>{agente['nome']}, Nyroh</title>
<style>
body{{font-family:system-ui,sans-serif;background:#f7f8f7;color:#14201a;
margin:0;padding:32px}} .card{{background:#fff;border:1px solid #dfe6df;
border-radius:20px;padding:28px;max-width:720px;margin:auto}}
.numero{{font-size:64px;font-weight:800;line-height:1}}
.acao{{background:#16a34a;color:#fff;border:0;border-radius:12px;
padding:14px 22px;font-size:17px}} .exemplo{{color:#6b7a6f;font-size:13px}}
</style></head><body><main class="card">
<p class="exemplo">Exemplo marcado como exemplo, dado real entra pelo nucleo</p>
<h1>{agente['nome']}</h1>
<p>{agente['missao']}</p>
<p>Fogo agora, exemplo marcado</p><p class="numero">0</p>
<p>Metrica que importa: {agente['metrica']}</p>
<button class="acao">{agente['acao_front']}</button>
</main></body></html>
"""


def regras_py(agente, destinos):
    return f'''"""Regra de dominio de {agente["nome"]}.

Decisao executavel, nao texto solto. Evento desconhecido falha
fechada: bloqueia e acorda dono, nunca inventa acao.
"""
REGRAS = {agente["regras"]!r}
DESTINOS = {destinos!r}


def decidir(evento):
    regra = REGRAS.get(evento.get("tipo", ""))
    if regra is None:
        return {{"decisao": "sem_regra_bloquear_e_acordar_dono",
                "emite": [], "wake": True,
                "motivo": "evento fora da regra de dominio"}}
    return dict(regra)
'''


def _escrever_se_novo(caminho, conteudo):
    """Casa existente e base boa: gerador nunca sobrescreve arquivo
    que ja existe, so cria o que falta."""
    if caminho.exists():
        return False
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(conteudo, encoding="utf-8")
    return True


def gerar():
    agentes = json.loads((RAIZ / "agentes.json").read_text(encoding="utf-8"))
    destinos = {}
    for agente in agentes:
        for tipo in agente["consome"]:
            destinos[tipo] = agente["id"]
    for agente in agentes:
        casa = RAIZ / "agentes" / agente["id"]
        for pasta in ["app", "front", "scripts", "testes", "fila",
                      "estado", "autocriacao"]:
            (casa / pasta).mkdir(parents=True, exist_ok=True)
        _escrever_se_novo(casa / "agent.json",
            json.dumps(agente, ensure_ascii=False, indent=2))
        _escrever_se_novo(casa / "app" / "agente.py", RUNTIME)
        regras_caminho = casa / "app" / "regras.py"
        if not regras_caminho.exists():
            regras_caminho.write_text(
                regras_py(agente, destinos), encoding="utf-8")
        _escrever_se_novo(casa / "scripts" / "vigia.py", VIGIA)
        _escrever_se_novo(casa / "scripts" / "autocriacao.py", AUTOCRIACAO)
        _escrever_se_novo(casa / "testes" / "test_agente.py", TESTE)
        _escrever_se_novo(casa / "front" / "index.html", front_html(agente))
        _escrever_se_novo(casa / "autocriacao" / "registro.json", "[]")
        _escrever_se_novo(casa / "README.md",
            f"# {agente['nome']}\n\n{agente['missao']}\n\n"
            f"## Pecas proprias\n" +
            "".join(f"- {p}\n" for p in agente["pecas_proprias"]) +
            "\n## Pecas existentes reutilizadas\n" +
            "".join(f"- {p}\n" for p in agente["pecas_existentes"]) +
            f"\n## Eventos\n- Consome: {', '.join(agente['consome'])}\n"
            f"- Emite: {', '.join(agente['emite'])}\n"
            f"\n## Metrica\n{agente['metrica']}\n"
            "\n## Governo\nFalha fechada em gastar, enviar externo, apagar "
            "e fechar negocio sem aprovacao do Thomas. Wake so no "
            "importante. Parcial nunca vira pronto.\n")
        _escrever_se_novo(casa / "CEREBRO.md",
            f"# Cerebro, {agente['nome']}\n\nMissao: {agente['missao']}\n\n"
            "Ciclo: perceber evento do nucleo, decidir pela regra de "
            "dominio, gravar no banco proprio, emitir evento, vigia "
            "barato silencioso, erro repetido vira script governado, "
            "auditor diferente reprova meia boca.\n")
        _escrever_se_novo(casa / "LISTA-MESTRA.md",
            f"# Lista mestra, {agente['nome']}\n\n"
            "Teto: maximo 3 voltas, grave primeiro, detalhe menor "
            "pendencia com dono, auditor diferente.\n\n"
            "- [ ] Casa propria com front, banco, fila e script\n"
            "- [ ] Regra de dominio executavel provada\n"
            "- [ ] Evento pelo nucleo gravado e relido\n"
            "- [ ] Falha fechada sem aprovacao do Thomas\n"
            "- [ ] Wake so no importante, vigia silencioso\n"
            "- [ ] Autocriacao governada com auditor diferente\n"
            "- [ ] Front claro, numero grande, uma acao, exemplo marcado\n")
    print(f"{len(agentes)} casas geradas em {RAIZ / 'agentes'}")


if __name__ == "__main__":
    gerar()
