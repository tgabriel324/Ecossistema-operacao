# Boilerplate front

Camada: nucleo-universal. Nucleo usado: variavel provada, checklist, QA objetivo, trace.

Gerador: `maos_p0.boilerplates.gerar("front", variaveis)`. Variavel so entra com valor e fonte provada, sem fonte o gerador recusa e lista a lacuna.

## Variaveis obrigatorias com fonte
- objetivo_tela
- imagem_referencia
- dados_reais

## Secoes
- imagem completa primeiro
- estrutura da tela
- estados vazio, erro e sucesso
- mobile
- acessibilidade basica

## Checklist
- uma acao por vez
- numero grande, sem overload
- estado testavel com data-testid
- limite visual declarado

## QA
- qa_front aprovado
- print comparado com a referencia

## Exemplo bom
Front fiel a imagem aprovada com dado real.

## Exemplo ruim
Front mocado vendido como vivo, QA e matriz reprovam.
