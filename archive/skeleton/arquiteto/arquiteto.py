#!/usr/bin/env python3
"""Agente Arquiteto: cria agentes especializados a partir do esqueleto mae.

Governo: o cerebro sugere, as regras decidem, as travas executam,
a memoria registra, Thomas aprova o que muda o mundo.
Wake so no importante. Erro repetido vira script barato testado.
Parcial nunca vira pronto. Guardiao de Qualidade Maxima reprova meia boca.
"""
import argparse, json, re, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
FABRICA = Path.home() / "workspace/agente-molde-perfeito/fabrica.py"
GUARDIAO = Path.home() / "workspace/guardiao-qualidade-maxima/guardiao.py"
COMPARTILHADAS = ["missao e dono", "limite e aprovacao", "cerebro da funcao",
    "memoria tipada", "fila duravel", "wake barato, script vigia repetido",
    "registro e trace", "autocriacao governada", "Guardiao de Qualidade Maxima",
    "auditor diferente com olho de dono", "piloto supervisionado"]

def agora():
    return datetime.now(timezone.utc).isoformat()

def registrar(evento, detalhe):
    linha = {"quando": agora(), "evento": evento, "detalhe": detalhe}
    with open(RAIZ / "registro.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(linha, ensure_ascii=False) + "\n")
    return linha

def slug(nome):
    return re.sub(r"[^a-z0-9]+", "-", nome.lower()).strip("-")

FRONT = """<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<title>{nome}</title><style>
body{{font-family:system-ui,sans-serif;background:#fafaf7;color:#1c1c1a;margin:0;padding:48px}}
.numero{{font-size:96px;font-weight:700;line-height:1}}
.acao{{background:#1c1c1a;color:#fff;border:0;border-radius:14px;padding:18px 28px;font-size:20px}}
.mut{{color:#6b6b66;font-size:20px}}</style></head><body>
<p class="mut">{nome} · piloto supervisionado</p>
<div class="numero">0</div><p class="mut">itens aguardando voce. {funcao}</p>
<button class="acao">Ver proxima acao</button>
<p class="mut">Dado de exemplo marcado como exemplo. Nada mocado como real.</p>
</body></html>
"""

VIGIA = '''#!/usr/bin/env python3
"""Vigia barato: silencio sem novidade, wake so no importante."""
import json, sys
from pathlib import Path
def main():
    fila = Path(__file__).resolve().parent.parent / "fila.json"
    itens = json.loads(fila.read_text()) if fila.exists() else []
    graves = [i for i in itens if i.get("grave")]
    if not graves:
        return 0  # silencio, nenhum wake gasto
    print(json.dumps({"acordar": True, "motivo": "item grave", "itens": graves}))
    return 2
if __name__ == "__main__":
    sys.exit(main())
'''

TESTE_AGENTE = '''import json, subprocess, sys, unittest
from pathlib import Path
RAIZ = Path(__file__).resolve().parent.parent
class TestAgente(unittest.TestCase):
    def test_especializacao_completa(self):
        d = json.loads((RAIZ / "especializacao.json").read_text())
        for campo in ["nome","funcao","pecas_proprias","pecas_compartilhadas",
                      "front","banco","wake","criterio_pronto","piloto"]:
            self.assertTrue(d.get(campo), campo)
        self.assertIn("Guardiao de Qualidade Maxima", d["pecas_compartilhadas"])
    def test_front_e_banco_existem(self):
        self.assertTrue((RAIZ / "front/index.html").is_file())
        self.assertIn("CREATE TABLE", (RAIZ / "banco/schema.sql").read_text())
    def test_vigia_silencioso_sem_grave(self):
        r = subprocess.run([sys.executable, str(RAIZ / "scripts/vigia.py")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout.strip(), "")
if __name__ == "__main__":
    unittest.main()
'''

def criar(args):
    destino = Path(args.destino).expanduser()
    if destino.exists() and any(destino.iterdir()):
        print(f"REPROVADO: destino ja existe e nao esta vazio: {destino}"); return 1
    destino.mkdir(parents=True, exist_ok=True)
    # 1. Base vem do esqueleto mae, nunca reinventada aqui.
    r = subprocess.run([sys.executable, str(FABRICA), "gerar", "--destino", str(destino),
                        "--nome", args.nome, "--tipo", args.tipo, "--funcao", args.funcao],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print("REPROVADO: fabrica do esqueleto mae falhou"); print(r.stdout[-2000:]); print(r.stderr[-2000:])
        return 1
    # 2. Camada de especializacao do arquiteto.
    pecas = [p.strip() for p in args.pecas.split(",") if p.strip()]
    esp = {"nome": args.nome, "slug": slug(args.nome), "funcao": args.funcao,
           "dono": "Thomas aprova o que muda o mundo",
           "limite": "nao gastar, nao enviar externo, nao apagar, nao fechar negocio sem sim especifico",
           "pecas_proprias": pecas, "pecas_compartilhadas": COMPARTILHADAS,
           "front": "front/index.html, URL propria quando publicado com sim de Thomas",
           "banco": "banco/schema.sql, banco proprio da casa do agente",
           "wake": "script vigia barato, silencio sem novidade, wake so grave, dinheiro, cliente ou risco",
           "criterio_pronto": ["referencia ou imagem primeiro", "lista mestra congelada",
               "print aberto comparado", "prova no lugar real", "dado gravado e relido",
               "auditor diferente com olho de dono aprovou", "zero parcial e zero nao"],
           "piloto": "supervisionado, Thomas ve quente, preco, objecao e aprovacao fora de padrao",
           "autocriacao": "erro repetido vira script candidato, teste caso ruim e bom, auditor diferente aprova, registro e revogacao",
           "criado_em": agora(), "base": "esqueleto mae via fabrica.py"}
    (destino / "especializacao.json").write_text(json.dumps(esp, ensure_ascii=False, indent=2))
    (destino / "front").mkdir(exist_ok=True)
    (destino / "front/index.html").write_text(FRONT.format(nome=args.nome, funcao=args.funcao))
    (destino / "banco").mkdir(exist_ok=True)
    (destino / "banco/schema.sql").write_text(
        f"-- Banco proprio de {args.nome}. Migracao aditiva, backup antes.\n"
        "CREATE TABLE IF NOT EXISTS itens (id TEXT PRIMARY KEY, estado TEXT, "
        "dono TEXT, criado_em TEXT, prova TEXT);\n"
        "CREATE TABLE IF NOT EXISTS decisoes (id TEXT PRIMARY KEY, item_id TEXT, "
        "decisao TEXT, aprovador TEXT, quando TEXT);\n")
    (destino / "scripts").mkdir(exist_ok=True)
    (destino / "scripts/vigia.py").write_text(VIGIA)
    (destino / "fila.json").write_text("[]")
    (destino / "autocriacao.json").write_text(json.dumps(
        {"registro": [], "regra": esp["autocriacao"]}, ensure_ascii=False, indent=2))
    (destino / "testes").mkdir(exist_ok=True)
    (destino / "testes/test_agente.py").write_text(TESTE_AGENTE)
    (destino / "LISTA-MESTRA.md").write_text(
        f"# Lista mestra congelada, {args.nome}\n\nFuncao: {args.funcao}\n\n" +
        "\n".join(f"- [ ] {c}" for c in esp["criterio_pronto"]) +
        "\n\nParcial nunca vira pronto. Auditor diferente com olho de dono.\n")
    registrar("agente_criado", {"nome": args.nome, "destino": str(destino), "pecas": pecas})
    print(json.dumps({"criado": args.nome, "destino": str(destino),
                      "pecas_proprias": pecas, "proximo": "piloto supervisionado, Guardiao antes de pronto"},
                     ensure_ascii=False))
    return 0

def aprender_erro(args):
    """Erro repetido vira script barato. So promove se reprovar o ruim e aprovar o bom."""
    if args.auditor.lower() == args.construtor.lower():
        print("REPROVADO: auditor precisa ser diferente do construtor"); return 1
    nome = slug(args.erro)
    cand = RAIZ / "autocriacao/candidatos" / f"{nome}.py"
    cand.write_text(
        "#!/usr/bin/env python3\nimport re, sys\nfrom pathlib import Path\n"
        f"PADRAO = re.compile({args.padrao!r})\n"
        "def main():\n"
        "    texto = Path(sys.argv[1]).read_text(errors='ignore')\n"
        "    if PADRAO.search(texto):\n"
        f"        print('REPROVADO: {args.erro}'); return 1\n"
        "    print('ok'); return 0\n"
        "if __name__ == '__main__':\n    sys.exit(main())\n")
    ruim = subprocess.run([sys.executable, str(cand), args.caso_ruim], capture_output=True, text=True)
    bom = subprocess.run([sys.executable, str(cand), args.caso_bom], capture_output=True, text=True)
    if ruim.returncode == 0 or bom.returncode != 0:
        registrar("autocriacao_reprovada", {"erro": args.erro, "ruim": ruim.returncode, "bom": bom.returncode})
        print(f"REPROVADO: candidato nao separa ruim de bom (ruim={ruim.returncode}, bom={bom.returncode}). Fica em candidatos, nao promove.")
        return 1
    destino = RAIZ / "scripts" / f"{nome}.py"
    destino.write_text(cand.read_text())
    reg_path = RAIZ / "autocriacao/registro.json"
    reg = json.loads(reg_path.read_text()) if reg_path.exists() else []
    reg.append({"erro": args.erro, "script": str(destino), "construtor": args.construtor,
                "auditor": args.auditor, "quando": agora(), "revogavel": True,
                "prova": {"caso_ruim_reprovado": True, "caso_bom_aprovado": True}})
    reg_path.write_text(json.dumps(reg, ensure_ascii=False, indent=2))
    registrar("autocriacao_promovida", {"erro": args.erro, "script": str(destino)})
    print(json.dumps({"promovido": str(destino), "wake": "script vigia, agente so acorda no grave"},
                     ensure_ascii=False))
    return 0

def conferir(args):
    r = subprocess.run([sys.executable, str(GUARDIAO), args.entrega], capture_output=True, text=True)
    print(r.stdout.strip()); print(r.stderr.strip(), file=sys.stderr)
    registrar("guardiao_conferido", {"entrega": args.entrega, "exit": r.returncode})
    return r.returncode

def fila(args):
    p = RAIZ / "fila/fila.json"
    itens = json.loads(p.read_text()) if p.exists() else []
    if args.acao == "adicionar":
        itens.append({"pedido": args.pedido, "grave": bool(args.grave), "quando": agora()})
        p.write_text(json.dumps(itens, ensure_ascii=False, indent=2))
        registrar("fila_adicionar", {"pedido": args.pedido})
    print(json.dumps(itens, ensure_ascii=False, indent=2))
    return 0

def main():
    ap = argparse.ArgumentParser(description="Agente Arquiteto, criador de agentes especializados")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("criar"); c.add_argument("--nome", required=True)
    c.add_argument("--funcao", required=True); c.add_argument("--pecas", required=True)
    c.add_argument("--destino", required=True)
    c.add_argument("--tipo", default="generico",
                   choices=["cliente","financeiro","funil","generico","producao","trafego"])
    c.set_defaults(fn=criar)
    a = sub.add_parser("aprender-erro"); a.add_argument("--erro", required=True)
    a.add_argument("--padrao", required=True); a.add_argument("--caso-ruim", required=True)
    a.add_argument("--caso-bom", required=True); a.add_argument("--construtor", required=True)
    a.add_argument("--auditor", required=True); a.set_defaults(fn=aprender_erro)
    g = sub.add_parser("conferir"); g.add_argument("entrega"); g.set_defaults(fn=conferir)
    f = sub.add_parser("fila"); f.add_argument("acao", choices=["adicionar","listar"])
    f.add_argument("--pedido", default=""); f.add_argument("--grave", action="store_true")
    f.set_defaults(fn=fila)
    args = ap.parse_args()
    return args.fn(args)

if __name__ == "__main__":
    sys.exit(main())
