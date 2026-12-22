# Lista mestra congelada, furos vizinhos

Data: 18/12/2026
Autorizacao: Thomas, nova volta so nos furos vizinhos do agente gestor de trafego.
Estado de partida, antes desta volta e ate reauditoria por auditor diferente: 7 sim, 8 parcial, 0 nao.
Sim de partida: vigia de gasto, classificador de lead, calculadora, matar, manter e escalar, fadiga, pagina fraca e integracao.
Parcial de partida: coletor, tracking, relatorios, fila de aprovacao, registro de decisao, autocriacao, wake, artefatos e QA.
Teto: 2 voltas de correcao. Sem escopo novo. Cada volta so corrige item desta lista ou regressao vizinha provada.
Ordem grave primeiro: segredo em URL e pix, depois tracking, wake e formato, depois documentos honestos.
Criterio de pronto desta volta: teste executavel para cada furo com variantes vizinhas, npm test da suite inteira sem regressao, npm run demo duas vezes com idempotencia e prova gravada e relida, vigia duas vezes com silencio por dedup, npm run qa se existir, zero travessao gigante nos arquivos tocados e relatorio inteiro para auditor diferente. Quem construiu nao audita o proprio trabalho e nao declara conclusao total.

## Itens congelados

1. Segredo em URL de conexao sem usuario, como Redis com senha depois dos dois pontos, nao pode persistir em erro do coletor, relatorio, fila, registro, wake e autocriacao. Vale para outros esquemas, senha com caracteres especiais codificados, URL em texto livre e em objeto estruturado.
2. Pix com dois pontos, sozinho sem a palavra chave antes, em texto livre ou estruturado, nao pode persistir no registro. Deve ser mascarado ou bloqueado como dado sensivel, incluindo variantes de caixa e espacamento.
3. Status de tracking composto ou numerico em texto, como error_500, failed_to_send, erro_http e 500 em texto, deve gerar alerta de tracking quebrado, incluindo variantes vizinhas plausiveis.
4. Wake nao pode ser silenciado por config estreita de tipos importantes. Evento grave de cliente nunca dorme por config estreita.
5. Formato de importacao em caixa alta ou mista, como CSV, Csv, JSON e Json, deve ser aceito, sem falha isolada indevida e sem derrubar as outras plataformas.
6. README, docs/QA-MATRIZ.md e docs/LISTA-MESTRA.md devem declarar estado honesto de 7 sim e 8 parcial ate reauditoria por auditor diferente. Sem declaracao de conclusao total.

## Limites

Nao gastar, nao publicar, nao enviar mensagem externa, nao apagar fora de arquivo temporario de teste, nao fechar negocio e nao mexer em conta real.

## Volta 2 de correcao em 18/12/2026

Auditor independente sondou 284 variantes fora dos testes do construtor e fechou 7 sim, 8 parcial, 0 nao. Esta e a segunda e ultima volta dentro do teto de 2 voltas, so os furos provados abaixo e regressao vizinha da mesma raiz, grave primeiro: segredo e pix, depois wake, tracking e formato. Estado declarado ate reauditoria diferente: 7 sim, 8 parcial, 0 nao.

1. Segredo em URL sem usuario persiste nos 6 destinos quando o esquema esta fora da lista e sem arroba, com codificacoes, espaco, quebra de linha, barras invertidas, connection string com Pwd e segredo em nome de chave estruturada. Corrigir na raiz, sem quebrar texto legitimo sem segredo.
2. Pix com separadores novos, marcador ofuscado, acento e largura zero persiste. Pix seguido de token de valor e sensivel, mencao sem valor continua aceita.
3. Wake dorme em grave disfarcado de tipo inofensivo, campo vizinho, payload aninhado, severidade alta e flag de decisao vizinha. Inofensivo puro continua dormindo.
4. Tracking sem alerta em status vizinho, campo vizinho, objeto, lista e falso em texto, e alerta falso em sucesso com negacao de erro e contagem zero.
5. Formato mime com charset, apelido de mime, ponto sobrando e arquivo com espaco no fim falham.
6. Documentos honestos em 7 sim e 8 parcial ate reauditoria. Sem declaracao de conclusao total.
