# Esqueleto agentes nivel mercado, Nyroh

Camada local sobre o ecossistema de 13 agentes. Script vigia o mecanico,
LLM so julgamento e qualidade, Thomas aprova gastar, enviar externo,
apagar e fechar negocio.

## Estado volta 29

Candidato provado independente do contexto benigno, diff de
explicacao da DP, janela de folha sem veto de benigno e regressao
Volta29 dos exemplos minimos da volta 28. Estado real parcial:
suite com 5 falhas de sobre-redacao, fuzz reconstruido com
vazamento restante em benigno colado mesclado e sobre-redacao
acima da meta, ecossistema com 177 testes e demo local ok. Sem
declarar 100%. Detalhe e parcial com dono em RELATORIO.md.

## Rodar
- Testes: `python3 -m unittest discover -s testes -v`
- Prova exemplo: `python3 app/demo.py`
- Front vivo local: `python3 app/servidor.py 8765`, abrir `http://127.0.0.1:8765`
- Estado exemplo: `front/estado-exemplo.json`, rotulado exemplo.

## O que tem
Observabilidade com trace e redacao, fila idempotente com lease e dead
letter, recuperacao e backup verificado, seguranca por papel e cliente,
aprovacao Thomas autenticada, uso unico amarrado a ator cliente detalhe e prazo, auditoria com cadeia de hash, avaliacao continua com
regressao, custo por tarefa script e LLM, memoria versionada com rollback,
caos de duplicidade e crash, adaptadores oficiais dry-run Meta Google
WhatsApp Cloud gateway CRM, front vivo local e autocriacao governada sem
autoaprovacao.

## Limite honesto
Local, dado exemplo, zero rede de integracao, zero segredo, zero cliente
real. Conta real, publicar, piloto, dinheiro e producao sao decisao
externa com dono Thomas. Sandbox de autocriacao roda em bubblewrap com
unshare-all, sem rede, /work em tmpfs de 16MiB com quota de disco e de
inodes, raiz tmpfs de 32MiB, candidato somente leitura, sistema python
somente leitura, die-with-parent, ambiente limpo e falha fechada se o
bwrap nao existir. AST sem dunder e audit hook sao defesa extra, nao a
fronteira. Fila, memoria, audit publico, custo, observabilidade,
avaliacao, backup, checkpoint e dashboard_state exigem token interno
autenticado. O servidor de exemplo emite token do sistema so dentro do
processo, em localhost, sobre o estado exemplo rotulado, sem dado real.
Ack e nack usam UPDATE guardado por status, token e prazo do lease, so
um vence em concorrencia. Adaptador bloqueia sem aprovacao Thomas tambem
nominal de dinheiro e destino, payment, invoice, billing, transaction,
transacao, remessa, deposito, credito, envio, creditar, depositar,
liquidar, quitar, cashout, recarga, destino, destinatario, favorecido,
beneficiario, account_number, iban, boleto, cartao, conta_bancaria e
agencia, inclusive em codificacao recursiva base64, base32, base85,
quoted-printable, bytes decimais, hex com ponto e base64 com ponto, com
limite de decodificacao que falha fechado. Rate limit local tem chave so
tenant e adaptador, nova instancia nao cria balde novo nem eleva o teto.
Redacao cobre redis com senha sem usuario, webhook generico, Zapier e
IFTTT /with/key/ no caminho, sig, signature e key em query, Google Chat
key, dict private, otp, pin, cvv, card_number e cpf, otp, pin, cvv e
codigo de verificacao em texto, prefixos pypi-, hf_, dckr_pat_, ntn_ e
sbp_, Twilio SK mais 32 hex, segredo AWS solto de 40 com igual, Mailgun
key mais 32 hex, e attrs x-trace-id, parent_trace e correlation_id e log
parent e span opacos so gravam hash ou redacao. Volta 5: adaptador tem
allowlist de schema por operacao dry-run e por adaptador, campo
desconhecido ou operacao fora da lista exige aprovacao Thomas amarrada
ao payload e aprovacao so prepara sem rede, decode cobre hex com
underscore, decimal com pipe, octal, binario e escape hex e octal, e
redacao cobre Telegram solto, cartao agrupado com Luhn, Twilio AC mais
32 hex, CPF pontuado solto e AWS de 40 alfanumerico com contexto ou
heuristica. Volta 6: texto livre do adaptador so passa com
vocabulario benigno conhecido, palavra fora do vocabulario, sinonimo
novo de dinheiro e plural, padrao codificado conhecido ou
desconhecido e campo fora da allowlist exigem aprovacao Thomas, com
decode de morse, caesar, atbash, hex com barra, parenteses e
colchete, decimal com dois pontos e barra, octal e binario com dois
pontos, escape unicode longo, base58, base64 com hifen e utf16 em
hex ou base64. Callback, token, sig, signature, cache, nota e
observacao sairam da allowlist, limite e pagina so inteiro dentro da
faixa, tipo de cada campo conferido e aprovacao de preparo e uso
unico consumida, sem queimar em rate limit. Redacao cobre cartao
agrupado com ponto, barra, underscore, mais, en dash e quebra de
linha, Amex irregular e 19 digitos com Luhn em qualquer separador,
inteiro de cartao e CPF, CPF continuo ou agrupado com espacos, en
dash e pontos com checksum, Telegram fullwidth e com espaco, Twilio
ac e sk em qualquer caixa e AWS de 40 minuscula com digito, maiuscula
com digito, underscore partindo 20 mais 20 e contexto longe. Volta 7:
adaptador remonta todos os valores do payload na ordem e confere as
variantes de decode por substring sensivel, acrostico de iniciais em
consulta, tags e filtros, frase composta venda fechada com preco,
total e desconto dividida entre campos, id A1Z26, A0Z25 e ascii
decimal concatenado, base64, hex e decimal fatiados em lista e entre
campos, base64 com prefixo ou sufixo colado, blocos de 4 invertidos,
hex com XOR e teclado deslocado consistente exigem aprovacao Thomas,
e benigno conhecido continua passando. Redacao de cartao e CPF aceita
qualquer simbolo como separador, incluindo asterisco, cerquilha, til,
arroba, porcento, e comercial, bullet, ponto medio, x, barra
invertida, apostrofo e igual, Telegram aceita segredo com ponto ou
barra, grupos com espaco, id partido e letra colada, Twilio aceita
espaco no prefixo, grupos com hifen, ponto, underscore e espaco e
letra colada, e AWS de 40 aceita grupos de 10 com hifen, ponto,
underscore e espaco, letra colada e total 41. Volta 8: consulta,
tags e filtros so aceitam frase e valor benigno enumerado exato,
nome, titulo e descricao idem, combinacao livre, acrostico de
segunda letra, anagrama sem vogal, intercalado com x, base64 com
filler ou ordem numerada e fragmento em campo par ou impar exigem
aprovacao Thomas. Campo so canonico sem alias, chave normalizada
para ordem canonica no preparo, duplicado em filtros so com valor
igual. Id so emitido pelo adaptador com issue_id, prefixo
conhecido do campo, hex aleatorio e checksum MAC, lista ordenada
sem duplicado, id inventado ou de plataforma externa exige
aprovacao. Numerico sem alias coexistindo, so limite mais pagina,
limite mais offset ou um campo so, valor enumerado, data
enumerada e uma so, booleano um so. Aprovacao de adaptador pelo
request_approval do adaptador, amarrada a adaptador, operacao,
ator, tenant e payload inteiro, aprovacao crua so do payload nao
serve e aprovacao so prepara sem rede. Redacao de cartao e CPF
aceita letra qualquer como separador, Telegram aceita espaco ou
ponto e virgula como separador, Twilio e AWS aceitam grupo com
dois pontos, pipe e tab, e segredo partido em dict ou list e
remontado na ordem, na ordem numerada e pulando filler benigno,
com as partes redigidas e o benigno ao lado preservado. Volta 9:
cartao e CPF aceitam separador palavra de 4, 5 ou mais letras,
Telegram e Twilio aceitam virgula como separador e Twilio aceita
quebra de linha, segredo partido em estrutura pula filler benigno
com digito turma2 e sala3, remonta entre chave e valores e AWS
partido com filler na primeira ou na ultima posicao nao deixa
grupo das pontas visivel, com todas as partes redigidas e filler
preservado. Adaptador com operacao lista e payload aninhado 2000
bloqueia limpo sem excecao, redact com aninhamento 2000 devolve
estrutura segura e verify_audit com detail JSON invalido retorna
falso, com dashboard mostrando auditoria nao integra. Custo devolve resumo so
do tenant gravado, teto vive em politica persistida e assinada no banco,
so Thomas autenticado altera a politica e construtor so baixa teto,
nunca eleva. Cada linha de custo entra em cadeia assinada com cabeca
ancora e registro externo, record e summary verificam antes, apagar
costs nao libera teto e teto de tarefa e por tenant e tarefa.
Volta 19: segredo real adjacente a numero quase
igual sem Luhn ou checksum, CPF, cartao e Amex agrupado e
continuo, nao vaza grupo nem come o sem prova em texto,
dict, lista, chave, folhas de grupo e log, por particao em
blocos completos de 11 ou de 13 a 19 digitos na segmentacao,
na subsequencia de folhas, na janela de corrida longa e na
corrida explicada para Telegram e AWS40. Agrupado de 19
digitos segue a regra do continuo: prefixo de 16 com Luhn
em 19 sem Luhn do todo fica inteiro, 19 com Luhn do todo
redige inteiro sem cauda, adjacente a segredo de 16 e a
quase igual de 19 tambem. Volta 20: mistura agrupada de
comprimentos diferentes, segredo e quase igual de 11 e de
13 a 19 digitos, nao vaza nem come grupo em texto, dict,
lista, chave, folhas e log, porque a forma canonica do
agrupamento, CPF 3-3-3-2, Amex 4-6-5 e grupos de 4 com
cauda, manda na qualidade da particao antes de mesmo
tamanho. CPF valido colado sem separador, nos dois
sentidos, continuo, agrupado, com cauda colada e com
benigno curto sala8282 ou turma2026, redige so o CPF e o
segredo provado vizinho, por particao da corrida inteira
com checksum identificando a fronteira, tambem em folha
partida na fronteira colada. Folha alternativa 7 mais 7
e 8 mais 8 sem prova ao lado de segredo fica inteira, a
provada redige. Volta 21: CPF partido em folha fora da
fronteira colado no quase igual, folha alternativa
assimetrica ao lado de segredo agrupado sem vazamento nem
sobre-redacao e CPF colado entre quase iguais e benigno
curto dos lados fecham pela particao exata da sequencia
inteira em blocos completos mais bloco benigno curto
obrigatorio, no texto e no segmento de folhas de valor,
chave e misto, com render parcial na folha da fronteira e
folha sem prova protegida da redacao sozinha. DP com
tamanho do bloco anterior e estrutura explicada fora da
remontagem generica dao performance razoavel em
sequencia longa.
Volta 22: folha alternativa em 2 e 3 partes com numeros
frescos ao lado de segredo agrupado e partido, em texto,
dict, lista, chave, aninhado e log gravado e relido, fecha
pela forma da folha alinhada, fronteira alinhada, quase
igual adjacente do mesmo tamanho e marca so em bloco
provado, sem particao espuria que rouba folha do vizinho
e fecha Luhn por acaso. CPF colado em quase igual de 17 e
18 digitos, continuo, agrupado e com fronteira de folha
cortando os dois numeros, redige so o CPF. Benigno curto
fora da lista conhecida, caixa7419, lote8842, setor317 e
mesa42, e bloco benigno da particao exata em texto e em
folha, tambem colado no CPF e depois de numero completo,
sem sobre-redacao e sem salvar segredo com palavra
separadora. Folha alternativa repetida em lista, texto e
dict fica na particao exata, fora da remontagem generica.
Volta 23: repetido alem de 51 em lista, dict e texto, folha
alternativa 3 mais 3 de 19 digitos, comprimentos cruzados,
inteiro curto em folha propria e entre numeros completos,
benigno com dois pontos colado no CPF, benigno fora da lista
ao lado de quase igual separado e texto longo sem recursao
fecham pela particao exata iterativa, com soma prefixada,
estado colapsado e janela longa indexada. Forma identica no
texto, cauda curta depois de agrupado de 16 e benigno colado
direto no continuo sem prova, continua ambigua nomeada no
relatorio, sem declarar fechamento onde a forma nao distingue.
Volta 24: segredo identico repetido em lista, texto, dict e
folha alternativa nao vaza, benigno separado de 5 ou 6 digitos
nao salva o segredo vizinho, colado continuo cruzado sem
separador nao deixa grupo do segredo e agrupado de 16 mais
cauda curta falha fechado preservando a cauda quando o todo
nao fecha Luhn. Parcial honesto nomeado no relatorio: gemeo
quase igual agrupado de 17 a 19 isolado ou adjacente pode ser
sobre-redigido no prefixo de 16, corrida continua ambigua pode
sair inteira redigida comendo o quase igual, cauda de 1 a 3
some quando o todo fecha Luhn e benigno colado direto no
continuo ainda pode ser comido em corte ambiguo. Sem declarar
100%, quem decide e o auditor diferente.
Volta 25: contexto benigno nao desliga a redacao do vizinho.
Palavra comum antes de agrupado de 15, 17, 18 e 19, benigno
de 1 a 15 digitos separado ou colado dos dois lados, benigno
colado no quase igual continuo antes do segredo seguinte e
segredo partido em dict com chaves numericas fecham na causa
por span benigno generico opcional na particao, palavra
separada por espaco sem credito de corte colado, benigno
longo inteiro opcional, unidade continua provada sem corte
que rouba cabeca ou cauda, benigno interno conhecido sem ser
engolido por bloco de numero e ordem numerada exata de chave
numerica com autoridade sobre forma acidental da ordem do
documento. Sonda estrita propria sem vazamento de grupo de 4
ou mais digitos nas formas medidas, suite da camada com 111
testes, ecossistema com 177 testes e demo local ok. Parcial
honesto nomeado no relatorio: sobre-redacao de benigno colado
e de quase igual continua, gemeo agrupado de 17 a 19 com
prefixo de 16 provado, corrida continua ambigua, cauda curta
quando o todo fecha Luhn e benigno colado em continuo
completo provado com resto provado falham fechado sem vazar.
Sem declarar 100%, quem decide e o auditor diferente.
Observabilidade grava tenant em trace, log e metrica, summary e trace
com tenant so veem o proprio tenant e global so operador, thomas ou
auditor com token global. Sandbox de autocriacao aceita no maximo 20
casos por teste, excesso recusa sem rodar. Checkpoint e backup recusam
symlink e backup trocado nao confere com o manifesto. Segredo previsivel,
em sequencia, teclado ou frase conhecida, e recusado.

## Fronteira da ancora externa
Audit, memoria e custo tem ancora assinada dentro do banco e registro
externo assinado por db_id em audit-anchor-registry.jsonl,
memory-anchor-registry.jsonl e cost-anchor-registry.jsonl, gravado no
diretorio do banco e em ~/.local/share/nyroh. Banco novo registra
genesis assinada nos tres registros. Arquivo preexistente sem genesis
nao se legitima na abertura, apagar audit, head, ancora e meta.db_id e
reabrir nao cunha db_id novo, append de auditoria exige genesis no
registro e verify_audit exige genesis, nao so qualquer entrada. Sem
registro externo valido para o db_id, verify_audit retorna falso e
leitura de memoria e custo levantam erro, falha fechada, mesmo apagando
os dados e relocando para HOME novo. Backup exige genesis previa e
grava sidecar .anchors.jsonl assinado com genesis e cabecas dos tres,
restore sem sidecar recusa sem tocar o destino e restore com sidecar
carrega esse registro para o destino e para o HOME, conferindo
assinatura, genesis e db_id antes de tocar o destino. Fronteira honesta: o registro
externo precisa viver fora do alcance de quem apaga o banco. Quem
controla o host inteiro e trunca os dois registros ate a genesis ao
mesmo tempo em que apaga os dados nao e detectado por nenhum esquema
so local. Producao precisa de ancora fora do host, decisao externa com
dono Thomas, junto com conta real, credencial em cofre, publicar,
piloto, dinheiro e homologacao humana.

## Volta 26, estado honesto

Item 1 ganhou fase de candidato provado independente do contexto
benigno, em texto e em folhas de estrutura, com particao canonica exata
preservando quase igual onde a fronteira e provavel e uniao dentro da
margem falhando fechada onde a sobreposicao e ambigua. Fuzz amplo com
semente 260126 e 9800 casos mediu vazamento 0 nas formas geradas e
sobre-redacao alta contada separada por familia no RELATORIO.md. Suite da
camada tem 112 testes com 18 falhas restantes do item 1, ecossistema tem
177 testes passando e demo local exemplo roda. Parcial nao e pronto e o
construtor nao declara 100%. Quem decide e o auditor diferente. Conta
real, credencial oficial em cofre, publicar, piloto cliente real,
dinheiro, producao, homologacao humana e ancora fora do host seguem
decisao externa com dono Thomas.

Volta 27: bloco embutido com marshal e wrapper que mascarava excecao
foram apagados sem executar o bloco, e as 11 funcoes de redacao foram
reescritas em fonte legivel. Estado real: suite da camada com 112
testes e 5 falhas de sobre-redacao no item 1, fuzz proprio semente
270127 com vazamento restante nomeado no RELATORIO.md, ecossistema
com 177 testes passando e demo local rodando. Parcial do item 1 tem
dono construtor na proxima volta, auditor diferente decide, sem
declarar 100%. Decisoes externas seguem com Thomas.


Volta 28: candidato provado independente do contexto benigno, span
benigno sem veto, guarda fraca de particao alternativa ou so de
quase igual e sobreposicao ambigua falhando fechada. Suite da camada
verde inteira com 112 testes e 0 falhas em 204,002 segundos,
ecossistema com 177 testes passando e demo local rodando. Fuzz
proprio semente 281221, gramatica mais dura declarada no
RELATORIO.md, 9800 casos: vazamento total 184 e sobre-redacao 3342,
meta de vazamento zero e sobre-redacao menor que 1504 nao atingida.
Parcial nomeado com dono construtor: vazamento restante nos blocos
A, B, C, E e F, graves de benigno colado em continuo, sobre-redacao
alta e performance de agrupado x1000. Sem declarar 100%, quem decide
e o auditor diferente. Decisoes externas seguem com Thomas: conta
real, credencial oficial em cofre, publicar, piloto cliente real,
dinheiro, producao, homologacao humana e ancora fora do host.
