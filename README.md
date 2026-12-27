# Nyroh OS

Sistema da **Nyroh** para empresas locais: contatos, orçamentos, vendas, aprovações e agentes num lugar só.
Oferta: R$ 1.000 por mês sem fidelidade. Entrada menor: R$ 380 em pagamento único. A verba de anúncio é separada e paga direto nas contas do cliente.

> **Repositório público.** Torne privado antes de colocar qualquer processo confidencial. Nunca suba `.env`, banco (`data/`), token, sessão ou dado de cliente.

## Como as partes se ligam

```
Cliente e equipe  ->  src/ (telas)  ->  server/ (regras, banco, IA, canais)
                                           |
                                           v
                              services/nucleo (Python)
                              packages/nyroh-core   decide, trava, aprova, registra
                              agents/ecossistema    13 casas que reagem aos eventos
```

- **`packages/nyroh-core` é o coração.** Dinheiro, permissão, aprovação e registro passam por ele.
- **O app é a tela.** Se o núcleo cair, os avisos ficam guardados e saem quando ele voltar. O que depende dele para, não inventa.
- **A IA é trocável:** Claude, Gemini ou qualquer serviço compatível. Ela prepara a resposta. Quem envia é gente, até a IA provar que pode.
- **O Claude também pode ser o cérebro por fora:** `npm run mcp` abre o Nyroh como ferramenta, com as permissões de quem entrou.

## Rodar

Precisa de Node 24 e Python 3.12.

```bash
npm install
cp .env.example .env
npm run dev
```

`npm run dev` usa dados de exemplo, sempre marcados EXEMPLO. Em produção (`NYROH_ENV=production`) não há dado de exemplo nem troca rápida de papel: `npm run build && npm start`.

## Conferir

```bash
npm run conferir
```

É o mesmo comando do CI. A parte de sandbox do núcleo só roda em Linux com `bubblewrap`; em outro sistema ele avisa que não rodou.
`npm run provar` mede a qualidade da IA nas conversas de `evals/`. Com chave configurada, esse comando gasta dinheiro.

## Ligar o mundo de fora

Tudo vem desligado. Cada bloco do `.env.example` diz o que preencher. Depois, na tela **Qualidade**, diga de qual cliente é cada número ou conta.

| Conexão | Estado |
|---|---|
| WhatsApp oficial | código pronto e testado com servidor de mentira; falta a conta |
| Pagamento (Asaas) | recebe confirmação; falta a conta. Não cobra ninguém sozinho |
| Gasto Meta e Google | só leitura; falta a chave |
| IA | falta a chave e a prova com conversas reais |
| E-mail | falta o servidor de envio |

## Onde está cada coisa

1. [Comece aqui, Raphael](docs/entrada-raphael/00-COMECE-AQUI.md)
2. [Operação depois da entrada](docs/entrada-raphael/01-operacao/OPERACAO-POS-ENTRADA.md)
3. [Sistema Nyroh](docs/sistema/README.md): oferta, nichos e fluxo
4. [Inteligência](docs/inteligencia/README.md)
5. [Agentes](agents/ecossistema/README.md)
6. [Estado e cobertura](docs/ESTADO-E-COBERTURA.md): o que está pronto, parcial e não feito
7. [O que falta trazer da máquina antiga](docs/ARQUIVOS-QUE-FALTAM.md)
8. [Arquivo histórico](archive/README.md)
9. [Integração do roadmap](docs/INTEGRACAO-NYROH-ROADMAP.md): os 18 itens, peça por peça

Arquivo importado que mudar precisa de motivo: `python scripts/verify_manifest.py --registrar "motivo"`.
