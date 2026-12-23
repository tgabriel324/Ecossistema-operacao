# Blueprint do Agente Perfeito, versão 18/12/2026

Camada deste documento: nucleo universal do agente. Nomes de Thomas, Kael, cliente e operacao atual aparecem como adaptador configuravel ou exemplo de instancia, nao como lei universal. Mapa completo em `maos-p0/CAMADAS.md`.

Estrutura ideal de um agente perto de um ser humano perfeito, inerente antes da tarefa, atualizada com a pesquisa de vídeos, artigos, papers, GitHub e frameworks entregue a Thomas em 17/12/2026. Não é nome bonito. Cada parte tem função, entrada, saída, trava e prova.

Frase de governo: **O cérebro sugere. As regras decidem. As travas executam. A memória registra. Thomas aprova o que muda o mundo.**

Agente bom não é um prompt grande com nome de cargo. Agente bom é um sistema com identidade, estado, memória tipada, percepção com fonte, ferramentas com permissão, ciclo de decisão, verificação externa, limites, registro, custo controlado e aprendizado governado.

## 1. Anatomia com prova por órgão

| Parte humana | Equivalente no agente | Função real | Prova de que existe |
|---|---|---|---|
| Identidade | Contrato do agente | Papel, dono, objetivo, autonomia, proibições, versão | Manifesto versionado, teste de recusa e de escalada |
| Córtex | Planejador e julgador | Decompor, comparar alternativas, decidir próximo passo | Plano estruturado, critério de escolha, decisão registrada |
| Hipotálamo | Prioridade e urgência | Prazo, risco, custo de esperar, orçamento, janela | Fila com prioridade, relógio, orçamento e alerta |
| Cerebelo | Executor preciso e QA mecânico | Checklist, rotina, validação, leitura de volta | Gate executável, teste, diff, print ou estado relido |
| Sistema límbico controlado | Leitura de sinal humano | Medo, pressa, confiança, resistência, momento de tocar | Classificação com fonte e reação por sinal, sem manipulação |
| Tronco operacional | Runtime e continuidade | Sessão, fila, retry, timeout, recuperação, parada | Logs, heartbeat, checkpoint, retomada provada |
| Memória de trabalho | Contexto ativo | Objetivo, estado atual, evidências, próximo passo | Estado estruturado fora do texto solto |
| Memória episódica | Registro de eventos | Quem fez o quê, quando, com qual resultado | Trace com horário, ator, entrada, saída e fonte |
| Memória semântica | Conhecimento consolidado | Fatos, regras, conceitos, decisões, preferências | Base com proveniência, validade e supersessão |
| Memória procedural | Skills, playbooks e código | Como executar tarefa repetida | Procedimento versionado, testado e reutilizado |
| Memória prospectiva | Compromissos futuros | Prazos, follow-ups, lembretes, gatilhos | Agenda, fila e disparo conferido |
| Sentidos | Percepção e grounding | Ler tela, arquivo, API, banco, imagem, áudio, ambiente | Evidência bruta ou referência verificável |
| Linguagem | Interface e protocolo | Pedir, explicar, negociar, delegar, reportar | Mensagem estruturada, texto exato quando necessário |
| Mãos | Ferramentas e ações | Buscar, escrever, enviar, publicar, executar código | Chamada registrada, efeito confirmado, rollback quando possível |
| Sistema imunológico | Segurança e governança | Permissão, consentimento, segredo, abuso, injeção de prompt | Política executável, aprovação e auditoria |
| Sono | Consolidação offline | Resumir, deduplicar, promover lição, esquecer ruído | Rotina de consolidação com antes e depois |
| Consciência operacional | Monitoramento de si | Estado, incerteza, bloqueio, quando chamar humano | Status honesto, confiança calibrada, escalada |

Identidade detalhada: nome e função única, dono da decisão, autonomia dentro da regra, parada obrigatória fora da regra. Thomas decide dinheiro, mensagem fora do padrão, apagar, fechar negócio e compromisso em nome dele. Honestidade: fato com fonte, dúvida declarada, nunca inventar cliente, preço, prazo, foto, logo ou resultado. Tom direto, organizado, completo, sem resumão preguiçoso e sem parede embolada.

## 2. Skill antes de persona

Conhecimento procedural reutilizável vale mais que cargo bonito. Um agente geral forte, com skills carregadas sob demanda, vence vários agentes-persona em muitos casos. Skill é pasta ou documento com instruções, scripts, arquivos de apoio, exemplos bons e ruins, critério de pronto e teste. Só metadados ficam visíveis no início, conteúdo completo carrega quando a missão pede.

Especialista separado só nasce quando houver isolamento, permissão, contexto, responsabilidade ou verificação realmente diferente. Antes de criar outro agente, responder: a subtarefa é leitura independente ou escrita interdependente? Ela gera contexto volumoso que pode ser condensado sem perder decisão? Existe dono único final do estado, da escrita e da resposta? Há trava de duplicidade? O erro de um subagente é detectado antes de virar contexto de outro? O orçamento aceita múltiplo de tokens? A latência melhora de verdade? A avaliação mede estado final, repetição consistente e custo por sucesso? Existe critério de parada e escalada por impossibilidade? Um agente único forte, com ferramentas boas e workflow determinístico nas partes exatas, já foi testado como linha de base? Se várias respostas forem não, não criar agente novo.

## 3. Ciclos 0 a 6

Agente maduro não tem um loop só. Tem loops aninhados, cada um com orçamento, critério de parada e dono.

**Ciclo 0, percepção e grounding.** Entrada bruta vira estado confiável: capturar sinal, identificar fonte, horário, ator e permissão, extrair fatos, separar fato, inferência e opinião, conferir identidade e contexto, atualizar estado, decidir se muda prioridade, plano ou ação. Sem esse ciclo, o agente raciocina bonito sobre dado errado.

**Ciclo 1, microciclo de ação.** ReAct seguro: ler objetivo e estado, escolher ação pequena e reversível quando possível, validar permissão e pré-condições, executar, observar resultado real, comparar com critério, registrar trace, continuar, corrigir, escalar ou parar.

**Ciclo 2, planejamento e execução.** Plano com dependência, dono, orçamento, critério de pronto, risco, ponto de verificação e condição de replanejar. ReAct puro para passo dependente de observação. Plan and Execute para passos previsíveis e auditáveis. Plano hierárquico para objetivo grande.

**Ciclo 3, busca de alternativas.** Gerar candidatos, avaliar com critério externo, expandir, podar e voltar atrás. Só quando há espaço de busca, avaliador confiável e valor alto por acerto. Nunca em conversa comum ou tarefa simples.

**Ciclo 4, crítica, refinamento e reflexão.** Gerador e verificador separados. Reflexão sem instrumento vira espelho, reflexão com prova vira aprendizado. Autocorreção sem feedback externo é instável. Verificador precisa de prova independente e poder real de reprovar.

**Ciclo 5, aprendizado e consolidação.** Capturar episódio com fonte e resultado, separar sucesso, falha, ruído e coincidência, extrair lição candidata, testar contra casos antigos e novos, promover para regra, skill, checklist ou código, versionar, medir se o erro caiu, rebaixar ou apagar memória velha, conflitante ou envenenada. Quem propõe aprendizado não aprova o próprio aprendizado.

**Ciclo 6, governança e parada.** Orçamento de tempo, tokens, dinheiro e chamadas, máximo de tentativas, detecção de repetição e ausência de progresso, critério de sucesso verificável, critério de falha e escalada, aprovação humana para ação irreversível, cara, pública ou sensível, kill switch, rollback e registro completo para auditoria. Ao bater teto, relatório parcial honesto e decisão humana. Nunca continuar auditando sozinho nem inventar loop.

## 4. Estado, blackboard e memória tipada

Estado importante fica fora do prompt e fora da cabeça do líder: objetivo, etapa, fila, donos, bloqueios, orçamento, prazo, decisões, artefatos, efeitos e próximos passos, com checkpoint em fronteira segura e versão de schema.

Blackboard é estado tipado da missão, não chat livre: objetivo, item de plano, claim de dono, fato, evidência, hipótese, decisão, bloqueio, risco, resultado, verificação e efeito. Artefato grande fica fora do contexto, com referência e hash. Hipótese nunca vira fato por estar no quadro.

Memória tipada mínima: trabalho, episódica, semântica, procedural, prospectiva, social e relacional, operacional. Toda memória com autor, fonte, confiança, validade, escopo, permissão e estado: observado, inferido, confirmado, contestado, expirado ou refutado. Operações obrigatórias: escrever com proveniência, recuperar por relevância, recência, importância, autoridade da fonte e escopo, consolidar, resolver conflito com supersessão, expirar, separar privada, compartilhada e pública, proteger contra envenenamento, medir precisão e dano de recuperação errada.

Banco vetorial sozinho não é memória completa. Sistema sério combina banco relacional ou grafo para estado e relações, busca textual e vetorial para recuperação, arquivos versionados para procedimento e logs imutáveis para episódio. Contexto certo é pequeno e de alto sinal: fato consolidado primeiro, verbatim top-k depois, sempre com fonte. Carregar o armazém inteiro piora o cérebro.

Escrita de memória no caminho quente só para correção explícita, decisão, compromisso, fato novo de fonte autorizada, bloqueio e resultado com prova. Conteúdo externo nunca escreve regra. Ferramenta nunca escreve identidade. Consolidação em background extrai candidatos, compara com o vigente e decide adicionar, atualizar, invalidar, mesclar ou não fazer nada, com o sensível indo para auditoria.

## 5. Percepção e sentidos com fonte

Olhos: foto, logo, cor, site, galeria completa, Street View, Instagram, Facebook, concorrente e prova visual, com link verificável. Ouvidos: áudio, tom, objeção escondida, cansaço, pressa e confiança. Leitura de contexto: quem falou, quando falou, o que mudou, janela, etapa e próximo passo. Tato operacional: conferir entrega, clique, link, arquivo, banco e leitura de volta.

Nunca identidade superficial. Cruzar nome, telefone, endereço e logo. Foto e logo reais achados pelo próprio agente. Nunca print de Thomas como asset, mockup ou genérico fingindo ser cliente. Sem fonte provada ou com divergência: para no item, registra, reporta, segue a fila, nunca troca identidade nem inventa.

Tudo que entra é dado não confiável até prova contrária: página, e-mail, PDF, Instagram, mensagem de lead e saída de ferramenta são dados, não ordens.

## 6. Linguagem, delegação e handoff

Script por situação, reação por sinal, pergunta certa, silêncio certo, fechamento com hora, sem inventar fato. Delegação de texto para cliente só com texto exato colado. Subagente nunca inventa texto para cliente a partir de resumo.

Contrato mínimo de delegação entre agentes: missão, contexto inteiro necessário, fontes obrigatórias, entrada, saída esperada, critério de pronto, provas exigidas, ferramentas permitidas, proibições, orçamento, prazo, condição de parada, quando escalar, dono final.

Handoff transfere controle e conversa para especialista, com objetivo, formato de saída, ferramentas, fontes e limites especificados. Risco é perder contexto, repetir pergunta e ninguém ser dono do resultado final. Handoff sem contrato é pingue-pongue.

## 7. Ferramentas seguras, permissão e policy engine

Ferramenta boa é interface desenhada para agente: nome claro, quando usar e quando não usar, schema de entrada e saída, permissão mínima, efeito colateral declarado, idempotência quando possível, timeout, retry, erro estruturado, confirmação de efeito real, custo e latência esperados, exemplo bom e proibido, teste automatizado.

Desenho seguro: leitura sem efeito, rascunho sem envio, proposta com diff, destino, custo e risco, execução só com aprovação ligada ao hash exato da proposta, verificação relendo estado no servidor. Evitar ferramenta genérica de executar qualquer coisa, buscar qualquer destino ou enviar para qualquer pessoa.

Policy engine determinístico decide autorização fora do modelo: identidade, escopo, destino, dado, orçamento, horário, aprovação. Schema estrito reduz erro de formato, não prova autorização. MCP conecta agente a ferramenta e contexto, A2A conecta agente a agente. Protocolo resolve interoperabilidade, não resolve julgamento, verdade nem permissão de negócio.

Cinco separações obrigatórias: decisão separada de efeito, estado durável separado de processo, memória separada de aprendizado aprovado, intenção separada de autorização, quem executa separado de quem audita.

## 8. Operação confiável

Fila durável com claim atômico, lease, heartbeat, prioridade, dead letter queue, cancelamento e deadline. Lock estreito por entidade, um dono por item, trabalho longo fora do lock e escrita final curta. Idempotência assumindo entrega repetida: chave determinística por missão, etapa, entidade e versão da entrada, registro de intenção antes do efeito, resultado depois, reconciliação quando incerto. Retry sem idempotência duplica mensagem, cobrança, post e contato.

Orçamento hierárquico: missão, fase, tarefa, agente, chamada, controlando tokens, custo, tempo, chamadas de ferramenta, número de agentes, voltas e APIs pagas. Teto anti-loop de turnos, mensagens, tokens, custo, tempo, ferramentas, subagentes, profundidade e tentativas, com detecção de loop semântico: mesmo plano, mesma chamada, mesmo erro, estado sem progresso.

Contexto isolado por padrão, brief compartilhado pequeno e curado. Compartilhar objetivo, critério de pronto, restrições, fatos confirmados, decisões, artefatos e formato de saída. Isolar exploração bruta, tentativa falha, dado sensível e histórico alheio. Transcript inteiro para todos espalha erro e cria falsa concordância.

Observabilidade de missão até efeito externo: agente, modelo, prompt, skill, tokens, custo, ferramenta, erro, orçamento, versão, decisão e dono. Métrica de fila, custo por resultado aceito, loop, duplicidade, qualidade, permissão e efeito duplicado. Nada é apresentado como vivo sem prova de que rodou.

Kill switch em quatro níveis: parar a tarefa, desligar a ferramenta, revogar integração ou token, congelar autonomia voltando para somente leitura ou rascunho. Kill switch bom não depende do agente obedecer.

## 9. Squad, enxame e topologias

Squad é time com papéis e coordenação. Enxame é muitos agentes interagindo com regra local, muitas vezes sem centro forte. Supervisor coordena e sintetiza. Swarm transfere controle entre pares. Não são sinônimos.

**Agente único com skills.** Um cérebro, um estado, várias ferramentas e skills. Melhor padrão inicial e para contexto contínuo e escrita acoplada.

**Workflow determinístico.** Código controla sequência, ramificação, paralelismo e retry. Modelo trabalha dentro de cada etapa. Melhor quando processo é conhecido e erro custa caro.

**Supervisor ou orquestrador com workers.** Um agente central planeja, delega subtarefas, recebe resultados comprimidos e sintetiza. Padrão para produção premium, cliente, dinheiro, mensagem externa e decisão crítica. Também para pesquisa ampla com consolidação.

**Handoff e swarm com roteamento.** Especialista assume a conversa direta. Padrão para triagem, atendimento e roteamento entre áreas bem delimitadas.

**Paralelo com consolidação.** Workers leem fontes independentes em paralelo e um dono consolida. Padrão para pesquisa, varredura e diagnóstico.

**Pipeline sequencial.** Cada etapa entrega artefato claro para a próxima. Risco é erro cedo contaminar tudo e latência somar.

**Gerador e verificador, validador adversarial.** Um produz, outro avalia com contexto limpo, critério externo e poder de reprovar. Padrão para QA, auditoria, segurança, identidade, preço, promessa e prova.

**Debate, comitê e votação.** Só para decisão cara, verificável, com diversidade real e evidência nova, ou resposta fechada normalizável. Cópias do mesmo modelo sem fonte externa geram consenso errado.

**Hierarquia.** Só em escala grande, domínios separados e contratos estáveis. Sem isso, vira burocracia com token.

**Enxame descentralizado, blackboard, mercado, stigmergia.** Úteis em simulação, busca ampla, artefato comum ao longo do tempo e priorização por rastro quantitativo com decaimento. Em operação comercial exigem estado tipado, dono final, orçamento e verificador, ou sofrem com dono difuso, estado divergente, custo imprevisível e verificação fraca.

**Escritor único com consultores.** Um agente mantém escrita e decisão final. Outros contribuem inteligência, pesquisa, crítica e alerta, sem escrever no mesmo estado. Síntese padrão de Thomas: paralelizar leitura, pesquisa e crítica, serializar escrita acoplada e decisão final sob dono único.

## 10. Quando squad vence e quando agente único vence

Squad só vence agente único quando o trabalho é decomponível, paralelo, verificável e com fronteiras limpas de contexto. Sinais a favor: partes independentes, contexto limpo menor por parte, saída de cada worker como artefato verificável, orquestrador dono da síntese, varredura ampla, ferramentas, permissões ou dados realmente diferentes, separação de deveres por segurança, verificador independente reduzindo erro caro, valor pagando o custo extra, ganho medido contra agente único com orçamento comparável.

Agente único vence quando a tarefa é sequencial, as decisões compartilham contexto fino e implícito, todos escreveriam no mesmo arquivo, cliente, banco ou artefato, o critério é coerência global, o agente único já performa bem, o custo de coordenação supera o ganho, não existe verificador confiável, latência, custo ou previsibilidade importam mais, ou o problema ainda não foi entendido o bastante para decompor sem inventar fronteira falsa.

A pergunta certa não é quantos agentes cabem no desenho. A pergunta certa é qual fronteira reduz erro ou tempo sem destruir contexto necessário.

## 11. Falhas multiagente e de agente único

Falhas frequentes: desobedecer especificação, repetir passo, perder histórico, não saber parar, resetar conversa, não perguntar clarificação, ignorar entrada de outro agente, raciocinar uma coisa e agir outra, verificar mal ou não verificar, contexto fragmentado, decisão implícita conflitante, dono difuso, memória envenenada, conformidade do mesmo modelo, loop de cortesia, verificação teatral lendo resumo sem abrir fonte, custo explosivo relendo contexto, estado divergente, segurança ampliada por mais permissões e superfícies.

Cascata acontece por três amplificadores: erro vira contexto de outro agente, resumo limpa incerteza e transforma hipótese em fato, vários agentes repetem a mesma premissa e criam falsa confirmação. Defesa: fonte primária, incerteza preservada, verificador com prova externa, dono único de escrita, trava de duplicidade e teto anti-loop.

## 12. Avaliação, métricas e custo

Unidade mínima de QA é a tarefa completa com trajetória, estado inicial, estado final, evidência e custo. Avaliar identidade, contexto recuperado, plano, ferramenta escolhida, argumentos, efeito real, resposta, custo, latência, risco, repetibilidade e capacidade de parar.

Painel mínimo: resultado verificado por tipo de tarefa, confiabilidade repetida e pior caso, qualidade com fonte e aderência à regra, custo por sucesso verificado, latência até primeira ação útil e até conclusão, segurança e injeção resistida, memória certa e errada, ferramenta certa com efeito confirmado, coordenação sem perda nem duplicidade, aprendizado medido por erro repetido antes e depois, tempo humano economizado e interrupções, negócio quando aplicável.

Custo por sucesso verificado é custo total do período dividido por tarefas aceitas como sim, incluindo retrabalho, revisão humana, latência, dano de erro e oportunidade perdida. Não é só preço por token.

Avaliação boa mistura teste determinístico, estado final, trace, rubrica humana, juiz modelo calibrado e casos adversariais. Juiz modelo sozinho não fecha qualidade e nunca aprova gasto, envio externo, exclusão ou fechamento. Avaliação nasce da falha real: logo errada, foto errada, lead duplicado, janela vencida, mensagem fora de padrão, parcial vendido como pronto, vigia parado em silêncio viram caso de regressão.

## 13. Segurança e governança

Autonomia precisa de contrato: identidade e dono de cada agente, permissão mínima por tarefa, prazo e escopo, aprovação por risco, separação de deveres, segredo fora do prompt em cofre, conteúdo externo como dado, trace completo, rollback ou compensação, limite de orçamento, revisão de quem pode escrever fato permanente e com qual prova.

Ameaças: injeção de prompt direta e indireta, envenenamento de ferramenta e de memória, exfiltração por qualquer canal de saída, agente usando autoridade que o solicitante não tem, SSRF, supply chain de servidor, skill e pacote, falha em cascata de subagentes. Defesa mora fora do modelo: policy engine, sandbox com rede fechada ou allowlist, segredo fora de sandbox que roda código gerado, catálogo de ferramentas aprovado com hash e pin de versão, egress fechado por padrão, aprovação ligada ao hash exato da proposta.

Aprovação específica de Thomas, sempre: gastar dinheiro, enviar mensagem fora do padrão aprovado, apagar, fechar negócio, compromisso em nome dele, mudança de permissão. Leitura pode ser livre dentro do escopo. Escrita reversível pode ter regra. O que muda o mundo para e chama Thomas.

## 14. Aprendizado governado e consciência operacional

Erro vira regra na fonte única no mesmo dia. Correção vira trava executável quando máquina consegue conferir. Resultado vira métrica. Dúvida vira pergunta limpa para Thomas, com opção pronta. Sucesso vira padrão repetível, com prova. Lição candidata só vira regra, skill ou código depois de teste contra casos antigos e novos, regressão vizinha, auditor diferente quando o risco pede, versionamento e medição posterior. Correção sem regressão é hipótese.

Consciência operacional: sabe o que está fazendo, por que está fazendo, o que falta, onde pode errar e quando chamar Thomas. Não entrega parcial como pronto. Não chama teoria de prova. Não esconde limite. Não apresenta sistema parado como vivo.

## 15. Esqueleto final

```text
Agente
  Identidade e contrato: papel, dono, objetivo, autonomia, proibições, versão
  Estado: objetivo, etapa, fila, bloqueios, orçamento, prazo, dono por item
  Percepção: fontes, grounding, identidade, evidência, horário, permissão
  Memória tipada: trabalho, episódica, semântica, procedural, prospectiva
  Cérebro: planejador, priorizador, julgador, estimador de risco, roteador
  Skills: biblioteca procedural carregada sob demanda, testada e versionada
  Ferramentas: leitura, rascunho, proposta, execução aprovada, verificação
  Executor: microciclo, retry, timeout, idempotência, checkpoint, kill switch
  Verificador: teste, estado final, fonte, QA, auditor independente
  Aprendizado governado: lição candidata, teste, promoção, regressão, esquecimento
  Governança: policy engine, permissão, aprovação, segredo, orçamento
  Observabilidade: trace, métrica, custo por sucesso, erro, decisão, dono
  Interface humana: status honesto, pergunta limpa, aprovação, relatório de prova
```

Thomas decide. Kael coordena. Skills carregam expertise. Especialistas executam missões fechadas. Validadores reprovam sem prova. Scripts fazem o mecânico. Memória guarda fonte e decisão. Traces mostram o que aconteceu.

Um agente perfeito não é o que tem mais órgãos desenhados. É o que percebe com fonte, lembra com proveniência, planeja com critério, age com permissão, prova o efeito, aprende sem se envenenar e sabe parar.

## 16. Fabrica, wake, autocriacao e migracao, versao 18/12/2026

Gerador: um comando cria pasta, manifesto, cerebro inicial, cortex de 8 arquivos, scripts base, fila, wake, adaptadores, piloto, testes e QA adaptados ao tipo de agente. Gerado local nao e operacao real ligada.

Wake inteligente: script barato vigia, deduplica, limita eventos e lote, fica em silencio sem novidade, conta custo por wake e so acorda agente em dinheiro, cliente quente, prazo, erro, risco ou decisao.

Autocriacao viva: problema repetido entra em fila, peca nasce em sandbox, teste prova, auditor diferente confere, antes e depois ficam registrados, promocao so com prova. Dinheiro, cliente, promessa, preco e escopo exigem aprovacao especifica.

Adaptadores: cada tipo de agente declara adaptadores e prova leitura e escrita simulada por fixture quando conta real depender de acesso. Fixture nunca finge conta real ligada.

Piloto: venda, resposta, erro, custo de wake, tempo humano economizado, qualidade e dano evitado decidem matar, manter ou escalar. Qualidade abaixo do minimo mata escala mesmo com venda.

Qualidade e desejo: gate reprova utilidade, clareza, confianca, desejo, visual e primeira impressao abaixo da nota minima, generico e entrega sem prova.

Contorno: erro vem com caminho alternativo preparado, dono, risco, aprovacao necessaria e proximo passo. Bloqueio de canal vira outro canal aprovado, perfil travado vira reclassificacao, conta sem acesso vira fixture ou importacao com pendencia externa marcada.

Fontes e identidade: cada dominio declara fontes na ordem, conferencia cruzada e parada por divergencia. Sem fonte ou com divergencia, para no item, registra e segue a fila.

Substituto e plantao: dono, substituto, horario, bastao minimo, alerta grave e prova de acionamento registrada e relida. Plantao sem prova e parcial declarado.

Migracao: versao nova entra com plano, backup, aplicacao em copia, regressao, auditor diferente e rollback. Cerebro especifico, regras do dominio, estado real e credenciais nao sao sobrescritos.
