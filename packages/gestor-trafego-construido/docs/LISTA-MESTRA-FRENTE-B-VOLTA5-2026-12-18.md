# Lista mestra Frente B volta 5, 18/12/2026

Estado de partida do auditor diferente: 6 sim, 9 parcial, 0 nao.
Sim nomeados: vigia de gasto, classificador de lead, calculadora de economia, matar manter e escalar, detector de pagina fraca e integracao com cerebro e modulo existente.
Parcial nomeados: coletor, vigia de tracking, detector de fadiga, relatorios, fila de aprovacao, registro de decisao, autocriacao, wake inteligente e artefatos e QA.
Estado declarado ate reauditoria por auditor diferente de quem codou: 6 sim, 9 parcial, 0 nao.
Sem declaracao de conclusao total. Quem construiu nao promove parcial para sim. Parcial so muda depois da reauditoria diferente, com sonda de variantes fora dos testes do construtor.
Teto: corrigir somente item desta lista ou grave novo provado da mesma raiz, com regressao vizinha. Sem gastar, publicar, enviar mensagem externa, apagar fora de arquivo temporario de teste, fechar negocio ou alterar conta real.
Ordem grave primeiro: segredo e pix, wake e tracking, fila e autocriacao, fadiga e coletor, falso positivo e documentos.
Criterio para a reauditoria julgar: teste executavel passando, demo gravada e relida, vigia repetido sem duplicar indevidamente, falso positivo medido, documentos honestos, restando decisao externa com dono e a reauditoria diferente.

## Itens congelados

1. Segredo na raiz: s_e_n_h_a, digitos com ZWJ, ZWNJ, soft hyphen, combinante e igual, 123=456=78, palavra passe, codigo com quebra de linha antes do valor, register com palavra, login ajuda com fragmento palavra, rot13 e invertido de palavra sensivel bloqueiam. Campo inventado com centavos ou percentual nao libera agrupado, so campo numerico do dominio provado exato libera.
2. Email em campo provado: irmao fatura, estorno, saque, parcela, mensalidade, comissao, salario, despesa, lucro, investimento, emprestimo, credito, debito, juros, multa, vencimento, contrato, proposta, nota fiscal, pagador, remetente, sacado, cedente, devedor, contratante, representante, afiliado, vendedor, comprador, dono, socio, parceiro, lead, documento e endereco bloqueia. Motivo cliente, Maria, contato loja, para receber, estornar e sacar bloqueia. Regra: email so passa em objeto so de contato provado, sem nenhum irmao fora da allowlist de contato.
3. Codigo por sinonimo: chave de seguranca, palavra passe, frase secreta, verificador, validador, cupom, voucher, access key, security key, chave temporaria, chave unica, numero secreto, pass phrase e secret word com valor bloqueiam em texto e em campo.
4. URL: rota register, confirm-email, payment, checkout, contrato, proposta, orcamento, documento, arquivo, private, privado, admin, painel, dashboard, conta, perfil, usuario e cliente com token depois bloqueia. Magic-link ajuda, login ajuda com fragmento e palavra em subdominio ou usuario antes de reset bloqueiam.
5. Wake: nulo, vazio, objeto vazio e array de nulo em metadado cliente, conta, campanha, plataforma, origem, canal, regiao, titulo, detalhe, mensagem, status, estado e resultado acordam. Metadado Conta Oculta, Triste, Pobre, Fria, Debil, Fragil e Exposta acorda.
6. Tracking: erro nao resolvido, erro nao liberado, bloqueado nao liberado, falha nao sanada, erro nao corrigido, resolvido nao e resolvido false alertam. Metadado nulo ou vazio em cliente, campanha, conta, plataforma, valor, moeda, produto, sku, referencia, url, evento e event_id alerta. Parametros, utm, query e atribuicao em array vazio alertam.
7. Autocriacao: antes e depois com tipo estrito de objeto, texto, numero, booleano e array rejeitam limpo.
8. Fadiga: ref 00, false e objeto sao identidade distinta e nao mesclam ausencia. Tipo invalido separa em grupo proprio.
9. Coletor: ndjson com BOM aceito, cabecalhos Date e Amount spent (BRL), Dia e Valor usado (R$), Date e Cost in BRL e Data e Despesa aceitos, separador dois pontos aceito pela allowlist.
10. Falso positivo legitimo medido: fator risco alto, codigo produto azul e URL produto azul passam. Wake feriado nacional, equipe folga, ferias, treinamento e integracao, criado verdadeiro, Cliente Almeida, Conta Corrente, Cliente Novo e Cliente Antigo dormem. Tracking em andamento, progresso, in progress, aguardando pagamento, em analise, revisao, agendado, programado, criado, gerado, iniciado, started, received, sent, successful, succeeded, passed, enabled, habilitado e scheduled nao alerta. Fila resumo interno diario aprova com Kael. Identidade Kaito Silva e Kaela Silva prova auditor distinto sem raiz exata de Kael.
11. Testes novos, npm test, demo duas vezes, vigia duas vezes, qa e falso-positivo, documentos honestos sem absoluto e matriz com os 6 sim nomeados.

## Pendencias externas com dono

- Kael coordenacao: reauditoria por auditor diferente de quem codou, sondando variantes fora dos testes do construtor.
- Thomas: conta real, dominio, email, lote, regra de gasto, horario e canal.
- Thomas: aprovar na hora qualquer gasto, publicacao, mensagem externa, apagar, preco, promessa e fechamento.
