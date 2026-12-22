#!/usr/bin/env python3
import json,os,sys
sys.path.insert(0,os.path.join(os.path.dirname(__file__),"..","app"))
from onboarding import Loja
if __name__=="__main__":
    eventos=Loja().vigia()
    if eventos: print(json.dumps({"wake":True,"eventos":eventos},ensure_ascii=False))
