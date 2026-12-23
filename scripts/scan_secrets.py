#!/usr/bin/env python3
import pathlib, re, sys, subprocess

root = pathlib.Path(__file__).resolve().parents[1]
patterns = {
    "openai": r"sk-[A-Za-z0-9_-]{20,}",
    "github": r"(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})",
    "aws": r"AKIA[0-9A-Z]{16}",
    "private_key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "google": r"AIza[0-9A-Za-z_-]{20,}",
    "bearer": r"(?i)Bearer\s+[A-Za-z0-9._-]{24,}",
    "url_credential": r"https?://[^/\s:@]+:[^/\s:@]+@",
    "secret_assign": r'(?i)(api[_-]?key|access[_-]?token|client[_-]?secret|password)\s*[:=]\s*["\'](?!example|teste|test|fake|dummy|placeholder|SEU_|nyroh-demo)[^"\']{12,}["\']',
}
allow_fixture = ("example.com", "99999", "123456", "SEU_NUMERO", "nyroh-demo")
allow_files = {
    ("agents/ecossistema/agentes/bibliotecario-distribuidor/testes/test_bibliotecario.py", "url_credential"),
    ("packages/gestor-trafego-construido/tests/volta2-furos.test.js", "secret_assign"),
    ("tests/qa.ts", "secret_assign"),
}

def list_files() -> list[str]:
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

bad = []
files = list_files()
for rel in files:
    p = root / rel
    if not p.exists():
        continue
    if p.name.startswith(".env") and p.name != ".env.example":
        bad.append((rel, "env"))
        continue
    if p.suffix in {".db", ".db-wal", ".db-shm", ".jpg", ".png"}:
        continue
    text = p.read_bytes().decode("utf-8", "ignore")
    for name, pat in patterns.items():
        for m in re.finditer(pat, text):
            if any(a in m.group(0) for a in allow_fixture):
                continue
            if (rel, name) not in allow_files:
                bad.append((rel, name))

print("arquivos", len(files), "segredos", len(bad))
for x in bad[:30]:
    print(x)
sys.exit(1 if bad else 0)
