# Sistema Nyroh, documentação completa

Data: 17/12/2026. Dono da decisão: Thomas. Operação: Kael e agentes supervisionados.

## O que é
Empresa operando dentro de um sistema só, conectado ao Kael, do disparo até cliente satisfeito depois de anos. Não é CRM solto, não é painel bonito, não é promessa de resultado. É operação viva com dono, prazo, prova e dinheiro.

## Decisões fechadas por Thomas
1. Assinatura de R$ 1.000 por mês direta, sem R$ 380 antes.
2. Downsell de R$ 380 para quem não fechar a assinatura, pagamento único, nunca primeiro mês de assinatura. Escopo fechado na venda, referência atual de site e base. Detalhe de escopo e prazo nos arquivos 02, 12 e 14 é proposta marcada, a aprovar.
3. Sem fidelidade mínima. Pagou o mês, usa o mês. Não pagou o seguinte, para. Cancelou, sem devolução.
4. Nichos primeiros: película de controle solar e refrigeração e climatização, ligados ao calor e ao El Niño. Nome da oferta desses nichos: El Niño 2027, decidido por Thomas em 17/12/2026.
5. R$ 1.000 é para entregar resultado, não pacote engessado. Entregável entra quando necessário para o cliente.
6. Social configurável no sistema, referência inicial de 1 post por dia, 2 vídeos por semana, stories caprichados.
7. Tráfego e verba mínima instruídos pelo gestor de tráfego, por nicho e por cliente.
8. Site depende do cliente. Site bom recebe configuração e direção. Site fraco ou ausente recebe site novo ou remake. E-commerce complexo fica fora do padrão e vira produto à parte.
9. CRM com login do cliente. IA atende lead, qualifica, avisa quente, dono assume no WhatsApp.
10. Suporte obrigatório das 8h às 18h. Problema grave fora desse horário. Dias do suporte: segunda a sábado, decidido por Thomas em 17/12/2026. Cobrança de resultado só nos tempos acordados, não a cada dois dias de campanha.
11. Upsell quando volume de lead, custo ou escopo subir. Sistema sob medida é produto à parte.
12. Vitor só disparo por enquanto. Função importa, não pessoa. Closer final por enquanto é Thomas na call.
13. Canais além do disparo entram com dinheiro entrando: Instagram, YouTube, Google e Meta.
14. Relatório no e-mail, no WhatsApp e dentro do sistema.
15. Pagamento por Pix, cartão e boleto, com vencimento e regra de atraso.
16. Sem promessa de resultado. Projeção com número do cliente e prova de outros clientes, rotulada como projeção.

## Dado variável editável e fluxo de decisão, visão de alto nível

Propagação completa: a regra de dado variável editável, com versão, aprovação, teste e histórico, e o fluxo de decisão por sinal, caminho, prazo e exceção valem nos arquivos 01 a 15 e neste README. Nenhum arquivo segue com número, prazo, limite ou regra operacional como código fixo ou texto solto fora desse modelo.

Regra mãe nova, sem mudar nenhuma decisão fechada acima: quase tudo que hoje está escrito como número, texto, prazo, limite ou regra operacional vira dado variável editável no sistema, e não código fixo nem texto solto em documento. Preço de R$ 1.000 direto, downsell de R$ 380, sem fidelidade, nichos película e refrigeração, social configurável, CRM com login do cliente e IA avisando quente, suporte das 8h às 18h, Vitor no disparo, Thomas como closer e sem promessa de resultado continuam valendo. O que muda é a forma de guardar e de mudar cada um desses itens: com versão, aprovação, teste quando fizer sentido e histórico completo.

Cada dado variável tem, no mínimo: chave, camada (mãe, nicho, cliente ou campanha), valor vigente, faixa permitida, dono, fonte ou prova, versão, status, vigência e histórico de quem mudou, quando, de quanto para quanto e por quê. Mudança segue sempre a mesma ordem única em toda a documentação, sem ordem paralela em nenhum arquivo: 1 rascunho, 2 aprovação para testar, quando houver teste, 3 teste controlado, ou dispensa de teste registrada com motivo, 4 aprovação para publicar, 5 publicação como versão nova vigente, 6 histórico completo, com a versão anterior guardada para voltar atrás. Aprovação para testar e aprovação para publicar são aprovações distintas, cada uma com alçada própria registrada. Teste de preço, promessa, escopo, envio fora de padrão, gasto ou fechamento só começa com sim de Thomas na aprovação para testar. Histórico nunca é editado. Voltar atrás cria versão nova, não apaga a anterior.

Fluxo de decisão também vira regra única em todo o sistema: sinal captado com fonte e hora, caminho aprovado escolhido, dono e prazo definidos, execução com prova. Se o sinal não cabe em caminho aprovado, se o valor sai da faixa permitida, se o prazo estoura ou se envolve preço, promessa, escopo, gasto, envio fora de padrão, apagar ou fechar negócio, é exceção e sobe para Thomas com contexto pronto, opções e recomendação. Nada fica esperando em silêncio.

## Índice
1. [01-visao-e-promessa.md](01-visao-e-promessa.md)
2. [02-oferta-1000-e-downsell-380.md](02-oferta-1000-e-downsell-380.md)
3. [03-nichos-pelicula-refrigeracao.md](03-nichos-pelicula-refrigeracao.md)
4. [04-tres-camadas-cerebros.md](04-tres-camadas-cerebros.md)
5. [05-fluxo-macro-disparo-ate-anos.md](05-fluxo-macro-disparo-ate-anos.md)
6. [06-usuarios-areas-permissoes.md](06-usuarios-areas-permissoes.md)
7. [07-agentes-construtores-e-operando.md](07-agentes-construtores-e-operando.md)
8. [08-telas-imagem-primeiro.md](08-telas-imagem-primeiro.md)
9. [09-dados-banco-modelo.md](09-dados-banco-modelo.md)
10. [10-integracoes-canais-bloqueio.md](10-integracoes-canais-bloqueio.md)
11. [11-qualidade-qa-anti-loop.md](11-qualidade-qa-anti-loop.md)
12. [12-seguranca-juridico-lgpd.md](12-seguranca-juridico-lgpd.md)
13. [13-operacao-ciclos-escala.md](13-operacao-ciclos-escala.md)
14. [14-financeiro-contrato-renovacao.md](14-financeiro-contrato-renovacao.md)
15. [15-roadmap-construcao.md](15-roadmap-construcao.md)
16. [16-arquitetura-e-stack.md](16-arquitetura-e-stack.md)
17. [17-especificacao-de-codigo.md](17-especificacao-de-codigo.md)
18. [18-modelo-de-dados-fisico.md](18-modelo-de-dados-fisico.md)
19. [19-api-completa.md](19-api-completa.md)
20. [20-integracoes-detalhadas.md](20-integracoes-detalhadas.md)
21. [21-telas-aceite-e-estados.md](21-telas-aceite-e-estados.md)
22. [22-contratos-de-agentes.md](22-contratos-de-agentes.md)
23. [23-operacao-runbooks.md](23-operacao-runbooks.md)
24. [24-juridico-contrato-lgpd.md](24-juridico-contrato-lgpd.md)
25. [25-roadmap-dependencias-e-tetos.md](25-roadmap-dependencias-e-tetos.md)
26. [26-teste-de-aceitacao-final.md](26-teste-de-aceitacao-final.md)
27. [27-checklist-completude-e-decisoes.md](27-checklist-completude-e-decisoes.md)
28. [28-consolidacao-pos-auditoria.md](28-consolidacao-pos-auditoria.md)
29. [telas/README.md](telas/README.md), um arquivo por tela

## Regra de leitura
Decisão de Thomas vence inferência. Proposta marcada como proposta não é decisão. Número, prazo, limite e cadência que não estão na lista de decisões fechadas acima são proposta ou referência inicial, marcados como proposta, referência ou exemplo onde aparecem, e só viram regra vigente ou promessa ao cliente depois de aprovados e publicados como versão vigente da variável, entrando na ficha e no contrato do cliente. Exemplos de número em proposta, não decisão: teto de conversa de IA, prazo de aviso de quente, prazo de onboarding, horas humanas por cliente, graça e pausa por atraso, prazo de exportação, dia de fechamento do relatório, escopo e prazo do downsell além do pagamento único. Janela de conversa de 24 horas e limite de não tocar depois das 20h30 são regra vigente da operação de disparo, não proposta nova desta documentação. Dado mocado nunca aparece como real. Gastar, enviar fora de padrão aprovado, apagar, mudar preço e fechar negócio precisam de sim específico de Thomas na hora.
