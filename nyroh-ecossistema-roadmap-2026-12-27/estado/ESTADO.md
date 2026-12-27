# Estado da missão

Missão: ecossistema Nyroh, checklist de 18 itens.
Supervisor: Kael.
Abertura: 27/12/2026.
Teto: 3 voltas de correção por camada, sem loop infinito.
Decisões reservadas a Thomas: gasto, envio externo, apagar legado, fechar negócio, conta e credencial real, front oficial.

## Frentes em execução
- Camada 1: fonte única, supervisor mecânico e cérebros.
- Camada 2: onboarding, social, SEO GEO, tráfego, CRM, WhatsApp e suporte.
- Camada 3: placar, retenção e cobrança.
- Camada 4: banco e auth, CI, autocriação, poda e núcleo base.

## Checkpoint
Roadmap e blueprint gravados. Especialistas executando em arquivos separados. Próximo passo: integrar, rodar suíte completa e chamar auditor diferente.

## Checkpoint integração
Quatro camadas entregues. CI local verde com 91 testes, compileall e manifesto de todos os arquivos. Auditor diferente acionado. Nenhuma integração real, gasto, envio, apagar ou fechamento executado.

## Checkpoint correção auditoria 1
Furos internos corrigidos em quatro frentes, SLA alinhado entre fonte e entrega, integração persistente comum criada. CI local verde com 152 testes. Reauditoria independente acionada.

## Checkpoint volta 2
Sessão, fonte viva, estado com conflito, serialização, dedup e cobertura corrigidos. CI local verde com 191 testes, cobertura por módulo entre 88,2% e 100%, manifesto de 25 arquivos. Auditoria final acionada.

## Fechamento volta 3
Auditor diferente: 1 sim, 17 parcial, 0 não, teto estourado. CI local verde com 223 testes. Matriz em estado/MATRIZ.md. Parado aguardando decisão de Thomas sobre volta 4 ou integração real. Nada gasto, enviado, apagado ou fechado.

## Checkpoint volta 6, mecanismo seguro
Schema 6 no nucleo: clientes e vinculos, excecao de preco owner-only,
trava de login, indice vigente unico no banco, pecas instaladas da
autocriacao com sandbox executavel. Fonte so governa selada no registro
canonico, banco canonico por `NYROH_NUCLEO_CAMINHO`, cobranca exige ator
validado por sessao e SLA de suporte conta em horario comercial, seg a
sab das 8h as 18h.

## Checkpoint integrador volta 7, 27/12/2026
Testes antigos migrados para as APIs seguras da volta 6 sem afrouxar
assercao: `test_dinheiro` e `test_entrega` com fixture de banco
canonico temporario, fonte selada publicada com sessao owner, ator
validado e SLA comercial. `Pauta` e as demais classes de dominio sem
serializacao ganharam `to_dict` e `from_dict`, fechando a persistencia
da volta 5. Documento da camada 4 atualizado para schema 6. Piso de
cobertura do CI local subido de 65 para 85 por cento por modulo.

Prova executada nesta volta: `python3 scripts/ci_local.py` verde,
297 testes, cobertura por modulo de 85,1% a 95,7% com piso de 85%,
conferencia de SLA nos documentos ok, 13 sondas do nucleo ok,
manifesto de 32 arquivos com SHA-256, `CI LOCAL OK`.

Limite honesto: nenhum auditor independente novo rodou nesta volta de
integracao, o veredito continua sendo o da volta 3 ate nova auditoria.
CI local verde nao prova CI remoto, o workflow
`.github/workflows/ci.yml` esta presente e chama o mesmo script, sem
execucao no GitHub afirmada. Integracao real, conta, credencial, gasto,
envio, apagar legado, front oficial, deploy e cliente real continuam
externos, nomeados em `estado/MATRIZ.md`. Nada gasto, enviado, apagado
ou fechado.

## Checkpoint volta 8, correcao do auditor, 27/12/2026
Auditor diferente sobre a volta 7: 13 sim, 4 parcial, 1 nao.
Correcoes internas executadas nos itens apontados: 16 sandbox
bubblewrap real provada por sonda, sem rede, raiz minima somente
leitura, escrita so no tmpfs, limites de recurso, member so executa
dentro dela e sem bwrap nada executa, fail closed; 13
AprovadorPrecoValidado owner-only com a permissao aprovar_excecao,
alinhado com nucleo.aprovar_excecao_preco; 1 fonte persistida
assinada pelo owner com HMAC derivado do segredo do servidor
NYROH_FONTE_SEGREDO e da credencial da sessao, carga confere e v2
forjada recusa, bootstrap canonico v1 exato e a unica versao sem
assinatura; 2 leitura governada do supervisor, missao, checkpoints,
painel e vigia, exige sessao interna, viewer fora; 14 consequencia
no catalogo de permissoes e acoes sensiveis, publicar_fonte e
aprovar_excecao so owner, executar_sandbox owner, admin e member.
Prova executada: python3 scripts/ci_local.py verde, 309 testes,
cobertura por modulo de 85,1% a 95,7% com piso de 85%, SLA nos
documentos ok, 17 sondas ok, manifesto de 33 arquivos, CI LOCAL OK.
Nenhum auditor independente novo rodou sobre a volta 8 ainda, o
veredito continua 13 sim, 4 parcial, 1 nao ate reauditoria. Externo:
segredo de producao, bwrap no host de producao e no CI remoto,
contas reais, deploy, front oficial, cliente real e apagar legado,
decisoes de Thomas nomeadas em estado/MATRIZ.md. Nada gasto,
enviado, apagado ou fechado.
