#!/usr/bin/env python3
import json,os,sys
sys.path.insert(0,os.path.join(os.path.dirname(__file__),"..","app"))
from onboarding import conferir_publico, conferir_fixture
if __name__=="__main__":
    if len(sys.argv)<2: raise SystemExit("uso: conferir_publico.py site.com.br")
    print(json.dumps(conferir_publico(sys.argv[1]),ensure_ascii=False,indent=2))
