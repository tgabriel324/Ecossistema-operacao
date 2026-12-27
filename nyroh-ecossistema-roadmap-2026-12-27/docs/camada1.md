# Camada 1: fonte unica, supervisor mecanico, cerebros

Escopo desta camada: itens 1, 2 e 3 do checklist de 18. Somente biblioteca
padrao do Python. Sem gasto, envio, apagar ou fechar negocio.

Codigo: `src/nyroh_core/fonte_supervisor.py`
Testes: `tests/test_fonte_supervisor.py`

## 1. Fonte unica versionada e imutavel

- `FonteUnica`: oferta R$ 1.000 (100000 centavos), downsell R$ 380
  (38000 centavos), suporte segunda a sabado das 8h as 18h, sem promessa
  de resultado, sem fidelidade (`fidelidade_meses` sempre 0).
- SLA em minutos na fonte: primeira resposta do suporte 60, lead quente
  para o closer 5, inicio de onboarding 1440, checkpoint de missao 5.
  Lead quente e checkpoint tem teto de 5 minutos na validacao, versao
  nova nao relaxa esse teto em silencio.
- SLA de suporte por prioridade na fonte, primeira resposta e resolucao
  em minutos: critica 60 e 480, alta 240 e 1440, normal 480 e 4320, baixa
  1440 e 7200. Sao valores iniciais editaveis por nova versao da fonte,
  nao medidos em operacao. A prioridade critica repete os 60 minutos da
  primeira resposta geral e a validacao exige essa igualdade, resolucao
  maior ou igual a primeira resposta e crescimento de critica para
  baixa. `sla_suporte(prioridade)` devolve copia, mutar a copia nao
  toca a fonte, prioridade desconhecida e rejeitada.
- Imutabilidade de verdade: a dataclass e frozen e os mapas de SLA sao
  copiados e congelados na criacao, inclusive o mapa aninhado por
  prioridade. Mutar o dict de origem, o SLA da fonte ou o SLA aninhado
  nao muda a fonte nem o hash. Mudanca de valor so por versao nova.
- `validar_interna()` reprova downsell maior ou igual a oferta, horario
  invalido, SLA obrigatorio ausente ou nao positivo, lead quente ou
  checkpoint acima de 5, SLA de suporte quebrado, promessa de
  resultado, fidelidade diferente de 0 e data fora do ISO 8601.
- `FonteRegistry.publicar()` so aceita versao maior que a atual. Versao
  antiga nunca e reescrita, fica consultavel por `obter(versao)`.
- `hash()` e SHA-256 do JSON canonico, com SLA e SLA de suporte dentro.
  Peca que alega outro hash diverge.
- `validar_divergencia(alegado)` compara tambem `fidelidade_meses`,
  `sla_minutos` e `sla_suporte_minutos`, no formato de mapa parcial ou
  de chave pontuada, por exemplo `sla_minutos.lead_quente_para_closer`
  e `sla_suporte_minutos.alta.resolucao`. Campo conhecido diferente
  vira divergencia bloqueante com esperado e recebido. Apelido
  conhecido tambem e bloqueante: `hash` e `versao` valem como
  `hash_fonte` e `versao_fonte`, `preco`, `preço`, `oferta`,
  `mensalidade`, `valor`, `ticket`, `investimento`, `preco_mensal` e
  `preco_assinatura` valem como `oferta_centavos` na mesma unidade de
  centavos, `downsell` vale como `downsell_centavos`, `horario` vale
  como o par de suporte da fonte, `[8, 18]`, aceito tambem como
  `8h as 18h` e `08:00-18:00`. A comparacao e estrita de tipo: float
  e bool divergem de inteiro mesmo quando o igual do Python
  aceitaria, por exemplo `100000.0`, `5.0`, `True` no lugar de
  versao 1 e `False` no lugar de fidelidade 0. Campo ou subchave
  desconhecida e bloqueante, nao aviso, peca com campo que a fonte
  nao conhece nao esta conforme. Campo ausente nao e divergencia, e
  falta de dado.
- `conforme(alegado)` e falso se houver qualquer bloqueante.
- `dentro_horario_suporte(quando)` decide seg a sab, 8h inclusive, 18h fora.
- Registro unico padrao, volta 3: `fonte_padrao()` devolve sempre o
  mesmo `FonteRegistry`. Publicar versao nova nele propaga para todo
  modulo que le `fonte_padrao().atual()` na hora da chamada, dinheiro
  e entrega incluidos, e para cerebros semeado dele. Com
  `fonte_padrao(caminho)`, ou variavel `NYROH_FONTE_CAMINHO`, o
  padrao e o registro persistido nesse arquivo SQLite, publicar
  grava na hora e processo novo rele as versoes com hash conferido.
  `FonteRegistry(caminho=...)` persiste do mesmo jeito.
  `reiniciar_fonte_padrao()` e porta de teste e bootstrap controlado,
  nao de operacao.
- Serializacao, volta 3: `FonteUnica.to_dict` e `from_dict`,
  `FonteRegistry.to_dict` e `from_dict`, com campo faltante,
  desconhecido, tipo trocado e hash divergente recusados na volta.
- Assinatura da cadeia, volta 8, item 1: publicar versao que governa
  e owner-only e assina a versao com HMAC-SHA256 cuja chave deriva
  do segredo do servidor `NYROH_FONTE_SEGREDO`, minimo 32
  caracteres e nunca gravado, amarrado a tenant, usuario, email e
  hash da credencial do owner da sessao. A assinatura grava junto
  da versao, no arquivo SQLite, no `to_dict` e no estado comum, e
  amarra versao, hash da fonte e hash da versao anterior. Carregar
  confere cada assinatura: v2 forjada, sem assinatura, adulterada,
  com segredo errado ou sem segredo no ambiente recusa, fail
  closed. Unica versao sem assinatura aceita e o bootstrap
  canonico v1 exato. Sem `NYROH_FONTE_SEGREDO`, publicar alem do
  bootstrap tambem recusa. O CI usa segredo de teste declarado no
  script, implantacao real define o proprio.

## 2. Supervisor mecanico em SQLite

- `Supervisor(caminho)`: tabelas `missoes`, `checkpoints`, `handoffs`.
  Padrao em memoria, caminho de arquivo persiste. Banco antigo sem a
  coluna de validade do handoff ganha a coluna na abertura.
- Missao so nasce com titulo, entrada, saida esperada e dono, com prazo e
  teto de voltas opcionais.
- `registrar_checkpoint(missao, etapa, prova, dono=None)`: exige prova e
  so aceita o dono atual. Dono antigo ou terceiro gravando checkpoint e
  rejeitado. Sem dono informado, grava o dono atual. Checkpoint nao
  apaga estado aguardando confirmacao ou bloqueada e checkpoint
  retroativo nao apaga atividade mais nova.
- Handoff: `propor_handoff` nao muda o dono e aposenta qualquer
  proposta pendente anterior. So `confirmar_handoff` por quem recebe,
  dentro da validade de 30 minutos, com a missao aguardando confirmacao
  e o dono ainda sendo quem passou, troca o dono e registra a troca.
  Handoff velho e rejeitado nos tres sentidos: superado por proposta
  nova, vencido pelo tempo e confirmado depois da conclusao da missao.
  Na rejeicao o dono continua quem passou e a missao volta a
  em_execucao quando estava aguardando. Recusa mantem o dono original.
  Confirmacao por outra pessoa e rejeitada.
- Vigia: `vigia_decisoes(quando)` decide por missao ativa, ok, acordar
  (silencio de 300s ou mais), substituir_do_checkpoint (600s ou mais,
  marcado como exigindo novo dono confirmado), escalar_supervisor
  (teto de voltas ou prazo estourado). Devolve o ultimo checkpoint
  para retomar sem recomecar do zero.
- `registrar_confirmacao_receptor(missao, receptor)` grava a
  confirmacao do proprio receptor, identidade nomeada diferente do
  dono atual, com validade de 30 minutos. Registro novo aposenta o
  pendente anterior, confirmacao usada ou expirada nao transfere de
  novo.
- `aplicar_vigia(quando, substitutos_confirmados=None)` nunca orfana
  missao. Acordar registra o despertar. Substituir so transfere a
  missao, mantendo checkpoints e gravando o handoff confirmado, quando
  existe confirmacao do receptor registrada, valida e ainda nao usada,
  para aquela missao. Alegacao de quem chama a vigia nao basta: nome,
  tupla (nome, True) e mapa com `confirmado` True apenas indicam
  candidato, e indicacao divergente do receptor registrado nao
  transfere. Sem confirmacao registrada, a missao continua ativa com
  o dono atual, que e acordado de novo, e a decisao volta com
  `aplicado` falso, `confirmacao_receptor_registrada` falso e o motivo
  gravado. Nenhuma missao vira substituida sem receptor registrado.
- `concluir(missao, prova, auditor)`: exige checkpoint gravado, prova
  final igual a prova do ultimo checkpoint e auditor com identidade
  nomeada, diferente do dono atual e de quem gravou checkpoint.
  Rotulo generico como auditor, sistema ou anonimo, numero e booleano
  nao auditam. Prova solta sem checkpoint e prova inventada diferente
  da do checkpoint nao concluem. Parcial nunca vira concluida por esta
  porta.
- Leitura governada, volta 8, item 2: supervisor que governa,
  persistido ou ligado a autoridade do nucleo, so le com token de
  sessao interna do tenant. `missao`, `checkpoints`, `painel` e
  `vigia_decisoes` sem sessao, com sessao invalida ou de viewer
  barram com `PermissionError`, e persistido sem autoridade ligada
  nao le nada. Supervisor em memoria sem autoridade e rascunho
  local e le sem sessao, sem governar missao persistida.
- `painel(quando, token_sessao)`: contagem por estado e lista com dono, estado, prazo,
  voltas, ultima atividade, silencio em segundos, travada, esperando
  confirmacao, handoffs pendentes e numero de checkpoints. So fato
  gravado.

## 3. Cerebros mae, nicho e cliente isolados

- `Cerebros.definir(camada, chave, valor, versao, fonte, nicho_id=None,
  cliente_id=None)`: versionado por camada, escopo e chave, com
  historico completo. Versao antiga nao sobrescreve. Mesma camada,
  mesmo escopo e mesma versao com valor diferente e conflito duro,
  rejeitado na escrita. Valor mutavel e copiado na escrita e na
  leitura, mutacao externa nao muda o vigente.
- Isolamento: mae e global e rejeita id. Nicho exige `nicho_id` e
  rejeita `cliente_id`. Cliente exige `cliente_id` e pode amarrar o
  `nicho_id` dele. `resolver(chave, nicho_id=None, cliente_id=None)`
  sem o id da camada nao enxerga a camada, so a mae aparece. Cliente
  amarrado a um nicho resolvido em outro nicho nao vaza, nem o valor
  tentado aparece no conflito de isolamento.
- Precedencia normal dentro do escopo: cliente vence nicho, nicho vence
  mae. A sobrescrita fica registrada como conflito do tipo
  sobrescrita_por_precedencia.
- Chaves protegidas da mae: oferta, downsell, dias e horario de
  suporte, SLA, SLA de suporte, promessa de resultado e fidelidade.
  Apelido de preco ou oferta, com ou sem acento e caixa, e a mesma
  chave protegida canonica `oferta_centavos` na escrita, na resolucao
  e no historico, inclusive `valor`, `ticket`, `investimento`,
  `preco_mensal` e `preco_assinatura`. `horario` e a chave protegida
  `suporte_horario`, par `[8, 18]` semeado da fonte. Valor de nicho
  ou cliente nunca vira vigente. Com a mae semeada, a tentativa vira
  conflito bloqueante e vale a mae. Sem a mae semeada, a resolucao
  volta nao encontrada com valor nulo e conflito bloqueante, nunca o
  valor tentado. Protecao nao depende da semeadura.
- Mae protegida so entra pela fonte, sempre: escrita manual de chave
  protegida na mae e rejeitada antes da semeadura, depois dela e mesmo
  com o valor igual ao vigente. Semear so fonte registrada e atual,
  volta 3: `semear_da_fonte(fonte)` exige a fonte atual do registro
  padrao unico, `semear_da_fonte(registro)` e
  `semear_da_fonte(fonte, registro=registro)` exigem a atual daquele
  registro. Fonte fabricada solta, versao antiga registrada e mesma
  versao com outro conteudo nao semeiam. O registro fica amarrado,
  versao nova publicada nele propaga para a mae na proxima resolucao,
  historico ou serializacao, com a ressemeadura gravada. Chave nao
  protegida da mae continua escrita manual normal.
- `resolver` devolve valor, camada vencedora, versao, fonte, escopo,
  marca de chave protegida e conflitos. Chave ausente devolve
  encontrado falso, nunca valor inventado.
- Historico com escopo obrigatorio, volta 3: `historico()` sem
  escopo e rejeitado, historico aberto vazaria outro nicho e outro
  cliente. Escopo e `camada="mae"`, `nicho_id` ou `cliente_id`. Com
  nicho voltam mae global e aquele nicho, nunca cliente nem outro
  nicho. Com cliente voltam mae global e aquele cliente, nicho so
  entra se tambem nomeado e compativel.
- Serializacao, volta 3: `Cerebros.to_dict` e `from_dict`. Mae
  protegida serializada nao entra como esta, a carga ressemeia da
  fonte registrada atual, padrao ou `registro_fonte` informado, e
  valor serializado divergente recusa a carga inteira.

## Matriz de prova da correcao de auditoria

| Item da auditoria | Correcao | Teste que prova |
| --- | --- | --- |
| Fonte imutavel, SLA | Mapas de SLA copiados e congelados, inclusive aninhado, hash estavel | `test_fonte_e_sla_imutaveis` |
| Divergencia compara SLA e fidelidade | `validar_divergencia` compara fidelidade, SLA e SLA de suporte, mapa parcial e chave pontuada | `test_divergencia_compara_sla_e_fidelidade` |
| SLA de suporte por prioridade e resolucao na fonte | `sla_suporte_minutos` critica, alta, normal e baixa, com primeira resposta e resolucao validados | `test_sla_suporte_por_prioridade_e_resolucao`, `test_sla_invalido_rejeitado_na_publicacao` |
| Lead quente 5 minutos | Padrao 5 e teto de 5 na validacao, 15 e rejeitado na publicacao | `test_padrao_da_conversa`, `test_sla_invalido_rejeitado_na_publicacao` |
| Supervisor nao orfana sem novo dono confirmado | `aplicar_vigia` sem confirmado mantem missao ativa com dono atual, com confirmado transfere do checkpoint | `test_vigia_sem_novo_dono_confirmado_nao_orfana`, `test_vigia_com_novo_dono_confirmado_transfere_do_checkpoint` |
| Handoff velho rejeitado | Superado, vencido em 30 minutos e apos conclusao sao rejeitados, dono continua | `test_handoff_velho_superado_rejeitado`, `test_handoff_expirado_por_tempo_rejeitado`, `test_handoff_apos_conclusao_rejeitado` |
| Checkpoint so do dono atual | Dono explicito diferente do atual e rejeitado, inclusive dono antigo apos handoff | `test_checkpoint_so_do_dono_atual` |
| Conclusao exige checkpoint e prova | Sem checkpoint nao conclui, prova final igual a do ultimo checkpoint, auditor diferente | `test_conclusao_exige_checkpoint_prova_e_auditor_diferente` |
| Cerebros com isolamento cliente_id e nicho_id | Escopo obrigatorio por camada, resolver sem id so ve a mae, cliente de outro nicho nao vaza | `test_isolamento_por_nicho_id_e_cliente_id`, `test_escrita_sem_id_de_isolamento_rejeitada` |
| Chave protegida mesmo sem mae semeada | Sem mae, resolucao nao encontrada com bloqueante, nunca o valor tentado | `test_chave_protegida_sem_mae_semeada_nao_vale` |
| Volta 2, hash, versao e apelidos bloqueantes | `hash`, `versao`, `preco`, `oferta` e `mensalidade` comparam contra o campo canonico | `test_divergencia_hash_versao_e_apelidos_bloqueantes` |
| Volta 2, float e bool divergem | Comparacao estrita de tipo em campo, SLA e dias de suporte | `test_divergencia_float_e_bool_bloqueantes` |
| Volta 2, mae protegida so fonte sempre | Manual na mae rejeitado antes, depois e com valor igual | `test_mae_protegida_so_fonte_sempre` |
| Volta 2, apelidos preco e oferta protegidos | Apelido canoniza para `oferta_centavos` e nao vira vigente | `test_apelidos_preco_oferta_protegidos` |
| Volta 2, vigia so com receptor registrado | Alegacao nao transfere, registro valido transfere uma vez, expirado ou divergente nao | `test_vigia_alegacao_sem_registro_nao_transfere`, `test_vigia_confirmacao_registrada_expirada_ou_divergente` |
| Volta 2, auditor nomeado diferente | Generico, nao texto e igual ao dono sao rejeitados | `test_auditor_identidade_nomeada_diferente` |
| Volta 2, integracao autorizada e versionada | Contexto tenant, ator e papel, versao esperada, mesmo conteudo sem subir, evento duplicado divergente com erro, validacao e `__all__` | `tests/test_integracao.py` |
| Volta 3, fonte registro unico persistido padrao propaga | `fonte_padrao()` mesmo objeto, publicar propaga para dinheiro e cerebros, caminho SQLite persiste e rele com hash | `test_registro_unico_padrao_propaga_para_modulos`, `test_registro_persistido_em_arquivo_rele` |
| Volta 3, apelidos valor, ticket, investimento, preco_mensal, horario e preco_assinatura | Protegidos na divergencia e nos cerebros, desconhecido bloqueante e nao aviso | `test_apelidos_valor_ticket_investimento_horario_protegidos`, `test_divergencia_bloqueante_e_desconhecido_bloqueante` |
| Volta 3, cerebros historico escopo obrigatorio | Sem escopo rejeita, nicho e cliente nao vazam no historico | `test_historico_escopo_obrigatorio_sem_vazamento` |
| Volta 3, semear so fonte registrada | Fabricada, antiga e adulterada nao semeiam, registro proprio nomeado semeia e propaga | `test_semear_so_fonte_registrada_e_atual` |
| Volta 3, integracao token de sessao do nucleo | Tenant, ator e papel derivados da sessao, contexto forjado sem token e com token barra, viewer, outro tenant, revogada e expirada barram | `test_contexto_forjado_sem_token_e_com_token_barra`, `test_contexto_derivado_da_sessao`, `test_sessao_outro_tenant_viewer_revogada_e_expirada` |
| Volta 3, fonte e cerebros no estado comum | Serializacao com hash, salvar e carregar pelas frentes fonte e cerebros com sessao, mae adulterada recusa | `test_serializacao_fonte_e_cerebros_com_hash`, `test_fonte_e_cerebros_no_estado_comum` |

## Integracao volta 3

Codigo: `src/nyroh_core/integracao.py`, exportado em `__all__` do
modulo e do pacote `nyroh_core`, com acesso preguicoso as classes
principais pelo pacote. Testes: `tests/test_integracao.py`.

- Toda operacao exige token de sessao valido do nucleo,
  `token_sessao=...`. Tenant, ator e papel sao derivados da sessao
  gravada no banco do nucleo, nunca de alegacao de quem chama.
  `ContextoAcesso` e retrato derivado, construir um nao autoriza
  nada. Contexto informado junto do token precisa bater com o
  derivado em tenant, ator e papel, divergencia e contexto forjado
  e barra com `PermissionError`, inclusive `cliente_id` alegado,
  que nao vem da sessao. Sem token, token invalido, expirado,
  revogado, de outro tenant ou estado sem banco do nucleo ligado
  tambem e `PermissionError`.
- Banco do nucleo liga pelo mesmo arquivo do estado, quando ele ja
  tem tenants, usuarios e sessoes, por `nucleo_conn` com a conexao
  aberta, ou por `nucleo_caminho` com o arquivo. `contexto_da_sessao`
  devolve o contexto derivado. Papel do nucleo mapeia owner e admin
  para `admin`, member para `operador`, viewer para `leitura`.
  `admin` e `operador` leem e escrevem no tenant da sessao,
  `leitura` so le. Tenant da operacao e o slug do tenant da sessao
  ou o id numerico dele no nucleo, outro tenant barra. Ator e papel
  derivados ficam gravados no registro e no evento.
- `gravar(..., versao_esperada=None)`: 0 exige registro inexistente,
  versao esperada diferente da gravada e `ConflitoVersao` e nada
  grava. Mesmo conteudo do vigente nao sobe versao nem muda
  `atualizado_em`. Conteudo 1, 1.0 e True sao diferentes.
- `registrar_evento`: repeticao identica de tipo e payload devolve
  falso. Mesma chave de idempotencia com tipo ou payload diferente e
  `ConflitoIdempotencia`, nunca descarte silencioso.
- Validacao em todas as operacoes: tenant, cliente, chave, tipo e
  chave de idempotencia sao texto nao vazio, frente precisa estar em
  `FRENTES`, dados precisa ser dict JSON com chaves textuais e numeros
  finitos.
- Fonte e cerebros no estado comum: `salvar_fonte`, `carregar_fonte`,
  `salvar_cerebros` e `carregar_cerebros`, como funcoes do modulo e
  metodos de `EstadoEcossistema`, gravam nas frentes `fonte` e
  `cerebros` com a mesma sessao do nucleo. Carregar confere hash da
  fonte e ressemeia a mae dos cerebros da fonte registrada, valor
  protegido adulterado no estado recusa a carga.

## Prova

Comando rodado em 27/12/2026, na raiz do projeto:

```
python3 -m unittest tests.test_integracao tests.test_fonte_supervisor
Ran 56 tests
OK
```

Cobertura: padrao da conversa, horario de suporte, versao e hash,
validacao interna, imutabilidade da fonte e dos SLAs, SLA de suporte
por prioridade, divergencia bloqueante, desconhecido bloqueante, SLA
e fidelidade, registro unico padrao que propaga e persiste em
arquivo, apelidos valor, ticket, investimento, preco_mensal, horario
e preco_assinatura protegidos, nascimento de missao, checkpoint com
prova e so do dono atual, handoff com confirmacao, recusa, superado,
vencido e apos conclusao, vigia nas tres faixas, vigia sem orfanar e
com transferencia confirmada, teto de voltas e prazo, conclusao com
checkpoint, prova e auditor diferente, precedencia dos cerebros,
isolamento por nicho e cliente, historico com escopo obrigatorio sem
vazamento, chave protegida com e sem mae semeada, semear so fonte
registrada e atual, mae semeada travada fora da fonte, valor mutavel
copiado, versionamento e conflito duro, chave ausente, integracao
com token de sessao do nucleo derivando tenant, ator e papel,
contexto forjado barrado, fonte e cerebros serializados e persistidos
no estado comum com hash conferido.

## Limites honestos desta camada

- Fonte padrao sem caminho vive em memoria neste processo. Persistencia
  entre processos e pelo arquivo SQLite do registro, variavel
  `NYROH_FONTE_CAMINHO`, ou pelo estado comum da integracao, que exige
  sessao do nucleo. Nao ha arquivo padrao implicito no disco.
- A vigia decide, registra e transfere dono confirmado, nao desperta
  nem spawna agente real. A ligacao com spawn e o coracao do item 2 em
  producao, ainda nao provada.
- SLA sao valores iniciais editaveis na fonte, nao medidos em operacao.
  O relogio de contagem do SLA, corrido ou dentro do horario de
  suporte, e decisao da camada de operacao, nao implementado aqui.
- Nada aqui foi ligado a cliente, canal ou conta real.
