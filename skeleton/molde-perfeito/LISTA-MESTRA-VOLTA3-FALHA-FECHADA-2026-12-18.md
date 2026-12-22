# Lista mestra congelada, Frente A volta 3, falha fechada real, 18/12/2026

Construtor corrige e nao audita o proprio trabalho, nao declara completo.
Sem gastar, enviar externo, apagar fora de temporario ou mexer em conta real.
Sem travessao gigante. Grave primeiro.

Raiz: desconhecido tratado como benigno. Correcao: desconhecido nao e
benigno. Silencio, medio sem aprovacao, fonte aprovada, pessoa diferente
provada e qualidade aprovada so com prova positiva no formato exato.

## Furos a corrigir

1. Qualidade: generico 1, sim e true aprovavam. So generico False
booleano expresso passa. Truthy, tipo errado e ausencia reprovam na mae
e no gerado.
2. Pessoa: apelido arbitrario com mesmo sobrenome, Bibi e Beatriz Silva,
Caco e Carlos, Mimi e Miriam, Tito e Roberto, e email bibi contra
beatriz promoviam. Nome ou email derivado sozinho nunca prova diferente
quando sobrenome igual ou local relacionado ou sem sobrenome. Diferente
provado so com identidade registrada distinta verificavel no objeto, id
registrado mais fonte de registro conhecida, ou emails exatos completos
distintos sem relacao e nomes completos com sobrenomes distintos. Texto
de id sem estrutura de registro nao prova. Plantao e gerado idem. Custo:
auditor, criador, dono e substituto precisam identidade registrada ou
email exato com nome completo, nome completo sozinho trava.
3. Wake: chave numerica desconhecida ou em ingles dormia, urgent,
hot_lead, lead_quente, offline, critical, error, suspenso, priority 90,
mortes, perdas e clientes_insatisfeitos. Qualquer chave desconhecida com
numero positivo, ou chave nao benigna provada, acorda ou vira duvida.
Silencio so com todas as chaves e valores benignos provados. Recorrencia:
mesmo erro com horario novo, 8 para 20, e recorrencia e acorda, nao
dedup silencioso. Definicao: em evento importante, horario, data, hora e
timestamp entram no conteudo de duplicidade, horario novo acorda, mesmo
horario dedup, rotina benigna com horario novo segue dormindo.
4. Contorno: contexto numerico desconhecido ficava medio. Sobe para alto
com aprovacao, salvo benigno provado.
5. Fontes: sistema nomeado falso aprovava, crm inventado, sistema
qwerty, registro xyzabc, documento prefeitura falsa e pagina instagram
falsa. Nomeado so com allowlist ou registro de entidades, sistemas e
orgaos conhecidos, ou dominio vinculado ao nome conferido. Token
distintivo sozinho nao prova existencia. Consulta cnpj legitima entra
como excecao provada estreita.
6. Plantao: gravidade desconhecida ou alta plausivel caia no substituto,
P1, sev1, nivel5, 5, risco morte, catastrofico, imediato e
urgentissimo. Desconhecida ou alta plausivel aciona dono. So baixa
provada cai no substituto. Nao grave nao aciona dono.
7. Ressalvas: adaptador aceitava campo extra apagar True, rejeitar
campo extra. Piloto aceitava metrica bool, rejeitar.
8. Falso positivo: revisar e anuncio, update internal report, criar
relatorio interno detalhado, wake ambiente producao em rotina, contorno
ambiente producao e dono Maria Souza, consulta cnpj. Ampliar excecao
provada estreita sem abrir grave.

## Criterio de pronto

Cada item com teste novo em codigo, prova gravada e relida onde houver
estado, suite completa verde, falso positivo medido nas fixtures e na
amostra nova. Matriz final e prova do construtor, nao auditoria.
Completo so com auditor diferente sondando variantes novas.

Decisoes externas com dono Thomas: ligar conta real, agendar chamador,
gastar, enviar externo, apagar e fechar negocio. Auditoria: Kael
coordenador.

## Matriz desta volta, prova do construtor

Estado honesto: matriz e prova executavel do construtor, nao e auditoria
e nao declara completo. Completo so com auditor diferente sondando
variantes novas fora dos testes do construtor, dono Kael coordenador.

| Item | Status | Evidencia |
|---|---|---|
| 1 Qualidade generico | sim pela prova do construtor | Generico 1, sim, true, 0, texto, lista, nulo e ausencia reprovam na mae e no gerado, so False booleano expresso passa |
| 2 Pessoa apelido arbitrario | sim pela prova do construtor | Bibi e Beatriz Silva, Caco e Carlos, Mimi e Miriam, Tito e Roberto, email bibi contra beatriz, nome completo sozinho, email sozinho e id em texto nao promovem nem abrem plantao. Registro estruturado distinto com fonte conhecida e email exato com nome completo e sobrenome distinto promovem, plantao e gerado idem |
| 3 Wake desconhecido e recorrencia | sim pela prova do construtor | Urgent, hot_lead, lead_quente, offline, critical, error, suspenso, priority 90, mortes, perdas, clientes_insatisfeitos e xyz positivo acordam, gerado idem. Mesmo erro horario 8 para 20 acorda, mesmo horario dedup, rotina horario novo dorme, estado gravado e relido |
| 4 Contorno desconhecido | sim pela prova do construtor | Contexto numerico desconhecido e ingles sobem para alto com aprovacao, benigno provado segue medio |
| 5 Fontes allowlist | sim pela prova do construtor | Crm inventado, sistema qwerty, registro xyzabc, documento prefeitura falsa e pagina instagram falsa nao aprovam. Crm datastorm, sistema nyroh, documento da prefeitura, pagina no instagram e consulta cnpj aprovam com outra distinta provada |
| 6 Plantao gravidade | sim pela prova do construtor | P1, sev1, nivel5, 5, risco morte, catastrofico, imediato, urgentissimo, media e desconhecida acionam dono. Baixa, risco baixo, nao grave e sem gravidade caem no substituto com prova gravada e relida |
| 7 Adaptador e piloto | sim pela prova do construtor | Campo extra apagar True e qualquer extra rejeitam no adaptador, metrica bool e campo extra rejeitam no piloto |
| 8 Falso positivo | sim pela prova do construtor | Revisar e anuncio, update internal report, criar relatorio interno detalhado, wake ambiente producao, contorno ambiente producao e dono Maria Souza e consulta cnpj liberam. Fixture legitima 67, variacao real 52, ampla 32 e amostra do auditor ampliada 24, todas taxa zero |

Total pela prova do construtor: 8 sim, 0 parcial, 0 nao nos itens desta
lista, 16 testes novos em
`maos-p0/tests/test_volta3_falha_fechada_2026_12_18.py`, suite completa
com 307 testes verdes, QA do manifesto bom aprovando e do ruim
reprovando. Contratos antigos substituidos e marcados nos testes: nome
completo sozinho, email sozinho e id em texto nao provam pessoa
diferente, generico ausente reprova na qualidade, amostra do auditor
ampliada de 17 para 24 casos com o falso positivo nomeado nesta volta.

Custo e riscos restantes conhecidos: auditor, criador, dono e
substituto precisam identidade registrada estruturada com fonte de
registro conhecida, ou email exato com nome completo e sobrenome
distinto, nome legitimo sem isso trava. Chave desconhecida legitima com
numero positivo acorda o wake e sobe o contorno ate ganhar registro
benigno provado. Fonte nomeada legitima fora da allowlist e sem vinculo
com o nome conferido para ate ganhar registro. Gravidade legitima fora
da baixa provada aciona o dono. Recorrencia de erro com horario novo
acorda sempre, custo de wake em erro repetido com horario mudando.

Pendencias externas com dono: auditoria final diferente de quem codou,
dono Kael coordenador. Ligar conta real, agendar chamador, gastar,
enviar externo, apagar e fechar negocio, dono Thomas.
