#!/usr/bin/env python3
import json, pathlib, hashlib, subprocess, sys

root = pathlib.Path(__file__).resolve().parents[1]

sys.path.insert(0, str(root / "scripts"))
from mapa_arquivo import achar as resolve_manifest_path

# O manifesto guarda como cada arquivo chegou. O que mudou depois, de
# proposito, fica em manifest-mudancas.json com o hash novo e o motivo.
# Mudanca que nao esta la reprova. Para registrar: --registrar "motivo".
MUDANCAS = root / "manifest-mudancas.json"
mudancas = json.loads(MUDANCAS.read_text(encoding="utf-8")) if MUDANCAS.exists() else {}
registrar = sys.argv[2] if len(sys.argv) == 3 and sys.argv[1] == "--registrar" else None


def normal(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()
    for old_prefix, new_prefix in ARCHIVE_MAP:
        if dest.startswith(old_prefix):
            mapped = root / (new_prefix + dest[len(old_prefix):])
            if mapped.exists():
                return mapped, True
    return direct, False

def list_tracked() -> set[str]:
    try:
        out = subprocess.check_output(["git", "ls-files"], cwd=root, stderr=subprocess.DEVNULL, text=True)
        return set(out.splitlines())
    except Exception:
        skip = {".git", "node_modules", "dist", "data", "__pycache__"}
        return {
            p.relative_to(root).as_posix()
            for p in root.rglob("*")
            if p.is_file() and not any(part in skip for part in p.parts)
        }

m = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
bad = []
archived_ok = 0
tracked = list_tracked()
mudados = 0
for x in m["files"]:
    p, was_archived = resolve_manifest_path(x["dest"])
    # Arquivo que so existe nesta maquina conta como ausente, igual no CI.
    agora = normal(p) if p.exists() and p.relative_to(root).as_posix() in tracked else None
    if agora != x["sha256"]:
        if registrar and mudancas.get(x["dest"], {"sha256": ""})["sha256"] != agora:
            mudancas[x["dest"]] = {"sha256": agora, "motivo": registrar}
        if x["dest"] in mudancas and mudancas[x["dest"]]["sha256"] in (None, agora):
            mudados += 1
            continue
        bad.append((x["dest"], "hash_or_bytes" if agora else "missing"))
        continue
    if was_archived:
        archived_ok += 1

manifest = {x["dest"] for x in m["files"]}
print(
    "manifest", len(manifest),
    "archived_ok", archived_ok,
    "mudados_com_motivo", mudados,
    "quarantine", len(m.get("quarantine", [])),
    "redactions", sum(x.get("redactions", 0) for x in m["files"]),
    "tracked", len(tracked),
    "governance_or_seed", len(tracked - manifest),
    "bad", len(bad),
)
if registrar:
    MUDANCAS.write_text(json.dumps(mudancas, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
for x in bad[:20]:
    print(x)
sys.exit(1 if bad else 0)
