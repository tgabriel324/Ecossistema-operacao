# Lista mestra congelada, volta com falha fechada

Data: 18/12/2026
Autorizacao: Thomas, volta com falha fechada na Frente B, agente gestor de trafego.
Estado de partida e estado declarado ate reauditoria por auditor diferente de quem codou: 7 sim, 8 parcial, 0 nao.
Sim de partida: vigia de gasto, classificador de lead, calculadora, matar, manter e escalar, fadiga, pagina fraca e integracao.
Parcial de partida: coletor, tracking, relatorios, fila de aprovacao, registro de decisao, autocriacao, wake, artefatos e QA.
Sem declaracao de conclusao total. Quem construiu nao audita o proprio trabalho e nao muda parcial para sim sozinho.
Teto: uma volta de correcao sobre os itens abaixo e regressao vizinha da mesma raiz. Sem escopo novo.
Ordem grave primeiro: segredo e pix nos 6 destinos, fila e autocriacao, wake, tracking, coletor e formato, documentos e falso positivo.

## Mudanca obrigatoria de abordagem

1. Parar de depender de lista de proibido, sinonimo e radical como trava principal.
2. Na duvida, erro para o lado seguro: bloqueia e mascara segredo e pix em todos os destinos, wake acorda o agente em grave plausivel, tracking alerta em estado desconhecido ou suspeito, fila e autocriacao pedem aprovacao de Thomas.
3. Excecao legitima so com prova, escopo, dono, teste e registro em docs/EXCECOES-PROVADAS.md e no registro executavel. Lista de excecao provada substitui lista de proibido incompleta.
4. Medir falso positivo com fixture legitima em fixtures/legitimos-falha-fechada.json e relatorio de taxa em docs/FALSO-POSITIVO-FALHA-FECHADA.md: segredo bloqueado por engano, wake sem importancia, alerta falso de tracking, aprovacao pedida sem precisar, mencao legitima de pix sem valor bloqueada e formato legitimo recusado.

## Furos provados congelados

1. Segredo em texto livre nos 6 destinos: erro do coletor, relatorio, fila, registro, wake e autocriacao. Inclui esquema sem barras fora da lista conhecida, codigo em fragmento de URL, Bearer com sublinhado, x-api-key com espaco, authHeader, pwdBanco, databaseUri e nome de chave estruturada novo.
2. Pix com ligacao nova, como pix para receber valor, pix cadastrado valor e pix segue valor, e marcador ofuscado novo, nos mesmos destinos. Mencao legitima de pix sem valor continua aceita ou entra na taxa de falso positivo medida.
3. Wake grave disfarcado: ameacou processar, anuncio fora do ar, site fora do ar, custo dobrou, gravidade alta em campo vizinho, flag needs_approval e depende_de_thomas. Inofensivo provado continua dormindo ou entra na taxa de falso positivo medida.
4. Tracking com palavra e campo novos em estado desconhecido ou suspeito alerta. Alerta falso em sucesso negado como nao_houve_falha nao pode voltar.
5. Mime de Excel em upload de CSV nao pode ser recusado. Formato desconhecido continua isolado por plataforma, sem derrubar as outras.
6. Fila de aprovacao e autocriacao: forma desconhecida, campo desconhecido e ator desconhecido pedem Thomas. So forma interna provada aprova com Kael.
7. README, docs/QA-MATRIZ.md, docs/LISTA-MESTRA.md e docs/ARQUITETURA.md declaram o desenho de falha fechada e o estado honesto de 7 sim e 8 parcial ate reauditoria diferente.

## Criterio de pronto para a reauditoria julgar

1. Teste executavel novo que falhava antes da correcao e passa depois, para cada furo congelado e vizinho da mesma raiz.
2. Suite inteira sem regressao, demo duas vezes idempotente com prova gravada e relida, vigia duas vezes com silencio por dedup.
3. Fixture legitima executavel com taxa de falso positivo por categoria, gravada em relatorio e relida.
4. Zero travessao gigante nos arquivos tocados.
5. Relatorio do construtor com o que mudou por arquivo, desenho da falha fechada, testes com numeros, falso positivo medido e furos que restam conhecidos. Sem auditoria do proprio trabalho.

## Limites

Nao gastar, nao publicar, nao enviar mensagem externa, nao apagar fora de arquivo temporario de teste, nao fechar negocio e nao mexer em conta real.
