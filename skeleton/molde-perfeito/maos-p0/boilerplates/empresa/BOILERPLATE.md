# Boilerplate empresa

Camada: nucleo-universal. Nucleo usado: variavel provada, checklist, QA objetivo, trace.

Gerador: `maos_p0.boilerplates.gerar("empresa", variaveis)`. Variavel so entra com valor e fonte provada, sem fonte o gerador recusa e lista a lacuna.

## Variaveis obrigatorias com fonte
- nicho
- oferta
- dono
- canal_venda

## Secoes
- identidade e dono
- oferta
- funil e mensagens a aprovar
- vigia e fila
- QA e metricas
- rotina do dono

## Checklist
- mensagens aprovadas por Thomas antes de ligar
- fila com dono por item
- policy engine ligado
- trace e custo por sucesso

## QA
- contrato de delegacao aprovado
- qa_gate do molde aprovado

## Exemplo bom
Empresa nascendo do molde com dono, oferta e canal provados.

## Exemplo ruim
Empresa generica sem dono nem oferta, gerador recusa.
