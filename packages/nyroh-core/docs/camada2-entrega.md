# Camada 2, entrega, itens 4 a 10

Codigo: `src/nyroh_core/entrega.py`, somente biblioteca padrao do Python,
importando `fonte_supervisor` sem circular, a fonte nao importa a entrega.
Teste: `tests/test_entrega.py`, unittest, 64 testes.
Regra geral: mecanismo decide, valida e rascunha. Nada aqui envia, gasta,
apaga ou fecha. Dado que falta vira pendencia nomeada, nunca dado fingido.
Dinheiro sempre em centavos inteiros, float de dinheiro reprova.
Fonte falsa nao manda, igual ao dinheiro: dict, mapa solto, texto,
objeto com atributos parecidos ou FonteUnica fabricada fora de
registro e barrada em toda leitura da entrega, onboarding, trafego,
suporte, prazos e fila. So entra a fonte oficial viva, a igual a
oficial com mesmo hash, ou a diferente publicada em FonteRegistry
na versao atual e com o mesmo hash da registrada, via parametro
fonte com o registro ou fonte mais registro_fonte, com
hash_esperado opcional. Validador reprova nomeando a fonte falsa,
leitura direta levanta erro nomeado. Registro com versao nova vale
na leitura seguinte. Tabela ou numero fixo e so retrato da oficial,
nunca vence a fonte resolvida.

## Item 4, onboarding comercial estruturado
- `OnboardingComercial` com empresa, responsavel, WhatsApp, email, nicho,
  servicos, regioes, oferta, ticket em centavos, logo, fotos reais,
  acessos, horario, endereco, documento e forma de pagamento.
- Bloqueantes reais de producao: empresa, responsavel, WhatsApp valido,
  nicho do catalogo, servicos, regioes, oferta, logo real, fotos reais,
  acessos de Instagram, Google e Meta, um item por acesso, oferta
  contratada amarrada a fonte e data de contratacao.
- Oferta amarrada a fonte: `oferta_centavos` tem que ser a oferta ou o
  downsell da fonte resolvida na chamada, em centavos inteiros. Valor
  fora da fonte, ausente ou float reprova nomeando os valores da
  fonte. Fonte falsa reprova como bloqueante, e a proxima acao manda
  corrigir a fonte antes de produzir.
- SLA de inicio amarrado a fonte: `prazo_inicio_onboarding` e
  `status_sla_inicio_onboarding` leem `sla_minutos.onboarding_inicio`
  da fonte viva, contado de `contratado_em`. Inicio depois do prazo,
  antes da contratacao ou nao iniciado com prazo vencido reprova.
  Nao iniciado dentro do prazo vira pendencia com o prazo nomeado.
- `validar_onboarding` so aprova com todos os bloqueantes presentes e
  validos e prontidao total igual ou acima de 75 por cento, a prontidao
  minima. So os bloqueantes somam 71,4 por cento e nao aprovam sozinhos.
- Valor presente mas invalido, espaco em branco ou lista vazia nao conta
  como cumprido e nao infla a prontidao. Telefone BR com DDD, email,
  nicho, documento CPF ou CNPJ com digito verificador e ticket em
  centavos inteiros sao validados. Ticket antigo em reais so entra pela
  conversao de leitura em `de_dict`, o campo vigente e centavos.
- Retorna erros, avisos, pendencias, bloqueantes nomeados e prontidao.
- `proxima_acao_onboarding` devolve uma unica proxima acao, bloqueante
  primeiro, depois o que falta para a prontidao minima. Aceita a mesma
  fonte viva da validacao.
- `OnboardingComercial.como_dict` e `de_dict`, com alias `to_dict` e
  `from_dict`, serializam com datas ISO e voltam sem perder campo.

## Item 5, social editorial com metrica de dinheiro
- Pilares por nicho: pelicula e refrigeracao, mais generico para outro.
- `gerar_pautas` monta calendario deterministico com pilar, formato, gancho,
  CTA para WhatsApp com medida e bairro, e prova necessaria.
- `MetricaSocial` liga social a dinheiro: alcance, cliques, conversas,
  orcamentos, fechamentos, receita e custo em centavos inteiros, com
  taxa de conversa, taxa de fechamento, custo por conversa, custo por
  fechamento, receita por conversa, resultado, retorno sobre custo e ROI.
- `validar_funil` reprova funil inconsistente, como fechamento acima dos
  orcamentos ou receita sem fechamento. `avaliar` so fala em repetir e
  escalar quando houve fechamento com receita acima do custo, conversa
  sem fechamento manda acompanhar o funil, nao comemora alcance.
- `validar_prova` bloqueia prova sem cliente, sem autorizacao, sem arquivo
  ou com data fora do ISO 8601. Tipos: antes e depois, depoimento,
  bastidor, avaliacao do Google.
- `ColetaUnicaProvas` e a coleta unica com deduplicacao por cliente: a
  mesma prova do mesmo cliente entra uma vez so, pelo arquivo ou link
  normalizado sem parametros utm, ou pelo hash do conteudo. Arquivo igual
  de outro cliente entra, e prova de outro dono. Lote devolve aceitas e
  duplicadas, resumo conta por cliente e por tipo.
- Serializacao: `ProvaColetada` e `ColetaUnicaProvas` tem `como_dict`
  e `de_dict`, com alias `to_dict` e `from_dict`. A volta registra de
  novo, entao prova duplicada no dict nao duplica na coleta.

## Item 6, SEO e GEO
- `validar_nap`: nome, endereco e telefone consistentes entre fontes.
- `validar_schema`: LocalBusiness minimo, telefone valido, url https. Nota
  de avaliacao so entra com ratingValue numerico dentro da escala
  declarada, reviewCount inteiro positivo e fonte nomeada da nota, no
  campo fonte do aggregateRating, em fonte_nota ou em sameAs do Google.
  Nota sem fonte, sem reviewCount ou com reviewCount zero, negativo,
  texto ou fracionado reprova como risco de nota fingida.
- `validar_robots`: reprova Disallow total, confere sitemap declarado.
- `validar_canonical`: extrai do HTML ou compara URL, exige https e igualdade.
- `PainelPromptsGEO`: registra rodadas por prompt e motor, citado ou nao,
  posicao e concorrentes, resumo com taxa de citacao por motor.
  Registro de medicao, sem promessa de citacao em IA.
- Cliente obrigatorio, tipo estrito e motor normalizado: cliente_id
  vazio reprova, citado so bool de verdade, posicao so inteiro ou
  None e so com citado, concorrentes so lista de textos, prompt,
  motor e data so texto. Motor sai canonico, Chat GPT, chat-gpt e
  CHATGPT sao chatgpt, Google AI e google_ai sao google_ai, tambem
  em `normalizar_motor_geo` e na chave do resumo por motor.
- Data ISO 8601 estrita e nunca futura: dia seguinte, instante
  futuro de hoje e data impossivel reprovam nomeados, com referencia
  opcional em agora. Data normaliza para o dia.
- Dedup e conflito no mesmo dia: mesmo cliente, prompt, motor e dia
  com conteudo identico normalizado e a mesma rodada, registrar de
  novo devolve a ja registrada sem inflar a taxa. Mesmo dia com
  citado, posicao ou concorrentes divergentes e conflito nomeado,
  levanta erro, nao sobrescreve a medicao registrada e nao aceita a
  divergente em silencio. Dia diferente ou outro cliente e rodada
  nova. Sem data, so conteudo identico normalizado duplica.
  `registrar_lote` devolve aceitas e duplicadas e e atomico, lote
  com conflito nao deixa rodada parcial.
- Serializacao: `RodadaGEO` e `PainelPromptsGEO` tem `como_dict` e
  `de_dict`, com alias `to_dict` e `from_dict`, volta pelo JSON sem
  duplicar rodada. A volta e estrita, campo desconhecido ou
  obrigatorio ausente, tipo errado, cliente vazio, data futura e
  conflito no mesmo dia reprovam no retorno tambem.

## Item 7, trafego Meta e Google
- `ContratoCampanha` e `validar_contrato_campanha`: canal, objetivo do
  catalogo, verba diaria em centavos inteiros, publico, regiao, criativos,
  destino WhatsApp ou url https, UTM, CPL maximo em centavos inteiros,
  quem responde e tempo de resposta. Float de verba ou de CPL reprova,
  inclusive 50.0. Sem CPL maximo nao gasta.
- Tempo de resposta le o lead quente da fonte: o teto e
  `sla_minutos.lead_quente_para_closer` da fonte viva passada para
  `validar_contrato_campanha`, tambem exposto em
  `tempo_resposta_maximo_min`. Na fonte padrao o teto e 5 minutos,
  fonte publicada com teto de 3 reprova tempo de 5. Acima do teto,
  ausente ou fracionado reprova o contrato, nao e aviso, porque lead
  pago sem resposta rapida queima verba. Fonte falsa, dict com lead
  quente generoso ou fabricada solta, reprova o contrato nomeando a
  barra, nao cai para numero fixo em silencio.
- `motor_decisao_trafego`: motor unico com aguardar dado, matar, manter e
  escalar, tudo em centavos inteiros, comparacao de CPL por multiplicacao
  exata sem float no caminho do dinheiro. Matar ao gastar o CPL maximo
  sem qualificado ou com CPL acima do teto. Escalar 20 por cento so com
  fechamento e CPL folgado. Metrica float ou fechamento acima dos
  qualificados levanta erro nomeado.
- `atribuir_lead`: primeiro ou ultimo toque, com canal, campanha e UTM.

## Item 8, CRM timeline unica
- `TimelineUnica` com tipos de evento fechados, ordenacao cronologica,
  filtro por tipo e resumo do cliente com ultimo contato e fechamento.
- Deduplicacao por cliente, nao global: a chave de idempotencia vale
  dentro do cliente, chave igual de outro cliente e evento legitimo de
  outro dono e entra. Sem chave, evento com mesmo cliente, tipo,
  descricao normalizada, momento, canal e ator e duplicado e nao entra.
- Momento sem fuso e tratado como UTC, misturar com e sem fuso nao
  quebra a ordenacao.
- Serializacao: `EventoCRM` e `TimelineUnica` tem `como_dict` e
  `de_dict`, com alias `to_dict` e `from_dict`, momento em ISO 8601.
  A volta adiciona de novo, entao evento duplicado no dict nao
  duplica na timeline, e chave igual de outro cliente continua
  entrando.

## Item 9, WhatsApp com negacao e janela de 24 horas
- `classificar_whatsapp`: intencao, urgencia, objecao, risco, sentimento
  e sinais, com leitura de negacao na mesma clausula. Nao tenho interesse
  e nao quero orcamento viram sem_interesse, nao orcamento. Nao achei caro
  nao e objecao de preco. Nao vou chamar advogado nao e risco alto, e sou
  advogado querendo orcamento e profissao. Nao gostei do servico e
  reclamacao com sentimento negativo. Nao quero cancelar continua sendo
  pedido de orcamento quando o resto da frase pede orcamento. Termo
  dentro de outra palavra nao conta, foi nao e oi.
- Advogado nao e so orcamento: advogado, advogada, procon ou processo
  judicial junto de pedido de orcamento, duvida ou saudacao vira
  reclamacao de risco alto com aprovacao humana e rascunho para o
  responsavel, nunca so orcamento. Cancelamento e sem interesse com
  risco alto mantem a intencao e sobem o risco.
- Preco menor e lead: nao gostei do preco com quero um orcamento menor,
  achei caro com desconto e preco alto com quero um menor sao
  orcamento com objecao de preco, risco baixo e sentimento negativo,
  nao reclamacao de servico. So o preco reprovado sem pedido e
  objecao_preco. O rascunho acolhe o preco e pede servico, medida e
  bairro para ver a opcao mais enxuta, sem prometer desconto nem
  inventar preco.
- Urgencia contraditoria: sem pressa mas urgente, nao e urgente mas
  preciso hoje e urgente mas sem pressa valem pelo ultimo sinal
  explicito da frase, a correcao do cliente, com sinal
  urgencia_contraditoria registrado. Sem pressa vencendo vira objecao
  de tempo, perdendo nao.
- Escopo da negacao: quero orcamento e orcamento, nao tenho interesse
  e nao interesse sao sem_interesse, cancelar sozinho e cancelamento
  e nao quero cancelar nunca vira cancelamento. Interesse negado com
  complemento de cancelamento tem escopo preso ao cancelar: quero
  orcamento, nao tenho interesse em cancelar, continua orcamento.
  Interesse negado sem complemento continua sem_interesse mesmo junto
  de quero orcamento. Negacao enfatica longe do verbo tambem vale,
  nao quero de forma alguma cancelar.
- Janela de 24 horas: `status_janela_24h` e `pode_enviar_texto_livre`
  leem a ultima mensagem do cliente. Dentro de 24 horas vale texto livre
  supervisionado. Com 24 horas completas ou mais a janela esta fechada e
  so template aprovado. Timestamp da ultima mensagem no futuro, mesmo
  um segundo, e dado inconsistente e janela fechada, com
  timestamp_futuro e erro nomeados, zero minutos restantes e nada de
  texto livre. Classificacao fora da janela marca
  exige_template_aprovado e requer aprovacao humana, e o rascunho sai
  marcado como template aprovado necessario, com timestamp futuro
  nomeado quando for o caso, nunca como texto livre.
- `gerar_rascunho_whatsapp`: rascunho por intencao, sem preco, prazo ou
  resultado inventado, pedindo servico, medida e bairro no orcamento.
  Sem interesse recebe encerramento sem insistencia, sem follow-up.

## Item 10, suporte com SLA unico e dono
- `definir_prioridade` por impacto e urgencia.
- SLA le a fonte resolvida viva, sem tabela fixa vencer e sem fonte
  falsa mandar: `tabela_sla_suporte_minutos` devolve a tabela
  canonica sla_suporte_minutos da fonte oficial ou publicada, com
  primeira_resposta e resolucao, aceitando normal como nome da
  media, mesmo diferente da referencia critica 1h e 8h, alta 4h e
  24h, media 8h e 72h, baixa 24h e 120h. Registro com versao nova
  publicada vale na leitura seguinte, sem copia guardada. Dict com
  tabela generosa e fabricada solta sao barrados, inclusive em
  prazos, status e fila, mesmo com fila vazia.
- Divergencia e interna da fonte: tabela publicada diferente da
  referencia nao e divergencia, e o SLA vigente, e
  `divergencias_sla_fonte` devolve lista vazia para fonte valida.
  Fonte que se contradiz por dentro, primeira_resposta_suporte
  diferente da critica da tabela dela, nao publica nem manda, a
  barra levanta o erro nomeado. `exigir_alinhamento=True` mantem a
  mesma reprova.
- `TicketSuporte` exige dono nomeado, sem dono nao nasce e nao entra na
  fila. Prioridade fora do catalogo, resposta ou resolucao antes da
  abertura tambem reprovam na criacao. `transferir_para` troca o dono com
  registro de anterior e atual, transferencia sem novo dono reprova.
- `status_sla` devolve dono, prazos, violacao e minutos restantes, lendo
  a tabela viva da fonte resolvida. `fila_suporte` ordena abertos por prazo de resolucao
  e depois de resposta, resolvidos fora.
- `avaliar_qualidade_suporte`: checklist unico com dono responsavel,
  nota de 0 a 100, aprovado a partir de 80, com itens faltantes nomeados.

## Como rodar
`python3 -m unittest tests.test_entrega -v` a partir da raiz do projeto,
ou `python3 tests/test_entrega.py`.
Prova desta correcao: 64 testes, OK, incluindo os probes da volta 3.
