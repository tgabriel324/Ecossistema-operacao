#!/usr/bin/env python3
import pathlib,sys,re,subprocess
root=pathlib.Path(__file__).resolve().parents[1]
required=["README.md","docs/entrada-raphael/00-COMECE-AQUI.md","agents/ecossistema/README.md","skeleton/molde-perfeito/README.md","boilerplates/empresa/BOILERPLATE.md","vektor/HIERARQUIA-OFICIAL.md","manifest.json","scripts/verify_manifest.py"]
missing=[x for x in required if not (root/x).exists()]
agents=sorted(p.name for p in (root/"agents/ecossistema/agentes").iterdir() if p.is_dir())
sem_teste=[a for a in agents if not list((root/"agents/ecossistema/agentes"/a/"testes").glob("test_*.py"))]
scripts=[p for p in root.rglob("*") if p.is_file() and ".git" not in p.parts and p.suffix in {".py",".js",".mjs",".ts",".tsx",".sh"}]
tracked=subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard'],cwd=root,text=True).splitlines()
estado_exec=[x for x in tracked if '/estado/trilhas/' in x]
links=[]
for rel in ['README.md','docs/entrada-raphael/00-COMECE-AQUI.md']:
 text=(root/rel).read_text()
 for target in re.findall(r'\]\(([^)]+)\)',text):
  if target.startswith(('http','#')): continue
  if not (root/rel).parent.joinpath(target.split('#')[0]).resolve().exists(): links.append((rel,target))
print("agentes",len(agents),agents); print("scripts",len(scripts)); print("tracked",len(tracked)); print("faltando",missing); print("sem_teste",sem_teste); print("estado_execucao",estado_exec); print("links_quebrados",links)
sys.exit(1 if missing or len(agents)!=13 or sem_teste or estado_exec or links or not scripts else 0)
