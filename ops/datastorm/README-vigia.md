# Vigia do pipeline DataStorm

Script: `vigia.py`. Registro do funil: `registro-pipeline.json`. Visão rápida: `PIPELINE.md`.

## O que ele faz

De 5 em 5 minutos, sem IA na leitura:

1. Consulta as conversas do chat pela API do DataStorm, com Bearer token.
2. Compara com a rodada anterior, guardada em `vigia-estado.json`, para nunca alertar duas vezes a mesma mensagem.
3. Classifica por regra: novo "sim" de responsável vira fila B, pedido para mandar vira fila A, resposta de quem já recebeu PDF vira alerta urgente para o Thomas assumir, recusa encerra.
4. Atualiza o registro com etapa, última mensagem, histórico e próximo passo.
5. Sem sinal relevante, silêncio total. Com sinal, a rotina avisa o Thomas no WhatsApp.

Teste feito em 12/12/2026 com simulação: classificou os quatro tipos corretamente e a segunda rodada idêntica ficou em silêncio.

## O que falta para rodar ao vivo

Um passo só, manual, porque envolve credencial:

1. No DataStorm logado, Configurações, aba APIs, criar uma chave de API nova, por exemplo com nome "vigia-pipeline".
2. Guardar a chave no cofre do ambiente, nunca em arquivo comum, log ou memória. O script lê da variável `DATASTORM_API_KEY` injetada na hora de rodar.
3. Na documentação da mesma tela, confirmar o caminho exato do endpoint de chat. O script tenta `/api/chat/conversations`, `/api/conversations` e `/api/chat`. Se for outro, definir `DATASTORM_CHAT_PATH` com o caminho certo.
4. Ligar a rotina já criada e desligada: `datastorm-vigia-pipeline-5min`, intervalo de 5 minutos, entrega no WhatsApp do Thomas.

Quem faz: o Thomas cria a chave e guarda no cofre, ou autoriza o agente principal a criar pelo navegador logado e guardar direto no cofre, sem mostrar a chave no chat. Subagente não opera navegador ao vivo, por isso esse passo ficou para o agente principal ou para o Thomas.

## Comandos

- Estado e o que falta: `python3 vigia.py --status`
- Rodada normal: `DATASTORM_API_KEY=... python3 vigia.py`
- Testar classificação sem API: `python3 vigia.py --simular arquivo.json`

Saída sempre em JSON. `{"sinal": false}` é silêncio. `{"sinal": true, "alertas": [...]}` é aviso ao Thomas.

## Segurança

- A chave nunca é gravada em arquivo, log ou relatório pelo script.
- O vigia só lê. Nunca envia mensagem para lead, nunca gasta, nunca apaga.
- Erro de API fica no `vigia.log` e só vira aviso se falhar 3 rodadas seguidas, pela rotina.
