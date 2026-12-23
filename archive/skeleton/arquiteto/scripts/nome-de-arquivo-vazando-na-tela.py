#!/usr/bin/env python3
import re, sys
from pathlib import Path
PADRAO = re.compile('[a-z]+_[a-z]+_capa')
def main():
    texto = Path(sys.argv[1]).read_text(errors='ignore')
    if PADRAO.search(texto):
        print('REPROVADO: nome de arquivo vazando na tela'); return 1
    print('ok'); return 0
if __name__ == '__main__':
    sys.exit(main())
