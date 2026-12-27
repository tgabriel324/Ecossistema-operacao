# Roadmap Nyroh, ecossistema em camadas

Data de abertura: 27/12/2026.
Decisão de Thomas: criar roadmap, executar sem pressa, chamar Thomas só quando a decisão for dele.
Regra de fechamento: parcial nunca vira pronto. Cada camada fecha com teste executável, dado gravado e relido quando houver estado, e auditor diferente de quem executou.

## Ordem congelada

### Camada 1, verdade e comando
1. Fonte única da verdade: preço, oferta, horário, SLA e regra de decisão em um registro versionado.
2. Supervisor mecânico: missão, dono, prazo, prova, checkpoint, handoff confirmado, vigia e painel por estado gravado.
3. Três cérebros como dado: mãe, nicho e cliente, com versão e precedência de conflito.

### Camada 2, entrega
4. Onboarding comercial estruturado.
5. Social editorial por nicho, com métrica de dinheiro e coleta única de prova.
6. Site, SEO, GEO e Google com validadores e painel de prompts.
7. Tráfego com contrato único e um motor de decisão.
8. CRM com linha do tempo única por cliente.
9. WhatsApp com classificação e rascunho supervisionado.
10. Suporte com SLA único e qualidade medida.

### Camada 3, dinheiro
11. Placar único de dinheiro, com gargalo, decisão, dono e prazo.
12. Retenção como máquina de estados, com taxonomia de saída e coorte.
13. Cobrança como máquina de estados, com reconciliação completa.

### Camada 4, base provada
14. Banco, login, papéis, tenant, backup e restauração em código.
15. Teste automático completo, local e CI.
16. Autocriação com teste, auditor, promoção, revogação e aprovação de uso único.
17. Poda por índice vigente e superado, sem apagar histórico sem decisão de Thomas.
18. Núcleo base mínimo reutilizável, sem agente na base.

## Critério de pronto por item

- Código ou mecanismo executável, não só documento.
- Teste automatizado cobrindo caminho feliz, erro e trava.
- Estado gravado e relido quando o item guarda estado.
- Fonte legada citada como referência, sem fingir que foi migrada quando não foi.
- Auditor diferente devolve matriz sim, parcial e não ao supervisor.
- Furo volta para correção no mesmo ciclo. Decisão externa fica nomeada com dono.

## Limites permanentes

- Gastar, enviar para fora, apagar e fechar negócio só com aprovação específica de Thomas.
- Integração real com conta de cliente, provedor de pagamento, Meta, Google e WhatsApp não nasce nesta rodada sem credencial, conta e aprovação próprias.
- Front novo não nasce sem blueprint fechado e imagem primeiro. Esta rodada constrói mecanismo e núcleo, não inventa tela.
- Legado não é apagado. Poda aqui significa índice, classificação e rota canônica.

## Estado

O estado vivo fica em `estado/ESTADO.md`. A matriz fica em
`estado/MATRIZ.md`, separando mecanismo interno provado por teste do
que continua externo e sem prova.

## Interno provado, externo pendente

Interno, provado por execução neste repositório: mecanismo dos 18
itens, fonte selada, banco canônico com ator validado, SLA comercial,
testes e CI local com piso de cobertura de 85 por cento por módulo.

Externo, sem prova aqui e com dono nomeado em `estado/MATRIZ.md`:
execução remota do CI no GitHub, contas e credenciais reais, integração
com Meta, Google, WhatsApp e pagamento, deploy e hospedagem, front
oficial com blueprint e imagem primeiro, cliente real operando,
resultado de venda, gasto, envio, apagar legado e fechar negócio.
Teste verde interno nunca é apresentado como prova externa.
