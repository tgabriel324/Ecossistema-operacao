#!/usr/bin/env python3
import json,pathlib,hashlib,subprocess,sys
root=pathlib.Path(__file__).resolve().parents[1]
m=json.loads((root/'manifest.json').read_text())
bad=[]
for x in m['files']:
 p=root/x['dest']
 if not p.exists(): bad.append((x['dest'],'missing')); continue
 if hashlib.sha256(p.read_bytes()).hexdigest()!=x['sha256'] or p.stat().st_size!=x['bytes']: bad.append((x['dest'],'hash_or_bytes'))
tracked=set(subprocess.check_output(['git','ls-files'],cwd=root,text=True).splitlines())
manifest={x['dest'] for x in m['files']}
print('manifest',len(manifest),'quarantine',len(m['quarantine']),'redactions',sum(x.get('redactions',0) for x in m['files']),'tracked',len(tracked),'governance_or_seed',len(tracked-manifest),'bad',len(bad))
for x in bad[:20]: print(x)
sys.exit(1 if bad else 0)
