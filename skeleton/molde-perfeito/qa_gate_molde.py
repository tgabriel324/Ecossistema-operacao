#!/usr/bin/env python3
"""QA gate do molde de agente perfeito, padrao 17/12/2026.

Reprova agente sem identidade e dono, estado, memoria tipada, percepcao
com fonte, skills, ferramentas e permissoes, ciclos, topologia com motivo,
dono unico de escrita, verificador independente, orcamento e teto anti-loop,
idempotencia, trace, metrica de custo por sucesso, seguranca e aprendizado
governado. Manifesto aprovado prova desenho, nao prova agente vivo.
Uso: python3 qa_gate_molde.py --manifesto agente.json
"""
import argparse, json, sys
from pathlib import Path

OBRIGATORIOS = {
    "identidade": ["nome", "funcao_unica", "dono", "valores", "limites", "quando_chama_thomas"],
    "cerebro": ["cortex", "hipotalamo", "cerebelo", "limbico", "tronco"],
    "estado": ["objetivo", "etapa_fila", "bloqueios", "prazo", "checkpoint_retomada", "blackboard_tipado"],
    "memoria": ["trabalho", "curta", "longa", "episodica", "semantica", "procedural", "prospectiva", "emocional", "fonte_unica", "governanca"],
    "percepcao": ["fontes_na_ordem", "conferencia_identidade", "fato_inferencia_opiniao", "prova_com_fonte", "sem_fonte_para_e_reporta"],
    "sentidos": ["olhos", "ouvidos", "contexto", "prova"],
    "skills": ["principal", "biblioteca", "carregamento_sob_demanda", "por_que_agente_separado"],
    "linguagem": ["scripts", "reacoes", "contrato_delegacao"],
    "ferramentas": ["leitura", "rascunho_proposta", "execucao_e_aprovacao", "proibidas", "permissao_minima", "policy_engine", "idempotencia", "confirmacao_efeito"],
    "acao": ["executa_sozinho", "para_e_chama_thomas", "ordem"],
    "ciclos": ["ciclo0_percepcao", "ciclo1_microciclo", "ciclo2_plano_execucao", "ciclo3_alternativas", "ciclo4_critica_verificacao", "ciclo5_aprendizado_consolidacao", "ciclo6_governanca_parada"],
    "topologia": ["tipo", "motivo", "quando_nao_usar", "dono_unico_escrita", "verificador_independente", "trava_duplicidade", "resolucao_conflito"],
    "operacao": ["fila_dono_por_item", "orcamento", "teto_anti_loop", "trace", "retry_timeout", "kill_switch"],
    "seguranca": ["conteudo_externo_e_dado", "segredo_fora_do_prompt", "sandbox_rede", "aprovacao_thomas", "separacao_de_deveres"],
    "aprendizado": ["erro_vira_regra", "correcao_vira_trava", "resultado_vira_metrica", "licao_testada_antes_promover", "quem_propoe_quem_aprova", "esquecimento_rollback"],
    "cortex_proprio": ["pasta_por_missao", "arquivos", "le_antes_de_agir", "atualiza_depois", "ficha_obrigatoria", "ordem_fontes_google_primeiro", "print_evidencia_nunca_asset", "sem_fonte_para_e_reporta", "imagem_primeiro_especificacao", "matriz_parcial_reprova", "kael_confere_prova"],
    "estado_honesto": ["fila_real", "script_proprio", "carregamento_automatico_contexto", "missao_real_registrada", "o_que_falta_e_dono"],
}
LISTAS = ["regras", "travas", "metricas"]
ESCALARES = ["entrada", "saida", "criterio_pronto", "auditor"]

def vazio(v):
    return v is None or (isinstance(v, str) and not v.strip()) or (isinstance(v, (list, dict)) and len(v) == 0)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifesto", required=True)
    args = ap.parse_args()
    try:
        data = json.loads(Path(args.manifesto).read_text(encoding="utf-8"))
    except Exception as e:
        print("REPROVADO")
        print("-", "JSON invalido:", e)
        return 1
    if not isinstance(data, dict):
        print("REPROVADO")
        print("-", "manifesto precisa ser objeto JSON")
        return 1
    erros = []
    for secao, campos in OBRIGATORIOS.items():
        bloco = data.get(secao)
        if not isinstance(bloco, dict):
            erros.append(f"sem {secao}")
            continue
        for campo in campos:
            if vazio(bloco.get(campo)):
                erros.append(f"{secao}.{campo} vazio")
    for campo in LISTAS:
        if vazio(data.get(campo)):
            erros.append(f"sem {campo}")
    for campo in ESCALARES:
        if vazio(data.get(campo)):
            erros.append(f"sem {campo}")
    if not data.get("versao_esqueleto"):
        erros.append("sem versao_esqueleto")
    if True:
        fabrica = data.get("fabrica")
        if not isinstance(fabrica, dict):
            erros.append("sem fabrica")
        else:
            for campo in ["gerador", "wake", "autocriacao", "adaptadores", "piloto",
                          "qualidade_desejo", "contorno", "fontes_identidade",
                          "substituto_plantao", "migracao"]:
                valor = fabrica.get(campo)
                if vazio(valor) or (isinstance(valor, str) and (len(valor.strip()) < 20 or len(set(valor.lower().split())) < 4)):
                    erros.append(f"fabrica.{campo} vazio ou curto demais")
    metricas = " ".join(str(m).lower() for m in data.get("metricas", []))
    if "custo por sucesso" not in metricas:
        erros.append("metricas sem custo por sucesso verificado")
    texto = json.dumps(data, ensure_ascii=False)
    if "\u2014" in texto:
        erros.append("travessao gigante proibido")
    if erros:
        print("REPROVADO")
        for e in erros:
            print("-", e)
        return 1
    print("APROVADO")
    print("agente:", data["identidade"]["nome"])
    print("funcao:", data["identidade"]["funcao_unica"])
    print("skill principal:", data["skills"]["principal"])
    print("topologia:", data["topologia"]["tipo"])
    print("metricas:", len(data["metricas"]), "travas:", len(data["travas"]), "regras:", len(data["regras"]))
    return 0

if __name__ == "__main__":
    sys.exit(main())
