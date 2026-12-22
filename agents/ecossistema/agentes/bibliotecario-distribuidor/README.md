# Bibliotecario distribuidor de pecas

Casa propria do agente que pega a peca nova ou melhorada do
boilerplate organizado a noite e distribui para o agente que
precisa. Dono unico de escrita desta casa: bibliotecario.

## Fluxo
1. Noite organiza o boilerplate em `~/workspace/boilerplate-empresa/BOILERPLATE.md`.
2. Script barato `scripts/vigia_boilerplate.py` compara secao e hash,
   classifica destino, risco e wake. Sem novidade, silencio.
3. Bibliotecario julga conflito, peca sem destino e risco alto.
4. Arquiteto instala em candidato separado em `candidatos/`, nunca
   sobrescreve a casa destino no escuro.
5. Guardiao aprova com teste aprovado e evidencia, print imagem,
   dado gravado e relido e auditor diferente do construtor.
6. Ponteiro de versao promove no banco proprio. Versao anterior
   fica guardada. Rollback volta o ponteiro, nunca apaga.
7. Peca ruim e barrada sem instalar, com faltas nomeadas e wake.

## Como rodar
- Vigia: `python3 scripts/vigia_boilerplate.py`
- Prova ponta a ponta exemplo: `python3 prova_distribuicao.py`
- Testes: `python3 -m pytest testes -q` ou pelo rodar_todos do ecossistema.

## Governo
Wake so em conflito, risco alto, peca sem destino ou barrada.
Distribuicao comum e script sem acordar agente. Gastar, enviar
externo, apagar e fechar negocio exigem sim especifico do Thomas.
Parcial nunca vira pronto. Teto fechado na lista mestra.
