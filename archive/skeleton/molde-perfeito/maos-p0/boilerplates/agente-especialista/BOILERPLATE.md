# Boilerplate agente-especialista

Camada: nucleo-universal. Nucleo usado: variavel provada, checklist, QA objetivo, trace.

Gerador: `maos_p0.boilerplates.gerar("agente-especialista", variaveis)`. Variavel so entra com valor e fonte provada, sem fonte o gerador recusa e lista a lacuna.

## Variaveis obrigatorias com fonte
- nome
- funcao_unica
- dono
- skill_principal
- topologia

## Secoes
- identidade e dono
- estado e blackboard
- memoria tipada
- skills e ferramentas com permissao
- ciclos 0 a 6
- verificador independente
- estado honesto

## Checklist
- skill antes de persona
- dono unico de escrita
- orcamento e teto anti-loop
- custo por sucesso verificado

## QA
- qa_gate_molde aprovado no manifesto
- contrato de delegacao aprovado

## Exemplo bom
Especialista com fronteira limpa e verificador diferente.

## Exemplo ruim
Persona bonita sem fila, trace nem prova, estado honesto declara.
