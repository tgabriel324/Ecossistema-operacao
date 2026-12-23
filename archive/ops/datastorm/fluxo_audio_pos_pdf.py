#!/usr/bin/env python3
"""Fluxo de áudio pós-PDF. DESATIVADO por ordem do Thomas em 12/12/2026.
Ativar só depois da API do ElevenLabs open source dele, com voz e roteiro aprovados.
Este script só lista candidatos, nunca gera nem envia áudio enquanto ATIVO for False.
"""
import json, pathlib
ATIVO = False
BASE = pathlib.Path.home() / "workspace/datastorm-pipeline"

def candidatos():
    d = json.loads((BASE / "registro-pipeline.json").read_text(encoding="utf-8"))
    return [l.get("empresa") for l in d.get("leads", []) if l.get("etapa") == "pdf_enviado"]

if __name__ == "__main__":
    print("Fluxo de áudio DESATIVADO. Candidatos futuros:", candidatos())
