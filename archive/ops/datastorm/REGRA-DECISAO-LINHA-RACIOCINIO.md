# Regra: decisão de linha de raciocínio e QA gate DataStorm

Criado em 14/12/2026 por ordem de Thomas: "tudo que vc entender que REALMENTE é uma decisão de linha de raciocínio, você atualizar" e "faz o q tem q fazer".

## 1. O que é decisão de linha de raciocínio

É uma decisão que muda como os próximos casos parecidos devem ser tratados. Ela vale para a classe inteira de situações, não só para o lead da vez. Exemplos: PDF da fila A nunca vai sem site junto, site bom não se refaz, texto delegado vai com texto exato colado.

Fato pontual é o contrário: vale só para aquele caso e não muda o próximo. Exemplos: o cliente X respondeu às 10h, o lead Y pediu para chamar depois, a nota do negócio Z é 4,9. Fato pontual vai para o histórico do lead no registro, não vira regra.

Teste rápido para separar: se amanhã aparecer outro lead parecido, essa decisão muda o que eu faço? Se sim, é linha de raciocínio e atualiza na mesma hora. Se não, é fato pontual e fica no histórico.

## 2. Gatilhos

Atualizar na mesma hora quando acontecer qualquer um destes:

1. Thomas corrige, aprova ou rejeita um jeito de fazer, não só um caso.
2. Um erro real mostra que o processo permitia o erro. Erros que criaram esta regra: Syndex com texto fora do padrão e travessão por delegação sem texto exato, Flipwash e Arcv com PDF sem site, My Closett com site refeito tendo site bom, logo colada ou genérica, print do Thomas ou mockup dentro do site.
3. Kael percebe um padrão que se repete e propõe a linha. Se Thomas aprovar, vira regra. Sem aprovação, fica marcada como proposta, nunca como regra vigente.

## 3. Onde atualiza, na mesma hora, antes do próximo lead

1. Memória longa: o agente pai registra em `~/MEMORY.md`. Subagente não edita memória, deixa o texto pronto no relatório.
2. Instruções do vigia: `~/workspace/goals/datastorm-lead-pipeline-and-seo-pdfs/crons/minutely/redigido@example.com`, sem mudar o schedule.
3. Registro de regras: campo `regras` de `~/workspace/datastorm-pipeline/registro-pipeline.json`, com backup antes e JSON validado depois, sem alterar leads.
4. Código do QA gate: `~/workspace/datastorm-pipeline/qa_gate.py`, sempre que a regra for verificável por máquina. Correção vira código, não anotação.
5. Boilerplate ou documento da operação que repetir a regra antiga, para não sobrar duas versões vivas.

## 4. Quem audita e qual é a prova

Auditor é diferente de quem construiu ou escreveu. O auditor abre as fontes de verdade, não confia no resumo de quem fez.

Prova de atualização, obrigatória antes de dizer que ligou:

1. Ler de volta o trecho alterado em cada arquivo.
2. Rodar o QA gate nos casos bom e ruim e mostrar a saída.
3. Validar o JSON do registro e confirmar que os leads não mudaram.
4. Se o QA gate reprovar, não envia. Sem exceção por pressa.

## 5. Decisões já vigentes em 14/12/2026

1. Fila A: PDF e site prêmio vão juntos, na mesma sequência. PDF sozinho é erro de processo. Exceções já ordenadas continuam: dma e Mudabox nada pelo DataStorm, lead que Thomas ligou recebe material só via Thomas no pessoal.
2. Site bom não se refaz. Cliente com site bom recebe análise dos outros serviços, por exemplo SEO, Google, social media e Google Ads, com checkup e score do site atual. Refazer site bom é o erro do My Closett.
3. Identidade com certeza: foto e logo reais do cliente, achados pelo próprio Kael nas fontes do cliente, com link de fonte verificável. Nunca print mandado pelo Thomas como atalho, nunca mockup, nunca imagem genérica, nunca print de front dentro do site.
4. Logo sem efeito colado: fundo da abertura e do header igual à borda da logo. Se a logo é transparente sem caixa, o fundo segue a identidade e não cria caixa colada.
5. Delegação com texto exato: quem delega cola o texto exato aprovado na tarefa. Subagente não inventa texto para cliente a partir de resumo. É a correção do erro Syndex.
6. Travessão proibido em texto para cliente e em documento. Dois hífens seguidos também proibidos em texto. Flags de comando, como as do qa_gate, são sintaxe técnica e não texto.
7. Um por um: pegar um lead, conferir, terminar, enviar quando aprovado, conferir o resultado, só então o próximo. Nada em lote.
8. Dúvida não trava a fila: item travado é anotado e pulado, o resto da fila continua andando.
9. Follow-up: 1 hora depois do fim da sequência completa PDF mais site, uma única vez, nunca depois das 20h30, respeitando o respiro pelo sinal do cliente. Janela de 24h conta da última mensagem do cliente, não da nossa. Fora da janela, vai para lista de ligação do Thomas, não texto livre.
10. CRM do menino: só lead sem interesse. Automática tem preferência na ordem. Quem recebeu proposta e ficou em silêncio não entra no CRM do menino, volta para o CRM do Thomas. Prioridade por site: sem site primeiro, depois site ruim, depois site bom com análise de outros serviços e checkup com score.
11. QA gate obrigatório antes de qualquer envio, texto e site. Reprovou, não envia.
12. Auditor diferente de quem construiu, abrindo as fontes.
13. Decisão nova de linha de raciocínio atualiza esta regra, o vigia, o registro e o qa_gate antes do próximo lead. Não depois, não no fim do dia.

14. NUNCA MAIS SITE SEM FOTOS: site de cliente só nasce sem foto real se houver zero fotos do cliente na internet depois de abrir e provar cada fonte, galeria completa do Google Meu Negócio, Street View, Instagram, Facebook e site atual. Cada fonte aberta entra no manifesto com link e resultado, foto achada ou zero foto. Se qualquer fonte tiver foto real confirmada, usar foto real. Sem prova de todas as fontes, QA reprova. Erro que criou a regra: ARCV em 14/12/2026, galeria do Google e Instagram @arcv984 tinham fotos e o site nasceu sem foto.

15. FONTE ÚNICA DE VERDADE do disparo: campo `regras` do registro, este arquivo, `qa_gate.py` e instruções do vigia carregam a mesma regra vigente. Regra só na conversa não é trava. Decisão nova atualiza os quatro na mesma hora, antes do próximo lead, com prova lendo de volta e rodando `qa_gate.py decisao`.
16. Site bom sem remake, com trava de máquina: manifesto declara `site_atual.classe` sem_site, ruim ou bom, `site_atual.url` e score quando houver site, e `entrega.tipo` site_novo ou analise_outros_servicos. Site atual bom mais entrega site_novo reprova no qa_gate. Site bom recebe análise de SEO, Google, GEO, pixel, social e tráfego com checkup e score. Erros Syndex e My Closett em 14/12/2026.
17. Entrega fila A com trava de máquina: manifesto declara `entrega.pdf_junto_site` e `entrega.sequencia_unica` verdadeiros. PDF sozinho reprova, salvo exceção permanente.
18. Exceções permanentes: dma eletrônica e Mudabox nada pelo DataStorm, Thomas no pessoal, nenhum PDF para Mudabox. Borracharia Oliveira fora, sem poder investir agora. O Alê Resolve com Thomas, nada pelo ciclo. Josimar Oliveira nunca repetir follow-up. Paulo e Hostel Vintage respeitar a semana dele, sem pressão. Lead que Thomas ligou, material só via Thomas no pessoal.

## 6. Como o qa_gate verifica

```bash
python3 ~/workspace/datastorm-pipeline/qa_gate.py texto --fila B --empresa "X" --nota 5 --nicho "oficina" --arquivo msg.txt
python3 ~/workspace/datastorm-pipeline/qa_gate.py site --manifesto cliente.json
python3 ~/workspace/datastorm-pipeline/qa_gate.py crm --arquivo ~/workspace/crm-ligacoes-menino/leads.json --esperado 9
python3 ~/workspace/datastorm-pipeline/qa_gate.py decisao
```

O subcomando `crm` valida o leads.json do CRM do menino: quantidade exata esperada configurável, nenhum grupo de proposta ou proposta em silêncio, só grupos sem interesse, automática antes dos demais dentro da mesma prioridade, classes de prioridade em ordem sem site, site ruim, site bom, telefone único e completo, site bom com checkup e score, sem site sempre prioridade 1.

O subcomando `decisao` confere que esta regra, o vigia e o registro carregam as decisões vigentes. Se um dos três ficar para trás, reprova.

## 7. Estrutura CRM operação 2 mil disparos, aprovada por Thomas em 15/12/2026

1. Censo recentes cada ciclo antes fila antiga: abrir lista, bater olho primeiras conversas, abrir cada conversa nova uma a uma, classificar nova, quente, fila A, fila B, janela fechando ou recusou. Só depois fila antiga. Erro que criou a regra: Acquaheat e Márcia Oliveira em 15/12/2026, recentes não abertas primeiro.
2. Agentes paralelos: triagem conversa, identidade fotos logo, PDF, site, QA, auditor e follow-up rodam em paralelo. Um lead por agente em cada papel, vários leads simultâneos, trava duplicidade no registro. Mesmo lead e mesmo papel com dois agentes reprova no qa_gate ciclo.
3. Kael coordena a fila. Thomas recebe só quente, preço, objeção e aprovação fora padrão. Resto anda sem travar Thomas.
4. Texto padrão aprovado anda automático dentro do ciclo. Fora padrão, mostrar ação e texto exato e só enviar depois do ok de Thomas. Delegação sempre com texto exato colado.
5. Fila A: PDF e site prêmio juntos na mesma sequência, nunca PDF sozinho. Site bom recebe análise dos outros serviços com checkup e score, sem remake.
6. Janela 24h com relógio por lead, contada da última mensagem do cliente. Follow-up pelo sinal do cliente, nunca depois das 20h30, depois disso fica para amanhã. Janela expirada vai para lista de ligação, não texto livre.
7. QA gate antes de qualquer envio e antes de fechar ciclo: texto, site, crm, decisao e ciclo. Reprovou, não envia e não fecha ciclo.
8. Registro vivo: cada ação com horário, mensagem exata de cliente e operador separadas, etapa, próximo passo e dono. Sem registro, não aconteceu.
9. Métrica funil por ciclo e por mil disparos: disparos, respostas, aceites, PDF mais site entregues, preço perguntado, call marcada, fechamentos e receita por mil disparos.
10. Erro vira regra no mesmo dia: decisão nova atualiza este arquivo, vigia, registro e qa_gate antes do próximo lead, com prova.
11. Radar só de manhã organizado. Urgente quente quebra silêncio na hora. Resto sem sinal novo, silêncio.
12. Anti-loop vale na operação: teto de voltas e tempo, grave primeiro, detalhe menor vira pendência com dono, auditor diferente de quem fez.

Verificação de máquina do ciclo:

```bash
python3 ~/workspace/datastorm-pipeline/qa_gate.py ciclo --arquivo ciclo.json
```

O manifesto do ciclo declara censo recentes feito antes da fila antiga com cada conversa nova aberta e classificada, atribuições paralelas com trava por lead e papel sem duplicidade, janela de cada follow-up dentro de 24h e até 20h30 ou destino ligação, registro vivo e métricas do funil. Exemplo bom e exemplos ruins em `exemplos-qa-ciclo/`.

## 8. Processo perfeito agente exatamente Kael, ordem de Thomas em 15/12/2026

Erro que criou a regra: Silvano Lava Rápido Campo Belo. Thomas mandou print do Google Meu Negócio com logo azul da fachada e fotos, agente foi ao Instagram, trocou a identidade por logo preto e amarelo, site caiu de nível 100 para 1. Thomas: processo perfeito para um agente, ao fazer, ser exatamente o que Kael faria, contexto inteiro, se possível um córtex para cada agente.

1. Córtex próprio cada agente: toda missão de especialista nasce com pasta de córtex criada por `~/workspace/cortex-agente/cortex.py init`, com missão, conversa inteira, fontes na ordem, regras, decisões, erros, QA e memória do lead. Agente lê o córtex inteiro antes de agir e atualiza depois de cada ação. Sem córtex conferido, agente não começa. Documento completo: `~/workspace/cortex-agente/PROCESSO-PERFEITO.md`.
2. Ficha obrigatória do lead antes de produzir qualquer coisa: nome, empresa, nicho, região, telefone e endereço com fonte, conversa inteira lida, sinal exato, janela de 24 horas, classe do site, identidade provada, exceções conferidas, próximo passo e dono. Sem ficha aprovada no gate, nenhum PDF, site ou material nasce.
3. Google primeiro identidade: Google Meu Negócio e galeria completa primeiro, depois Street View, site atual, Instagram oficial e Facebook oficial. Instagram e Facebook confirmam, nunca substituem a identidade do Google. Logo de Instagram diferente da fachada do Google é divergência registrada com decisão do Kael, nunca troca silenciosa.
4. Print evidência nunca asset: print do Thomas prova identidade, logo, cor, conversa e erro. Nunca entra em site, PDF ou material como imagem. Agente acha foto e logo reais na fonte, com link.
5. Imagem primeiro, especificação, produção: imagem completa do front antes do código, especificação tela por tela extraída da imagem, front seguindo a especificação sem inventar elemento.
6. QA gate, auditor diferente, matriz parcial reprova: gate de máquina aprovado, auditor diferente de quem construiu abrindo fontes primárias e córtex, matriz sim, parcial e não com evidência, completo só com zero parcial e zero não salvo decisão externa com dono, Kael confere a prova antes de Thomas ver e antes de qualquer envio.
7. Sem fonte para e reporta nunca troca identidade: faltou fonte, divergiu identidade, conversa não abriu, agente para naquele item, registra no córtex, reporta ao Kael e segue o resto da fila. Item travado nunca vira invenção.

Verificação de máquina do processo, obrigatória antes de entregar ou enviar material de agente:

```bash
python3 ~/workspace/datastorm-pipeline/qa_gate.py processo --manifesto manifesto-processo.json
```

Exemplo bom e exemplo ruim Silvano em `~/workspace/cortex-agente/exemplos/`. O ruim reprova por logo de Instagram, Google não primeiro, print como asset, sem córtex, matriz parcial e auditor igual ao construtor.

## 9. Fala de cliente só transcrita exata, correção de 15/12/2026

Erro que criou a regra: conferência da LSS Express resumiu a conversa e inventou a fala "Me ligue" às 13:25. Thomas conferiu na tela, a fala não existe, e cobrou que em escala isso não pode acontecer. Fala inventada quebra a confiança e pode virar decisão comercial errada.

1. Fala de cliente só sai transcrita exata, com hora e quem mandou, copiada da conversa aberta.
2. Resumo de conversa nunca vira citação. Resumo pode orientar a fila, nunca é apresentado entre aspas como fala do cliente.
3. Se a conferência não transcreveu, Kael diz não conferido em vez de resumir. Não conferido é resposta válida, fala inventada não.
4. Brief de navegador pedindo conferência exige transcrição mensagem por mensagem, em ordem, com hora, quem mandou e texto exato. Relatório sem transcrição reprova para citar cliente.
5. QA de máquina em `scripts/qa_expandido.py`, checagem `citacao_cliente_transcricao`: manifesto declara `transcricao_conversa` salva e `citacoes_cliente`. Citação atribuída ao cliente precisa existir literal na transcrição, com hora obrigatória e batendo com a entrada da transcrição, que precisa declarar hora e quem mandou. Citação sem transcrição salva reprova. Caso bom aprova e o caso inventado "Me ligue" reprova, com teste automatizado.

## 10. Scripts ligados nos pontos do fluxo, missão motor 16/12/2026

Ordem de Thomas em 16/12/2026 às 01h51, item 2 da lista mestra. Os sete scripts de gaveta ganham chamador mecânico local em `scripts/orquestrador.py`. Script só mecânico, nada enviado por script, sem BM, API ou webhook, só CRM logado pelo agente e registro local. PDF, site, identidade, foto, logo, cor, copy e julgamento continuam com IA, agente e auditor. QA objetivo barra, auditor julga qualidade.

Mapa ponto do fluxo, script e comando, todos a partir de `~/workspace/datastorm-pipeline/scripts/`:

1. Abertura do ciclo, antes da fila antiga: `python3 orquestrador.py abertura` roda vigia_alerta, censo e relogio. Alerta de silêncio, fila viva, bloqueados, duplicidades e ações vencendo antes de abrir conversa antiga. O relógio segue também no hook de 5 minutos.
2. Mensagem nova transcrita exata do CRM: lote JSON no stdin ou arquivo, `python3 orquestrador.py mensagem --arquivo lote.json` roda classificacao. Classe óbvia decide a rota, automática, recusa clara, não é comigo, bloquear, confirmou responsável e aceitou proposta. Ambíguo, áudio, objeção e preço saem para_agente e quem decide é o agente, nunca o script.
3. Confirmou ser o responsável, fila B: ficha com nome, empresa, nota, avaliações e nicho, cada variável com fonte provada, mais telefone da conversa, `python3 orquestrador.py proposta-b --ficha ficha.json` roda proposta e depois qa_expandido no texto montado. Variável sem prova reprova, fora do padrão vai para ok de Thomas, QA reprovou não envia.
4. Aceitou a proposta, fila A, antes de produzir PDF ou site: `python3 orquestrador.py fila-a --empresa "Nome exato no registro"` roda identidade só para lead em etapa fila_a com telefone no registro. Coleta mecânica por fetch com fonte de cada dado. Google Meu Negócio, galeria, Street View, Instagram e Facebook continuam olho humano do agente, Google primeiro, divergência para e reporta, nunca troca identidade.
5. Antes de qualquer envio, material ou citação de cliente: `python3 orquestrador.py pre-envio --manifesto cliente.json` roda qa_expandido, junto do qa_gate.py do bloco obrigatório. Travessão, variável literal, wa.me errado, PDF sem site na fila A, site sem foto com fonte tendo foto, link quebrado, schema inválido, site bom com remake e citação sem transcrição reprovam. Reprovou, não envia e não cita.
6. Fechamento do ciclo, depois de atualizar o registro: `python3 orquestrador.py fechamento` roda metrica, censo e vigia_alerta. Funil com não informado honesto, duplicidade e bloqueado conferidos, e prova de que o ciclo se registrou. Silêncio em horário comercial vira alerta, destinatário e agrupamento são do item 3 da lista mestra.

Saída do orquestrador é resumo compacto em JSON com exit de cada script. Saída completa só com `--saida PASTA`, para auditoria, sem despejar o registro inteiro no contexto do agente. Exit 1 é reprovação ou alerta e para aquele item, sem travar o resto da fila. Exit 2 é entrada inválida e volta para o agente corrigir a ficha, o lote ou o manifesto.
## 11. Fluxo vigente hoje, Projeto Dois Pés na Porta 2027, ordem de Thomas em 16/12/2026

Hoje, 16/12/2026, vale somente este fluxo no teste. Não usar o fluxo anterior. Nichos: refrigeração e climatização e películas de controle solar e isolamento térmico. Documento completo: `~/workspace/your_files/projeto-dois-pes-na-porta-2027-fluxo.md` e `~/workspace/datastorm-pipeline/fluxo-dois-pes-na-porta-2027.md`.

1. Segunda mensagem depois de confirmar o responsável: Perfeito, vou direto ao ponto pra não tomar seu tempo. Projeto Dois Pés na Porta 2027, só mais dois clientes ainda este mês, valor promocional no primeiro mês, estrutura completa para chegar em janeiro já tracionando, aparecendo melhor no Google e nas respostas das IAs. Por causa do El Niño, janeiro será o mês de maior procura dentre todos os últimos anos, a maioria vai deixar para se posicionar em janeiro e quem já estiver posicionado vai surfar essa onda. Análise rápida da empresa, diagnóstico gratuito mesmo se não fechar, fecha com Posso te mandar aqui. Sem call na segunda mensagem neste teste.
2. Aceitou: PDF e site prêmio juntos quando a regra de site se aplicar. Site bom recebe diagnóstico completo sem remake. PDF fala a língua do projeto. Site do cliente não fala do projeto.
3. Preço: primeiro mês R$ 380. Depois assinatura de R$ 550, sem colocar o valor posterior na mensagem. Se perguntarem, Thomas responde na hora. Perguntou preço, chama para call.
4. Call: oferecer daqui a 10 minutos ou daqui a 30 minutos, contados do momento em que a mensagem for enviada para aquele lead. Horário marcado fica preenchido.
5. Follow-up depois de uma hora de silêncio após a prova, na fala de Thomas: graças a Deus foi muito melhor do que imaginava, outras vagas preenchidas, ficou só mais uma, convite para call. Só hoje, 16/12/2026, follow-up pode ir até 21h15 com justificativa de que queria ter mandado mais cedo.
6. Cota real de dois clientes. Se um fechar, fala muda para só mais um. Se dois fecharem, parar ou mudar a mensagem.
7. Métricas: confirmaram responsável, aceitaram receber, leram PDF e site, perguntaram preço, aceitaram call e fecharam.

