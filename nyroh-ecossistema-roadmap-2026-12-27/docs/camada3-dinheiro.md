# Camada 3, dinheiro: placar, health, retenção e cobrança

Itens 11, 12 e 13 do roadmap Nyroh de 18 itens, 27/12/2026.
Código em `src/nyroh_core/dinheiro.py`, testes em `tests/test_dinheiro.py`.
Somente biblioteca padrão do Python. Dinheiro sempre em centavos inteiros.
Percentuais em basis points: 100 bps é 1%, 10000 bps é 100%.

Preço é amarrado à fonte única viva (`fonte_supervisor.FonteUnica`,
importada por `dinheiro.py`): a fonte oficial é resolvida a cada uso,
sem retrato tirado na importação do módulo. O registro padrão é único
e persistido no módulo: `fonte_padrao()` e `registro_fonte_padrao()`
devolvem sempre o mesmo objeto, publicar a v2 nele, direto ou por
`publicar_fonte_padrao(fonte)`, propaga na hora para todo uso padrão
seguinte. `registro_fonte_padrao_para_dict()` serializa as versões
para persistir e `restaurar_registro_fonte_padrao(dados)` restaura sem
rebaixar versão, sem reescrever versão publicada e com repetição
idempotente. Só entra a oferta de 100000 centavos ou o downsell de
38000 centavos da fonte oficial vigente, ou valor fora da fonte com
exceção aprovada registrada, de uso único e com validade, aprovada
só por owner: `AprovadorPrecoValidado` nasce e age com a permissão
`aprovar_excecao`, a mesma de `nucleo.aprovar_excecao_preco`, volta
8, item 13. Admin não nasce aprovador de preço nem aprova exceção,
`aprovador_papel` diferente de owner recusa. Fonte
diferente da oficial é fabricada para este módulo e só entra publicada
em `FonteRegistry`, com hash esperado opcional. Taxa de provedor, alíquota de imposto e percentual de
reserva entram por configuração de quem chama, porque taxa real depende do
provedor contratado e alíquota real depende do regime fiscal confirmado
com o contador. Padrão sem configuração é zero, para nada ser inventado.

## Item 11. Placar único de dinheiro

Uma fonte só, `PlacarUnico`, alimentada por `RegistroPlacar`. Cada registro
carrega cliente, nicho, canal, período, meta, realizado, gargalo, decisão,
dono e prazo. Linha sem gargalo, decisão, dono ou prazo não entra, porque
número sem dono e sem decisão não move dinheiro.

Leituras disponíveis:

- `resumo()` com filtros opcionais de cliente, nicho, canal e período.
- `agrupar_por("cliente" | "nicho" | "canal" | "periodo")`, pior
  atingimento primeiro.
- `filtrar(...)` para os registros crus. Período casa por sobreposição.
- `alertas(hoje)` para linha abaixo da meta com prazo vencido.

Cada linha agregada (`LinhaPlacar`) traz meta, realizado, falta, excedente,
atingimento em bps, status (`meta_atingida`, `atencao` a partir de 80%,
`critico` abaixo disso, `sem_meta`), gargalo principal, decisão prioritária,
dono e prazo mais próximo. O gargalo principal é o da linha que mais falta
para a meta, e decisão e dono vêm dessa mesma linha, para a conversa ser
sobre o maior buraco, não sobre média.

`Periodo.mes(ano, mes)` monta o período mensal fechado.

Dedup e idempotência: uma linha por chave natural (cliente, nicho, canal
e período) e um uso por `registro_id`, a chave de idempotência opcional de
quem alimenta, por exemplo o id do evento que gerou a linha. Repetir
`adicionar()` com o mesmo registro, retry ou webhook repetido, devolve a
linha já gravada sem dobrar meta nem realizado. Mesma identidade com
conteúdo diferente levanta `RegistroDuplicado` e não altera o placar.
Correção e atualização do realizado no período entram pelo caminho
explícito `atualizar(registro)`, que substitui a linha da mesma chave
natural sem dobrar, e recusa reusar `registro_id` de outra linha.

Serialização do placar: `PlacarUnico.to_dict()` e
`PlacarUnico.from_dict(dados)`, e o mesmo par em `Periodo`,
`RegistroPlacar` e `LinhaPlacar`, só com tipos prontos para JSON. A
restauração relê cada registro por `adicionar()`, então repetição
idêntica não dobra e conteúdo diferente na mesma identidade levanta
`RegistroDuplicado`. Chave faltante, chave desconhecida e tipo errado
recusam.

## Item 12. Health, retenção, churn e coorte

Health com subscores (`SubscoresHealth`, cada um de 0 a 100): resultado,
uso, relacionamento, pagamento e suporte. Pesos são configuráveis em
`PesosHealth`, padrão resultado 35, uso 20, relacionamento 20, pagamento
15, suporte 10, e validados na construção: cada peso é inteiro de 0 a 100,
sem float, sem bool e sem texto, e a soma fecha exatamente 100. Peso zero
desliga um subscore da conta. Configuração vinda de arquivo ou de tela
entra por `PesosHealth.de_dict(mapa)` ou direto em
`calcular_health(subscores, pesos=mapa)`, recusando chave faltante, chave
desconhecida e valor fora do formato. `score_anterior`, quando informado,
também é inteiro de 0 a 100. `calcular_health` devolve score ponderado,
faixa (`saudavel` a partir de 75, `atencao` a partir de 50, `risco` a
partir de 25, `critico` abaixo), subscore mais fraco, ação recomendada
para esse ponto e tendência contra o score anterior, quando informado.

Retenção é máquina de estados (`MaquinaRetencao`), com histórico completo
de cada transição, motivo, dono e data:

- `onboarding` vai para `ativo`, `em_risco` ou `churn`.
- `ativo` vai para `em_risco`, `pausado` ou `churn`.
- `em_risco` vai para `recuperacao`, `ativo`, `pausado` ou `churn`.
- `recuperacao` vai para `ativo`, `em_risco`, `pausado` ou `churn`.
- `pausado` vai para `ativo`, `em_risco` ou `churn`.
- `churn` só vai para `reativado`, e `reativado` volta ao ciclo.

Transição fora do mapa levanta `TransicaoInvalida`. Churn exige motivo da
taxonomia fechada (`TaxonomiaChurn`): preço, sem resultado, atendimento,
concorrente, expectativa, inadimplência, sem verba, fechou empresa e outro.
Cada motivo tem categoria: evitável, inevitável (sem verba, fechou empresa)
ou indefinido (outro). `contar_churn` conta por motivo e por categoria,
para separar o que a operação causou do que o contexto causou.

Coorte mensal com `analisar_coortes(registros, ate)`: agrupa por mês de
entrada e devolve, para cada idade em meses, retidos, total, taxa de
retenção e taxa de churn em bps. Cliente que sai no mês X não conta como
retido no mês X. Idade 0 é o mês de entrada.

Serialização da retenção: `MaquinaRetencao.to_dict()` e
`MaquinaRetencao.from_dict(dados)`, e o mesmo par em
`TransicaoRetencao`, `SubscoresHealth`, `PesosHealth`,
`HealthResultado`, `RegistroCoorte` e `PontoCoorte`. A restauração
confere a cadeia do histórico desde o estado inicial, o mapa de
transições, a regra do churn, o estado final e o motivo de churn.
Histórico quebrado ou estado divergente recusa.

## Item 13. Cobrança e reconciliação

A cobrança nasce da oferta vigente: `Cobranca.criar_de_oferta` lê
`OfertaVigente` (nome, valor, vigência, ciclo, fonte, registro, hash
esperado, exceção), recusa oferta fora de vigência na data de emissão e
grava o retrato de nome, valor, origem do preço, versão e hash da
fonte. O retrato é imutável: valor, cliente, oferta, emissão, método,
configuração, fonte, versão, hash, origem do preço e exceção não mudam
depois da construção, nem por atribuição direta, que levanta
`AttributeError`. Estado, vencimento, nota, pagamentos e histórico só
mudam pelos métodos da máquina de estados, e `pagamentos` e
`historico` são tuplas. Mudança posterior de fonte ou de oferta não
altera cobrança já emitida.

Preço amarrado à fonte viva: sem `fonte` e sem `registro_fonte`,
`OfertaVigente`, `Cobranca` e `precos_permitidos()` resolvem a fonte
oficial na hora de cada uso, sem retrato da importação nem da
construção da oferta. O registro padrão é um só, persistido no
módulo: publicar a v2 em `fonte_padrao()` propaga para a leitura
seguinte de todo uso padrão, e cobrança antiga continua no valor
gravado. O registro padrão serializa com
`registro_fonte_padrao_para_dict()` e restaura com
`restaurar_registro_fonte_padrao(dados)`, por exemplo depois de
reiniciar o processo, sem rebaixar versão nem reescrever versão já
publicada com outro conteúdo. Só passam a oferta de 100000 centavos (`preco_origem`
igual a `oferta_fonte`) e o downsell de 38000 centavos
(`downsell_fonte`) da fonte resolvida.

Fonte fabricada: `FonteUnica` diferente da oficial, passada solta, não
manda em preço e levanta `PrecoNaoPermitido` em `precos_permitidos`,
`OfertaVigente` e `Cobranca`. Fonte fora da oficial só entra publicada
em `registro_fonte` (`FonteRegistry`), na versão declarada e com o
mesmo hash da versão registrada. Sem `fonte`, o registro manda pela
versão atual dele. `hash_esperado` é opcional e, quando informado,
precisa bater com o hash da fonte resolvida. Fonte igual à oficial,
mesmo hash, passa sem registro. Preço da fonte antiga não passa na
fonte nova sem exceção.

Exceção de preço: valor fora da fonte só entra com aprovação
registrada. Nome de aprovador escrito numa `ExcecaoPrecoAprovada`
solta não aprova nada: aprovador inventado, sem aprovação registrada,
levanta `PrecoNaoPermitido` na oferta e na cobrança. A aprovação nasce
registrada, pela sessão do aprovador, `SessaoAprovacaoPreco(nome)`
com `aprovar(...)`, pelo registro `RegistroAprovacoesPreco` com
`registrar(...)`, ou pelo atalho `registrar_aprovacao_preco(...)` no
registro padrão único. Registrar emite o `aprovacao_id`, grava valor
exato, `aprovado_por` nomeando a pessoa, nunca rótulo genérico como
admin ou sistema, motivo, `data_aprovacao` não futura, `valida_ate`
obrigatória e `cliente_id` quando informado, e devolve a exceção
amarrada ao registro. A exceção é de uso único persistido: criar a
oferta não consome, a primeira cobrança que a usa consome e grava o
uso no registro e no índice do processo, dentro da validade e só para
o cliente amarrado. Segunda cobrança com a mesma exceção, clone
serializado feito antes ou depois do uso, cópia profunda, clone com
a marca de uso apagada do dict e clone adulterado com o mesmo
`aprovacao_id` levantam `PrecoNaoPermitido` sem reusar. Uso antes da
aprovação e uso depois da validade também levantam sem consumir.
Fica gravada na cobrança com `preco_origem` igual a
`excecao_aprovada`, com `aprovacao_id` e a marca de uso. O registro
persiste com `to_dict()` e `from_dict(dados)`, e o registro padrão
restaura com `restaurar_registro_aprovacoes_padrao(dados)`, sempre
mesclando sem ressuscitar aprovação já usada, mesmo com retrato
anterior ao consumo.

Máquina de estados (`EstadoCobranca`): `criada`, `aguardando_pagamento`,
`parcialmente_paga`, `paga`, `vencida`, `em_cobranca`, `inadimplente`,
`renegociada`, `cancelada`, `estornada`. O mapa completo está em
`TRANSICOES_COBRANCA` e todo movimento entra no histórico com data e motivo.

Pagamento (`registrar_pagamento`) aceita Pix, cartão e boleto, total ou
parcial, em qualquer estado de cobrança aberta, inclusive vencida e
inadimplente. Identificador externo repetido levanta `PagamentoDuplicado`,
para webhook repetido não contar duas vezes. Pagamento acima do valor quita
e o excedente fica como crédito do cliente em `excedente_centavos`.

Taxa por método em `ConfigCobranca.taxas`, percentual em bps mais fixo em
centavos, por método. Cada pagamento guarda taxa e líquido.

Emissão em `emitir(data)`: `criada` e `renegociada` emitem para
`aguardando_pagamento` e gravam `emitida_em`. Cobrança criada e vencida
sem emissão, já andando pela régua em `vencida`, `em_cobranca` ou
`inadimplente`, emite normalmente do mesmo jeito. Cobrança já emitida
não reemite. Depois da emissão tardia, a régua volta a andar na próxima
atualização por data.

Régua de vencimento em `atualizar_por_data(hoje)`: passou do vencimento vira
`vencida`, depois de `dias_para_regua` (padrão 3) vira `em_cobranca`, depois
de `dias_para_inadimplente` (padrão 15) vira `inadimplente`, andando passo
a passo para o histórico contar a história toda. A régua anda de qualquer
estado aberto, inclusive `criada` vencida sem emissão registrada, que vai
para `vencida` e segue a régua em vez de travar em `criada`, e
`renegociada` vencida de novo. Nunca regride estado. `renegociar` troca o
vencimento e volta para emissão. `cancelar` só sem pagamento. Com pagamento,
o caminho é `estornar`.

Nota, imposto e reserva:

- Ao quitar, com `emitir_nota_ao_quitar` ligado, a nota fica
  `pendente_emissao`. `marcar_nota_emitida(numero)` fecha com o número real.
  Estorno com nota emitida marca a nota como `a_cancelar`.
- `provisoes()` faz a conta do recebido: imposto pela alíquota configurada
  sobre o bruto recebido até o valor da cobrança, reserva pelo percentual
  configurado sobre o líquido depois de taxa e imposto, e o disponível
  final. Parcial provisiona proporcional ao recebido.

Serialização da cobrança: `Cobranca.to_dict()` e
`Cobranca.from_dict(dados, registro_aprovacoes=None)`, e o mesmo par
em `OfertaVigente`, `ExcecaoPrecoAprovada`, `RegistroAprovacoesPreco`,
`ConfigCobranca`, `TaxaMetodo`, `Pagamento`,
`HistoricoCobranca`, `Provisoes`, `LancamentoExtrato`, `Divergencia` e
`ResultadoReconciliacao`, só com tipos prontos para JSON. Restauração
não é emissão nova: não consome exceção de novo e não reconfere o
preço contra a fonte oficial de hoje. Ela confere a prova gravada, hash
da fonte batendo com a fonte serializada, versão, origem do preço,
exceção de uso único já marcada nesta cobrança, histórico encadeado
desde `criada` até o estado gravado, pagamentos sem identificador
repetido e nota coerente. Retrato adulterado recusa. Cobrança
restaurada grava o uso da aprovação no registro e no índice do
processo, então a exceção restaurada e qualquer clone serializado
dela continuam queimados para cobrança nova, mesmo com a marca de
uso apagada do dict. Exceção restaurada sem `aprovacao_id`, ou com id
desconhecido, continua barrada por não ter aprovação registrada. Em `OfertaVigente`,
fonte nula no dict significa fonte oficial viva na restauração, e
fonte fora da oficial só restaura com `registro_fonte` informado.

Reconciliação com `reconciliar(cobrancas, extrato)`: casa pagamento e linha
de extrato pelo identificador externo, conferindo valor bruto e método.
Devolve conciliados, divergências nomeadas (campo, esperado, encontrado),
pagamentos faltantes no extrato e linhas do extrato desconhecidas.
`fechou` só é verdadeiro quando não sobra nada dos três lados. Extrato com
identificador duplicado e mesmo pagamento em duas cobranças são recusados.

## Exemplo mínimo

```python
from datetime import date
from nyroh_core.dinheiro import (
    Cobranca, ConfigCobranca, MetodoPagamento, OfertaVigente, TaxaMetodo,
)

oferta = OfertaVigente("assinatura nyroh", 100_000, date(2026, 12, 1))
config = ConfigCobranca(
    taxas={MetodoPagamento.PIX: TaxaMetodo(bps=99)},
    aliquota_imposto_bps=600,
    reserva_bps=1000,
)
cobranca = Cobranca.criar_de_oferta(
    "cob-1", "cli-1", oferta, date(2027, 1, 1), date(2027, 1, 10),
    config=config,
)
cobranca.emitir(date(2027, 1, 1))
cobranca.registrar_pagamento("tx-1", 100_000, MetodoPagamento.PIX, date(2027, 1, 5))
print(cobranca.estado, cobranca.provisoes())
```

Os valores do exemplo são ilustrativos para mostrar a conta, não são taxa
nem alíquota confirmadas de provedor ou de regime fiscal.

## Limites honestos

- Sem integração real: nenhum Pix é gerado, nenhum cartão é cobrado, nenhum
  boleto é emitido, nenhuma nota é emitida e nenhum banco é consultado aqui.
  Este módulo é a máquina de estados e a conta. Quem integrar pluga o
  provedor nas bordas: criar cobrança a partir da oferta, registrar o
  pagamento confirmado pelo provedor com o identificador externo dele e
  reconciliar contra o extrato dele.
- Sem persistência em banco: estado vive em memória e a serialização
  `to_dict` e `from_dict` é o formato de passagem, inclusive registro
  padrão da fonte e registro de aprovações. Quem chama grava esses
  dicts onde persistir e restaura na volta. Banco e auth são outra
  camada do roadmap.
- Taxa, imposto e reserva reais dependem de decisão e confirmação externa:
  provedor contratado, regime fiscal com contador e política de reserva.
  Sem configuração, a conta roda com zero e mostra zero, sem fingir.
- Health depende de subscores alimentados por quem mede resultado, uso,
  relacionamento, pagamento e suporte. O módulo calcula e aponta o ponto
  fraco, não inventa a medição.
- Exceção de preço é registro de aprovação, não prova de identidade:
  o módulo exige aprovação registrada pela sessão do aprovador ou pelo
  registro, aprovador nomeado, motivo, data não futura, validade,
  valor exato e uso único persistido, e grava tudo na cobrança.
  Autenticar quem abre a sessão do aprovador é decisão e integração
  fora deste módulo, sem auth aqui ninguém prova ser a pessoa nomeada.

## Como rodar os testes

```bash
cd ~/workspace/nyroh-ecossistema-roadmap-2026-12-27
python3 -m unittest tests.test_dinheiro -v
```
