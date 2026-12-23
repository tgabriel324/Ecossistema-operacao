#!/usr/bin/env python3
import json, pathlib, hashlib, subprocess, sys

root = pathlib.Path(__file__).resolve().parents[1]

ARCHIVE_MAP = [
    ("skeleton/", "archive/skeleton/"),
    ("ops/", "archive/ops/"),
    ("agents/ecossistema/nivel-mercado/", "archive/agents_ecossistema_nivel-mercado/"),
    ("packages/gestor-trafego-construido/tests/frente-b-volta", "archive/gestor-trafego-voltas/frente-b-volta"),
]

def resolve_manifest_path(dest: str) -> tuple[pathlib.Path, bool]:
    direct = root / dest
    if direct.exists():
        return direct, False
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

m = json.loads((root / "manifest.json").read_text())
bad = []
archived_ok = 0
for x in m["files"]:
    p, was_archived = resolve_manifest_path(x["dest"])
    if not p.exists():
        bad.append((x["dest"], "missing"))
        continue
    if hashlib.sha256(p.read_bytes()).hexdigest() != x["sha256"] or p.stat().st_size != x["bytes"]:
        bad.append((x["dest"], "hash_or_bytes"))
        continue
    if was_archived:
        archived_ok += 1

tracked = list_tracked()
manifest = {x["dest"] for x in m["files"]}
print(
    "manifest", len(manifest),
    "archived_ok", archived_ok,
    "quarantine", len(m.get("quarantine", [])),
    "redactions", sum(x.get("redactions", 0) for x in m["files"]),
    "tracked", len(tracked),
    "governance_or_seed", len(tracked - manifest),
    "bad", len(bad),
)
for x in bad[:20]:
    print(x)
sys.exit(1 if bad else 0)
