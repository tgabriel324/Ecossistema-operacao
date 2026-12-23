# Boilerplate backend

Camada: nucleo-universal. Nucleo usado: variavel provada, checklist, QA objetivo, trace.

Gerador: `maos_p0.boilerplates.gerar("backend", variaveis)`. Variavel so entra com valor e fonte provada, sem fonte o gerador recusa e lista a lacuna.

## Variaveis obrigatorias com fonte
- entidades
- regras_negocio
- banco

## Secoes
- contrato de API
- validacao de entrada
- autorizacao no servidor
- idempotencia
- fila e dead letter
- trace e log sem segredo

## Checklist
- dado gravado e relido
- duplicidade travada no banco
- segredo fora do prompt e do log
- rollback ensaiado

## QA
- qa_servidor_sqlite aprovado
- gateway com catalogo e idempotencia

## Exemplo bom
API com idempotencia e leitura de volta provada.

## Exemplo ruim
Retry sem idempotencia duplicando efeito, gateway e fila travam.
