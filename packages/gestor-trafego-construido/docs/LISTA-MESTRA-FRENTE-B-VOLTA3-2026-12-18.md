# Lista mestra Frente B volta 3, 18/12/2026

Estado de partida do auditor diferente: 5 sim, 10 parcial, 0 nao.
Estado declarado ate reauditoria por auditor diferente de quem codou: 5 sim, 10 parcial, 0 nao.
Sem declaracao de conclusao total. Quem corrigiu nao muda parcial para sim sozinho e nao inventa qual item o auditor promoveu, porque a tarefa desta volta trouxe o total sem nomear o quinto sim.
Ordem grave primeiro: segredo e pix nos 6 destinos, estorno, wake, tracking, fila e autocriacao, fadiga, coletor e falso positivo.
Criterio para a reauditoria julgar: teste executavel dos itens abaixo passando, demo gravada e relida duas vezes, vigia duas vezes, QA gravado e falso positivo medido na fixture, restando decisao externa com dono e a reauditoria diferente.

## Furos provados nesta volta

1. Email em texto livre bloqueia sempre nos 6 destinos, nos contextos beneficiario, credor, reembolsar, manda pra, envia para, quitar, meu email para receber, identificador de recebimento e ted, e tambem como contato e mailto. So campo email provado sem contexto irmao de pagamento passa nos casos testados.
2. Telefone, cpf e cnpj com qualquer separador, sublinhado, barra, virgula, dois pontos, pipe, tab, ponto medio, ponto e virgula e hifen, normalizam a sequencia de digitos e bloqueiam no padrao nos casos testados.
3. Pix e codigo espacados com virgula, pipe, ponto e virgula, espaco e em pares nao persistem nos casos testados.
4. OTP por sinonimo, codigo temporario, unico, sms, whatsapp, pessoal e secreto, token de acesso, 2fa, passcode e senha de uso unico, e codigo, token ou senha com valor curto bloqueiam nos casos testados. Estado provado sem valor, como expirado e configurado, continua aceito nos casos testados.
5. URL com caminho sensivel reset, confirmar, convite e login e qualquer token depois, palavra pura, campanha9 ou loja123, bloqueia a URL inteira nos casos testados. Pagina sensivel sozinha e URL limpa provada continuam aceitas nos casos testados.
6. Estorno duplicado por referencias diferentes tem teto total por linha original e referencia alvo repetida sai do mesmo saldo, sem compensar alem do original nos casos testados.
7. Wake com flag positiva nula ou vazia, online null, conta ativa vazia, pagamento confirmado null e disponivel null, acorda. Metadado com sinonimo grave por radical, Conta Limitada, Banida, Desabilitada e Campanha Interrompida, e adjetivo negativo plausivel desconhecido acordam nos casos testados.
8. Tracking com chave grave e valor confirmado, erro, falha, bloqueado e suspeita, alerta salvo false ou negacao provada. Payload null e chave grave null alertam nos casos testados.
9. Fila e autocriacao com campo extra qualquer rejeitam sem descartar, em adicionar, propor, testar, auditar, promover e item guardado com extra, nos casos testados. Auditor com apelido Kzinho e Kaka nao prova diferente. Identidade registrada ou nome completo com sobrenome distinto sem relacao com Kael prova nos casos testados.
10. Fadiga com conta_ref A_1 e A-1 nao mescla, ref exata preserva separador. Anuncio com ref presente e ausente, mesmo nome e mesma conta, agrupa por nome quando a ref esta ausente, sem mesclar refs distintas nos casos testados.
11. Coletor com mime fora da allowlist registrada, image/png com CSV, application/pdf com JSON e text/html com CSV, nao importa pelo conteudo nos casos testados. CSV pipe e minimo data e gasto em text/plain com cabecalho provado entram nos casos testados.

## Falso positivo

Fixture legitima com 146 casos. Medicao desta volta: 3 falsos positivos, 2,1 por cento no total, pix sem valor em zero de 18, tracking, fila e autocriacao em zero nas categorias medidas. Casos que continuam contados: click id longo em URL e frase de wake com equipe e cafe. Detalhe em docs/FALSO-POSITIVO-FALHA-FECHADA.md.

## Limites desta volta

Sem gastar, publicar, enviar mensagem externa, apagar fora de arquivo temporario de teste, fechar negocio ou alterar conta real. Conta real, dominio, email, lote, regra de gasto, horario e canal seguem com dono Thomas. Reauditoria diferente segue com dono Kael coordenacao.
