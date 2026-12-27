# Blueprint do núcleo Nyroh

## Usuários
- Thomas: decide, aprova o sensível e fecha. Vê gargalo, decisão pendente, dono e prazo.
- Operação Nyroh: executa entrega, tráfego, suporte e cobrança dentro das travas.
- Cliente: entrega só o essencial, aprova o que só ele pode aprovar e acompanha prova e dinheiro.
- Auditor: confere sem executar, devolve matriz ao supervisor.

## Permissões
- Papéis separados, tenant por cliente, sessão com validade, senha só em hash.
- Gastar, enviar, apagar e fechar exigem aprovação específica, de uso único e amarrada à ação.
- Toda mudança de estado relevante grava auditoria.

## Fluxo do dinheiro e da decisão
Anúncio ou canal gera conversa. Conversa qualificada gera orçamento. Orçamento gera venda. Venda gera fatura, entrega, prova, retenção ou saída nomeada. Cada passagem tem dono, prazo, estado e prova.

## Telas
Nenhuma tela nova nesta camada. Front oficial continua decisão separada, com imagem primeiro. O núcleo expõe dados para painel vivo e placar, sem inventar experiência visual.

## Design system
Tokens base claros e limpos ficam no núcleo para uso futuro. Nenhuma tela é declarada pronta por token.

## Dados e estados
Fonte única, cérebros, missões, onboarding, timeline, tickets, placar, retenção, cobrança, usuários, sessões, aprovações e peças de autocriação têm esquema e transição nomeados.

## Integrações
Meta, Google, WhatsApp e pagamento entram por contrato de dados e adaptador. Sem conta, credencial e aprovação, integração é declarada não ligada. Fixture nunca vira dado real.

## QA e operação
Lista mestra são os 18 itens. Teste local completo, CI, auditor diferente, checkpoint por camada, vigia de silêncio e matriz sim, parcial e não.
