# Estado e cobertura

Atualizado em 27/12/2026. Parcial nunca é tratado como pronto. A mesma lista aparece na tela Qualidade.

## Matriz honesta

| Área | Item | Estado | Prova ou o que falta | Dono |
|---|---|---|---|---|
| Acesso | Login, segunda etapa, recuperação de senha e 9 papéis | sim | tests/http.ts e server/auth.ts |  |
| Acesso | Cliente nunca vê outro cliente nem custo interno | sim | Testado pela API com dois clientes |  |
| Acesso | Limite de tentativas e bloqueio de endereço interno | sim | server/security.ts, testado |  |
| Banco | Banco local com cópia do app e do núcleo juntos | sim | Cópia e volta testadas; são dois arquivos |  |
| Banco | Cópia automática fora da máquina | nao | A cópia fica no mesmo disco. Falta escolher para onde mandar | Thomas |
| Telas | 8 telas do cliente e 7 internas, no celular e no computador | sim | Conferidas no navegador com dado de exemplo |  |
| Operação | App ligado ao núcleo: aprovação, preço e registro num lugar só | sim | Testes do app rodam com o núcleo de verdade |  |
| Operação | 13 casas reagindo aos eventos do app | sim | Testes das casas e ponta a ponta |  |
| IA | IA trocável, com ferramentas, custo por decisão e limite por cliente | parcial | Código e testes prontos; falta a chave da IA e a prova com conversas reais | Thomas |
| IA | Script novo rodando isolado em produção | parcial | O núcleo isola no Linux. O teste de script do app ainda usa isolamento fraco | Engenharia |
| Integrações | WhatsApp, pagamento e gasto de anúncio com conta de verdade | nao | Código testado com servidor de mentira; falta conta e chave | Thomas / Cliente |
| Integrações | Google Meu Negócio, publicação de site e DataStorm | nao | Ainda sem código | Thomas |
| Repositório | Um comando confere tudo e o CI usa o mesmo | sim | scripts/conferir.py |  |
| Repositório | Repositório do GitHub privado | nao | Configuração na conta do GitHub | Thomas |
| Integração | Os 18 itens do roadmap ligados ao app, com ponte de decisão, trava e teste | parcial | docs/INTEGRACAO-NYROH-ROADMAP.md; vigia, tráfego e retenção da ponte ainda não são chamados pelo app | Thomas |
| Prova | Auditoria por outra pessoa com um cliente real | nao | Falta um cliente piloto | Thomas / Raphael |

## Regras

- `EXEMPLO` nunca é exibido como dado real.
- `NYROH_ENV=production` não carrega dados de exemplo nem troca rápida de papel.
- Nenhum segredo, banco vivo ou dado real de cliente deve entrar no Git.

## Inteligência vigente (24/12/2026)

- [Inteligência Nyroh](inteligencia/README.md) concentra a inteligência P0 consolidada e os registros P1/P2 com critério de entrada.
- Foco: Raphael e Luiz entregarem pós-entrada com qualidade máxima, sem dado fingido e com prova.
- Sanitização: sem leads, telefones, e-mails, conversas, contas, chaves, sessões ou cliente identificável.
- Repositório segue público por decisão de Thomas em 24/12/2026; privatizar depois continua pendente com dono Thomas.
