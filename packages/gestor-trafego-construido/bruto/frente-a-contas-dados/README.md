# Frente A, contas e dados, gestor de trafego bruto

Itens 1, 2, 6 e 7 da lista mestra bruta de 18/12/2026. Node maior ou igual a 20, CommonJS, zero dependencia externa. Dry-run e o padrao. Nada aqui gasta, publica ou envia sem as travas abaixo, e nenhuma conta real foi tocada na construcao.

Conceitos reaproveitados da base sem editar a base: aprovacao com valor, canal, publico e texto exatos da fila em `src/operacao.js`, regra matar, manter e escalar de `src/analise.js`, escrita atomica com temporario e rename de `src/store.js`, gasto sem conversao do vigia existente.

## Arquivos

- `src/aprovacoes.js`: registro de aprovacoes em `data/aprovacoes.json`, escrita atomica, hash sha256 da acao canonica.
- `src/adaptadores.js`: adaptadores Meta Marketing API e Google Ads API em forma oficial, fetch injetavel.
- `src/banco.js`: banco proprio do agente em `data/eventos.jsonl` mais `data/estado.json`.
- `src/motor-teste.js`: teste pre-registrado em `data/testes.json`, simulacao mata, mantem e escala.
- `src/vigia.js`: vigia barato sem IA, alertas em `data/alertas.jsonl`, estado em `data/vigia-estado.json`.
- `src/util.js`: hash canonico, redacao de segredo, escrita atomica, validacao.
- `bin/demo.js`: demo local marcada exemplo, grava e rele em `data/exemplo/`.
- `tests/`: testes com `node --test`, mock de fetch, diretorio temporario.

## Item 1, adaptadores com trava

Rotas:

- Meta: leitura em `GET /{versao}/act_{conta}/insights` com campos de campanha, gasto, impressoes, cliques e actions. Criar em `POST /act_{conta}/campaigns` com `status: PAUSED` forcado e `daily_budget` em centavos. Publicar, pausar e matar em `POST /{campanha}` com status ACTIVE, PAUSED e ARCHIVED. Escalar com `daily_budget` novo em centavos.
- Google: leitura em `POST /{versao}/customers/{cliente}/googleAds:searchStream` com GAQL de campanha e `cost_micros` convertido para centavos. Criar em `googleAds:mutate` com orcamento temporario e campanha `status: PAUSED` forcado, `amountMicros` em micros. Publicar, pausar e matar em `campaigns:mutate` com ENABLED, PAUSED e REMOVED. Escalar em `campaignBudgets:mutate` com `amount_micros` novo, exige `orcamento_ref` na forma `customers/id/campaignBudgets/id`.

Travas duras, nesta ordem:

1. Token literal em config e recusado na construcao do adaptador.
2. Dry-run padrao. Modo real exige `dryRun: false` e `permitirReal: true` juntos.
3. Criar campanha forca pausada mesmo se o pedido trouxer outro status.
4. Publicar, pausar, escalar e matar consomem aprovacao registrada de Thomas, inclusive em dry-run. A aprovacao amarra por hash a acao, o canal, a conta, a campanha, o orcamento quando houver, o valor em centavos, o publico e o texto exatos. Divergiu um campo, recusa antes do fetch. Aprovacao consumida nao repete, replay recusado. Aprovacao expirada recusa.
5. Sem token em modo real, erro antes de qualquer fetch.
6. Token nunca vai para log, retorno ou erro. Erro da API passa por redacao do valor do token e de padroes de credencial. Previa dry-run nao carrega header nenhum.
7. Aprovacao consome antes da chamada externa. Se a chamada falhar, a aprovacao queima e Thomas aprova de novo. Falha fechada.

Previa sem aprovacao: `simularCriarPausada`, `simularAcao` e `simularMetricas` mostram a requisicao exata e o hash da acao, para Thomas aprovar sabendo o que assina.

### Como ligar token pelo cofre ou env, sem expor

Token nunca entra em codigo, chat, memoria, log ou arquivo deste pacote. Duas rotas:

- Cofre, preferida: injetar `tokenProvider`, funcao que le o cofre no processo e devolve o valor so em memoria. No Google, tambem `developerTokenProvider`. O adaptador usa o valor no header e redige de qualquer saida.
- Env nomeada: definir no ambiente do processo, fora do repositorio, `META_ACCESS_TOKEN`, `GOOGLE_ADS_ACCESS_TOKEN` e `GOOGLE_ADS_DEVELOPER_TOKEN`, ou nomear outra env em `envToken` e `envDeveloperToken`. O codigo le `process.env` na hora da chamada e nunca imprime o valor.

Exemplo de ligacao, sem valor nenhum:

```js
const { criarAdaptadorMeta, criarRegistroAprovacoes } = require('./src');
const aprovacoes = criarRegistroAprovacoes({ dir: 'data' });
const meta = criarAdaptadorMeta({
  dryRun: true,
  aprovacoes,
  tokenProvider: async () => lerDoCofre('meta_access_token'),
});
```

Ligar de verdade, com conta e token reais, e decisao externa com dono Thomas, ver matriz.

## Item 2, banco proprio e relatorio

Eventos: `gasto`, `clique`, `conversa`, `lead_qualificado`, `reserva`, `venda` e `cancelamento`. Cada evento tem `id` de idempotencia obrigatorio, `ocorrido_em` ISO, canal, conta, campanha e anuncio por referencia, `valor_centavos` inteiro nos tipos de dinheiro, `quantidade` nas contagens e origem marcada com `utm_source`, `utm_medium`, `utm_campaign`, `utm_term`, `utm_content` e `codigo`. Origem tambem entra por `origem_url`, com UTM e codigo extraidos da query.

Regras:

- Mesmo id com mesmo conteudo nao duplica. Mesmo id com conteudo diferente e conflito e recusa, sem gravar nada do lote.
- Lote valida tudo antes de gravar. Um evento invalido derruba o lote inteiro.
- Campo de segredo ou dado pessoal direto, como token, senha, email, telefone e CPF, e recusado. Lead entra por `lead_ref`, referencia sem dado pessoal.
- Escrita atomica: temporario no mesmo diretorio, fsync e rename. `estado.json` guarda total e hash do `eventos.jsonl`, e `conferir()` rele e bate total, hash e unicidade de id.
- Relatorio gasto contra voltou: gasto, cliques, conversas, leads qualificados, reservas, vendas, cancelamentos, voltou igual a venda menos cancelamento, saldo, ROAS, custo por lead qualificado e CPA, com quebra por canal, campanha e origem. Reserva nao entra no voltou, so venda entra, e cancelamento maior que venda aparece marcado.
- Premissa registrada: um escritor por vez. A reescrita atomica do JSONL inteiro e simples e provavel neste tamanho, e nao e banco para volume grande nem para varios processos escrevendo juntos.

CRM continua fonte de verdade de dinheiro fora daqui. Este banco guarda o ingerido com origem e prova de releitura. Ligar webhook, CRM e destino em tempo real e integracao fora desta frente.

## Item 6, motor de teste

Pre-registro obrigatorio antes do gasto: `hipotese`, `variavel_unica`, canal, campanha, `verba_total_centavos`, `diferenca_grossa_percentual`, janela minima em horas, corte com gasto minimo e CPA ou custo por lead maximo, escala com gasto minimo, conversoes minimas e CPA maximo ou ROAS minimo. A regra fica amarrada por hash em `data/testes.json`. Mesmo id com regra diferente e conflito. Avaliar com regra adulterada recusa.

Diferenca grossa e a banda morta em volta do alvo. Com banda de 50 por cento e CPA alvo de corte de R$ 100, so mata com CPA de R$ 150 para cima. Com CPA alvo de escala de R$ 200, so escala com CPA de R$ 100 para baixo e conversoes minimas provadas. No meio, mantem. Gasto abaixo do minimo de corte mantem por dado insuficiente. Verba total esgotada sem regra de escala mata. Decisao matar e escalar exige aprovacao, `acao_automatica` e sempre falso. O motor decide e sugere percentual de aumento, quem executa e o adaptador com aprovacao do item 1.

## Item 7, vigia barato

Script sem IA, so fogo acorda:

- `gasto_sem_sinal`: gasto no limiar ou acima, padrao R$ 150, sem conversa, lead qualificado nem venda.
- `campanha_comendo_verba`: gasto em 90 por cento do orcamento diario ou acima sem sinal forte, ou ritmo da ultima hora no limiar sem sinal nenhum.
- `queda`: CTR cai 50 por cento ou mais contra o periodo anterior, com impressoes minimas.
- `reprovado`: campanha ou anuncio com status reprovado, disapproved, rejected ou with_issues.
- `lead_quente_sem_resposta`: lead quente sem resposta ha mais de 5 minutos. No limite exato de 5 minutos nao acorda, passou acorda.

Sem fogo, silencio e nenhum alerta gravado. Fogo grava em `data/alertas.jsonl` com escrita atomica e rele. Mesmo fogo no mesmo dia nao acorda duas vezes. Janela de horario configuravel, padrao 08:00 a 21:00 no relogio local do processo, com `hora_local` injetavel para teste. Fora da janela o alerta grava e fica retido, acordar espera a janela, salvo `acordar_fogo_fora_janela: true` expresso. Quem acorda a IA e entrega o alerta e integracao fora desta frente.

## Como rodar

```bash
npm test
npm run demo
```

A demo e exemplo local em dry-run, sem token, sem fetch e sem aprovacao fingida. Grava e rele em `data/exemplo/` e imprime previa de campanha pausada, relatorio gasto contra voltou, simulacao mata, mantem e escala, e silencio do vigia sem fogo.

## Matriz honesta, sim, parcial, nao

| Item | Estado | Evidencia | Lacuna |
| --- | --- | --- | --- |
| 1 Adaptadores Meta e Google | Parcial | Testes com fetch mock provam forma oficial, campanha sempre pausada, aprovacao por hash consumida uma vez, trava sem token, token fora de log, retorno e erro, metricas normalizadas | Sem conta nem token real, nada foi validado contra a API viva. Objetivo, categoria especial e estrutura de conjunto e anuncio do Meta estao simplificados. Google exige orcamento, palavra, anuncio e conversao para campanha completa, aqui so orcamento e campanha pausada. Hash amarra campos exatos, mas nao prova identidade de quem gravou a aprovacao |
| 2 Banco e relatorio | Sim local, parcial tempo real | Testes provam os 7 tipos, idempotencia, conflito, lote atomico, origem UTM e codigo, gravar e reler em instancia nova, relatorio batendo com prova de hash | Ingestao e chamada local. Webhook, CRM e destino em tempo real nao ligados. Um escritor por vez, reescrita do JSONL inteiro nao escala para volume grande |
| 6 Motor de teste | Sim em simulacao | Testes provam pre-registro com hash, regra trocada recusada, mata, mantem e escala nos limiares grossos, verba esgotada, escala sem conversao recusada | Executar matar e escalar de verdade depende do item 1 ligado e de aprovacao por acao. Limiares sao premissa de quem registra o teste, nao verdade de mercado |
| 7 Vigia barato | Sim local, parcial fonte viva | Testes provam silencio sem fogo, os 5 fogos, limite de 5 minutos, janela com retencao, gravar, reler e nao reacordar | Fonte de campanhas e leads em tempo real e canal de wake nao ligados. Relogio da janela e o local do processo, fuso precisa ser o da operacao |

Parcial nunca e pronto. Item 1 so vira sim com conta ligada por Thomas, leitura real conferida e uma campanha pausada criada e relida na conta, sem publicar.

## Decisoes externas com dono

- Thomas: ligar conta Meta e Google, token pelo cofre, developer token do Google, permissoes minimas, verba, publico e texto de cada acao, aprovacao por acao, janela de horario do vigia e se fogo acorda fora dela.
- Thomas: identidade forte da aprovacao. Hoje quem tem acesso ao arquivo grava aprovacao em nome de Thomas. Assinatura, cofre que so Thomas abre ou aprovacao na tela do dono fecham esse furo.
- Kael, frente de destino e CRM: ligar webhook e CRM como fonte de dinheiro, origem UTM e codigo curto na landing e no WhatsApp, resposta de lead quente.
- Kael, frente do front do dono: tela de aprovacao mostrando valor, canal, publico, texto e hash exatos antes do sim.
- Auditor diferente de quem codou: conferir esta matriz contra os testes e a demo, e repetir a leitura real quando Thomas ligar a conta.
