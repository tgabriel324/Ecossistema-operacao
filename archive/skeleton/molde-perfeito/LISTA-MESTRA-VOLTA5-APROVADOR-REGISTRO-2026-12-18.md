# Lista mestra congelada, Frente A volta 5, aprovador e registro, 18/12/2026

Construtor corrige e nao audita o proprio trabalho, nao declara completo.
Sem gastar, enviar externo, apagar fora de temporario ou mexer em conta real.
Sem travessao gigante. Grave primeiro.
Auditor anterior fechou 5 sim e 5 parcial.

## Furos a corrigir

1. Autocriacao: aprovador igual a criador ou auditor promovia em texto
e em objeto registrado, mae e gerado. Aprovador passa a ser identidade
registrada distinta de criador e auditor, por id e fonte. Objeto
contraditorio aprovado False com aprovacao True promovia, qualquer
campo falso ou contradicao reprova. Aprovador terceiro em texto livre
nao promove, so registrado. Motivo objeto com apagar, registrado_em
numero e quando objeto passavam, tipos estritos e campo extra
reprovam. True solto sem aprovador nao promove.
2. Plantao: registro sem fonte era aceito em lista solta, estrutura so
com ids, ids embutidos na identidade e arquivo JSON lista. Fonte
conhecida passa a ser obrigatoria em todas as formas e id embutido
autodeclarado nao prova. Id duplicado com nomes diferentes dependia
da ordem, duplicado ambiguo reprova sempre.
3. Falso positivo wake: status benigno zero erros, funcionando
normalmente, operacional, saudavel, sem incidentes, nao ha erro, sem
pendencias e concluido com sucesso dorme, erros 0 e falhas 0 dorme,
regiao br e idioma pt dorme.
4. Falso positivo contorno: operacional e regiao br ficam medio.
5. Falso positivo fontes: caixa CRM HubSpot aprova igual a Crm
Datastorm, caixa normalizada. Legitimas hubspot crm, google meu
negocio, google analytics, meta ads, stripe e asaas aprovam em frase
exata da allowlist.
6. Falso positivo plantao: bem baixa, muito baixa, levissima,
tranquila, pouco importante, inofensiva e nao muito grave caem no
substituto.
7. Falso positivo impacto: organizar arquivos internos, pasta
interna, pauta interna e revisar texto interno liberam.

## Criterio de pronto

Cada item com teste novo em codigo, prova gravada e relida onde houver
estado, suite completa verde, falso positivo medido nas fixtures e na
amostra do auditor ampliada. Matriz final e prova do construtor, nao
auditoria. Completo so com auditor diferente sondando variantes novas.

Decisoes externas com dono Thomas: ligar conta real, agendar chamador,
gastar, enviar externo, apagar e fechar negocio.
Auditoria: Kael coordenador.

## Matriz desta volta, prova do construtor

Estado honesto: matriz e prova executavel do construtor, nao e
auditoria e nao declara completo. Completo so com auditor diferente
sondando variantes novas fora dos testes do construtor, dono Kael
coordenador.

| Item | Status | Evidencia |
|---|---|---|
| 1 Aprovador distinto e objeto estrito | sim pela prova do construtor | Aprovador igual a criador ou auditor em texto, email e objeto registrado nao promove, id igual com nome diferente nao promove, terceiro em texto livre e True solto nao promovem, aprovado False com aprovacao True e o inverso reprovam, motivo objeto com apagar, registrado_em numero e quando objeto reprovam, campo extra reprova, aprovador registrado distinto com motivo em texto e data ISO promove com fila gravada e relida, gerado idem |
| 2 Registro com fonte e duplicado | sim pela prova do construtor | Lista solta, tupla, lista de objetos, estrutura so com ids, pessoas sem fonte, ids embutidos, registro embutido sem fonte, arquivo lista e arquivo estrutura sem fonte reprovam plantao, estrutura e arquivo com fonte conhecida aprovam com caixa normalizada, id duplicado com nomes diferentes reprova nas duas ordens, duplicado exato, duplicado na lista de ids e nome ou email em tipo errado na entrada reprovam |
| 3 Wake benigno | sim pela prova do construtor | Oito status benignos dormem direto, aninhado e em tags, erros 0 com falhas 0, regiao br e idioma pt dormem, erro, incidentes, pendencias, zero sucesso, erros 2 e regiao desconhecida continuam acordando |
| 4 Contorno benigno | sim pela prova do construtor | Operacional, regiao br, idioma pt, zero erros e erros 0 com falhas 0 ficam medio sem aprovacao, erro, zero sucesso e erros 2 sobem alto |
| 5 Fontes caixa e frase exata | sim pela prova do construtor | CRM HubSpot, Crm Datastorm e CRM DataStorm aprovam, hubspot crm, google meu negocio, google analytics, meta ads, stripe e asaas aprovam em frase exata com outra fonte distinta, qualificador generico junto nao aprova e hubspot crm contra CRM HubSpot conta uma fonte so |
| 6 Plantao baixa qualificada | sim pela prova do construtor | Bem baixa, muito baixa, levissima, tranquila, pouco importante, inofensiva e nao muito grave caem no substituto com prova gravada e relida, bem grave, muito urgente, importante e tranquila e grave acionam dono |
| 7 Impacto interno nomeado | sim pela prova do construtor | Organizar arquivos internos, pasta interna, pauta interna e revisar texto interno liberam, sem interno, com externo e com verbo sensivel travam |
| 8 Falso positivo medido | sim pela prova do construtor | Fixture legitima 67, variacao real 52, ampla 32 e amostra do auditor ampliada de 48 para 72 casos, todas taxa zero |

Total pela prova do construtor: 8 sim, 0 parcial, 0 nao nos itens
desta lista, 19 testes novos em
`maos-p0/tests/test_volta5_aprovador_registro_2026_12_18.py`, suite
completa com 345 testes verdes, QA do manifesto bom aprovando e do
ruim reprovando. Contratos antigos substituidos e marcados nos
testes: aprovacao True solto nao promove, aprovador em texto livre
nao promove, registro sem fonte nao prova em nenhuma forma e amostra
do auditor ampliada de 48 para 72 casos com o falso positivo nomeado
nesta volta.

Custo e riscos restantes conhecidos: aprovacao sempre na autocriacao,
agora com aprovador registrado distinto de criador e auditor, terceira
identidade registrada obrigatoria. Registro precisa fonte conhecida
em frase exata em todas as formas, lista de ids legitima sem fonte
para ate ganhar fonte. Id duplicado mesmo exato reprova o registro
inteiro. Idioma e regiao fora do provado, pt e br, acordam e sobem
risco ate ganharem registro benigno. Fonte legitima nova so em frase
exata da allowlist, qualificador generico continua fora. Registro
local em estrutura passada pelo chamador prova presenca do id naquela
estrutura, nao prova autenticidade externa do registro, arquivo local
e a forma mais forte disponivel aqui.

Pendencias externas com dono: auditoria final diferente de quem codou,
dono Kael coordenador. Ligar conta real, agendar chamador, gastar,
enviar externo, apagar e fechar negocio, dono Thomas.
