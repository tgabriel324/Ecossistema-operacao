# Lista mestra congelada, esqueleto agentes nivel mercado

Autorizacao: Thomas, 20/12/2026, fazer tudo que foi listado.
Escopo local. Sem gastar, sem enviar externo, sem producao, sem cliente real.

## Itens
1. Observabilidade total: trace, span, metrica, log estruturado, correlacao, redacao de segredo.
2. Fila idempotente: dedup, lease, ack, nack, retry com espera, dead letter, replay, isolamento por cliente.
3. Recuperacao de falha: lease vencido, checkpoint, backup com hash, restore verificado, circuit breaker.
4. Seguranca e permissao: papel, escopo, negar por padrao, isolamento por cliente, aprovacao Thomas, auditoria com cadeia de hash.
5. Avaliacao continua: casos dourados, placar, regressao contra base, limiar de aprovacao.
6. Custo por tarefa: livro de custo script e LLM, teto por tarefa agente cliente, wake so importante.
7. Memoria versionada: versao imutavel, pai, hash, historico, diff, rollback por ponteiro.
8. Teste de caos: falha, duplicidade, atraso, crash sem ack, recuperacao provada.
9. Integracao oficial preparada: Meta, Google, WhatsApp Cloud, gateway, CRM, dry-run, assinatura webhook, limite de taxa, sem conta real e sem segredo.
10. Front vivo local: tela clara, numero grande, uma acao, dado exemplo rotulado, servidor local.
11. Auditor independente Guardiao: auditor diferente, sondas caixa-preta, matriz sim parcial nao.
12. Autocriacao governada: proposta, sandbox, teste, auditor diferente, promocao, revogacao, sem autoaprovacao.

## Criterio de pronto interno
- Teste executavel passando e dado gravado e relido.
- Falha fechada em gastar, enviar externo, apagar e fechar negocio.
- Nenhum segredo real, nenhuma chamada de rede de integracao, nenhum dado real.
- Parcial nunca vira pronto. Decisao externa com dono nomeado.

## Fora do 100% interno, dono Thomas
- Conta real Meta Google WhatsApp gateway CRM e credencial oficial.
- Publicar front, piloto cliente real, dinheiro real, producao.
- Homologacao humana clicando e retencao de cliente real.
