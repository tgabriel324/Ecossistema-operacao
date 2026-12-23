#!/usr/bin/env python3
"""Prova local ponta a ponta, dado exemplo rotulado, zero rede externa."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from nivel_mercado import *

BASE = Path(__file__).resolve().parents[1]

def main():
    db_path = BASE / "estado-exemplo.db"
    if db_path.exists(): db_path.unlink()
    for suffix in ("-wal", "-shm", ".audit-head.json", ".memory-head.json"):
        p = Path(str(db_path) + suffix)
        if p.exists(): p.unlink()
    db = DB(db_path); sec = Security(db)
    token_sistema = sec.issue_token("sistema", issuer_secret=sec._auth_secret, role="operador")
    obs = Observability(db, security=sec, actor="sistema", role="operador", auth_token=token_sistema)
    q = Queue(db, security=sec, actor="sistema", role="operador", auth_token=token_sistema)
    cost = CostLedger(db, security=sec, actor="sistema", role="operador", auth_token=token_sistema)
    mem = VersionedMemory(db, security=sec)
    ev = Evaluator(db, security=sec, actor="sistema", role="operador", auth_token=token_sistema)
    with obs.span("demo.ecossistema", cliente="exemplo", token="nao-vaza"):
        chaos = Chaos(q); dup = chaos.duplicate_delivery("lead_exemplo", {"nome": "Empresa Exemplo"}, tenant="cliente-exemplo", times=20)
        crash = chaos.crash_without_ack(tenant="cliente-exemplo"); q.ack(crash["job"]["id"], crash["job"]["lease_token"])
        q.enqueue("tarefa_exemplo", {"acao": "revisar"}, tenant="cliente-exemplo")
        approval = sec.request_approval("gastar", "gestor-trafego", {"valor_exemplo": 10}, auth_token=sec.issue_token("gestor-trafego", issuer_secret=sec._auth_secret, role="agente"))
        blocked = sec.authorize("gestor-trafego", "agente", "gastar", auth_token=sec.issue_token("gestor-trafego", issuer_secret=sec._auth_secret, role="agente"))
        cost.record("vigia", "operacao-fila", "cliente-exemplo", "script", cost_brl=0.001, duration_ms=4)
        cost.record("julgar_lead", "gestor-cliente", "cliente-exemplo", "llm", tokens=320, cost_brl=0.04, duration_ms=900)
        mem.put("cliente-exemplo", "perfil", {"nicho": "pelicula", "cidade": "Belo Horizonte"}, "onboarding", auth_token=sec.issue_token("onboarding", issuer_secret=sec._auth_secret, role="agente"))
        mem.put("cliente-exemplo", "perfil", {"nicho": "pelicula", "cidade": "Sao Paulo"}, "onboarding", auth_token=sec.issue_token("onboarding", issuer_secret=sec._auth_secret, role="agente"))
        mem.rollback("cliente-exemplo", "perfil", 1, actor="onboarding", auth_token=sec.issue_token("onboarding", issuer_secret=sec._auth_secret, role="agente"))
        evaluation = ev.run("oferta-exemplo", [
            {"name": "preco", "input": "oferta", "contains": ["R$ 1.000"], "not_contains": ["garantia de resultado"]},
            {"name": "sem_ia_venda", "input": "oferta", "contains": ["operacao"], "not_contains": ["inteligencia artificial"]},
        ], lambda x: "Operacao completa por R$ 1.000 por mes, sem promessa milagrosa", baseline_score=1.0)
        integrations = [a.execute("ler", {"exemplo": True}, auth_token=sec.issue_token("agente", issuer_secret=sec._auth_secret, role="agente")) for a in adapters(sec)]
        auto = Autocreation(db, security=sec, actor="arquiteto", role="agente",
                            auth_token=sec.issue_token("arquiteto", issuer_secret=sec._auth_secret, role="agente"))
        pid = auto.propose("classificar_sinal_exemplo", "arquiteto",
            "import json,sys; d=json.load(sys.stdin); print(json.dumps({'quente': d.get('preco', False)}))")
        sandbox = auto.sandbox_test(pid, [{"input": {"preco": True}, "expected": {"quente": True}}])
        auto.approve(pid, "auditor-guardiao", auth_token=sec.issue_token("auditor-guardiao", issuer_secret=sec._auth_secret, role="auditor")); auto.promote(pid, auth_token=sec.issue_token("auditor-guardiao", issuer_secret=sec._auth_secret, role="auditor"))
    backup = db.backup(BASE / "relatorios" / "backup-exemplo.db", security=sec, actor="sistema", role="operador", auth_token=token_sistema)
    state = dashboard_state(db, security=sec, actor="sistema", role="operador", auth_token=token_sistema)
    report = {"rotulo": state["rotulo"], "duplicidade_caos": dup, "crash_recuperado": crash["reclaimed_same_job"],
              "gasto_sem_aprovacao": blocked, "aprovacao_pendente_exemplo": approval,
              "avaliacao": {k: evaluation[k] for k in ("score", "passed", "total", "regression", "approved")},
              "integracoes": [{"adapter": i["adapter"], "dry_run": i["dry_run"], "network_called": i["network_called"]} for i in integrations],
              "autocriacao": {"sandbox_passed": sandbox["passed"], "status": auto.status(pid)["status"]},
              "backup_sha256": backup["sha256"], "estado": state}
    (BASE / "front" / "index.html").write_text(render_dashboard(state), encoding="utf-8")
    (BASE / "front" / "estado-exemplo.json").write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    (BASE / "relatorios" / "demo-exemplo.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2)); db.close()

if __name__ == "__main__": main()
