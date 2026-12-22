# Operacao e fila

Quem faz o que, prazo, dono unico de escrita, gargalo, substituto, plantao e wake so no fogo. Um item travado nao trava a operacao.

## Pecas proprias
- fila com dono e prazo
- detector de gargalo
- plantao e substituto

## Pecas existentes reutilizadas
- ~/workspace/agente-molde-perfeito/maos-p0/

## Eventos
- Consome: agente.criado, entrega.reprovada, gasto.sem_conversao
- Emite: tarefa.atribuida, fogo.alerta

## Metrica
fila sem item vencido sem dono

## Governo
Falha fechada em gastar, enviar externo, apagar e fechar negocio sem aprovacao do Thomas. Wake so no importante. Parcial nunca vira pronto.
