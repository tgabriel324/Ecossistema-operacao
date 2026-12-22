# Matriz honesta, frente C item 5, 18/12/2026

Auditor diferente de quem codou ainda nao rodou nesta frente. Parcial nao conta como pronto.

## Item 5 da lista mestra, biblioteca por nicho

| Criterio | Estado | Evidencia |
|---|---|---|
| Maquiadora Lara BH na biblioteca | sim | `biblioteca.json`, id `maquiadora-lara-bh`, todas as secoes |
| Pelicula Alpha na biblioteca, pausada e sem religar | sim | id `pelicula-solar-alpha`, estado com auditoria 2 a 16/12/2026, custo R$ 260,48, 96 cliques, 1 conversao nao provada |
| Refrigeracao e climatizacao Nyroh El Nino 2027, R$ 1.000 e downsell R$ 380 | sim | id `refrigeracao-climatizacao-nyroh`, duas camadas separadas, aquisicao Nyroh e cliente final |
| Molde para novo nicho | sim | id `molde-novo-nicho`, mesmas secoes, campos `{{buraco}}` assumidos |
| Cada nicho com ICP, oferta, ocasiao, canais, criativos hipotese contra provado, economia, objecoes, palavras de intencao e de curioso, geo, prova, agenda, matar e escalar | sim | 14 secoes obrigatorias por item, cobradas pelo validador |
| Premissa separada de provado, fonte e data em cada afirmacao | sim | 111 afirmacoes seladas, 75 premissa e 36 provado, contagem do validador |
| Custo, CAC e CPL com premissa declarada separada de provado | sim | Lara e Alpha com premissa calculada e recalculada pelo validador; refrigeracao com formula e numero `null` por falta de margem, retencao e fechamento |
| Nenhum custo real, bairro vencedor ou criativo vencedor inventado | sim | provado dos 3 nichos registra a ausencia; geo so como hipotese a validar |
| Validador Node sem dependencias reprova sem fonte, sem selo e promessa garantida | sim | `validar.mjs`, mais reprovas de data, evidencia, como_validar, secao, conta e travessao |
| Testes passando | sim | `node --test "testes/*.test.mjs"`, 15 de 15 em 18/12/2026 |
| Markdown legivel | sim | `BIBLIOTECA.md` gerado do JSON por `gerar-md.mjs`, 580 linhas |
| Numero real de ticket, margem e fechamento de Lara e Alpha | nao | nao existe nas fontes; decisao externa abaixo |
| Criativo provado em qualquer nicho | nao | nenhum piloto medido no CRM registrado; hipotese esta separada e nomeada |
| Bairro que paga em qualquer nicho | nao | nenhum dado por bairro; geo e hipotese com metodo de validacao |
| Auditoria por auditor diferente de quem codou | nao | pendente do fechamento da lista mestra 1 a 8 |

Resumo do item: estrutura, selo, validador e testes prontos. Conteudo de resultado continua premissa ate piloto medido, e isso esta escrito em cada item em vez de escondido.

## Decisoes externas com dono

| Decisao ou dado que falta | Dono | Trava o que |
|---|---|---|
| Lara: ticket medio real com extras, margem, recompra e taxa conversa para reserva | Lara com Thomas | transformar premissa de CAC e CPL em teto de piloto |
| Lara: servicos, extras, regra de sinal e cancelamento, agenda e datas vagas, raio de deslocamento, fotos autorizadas | Lara com Thomas | anunciar qualquer data sem queimar agenda |
| Lara: aprovar piloto pago, valor, canal, publico e texto exatos | Thomas | qualquer gasto; lista mestra item 1 |
| Alpha: ticket medio, margem e fechamento reais | Estela e Alpha, via Thomas | usar premissa de instalacao como teto da Alpha |
| Alpha: corrigir anuncio, pagina e medicao e aprovar religar | Thomas com Alpha | sair da pausa; hoje nao religar |
| Alpha: tipos de pelicula, garantia exata, capacidade semanal de orcamento e instalacao, quem responde lead | Alpha, via Thomas | oferta e agenda do teste relidado |
| Refrigeracao: margem de entrega da assinatura, custo da hora humana e capacidade Nyroh por cliente | Thomas | LTGP e CAC da camada A |
| Refrigeracao: retencao real dos primeiros clientes e taxa de fechamento | operacao Nyroh, registro no CRM | CPL maximo da aquisicao; hipotese de 3 meses nao serve como numero |
| Refrigeracao: escopo final do downsell de R$ 380 e cidade e bairros piloto | Thomas | oferta de entrada e geo do primeiro teste |
| Refrigeracao camada B: ticket de servico, taxa de visita e garantia de cada cliente | cada cliente Nyroh | economia do trafego do cliente final |
| Auditoria independente da frente C | auditor diferente de quem codou, no fechamento 1 a 8 | fechar o item 5 como completo |
