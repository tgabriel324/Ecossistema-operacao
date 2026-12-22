# Lista mestra congelada, ecossistema Nyroh de agentes

Autorizacao de Thomas em 19/12/2026: criar todos os agentes da operacao
assinatura de R$ 1.000 para atender 1.000, 2.000 clientes, sem pressa,
qualidade maxima, mantendo e criando o ecossistema.

## Teto fechado por frente
- Maximo 3 voltas de correcao por agente.
- Grave primeiro: seguranca, dinheiro, fluxo do cliente, depois detalhe.
- Detalhe menor vira pendencia com dono, nao abre volta nova.
- Auditor diferente de quem construiu, olho de dono.
- Matriz sim, parcial, nao com evidencia. Parcial nunca vira pronto.
- Decisao externa com dono e o unico resto fora do 100% interno.

## Agentes
1. Arquiteto
2. Auditor Guardiao
3. Gestor de trafego
4. Gestor de cliente
5. Gestor de onboarding
6. Funil e oferta
7. Producao premium, site SEO GEO social
8. Reputacao
9. Financeiro e cobranca
10. Suporte e sucesso
11. Dados e aprendizado
12. Operacao e fila

## Criterio de pronto interno por agente
- Casa propria: front, banco, fila, scripts, cerebro, lista mestra.
- Regra de dominio propria executavel, nao texto solto.
- Consome e emite evento pelo nucleo comum leve.
- Falha fechada: gastar, enviar externo, apagar e fechar negocio sem
  aprovacao registrada do Thomas bloqueiam e pedem aprovacao.
- Wake so no importante. Vigia barato silencioso sem novidade.
- Autocriacao governada: erro repetido vira script barato testado,
  auditor diferente aprova, registro com revogacao.
- Teste executavel passando, dado gravado e relido.
- Front claro, clean, numero grande, uma acao, exemplo marcado exemplo.
- Peca existente reutilizada por referencia, sem reinventar.

## Fora do 100% interno, decisao externa com dono
- Piloto com cliente real, conta real, dinheiro real: dono Thomas.
- Publicar front, conectar BM, Google, Meta, WhatsApp real: dono Thomas.
- Gateway, contrato, nota fiscal, CNPJ: dono Thomas.

## Escala, enxurrada sem dar pau, reforco de Thomas
- Fila duravel no nucleo, dedup e idempotencia por id de evento.
- Limite de lote no consumo, retry com espera, dead letter no teto.
- Script barato vigia, wake so fogo.
- Front fogo primeiro, numero grande, uma acao.
- Backup com hash, rollback recusado se backup corrompido, prova relida.
- Teste de carga exemplo marcado em testes/carga.py: 200.000 eventos
  publicados, repeticao inteira dedupada, consumo em lote, dead
  letter, backup e rollback provados. Relatorio em
  relatorios/carga-exemplo.json.
- Sem prova de carga nao chamar pronto para milhares. Carga local
  exemplo nao e producao: publicar, conta real e piloto seguem
  decisao externa com dono Thomas.

## Atualizacao 19/12/2026, distribuidor de pecas
13. Bibliotecario distribuidor de pecas, casa propria, dono unico.
Criterio: vigia de boilerplate com silencio sem novidade,
classificacao por destino versao compatibilidade e risco, candidato
separado, Guardiao com teste print dado relido e auditor diferente,
promocao por ponteiro, rollback, peca ruim barrada, prova local
ponta a ponta. Publicar e ligar em producao segue decisao externa
com dono Thomas.
