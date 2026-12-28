# Frente B, itens 3 e 4: fabrica de criativo e destino que converte

Parte do gestor de trafego bruto, lista mestra de 18/12/2026.
Tudo local. Sem gasto, sem envio externo, sem conta real, sem publicacao.
Node sem dependencias. Geracao visual com ffmpeg e prova com ffprobe,
ambos presentes nesta maquina.

## Item 3, fabrica de criativo (`fabrica/`)

Entrada: JSON com asset (foto ou video real autorizado, com metadados) e
brief (cliente, ocasiao, dor, bairro, filtro data/bairro, CTA unico, prova).
Exemplo completo em `fabrica/exemplos/asset-exemplo.json`.

Travas antes de gerar qualquer coisa (`fabrica/src/validacao.js`):

- Sem autorizacao de uso comercial, com quem autorizou e data, nao gera.
- Pessoa identificavel sem autorizacao de uso de imagem, nao gera.
- Prova obrigatoria com descricao e fonte. Numero exige data da medicao.
  Depoimento exige autorizacao de quem falou.
- Preco so entra com fonte. Sem fonte, a peca sai sem preco.
- CTA unico. Dois CTAs travam.
- Travessao gigante em qualquer texto trava.

Variacao de conceito de verdade (`fabrica/src/conceitos.js`): 4 conceitos com
estrutura narrativa, angulo, hook e papel da prova diferentes. Nao e cor.

1. Antes e depois, prova na frente.
2. Bastidor e processo, confianca.
3. Dor e data, qualificacao na frente.
4. Depoimento autorizado, voz da cliente.

Saida por conceito em `fabrica/saida/<conceito>/`:

- `roteiro.json`: blocos com tempo, texto na tela e visual, ocasiao, dor,
  prova com fonte, filtro data/bairro, CTA unico.
- `legenda.txt`: legenda do post montada so com campos do brief.
- `plano-edicao.json`: cortes, legenda queimada, audio, regra por formato
  e lista do proibido.
- `peca-9x16`, `peca-4x5`, `peca-1x1` em PNG (foto) ou MP4 (video), geradas
  de fato com ffmpeg: scale para cobrir, crop central, hook queimado com
  caixa de contraste. Hook nunca e truncado, a fonte encolhe.
- `fabrica/saida/relatorio-qa.json`: dimensoes esperadas e reais lidas com
  ffprobe de cada arquivo, e prova de que a variacao e de conceito.

Fadiga e morte de peca (`fabrica/src/fadiga.js`): le metrica diaria
(impressoes, cliques, conversas, gasto, frequencia) e devolve estado
saudavel, atencao, cansada ou inconclusivo, com motivos e numeros.
Mata e troca de conceito quando CTR cai 40% ou mais vs melhor janela com
frequencia alta, custo por conversa sobe 50% ou mais, ou gasto sem conversa
onde antes havia. Sem volume minimo, inconclusivo: nao mata no escuro.
Limiares sao premissa editavel em `CONFIG_PADRAO`, nao fato de mercado.

Comandos:

```
npm run gerar-exemplo
node fabrica/src/gerar.js <entrada.json> [--saida <dir>] [--escala 0.5]
```

Asset de exemplo: gradiente com rotulo EXEMPLO criado pelo pipeline.
Nao substitui foto ou video real e a saida marcada exemplo nao vai para cliente.
Sem ffmpeg ou ffprobe na maquina, o pipeline devolve erro honesto de
ferramenta e nao finge saida visual.

## Item 4, destino que converte (`destino/`)

Landing curta local e clicavel: `destino/index.html` com `estilo.css` e
`app.js`. Claro, clean, numero grande, uma acao. Exemplo Lara maquiadora
marcado como exemplo na tela. Faixa de preco e editavel e rotulada como
exemplo, nenhum preco apresentado como fato.

Fluxo:

1. Le UTM da URL, gera codigo curto de origem deterministico
   (ex: `LRA-INS-STO-XXX`). Sem UTM, marca direto, nao inventa origem.
2. Formulario curto: ocasiao, data, bairro e horario opcional.
   Data passada ou campo vazio bloqueia com erro na tela.
3. Botao monta mensagem de WhatsApp pre-preenchida com ocasiao, data,
   bairro, horario e codigo, e abre o link `wa.me`. Quem envia e a pessoa.
   Numero no config e placeholder `5500000000000`, trocar pelo real aprovado.
4. Evento de visita e de clique gravados em `localStorage`, relidos e
   listados na propria pagina, com exportacao em JSON por download.

Regras em `destino/src/triagem.js`, logica pura testada no Node e usada
pela pagina:

- Resposta em 5 minutos: `prazoResposta` devolve limite e se esta dentro.
- Follow-up dentro de 24h da ultima mensagem do cliente, nunca apos
  20h30. A noite, retoma as 8h se ainda couber na janela. Passou de 24h
  ou a retomada cai fora, estado expirada e acao lista de ligacao.
- Agenda real como estrutura editavel em `CONFIG.agenda` no `app.js`.
  Vaga so aparece se marcada livre. Agenda vazia mostra consultar no
  WhatsApp e nao promete vaga nenhuma.

Para abrir: abrir `destino/index.html` no navegador, de preferencia com
UTM de teste, por exemplo
`index.html?utm_source=instagram&utm_medium=story&utm_campaign=formatura-jan`.

## Testes

```
npm test
```

24 testes com `node:test`, sem dependencias: travas de autorizacao e prova,
variacao de conceito, roteiro com CTA unico e filtro, fadiga mata, mantem e
fica inconclusiva sem volume, pipeline gerando os 3 formatos com dimensao
provada e travando sem autorizacao, UTM e codigo, formulario, mensagem,
prazo de 5 minutos, janela de follow-up com teto 20h30, agenda sem vaga
inventada, evento gravado e relido, e o fluxo inteiro da landing executado
com DOM minimo, incluindo envio invalido, link montado e evento relido.

## Limites honestos

- Criativo final de cliente continua precisando de foto ou video real
  autorizado, logo e identidade reais e revisao visual humana. O pipeline
  prova formato, estrutura e trava, nao gosto.
- Landing e local. Publicar, ligar numero real, agenda real e faixa de
  preco real sao decisoes externas, ver `MATRIZ.md`.
- Evento fica no navegador da visitante. Levar para o CRM do item 2 e
  integracao futura com aprovacao, nada sai daqui sozinho.
