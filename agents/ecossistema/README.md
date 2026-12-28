# Ecossistema Nyroh de agentes

> Em uso, as casas rodam dentro de `services/nucleo/servidor.py`, que o app liga sozinho. Cada evento do app passa por elas e a decisao aparece na tela Agentes e scripts. Os comandos abaixo servem para mexer nas casas sem o app.

Operacao assinatura de R$ 1.000 para atender 1.000, 2.000 clientes.
Treze agentes especializados, cada um com casa propria, ligados por
nucleo comum leve de evento, aprovacao e log de decisao.

## Agentes
Arquiteto, Auditor Guardiao, Gestor de trafego, Gestor de cliente,
Gestor de onboarding, Funil e oferta, Producao premium, Reputacao,
Financeiro e cobranca, Suporte e sucesso, Dados e aprendizado,
Operacao e fila, Bibliotecario distribuidor de pecas. Cada casa em `agentes/<id>/` com front, banco,
fila, scripts, cerebro, lista mestra, testes e relatorio.

## Como rodar
- Gerar casas: `python3 arquiteto/gerador.py`
- Testes de todas casas: `python3 testes/rodar_todos.py`
- Prova ponta a ponta exemplo: `python3 e2e.py`

## Governo
O cerebro sugere, as regras decidem, as travas executam, a memoria
registra, Thomas aprova o que muda o mundo. Gastar, enviar externo,
apagar e fechar negocio bloqueiam sem sim especifico registrado.
Wake so no importante. Erro repetido vira script barato governado.
Parcial nunca vira pronto. Teto fechado por frente, auditor diferente.

## Limite honesto
Provado localmente com fixture marcada exemplo. Cliente real, conta
real, dinheiro real, publicacao e piloto dependem de sim especifico
do Thomas, dono nomeado na lista mestra.

## Atualizacao 19/12/2026, bibliotecario distribuidor
Decimo terceiro agente, casa propria em
`agentes/bibliotecario-distribuidor/`. Noite organiza o boilerplate,
script vigia secao e hash e classifica destino, risco e wake,
bibliotecario julga conflito, arquiteto instala em candidato,
Guardiao aprova com teste print dado relido e auditor diferente,
ponteiro de versao promove com rollback e peca ruim e barrada.
Prova exemplo: `python3 agentes/bibliotecario-distribuidor/prova_distribuicao.py`,
relatorio em `relatorios/distribuicao-exemplo.json`.
