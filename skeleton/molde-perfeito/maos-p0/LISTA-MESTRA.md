# Lista mestra congelada, maos P0 dos agentes, 17/12/2026

Missao aprovada por Thomas em 17/12/2026: construir as maos P0 executaveis do molde de agente, com codigo Python de biblioteca padrao, testes automatizados e ligacao ao esqueleto atualizado.

## Regras da missao

- Sem enviar mensagem externa, sem gastar, sem apagar, sem fechar negocio.
- Sem travessao gigante em texto novo.
- Script so mecanico, repetido e verificavel. Julgamento, identidade, copy, diagnostico e sinal humano continuam com IA, agente e Thomas.
- Reaproveitar o que existe: qa_gate_molde.py do molde, cortex.py do cortex proprio, scripts do DataStorm em workspace/datastorm-pipeline/scripts (identidade, qa_expandido, relogio, vigia_alerta, metrica, censo). Nao duplicar inteligencia deles; as maos sao genericas e mecanicas.
- Estado honesto: construido e testado localmente nao e ligado em operacao real.
- Teto: 2 voltas de correcao. Nao zerou no teto, parar e relatar sim, parcial e nao com evidencia e decisao de Thomas.
- Auditor diferente confere depois. O construtor nao e auditor de si mesmo.

## Criterio de pronto geral

Cada item P0 so fecha com: codigo executavel, caso bom e caso ruim em teste automatizado rodando, leitura de volta do resultado gravado quando houver estado, e limite honesto declarado. Parcial nunca conta como pronto.

## Ordem grave primeiro

Seguranca, depois dinheiro, depois fluxo do cliente, depois detalhe. Dentro da lista P0 numerada pelo pedido, a ordem de construcao e de conferencia segue esta prioridade:

### Seguranca

- 5. Policy engine deterministico: permitir, negar ou pedir aprovacao para gasto, envio externo, exclusao, fechamento, destino novo, horario fora da janela, orcamento estourado, dado pessoal e promessa proibida. Aprovacao ligada ao hash exato da proposta. Testes tentando burlar.
- 6. Tool gateway com catalogo aprovado e idempotencia: schema simples, permissao, efeito colateral, custo, versao. Execucao apenas simulada ou registrada localmente. Fora do catalogo, negada. Mesma chave nao duplica efeito.
- 4. Contrato de delegacao executavel: reprova sem missao, contexto, fontes, entrada, saida, criterio de pronto, prova, ferramentas permitidas, proibicoes, orcamento, prazo, parada, escalada e dono final.
- 1. Montador de pacote de contexto por missao: pacote pequeno com objetivo, fontes obrigatorias, regras, travas, decisoes, erros antigos, criterio de pronto, prova, orcamento, parada e dono. Fonte obrigatoria faltando recusa ou marca lacuna, nunca inventa.

### Dinheiro e fluxo do cliente

- 3. Fila duravel SQLite: claim atomico, lease com expiracao, heartbeat, prioridade, prazo, cancelamento, dead letter, dono unico por entidade.
- 2. Blackboard tipado persistente: objetivo, lista mestra, fato, evidencia, hipotese, decisao, bloqueio, risco, resultado, verificacao, efeito. Hipotese nao vira fato sem verificacao registrada.
- 7. QA objetivo: identidade, texto, front e servidor, com limite declarado do que nao prova sem browser.
- 8. Dataset de falhas reais com runner: logo errada, foto errada, lead duplicado, janela vencida, mensagem fora de padrao, vigia parado em silencio, parcial vendido como pronto, travessao gigante, preco em site de cliente, identidade sem fonte. Runner reporta sim, parcial e nao por caso.
- 9. Trace completo e custo por sucesso verificado: sem sucesso verificado, nao informado, nunca zero enganoso.
- 10. Painel de saude do squad por CLI: fila, dono, bloqueio, janela, duplicidade, loop, custo, qualidade, erro repetido, vigia por heartbeat. Sem heartbeat, parado ou desconhecido, nunca inventar vivo.

### Detalhe que vira padrao

- 11. Biblioteca de skills carregaveis: diagnostico, identidade, PDF, site, follow-up, QA, pesquisa, oferta, call, fechamento. Cada uma com objetivo, entrada, saida, fontes, passos, travas, prova, metrica e quando nao usar. Indice carregavel por codigo.
- 12. Boilerplates vivos: site premio, PDF diagnostico, oferta, empresa, comunidade, front, backend, agente especialista. Gerador simples com variavel provada, checklist, QA, exemplo bom e ruim. Trava contra preenchimento sem fonte. Nada generico para cliente real.

### Ligacao obrigatoria

- README do molde e README dos especialistas com caminho das maos P0, como rodar, testes e limites.
- AGENTE dos 13 especialistas apontando as maos P0 que cada um usa, sem fingir fila real ligada em producao. Manifesto mexido so se necessario, e qa_gate continua aprovando os 13.
- Boilerplate de empresa com referencia curta.
- QA do construtor: todos os testes novos, dataset de falhas, qa_gate_molde.py no exemplo bom, no ruim e nos 13 manifestos, JSON valido, busca por travessao gigante literal nos arquivos novos e alterados, leitura de volta dos principais.

## Fora do escopo desta missao

Ligar fila real em producao, enviar qualquer mensagem, gastar, apagar, fechar negocio, prometer resultado, substituir julgamento de IA ou de Thomas por script.
