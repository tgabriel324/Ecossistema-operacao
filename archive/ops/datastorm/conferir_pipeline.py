#!/usr/bin/env python3
"""Conferência determinística do cérebro do pipeline DataStorm.
Lê registro-pipeline.json e lista ações pendentes, sem IA e sem rede.
Uso: python3 conferir_pipeline.py [--json]
"""
import json, sys, datetime, pathlib
BASE = pathlib.Path.home() / "workspace/datastorm-pipeline"
REG = BASE / "registro-pipeline.json"

def main():
    d = json.loads(REG.read_text(encoding="utf-8"))
    leads = d.get("leads", [])
    pend = []
    for l in leads:
        etapa = l.get("etapa", "")
        empresa = l.get("empresa", "?")
        status = (l.get("status") or "").lower()
        if etapa in ("fila_a", "pdf_em_producao"):
            pend.append({"acao": "produzir_pdf", "empresa": empresa, "etapa": etapa})
        elif etapa == "pdf_pronto":
            pend.append({"acao": "enviar_pdf_ou_refazer", "empresa": empresa, "etapa": etapa,
                         "obs": "refazer" if "refazer" in status else "enviar"})
        elif etapa == "fila_b":
            pend.append({"acao": "enviar_proposta_melhorada", "empresa": empresa, "etapa": etapa})
        elif etapa == "pdf_enviado" and "follow-up" not in status and "follow up" not in status:
            pend.append({"acao": "conferir_followup_1h", "empresa": empresa, "etapa": etapa})
        elif etapa == "respondeu_ao_pdf_aguardando_thomas":
            pend.append({"acao": "thomas_assume", "empresa": empresa, "etapa": etapa})
    out = {"atualizado_em": d.get("atualizado_em"), "total_leads": len(leads),
           "pendencias": pend, "total_pendencias": len(pend)}
    if "--json" in sys.argv:
        print(json.dumps(out, ensure_ascii=False, indent=1))
    else:
        print(f"Cérebro atualizado em {out['atualizado_em']}, {len(leads)} leads, {len(pend)} pendências")
        for p in pend:
            print(f"- {p['acao']}: {p['empresa']} ({p['etapa']}) {p.get('obs','')}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
