# Lista mestra Frente B volta 2, 18/12/2026

Estado de partida do auditor diferente: 4 sim, 11 parcial, 0 nao.
Estado declarado ate reauditoria por auditor diferente de quem codou: 4 sim, 11 parcial, 0 nao.
Sem declaracao de conclusao total. Quem corrigiu nao muda parcial para sim sozinho.
Ordem grave primeiro: segredo e pix nos 6 destinos, depois wake, autocriacao, gasto, tracking, calculadora, fadiga e falso positivo de fronteira.
Criterio para a reauditoria julgar: teste executavel dos itens abaixo passando, demo gravada e relida duas vezes, vigia duas vezes, QA gravado e falso positivo medido na fixture expandida, restando decisao externa com dono e a reauditoria diferente.

Sim no estado de partida: classificador de lead, matar manter e escalar, pagina fraca e integracao.
Parcial no estado de partida: coletor, vigia de gasto, tracking, calculadora, fadiga, relatorios, fila de aprovacao, registro de decisao, autocriacao, wake, artefatos e QA.

## Furos provados nesta volta

1. Pix por email sem a palavra pix em contexto de chave, pagar, transferir e valor nao persiste nos 6 destinos. Email de contato fora desse contexto e email com numero em campo proprio provado continuam aceitos nos casos testados.
2. Pix curto com hifen, como 98765-4321 e 3456-7890, e documento com barra, como 123.456.789/09, nao persistem nos casos testados.
3. Pix espacado letra a letra nao persiste nos casos testados.
4. OTP, PIN e codigo de verificacao em texto livre com valor curto nao persistem nos casos testados. Estado comum depois do contexto continua aceito nos casos testados.
5. Codigo curto desconhecido em caminho, query, fragmento, usuario e subdominio de URL bloqueia a URL inteira nos casos testados. Caixa alta legitima, Google, Precos e BlackFriday2026 continuam aceitos nos casos testados.
6. Wake com flag positiva falsa e campo desconhecido falso acorda. Falso benigno provado, como decisao nao exigida e erro ausente, continua dormindo nos casos testados.
7. Wake com metadado flexionado, como conta expirada, suspensa, encerrada e anuncio reprovado, acorda por radical. Cliente com cinco palavras, canal whatsapp e frases legitimas registradas continuam dormindo nos casos testados.
8. Wake deduplica por id mais conteudo e severidade. Mesmo id com escalada acorda, repeticao exata deduplica nos casos testados.
9. Autocriacao com auditor homoglifo, largura zero, acento, caixa, apelido ou truncamento de Kael nao prova auditor diferente nos casos testados.
10. Vigia de gasto trata teto zero como teto. Gasto negativo so compensa com estorno provado e vinculado a linha positiva da mesma plataforma, conta e campanha, nos casos testados.
11. Tracking com suspeito vazio e payload vazio alerta. Status detectada sozinho alerta. Confirmada, objeto com bloqueado falso e entregue verdadeiro, negacao com nem, parametros de produto e modelo de aparelho nao alertam nos casos testados.
12. Calculadora valida faixas de ticket, margem, retencao, taxas, percentual para CAC e orcamento. Premissa fora da faixa marca o campo e nao fecha a conta nos casos testados.
13. Fadiga agrupa por plataforma, conta, campanha, conjunto e anuncio normalizados, com ref mandando sobre nome quando presente. Mesmo anuncio em contas diferentes nao mescla nos casos testados.

## Falso positivo de fronteira

Fixture legitima expandida para 144 casos. Medicao desta volta: 9 falsos positivos, 6,3 por cento no total, pix sem valor em zero de 18. Casos que continuam contados: click id longo em URL, frase de wake com equipe e cafe, status de tracking processando, aguardando confirmacao, em transito e queued, titulo de fila com da semana e causa de autocriacao com da semana. Detalhe em docs/FALSO-POSITIVO-FALHA-FECHADA.md.

## Limites desta volta

Sem gastar, publicar, enviar mensagem externa, apagar fora de arquivo temporario de teste, fechar negocio ou alterar conta real. Conta real, dominio, email, lote, regra de gasto, horario e canal seguem com dono Thomas. Reauditoria diferente segue com dono Kael coordenacao.
