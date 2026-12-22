# Lista mestra congelada, volta de excecao estreita provada

Data: 18/12/2026
Autorizacao: Thomas, seguir sozinho ate zerar parcial na Frente B, agente gestor de trafego, sem pedir volta.
Estado de partida e estado declarado ate reauditoria por auditor diferente de quem codou: 7 sim, 8 parcial, 0 nao.
Sim de partida: vigia de gasto, classificador de lead, calculadora, matar, manter e escalar, fadiga, pagina fraca e integracao.
Parcial de partida: coletor, tracking, relatorios, fila de aprovacao, registro de decisao, autocriacao, wake, artefatos e QA.
Sem declaracao de conclusao total. Quem construiu nao audita o proprio trabalho e nao muda parcial para sim sozinho.
Teto: uma volta de correcao sobre os itens abaixo e regressao vizinha da mesma raiz. Sem escopo novo.
Ordem grave primeiro: segredo e pix nos 6 destinos, wake persistente, fila e autocriacao, tracking, coletor e formato, documentos e falso positivo.

## Furos provados congelados

1. Segredo e pix em 26 textos novos vazaram e persistiram em relatorio, fila, registro, wake e autocriacao, e 18 de 26 no erro do coletor. Formas: segredo em caminho de URL, userinfo sem senha, parametro matriz, query fora da excecao registrada, pix antes do marcador, pix sem a palavra pix, pix agrupado e marcador homoglifo.
2. Wake persistente quebrava na segunda rodada quando o evento vinha sem id, porque o estado gravado com id gerado era recusado pela trava de segredo.
3. Wake dormiu em 13 de 15 graves disfarcados novos em metadado curto, id, data, hora e payload aninhado profundo.
4. Tracking sem alerta em 14 de 14 suspeitos novos e alerta falso em 11 de 12 sucessos negados compostos.
5. Autocriacao promoveu sem aprovador e fila aprovou acao sensivel em campo nao conferido.
6. Excecao efetiva no codigo maior que a registrada em docs/EXCECOES-PROVADAS.md.
7. Falso positivo do auditor em 42,2 por cento na variacao plausivel dele.

## Correcao obrigatoria

1. Falha fechada com excecao estreita provada: URL inteira bloqueada ou mascarada em qualquer destino fora da forma limpa provada, pix bloqueado em qualquer ordem e formato, segredo bloqueado em qualquer campo, caminho, query, fragmento e homoglifo normalizado.
2. Wake aceita o proprio id gerado no estado persistido, e erro ou grave explicito ou disfarcado em qualquer profundidade, metadado curto, id, data e hora acorda.
3. Tracking suspeito em metadado e profundidade alerta, e sucesso negado composto e polaridade booleana provada nao geram alerta falso.
4. Aprovador obrigatorio na autocriacao, sem aprovacao nao promove nem forma interna, e fila confere todos os campos antes de aprovar com Kael.
5. Registro de excecoes igual ao codigo em nome, escopo, dono, teste e registro, conferido por teste.
6. Fixture de falso positivo com variacao real plausivel, taxa reduzida sem abrir grave, pix sem valor em zero.

## Criterio de pronto para a reauditoria julgar

1. Teste executavel novo que falhava antes da correcao e passa depois, para cada furo congelado e vizinho da mesma raiz.
2. Suite inteira sem regressao, demo duas vezes idempotente com prova gravada e relida, vigia duas vezes com silencio por dedup.
3. Fixture legitima executavel com taxa de falso positivo por categoria, gravada em relatorio e relida.
4. Zero travessao gigante nos arquivos tocados.
5. Relatorio do construtor com o que mudou por arquivo, testes com numeros, falso positivo medido e riscos que restam conhecidos. Sem auditoria do proprio trabalho.

## Limites

Nao gastar, nao publicar, nao enviar mensagem externa, nao apagar fora de arquivo temporario de teste, nao fechar negocio e nao mexer em conta real.
