#!/usr/bin/env python3
"""Teste de carga exemplo marcado: centenas de milhares de eventos.

Prova fila duravel, dedup, idempotencia, limite de lote, retry,
dead letter, backup e rollback. Sem esta prova, nao chamar pronto
para milhares.
"""
import json
import sys
import tempfile
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "nucleo"))
from nucleo import Nucleo  # noqa: E402

TOTAL = 200_000
DESTINOS = ["gestor-cliente", "gestor-trafego", "operacao-fila",
            "dados-aprendizado", "suporte-sucesso"]


def rodar(total=TOTAL):
    tmp = Path(tempfile.mkdtemp(prefix="nyroh-carga-"))
    nucleo = Nucleo(tmp / "nucleo.db")
    inicio = time.time()
    novos = duplicados = 0
    for base in range(0, total, 10_000):
        lote = [{"id": f"exemplo-{i}", "tipo": "lead.qualificado",
                 "origem": "carga-exemplo",
                 "destino": DESTINOS[i % len(DESTINOS)],
                 "cliente_id": f"cliente-exemplo-{i % 5000}",
                 "payload": {"exemplo": True}}
                for i in range(base, min(base + 10_000, total))]
        r = nucleo.publicar_lote(lote)
        novos += r["novos"]
        duplicados += r["duplicados"]
    tempo_publicar = time.time() - inicio
    # Repetir enxurrada inteira: dedup tem que segurar tudo.
    inicio = time.time()
    repetidos = 0
    for base in range(0, total, 10_000):
        lote = [{"id": f"exemplo-{i}", "tipo": "lead.qualificado",
                 "origem": "carga-exemplo",
                 "destino": DESTINOS[i % len(DESTINOS)],
                 "cliente_id": f"cliente-exemplo-{i % 5000}",
                 "payload": {"exemplo": True}}
                for i in range(base, min(base + 10_000, total))]
        repetidos += nucleo.publicar_lote(lote)["duplicados"]
    tempo_dedup = time.time() - inicio
    # Consumo em lote limitado, sem acordar com tudo de uma vez.
    inicio = time.time()
    consumidos = 0
    for destino in DESTINOS:
        while True:
            lote = nucleo.pendentes_lote(destino, limite=1000)
            if not lote:
                break
            nucleo.consumir_lote([e["id"] for e in lote], destino)
            consumidos += len(lote)
    tempo_consumir = time.time() - inicio
    # Retry e dead letter.
    nucleo.publicar("lead.qualificado", "carga-exemplo",
                    "gestor-cliente", evento_id="exemplo-falha")
    for _ in range(3):
        resultado_falha = nucleo.falhar("exemplo-falha", "erro exemplo")
    assert resultado_falha["dead_letter"] is True
    # Backup, estrago, rollback, releitura.
    backup = nucleo.backup(tmp / "backup.db")
    nucleo.publicar("lead.qualificado", "carga-exemplo",
                    "gestor-cliente", evento_id="exemplo-depois-backup")
    rollback = nucleo.rollback(tmp / "backup.db")
    status = nucleo.status()
    assert novos == total and repetidos == total
    assert consumidos == total
    assert status["eventos"] == total + 1  # total + falha, sem pos backup
    assert status["dead_letter"] == 1
    relatorio = {
        "exemplo": True, "total_eventos": total, "novos": novos,
        "duplicados_na_repeticao": repetidos, "consumidos": consumidos,
        "tempo_publicar_segundos": round(tempo_publicar, 2),
        "tempo_dedup_segundos": round(tempo_dedup, 2),
        "tempo_consumir_lote_segundos": round(tempo_consumir, 2),
        "eventos_por_segundo_publicar": round(total / tempo_publicar),
        "dead_letter": status["dead_letter"],
        "backup_sha256": backup["sha256"][:16],
        "rollback_status": rollback["status"],
    }
    destino = RAIZ / "relatorios" / "carga-exemplo.json"
    destino.write_text(json.dumps(relatorio, ensure_ascii=False, indent=2),
                       encoding="utf-8")
    print(json.dumps(relatorio, ensure_ascii=False, indent=2))
    return relatorio


if __name__ == "__main__":
    rodar()
