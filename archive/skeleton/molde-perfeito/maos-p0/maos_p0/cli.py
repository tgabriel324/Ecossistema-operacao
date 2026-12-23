"""CLI unica das maos P0. Saida JSON, codigo de saida 0 aprovado, 1 reprovado.

Nenhum comando envia mensagem externa, gasta, apaga ou fecha negocio.
Gateway executa so simulado e registrado localmente.
"""
import argparse
import json
import sys
from pathlib import Path

from . import boilerplates, contexto, delegacao, falhas, policy, qa, saude, skills
from .blackboard import Blackboard
from .fila import Fila
from .gateway import Gateway
from .trace import Trace


def _ler_json(caminho):
    return json.loads(Path(caminho).read_text(encoding="utf-8"))


def _imprimir(objeto, aprovado=True):
    print(json.dumps(objeto, ensure_ascii=False, indent=2))
    return 0 if aprovado else 1


def main(argv=None):
    ap = argparse.ArgumentParser(prog="maos", description="Maos P0 dos agentes, mecanico e local")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("contexto"); p.add_argument("--entrada", required=True)
    p = sub.add_parser("delegacao"); p.add_argument("--entrada", required=True)
    p = sub.add_parser("policy"); p.add_argument("--entrada", required=True)
    p.add_argument("--aprovacao")
    p = sub.add_parser("qa-texto"); p.add_argument("--arquivo", required=True)
    p.add_argument("--preco-proibido", action="store_true"); p.add_argument("--base-dir")
    p = sub.add_parser("qa-front"); p.add_argument("--arquivo", required=True)
    p.add_argument("--elementos", default="")
    sub.add_parser("falhas")
    p = sub.add_parser("skills"); p.add_argument("acao", choices=["listar", "mostrar"])
    p.add_argument("nome", nargs="?")
    p = sub.add_parser("boilerplate"); p.add_argument("acao", choices=["listar", "gerar"])
    p.add_argument("tipo", nargs="?"); p.add_argument("--entrada")
    p = sub.add_parser("saude"); p.add_argument("--fila"); p.add_argument("--blackboard")
    p.add_argument("--trace"); p.add_argument("--missao")
    p.add_argument("--heartbeat-vigia", type=float)
    p = sub.add_parser("fila"); p.add_argument("--db", required=True)
    p.add_argument("acao", choices=["enfileirar", "claim", "listar", "concluir", "falhar", "cancelar"])
    p.add_argument("--entidade"); p.add_argument("--tipo", default="missao")
    p.add_argument("--dono"); p.add_argument("--job", type=int)
    p.add_argument("--prioridade", type=int, default=0); p.add_argument("--erro")
    p.add_argument("--papel")
    p = sub.add_parser("blackboard"); p.add_argument("--db", required=True)
    p.add_argument("acao", choices=["adicionar", "listar", "resumo"])
    p.add_argument("--missao", required=True); p.add_argument("--tipo")
    p.add_argument("--titulo"); p.add_argument("--fonte"); p.add_argument("--autor")
    p = sub.add_parser("gateway"); p.add_argument("--db", required=True)
    p.add_argument("acao", choices=["catalogo", "executar"])
    p.add_argument("--ferramenta"); p.add_argument("--args", default="{}")
    p.add_argument("--chave"); p.add_argument("--permissao")
    p = sub.add_parser("trace"); p.add_argument("--db", required=True)
    p.add_argument("acao", choices=["registrar", "custo", "listar"])
    p.add_argument("--entrada"); p.add_argument("--tipo"); p.add_argument("--risco")

    args = ap.parse_args(argv)
    try:
        if args.cmd == "contexto":
            pacote = contexto.montar_pacote(_ler_json(args.entrada))
            return _imprimir(pacote, pacote["status"] == "pronto")
        if args.cmd == "delegacao":
            resultado = delegacao.validar_contrato(_ler_json(args.entrada))
            return _imprimir(resultado, resultado["aprovado"])
        if args.cmd == "policy":
            aprovacao = _ler_json(args.aprovacao) if args.aprovacao else None
            decisao = policy.avaliar(_ler_json(args.entrada), aprovacao)
            return _imprimir(decisao, decisao["decisao"] == "permitir")
        if args.cmd == "qa-texto":
            texto = Path(args.arquivo).read_text(encoding="utf-8")
            resultado = qa.qa_texto(texto, preco_proibido=args.preco_proibido,
                                    base_dir=args.base_dir)
            return _imprimir(resultado, resultado["aprovado"])
        if args.cmd == "qa-front":
            elementos = [e for e in args.elementos.split(",") if e]
            resultado = qa.qa_front(args.arquivo, elementos)
            return _imprimir(resultado, resultado["aprovado"])
        if args.cmd == "falhas":
            relatorio = falhas.rodar_dataset()
            contagem = relatorio["contagem"]
            # Parcial nao e pronto: exit 0 so com zero parcial e zero nao.
            return _imprimir(
                relatorio, contagem["parcial"] == 0 and contagem["nao"] == 0
            )
        if args.cmd == "skills":
            if args.acao == "listar":
                return _imprimir(skills.listar())
            return _imprimir(skills.carregar(args.nome))
        if args.cmd == "boilerplate":
            if args.acao == "listar":
                return _imprimir(boilerplates.listar())
            resultado = boilerplates.gerar(args.tipo, _ler_json(args.entrada))
            return _imprimir(resultado, resultado["status"] == "gerado")
        if args.cmd == "saude":
            relatorio = saude.relatorio(
                fila_db=args.fila, blackboard_db=args.blackboard,
                trace_db=args.trace, missao=args.missao,
                heartbeat_vigia=args.heartbeat_vigia,
            )
            print(saude.texto_relatorio(relatorio))
            return 0
        if args.cmd == "fila":
            fila = Fila(args.db)
            try:
                if args.acao == "enfileirar":
                    return _imprimir(fila.enfileirar(args.entidade, args.tipo,
                                                     prioridade=args.prioridade))
                if args.acao == "claim":
                    job = fila.claim(args.dono)
                    return _imprimir(job or {"job": None}, job is not None)
                if args.acao == "listar":
                    return _imprimir(fila.listar())
                if args.acao == "concluir":
                    return _imprimir(fila.concluir(args.job, args.dono))
                if args.acao == "falhar":
                    return _imprimir(fila.falhar(args.job, args.dono, args.erro or "falha"))
                if args.acao == "cancelar":
                    return _imprimir(fila.cancelar(
                        args.job, args.erro, dono=args.dono, papel=args.papel))
            finally:
                fila.fechar()
        if args.cmd == "blackboard":
            board = Blackboard(args.db)
            try:
                if args.acao == "adicionar":
                    return _imprimir(board.adicionar(args.missao, args.tipo, args.titulo,
                                                     fonte=args.fonte, autor=args.autor))
                if args.acao == "listar":
                    return _imprimir(board.listar(args.missao))
                return _imprimir(board.resumo(args.missao))
            finally:
                board.fechar()
        if args.cmd == "gateway":
            gateway = Gateway(args.db)
            try:
                if args.acao == "catalogo":
                    return _imprimir(gateway.listar_catalogo())
                resultado = gateway.executar(
                    args.ferramenta, json.loads(args.args), args.chave, args.permissao
                )
                return _imprimir(resultado, resultado["status"] != "negado")
            finally:
                gateway.fechar()
        if args.cmd == "trace":
            trace = Trace(args.db)
            try:
                if args.acao == "registrar":
                    return _imprimir({"id": trace.registrar(_ler_json(args.entrada))})
                if args.acao == "custo":
                    return _imprimir(trace.custo_por_sucesso(args.tipo, args.risco))
                return _imprimir(trace.listar())
            finally:
                trace.fechar()
    except Exception as exc:
        return _imprimir({"erro": str(exc)}, aprovado=False)
    return 1


if __name__ == "__main__":
    sys.exit(main())
