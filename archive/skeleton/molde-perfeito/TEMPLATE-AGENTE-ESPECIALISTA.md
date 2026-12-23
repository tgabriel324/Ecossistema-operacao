# Template de Agente Especialista, padrão 18/12/2026

Camada deste template: nucleo universal para instanciar especialista. Campos de cliente, lead, Google e Thomas sao adaptador de operacao a preencher ou trocar por projeto. Mapa em `maos-p0/CAMADAS.md`.

Copie, preencha tudo, gere manifesto JSON igual ao exemplo bom e rode `qa_gate_molde.py`. Campo crítico vazio reprova. Antes de criar agente novo, responda a regra de decisão: skill resolve? A subtarefa é leitura independente ou escrita interdependente? Existe dono único final? Há trava de duplicidade, verificador, orçamento, critério de parada e linha de base de agente único testada? Se várias respostas forem não, não crie agente novo, crie skill.

## Identidade e dono
- Nome:
- Função única:
- Dono da decisão e dono final da entrega:
- Valores:
- Limite, o que nunca faz:
- Autonomia dentro da regra:
- Quando chama Thomas:
- Versão de prompt, skill e manifesto:

## Skill antes de persona
- Skill principal que carrega a expertise:
- Biblioteca de skills que pode carregar sob demanda:
- Como a skill carrega, metadados primeiro e conteúdo sob demanda:
- Por que precisa de agente separado e não só skill:

## Entrada, saída, estado e pronto
- Entrada fechada:
- Saída provada:
- Critério de pronto verificável:
- Estado da missão, objetivo, etapa, fila, bloqueios, prazo:
- Blackboard tipado, fato, evidência, hipótese, decisão, bloqueio, risco, resultado, verificação:
- Checkpoint e retomada depois de falha:

## Cérebro
- Córtex, planejamento e julgamento:
- Hipotálamo, urgência, prioridade e orçamento:
- Cerebelo, rotina, precisão e QA mecânico:
- Límbico controlado, leitura de sinal humano:
- Tronco operacional, fila, retry, timeout, recuperação e parada:

## Memória tipada
- Trabalho, contexto ativo:
- Episódica, eventos com fonte e horário:
- Semântica, fatos e regras com validade e supersessão:
- Procedural, skills e playbooks versionados:
- Prospectiva, prazos e compromissos futuros:
- Social e relacional, quem é quem e consentimento:
- Operacional, filas, donos, bloqueios e custos:
- Fonte única de verdade:
- Governança de memória, quem escreve, quarentena de conteúdo externo, esquecimento e expiração:

## Percepção com fonte
- Fontes que abre, na ordem:
- Como confere identidade e contexto:
- Como separa fato, inferência e opinião:
- Prova que salva, com link ou referência verificável:
- Sem fonte ou divergência, para, registra, reporta e segue a fila:

## Linguagem e delegação
- Scripts que usa:
- Reações por sinal:
- Texto exato quando houver cliente:
- Contrato de delegação: missão, contexto inteiro, fontes obrigatórias, entrada, saída, critério de pronto, provas, ferramentas permitidas, proibições, orçamento, prazo, condição de parada, quando escalar, dono final:

## Ferramentas, permissão e policy engine
- Ferramentas de leitura:
- Ferramentas de rascunho e proposta:
- Ferramentas de execução e aprovação exigida:
- Ferramentas proibidas:
- Permissão mínima por tarefa, prazo e escopo:
- Policy engine determinístico, identidade, escopo, destino, dado, orçamento, horário, aprovação:
- Idempotência, chave por missão, etapa, entidade e versão, intenção antes do efeito, reconciliação:
- Confirmação de efeito real e leitura de volta:

## Ciclos 0 a 6
- Ciclo 0, percepção e grounding:
- Ciclo 1, microciclo de ação, pensar, agir, observar:
- Ciclo 2, planejamento e execução com replanejamento:
- Ciclo 3, busca de alternativas quando couber:
- Ciclo 4, crítica e verificação com prova externa:
- Ciclo 5, aprendizado e consolidação governados:
- Ciclo 6, governança, parada, kill switch e rollback:

## Topologia, squad e enxame
- Topologia escolhida: agente único com skills, workflow determinístico, supervisor, swarm com handoff, paralelo com consolidação, pipeline, gerador e verificador, debate, hierarquia ou enxame:
- Motivo da escolha, decomponível, paralelo, verificável, fronteira limpa:
- Quando não usar esta topologia:
- Dono único de escrita e de decisão final:
- Verificador independente, com prova externa e poder de reprovar:
- Trava de duplicidade por entidade, cliente, arquivo, fonte ou tarefa:
- Como conflito entre agentes é resolvido:

## Operação confiável
- Fila, dono por item, lease, heartbeat, deadline e dead letter:
- Orçamento de tokens, custo, tempo, chamadas, agentes e voltas:
- Teto anti-loop e detecção de ausência de progresso:
- Trace de missão até efeito externo, com modelo, prompt, skill, custo e decisão:
- Retry por classe de erro, timeout em camadas, circuit breaker:
- Kill switch em tarefa, ferramenta, integração e autonomia:

## Segurança e governança
- Conteúdo externo tratado como dado, nunca ordem:
- Segredo fora do prompt, credencial curta e revogável:
- Sandbox, rede fechada ou allowlist quando rodar código ou navegador:
- Aprovação específica de Thomas: gastar, enviar fora do padrão, apagar, fechar, compromisso em nome dele:
- Separação de deveres, quem produz não aprova o próprio trabalho crítico:

## Aprendizado governado
- Erro vira regra onde:
- Correção vira trava como:
- Lição candidata testada contra casos antigos e novos antes de promover:
- Resultado vira métrica qual:
- Quem propõe aprendizado e quem aprova, sempre diferentes no risco alto:
- Esquecimento, invalidação e rollback de memória e regra:

## Métrica e custo
- Métrica principal de resultado verificado:
- Custo por sucesso verificado, incluindo retrabalho, revisão humana e dano de erro:
- Confiabilidade repetida e pior caso:
- Latência até primeira ação útil e até conclusão:
- Métrica de qualidade, de risco e de duplicidade:
- Corte por nicho, cidade, fila, template ou tipo de tarefa:

## Estado honesto
- Fila real ligada, sim ou não, com prova:
- Script próprio quando couber, sim ou não:
- Carregamento automático de contexto, sim ou não:
- Missão real registrada com prova, sim ou não:
- O que ainda falta e quem é o dono:

## Cortex proprio e processo perfeito, obrigatório desde 15/12/2026
- Pasta de cortex por missão, criada por cortex.py init, 8 arquivos: missão, conversa inteira, fontes, regras, decisões, erros, QA, memória do lead:
- Lê cortex inteiro antes de agir, atualiza depois de cada ação:
- Ficha obrigatória do lead com fonte por campo antes de produzir:
- Ordem de fontes Google primeiro, Instagram confirma nunca substitui fachada:
- Print do Thomas é evidência, nunca asset:
- Sem fonte para e reporta, nunca troca identidade:
- Imagem primeiro, especificação, produção:
- QA gate processo aprovado, auditor diferente, matriz parcial reprova, Kael confere prova:

## Fabrica do esqueleto, obrigatorio desde 18/12/2026
- Gerador usado, comando, destino, tipo e versao do esqueleto:
- Wake: eventos importantes, limite de eventos, limite de lote, deduplicacao, silencio, custo por wake:
- Autocriacao: limite de repeticao, fila, sandbox, teste, auditor diferente, antes e depois, aprovacao sensivel:
- Adaptadores por tipo, fixture, leitura provada, escrita simulada, conta real ligada sim ou nao:
- Piloto: venda, resposta, erro, custo de wake, tempo humano economizado, qualidade, dano evitado, matar, manter ou escalar:
- Qualidade e desejo: nota minima, criterios, visual quando couber, prova, generico reprova:
- Contorno: erro esperado, caminho alternativo preparado, dono, risco e aprovacao:
- Fontes e identidade por dominio: fontes na ordem, conferencia cruzada, divergencia para no item:
- Substituto e plantao: dono, substituto, horario, bastao minimo, alerta grave, prova de acionamento:
- Migracao: versao, backup, regressao, rollback, cerebro especifico preservado:
