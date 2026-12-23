"""Adaptadores de operacao sobre o nucleo universal.

Aqui mora o que e regra da operacao atual, nao lei do esqueleto:
aprovador padrao, papeis autorizados e resultados cuja garantia e
proibida nesta operacao. Outro projeto troca o adaptador e reaproveita
o nucleo sem reescrever policy, fila, gateway ou QA.
"""
from .comum import garantias_de_resultado

APROVADOR_PADRAO = "Thomas"
PAPEIS_CANCELAMENTO_PADRAO = {"Thomas", "Kael", "coordenador"}
AUTORIZADOS_REGISTRO_PADRAO = {"Thomas", "Kael"}
ALVOS_PROMESSA_PROIBIDA_OPERACAO = (
    "primeiro lugar", "top 1", "topo do google", "topo", "agenda cheia",
    "resultado", "resultados", "venda", "vendas", "lead", "leads",
    "cliente", "clientes", "retorno", "retornos", "lucro", "lucros",
    "faturamento", "faturamentos", "citacao", "citacoes", "avaliacao",
    "avaliacoes", "nota 5", "nota cinco", "nota maxima", "nota",
    "posicao", "posicoes", "ranking", "rankings",
)

CONFIG_POLICY_PADRAO = {
    "aprovador": APROVADOR_PADRAO,
    "verificar_promessas": True,
    "alvos_promessa": ALVOS_PROMESSA_PROIBIDA_OPERACAO,
}


def promessas_proibidas_operacao(texto):
    return garantias_de_resultado(texto, alvos=ALVOS_PROMESSA_PROIBIDA_OPERACAO)
