# Nyroh, núcleo do ecossistema

Mecanismos executáveis dos 18 itens aprovados por Thomas em 27/12/2026.
Comece por `ROADMAP.md`, depois `docs/BLUEPRINT.md` e `estado/ESTADO.md`.
A matriz de estado fica em `estado/MATRIZ.md`.

Teste completo:

```bash
python3 scripts/ci_local.py
```

Sem dependência externa nesta base, só biblioteca padrão do Python.

## O que está provado aqui dentro

- Mecanismo executável dos 18 itens em `src/nyroh_core/`, com teste
  automatizado de caminho feliz, erro e trava.
- Fonte única selada e assinada pelo owner, banco canônico com
  sessão e ator validados, exceção de preço owner-only, leitura
  governada do supervisor com sessão, sandbox bubblewrap real
  provada por sonda e SLA de suporte em horário comercial.
- Variáveis da implantação: `NYROH_FONTE_SEGREDO`, mínimo 32
  caracteres, assina e confere a cadeia da fonte, sem ele versão
  além do bootstrap não publica nem carrega. `NYROH_BWRAP_CAMINHO`
  opcional aponta o bubblewrap, sem bwrap nenhuma peça executa.
  O CI declara segredo de teste próprio, produção define o dela.
- CI local verde é a prova interna. O número de testes, a cobertura
  por módulo e o manifesto de arquivos saem da execução do script,
  não deste texto.

## O que não está provado aqui dentro

- CI remoto: o workflow `.github/workflows/ci.yml` está escrito e chama
  o mesmo script, mas nenhuma execução no GitHub é afirmada aqui. Prova
  remota só existe quando o GitHub executar e o resultado for lido.
- Integração real com provedor: Meta, Google, WhatsApp, pagamento e
  conta de cliente continuam desligados até conta, credencial e
  aprovação específicas de Thomas.
- Produção: sem deploy, sem hospedagem, sem front oficial e sem cliente
  real operando nesta base. Resultado de venda e receita não nascem de
  teste verde.
- Gastar, enviar para fora, apagar legado e fechar negócio continuam
  fora desta base, só com aprovação específica.
