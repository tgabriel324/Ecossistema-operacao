# Plano de migracao do gestor de trafego para o esqueleto 2026-12-18.1

Estado: plano e compatibilidade de leitura. Nenhum arquivo de `~/workspace/gestor-trafego-agente/` foi modificado nesta atualizacao do esqueleto.

## Compatibilidade conferida por leitura

Comando:

```bash
python3 ~/workspace/agente-molde-perfeito/fabrica.py compatibilidade-trafego
```

Arquivos esperados: README.md, package.json, src/adapters.js, src/operacao.js e tests/gestor-trafego.test.js. A compatibilidade so declara pronto para migracao quando todos existem. Isso nao prova conta real ligada.

## Migracao segura, quando Thomas aprovar aplicar

1. Congelar lista do que muda e criterio de pronto.
2. Ler manifesto, cerebro especifico de trafego, estado e testes sem sobrescrever.
3. Criar backup versionado fora da pasta do agente.
4. Aplicar primeiro em copia com `aplicar_migracao_em_copia`.
5. Adicionar somente pecas universais ausentes: wake padrao, autocriacao, piloto, qualidade e desejo, contorno, fontes e identidade, substituto e plantao.
6. Preservar cerebro especifico de trafego, regras de Google, Meta, YouTube e native, estado real e credenciais.
7. Rodar regressao do gestor de trafego e do esqueleto.
8. Auditor diferente confere matriz sim, parcial e nao.
9. Se quebrar, rollback pelo backup. Se passar, aplicar na pasta real somente com aprovacao especifica quando houver efeito externo.

## Decisoes externas com dono

- Ligar conta real de anuncio ou token somente leitura: Thomas.
- Agendar chamador recorrente e canal de alerta: Thomas.
- Gastar, publicar campanha, enviar mensagem externa, apagar ou fechar negocio: Thomas, aprovacao especifica na hora.
