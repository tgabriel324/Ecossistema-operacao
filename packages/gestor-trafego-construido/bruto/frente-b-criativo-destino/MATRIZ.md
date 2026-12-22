# Matriz sim, parcial, nao: frente B, itens 3 e 4, 18/12/2026

Auditor diferente de quem codou ainda nao passou. Parcial nunca e pronto.

## Item 3, fabrica de criativo

| Criterio | Estado | Evidencia |
|---|---|---|
| Entrada foto ou video real autorizado com metadados | sim | `fabrica/src/validacao.js`, exemplo em `fabrica/exemplos/asset-exemplo.json`, testes de trava |
| Trava sem autorizacao, sem prova, preco sem fonte, CTA duplicado | sim | 7 testes de trava em `testes/fabrica.test.js`, pipeline nao cria pasta de saida quando trava |
| Roteiro estruturado por conceito, ocasiao, dor, prova, hook, CTA unico, filtro data/bairro | sim | `roteiro.json` por conceito em `fabrica/saida/`, teste de roteiro nos 4 conceitos |
| Legenda e plano de edicao | sim | `legenda.txt` e `plano-edicao.json` por conceito |
| Saidas 9:16, 4:5 e 1:1 geradas de fato | sim | ffmpeg nesta maquina, 12 pecas PNG de exemplo, caminho de video provado em MP4 nos 3 formatos |
| Dimensoes provadas por script | sim | `fabrica/saida/relatorio-qa.json`, ffprobe em cada arquivo, 1080x1920, 1080x1350, 1080x1080 |
| QA visual conferindo saida aberta | sim | pecas 9:16 e 1:1 abertas e lidas, defeito de hook cortado achado e corrigido, reconferido inteiro |
| Variacao de conceito de verdade, nao so cor | sim | 4 estruturas, angulos e hooks distintos, `variacoesSaoDeConceito` provado em teste e no relatorio |
| Detector de fadiga e regra matar peca cansada por metrica | sim | `fabrica/src/fadiga.js`, testes mata, mantem e inconclusivo sem volume |
| Nada generico para cliente, nada inventado | parcial | trava de prova e fonte funciona, mas o exemplo usa asset marcado EXEMPLO e brief de exemplo. Peca de cliente exige material real autorizado e revisao humana, ainda nao feito |
| Edicao fina de video, cortes no ritmo, legenda palavra a palavra | nao | plano de edicao descreve, pipeline atual faz crop, formato e hook queimado. Edicao fina e etapa futura |
| Publicar ou subir peca em conta real | nao | fora do limite desta frente, exige aprovacao especifica |

## Item 4, destino que converte

| Criterio | Estado | Evidencia |
|---|---|---|
| Landing curta local clicavel, claro, clean, numero grande, uma acao | sim | `destino/index.html`, `estilo.css`, `app.js`, fluxo executado em teste com DOM minimo |
| Exemplo Lara maquiadora marcado, sem preco inventado como fato | sim | selo de exemplo na tela, faixa editavel rotulada, teste estatico da landing |
| WhatsApp triagem com mensagem pre-preenchida e codigo curto de origem | sim | `montarMensagemWhatsApp` e `codigoOrigem`, teste de fluxo confere link e mensagem |
| UTM lida e ligada ao evento | sim | `parseUTM`, codigo deterministico, evento de visita com UTM gravado e relido |
| Formulario data, bairro, ocasiao | sim | validacao com data futura e campos obrigatorios, erro na tela, teste de fluxo invalido e valido |
| Evento gravado localmente e relido, export JSON | sim | `localStorage`, lista relida na pagina, botao exportar, teste grava e rele |
| Regra resposta 5 min | sim | `prazoResposta`, teste dentro e fora do prazo |
| Follow-up dentro de 24h, nunca apos 20h30 | sim | `janelaFollowUp`, testes aberta, noite com retomada 8h, expirada para lista de ligacao |
| Agenda real como estrutura editavel sem vaga inventada | sim | `CONFIG.agenda` vazia, so horario marcado livre aparece, teste de agenda |
| Envio externo | nao, por regra | nenhum envio. Botao so abre link, numero placeholder |
| Landing publicada com dominio, numero e agenda reais | nao | decisao externa, ver abaixo |
| Evento chegando no CRM do item 2 | nao | integracao futura com aprovacao, evento hoje fica no navegador |

## Observacoes de QA

- Escala de teste 0.25 arredonda 4:5 para 270x338 por exigencia de dimensao
  par do codec. Em escala 1, 1080x1350 exato, provado no relatorio.
- Acentos foram evitados nos textos gerados por codigo para nao quebrar
  drawtext e terminal. Revisao de copy final com acento e etapa humana.
- Testes: 24 de 24 passando com `npm test`, sem dependencias.

## Decisoes externas com dono

| Decisao | Dono |
|---|---|
| Foto e video reais autorizados da Lara, com autorizacao registrada | Thomas e Lara |
| Numero de WhatsApp real, faixa de preco real e agenda real no config | Thomas e Lara |
| Publicar a landing, dominio e hospedagem | Thomas |
| Limiares de fadiga validados com metrica real de campanha | Thomas, com dado do item 2 |
| Ligar evento da landing ao CRM e a regra de resposta com responsavel nomeado | Thomas |
| Auditoria por pessoa ou agente diferente de quem codou | frente de auditoria |
