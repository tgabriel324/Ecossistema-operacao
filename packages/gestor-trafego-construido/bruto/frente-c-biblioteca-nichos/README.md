# Frente C, item 5, biblioteca por nicho provada

Gestor de trafego bruto, lista mestra 1 a 8 de 18/12/2026, item 5: biblioteca por nicho com oferta, criativo, custo, objecao, palavra, bairro, premissa separada de provado, fonte e data. Prova pedida: arquivos estruturados validados por script.

## Arquivos

- `biblioteca.json`: fonte unica. 3 nichos e 1 molde: maquiadora Lara BH, pelicula solar Alpha, refrigeracao e climatizacao Nyroh El Nino 2027, molde para novo nicho.
- `BIBLIOTECA.md`: leitura humana gerada do JSON. Nao editar a mao, regenerar.
- `validar.mjs`: validador Node puro, sem dependencias. Reprova item sem fonte, sem selo premissa ou provado, sem data valida, premissa sem como_validar, provado sem evidencia, promessa garantida, secao faltante, conta de economia errada, numero sem base, criativo de hipotese selado provado e travessao gigante.
- `gerar-md.mjs`: gera `BIBLIOTECA.md` do JSON e se recusa a gerar se o validador reprovar.
- `testes/validar.test.mjs`: 15 testes com `node:test`, incluindo biblioteca real e cada reprova do validador.
- `MATRIZ.md`: matriz honesta sim, parcial, nao e decisoes externas com dono.

## Como rodar

```bash
cd ~/workspace/gestor-trafego-agente/bruto/frente-c-biblioteca-nichos
node validar.mjs
node gerar-md.mjs
node --test "testes/*.test.mjs"
```

Validar outro arquivo: `node validar.mjs caminho/do/arquivo.json`. Saida diferente de zero quando reprova, com um erro por linha e o caminho do item.

## Regra de selo

Toda afirmacao e um objeto com `texto`, `selo`, `fonte` e `data`. Lista de palavras carrega o selo, a fonte e a data no objeto da lista.

- `premissa`: hipotese, definicao de trabalho ou calculo sobre numero nao confirmado. Exige `como_validar`. Calculo certo sobre premissa continua premissa.
- `provado`: fato, decisao ou regra registrada nas fontes, com `evidencia`. Nao significa resultado de campanha. Criativo provado e custo provado so existem com piloto medido no CRM, e hoje nenhum dos 3 nichos tem isso registrado.
- Promessa garantida reprova, inclusive primeiro lugar e retorno certo. A mesma frase negada, sem promessa de resultado garantido, passa.
- Bairro nunca e declarado vencedor sem pedido qualificado e venda por bairro no CRM. Geo e hipotese a validar.
- Economia: premissa declarada com ticket, margem, compras esperadas e fechamento; o validador recalcula LTGP, CAC e CPL. Campo sem dado real fica `null` e numero derivado sem base reprova, como em refrigeracao, onde margem, retencao e fechamento ainda nao existem.

## Estado dos nichos em 18/12/2026

- Lara: nenhum piloto pago medido registrado. Numeros de ticket 300, margem 85 por cento e fechamento 30 por cento sao premissa declarada do playbook, nao numero dela confirmado.
- Alpha Solar: pausada, nao religar. Auditoria de 2 a 16/12/2026 com custo de R$ 260,48, 96 cliques e 1 conversao registrada sem prova de WhatsApp ou ligacao. CPL e CAC reais nao sao calculaveis desse periodo.
- Refrigeracao Nyroh: assinatura de R$ 1.000 por mes e downsell de R$ 380 sao preco decidido. Margem, retencao e fechamento nao existem ainda, entao CAC e CPL ficam sem numero, so formula.
- Molde: copiar o item `molde-novo-nicho`, trocar o id e preencher cada campo mantendo selo, fonte e data. Campo `{{assim}}` e buraco assumido, nao fato.

## Limites respeitados

Sem gastar, sem enviar externo, sem apagar, sem religar Alpha, sem mexer em conta real de Lara ou Alpha. Trabalho so nesta pasta.
