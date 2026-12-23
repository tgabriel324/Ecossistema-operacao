#!/usr/bin/env python3
import pathlib, sys, re, subprocess

root = pathlib.Path(__file__).resolve().parents[1]

ARCHIVE_MAP = [
    ("skeleton/", "archive/skeleton/"),
    ("ops/", "archive/ops/"),
    ("agents/ecossistema/nivel-mercado/", "archive/agents_ecossistema_nivel-mercado/"),
    ("packages/gestor-trafego-construido/tests/frente-b-volta", "archive/gestor-trafego-voltas/frente-b-volta"),
]

def resolve_path(rel: str) -> pathlib.Path:
    direct = root / rel
    if direct.exists():
        return direct
    for old_prefix, new_prefix in ARCHIVE_MAP:
        if rel.startswith(old_prefix):
            mapped = root / (new_prefix + rel[len(old_prefix):])
            if mapped.exists():
                return mapped
    return direct

def list_project_files() -> list[str]:
    try:
        out = subprocess.check_output(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
            cwd=root,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        return out.splitlines()
    except Exception:
        skip = {".git", "node_modules", "dist", "data", "__pycache__"}
        files: list[str] = []
        for p in root.rglob("*"):
            if not p.is_file():
                continue
            if any(part in skip for part in p.parts):
                continue
            files.append(p.relative_to(root).as_posix())
        return sorted(files)

required = [
    "README.md",
    "docs/entrada-raphael/00-COMECE-AQUI.md",
    "agents/ecossistema/README.md",
    "archive/skeleton/molde-perfeito/README.md",
    "archive/README.md",
    "boilerplates/empresa/BOILERPLATE.md",
    "manifest.json",
    "scripts/verify_manifest.py",
    "server.ts",
    "server/db.ts",
    "server/auth.ts",
    "server/security.ts",
    "server/integrations.ts",
    "src/App.tsx",
    "src/components/ClientPortal.tsx",
    "src/components/InternalCockpit.tsx",
]
missing = [x for x in required if not (root / x).exists()]
agents = sorted(p.name for p in (root / "agents/ecossistema/agentes").iterdir() if p.is_dir())
sem_teste = [a for a in agents if not list((root / "agents/ecossistema/agentes" / a / "testes").glob("test_*.py"))]
skip_dirs = {".git", "node_modules", "dist", "data"}
scripts = [
    p for p in root.rglob("*")
    if p.is_file() and not any(part in skip_dirs for part in p.parts) and p.suffix in {".py", ".js", ".mjs", ".ts", ".tsx", ".sh"}
]
tracked = list_project_files()
estado_exec = [x for x in tracked if "/estado/trilhas/" in x]

links = []
for rel in ["README.md", "docs/entrada-raphael/00-COMECE-AQUI.md"]:
    text = (root / rel).read_text()
    for target in re.findall(r"\]\(([^)]+)\)", text):
        if target.startswith(("http", "#")):
            continue
        clean = target.split("#")[0]
        resolved = (root / rel).parent.joinpath(clean).resolve()
        if not resolved.exists():
            # Allow documented archive fallback for legacy docs
            rel_from_root = str(resolved.relative_to(root)) if str(resolved).startswith(str(root)) else clean
            if not resolve_path(rel_from_root).exists():
                links.append((rel, target))

print("agentes", len(agents), agents)
print("scripts", len(scripts))
print("tracked", len(tracked))
print("faltando", missing)
print("sem_teste", sem_teste)
print("estado_execucao", estado_exec)
print("links_quebrados", links)
sys.exit(1 if missing or len(agents) != 13 or sem_teste or estado_exec or links or not scripts else 0)
