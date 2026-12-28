"""CI local do ecossistema Nyroh, item 15 do roadmap.

Roda, nesta ordem, e para no primeiro erro:
1. unittest por modulo de tests/, com relatorio de testes por modulo
   e cobertura de linhas de src/nyroh_core medida com sys.monitoring,
   somente biblioteca padrao, sem ferramenta externa de cobertura.
2. compileall de src/, tests/ e scripts/
3. conferencia de SLA nos documentos contra os valores do codigo da
   fonte unica e da entrega, para documento divergente quebrar o CI.
4. sondas executaveis do nucleo, volta 3: criar tenant e listar
   usuarios exigem sessao, teto de validade de sessao na emissao e na
   conferencia, bootstrap uma vez sob trava declarada, documento real
   da integracao no manifesto e base minima integra. Sonda e prova
   executada em banco temporario, nao leitura de texto.
5. manifesto com hash SHA-256 dos arquivos reais, impresso em JSON.

O manifesto lista somente arquivo, hash e tamanho conferidos no disco
no momento da geracao. Ele nao autodeclara item de roadmap como pronto,
quem prova teste e a execucao acima, nao a lista de arquivos.

Cobertura tem piso anti-regressao por modulo, nomeado em
COBERTURA_MINIMA_PCT. Piso nao e meta de qualidade, e trava contra
modulo sem teste ou sem exercicio. O relatorio imprime o percentual
real de cada modulo, coberto ou nao.

Somente biblioteca padrao. Nao grava manifesto em arquivo, imprime no
stdout, para o CI do GitHub e o local gerarem a mesma prova.
"""

from __future__ import annotations

import hashlib
import importlib
import os
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
import unicodedata
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
PASTA_SRC = RAIZ / "src"
PASTA_MODULOS = PASTA_SRC / "nyroh_core"
PASTA_TESTES = RAIZ / "tests"

COBERTURA_MINIMA_PCT = 85.0

# Segredo do servidor so para o CI assinar e conferir a fonte nos
# testes, volta 8. Nao e segredo de producao: implantacao real
# define NYROH_FONTE_SEGREDO proprio, com minimo 32 caracteres, e
# sem ele publicar ou carregar versao alem do bootstrap recusa.
os.environ.setdefault(
    "NYROH_FONTE_SEGREDO",
    "segredo-de-teste-do-ci-nyroh-volta8-0123456789")


def arquivos_reais() -> list[str]:
    """Arquivos reais do projeto agora, sem cache e sem controle de versao."""
    return sorted(
        str(caminho.relative_to(RAIZ))
        for caminho in RAIZ.rglob("*")
        if caminho.is_file()
        and "__pycache__" not in caminho.parts
        and ".git" not in caminho.parts
        and caminho.suffix != ".pyc"
    )


def sha256_arquivo(caminho: Path) -> str:
    digest = hashlib.sha256()
    with open(caminho, "rb") as arquivo:
        for bloco in iter(lambda: arquivo.read(65536), b""):
            digest.update(bloco)
    return digest.hexdigest()


def rodar(rotulo: str, comando: list[str]) -> None:
    print(f"== {rotulo}: {' '.join(comando)}", flush=True)
    resultado = subprocess.run(comando, cwd=RAIZ)
    if resultado.returncode != 0:
        print(f"FALHOU: {rotulo} (codigo {resultado.returncode})", file=sys.stderr)
        raise SystemExit(resultado.returncode)


def manifesto() -> dict:
    """Manifesto de arquivos reais por hash, sem autodeclarar itens."""
    arquivos = {}
    for relativo in arquivos_reais():
        caminho = RAIZ / relativo
        if not caminho.is_file():
            print(f"FALHOU: arquivo do manifesto ausente: {relativo}", file=sys.stderr)
            raise SystemExit(1)
        arquivos[relativo] = {
            "sha256": sha256_arquivo(caminho),
            "bytes": caminho.stat().st_size,
        }
    if not arquivos:
        print("FALHOU: manifesto sem nenhum arquivo real", file=sys.stderr)
        raise SystemExit(1)
    return {
        "algoritmo": "sha256",
        "total_arquivos": len(arquivos),
        "arquivos": arquivos,
    }


def modulos_do_projeto() -> list[str]:
    """Modulos reais em src/nyroh_core, varridos do disco."""
    return sorted(
        caminho.stem for caminho in PASTA_MODULOS.glob("*.py")
        if caminho.stem != "__init__"
    )


def linhas_executaveis(caminho: Path) -> set[int]:
    """Linhas com bytecode do arquivo, pelos objetos de codigo compilados."""
    codigo = compile(
        caminho.read_text(encoding="utf-8"), str(caminho.resolve()), "exec"
    )
    linhas: set[int] = set()
    pilha = [codigo]
    while pilha:
        atual = pilha.pop()
        for _inicio, _fim, linha in atual.co_lines():
            if linha:
                linhas.add(linha)
        pilha.extend(
            constante for constante in atual.co_consts
            if hasattr(constante, "co_lines")
            # Python 3.14 guarda anotacao de tipo numa funcao que so roda
            # se alguem pedir. Nao e linha do programa.
            and constante.co_name != "__annotate__"
        )
    return linhas


def cobertura_abaixo_do_piso(
    relatorio: dict, minimo_pct: float = COBERTURA_MINIMA_PCT
) -> list[str]:
    """Modulos do relatorio com cobertura abaixo do piso nomeado."""
    return sorted(
        nome for nome, dados in relatorio.items()
        if dados["cobertura_pct"] < minimo_pct
    )


def _testes_da_suite(suite: unittest.TestSuite) -> list[unittest.TestCase]:
    testes = []
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            testes.extend(_testes_da_suite(item))
        else:
            testes.append(item)
    return testes


def rodar_testes_por_modulo() -> dict:
    """Roda unittest agrupado por modulo e mede cobertura por modulo.

    Cada modulo de src/nyroh_core precisa de arquivo de teste real com
    pelo menos um teste, e a cobertura de linhas de cada modulo,
    incluindo __init__, precisa ficar no piso ou acima dele. Retorna
    relatorio estruturado. Teste falhando, modulo sem teste e
    cobertura abaixo do piso entram em problemas, nomeados.
    """
    alvos = {
        str(caminho.resolve()): caminho.stem
        for caminho in sorted(PASTA_MODULOS.glob("*.py"))
    }
    cobertas: dict[str, set[int]] = {caminho: set() for caminho in alvos}

    def registrar_linha(codigo, linha):
        arquivo = codigo.co_filename
        if arquivo in cobertas:
            cobertas[arquivo].add(linha)
        return None

    ferramenta = None
    for candidato in range(6):
        if sys.monitoring.get_tool(candidato) is None:
            ferramenta = candidato
            break
    if ferramenta is None:
        print("FALHOU: sem ferramenta livre de sys.monitoring", file=sys.stderr)
        raise SystemExit(1)
    sys.monitoring.use_tool_id(ferramenta, "ci-nyroh-cobertura")
    sys.monitoring.register_callback(
        ferramenta, sys.monitoring.events.LINE, registrar_linha
    )
    sys.monitoring.set_events(ferramenta, sys.monitoring.events.LINE)
    try:
        suite = unittest.TestLoader().discover(
            start_dir=str(PASTA_TESTES), pattern="test_*.py"
        )
        por_arquivo_teste: dict[str, list[unittest.TestCase]] = {}
        for teste in _testes_da_suite(suite):
            modulo_teste = teste.__class__.__module__
            por_arquivo_teste.setdefault(modulo_teste, []).append(teste)
        resultados: dict[str, dict] = {}
        for modulo_teste in sorted(por_arquivo_teste):
            print(f"== unittest {modulo_teste}", flush=True)
            resultado = unittest.TextTestRunner(verbosity=2).run(
                unittest.TestSuite(por_arquivo_teste[modulo_teste])
            )
            resultados[modulo_teste] = {
                "testes": resultado.testsRun,
                "falhas": len(resultado.failures),
                "erros": len(resultado.errors),
                "ignorados": len(resultado.skipped),
                "ok": resultado.wasSuccessful(),
            }
    finally:
        sys.monitoring.set_events(ferramenta, 0)
        sys.monitoring.register_callback(
            ferramenta, sys.monitoring.events.LINE, None
        )
        sys.monitoring.free_tool_id(ferramenta)

    problemas: list[str] = []
    por_modulo: dict[str, dict] = {}
    for caminho_texto, nome in sorted(alvos.items(), key=lambda par: par[1]):
        executaveis = linhas_executaveis(Path(caminho_texto))
        cobertas_no_modulo = executaveis & cobertas[caminho_texto]
        percentual = (
            round(100.0 * len(cobertas_no_modulo) / len(executaveis), 1)
            if executaveis else 0.0
        )
        if nome == "__init__":
            dados_teste = {"testes": 0, "falhas": 0, "erros": 0,
                           "ignorados": 0, "ok": True}
            arquivo_teste = None
        else:
            arquivo_teste = f"tests/test_{nome}.py"
            dados_teste = resultados.get(
                f"test_{nome}",
                {"testes": 0, "falhas": 0, "erros": 0,
                 "ignorados": 0, "ok": False},
            )
            if not (RAIZ / arquivo_teste).is_file():
                problemas.append(f"modulo sem arquivo de teste: {nome}")
            if dados_teste["testes"] == 0:
                problemas.append(f"modulo sem teste executado: {nome}")
            if not dados_teste["ok"]:
                problemas.append(f"teste falhando no modulo: {nome}")
        por_modulo[nome] = {
            "arquivo": f"src/nyroh_core/{nome}.py",
            "arquivo_teste": arquivo_teste,
            **dados_teste,
            "linhas_executaveis": len(executaveis),
            "linhas_cobertas": len(cobertas_no_modulo),
            "cobertura_pct": percentual,
        }
    for nome in cobertura_abaixo_do_piso(por_modulo):
        problemas.append(
            f"cobertura abaixo do piso de {COBERTURA_MINIMA_PCT}%: "
            f"{nome} com {por_modulo[nome]['cobertura_pct']}%"
        )
    total_testes = sum(dados["testes"] for dados in resultados.values())
    if total_testes == 0:
        problemas.append("nenhum teste executado")
    return {
        "total_testes": total_testes,
        "cobertura_minima_pct": COBERTURA_MINIMA_PCT,
        "por_modulo": por_modulo,
        "problemas": problemas,
        "ok": not problemas,
    }


def _normalizar_texto(texto: str) -> str:
    sem_acento = unicodedata.normalize("NFKD", texto.lower())
    sem_acento = "".join(
        caractere for caractere in sem_acento
        if not unicodedata.combining(caractere)
    )
    return " ".join(sem_acento.split())


def conferir_documentos_sla(raiz: Path | None = None) -> dict:
    """Confere SLA dos documentos contra os valores vivos do codigo.

    Valores esperados vem da fonte unica e da tabela da entrega, lidos
    do codigo na hora, nunca copiados para este script. Documento com
    numero divergente, documento ausente ou tabela da entrega divergente
    da fonte entra em problemas, nomeado. Retorna relatorio estruturado
    com os valores conferidos.
    """
    raiz_path = raiz or RAIZ
    if str(PASTA_SRC) not in sys.path:
        sys.path.insert(0, str(PASTA_SRC))
    fonte_modulo = importlib.import_module("nyroh_core.fonte_supervisor")
    entrega_modulo = importlib.import_module("nyroh_core.entrega")
    fonte = fonte_modulo.fonte_padrao().atual()
    sla = dict(fonte.sla_minutos)
    sla_suporte = {
        prioridade: dict(valores)
        for prioridade, valores in fonte.sla_suporte_minutos.items()
    }
    tabela_entrega = {
        prioridade: tuple(valores)
        for prioridade, valores in entrega_modulo.SLA_SUPORTE_MINUTOS_PADRAO.items()
    }
    problemas: list[str] = []

    def texto_documento(relativo: str) -> str:
        caminho = raiz_path / relativo
        if not caminho.is_file():
            problemas.append(f"documento de SLA ausente: {relativo}")
            return ""
        return _normalizar_texto(caminho.read_text(encoding="utf-8"))

    def exigir(relativo: str, texto: str, trechos: list[str]) -> None:
        for trecho in trechos:
            if _normalizar_texto(trecho) not in texto:
                problemas.append(f"SLA divergente ou ausente em {relativo}: {trecho}")

    camada1 = texto_documento("docs/camada1.md")
    exigir("docs/camada1.md", camada1, [
        f"primeira resposta do suporte {sla['primeira_resposta_suporte']}",
        f"lead quente para o closer {sla['lead_quente_para_closer']}",
        f"inicio de onboarding {sla['onboarding_inicio']}",
        f"checkpoint de missao {sla['checkpoint_missao']}",
    ] + [
        f"{prioridade} {valores['primeira_resposta']} e {valores['resolucao']}"
        for prioridade, valores in sla_suporte.items()
    ])

    camada2 = texto_documento("docs/camada2-entrega.md")
    trechos_camada2 = []
    for prioridade, (resposta, resolucao) in tabela_entrega.items():
        if resposta % 60 or resolucao % 60:
            problemas.append(
                f"SLA da entrega fora de hora cheia: {prioridade} "
                f"{resposta} e {resolucao} minutos"
            )
            continue
        trechos_camada2.append(
            f"{prioridade} {resposta // 60}h e {resolucao // 60}h"
        )
    exigir("docs/camada2-entrega.md", camada2, trechos_camada2)

    camada4 = texto_documento("docs/camada4-nucleo.md")
    exigir("docs/camada4-nucleo.md", camada4, [
        "token de sessao valido",
        "conferencia de sla",
        "cobertura por modulo",
        "catalogo fechado",
    ])

    nome_entrega = {"normal": "media"}
    for prioridade, valores in sla_suporte.items():
        par_fonte = (valores["primeira_resposta"], valores["resolucao"])
        par_entrega = tabela_entrega.get(nome_entrega.get(prioridade, prioridade))
        if par_entrega != par_fonte:
            problemas.append(
                f"SLA divergente entre fonte e entrega: {prioridade} "
                f"fonte {par_fonte}, entrega {par_entrega}"
            )
    return {
        "sla_minutos": sla,
        "sla_suporte_minutos": sla_suporte,
        "sla_entrega_minutos": {
            prioridade: list(valores)
            for prioridade, valores in tabela_entrega.items()
        },
        "documentos": [
            "docs/camada1.md",
            "docs/camada2-entrega.md",
            "docs/camada4-nucleo.md",
        ],
        "problemas": problemas,
        "ok": not problemas,
    }


def sondas_nucleo() -> dict:
    """Sondas executaveis do nucleo, prova rodada e nao texto lido.

    Banco em memoria, relogio fixo. Cada sonda tenta o caminho proibido
    e confere a barreira, depois o caminho permitido e confere o
    resultado gravado e relido. Problema nomeado quebra o CI.
    """
    if str(PASTA_SRC) not in sys.path:
        sys.path.insert(0, str(PASTA_SRC))
    nucleo = importlib.import_module("nyroh_core.nucleo")
    fonte_mod = importlib.import_module(
        "nyroh_core.fonte_supervisor")
    dinheiro_mod = importlib.import_module("nyroh_core.dinheiro")
    # Relogio real: sessao da sonda valida contra o agora de verdade
    # nas leituras governadas sem quando, relogio fixo expirava.
    agora = datetime.now(timezone.utc)
    problemas: list[str] = []
    sondas: dict[str, bool] = {}

    def sonda(nome: str, funcao) -> None:
        try:
            sondas[nome] = bool(funcao())
        except Exception as erro:  # sonda que explode e problema nomeado
            sondas[nome] = False
            problemas.append(f"sonda {nome} explodiu: {erro!r}")
        if not sondas[nome]:
            problemas.append(f"sonda falhou: {nome}")

    def barrado(funcao, erro_esperado) -> bool:
        try:
            funcao()
        except erro_esperado:
            return True
        return False

    conn = nucleo.abrir_banco()
    try:
        tenant = nucleo.criar_tenant(conn, "Sonda", "sonda")
        sonda(
            "bootstrap_tenant_uma_vez",
            lambda: barrado(
                lambda: nucleo.criar_tenant(conn, "Segundo", "segundo"),
                nucleo.AuthError,
            ),
        )
        owner = nucleo.criar_usuario(
            conn, tenant, "owner@sonda.com", "senha-sonda-1", "owner"
        )
        sonda(
            "bootstrap_usuario_uma_vez",
            lambda: barrado(
                lambda: nucleo.criar_usuario(
                    conn, tenant, "outro@sonda.com", "senha-123", "owner"
                ),
                nucleo.AuthError,
            ),
        )
        token_owner = nucleo.autenticar(
            conn, tenant, "owner@sonda.com", "senha-sonda-1",
            validade_segundos=nucleo.VALIDADE_SESSAO_MAXIMA_SEGUNDOS,
            agora=agora,
        )
        sonda(
            "criar_tenant_com_sessao_owner",
            lambda: nucleo.criar_tenant(
                conn, "Filho", "filho", token_sessao=token_owner,
                tenant_origem_id=tenant, agora=agora,
            ) > 0,
        )
        sonda(
            "criar_tenant_sessao_invalida_barra",
            lambda: barrado(
                lambda: nucleo.criar_tenant(
                    conn, "Invasor", "invasor", token_sessao="invalido",
                    tenant_origem_id=tenant, agora=agora,
                ),
                nucleo.AuthError,
            ),
        )
        member = nucleo.criar_usuario(
            conn, tenant, "member@sonda.com", "senha-sonda-2", "member",
            ator_id=owner, token_sessao=token_owner, agora=agora,
        )
        token_member = nucleo.autenticar(
            conn, tenant, "member@sonda.com", "senha-sonda-2", agora=agora
        )
        sonda(
            "listar_usuarios_sem_sessao_barra",
            lambda: barrado(
                lambda: nucleo.listar_usuarios(conn, tenant, agora=agora),
                nucleo.AuthError,
            ),
        )
        sonda(
            "listar_usuarios_member_barra",
            lambda: barrado(
                lambda: nucleo.listar_usuarios(
                    conn, tenant, token_sessao=token_member, agora=agora
                ),
                nucleo.AuthError,
            ),
        )
        sonda(
            "listar_usuarios_owner_ok",
            lambda: [u["email"] for u in nucleo.listar_usuarios(
                conn, tenant, token_sessao=token_owner, agora=agora
            )] == ["owner@sonda.com", "member@sonda.com"],
        )
        sonda(
            "teto_validade_sessao_emissao",
            lambda: barrado(
                lambda: nucleo.autenticar(
                    conn, tenant, "owner@sonda.com", "senha-sonda-1",
                    validade_segundos=(
                        nucleo.VALIDADE_SESSAO_MAXIMA_SEGUNDOS + 1
                    ),
                    agora=agora,
                ),
                nucleo.AuthError,
            ),
        )
        token_legado = "sonda-token-legado-longo"
        conn.execute(
            "INSERT INTO sessoes "
            "(tenant_id, usuario_id, token_hash, criada_em, expira_em) "
            "VALUES (?, ?, ?, ?, ?)",
            (
                tenant, owner, nucleo.sha256_texto(token_legado),
                agora.isoformat(),
                (agora + timedelta(days=30)).isoformat(),
            ),
        )
        conn.commit()
        sonda(
            "teto_validade_sessao_conferencia",
            lambda: barrado(
                lambda: nucleo.validar_sessao(
                    conn, tenant, token_legado, agora=agora
                ),
                nucleo.AuthError,
            ),
        )
        sonda(
            "bootstrap_trava_declarada",
            lambda: "BEGIN IMMEDIATE" in nucleo.BOOTSTRAP_TRAVA["mecanismo"],
        )
        manifesto = nucleo.manifesto_base(RAIZ)
        documento_integracao = manifesto["detalhe_modulos"]["integracao"][
            "documento"
        ]
        sonda(
            "integracao_documento_no_manifesto",
            lambda: (
                documento_integracao is not None
                and documento_integracao["arquivo"] == "docs/camada1.md"
                and documento_integracao["existe"]
                and documento_integracao["sha256"]
                == sha256_arquivo(RAIZ / "docs" / "camada1.md")
                and manifesto["documentos_por_modulo"]["integracao"]
                == "docs/camada1.md"
            ),
        )
        sonda(
            "base_minima_integra",
            lambda: nucleo.verificar_base_minima(RAIZ) == [],
        )
        sonda(
            "acoes_sensiveis_tenant_e_lista",
            lambda: (
                manifesto["acoes_sensiveis"].get("criar_tenant")
                == "criar_tenant"
                and manifesto["acoes_sensiveis"].get("listar_usuarios")
                == "listar_usuarios"
                and manifesto["validade_sessao_maxima_segundos"]
                == 24 * 3600
            ),
        )
        _ = member

        def sonda_sandbox():
            evidencia = nucleo._executar_sandbox(
                "print('ok')", nucleo.sha256_texto("print('ok')"))
            sonda_ok = evidencia["detalhes"]["sonda"]["rede_morta"] \
                and evidencia["detalhes"]["sandbox"] == "bubblewrap"
            anterior = os.environ.get("NYROH_BWRAP_CAMINHO")
            os.environ["NYROH_BWRAP_CAMINHO"] = "/nao/existe/bwrap"
            try:
                sem_bwrap = barrado(
                    lambda: nucleo._executar_sandbox(
                        "print('ok')",
                        nucleo.sha256_texto("print('ok')")),
                    nucleo.SandboxIndisponivelError)
            finally:
                if anterior is None:
                    os.environ.pop("NYROH_BWRAP_CAMINHO", None)
                else:
                    os.environ["NYROH_BWRAP_CAMINHO"] = anterior
            return sonda_ok and sem_bwrap

        sonda("sandbox_bubblewrap_prova_e_fail_closed", sonda_sandbox)

        def sonda_fonte_assinada():
            registro = fonte_mod.FonteRegistry(
                fonte_mod.FonteUnica(
                    versao=1,
                    vigente_desde="2026-12-27T00:00:00-03:00"))
            registro.publicar(
                fonte_mod.FonteUnica(
                    versao=2,
                    vigente_desde="2026-12-27T00:00:00-03:00",
                    oferta_centavos=110_000),
                token_sessao=token_owner, nucleo_conn=conn,
                tenant_id=tenant, )
            dados = registro.to_dict()
            carregado = fonte_mod.FonteRegistry.from_dict(dados)
            valida = carregado.selado \
                and carregado.atual().oferta_centavos == 110_000
            forjada = json.loads(json.dumps(dados))
            forjada["assinaturas"] = {}
            recusada = bool(fonte_mod.FonteRegistry.from_dict(
                forjada)._erros_cadeia())
            adulterada = json.loads(json.dumps(dados))
            adulterada["versoes"][1]["oferta_centavos"] = 120_000
            adulterada["versoes"][1].pop("hash_fonte", None)
            recusada2 = barrado(
                lambda: fonte_mod.FonteRegistry.from_dict(adulterada),
                ValueError)
            return valida and recusada and recusada2

        sonda("fonte_assinada_forjada_recusa", sonda_fonte_assinada)

        def sonda_supervisor_leitura():
            sup = fonte_mod.Supervisor(
                ":memory:", nucleo_conn=conn, tenant_id=tenant)
            mid = sup.criar_missao(
                "t", "in", "out", "member@sonda.com", quando=agora,
                token_sessao=token_member)
            sup.registrar_checkpoint(
                mid, "etapa", "prova", quando=agora,
                token_sessao=token_member)
            sem_sessao = all(barrado(chamada, PermissionError)
                             for chamada in (
                                 lambda: sup.missao(mid),
                                 lambda: sup.checkpoints(mid),
                                 lambda: sup.painel(quando=agora),
                                 lambda: sup.vigia_decisoes(
                                     quando=agora)))
            com_sessao = sup.missao(
                mid, token_sessao=token_member)["id"] == mid \
                and len(sup.checkpoints(
                    mid, token_sessao=token_member)) == 1 \
                and sup.painel(quando=agora,
                               token_sessao=token_member)["missoes"]
            return sem_sessao and bool(com_sessao)

        sonda("supervisor_leitura_governada_exige_sessao",
              sonda_supervisor_leitura)
        sonda(
            "aprovador_preco_owner_only",
            lambda: nucleo.tem_permissao("owner", "aprovar_excecao")
            and not nucleo.tem_permissao("admin", "aprovar_excecao")
            and dinheiro_mod.AprovadorPrecoValidado
            ._PERMISSAO_NASCIMENTO == "aprovar_excecao"
            and nucleo.tem_permissao("member", "executar_sandbox")
            and not nucleo.tem_permissao("viewer", "executar_sandbox"),
        )
    finally:
        conn.close()
    return {"sondas": sondas, "problemas": problemas, "ok": not problemas}


def main() -> int:
    if "--sondas" in sys.argv[1:]:
        print("== sondas do nucleo", flush=True)
        relatorio_sondas = sondas_nucleo()
        print(json.dumps(
            {"sondas_nucleo": relatorio_sondas},
            indent=2, ensure_ascii=False, sort_keys=True,
        ))
        if not relatorio_sondas["ok"]:
            for problema in relatorio_sondas["problemas"]:
                print(f"FALHOU: {problema}", file=sys.stderr)
            return 1
        print("SONDAS OK")
        return 0
    print("== testes por modulo e cobertura", flush=True)
    relatorio_testes = rodar_testes_por_modulo()
    print(json.dumps(
        {"testes_por_modulo": relatorio_testes},
        indent=2, ensure_ascii=False, sort_keys=True,
    ))
    if not relatorio_testes["ok"]:
        for problema in relatorio_testes["problemas"]:
            print(f"FALHOU: {problema}", file=sys.stderr)
        return 1
    rodar(
        "compileall",
        [sys.executable, "-m", "compileall", "-q", "src", "tests", "scripts"],
    )
    print("== conferencia de SLA nos documentos", flush=True)
    relatorio_sla = conferir_documentos_sla()
    print(json.dumps(
        {"sla_documentos": relatorio_sla},
        indent=2, ensure_ascii=False, sort_keys=True,
    ))
    if not relatorio_sla["ok"]:
        for problema in relatorio_sla["problemas"]:
            print(f"FALHOU: {problema}", file=sys.stderr)
        return 1
    print("== sondas do nucleo", flush=True)
    relatorio_sondas = sondas_nucleo()
    print(json.dumps(
        {"sondas_nucleo": relatorio_sondas},
        indent=2, ensure_ascii=False, sort_keys=True,
    ))
    if not relatorio_sondas["ok"]:
        for problema in relatorio_sondas["problemas"]:
            print(f"FALHOU: {problema}", file=sys.stderr)
        return 1
    print("== manifesto de arquivos reais")
    print(json.dumps(manifesto(), indent=2, ensure_ascii=False, sort_keys=True))
    print("CI LOCAL OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
