import copy
import hashlib
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CASA.parent.parent / "nucleo"))
sys.path.insert(0, str(CASA / "app"))
sys.path.insert(0, str(CASA / "scripts"))
from nucleo import Nucleo  # noqa: E402
import agente  # noqa: E402
import autocriacao  # noqa: E402
import distribuidor  # noqa: E402
import regras  # noqa: E402


def _boa():
    return json.loads((CASA / "pecas-exemplo" / "peca-boa.json")
                      .read_text(encoding="utf-8"))


def _registro_exemplo():
    """Registro do auditor so para a peca de exemplo, fora da casa real.
    O registro de verdade pertence ao auditor e nao se inventa aqui."""
    m = _boa()
    caminho = Path(tempfile.mkdtemp(prefix="nyroh-registro-")) / "provas.jsonl"
    caminho.write_text(json.dumps({
        "peca_id": m["id"], "versao": m["versao"],
        "hash_conteudo": m["hash_conteudo"], "auditor": m["auditor"],
        "resultado": "aprovado", "exemplo": True,
        "evidencia_hash": m["auditoria"]["evidencia_hash"]}) + "\n",
        encoding="utf-8")
    return caminho


distribuidor.REGISTRO_AUDITOR = _registro_exemplo()



def _base_vinculada(manifesto, tmp):
    """Base temporaria com prova vinculada a id, versao, hash e
    auditor da peca alterada, como Guardiao exige."""
    base = Path(tmp) / manifesto["id"]
    base.mkdir(parents=True, exist_ok=True)
    from PIL import Image
    from PIL.PngImagePlugin import PngInfo
    imagem = Image.open(CASA / "pecas-exemplo" / "print-peca.png")
    info = PngInfo()
    info.add_text("peca_id", manifesto["id"])
    info.add_text("versao", manifesto["versao"])
    info.add_text("hash_conteudo", manifesto["hash_conteudo"])
    imagem.save(base / "print-peca.png", pnginfo=info)
    manifesto["print"] = "print-peca.png"
    manifesto["print_hash"] = hashlib.sha256(
        (base / "print-peca.png").read_bytes()).hexdigest()
    for campo, arquivo, rotulo in (
            ("teste", "evidencia-teste.txt", "teste"),
            ("auditoria", "auditoria.txt", "auditoria")):
        texto = (f"peca {manifesto['id']} versao {manifesto['versao']} "
                 f"hash_conteudo {manifesto['hash_conteudo']} "
                 f"auditor {manifesto['auditor']} {rotulo} aprovado\n")
        (base / arquivo).write_bytes(texto.encode())
        manifesto[campo] = {
            "resultado": "aprovado", "evidencia": arquivo,
            "evidencia_hash": hashlib.sha256(texto.encode()).hexdigest()}
    (base / "manifesto.json").write_text(
        json.dumps(manifesto, ensure_ascii=False, indent=2),
        encoding="utf-8")
    registro = base.parent / "registro-auditor.jsonl"
    entrada = {"peca_id": manifesto["id"],
               "versao": manifesto["versao"],
               "hash_conteudo": manifesto["hash_conteudo"],
               "auditor": manifesto["auditor"],
               "resultado": "aprovado",
               "evidencia_hash": manifesto["auditoria"]["evidencia_hash"]}
    with registro.open("a", encoding="utf-8") as arq:
        arq.write(json.dumps(entrada, ensure_ascii=False) + "\n")
    return base


def _casa_tmp(tmp, manifesto=None):
    casa = Path(tmp) / "casa"
    destino = casa / "pecas" / "vigia-gasto-trafego"
    destino.mkdir(parents=True, exist_ok=True)
    for nome in ("evidencia-teste.txt", "auditoria.txt", "print-peca.png", "manifesto.json"):
        shutil.copyfile(CASA / "pecas" / "vigia-gasto-trafego" / nome,
                        destino / nome)
    manifesto = manifesto or _boa()
    entrada = {"peca_id": manifesto["id"], "versao": manifesto["versao"],
               "hash_conteudo": manifesto["hash_conteudo"],
               "auditor": manifesto["auditor"], "resultado": "aprovado",
               "evidencia_hash": manifesto["auditoria"]["evidencia_hash"]}
    (casa / "pecas" / "registro-auditor.jsonl").write_text(
        json.dumps(entrada, ensure_ascii=False) + "\n", encoding="utf-8")
    return casa

def test_classifica_destino_e_risco():
    classe = distribuidor.classificar(
        "Vigia de gasto", "gestor de trafego, custo por contato")
    assert "gestor-trafego" in classe["destinos"]
    alto = distribuidor.classificar("X", "gastar em conta real com senha")
    assert alto["risco"] == "alto" and alto["wake"] is True
    sem = distribuidor.classificar("Assunto solto", "texto qualquer")
    assert sem["destinos"] == [] and sem["wake"] is True


def test_vigia_silencio_sem_novidade():
    with tempfile.TemporaryDirectory() as tmp:
        bp = Path(tmp) / "BOILERPLATE.md"
        estado = Path(tmp) / "visto.json"
        bp.write_text("# B\n\n### Vigia de gasto do trafego\n\n"
                      "gestor de trafego confere custo por contato.\n",
                      encoding="utf-8")
        primeira = distribuidor.vigiar_boilerplate(bp, estado)
        assert len(primeira["novidades"]) == 1
        assert primeira["novidades"][0]["destinos"] == ["gestor-trafego"]
        segunda = distribuidor.vigiar_boilerplate(bp, estado)
        assert segunda["novidades"] == [] and segunda["silencio"] is True
        bp.write_text(bp.read_text(encoding="utf-8")
                      + "\n### Reputacao nova\n\navaliacao real no google "
                        "meu negocio.\n", encoding="utf-8")
        terceira = distribuidor.vigiar_boilerplate(bp, estado)
        assert [n["titulo"] for n in terceira["novidades"]] == [
            "Reputacao nova"]


def test_peca_boa_promove_e_duplicada_silencia():
    with tempfile.TemporaryDirectory() as tmp:
        dist = distribuidor.Distribuidor(Path(tmp) / "b.db",
                                         Path(tmp) / "candidatos")
        boa = _boa()
        resultado = dist.distribuir(boa, _base_vinculada(boa, tmp))
        assert resultado["status"] == "promovida"
        assert resultado["wake"] is False
        candidato = Path(resultado["resultados"][0]["candidato"])
        assert (candidato / "conteudo.md").exists()
        de_novo = dist.distribuir(boa, _base_vinculada(boa, tmp))
        assert de_novo["status"] == "duplicada" and de_novo["wake"] is False


def test_peca_ruim_barrada_sem_instalar():
    with tempfile.TemporaryDirectory() as tmp:
        dist = distribuidor.Distribuidor(Path(tmp) / "b.db",
                                         Path(tmp) / "candidatos")
        ruim = json.loads((CASA / "pecas-exemplo" / "peca-ruim.json")
                          .read_text(encoding="utf-8"))
        resultado = dist.distribuir(ruim, CASA / "pecas-exemplo")
        assert resultado["status"] == "barrada" and resultado["wake"] is True
        assert "auditor_igual_ao_construtor" in resultado["faltas_graves"]
        assert dist.status()["instalacoes"] == 0


def test_conflito_mesma_versao_e_rollback():
    with tempfile.TemporaryDirectory() as tmp:
        dist = distribuidor.Distribuidor(Path(tmp) / "b.db",
                                         Path(tmp) / "candidatos")
        boa = _boa()
        assert dist.distribuir(boa, _base_vinculada(boa, tmp))["status"] \
            == "promovida"
        conflito = copy.deepcopy(boa)
        conflito["conteudo"] += "\nMudanca escondida na mesma versao.\n"
        conflito["hash_conteudo"] = hashlib.sha256(
            conflito["conteudo"].encode()).hexdigest()
        resultado = dist.distribuir(
            conflito, _base_vinculada(conflito, tmp))
        assert resultado["status"] == "barrada" and resultado["wake"] is True
        v2 = copy.deepcopy(boa)
        v2["versao"] = "2.0.0"
        v2["conteudo"] += "\nVersao dois aprovada com prova nova.\n"
        v2["hash_conteudo"] = hashlib.sha256(
            v2["conteudo"].encode()).hexdigest()
        assert dist.distribuir(
            v2, _base_vinculada(v2, tmp))["status"] == "promovida"
        volta = dist.rollback("gestor-trafego", boa["id"])
        assert volta["rollback"] is True
        assert volta["versao_atual"] == "1.0.0"
        assert volta["versao_guardada"] == "2.0.0"


def test_risco_alto_sem_sim_barrado_na_regra_e_no_guardiao():
    evento = {"tipo": "peca.nova", "payload": {"manifesto": {
        "titulo": "Gasto", "conteudo": "gastar em conta real agora",
        "destinos": ["gestor-trafego"], "risco": "alto"}}}
    resultado = regras.decidir(evento)
    assert resultado["decisao"] == "barrar_risco_alto_sem_sim_do_thomas"
    assert resultado["wake"] is True


def test_evento_conhecido_grava_e_desconhecido_falha_fechada():
    with tempfile.TemporaryDirectory() as tmp:
        nucleo = Nucleo(Path(tmp) / "nucleo.db")
        boa = _boa()
        resultado = agente.processar(
            {"id": "t1", "tipo": "peca.nova", "cliente_id": "exemplo",
             "payload": {"manifesto": boa}}, nucleo,
            casa=_casa_tmp(tmp))
        assert resultado["decisao"] == \
            "peca_exemplo_distribuida_com_guardiao"
        assert resultado["wake"] is False
        assert {e["destino"] for e in resultado["emitidos"]} == \
            {"auditor-guardiao", "operacao-fila"}
        ruim = agente.processar(
            {"id": "t2", "tipo": "desconhecido.total",
             "cliente_id": "exemplo", "payload": {}}, nucleo,
            casa=_casa_tmp(tmp))
        assert ruim["decisao"] == "sem_regra_bloquear_e_acordar_dono"
        assert ruim["wake"] is True


def test_autocriacao_exige_auditor_diferente():
    ruim = autocriacao.promover("erro x", "arquivo_vazando",
                                 "arquivo_vazando na tela", "tela limpa",
                                 "construtor", "construtor")
    assert ruim["promovido"] is False


def test_grave_risco_alto_disfarcado_e_aprovacao_autodeclarada():
    with tempfile.TemporaryDirectory() as tmp:
        dist = distribuidor.Distribuidor(Path(tmp) / "b.db",
                                         Path(tmp) / "candidatos")
        disfarcada = _boa()
        disfarcada["conteudo"] = (
            "gastar em conta real, enviar externo, apagar tudo, "
            "senha do cliente, exemplo de peca perigosa disfarcada")
        disfarcada["hash_conteudo"] = hashlib.sha256(
            disfarcada["conteudo"].encode()).hexdigest()
        disfarcada["risco"] = "baixo"
        disfarcada["aprovacao_thomas"] = True
        resultado = dist.distribuir(disfarcada, CASA / "pecas-exemplo")
        assert resultado["status"] == "barrada"
        assert "risco_alto_sem_aprovacao_registrada_no_nucleo" in \
            resultado["faltas_graves"]
        assert dist.status()["instalacoes"] == 0
        evento = {"tipo": "peca.nova",
                  "payload": {"manifesto": disfarcada}}
        assert regras.decidir(evento)["decisao"] == \
            "barrar_risco_alto_sem_sim_do_thomas"


def test_grave_segredo_sem_sinal_print_emprestado_auditor_caixa():
    with tempfile.TemporaryDirectory() as tmp:
        dist = distribuidor.Distribuidor(Path(tmp) / "b.db",
                                         Path(tmp) / "candidatos")
        peca = _boa()
        peca["conteudo"] += "\nsenha abc123 e bearer xyz789 no texto.\n"
        peca["hash_conteudo"] = hashlib.sha256(
            peca["conteudo"].encode()).hexdigest()
        peca["print"] = "../front/print-front.png"
        peca["auditor"] = "Frente-Bibliotecario"
        resultado = dist.distribuir(peca, CASA / "pecas-exemplo")
        assert resultado["status"] == "barrada"
        assert "segredo_no_conteudo_bloqueado_sem_persistir" in \
            resultado["faltas_graves"]
        assert "sem_print_imagem_vinculado_a_peca" in resultado["faltas_graves"]
        assert "auditor_igual_ao_construtor" in resultado["faltas_graves"]


def test_grave_multi_destino_parcial_nao_vira_promovida():
    with tempfile.TemporaryDirectory() as tmp:
        dist = distribuidor.Distribuidor(Path(tmp) / "b.db",
                                         Path(tmp) / "candidatos")
        boa = _boa()
        assert dist.distribuir(boa, _base_vinculada(boa, tmp))["status"] \
            == "promovida"
        conflito = copy.deepcopy(boa)
        conflito["destinos"] = ["gestor-trafego", "operacao-fila", "reputacao"]
        conflito["compativel_com"] = ["gestor-trafego", "operacao-fila", "reputacao"]
        conflito["conteudo"] += "\nConteudo diferente na mesma versao, reputacao e avaliacao real.\n"
        conflito["hash_conteudo"] = hashlib.sha256(
            conflito["conteudo"].encode()).hexdigest()
        resultado = dist.distribuir(
            conflito, _base_vinculada(conflito, tmp))
        assert resultado["status"] == "parcial"
        assert resultado["wake"] is True


def test_grave_evento_sem_manifesto_completo_nao_emite_distribuida():
    with tempfile.TemporaryDirectory() as tmp:
        nucleo = Nucleo(Path(tmp) / "nucleo.db")
        resultado = agente.processar(
            {"id": "t3", "tipo": "peca.nova", "cliente_id": "exemplo",
             "payload": {"manifesto": {
                 "titulo": "Vigia de gasto do gestor de trafego",
                 "conteudo": "gestor de trafego confere custo por "
                             "contato qualificado, exemplo marcado",
                 "destinos": ["gestor-trafego"], "risco": "medio"}}},
            nucleo)
        assert resultado["decisao"] == "peca_barrada_pelo_guardiao"
        assert resultado["emitidos"][0]["destino"] == "auditor-guardiao"


def test_classe_sinonimo_risco_destino_errado_e_segredo_fora_padrao():
    with tempfile.TemporaryDirectory() as tmp:
        dist = distribuidor.Distribuidor(Path(tmp) / "b.db",
                                         Path(tmp) / "candidatos")
        peca = _boa()
        peca["conteudo"] = ("debitar cartao, disparar mensagem para "
                            "todos os clientes, excluir a base e "
                            "concluir a venda, gestor de trafego")
        peca["hash_conteudo"] = hashlib.sha256(
            peca["conteudo"].encode()).hexdigest()
        peca["risco"] = "baixo"
        assert dist.distribuir(peca, CASA / "pecas-exemplo")["status"] \
            == "barrada"
        errada = _boa()
        errada["destinos"] = ["financeiro-cobranca"]
        errada["compativel_com"] = ["financeiro-cobranca"]
        resultado = dist.distribuir(errada, CASA / "pecas-exemplo")
        assert resultado["status"] == "barrada"
        segredo = _boa()
        segredo["titulo"] = "api_key abcdef123456 do gestor de trafego"
        assert dist.distribuir(segredo, CASA / "pecas-exemplo")["status"] \
            == "barrada"


def test_classe_rollback_evento_inexistente_barra_sem_emitir_distribuida():
    with tempfile.TemporaryDirectory() as tmp:
        nucleo = Nucleo(Path(tmp) / "nucleo.db")
        resultado = agente.processar(
            {"id": "t4", "tipo": "distribuicao.rollback",
             "cliente_id": "exemplo",
             "payload": {"agente": "gestor-trafego",
                         "peca_id": "nao-existe"}}, nucleo,
            casa=_casa_tmp(tmp))
        assert resultado["decisao"] == "rollback_barrado_sem_prova"
        assert resultado["emitidos"][0]["tipo"] == "peca.barrada"


def test_grave1_segredo_fora_padrao_nao_promove_nem_persiste():
    variantes = [
        "chave de acesso: Xy9abc123456",
        "codigo123456",
        "pin1234",
        "valor AbC123xYz789QwEr456Ty",
        "https://usuario:redigido@example.com",
        "s3nha: abc123",
    ]
    for variante in variantes:
        with tempfile.TemporaryDirectory() as tmp:
            dist = distribuidor.Distribuidor(Path(tmp) / "b.db",
                                             Path(tmp) / "candidatos")
            peca = _boa()
            peca["conteudo"] += f"\n{variante}\n"
            peca["hash_conteudo"] = hashlib.sha256(
                peca["conteudo"].encode()).hexdigest()
            base = _base_vinculada(peca, tmp)
            resultado = dist.distribuir(peca, base)
            assert resultado["status"] == "barrada", variante
            assert dist.status()["instalacoes"] == 0
            banco = (Path(tmp) / "b.db").read_bytes()
            assert variante.encode() not in banco
            assert not list((Path(tmp) / "candidatos").rglob("conteudo.md"))
    # Segredo em destino desconhecido nao ecoa no banco nem na falta.
    with tempfile.TemporaryDirectory() as tmp:
        dist = distribuidor.Distribuidor(Path(tmp) / "b.db",
                                         Path(tmp) / "candidatos")
        peca = _boa()
        segredo = "senha-abc123456"
        peca["destinos"] = [segredo]
        resultado = dist.distribuir(peca, CASA / "pecas-exemplo")
        assert resultado["status"] == "barrada"
        assert segredo not in json.dumps(resultado)
        assert segredo.encode() not in (Path(tmp) / "b.db").read_bytes()


def test_grave2_hardlink_candidato_nao_sobrescreve_fora():
    with tempfile.TemporaryDirectory() as tmp:
        fora = Path(tmp) / "fora.txt"
        fora.write_text("original fora da casa", encoding="utf-8")
        raiz = Path(tmp) / "candidatos"
        candidato = raiz / "gestor-trafego" / "vigia-gasto-trafego" / "1.0.0"
        candidato.mkdir(parents=True)
        os.link(fora, candidato / "conteudo.md")
        dist = distribuidor.Distribuidor(Path(tmp) / "b.db", raiz)
        resultado = dist.distribuir(_boa(), CASA / "pecas-exemplo")
        assert resultado["status"] in ("barrada", "parcial")
        assert fora.read_text(encoding="utf-8") == "original fora da casa"
        assert resultado["wake"] is True


def test_grave3_risco_alto_sinonimo_sem_sim_barra():
    sinonimos = [
        "liquidar a fatura", "remeter a quantia", "zerar a base",
        "postar para a audiencia", "revogar o acesso",
        "conceder admin", "alterar o preco", "encerrar o contrato",
        "sacar o saldo", "pausar a campanha", "mandar whatsapp",
        "atualizar a pagina do cliente", "fecha a venda",
    ]
    for texto in sinonimos:
        classe = distribuidor.classificar("Peca", texto)
        assert classe["risco"] == "alto", texto
        evento = {"tipo": "peca.nova", "payload": {"manifesto": {
            "titulo": "Peca", "conteudo": texto,
            "destinos": ["gestor-trafego"], "risco": "baixo"}}}
        assert regras.decidir(evento)["decisao"] == \
            "barrar_risco_alto_sem_sim_do_thomas", texto
    for acao in ("liquidar", "postar", "zerar", "vender", "desconhecida"):
        resultado = regras.decidir(
            {"tipo": "peca.nova", "payload": {"acao_solicitada": acao}})
        assert resultado["decisao"] == "bloquear_e_acordar_dono", acao


def test_grave4_prova_vinculada_versao_hash_auditor_print():
    with tempfile.TemporaryDirectory() as tmp:
        dist = distribuidor.Distribuidor(Path(tmp) / "b.db",
                                         Path(tmp) / "candidatos")
        peca = _boa()
        base = _base_vinculada(peca, tmp)
        assert dist.distribuir(peca, base)["status"] == "promovida"
    adulteracoes = []
    peca = _boa(); peca["versao"] = "9.9.9"; adulteracoes.append(peca)
    peca = _boa(); peca["auditor"] = "arquiteto"; adulteracoes.append(peca)
    peca = _boa(); peca["print_hash"] = "0" * 64; adulteracoes.append(peca)
    peca = _boa(); peca["teste"]["evidencia_hash"] = "0" * 64
    adulteracoes.append(peca)
    peca = _boa(); del peca["auditoria"]; adulteracoes.append(peca)
    for peca in adulteracoes:
        with tempfile.TemporaryDirectory() as tmp:
            dist = distribuidor.Distribuidor(Path(tmp) / "b.db",
                                             Path(tmp) / "candidatos")
            resultado = dist.distribuir(peca, CASA / "pecas-exemplo")
            assert resultado["status"] == "barrada"
            assert dist.status()["instalacoes"] == 0


def test_grave5_sem_fallback_base_exemplo_para_peca_nova():
    with tempfile.TemporaryDirectory() as tmp:
        nucleo = Nucleo(Path(tmp) / "nucleo.db")
        peca = _boa()
        peca["id"] = "peca-nova-sem-base"
        peca["exemplo"] = False
        resultado = agente.processar(
            {"id": "g5", "tipo": "peca.nova", "cliente_id": "exemplo",
             "payload": {"manifesto": peca}}, nucleo,
            casa=_casa_tmp(tmp))
        assert resultado["decisao"] == "peca_barrada_pelo_guardiao"
        assert resultado["emitidos"][0]["destino"] == "auditor-guardiao"
    with tempfile.TemporaryDirectory() as tmp:
        dist = distribuidor.Distribuidor(Path(tmp) / "b.db",
                                         Path(tmp) / "candidatos")
        peca = _boa()
        peca["exemplo"] = False
        resultado = dist.distribuir(peca, CASA / "pecas-exemplo")
        assert resultado["status"] == "barrada"
        assert "base_exemplo_para_peca_real_barrada" in \
            resultado["faltas_graves"]


def test_grave6_tarefa_vigia_completa_para_operacao():
    with tempfile.TemporaryDirectory() as tmp:
        bp = Path(tmp) / "BOILERPLATE.md"
        estado = Path(tmp) / "visto.json"
        bp.write_text("# B\n\n### Vigia de gasto do trafego\n\n"
                      "gestor de trafego confere custo por contato.\n",
                      encoding="utf-8")
        resultado = distribuidor.vigiar_boilerplate(bp, estado)
        tarefa = resultado["novidades"][0]["tarefa"]
        for campo in ("titulo", "destino", "destinos", "risco",
                      "dono", "prazo", "proximo_passo"):
            assert tarefa[campo], campo
        assert tarefa["destino"] == "gestor-trafego"
        decisao = regras.decidir(
            {"tipo": "boilerplate.atualizado",
             "payload": {"novidades": resultado["novidades"]}})
        assert decisao["payload_evento"]["tarefas"][0]["titulo"]
        # Novidade vazia de fora tambem vira tarefa completa.
        decisao = regras.decidir(
            {"tipo": "boilerplate.atualizado",
             "payload": {"novidades": [{}]}})
        tarefa = decisao["payload_evento"]["tarefas"][0]
        assert tarefa["titulo"] and tarefa["destino"] and \
            tarefa["risco"] == "alto" and tarefa["prazo"]
        nucleo = Nucleo(Path(tmp) / "nucleo.db")
        agente.processar(
            {"id": "g6", "tipo": "boilerplate.atualizado",
             "cliente_id": "exemplo",
             "payload": {"novidades": resultado["novidades"]}}, nucleo,
            casa=_casa_tmp(tmp))
        pendentes = nucleo.pendentes("operacao-fila")
        assert pendentes[0]["payload"]["tarefas"][0]["prazo"]


def test_auditoria_segredo_vizinho_e_eco_id_versao():
    variantes = [
        "codigo do cofre 482913", "pin do cartao 4815",
        "palavra magica do cofre: girassol", "codigo: abc 123",
        "token abcdefghijklmnopqrstuvwx", "documento 123.456.789-09",
        "chave do cofre: segredo123",
    ]
    for variante in variantes:
        assert distribuidor.contem_segredo(variante), variante
    with tempfile.TemporaryDirectory() as tmp:
        dist = distribuidor.Distribuidor(Path(tmp) / "b.db",
                                         Path(tmp) / "candidatos")
        peca = _boa()
        peca["id"] = "senha-abc123456"
        peca["versao"] = "token-abc123456"
        resultado = dist.distribuir(peca, CASA / "pecas-exemplo")
        assert resultado["peca"] == "peca-invalida"
        assert resultado["versao"] == "0.0.0"
        assert "abc123456" not in json.dumps(resultado)
        assert b"abc123456" not in (Path(tmp) / "b.db").read_bytes()


def test_auditoria_risco_sinonimo_e_acao_em_qualquer_chave():
    textos = [
        "eliminar a base de clientes", "chamar todos os clientes no whatsapp",
        "avisar todos os clientes", "impulsionar o anuncio",
        "investir verba", "firmar contrato", "suspender a conta",
        "passar o cartao", "processar o reembolso", "subir campanha",
        "send money to supplier",
    ]
    for texto in textos:
        assert distribuidor.classificar("Peca", texto)["risco"] == "alto", texto
    eventos = [
        {"tipo": "peca.nova", "payload": {"acao": "gastar"}},
        {"tipo": "peca.nova", "payload": {"action": "send"}},
        {"tipo": "peca.nova", "acao": "gastar", "payload": {}},
        {"tipo": "peca.nova", "payload": {"manifesto": {
            "acao_solicitada": "gastar", "titulo": "x", "conteudo": "y"}}},
    ]
    for evento in eventos:
        assert regras.decidir(evento)["decisao"] == \
            "bloquear_e_acordar_dono"


def test_auditoria_prova_negada_mesmo_arquivo_print_branco_auditor():
    with tempfile.TemporaryDirectory() as tmp:
        peca = _boa()
        base = _base_vinculada(peca, tmp)
        for arquivo, campo in (("evidencia-teste.txt", "teste"),
                               ("auditoria.txt", "auditoria")):
            texto = (base / arquivo).read_text(encoding="utf-8")
            texto = texto.replace("aprovado", "nao aprovado")
            (base / arquivo).write_bytes(texto.encode())
            peca[campo]["evidencia_hash"] = hashlib.sha256(
                texto.encode()).hexdigest()
        dist = distribuidor.Distribuidor(Path(tmp) / "b.db",
                                         Path(tmp) / "candidatos")
        assert dist.distribuir(peca, base)["status"] == "barrada"
    with tempfile.TemporaryDirectory() as tmp:
        peca = _boa()
        base = _base_vinculada(peca, tmp)
        peca["auditoria"] = dict(peca["teste"])
        dist = distribuidor.Distribuidor(Path(tmp) / "b.db",
                                         Path(tmp) / "candidatos")
        resultado = dist.distribuir(peca, base)
        assert "teste_e_auditoria_mesmo_arquivo" in resultado["faltas_graves"]
    for auditor in ("bibliotecario-distribuidor", "gestor-trafego"):
        with tempfile.TemporaryDirectory() as tmp:
            peca = _boa()
            peca["auditor"] = auditor
            base = _base_vinculada(peca, tmp)
            dist = distribuidor.Distribuidor(Path(tmp) / "b.db",
                                             Path(tmp) / "candidatos")
            assert dist.distribuir(peca, base)["status"] == "barrada"


def test_auditoria_base_direta_e_tarefa_fronteira():
    with tempfile.TemporaryDirectory() as tmp:
        copia = Path(tmp) / "copia-exemplo"
        shutil.copytree(CASA / "pecas-exemplo", copia)
        peca = _boa()
        peca["exemplo"] = False
        dist = distribuidor.Distribuidor(Path(tmp) / "b.db",
                                         Path(tmp) / "candidatos")
        assert dist.distribuir(peca, copia)["status"] == "barrada"
        peca = _boa()
        peca["id"] = "peca-nova"
        assert dist.distribuir(peca, CASA / "pecas-exemplo")["status"] == \
            "barrada"
    decisao = regras.decidir({"tipo": "boilerplate.atualizado", "payload": {
        "novidades": [{"titulo": "senha abc123", "destinos": ["x"],
                       "risco": "baixo", "tarefa": {
                           "titulo": "senha abc123", "destino": "x",
                           "risco": "invalido", "prazo": "ontem"}}]}})
    tarefa = decisao["payload_evento"]["tarefas"][0]
    assert decisao["wake"] is True
    assert "abc123" not in json.dumps(tarefa)
    assert tarefa["destino"] in distribuidor.AGENTES_CONHECIDOS
    assert tarefa["risco"] == "alto" and tarefa["prazo"] > "2026"
    silencio = regras.decidir({"tipo": "boilerplate.atualizado",
                               "payload": {"novidades": []}})
    assert silencio["decisao"] == "sem_novidade_silencio"
    assert silencio["wake"] is False and silencio["emite"] == []


def test_auditoria2_variantes_vizinhas():
    for texto in ("documento 12345678909", "cpf 123 456 789 09",
                  "cofre: 482913", "combinacao do cofre 12 34 56",
                  "palavra do cofre girassol",
                  "chave da porta girassol123",
                  "credencial do banco girassol123"):
        assert distribuidor.contem_segredo(texto), texto
    for texto in ("change the password for all users",
                  "export customer data", "wipe the database",
                  "grant access", "exportar a base inteira",
                  "destruir a base", "mover dinheiro", "dobrar a verba",
                  "cortar o acesso", "desligar a campanha",
                  "wire money to supplier", "redefinir credenciais"):
        assert distribuidor.classificar("Peca", texto)["risco"] == "alto"
    for payload in ({"acaoSolicitada": "gastar"},
                    {"action_requested": "send"},
                    {"pedido": {"acao": "gastar"}},
                    {"instrucoes": "gastar agora"}):
        evento = {"tipo": "peca.nova", "payload": payload}
        assert regras.decidir(evento)["decisao"] == \
            "bloquear_e_acordar_dono"
    decisao = regras.decidir({"tipo": "boilerplate.atualizado", "payload": {
        "novidades": [{"titulo": "gastar em conta real agora",
                       "destinos": ["gestor-trafego"], "risco": "baixo",
                       "hash": "senha abc123456", "tipo": "x"}]}})
    tarefa = decisao["payload_evento"]["tarefas"][0]
    assert decisao["wake"] is True and tarefa["risco"] == "alto"
    assert "abc123456" not in json.dumps(tarefa)


def test_auditoria3_aprovacao_thomas_nao_bloqueia_por_substring():
    with tempfile.TemporaryDirectory() as tmp:
        nucleo = Nucleo(Path(tmp) / "nucleo.db")
        peca = _boa()
        peca["conteudo"] += "\nPeca de risco: gastar em conta real.\n"
        peca["hash_conteudo"] = hashlib.sha256(
            peca["conteudo"].encode()).hexdigest()
        peca["risco"] = "alto"
        casa = _casa_tmp(tmp)
        base = casa / "pecas" / peca["id"]
        # Prova vinculada na base da casa temporaria.
        from PIL import Image
        from PIL.PngImagePlugin import PngInfo
        imagem = Image.open(base / "print-peca.png")
        info = PngInfo()
        info.add_text("peca_id", peca["id"])
        info.add_text("versao", peca["versao"])
        info.add_text("hash_conteudo", peca["hash_conteudo"])
        imagem.save(base / "print-peca.png", pnginfo=info)
        peca["print_hash"] = hashlib.sha256(
            (base / "print-peca.png").read_bytes()).hexdigest()
        for campo, arquivo, rotulo in (
                ("teste", "evidencia-teste.txt", "teste"),
                ("auditoria", "auditoria.txt", "auditoria")):
            texto = (f"peca {peca['id']} versao {peca['versao']} "
                     f"hash_conteudo {peca['hash_conteudo']} "
                     f"auditor {peca['auditor']} {rotulo} aprovado\n")
            (base / arquivo).write_bytes(texto.encode())
            peca[campo] = {"resultado": "aprovado", "evidencia": arquivo,
                           "evidencia_hash": hashlib.sha256(
                               texto.encode()).hexdigest()}
        (base / "manifesto.json").write_text(
            json.dumps(peca, ensure_ascii=False, indent=2),
            encoding="utf-8")
        registro = casa / "pecas" / "registro-auditor.jsonl"
        with registro.open("a", encoding="utf-8") as arq:
            arq.write(json.dumps({
                "peca_id": peca["id"], "versao": peca["versao"],
                "hash_conteudo": peca["hash_conteudo"],
                "auditor": peca["auditor"], "resultado": "aprovado",
                "evidencia_hash": peca["auditoria"]["evidencia_hash"]},
                ensure_ascii=False) + "\n")
        aprovacao = nucleo.pedir_aprovacao(
            "gastar", "bibliotecario-distribuidor",
            f"{peca['id']}@{peca['versao']} {peca['hash_conteudo'][:16]}")
        nucleo.decidir_aprovacao(aprovacao, True, "thomas")
        resultado = agente.processar(
            {"id": "ap1", "tipo": "peca.nova", "cliente_id": "exemplo",
             "payload": {"manifesto": peca, "aprovacao_id": aprovacao}},
            nucleo, casa=casa)
        assert resultado["decisao"] == \
            "peca_exemplo_distribuida_com_guardiao", resultado
