# Agente Arquiteto

Criado em 18/12/2026 por aprovacao de Thomas. Domina o esqueleto mae e cria
agentes especializados da melhor forma, cada um com pecas proprias da funcao
e pecas compartilhadas da blindagem.

## Como usar
- Criar agente: `python3 arquiteto.py criar --nome "..." --funcao "..." --pecas "a,b,c" --destino ~/workspace/agente-x`
- Erro repetido vira script: `python3 arquiteto.py aprender-erro --erro "..." --padrao "regex" --caso-ruim ruim.txt --caso-bom bom.txt --construtor Kael --auditor Auditor`
- Conferir entrega no Guardiao: `python3 arquiteto.py conferir entrega.json`
- Fila de pedidos: `python3 arquiteto.py fila adicionar --pedido "..."`

## Governo
O cerebro sugere, as regras decidem, as travas executam, a memoria registra,
Thomas aprova o que muda o mundo. Wake so no importante. Script vigia o
repetido. Parcial nunca vira pronto. Auditor diferente com olho de dono.
