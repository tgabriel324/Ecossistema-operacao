#!/usr/bin/env python3
import json, sys
from pathlib import Path
GRAVES=[
("referencia_primeiro","sem referência ou imagem primeiro"),
("lista_mestra_congelada","sem lista mestra congelada"),
("desejo_experiencia","experiência confusa ou meia boca"),
("prova_lugar_real","prova não foi no lugar real"),
("print_comparado","print não aberto e comparado"),
("imagem_aparece","imagem ou asset não aparece onde Thomas vê"),
("sem_nome_arquivo_vazando","nome de arquivo vazando na tela"),
("camada_navegavel","camada não navegável ou emaranhado"),
("visual_destrinchado","anúncio ou prova visual só em resumo"),
("auditor_diferente_dono","auditor diferente com olho de dono não aprovou"),
("parcial_nao_vendido_como_pronto","parcial vendido como pronto"),
("dado_gravado_relido","dado gravado não relido ou não aplicável declarado"),
("sem_travessao_gigante","travessão gigante presente"),
("sem_gastar_enviar_apagar_fechar_sem_aprovacao","gastou, enviou, apagou ou fechou sem aprovação específica"),
]
ARQUIVOS=["referencia","lista_mestra","print","auditoria"]
def texto(v):
    return v.strip() if isinstance(v,str) else ""
def conferir(d, base):
    f=[m for c,m in GRAVES if d.get(c) is not True]
    for c in ARQUIVOS:
        v=texto(d.get(c))
        if not v:
            f.append(f"evidência ausente: {c}"); continue
        p=Path(v).expanduser()
        if not p.is_absolute(): p=(base/p)
        if not p.is_file(): f.append(f"evidência não existe: {c} em {v}")
        elif c=="print" and p.suffix.lower() not in {".png",".jpg",".jpeg",".webp"}:
            f.append("print não é imagem png, jpg ou webp")
    lugar=texto(d.get("lugar_real"))
    if not (lugar.startswith("https://") or Path(lugar).expanduser().exists()):
        f.append("lugar_real precisa URL https ou caminho existente")
    construtor=texto(d.get("construtor")); auditor=texto(d.get("auditor"))
    if not construtor or not auditor or construtor.lower()==auditor.lower():
        f.append("auditor precisa nome diferente do construtor")
    if d.get("preenchido_por") != "auditor":
        f.append("JSON precisa ser preenchido pelo auditor, não pelo construtor")
    if d.get("bloqueio"):
        if len(texto(d.get("rotas_tentadas")))<20: f.append("bloqueio sem rotas tentadas descritas")
        if len(texto(d.get("contorno")))<20: f.append("bloqueio sem contorno pronto descrito")
    return f
def main():
    if len(sys.argv)!=2:
        print("REPROVADO: uso python3 guardiao.py entrega.json"); return 1
    caminho=Path(sys.argv[1]).expanduser()
    try:
        dados=json.loads(caminho.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"REPROVADO: não consegui ler JSON válido em {caminho}: {e}"); return 1
    if not isinstance(dados,dict):
        print("REPROVADO: JSON precisa ser objeto"); return 1
    falhas=conferir(dados,caminho.parent)
    if falhas:
        print("REPROVADO pelo Guardião de Qualidade Máxima")
        [print(f"- {x}") for x in falhas]
        return 1
    print("DECLARAÇÃO CONFERIDA pelo Guardião. Evidências existem. Entrega ainda exige print aberto comparado e auditor dono assinado anexados.")
    return 0
if __name__=="__main__":
    raise SystemExit(main())
