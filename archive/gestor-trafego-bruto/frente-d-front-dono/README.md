# Frente D, front do dono do gestor de tráfego, item 8

Imagem primeiro, depois front construído seguindo a imagem. Claro, papel quente,
grafite e âmbar, sem verde genérico de painel, número grande, uma decisão por vez.

## Arquivos

- `imagem-front.png`, imagem completa do front, gerada primeiro com a ferramenta
  de imagem do ambiente, 1600 por 1000. `imagem-front-fonte.webp` é o arquivo
  original da geração.
- `index.html`, front clicável, HTML, CSS e JS em arquivo único.
- `server.js`, servidor Node sem dependências, só escuta em 127.0.0.1.
- `dados-exemplo.json`, dado de exemplo marcado EXEMPLO na tela e no arquivo.
- `qa/verificar.mjs`, teste clicável automatizado em Chrome headless local.
- `qa/lado-a-lado.png`, imagem de referência e print do construído lado a lado.
- `qa/print-front.png`, `qa/print-decisao-gravada.png`, `qa/print-fogo.png`,
  `qa/print-celular.png`, prints abertos e conferidos.
- `qa/resultado-verificacao.json`, resultado do teste clicável, 17 de 17.

## Como abrir local

```bash
cd ~/workspace/gestor-trafego-agente/bruto/frente-d-front-dono
node server.js
```

Abrir `http://127.0.0.1:4178`. Porta diferente: `PORTA=4180 node server.js`.

Abrir o `index.html` solto também mostra a tela com dado de exemplo, mas não
grava decisão. Gravar e reler decisão exige o servidor local.

## O que a tela mostra

- Gastou, voltou e lucro em número grande, lucro com barra âmbar.
- Uma decisão esperando o sim de Thomas, com Aprovar e Recusar. O clique grava
  em `decisoes.jsonl`, relê do registro e mostra na tela hora e número do
  registro. Mudar decisão grava registro novo, nunca apaga o anterior.
  Aprovar aqui não gasta, não publica e não envia nada. Só grava a decisão
  com valor, canal, público e texto exato, para a trava de aprovação do item 1.
- CAC, conversas qualificadas, reservas e vendas.
- Criativo que vende e campanha morta.
- Vigia sem fogo em faixa calma. Com fogo, a faixa acende em âmbar forte.
  Para ver o estado de fogo com dado de exemplo: `http://127.0.0.1:4178/?exemplo=fogo`
- Abas Todos, Lara maquiadora e Alpha película pausada. Na aba Alpha os
  números são dela, lucro negativo, e não há decisão pedindo sim.

## Dado real do banco do agente

O servidor lê `dados.json` nesta pasta se ele existir. Sem ele, lê
`dados-exemplo.json` e a tela mostra o selo EXEMPLO. Para ligar o banco do
agente, gerar `dados.json` com `exemplo: false` e o mesmo formato:

```json
{
  "exemplo": false,
  "geradoEm": "ISO 8601",
  "saudacao": "Boa noite, Thomas.",
  "linhaDoDia": "Hoje, 18 de dezembro. Só o que importa.",
  "clientes": [
    {"id": "todos", "rotulo": "Todos"},
    {"id": "lara", "rotulo": "Lara, maquiadora"},
    {"id": "alpha", "rotulo": "Alpha, película, pausada", "pausada": true}
  ],
  "resumo": {
    "todos": {"gastou": 0, "voltou": 0, "lucro": 0, "cac": null,
      "cacNota": "", "conversasQualificadas": 0, "conversasNota": "",
      "reservasVendas": 0, "reservasNota": ""},
    "lara":  {"...": "mesmos campos"},
    "alpha": {"...": "mesmos campos"}
  },
  "decisao": {
    "id": "id-unico-da-decisao", "clienteId": "lara",
    "pergunta": "", "detalhe": "",
    "valor": 50, "canal": "Meta Ads", "publico": "", "textoExato": ""
  },
  "criativoQueVende": {"titulo": "", "nota": "", "fotoRealUrl": null,
    "fotoNota": "EXEMPLO, a foto real autorizada entra aqui"},
  "campanhaMorta": {"titulo": "", "nota": ""},
  "vigia": {"ligado": true, "fogo": false,
    "textoSemFogo": "", "textoComFogo": ""}
}
```

Valores em reais inteiros. `cac: null` mostra "sem venda". `fotoRealUrl` só com
foto real autorizada do cliente. Sem foto real, o bloco fica marcado EXEMPLO,
nunca rosto gerado fingindo ser o criativo.

## QA feito

- Print do construído aberto e comparado com a imagem, lado a lado em
  `qa/lado-a-lado.png`, mesma largura de 1600. Duas voltas de correção:
  fonte mais leve e ritmo vertical mais curto, até cartões e faixa do vigia
  caberem na tela igual à imagem.
- Diferenças declaradas contra a imagem: o bloco do criativo é faixa marcada
  EXEMPLO em vez do rosto gerado da imagem, porque rosto de IA não entra como
  criativo da Lara, e a palavra "pausada" da aba Alpha é âmbar para o olho
  bater nela. O resto segue a imagem: ordem, números, cartão de decisão,
  métricas, cartões e faixa do vigia.
- Teste clicável automatizado, `node qa/verificar.mjs`, 17 de 17: hero,
  CAC, conversas, reservas, selo EXEMPLO, uma decisão, criativo, campanha
  morta, vigia, abas, sem travessão gigante, aba Alpha pausada com lucro
  negativo e sem decisão, aba Lara com lucro próprio, aprovar grava e relê
  na tela e no servidor com valor, canal, público e texto, decisão persiste
  ao recarregar, mudar para recusar grava sem apagar, decisão inválida é
  recusada pelo servidor, estado de fogo, celular sem rolagem lateral.
  O teste roda em cópia em `qa/execucao-teste`, então o `decisoes.jsonl` que
  Thomas abre nasce vazio, sem decisão de teste dentro.

## Matriz do item 8

| Critério | Estado | Prova |
|---|---|---|
| Imagem do front primeiro | sim | `imagem-front.png`, gerada antes do código |
| Construir seguindo a imagem | sim | `qa/lado-a-lado.png`, diferenças declaradas acima |
| Claro, clean, número grande, uma decisão | sim | `qa/print-front.png` |
| Gastou, voltou, lucro | sim | hero e teste clicável |
| CAC, conversa qualificada, reserva e venda | sim | métricas e teste clicável |
| Criativo que vende, campanha morta | sim | cartões e teste clicável |
| Vigia e fogo | sim | faixa calma, `qa/print-fogo.png`, teste clicável |
| Decisão esperando sim, aprovar e recusar gravando e relendo | sim | `qa/print-decisao-gravada.png`, teste clicável |
| Lara e Alpha como filtro, Alpha pausada | sim | abas e teste clicável |
| Dado de exemplo marcado, estrutura para dado real | sim | selo EXEMPLO, `dados-exemplo.json`, formato acima |
| Dado real do banco relido na tela | parcial | estrutura pronta e lida de `dados.json`, banco real ainda não ligado, depende dos itens 1 e 2 |
| URL publicada para Thomas abrir | não | decisão externa abaixo |

## Decisão externa, dono Thomas

Publicar URL só com sim específico de Thomas. Nada foi publicado, gasto,
enviado ou apagado. Sem esse sim, o front roda só local em 127.0.0.1.
