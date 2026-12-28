# Camada 4, base provada, itens 14 a 18

Roadmap Nyroh, 27/12/2026. Codigo em `src/nyroh_core/nucleo.py`, somente
biblioteca padrao do Python. Testes em `tests/test_nucleo.py`. CI local em
`scripts/ci_local.py`, workflow equivalente em `.github/workflows/ci.yml`.

Numeracao corrigida pela auditoria, igual ao roadmap:

- Item 14, banco e auth.
- Item 15, CI.
- Item 16, autocriacao.
- Item 17, poda.
- Item 18, nucleo.

Regra que atravessa os cinco itens: nada e apagado. Revogar sessao, revogar
peca autocriada, consumir aprovacao e podar indice mudam estado e gravam
motivo e data. O modulo nao contem comando de apagar registro, e existe
teste que confere isso no fonte.

## Item 14, banco e auth

- Migrations numeradas em sequencia, aplicadas em ordem, uma transacao por
  versao, registradas em `schema_migrations` com nome, checksum SHA-256 e
  data de aplicacao. Versao atual do schema: 6.
- Migration 5, clientes e excecoes: nome de tenant unico sem caixa nem
  espaco sobrando, tabelas `clientes` com slug e nome normalizado
  unicos por tenant, `usuario_clientes` ligando usuario a cliente do
  mesmo tenant com estado ativo ou revogado, e `excecoes_preco` com id
  unico, cliente, valor em centavos, motivo, aprovador, validade e
  consumo unico gravado.
- Migration 6, volta 6: tabela `tentativas_login` para trava de login,
  poda dos indices vigentes duplicados antigos mantendo o mais novo
  como vigente e os demais superados com motivo, indice unico parcial
  garantindo um unico vigente por tenant e chave, tabela
  `pecas_instaladas` da autocriacao e indice unico parcial garantindo
  uma unica peca instalada vigente por tenant e nome.
- `aplicar_migrations(conn)` e idempotente, rodar de novo nao reaplica.
  `aplicar_migrations(conn, ate=N)` aplica ate a versao N. Editar migration
  ja aplicada quebra com `MigrationError` de checksum divergente.
- `abrir_banco(caminho)` conecta, liga chaves estrangeiras e aplica tudo.
- Senha guardada so em hash PBKDF2-HMAC-SHA256 com salt aleatorio de 16
  bytes e 120 mil iteracoes, conferencia em tempo constante.
- Email canonico validado na criacao e no login, sem espaco, sem ponto
  dobrado e com dominio de verdade. Politica de senha da volta 6:
  minimo de 12 caracteres, letra e digito ou simbolo, sem espaco, nao
  comum e nao igual ao email nem a parte local dele.
- Trava de login da volta 6: 5 falhas seguidas por tenant e email
  bloqueiam novas tentativas por 15 minutos, `LOGIN_MAX_FALHAS` e
  `LOGIN_BLOQUEIO_SEGUNDOS`, gravado em `tentativas_login`. Login de
  email inexistente confere hash dummy para nao vazar por tempo quem
  existe no tenant.
- Sessao: token aleatorio devolvido uma vez, no banco fica so o hash
  SHA-256, validade padrao de 8 horas e teto de validade de 24 horas,
  `VALIDADE_SESSAO_MAXIMA_SEGUNDOS`. Validade zero, negativa, nao
  inteira ou acima do teto nao emite sessao. Sessao gravada com janela
  maior que o teto, por caminho antigo ou manual, nao valida mesmo sem
  ter expirado. Revogacao e por estado, sem apagar.
- Papeis: `owner`, `admin`, `member`, `viewer`. Permissoes: `ler`,
  `escrever`, `gerenciar_usuarios`, `criar_owner`, `aprovar`, `promover`,
  `revogar`, `backup`.
- Permissoes novas da volta 2: `publicar`, `podar` e `restaurar`, somadas
  as anteriores. Owner tem todas. Admin publica e poda, sem backup nem
  restore. Member publica, sem podar. Viewer so le.
- Permissoes da volta 8, consequencia no item 14: `publicar_fonte`
  e `aprovar_excecao`, so owner, e `executar_sandbox`, owner, admin
  e member, viewer fora. As tres entram em `ACOES_SENSIVEIS` e no
  manifesto. Admin nao publica fonte nem aprova excecao de preco,
  member so executa peca dentro da sandbox bubblewrap provada.
- Permissoes novas da volta 3: `criar_tenant`, so owner, e
  `listar_usuarios`, owner e admin. Member e viewer nao listam usuarios
  nem veem email e papel dos outros. Buscar usuario tambem exige sessao
  valida do tenant: owner e admin buscam qualquer um do tenant, os
  demais so a si mesmos.
- Acao sensivel exige token de sessao valido: criar tenant, listar
  usuarios, criar usuario, aprovar, promover, revogar, publicar, podar,
  backup e restore conferem a sessao
  no tenant, dentro da validade, sem revogacao, com usuario ativo e com a
  permissao da acao. O ator e o usuario da sessao. Id ou email informado
  por compatibilidade precisa ser esse mesmo usuario, senao a acao barra.
  Token ausente, invalido, expirado, revogado ou de outro tenant barra
  sem executar a acao.
- Criacao de tenant: o primeiro tenant do banco nasce sem sessao,
  bootstrap declarado, porque ainda nao existe usuario para autenticar.
  Token ou tenant de origem informado no bootstrap e barrado. Existindo
  tenant, criar outro exige token de sessao valido de owner do tenant de
  origem informado, com `criar_tenant`. Sem sessao, sessao invalida,
  expirada, revogada, de admin, de member ou de outro tenant barra sem
  criar nada.
- Criacao de usuario: o primeiro usuario do tenant nasce sem sessao,
  bootstrap declarado, porque ainda nao existe usuario para autenticar, e
  precisa ser owner ou admin, para o tenant nao nascer sem quem
  gerencie. Token informado no bootstrap e barrado. Depois disso, criar
  usuario exige token de sessao valido com `gerenciar_usuarios`. Criar
  owner ou admin exige sessao de owner com `criar_owner`. Admin cria
  member e viewer, nunca owner.
- Trava de bootstrap declarada, `BOOTSTRAP_TRAVA`: os dois bootstraps,
  primeiro tenant do banco e primeiro usuario do tenant, rodam com a
  conferencia e a insercao na mesma transacao imediata do SQLite,
  `BEGIN IMMEDIATE`, que serializa escritores concorrentes. Quem perde
  a corrida relê o estado ja gravado e cai na regra normal, sessao
  valida obrigatoria. Teste com duas conexoes e duas threads prova um
  sucesso e uma barreira em cada bootstrap, com um registro gravado.
  Bootstrap fecha assim que o primeiro tenant ou usuario nasce e nunca
  reabre.
- Listagem de usuarios: `listar_usuarios` exige token de sessao valido
  do proprio tenant com `listar_usuarios`, owner ou admin. Sem sessao
  nao revela nem lista vazia, nem quantidade, nem email.
- Tenant: toda busca, listagem, login, sessao e ator sao filtrados por
  `tenant_id`. Usuario de outro tenant nao existe para quem consulta.
  Mesmo email pode existir em tenants diferentes, duplicado no mesmo tenant
  e barrado por restricao unica composta.
- Cliente do tenant e modelo gravado, nao texto livre: criar cliente e
  vincular usuario a cliente exigem token de sessao valido de owner ou
  admin com `gerenciar_clientes`. Viewer vinculado so le as particoes
  dos clientes vinculados a ele na integracao.
- Excecao de preco e owner-only: aprovar exige token de sessao valido
  de owner, cliente existente no modelo do tenant, valor em centavos
  inteiros positivos, motivo e validade futura. A excecao vale uma vez
  para aquele cliente e aquele valor, conferir exige sessao de escrita
  para nao virar oraculo, e consumir grava uso unico.
- Backup pela API de backup do SQLite, consistente com banco em uso,
  retorna arquivo, hash SHA-256 e tamanho. Nao sobrescreve sem pedir,
  mesmo caminho de origem e destino barra, arquivo nasce com permissao
  0600. Exige token de sessao valido de owner, com permissao `backup`,
  conferido no banco de origem dentro do tenant. Com `senha_backup`, o
  destino e arquivo criptografado `NYROH-BKP1`, chave derivada por
  PBKDF2-HMAC-SHA256 e MAC conferido antes de qualquer escrita no
  restore, nao SQLite legivel.
- Restore confere `integrity_check` antes, nao sobrescreve sem pedir, e
  devolve a versao de schema restaurada. Exige token de sessao valido de
  owner, com permissao `restaurar`, conferido no arquivo de backup
  dentro do tenant. Backup criptografado exige a senha e o MAC certo.
  Backup antigo com sessao expirada recupera pela credencial owner
  gravada nele, email e senha de recuperacao conferidos no arquivo.
  Sem sessao valida nem credencial owner do backup, barra sem criar
  arquivo de destino.

## Item 15, CI

Local e GitHub rodam a mesma coisa, o workflow chama o script local:

1. Unittest agrupado por modulo, com relatorio de testes por modulo e
   cobertura por modulo de `src/nyroh_core`, medida com `sys.monitoring`
   da biblioteca padrao, sem ferramenta externa. Cada modulo precisa de
   arquivo de teste real com teste executado e aprovado, e a cobertura
   de linhas de cada modulo, incluindo `__init__`, precisa ficar no piso
   anti-regressao de 85 por cento nomeado no script, `COBERTURA_MINIMA_PCT`,
   ou acima dele. O relatorio imprime
   testes, falhas, erros, ignorados, linhas executaveis, linhas cobertas
   e percentual real de cada modulo. Piso nao e meta de qualidade.
2. `python -m compileall -q src tests scripts`
3. Conferencia de SLA nos documentos: os valores esperados vem do codigo
   da fonte unica e da tabela da entrega, lidos na hora, e sao conferidos
   em `docs/camada1.md`, `docs/camada2-entrega.md` e neste documento.
   Documento ausente, numero divergente ou tabela da entrega divergente
   da fonte quebra o CI com problema nomeado.
4. Sondas executaveis do nucleo, `sondas_nucleo` em `scripts/ci_local.py`:
   prova rodada em banco temporario com relogio fixo, nao leitura de
   texto. As sondas tentam o caminho proibido e conferem a barreira:
   segundo tenant sem sessao, segundo usuario sem sessao, criar tenant
   com sessao invalida, listar usuarios sem sessao e como member, teto
   de validade de sessao na emissao e na conferencia de sessao gravada
   acima do teto. E conferem o caminho permitido: criar tenant com
   sessao de owner, listar como owner, documento real da integracao no
   manifesto com hash conferido e base minima integra. Sonda falhando
   quebra o CI com problema nomeado.
5. Manifesto JSON no stdout, com SHA-256 e tamanho dos arquivos reais do
   projeto conferidos no disco no momento da geracao, sem gravar arquivo
   novo.

Comandos: `python3 scripts/ci_local.py --sondas` roda so as sondas, prova
rapida. `python3 scripts/ci_local.py` roda tudo, sondas incluidas. O
workflow `.github/workflows/ci.yml` roda as sondas em passo proprio e
depois o CI completo, mesmo script, sem divergencia entre local e
remoto.

O manifesto do CI lista somente arquivo, hash e tamanho. Ele nao
autodeclara item de roadmap como pronto. Quem prova teste e a execucao do
unittest e do compileall, nao a lista de arquivos. O manifesto e gerado da
varredura real do disco a cada chamada, sem cache e sem arquivo de
controle de versao.

Limite honesto: CI local verde nao prova CI remoto. O workflow
`.github/workflows/ci.yml` esta escrito e chama o mesmo script, mas a
prova remota so existe quando o GitHub executar e o resultado for lido.

## Item 16, autocriacao

Ciclo de estados: `registrado`, `testado`, `auditado`, `promovido`, com
saidas `rejeitado` e `revogado`. Cada passo grava evento em
`autocriacao_eventos`, com detalhe estruturado em JSON, trilha completa e
consultavel por `eventos_autocriacao`.

- Registro com hash SHA-256 do conteudo, conteudo duplicado no mesmo
  tenant e barrado.
- Evidencia estruturada obrigatoria, texto livre nao entra. Teste exige
  dicionario com `tipo`, `comando`, `referencia` e `resultado`, com
  resultado `passou` ou `falhou` batendo com o desfecho. Auditoria exige
  `tipo`, `criterio`, `referencia` e `resultado`, com resultado `aprovada`
  ou `reprovada` batendo com o desfecho. Detalhes extras entram em
  `detalhes`. A evidencia e gravada em JSON canonico e relida como
  dicionario em `estado_autocriacao`.
- Auditoria exige auditor diferente do autor e de quem testou.
  Auditoria reprovada leva a `rejeitado`.
- Aprovacao com token de sessao valido: quem emite e o usuario da
  sessao, com permissao `aprovar`, e o aprovador informado precisa ser
  esse mesmo usuario. Nome solto, id de outro e sessao invalida nao
  emitem. Token em claro sai uma vez, no banco fica so o hash e o email
  de quem aprovou, tem validade em segundos, e o consumo e unico, tambem
  com token de sessao valido, para ninguem queimar aprovacao alheia sem
  sessao. Segunda tentativa, expiracao e escopo errado sao barrados.
- Escopo de aprovacao em catalogo fechado: so
  `promover_autocriacao` emite e consome aprovacao. Escopo fora do
  catalogo barra na emissao e no consumo, sem consumir aprovacao
  valida. Escopo novo so entra editando o catalogo no codigo, com
  recurso e permissao nomeados, nunca por texto livre do chamador.
- Autoaprovacao proibida: no escopo de promocao, o aprovador nao pode ser
  autor, executor do teste nem auditor da peca. A trava roda na emissao e
  de novo na promocao, conferindo quem emitiu a aprovacao gravada.
- Promocao com token de sessao valido: exige sessao do tenant com
  permissao `promover`, promotor fora dos papeis da peca, estado
  `auditado`, teste aprovado com evidencia estruturada, auditoria
  aprovada com evidencia estruturada, hash do conteudo conferindo e
  aprovacao de uso unico dentro da validade. Tentativa barrada nao
  consome a aprovacao.
- Revogacao exige token de sessao valido com permissao `revogar`, ator
  igual ao usuario da sessao e motivo. Muda estado, registro e eventos
  continuam, e o evento grava o email da sessao.
- Teste de verdade, volta 8, item 16: peca so executa na sandbox
  bubblewrap real, `bwrap --unshare-all`, uid e gid 65534, sem
  rede, sistema de arquivos minimo somente leitura com `/usr` em
  leitura, escrita so no `/tmp` em tmpfs de 16 MB, ambiente limpo,
  Python com `-I`, stdin fechado, limites de CPU de 4 segundos,
  memoria de 256 MB, arquivo de 8 MB, 64 descritores e timeout de
  parede de 5 segundos. Antes da peca, uma sonda na mesma
  configuracao prova rede morta, raiz somente leitura, tmp
  gravavel, ausencia de `/etc/passwd` e `/home`, uid 65534 e
  ambiente sem variavel do host. Sem bwrap no host, com
  `NYROH_BWRAP_CAMINHO` apontando para nada ou com sonda
  divergente, nada executa, `SandboxIndisponivelError`, fail
  closed para qualquer papel, member incluido, e nenhum teste e
  registrado como falha da peca. Nao existe caminho de subprocesso
  comum. Evidencia gravada diz so o provado: versao do bwrap,
  sonda, limites, exit code e hashes. Promocao executa a sandbox
  de novo antes de consumir a aprovacao, falhou ou sem bwrap nada
  consome nem instala.
- Aprovacao tem teto de validade de 3600 segundos,
  `VALIDADE_APROVACAO_MAXIMA_SEGUNDOS`, validade acima do teto nao
  emite.
- Peca promovida instala em `pecas_instaladas` com hash, conteudo,
  quem instalou e evidencia da sandbox. Uma unica peca vigente por
  tenant e nome, garantido por indice unico parcial da migration 6.
  Revogar a peca muda estado para revogada, sem apagar registro.

## Item 17, poda

- `publicar_indice` publica nova versao vigente da chave com token de
  sessao valido e permissao `publicar`, owner, admin ou member. A
  vigente anterior vira `superado` com data, motivo e elo
  `substitui_id`. Conteudo identico ao vigente nao gera versao nova,
  devolve a atual.
- `buscar_indice_vigente` le so o vigente, `historico_indice` le vigente e
  superados em ordem, `podar_indice` supera o vigente com motivo, sem
  substituto e sem apagar, com token de sessao valido e permissao
  `podar`, owner ou admin. Tudo filtrado por tenant. Um unico vigente
  por tenant e chave e garantido pelo banco, indice unico parcial da
  migration 6, nao so pela logica de publicacao.
- Indice legado real de arquivos: `publicar_indice_arquivo` grava entrada
  com chave `arquivo:<caminho relativo>` e conteudo JSON estruturado com
  caminho e SHA-256 do arquivo indexado, com a mesma exigencia de token
  de sessao valido de publicar.
- `podar_indice_legado_por_manifesto`, com token de sessao valido e
  permissao `podar` conferidos antes de ler o manifesto, confere cada
  entrada vigente de
  arquivo contra um manifesto em arquivo, no formato do manifesto do CI,
  `{"arquivos": {caminho: {"sha256": ..., "bytes": ...}}}`. Entrada
  ausente do manifesto, com hash divergente ou com chave invalida vira
  superada, com motivo, data e hash do manifesto gravados. Entrada que
  bate com o manifesto continua vigente. Chave que nao e de arquivo nao e
  tocada.
- Com `raiz` informada, cada arquivo do manifesto e conferido no disco,
  hash e tamanho, antes de qualquer poda. Manifesto ausente, vazio,
  invalido ou divergente do disco barra a poda inteira, para manifesto
  quebrado nunca podar o indice todo.
- Nada e apagado na poda de legado: registro superado continua no
  historico e arquivo no disco nao e tocado. O retorno e relatorio
  estruturado com mantidos, podados, ausentes, divergentes, invalidas,
  arquivos do manifesto sem indice, vigentes antes e depois e
  `apagados: 0`.

## Item 18, nucleo

- Nucleo base minimo reutilizavel, sem agente na base. Agente entra depois
  como modulo com casa propria, nunca como base.
- `manifesto_base(raiz)` e derivado dos arquivos reais de todos os
  modulos, sem autodeclarar itens: `fonte_supervisor`, `entrega`,
  `dinheiro`, `integracao` e `nucleo`, cada um com arquivo, existencia,
  tamanho, SHA-256, imports analisados do fonte, dependencias externas
  fora da biblioteca padrao e fora dos modulos do projeto, arquivo de
  teste real e documento real. Integracao e documentada em
  `docs/camada1.md`, secao de integracao com codigo, testes e regras de
  acesso, e o manifesto aponta para esse documento real com tamanho e
  SHA-256 conferidos, em `detalhe_modulos.integracao.documento` e em
  `documentos_por_modulo`. Documento nulo ou ausente em qualquer modulo
  vira problema nomeado em `verificar_base_minima`. O manifesto tambem
  declara teto de validade de sessao, trava de bootstrap e acoes
  sensiveis com criar tenant e listar usuarios. Modulo no disco fora do
  catalogo aparece em
  `modulos_fora_do_catalogo`. Capacidades do nucleo vem de simbolos
  reais presentes no modulo, escopos de aprovacao e acoes sensiveis vem
  dos catalogos do codigo, e agentes vem de varredura de nomes de
  arquivo da base.
- `verificar_base_minima(raiz)` confere a base nos arquivos reais e retorna
  lista de problemas, vazia e base integra. Arquivo ausente ou vazio,
  modulo fora do catalogo ou sem teste, import fora da biblioteca padrao
  em qualquer modulo, agente na base, numeracao errada neste documento,
  manifesto do CI autodeclarando itens, CI sem conferencia de SLA,
  cobertura ou sondas, workflow sem chamar o CI local e as sondas, modulo
  sem documento real e PWA sem icons entram como
  problema nomeado. Parcial e declarado na lista, nunca pronto fingido.
- `DESIGN_TOKENS`: cor laranja, preto e bege da identidade Nyroh, fundo
  claro, fonte com numero grande, espaco, raio, sombra, breakpoints
  mobile first e alvo de toque minimo.
- `gerar_css_variables()` emite variaveis CSS `--nyroh-*` a partir dos
  tokens.
- `gerar_manifesto_pwa()` emite manifesto PWA com cor de tema e fundo
  vindos dos tokens e `icons` nao vazio: icone SVG real embutido em data
  URI, seta para cima na cor primaria, com `src`, `sizes` e `type`. Icone
  proprio da camada de front pode ser passado no parametro `icones`, com
  a mesma exigencia de campos nao vazios. Lista vazia e barrada em vez de
  gerar manifesto parcial em silencio.

## Limites honestos desta camada

- Sem interface, sem servidor HTTP e sem agente, por desenho do item 18.
  Front e agentes consomem este nucleo nas camadas seguintes.
- Backup e restore sao de arquivo local. Copia externa, agendamento e
  retencao sao camada de operacao, ainda nao aqui.
- Sessao e aprovacao usam relogio injetavel nos testes, em producao o
  relogio e o do sistema.
- Bootstrap do primeiro tenant e do primeiro usuario sao as unicas
  acoes sensiveis sem sessao, uma vez cada, sob a trava declarada de
  transacao imediata, porque ainda nao existe usuario para autenticar.
  Todas as outras acoes sensiveis listadas, criar tenant e listar
  usuarios incluidas, exigem token de sessao valido dentro do teto de
  24 horas.
- Restore exige sessao valida gravada no arquivo de backup ou a
  credencial owner gravada nele para recuperacao. Backup sem sessao
  valida nem credencial owner nao restaura por esta funcao, limite
  declarado em vez de contorno silencioso. Backup sem senha e copia
  SQLite legivel protegida por permissao 0600, quem quer sigilo usa
  `senha_backup`.
- CI remoto nao provado por execucao local, como dito no item 15.
- Icone PWA padrao e SVG embutido gerado dos tokens. Arquivo de marca em
  PNG, telas e front ficam para a camada de front, com blueprint e imagem
  primeiro.
