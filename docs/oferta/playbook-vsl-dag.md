# Playbook VSL em DAG — Checklist com mini-playbook dentro de cada item

**Status:** documento interno, só texto. Nada foi gravado, publicado, enviado ou gasto.
**Data:** 9 de dezembro de 2026.
**Para quem:** Thomas — dono de operação DR que recomeça do zero, com R$ 100 por teste.
**O que é:** um grafo acíclico dirigido (DAG). Cada nó só começa quando os seus pré-requisitos estão prontos. Não há ciclo, não há voltar atrás sem motivo. Cada nó é um checklist, e dentro de cada nó há um mini-playbook completo.
**Fontes:** `kit-teste-glicose-r100.md` (v1, 28 min), `vsl-15min-v2.md` (v2, 15 min, botão ~11:42), `analise-mesa-dr-glicose.md` (mesa simulada: Finch, Kayky, Bifi, Brunson, Benson, Georgi), `research_notes/aposta-unica-dr-vsl-100-reais-20261209-1341/report.md` (benchmarks — todos os números de mercado são **estimativas**, nunca vendas auditadas).
**Métodos fundidos aqui:** RMBC de Stefan Georgi (Research, Mechanism, Brief, Copy) · Hook-Story-Offer + Value Ladder + Perfect Webinar de Russell Brunson · VSL 3X de Jon Benson · Big Idea e mecanismo único de Thiago Finch, Guilherme Bifi e Kayky Janiszewski.

## Regras-mãe (valem para todos os nós — decididas por Thomas)

1. **O processo não para e não tem calendário de dias.** Nada de "dia 1, dia 2". O que a galera faz em dias, faz-se em horas. O protocolo é um loop contínuo: próxima refeição → próximas 12h → próximas 72h → repete.
2. **Só vale se testar com R$ 100 em tráfego pago, rápido.** Sem validação orgânica como portão. Vários produtos, cada um com os seus próprios R$ 100. O que passar escala, o que não passar morre.
3. **Ambíguo sem venda que sustente = matar.** Não se estica a verba para "ter certeza".
4. **Nunca prometer cura, reversão, parar medicação ou resultado em prazo fixo.** Nem na VSL, nem na página, nem no criativo.
5. **Nunca inventar prova.** Sem depoimento inventado, sem print de exame, sem antes/depois, sem "eu reverti".
6. **A verba de um produto nunca se mistura com a do outro.** R$ 100 é R$ 100.

---

## Mapa DAG — nó → depende de

```
0  Intenção e decisão de testar        → depende de: (nada — é o início)
1  Pesquisa de mercado e voz do cliente → depende de: 0
2  Avatar (1 pessoa só)                → depende de: 1
3  Big Idea                            → depende de: 1, 2
4  Mecanismo único do problema (UMP)   → depende de: 1, 2, 3
5  Mecanismo único da solução (UMS)    → depende de: 2, 3, 4
6  Oferta, preço, stack, bump/upsells, garantia → depende de: 2, 4, 5
7  Prova (ciência, caso real, demonstração, log) → depende de: 4, 5, 6
8  Compliance (Meta, promessas proibidas, aviso médico) → depende de: 4, 5, 6, 7
   (o nó 8 começa a ser checado a partir do nó 4, mas só fecha depois do 7)
9  Estrutura da VSL (elementos em ordem, tempos-alvo 15 min) → depende de: 3, 4, 5, 6, 7, 8
10 Roteiro falado (palavras, botão aos ~12 min) → depende de: 9
11 Hooks / criativos (5, com regra de matar) → depende de: 3, 4, 9, 10
12 Página de vendas (VSL + texto)      → depende de: 9, 10, 6, 7, 8
13 Checkout e funil (inclui captura opcional) → depende de: 6, 12
14 Plano de teste R$ 100 (hipótese, métricas, matar/escalar) → depende de: 6, 11, 12, 13
15 Leitura do teste, veredito e iteração → depende de: 14
```

**Como ler o mapa:** se um nó depende de outro, não se escreve uma linha dele antes do pré-requisito estar marcado como pronto. Exemplo: não se escreve o mecanismo da solução (5) antes de o mecanismo do problema (4) estar fechado. Não se escreve a oferta (6) antes de saber o que a solução entrega de único (5). Não se escreve um minuto de roteiro (10) antes da estrutura (9) estar travada com tempos.

**Atalho proibido:** pular do nó 3 (Big Idea) direto para o nó 10 (roteiro). É assim que nasce VSL de 28 minutos com botão aos 21:00 — foi exatamente o erro da v1, apontado pelos 6 na mesa.

---

## Checklist mestre (resumido — o detalhe está em cada nó abaixo)

- [ ] 0 — Decisão escrita: produto, por que ele, o que é sucesso, o que é morte
- [ ] 1 — Pesquisa: 5 concorrentes destrinchados (estrutura, não texto), 10 falas reais do cliente, sofisticação do mercado anotada
- [ ] 2 — Avatar: 1 pessoa, nome, idade, número, frase do médico, 3 tentativas, medo, bolso
- [ ] 3 — Big Idea: 1 frase, contraintuitiva, explicável em 30 segundos
- [ ] 4 — UMP: 3–5 peças, diagrama desenhável, explica por que tudo antes falhou
- [ ] 5 — UMS: solução com nome, por que só ela desliga o UMP, o que ela NÃO é
- [ ] 6 — Oferta: preço, stack com valor por item, bump, upsells, garantia, âncora honesta, ticket médio alvo
- [ ] 7 — Prova: ciência citada + 1 caso real (ou plano para criá-lo) + demonstração + log/processo
- [ ] 8 — Compliance: lista de frases proibidas varrida em VSL, página e criativos; aviso médico em tudo
- [ ] 9 — Estrutura: 8 blocos em ordem, tempos somando 15:00, botão marcado no relógio
- [ ] 10 — Roteiro: 2.000–2.200 palavras, botão aos ~12:00, Regra 1 mostrada / Regras 2–3 travadas
- [ ] 11 — Hooks: 5 prontos, 2 para rodar, 1 reserva, ordem de morte definida
- [ ] 12 — Página: hero, dor, mecanismo, o que recebe, cardápio de exemplo, FAQ, aviso médico
- [ ] 13 — Checkout: Pix + parcelamento testado, captura opcional decidida (sim/não) antes de subir
- [ ] 14 — Plano: hipótese escrita antes de gastar, tabela matar/escalar impressa, R$ 100 separados
- [ ] 15 — Veredito: lido por escrito em 1 frase + número que provou, próximo passo executado

---

## Nó 0 — Intenção e decisão de testar

**Objetivo em 1 frase:** decidir, por escrito, o que se está testando, por que este produto e não outro, e o que conta como passar ou morrer — antes de gastar 1 minuto de escrita.

**Inputs necessários:** a fila de testes (candidato nº 1, nº 2, nº 3…), o orçamento exato por teste (R$ 100), a regra de Thomas (só vale com R$ 100 pago, rápido, sem portão orgânico).
**Outputs exigidos:** 1 parágrafo de decisão + 1 frase de hipótese provisória + 1 frase de critério de morte provisório. Nada mais. Se este nó tem mais de 1 página, está errado.

**Checklist:**
- [ ] Produto escolhido e nomeado (nome de trabalho, não precisa ser final)
- [ ] Motivo da escolha em 1 frase (multidão + mecanismo + viabilidade de entrega digital)
- [ ] O que NÃO é este teste (não é validação orgânica, não é construção de audiência, não é branding)
- [ ] Orçamento travado: R$ 100, canal único, mercado único
- [ ] Próximo candidato da fila anotado (para onde vai se este morrer)

**Critério de pronto:** qualquer pessoa que leia o parágrafo consegue dizer o produto, o porquê e o que é morte — sem perguntar nada. Sim/não.
**Armadilha mortal:** testar "para ver no que dá", sem hipótese. Sem hipótese, qualquer resultado vira interpretação livre depois — e o teste nunca mata nada.
**Exemplo — Glicose:** "Testo o Protocolo Glicose em Equilíbrio porque glicose é a 2ª vertical de nutra, o mecanismo do ciclo duplo é traduzível para PDF + cardápio + vídeos, e a compradora de 45–65 anos tem Pix e cartão. Sucesso = ≥ 1 venda em R$ 100 com leading metrics no verde. Morte = R$ 100 gastos, 0 vendas. Próximo da fila se morrer: Claude no Trabalho 40+."

---

## Nó 1 — Pesquisa de mercado e voz do cliente (RMBC: R de Research — Georgi)

**Objetivo em 1 frase:** sair deste nó sabendo como o mercado já fala, o que já foi prometido, e com que palavras reais o cliente descreve a dor — para não inventar copy do zero.

**Inputs necessários:** nó 0 pronto; acesso a bibliotecas de anúncios, marketplaces (ClickBank / Digistore24 / Hotmart / Kiwify), fóruns, comentários de YouTube, avaliações.
**Outputs exigidos:** (a) tabela de 5 concorrentes — nome, preço, mecanismo, ângulo, há quanto tempo roda, o que copiar em estrutura e o que NÃO copiar em texto; (b) 10 falas reais do cliente, copiadas literalmente, com fonte; (c) 1 parágrafo sobre sofisticação do mercado (o que o cliente já ouviu 100 vezes e já não acredita).

**Checklist:**
- [ ] 5 concorrentes destrinchados por estrutura (lead → história → mecanismo → oferta), sem copiar 1 frase deles
- [ ] Preço, AOV e garantia de cada concorrente anotados (com fonte e data)
- [ ] 10 falas reais do cliente coletadas (dor, tentativa falhada, medo, objeção) — com a palavra exata dele
- [ ] 3 promessas que o mercado já saturou (e que este produto NÃO vai repetir)
- [ ] Sofisticação anotada: o cliente já viu o quê? O que ele já não acredita mais?
- [ ] Números de benchmark anotados como **estimativa**, com fonte e data — nunca como fato

**Critério de pronto:** 5 concorrentes + 10 falas + 1 parágrafo de sofisticação, todos com fonte. Sim/não.
**Armadilha mortal:** pesquisar só o produto e não a voz do cliente. Copy sem voz do cliente vira aula — foi o que Georgi marcou: pesquisa 5/10 no kit v1, avatar descrito "de fora, em terceira pessoa".
**Exemplo — Glicose:** concorrentes: Diabetes Freedom (US$ 37, ciclo duplo, ClickBank), One-Meal Blood Sugar Fix (US$ 39, Digistore24, ~69,4 mil visitas/mês em nov/2026 — **estimativa**), Pico Zero (R$ 27, Brasil). Falas reais: "cortei o açúcar e o número não desce", "o médico disse fica de olho ou vai precisar de medicação", "mas eu nem bebo, como meu fígado está com gordura?". Saturado: "reverta seu diabetes em 21 dias", "pílula milagrosa", "antes/depois". Benchmarks: CVR fria 0,5–1,0% (**estimativa**, Daily Intel 28/08/2026), CPC Brasil R$ 1,14–2,00 (**estimativa**), reembolso digital 2–10% (**estimativa**).

---

## Nó 2 — Avatar: 1 pessoa só (Brunson: quem é o "quem" antes do "o quê")

**Objetivo em 1 frase:** escrever 1 pessoa, com nome, idade, número, frase e bolso, de quem a VSL inteira fala — e excluir explicitamente quem NÃO é.

**Inputs necessários:** nó 1 pronto (falas reais + concorrentes).
**Outputs exigidos:** ficha de 1 página: nome, idade, cidade, número/métrica que a assusta, frase que ouviu (de médico, de familiar), 3 tentativas que já fez, medo maior, o que ela NÃO é, como ela paga, onde ela assiste (celular, sem som, à noite?).

**Checklist:**
- [ ] Nome + idade + cidade (1 pessoa, não "mulheres de 40–65")
- [ ] A métrica que a assusta, com número (ex.: jejum 110–126, HbA1c 5,9–6,4)
- [ ] A frase que ela ouviu e não esquece (ex.: "fica de olho, ou vai precisar de medicação")
- [ ] As 3 tentativas que ela já fez — e o que cada uma custou (tempo, fome, frustração)
- [ ] O medo maior, em palavras dela (não em jargão de marketing)
- [ ] O que ela NÃO é (ex.: não é biohacker, não frequenta academia, não procura milagre)
- [ ] Exclusões explícitas: quem NÃO deve comprar (ex.: usa insulina, diagnóstico há +10 anos, gestante)
- [ ] Como ela paga (Pix? cartão parcelado?) e onde assiste (celular, com legenda, sem som)

**Critério de pronto:** dá para escrever a primeira frase da VSL falando só com ela, sem trocar 1 palavra para outra pessoa. Sim/não.
**Armadilha mortal:** avatar genérico ("pessoas com diabetes", "quem quer emagrecer"). Avatar genérico = hook genérico = CTR morto. Finch: "avatar cirúrgico, não público genérico".
**Exemplo — Glicose:** Marta, 58 anos, Belo Horizonte. Jejum 110–126, HbA1c 5,9–6,4. Médico: "fica de olho, ou vai precisar de medicação". Tentou: cortar açúcar, comer menos, caminhar quando dá. Medo: insulina e complicações na família. Não é biohacker, não vai à academia, não confia em pílula da internet. Cozinha em casa, tem cartão e Pix. Exclusões: insulina, +10 anos de diagnóstico, gestante.

---

## Nó 3 — Big Idea (Finch / Bifi / Kayky: a ideia que vende antes do produto)

**Objetivo em 1 frase:** formular 1 frase contraintuitiva que reframe o problema inteiro e que só este produto pode dizer.

**Inputs necessários:** nós 1 e 2 prontos.
**Outputs exigidos:** 1 frase de Big Idea + 1 frase de teste: "dá para explicar em 30 segundos para um estranho?" + 3 variações de frase (para testar como hook).

**Checklist:**
- [ ] 1 frase, não 1 parágrafo (se precisa de parágrafo, não é Big Idea)
- [ ] Contraintuitiva: contradiz o que o avatar acreditava ("não é açúcar, é gordura")
- [ ] Nomeável: dá para dar nome e repetir (ex.: "Ciclo Duplo", "Desbloqueio do Ciclo Duplo")
- [ ] Explicável em 30 segundos, sem jargão
- [ ] Não é slogan vazio: ela promete uma explicação, não um sentimento
- [ ] 3 variações escritas (mesma ideia, ângulos diferentes: frustração / mistério / demonstração)

**Critério de pronto:** um estranho entende a ideia em 30 segundos e consegue repeti-la com as próprias palavras. Sim/não.
**Armadilha mortal:** Big Idea que é só "emagreça sem dieta" ou "ganhe dinheiro fácil" — promessa genérica que o mercado já ouviu 100 vezes. Sofisticação mata slogan.
**Exemplo — Glicose:** "O número da sua glicemia de jejum não é um problema de açúcar. É um problema de gordura — em dois órgãos que o seu médico nunca mencionou juntos." Variações: (a) frustração: "Ela cortou o açúcar. Comeu menos. E o número continuou igual." (b) mistério: "110. 118. 124. Em jejum, sem comer nada — de onde vem esse açúcar?" (c) demonstração: "O mesmo prato. A mesma comida. Só muda a ordem."

---

## Nó 4 — Mecanismo único do problema, UMP (Georgi: M de Mechanism — o coração do RMBC)

**Objetivo em 1 frase:** explicar, em 3–5 peças visuais, por que o problema existe e por que tudo o que o avatar tentou antes falhou — sem culpar o avatar.

**Inputs necessários:** nós 1, 2 e 3 prontos; fonte científica ou lógica verificável (não inventada).
**Outputs exigidos:** diagrama de 3–5 peças desenhável numa tela + 1 frase por peça + 1 frase de inversão ("o ciclo pode girar ao contrário") + fontes citadas com link e data.

**Checklist:**
- [ ] 3–5 peças, nem 2 (simples demais), nem 8 (aula demais)
- [ ] Cada peça cabe em 1 frase curta e 1 imagem/diagrama
- [ ] O mecanismo explica as 3 tentativas falhadas do nó 2 (por que cada uma erra o alvo)
- [ ] Tira a culpa do avatar e transfere para o mecanismo ("não é você, é o mecanismo")
- [ ] Tem nome próprio e repetível (ex.: "Ciclo Duplo")
- [ ] Fonte real citada: autor, publicação, ano, link — e o limite da fonte anotado ao lado
- [ ] A inversão está escrita: o que acontece quando o ciclo gira ao contrário, peça por peça

**Critério de pronto:** dá para desenhar o diagrama num guardanapo e explicar em 3 minutos. Sim/não.
**Armadilha mortal:** mecanismo que é só "o problema é X" sem cadeia causal, ou mecanismo copiado do concorrente sem parecer novo na solução (Georgi: "não basta ter um mecanismo verdadeiro; ele precisa parecer novo"). No kit v1, o UMP era 9/10 — o problema não estava aqui.
**Exemplo — Glicose:** 4 peças: (1) fígado enche de gordura → (2) exporta gordura para o pâncreas → (3) células beta desligam → (4) glicemia de jejum sobe. Inversão: tirar a carga do fígado → pâncreas para de receber gordura → células beta voltam → fígado volta a ter freio à noite. Fontes: Roy Taylor, *Diabetologia* 2025; Taylor et al., *BMJ* 2021; estudo DiRECT. Limite anotado: DiRECT usou ~15 kg, programa supervisionado, fase de 800 kcal/dia, ~metade em remissão — este produto NÃO replica isso.

---

## Nó 5 — Mecanismo único da solução, UMS (Georgi: o mecanismo que justifica o preço)

**Objetivo em 1 frase:** dizer por que só esta solução desliga o UMP, com um sistema nomeado que não se acha no Google em 30 segundos.

**Inputs necessários:** nós 2, 3 e 4 prontos.
**Outputs exigidos:** nome do sistema + 3 regras/passos no máximo + 1 frase por regra ligando-a a 1 peça do UMP + 1 frase do que a solução NÃO é + o que fica travado atrás da compra (Benson).

**Checklist:**
- [ ] Sistema com nome próprio (não "dieta saudável", não "coma melhor")
- [ ] Máximo 3 regras/passos — cada uma ataca 1 peça do UMP
- [ ] Cada regra tem "o quê" na VSL e "o como completo" travado atrás da compra
- [ ] Dá para dizer por que as 3 regras isoladas falham e só juntas funcionam
- [ ] Não é coisa que se acha no Google em 30 segundos (Georgi: UMS do kit v1 era 4/10 — "ordem no prato + caminhada + proteína de manhã" soava familiar demais)
- [ ] O que a solução NÃO é está escrito (não é dieta de 800 kcal, não é remédio, não é milagre)
- [ ] Loop em horas definido: próxima refeição → próximas 12h → próximas 72h → repete (sem "dia 1, dia 2")

**Critério de pronto:** um cético consegue dizer por que pagar por isso em vez de pesquisar de graça. Sim/não.
**Armadilha mortal:** UMS genérico ou UMS entregue de graça na VSL. Benson: "na VSL você vende o quê e o porquê, nunca o como completo". Na v1, o Bloco 5 ensinava as 3 regras + dia completo de exemplo — era o produto de graça, e quem aprende de graça não paga R$ 147.
**Exemplo — Glicose:** sistema "Desbloqueio do Ciclo Duplo", 3 regras: (1) ordem no prato, (2) timing + caminhada, (3) manhã. Na v2, só a Regra 1 é mostrada por inteiro, como prova. Regras 2 e 3 são nomeadas e travadas atrás da compra (cadeado na tela: "Dentro do protocolo"). O que NÃO é: não é o programa do DiRECT, não é dieta de 800 kcal, não é remédio.

---

## Nó 6 — Oferta, preço, stack, bump/upsells, garantia (Brunson: Value Ladder + Perfect Webinar — a oferta é um stack, não uma lista)

**Objetivo em 1 frase:** empilhar o que o comprador recebe, com valor por item, preço, bump, upsells e garantia, de forma que o preço pareça pequeno perto do stack — sem pilha falsa.

**Inputs necessários:** nós 2, 4 e 5 prontos.
**Outputs exigidos:** ficha de oferta de 1 página: front-end + preço BR e US (se houver), bump, upsell 1 (+ downsell), upsell 2, bônus com nome próprio, âncora de preço honesta, garantia, ticket médio alvo, plataforma e taxas.

**Checklist:**
- [ ] Front-end com preço BR por poder de compra (não por conversão cambial) e preço US separado
- [ ] Stack: cada item com nome próprio e valor ancorado — sem "R$ 997 de valor" inventado num produto de R$ 147
- [ ] Âncora honesta: 1 comparação real (ex.: 1 consulta), não pilha inflada
- [ ] Order bump no checkout: 1 item, útil na hora, preço baixo (meta de adesão anotada como **estimativa**)
- [ ] Upsell 1: mesmo produto em formato mais fácil, ou continuação lógica — com downsell se recusar
- [ ] Upsell 2: ângulo novo, não repetição do front-end
- [ ] Nada do essencial ficou para depois: o protocolo completo já está no front-end
- [ ] Garantia: prazo definido e justificado (curta em produto de resultado lento, para não convidar reembolso; nunca 60–90 dias em promessa subjetiva)
- [ ] Ticket médio alvo calculado: front-end + bump + upsells (alvo, não observado)
- [ ] Plataforma definida + taxas + prazo de payout + Pix + parcelamento confirmados

**Critério de pronto:** ticket médio alvo ≥ CAC de benchmark (estimativa) ou, se não for, está escrito por que o teste ainda vale (ex.: tráfego morno/orgânico, backend futuro). Número verificável.
**Armadilha mortal:** oferta como inventário ("guia + cardápio + log + vídeos") sem valor por item, e garantia que destrói confiança. Brunson: "garantia de 7 dias num produto de resultado lento diz 'nós mesmos não confiamos'". Bifi: "upsell que canibaliza o principal — se o vídeo é a forma fácil, por que o principal é um PDF para ler?" — resolver isso na ficha, não no teste.
**Exemplo — Glicose:** front-end R$ 147 Pix ou 12× R$ 12,25 (US$ 39 fora, só depois de passar no BR). Bump R$ 27 "Cardápio 7 Dias + Lista de Compras" (imprimível). Upsell 1 R$ 97 "Protocolo em Vídeo" (downsell R$ 47). Upsell 2 R$ 67 "Sono & Glicose". Bônus: log impresso, guia de restaurante, leitura de rótulo em 30 segundos, sequência de 72h. Âncora: 1 consulta com nutricionista custa mais e não entrega cardápio, log, vídeos e acompanhamento. Garantia: 7 dias BR / 30 dias fora. Ticket médio alvo: R$ 180–210 BR / US$ 55–70 fora (alvo). Plataforma: Kiwify primeiro (8,99% + R$ 2,49, Pix ~2 dias) + Hotmart em paralelo. Não começar no ClickBank: ativação US$ 49,95 (~R$ 285) > orçamento do teste.

---

## Nó 7 — Prova: ciência, caso real, demonstração, log (Georgi: sem prova, a conversão é 0,3–0,5%)

**Objetivo em 1 frase:** reunir tudo o que faz um cético acreditar — ciência, 1 caso real, demonstração visível e processo acompanhável — sem inventar nada.

**Inputs necessários:** nós 4, 5 e 6 prontos.
**Outputs exigidos:** pasta de prova com 4 gavetas: (a) ciência, (b) caso real, (c) demonstração, (d) processo/log — cada gaveta com status: pronto / a criar / não existe (e o que fazer se não existe).

**Checklist:**
- [ ] Ciência: publicações citadas com link, autor, ano — e o limite delas escrito ao lado (o que provam e o que NÃO provam)
- [ ] Caso real: 1 caso documentado (nome/idade, número inicial, log datado dia a dia, número final, ressalva de que é 1 caso, não garantia) — ou plano escrito para criá-lo
- [ ] Demonstração: algo que se vê na tela em segundos (prato montado, diagrama, log preenchido) — não só falado
- [ ] Processo: o que o comprador vai ver no log em 14 dias, descrito em 3 fases (pico amortece → manhã varia menos → média desce) — sem prometer prazo
- [ ] Zero prova inventada: nenhum depoimento, print, exame ou antes/depois que não exista de verdade
- [ ] Se não há caso real: está escrito na pasta "NÃO EXISTE — usar ciência + processo como prova, e admitir isso depois do botão, não antes"

**Critério de pronto:** 4 gavetas com status. Ciência pronta + demonstração pronta + processo descrito = mínimo para testar. Caso real pronto = ideal (Georgi: é o salto de 0,3% para 1%+). Sim/não por gaveta.
**Armadilha mortal:** confessar "não tenho prova" antes da oferta. Kayky / Bifi / Brunson: o Bloco 6 da v1 gastava 3 minutos desvendendo a própria prova exatamente quando o botão aparecia — esfria a sala antes de pedir o cartão. Honestidade vai depois do primeiro botão, não antes.
**Exemplo — Glicose:** (a) ciência pronta: Taylor 2025, BMJ 2021, DiRECT — com o limite de 800 kcal / ~15 kg / supervisionado. (b) caso real: NÃO EXISTE ainda — plano Georgi: 5 Martas beta por 14 dias, só para gerar este ativo, antes de gastar (não é validação orgânica, é fabricação de prova). (c) demonstração pronta: prato montado na ordem certa, diagrama de 4 peças, log. (d) processo pronto: o que procurar no log em ~2 semanas, em 3 fases, sem prometer número.

---

## Nó 8 — Compliance: Meta, promessas proibidas, aviso médico (o nó que protege a conta)

**Objetivo em 1 frase:** varrer VSL, página e criativos atrás de qualquer frase que derrube a conta, gere reembolso em massa ou vire processo — antes de escrever o roteiro final.

**Inputs necessários:** nós 4, 5, 6 e 7 prontos (é aqui que as frases deles são auditadas).
**Outputs exigidos:** lista de frases proibidas (com a frase exata que NÃO pode aparecer) + lista de frases permitidas que a substituem + aviso médico padrão + checklist de varredura por script (busca por palavra).

**Checklist:**
- [ ] Lista de proibidos escrita: "cura", "reversão garantida", "pare de tomar / reduza a medicação", "em X dias sua glicemia normaliza", número específico de glicemia/HbA1c prometido, "você tem diabetes?" (exemplo proibido do próprio Meta), antes/depois de corpo, "você vai precisar de insulina" como ameaça pessoal
- [ ] Para cada proibido, 1 substituto permitido escrito (ex.: "cura" → "acompanhar a sua glicemia com método"; "reversão" → "o ciclo pode girar ao contrário")
- [ ] Aviso médico padrão escrito e colado em VSL (tela final), página (rodapé) e checkout: conteúdo educacional, não é aconselhamento médico, não altere medicação sem o seu médico
- [ ] Exclusões do avatar repetidas na página (quem NÃO deve comprar)
- [ ] Varredura por script: buscar "cura", "reversão", "pare de tomar", "em 21 dias" no texto falado — resultado tem que ser 0, exceto na negação explícita ("não promete cura", "não tem dia 1, dia 2")
- [ ] Criativos auditados separadamente (nó 11 repete esta varredura — o nó 8 é o padrão, o nó 11 é a aplicação)
- [ ] Nenhuma imagem de jaleco, título de "Dr.", ou autoridade médica fingida

**Critério de pronto:** varredura por script = 0 ocorrências proibidas no texto falado + aviso médico presente nos 3 lugares (VSL, página, checkout). Sim/não.
**Armadilha mortal:** achar que honestidade no mecanismo dispensa compliance no criativo. Um "você tem diabetes?" no anúncio derruba a conta antes de qualquer pessoa ver a VSL — e o teste morre sem dado nenhum.
**Exemplo — Glicose:** varredura da v2 por script: 0 ocorrências de "cura", "reversão", "pare de tomar/medicação", "em 21 dias". Únicas ocorrências de "dia 1 / dia 2" são na negação. Aviso médico na tela final da VSL, no rodapé da página e no checkout. Hook 2 marcado como "matar primeiro se bloqueado" (o mais próximo da linha do Meta).

---

## Nó 9 — Estrutura da VSL: os elementos em ordem, com tempos-alvo para 15 min (Benson: VSL 3X — Hook → Lead → Story/Epiphany → Mechanism → Proof → Offer → Close)

**Objetivo em 1 frase:** travar a ordem dos blocos e o tempo de cada um, somando 15:00, com o botão marcado no relógio — antes de escrever 1 frase falada.

**Inputs necessários:** nós 3, 4, 5, 6, 7 e 8 prontos.
**Outputs exigidos:** tabela de 8 blocos com tempo, palavras-alvo e função de cada bloco + posição exata do primeiro botão + o que fica depois do botão.

**Checklist:**
- [ ] 8 blocos em ordem: 1 Lead → 2 Tentativas → 3 História → 4 Mecanismo → 5 Protocolo → 6 Prova → 7 Oferta → 8 Fechamento
- [ ] Tempos somando 15:00 (±30 segundos) — ver tabela-alvo abaixo
- [ ] Botão marcado: aparece ao fim do Bloco 5, aos ~12:00, e fica visível até o fim
- [ ] Bloco 6 (prova/honestidade) posicionado DEPOIS do primeiro botão — nunca antes
- [ ] Regra de ouro escrita na tabela: "o quê e o porquê na VSL, o como completo atrás da compra"
- [ ] Cada bloco tem 1 função escrita em 1 frase (ex.: Bloco 2 = "tirar a culpa dela e transferir para o mecanismo errado")

**Tabela-alvo — 15 min (a v2 real, já aprovada por Thomas em 9/12/2026):**

| Bloco | Tempo | Palavras | Função |
|---|---|---|---|
| 1 Lead / Gancho | 0:00–1:20 | ~187 | Pattern interrupt + Big Idea em 15 segundos |
| 2 Tentativas que falharam | 1:20–3:55 | ~361 | Invalidação + tirar a culpa dela |
| 3 História (Marta) | 3:55–5:56 | ~282 | Epiphany Bridge — 2 min, não 4; aviso de composta só na tela |
| 4 Mecanismo (UMP + inversão) | 5:56–8:48 | ~401 | 4 peças, ~3 min — não 7; aula do DiRECT vai para depois do botão |
| 5 Protocolo (UMS — Regra 1 mostrada, 2–3 travadas) | 8:48–11:42 | ~407 | Prova na prática + travar o resto atrás da compra |
| **BOTÃO — aparece aqui** | **~11:42 (≈12:00)** | — | **Primeiro CTA, fica visível até o fim** |
| 6 Prova / honestidade | 11:42–13:26 | ~243 | Ciência + DiRECT curto + aviso de não alterar medicação |
| 7 Oferta (stack enxuto) | 13:26–14:39 | ~171 | O que recebe + preço + bump/upsells + garantia |
| 8 Fechamento | 14:39–15:28 | ~113 | Urgência real + aviso médico + próximo passo físico |
| **Total** | **15:28** | **2.165** | **140 palavras/minuto** |

**Critério de pronto:** soma dos tempos = 15:00 ± 0:30, botão marcado aos ~12:00, Bloco 6 depois do botão. Números verificáveis.
**Armadilha mortal:** estrutura de 28 minutos para produto de R$ 147. Finch: "produto de R$ 147 não precisa de 28 minutos. Precisa de 12 a 15." Com R$ 100 = 50–88 cliques, se 25% chegarem ao pitch são 12–22 pessoas vendo o preço — o resto morreu antes de saber quanto custa. VSL que esconde o preço mede retenção, não venda.
**Exemplo — Glicose:** a v1 tinha botão aos 21:00 e Bloco 6 antes da oferta — os 6 reprovaram. A v2 corrigiu: botão aos ~11:42, Bloco 6 depois, mecanismo de 7 min para 3 min, história de 4 min para 2 min.

---

## Nó 10 — Roteiro falado: contagem de palavras, botão aos ~12 min (Benson: o pitch é o clímax, não o epílogo)

**Objetivo em 1 frase:** escrever o texto falado completo, bloco por bloco, com 2.000–2.200 palavras, botão aos ~12:00, e reler em voz alta com cronômetro.

**Inputs necessários:** nó 9 pronto (estrutura + tempos travados).
**Outputs exigidos:** roteiro completo com marcações [TELA:] por bloco + contagem de palavras por bloco e total (por script, não por estimativa) + duração estimada a 140 ppm + nota de revisão antes de gravar.

**Checklist:**
- [ ] Texto falado completo, sem rubricas contadas como palavra falada
- [ ] Contagem por script: total 2.000–2.200 palavras (15 min a 140 ppm)
- [ ] Botão aos ~12:00 (fim do Bloco 5) — se sair aos 11:42, registrar o tempo real em vez de arredondar; se Thomas quiser cravado em 12:00, faltam ~40 palavras no pré-CTA
- [ ] Regra 1 mostrada por inteiro, como prova; Regras 2 e 3 apenas nomeadas e travadas (cadeado na tela)
- [ ] Dia completo de exemplo CORTADO — era o produto de graça (Benson)
- [ ] História com epifania, não aula: tensão → descoberta → mudança — sem disclaimer falado no meio (aviso só na tela, curto)
- [ ] DiRECT em versão curta e honesta, depois do botão — nunca como aula antes da oferta
- [ ] Oferta em lista enxuta, não inventário; preço, bump, upsells e garantia em 1 minuto
- [ ] Fechamento em ~30 segundos: urgência real (próximo exame, data real) + aviso médico + próximo passo físico ("na próxima refeição")
- [ ] Reler em voz alta com cronômetro: se passar de 15:30, cortar no Bloco 4; se ficar abaixo de 14:30, alongar o Bloco 5 com mais 1 exemplo de prato — sem revelar as Regras 2–3
- [ ] Varredura de compliance repetida (nó 8) no texto final — resultado 0

**Critério de pronto:** contagem por script 2.000–2.200 palavras + duração 14:30–15:30 + botão aos 11:30–12:30 + varredura 0. Números verificáveis.
**Armadilha mortal:** escrever bonito e esquecer o relógio. VSL não é texto, é tempo. Cada 100 palavras a mais são ~43 segundos a mais — e 43 segundos a mais antes do botão são 43 segundos de gente saindo sem ver o preço.
**Exemplo — Glicose:** v2 = 2.165 palavras, 15:28, botão aos ~11:42. Por bloco: B1 187 · B2 361 · B3 282 · B4 401 · B5 407 · B6 243 · B7 171 · B8 113. Varredura: 0 proibidos. Arquivo: `vsl-15min-v2.md`.

---

## Nó 11 — Hooks / criativos: 5, com regra de matar (o criativo faz a segmentação — Finch / Kayky)

**Objetivo em 1 frase:** criar 5 vídeos verticais de 30–45 segundos, cada um com 1 ângulo só, gancho nos 3 primeiros segundos, para o Meta selecionar o público — com a ordem de morte escrita antes de rodar.

**Inputs necessários:** nós 3, 4, 9 e 10 prontos (hooks nascem do lead, do mecanismo e da VSL — nunca do nada).
**Outputs exigidos:** 5 fichas de hook (primeiros 3 s + ângulo + corpo 25 s + CTA) + ordem de teste (quais 2 rodam primeiro) + ordem de morte (qual morre primeiro se bloqueado) + 1 reserva que assume.

**Checklist:**
- [ ] 5 hooks, 1 ângulo cada: (1) frustração, (2) número/mistério, (3) demonstração prática, (4) erro específico, (5) prova na tela / simplicidade
- [ ] Primeiros 3 s escritos como texto na tela + voz — legenda grande, a Marta assiste sem som
- [ ] Nenhum hook pergunta "você tem diabetes?", promete cura, usa antes/depois de corpo, ou ameaça com insulina
- [ ] Medo dissipado em variações: aparece como contexto da história, nunca como acusação ao espectador
- [ ] Cada hook tem CTA para a VSL (não para a compra direta no frio)
- [ ] Ordem de teste: 2 primeiros definidos (os mais seguros e mais próximos da dor real)
- [ ] Ordem de morte: o hook mais próximo da linha do Meta morre primeiro se bloqueado — e a reserva assume sem brigar com a plataforma
- [ ] Formato: vertical, 30–45 s, recortado da VSL (não gravar do zero se a VSL já tem o trecho)

**Critério de pronto:** 5 fichas completas + 2 para rodar + 1 reserva nomeada + ordem de morte escrita. Sim/não.
**Armadilha mortal:** 1 hook só, ou 5 hooks com o mesmo ângulo. Com R$ 100, não há verba para testar 5 de uma vez — mas sem reserva, 1 bloqueio mata o teste inteiro.
**Exemplo — Glicose:** Hook 1 "O número não desce" (frustração, roda primeiro) · Hook 2 "O exame da manhã" (110/118/124, roda em segundo, **matar primeiro se bloqueado** — o mais próximo da linha) · Hook 3 "A ordem no prato" (demonstração, sobrevive a qualquer revisão) · Hook 4 "O jantar tarde" (erro específico) · Hook 5 "O prato e a caminhada" (reserva que assume se o Hook 2 cair). CTA dos hooks 1–4: "Assista ao vídeo e veja o ciclo / as 3 regras". Hook 5: "Quero ver o protocolo — R$ 147".

---

## Nó 12 — Página de vendas: VSL + texto (a página vende para quem não assiste tudo)

**Objetivo em 1 frase:** montar 1 página onde a VSL está no topo e o texto abaixo vende sozinho para quem pula o vídeo — com o mesmo mecanismo, a mesma honestidade e o mesmo preço.

**Inputs necessários:** nós 9, 10, 6, 7 e 8 prontos.
**Outputs exigidos:** página completa: hero, dor, mecanismo, o que recebe, cardápio de exemplo (1 dia), garantia, preço, FAQ, aviso médico — com links das referências.

**Checklist:**
- [ ] Hero acima da dobra: título = Big Idea, subtítulo = promessa permitida, vídeo, botão, Pix/parcelamento + garantia + acesso imediato abaixo do botão
- [ ] Dor: as 3 tentativas + o número da manhã + a frase do médico — sem culpar o avatar
- [ ] Mecanismo: diagrama + 4 peças + inversão + fontes com link — e a honestidade sobre o DiRECT em destaque
- [ ] O que recebe: 5 itens no máximo, cada um com 1 frase do que resolve (não inventário)
- [ ] Cardápio de exemplo: 1 dia na página, 7 dias no produto — com "exemplo, não prescrição"
- [ ] Preço: R$ 147 + Pix/parcelamento + âncora honesta + bump/upsells nomeados como opcionais
- [ ] Garantia: prazo + como pedir, sem perguntas constrangedoras
- [ ] FAQ: cura? remédio? serve para quem usa insulina? é dieta restritiva? em quanto tempo? como recebo? e se eu não gostar? — cada resposta sem prometer resultado
- [ ] Aviso médico no rodapé, em todas as páginas
- [ ] Página lida no celular: sem overflow, sem texto cortado, botão visível sem rolar 3 telas

**Critério de pronto:** uma pessoa que pula a VSL consegue entender mecanismo, oferta e preço só lendo a página — e o preço aparece sem precisar assistir 12 minutos. Sim/não.
**Armadilha mortal:** página que é só "assista ao vídeo". Quem não assiste, não compra — e no frio, a maioria não assiste até o fim. A página tem que vender sozinha.
**Exemplo — Glicose:** hero "O número da sua glicemia de jejum não é um problema de açúcar…", dor com 110/118/124, mecanismo com Taylor/DiRECT + honestidade em destaque, o que recebe (guia 60–80 pp, cardápio 7 dias, log, 5 vídeos, bônus), 1 dia de cardápio de exemplo, R$ 147, FAQ com "Isso cura diabetes? Não.", aviso médico no rodapé.

---

## Nó 13 — Checkout e funil: Pix, parcelamento, captura opcional (Brunson: quem tem a lista, tem o negócio)

**Objetivo em 1 frase:** deixar o checkout vendendo (Pix + parcelamento, compra de teste feita) e decidir, antes de subir, se há captura antes da VSL ou não — sem mudar isso no meio do teste.

**Inputs necessários:** nós 6 e 12 prontos.
**Outputs exigidos:** checkout configurado e testado + decisão escrita: captura antes da VSL (sim/não) + se sim, lead magnet e sequência de follow-up prontos.

**Checklist:**
- [ ] Plataforma: Kiwify primeiro (Pix ~2 dias) + Hotmart em paralelo — ClickBank fora (ativação > R$ 100)
- [ ] Checkout com Pix + parcelamento (sem isso, a venda se perde no Brasil — Pix 42% do e-commerce em 2025, cartão 41%, **estimativa** EBANX)
- [ ] Compra de teste feita (modo de teste da plataforma) — do clique ao acesso ao produto
- [ ] Bump configurado no checkout (R$ 27) + upsells 1 e 2 (+ downsell) configurados e testados
- [ ] Decisão de captura escrita ANTES de subir: (a) direto para VSL (kit v1/v2) OU (b) funil de 2 passos do Brunson — captura antes da VSL
- [ ] Se (b): página de opt-in pronta ("Descubra em 2 minutos se o Ciclo Duplo está travando a sua glicemia — receba o Log de 72 Horas no WhatsApp"), lead magnet pronto, sequência de follow-up pronta (VSL de novo + cardápio de exemplo + retargeting)
- [ ] Se (a): registrado por que não há captura neste teste — e o custo disso aceito (100% dos não-compradores perdidos)

**Critério de pronto:** compra de teste completa (clique → pagamento → acesso) + decisão de captura escrita. Sim/não.
**Armadilha mortal:** mudar o funil no meio do teste. Se a captura entra no dia 3, os dias 1–2 e 3–5 não são comparáveis — e o veredito vira chute. Brunson: "com 50–88 cliques, nenhuma reescrita de copy salva um funil que joga fora 100% dos não-compradores. Com captura, mesmo com 0 vendas no dia 1, você sai com 15–25 leads quentes."
**Exemplo — Glicose:** kit v1/v2 = opção (a), direto para VSL, sem captura — decisão registrada, custo aceito. Brunson recomendou (b) como a única mudança que faria primeiro. Thomas ainda não decidiu entre (a) e (b) — este nó só fecha quando ele decidir.

---

## Nó 14 — Plano de teste R$ 100: hipótese, métricas, matar/escalar (a regra de Thomas, escrita antes de gastar)

**Objetivo em 1 frase:** escrever, antes de gastar R$ 1, a hipótese, o setup, o que ler a cada dia e a tabela que decide matar ou escalar — para o resultado não virar interpretação livre depois.

**Inputs necessários:** nós 6, 11, 12 e 13 prontos.
**Outputs exigidos:** 1 página de plano: hipótese em 1 frase + setup + volume esperado (**estimativa**) + leitura por dia + tabela matar/escalar + regra de ferro.

**Checklist:**
- [ ] Hipótese em 1 frase, escrita antes de gastar (avatar + dor + mecanismo + preço + o que faz comprar)
- [ ] Setup: canal único (Meta, Brasil), público amplo 45–65 (sem segmentação por doença, sem empilhar interesses), orçamento R$ 20/dia × 5 dias = R$ 100 exatos, 2 criativos, 1 página
- [ ] Volume esperado anotado como **estimativa**: 50–88 cliques, ~1.400–3.800 impressões (CPC R$ 1,14–2,00, CPM US$ 2,63–4,20 — **estimativas**)
- [ ] Leitura por dia escrita: Dia 1 CTR/CPC · Dia 2 matar criativo se CTR < 0,8% ou CPC > R$ 2,50 · Dia 3 play da VSL e retenção até o pitch · Dia 4 custo por lead · Dia 5 veredito final
- [ ] Tabela matar/escalar impressa antes de subir (ver abaixo — versão atualizada para o botão aos ~12:00)
- [ ] R$ 100 separados, sem misturar com nenhuma outra verba
- [ ] TikTok fora do teste: mínimo US$ 20/dia por grupo (~R$ 114/dia) — R$ 100 não paga um teste lá

**Tabela matar / escalar (para a VSL v2, botão aos ~11:42):**

| Sinal | Leitura | Veredito |
|---|---|---|
| CTR (link) < 0,8% após R$ 40 | Criativo não segura atenção | Matar o criativo; trocar pelo próximo hook |
| CPC > R$ 2,50 após R$ 40 | Audiência/criativo caro demais | Matar o conjunto; revisar criativo antes de gastar mais |
| R$ 100 gastos, 0 vendas, custo por lead > R$ 15 | Oferta não sustenta o teste | **MATAR o produto** — registrar a lição e entrar o candidato nº 2 |
| R$ 100 gastos, 0 vendas, custo por lead ≤ R$ 15, mas VSL play < 20% | Página/VSL não segura | **MATAR** — o problema é oferta ou página, não verba |
| ≥ 1 venda em R$ 100, CTR ≥ 1,5%, CPC ≤ R$ 1,50, retenção 25%+ até o pitch (~12:00), ticket médio ≥ R$ 180 | Oferta vende e a conta fecha | **ESCALAR** — dobrar no hook vencedor, com receita (não com capital novo) |
| R$ 100 gastos, 0 vendas, custo por lead ≤ R$ 15, play ≥ 20% | Ambíguo sem venda que sustente | **MATAR** — ambíguo sem venda é matar, não esticar a verba |

**Regra de ferro:** a verba de um produto nunca se mistura com a do outro. Não existe "mais R$ 50 para confirmar". R$ 100 é R$ 100.

**Critério de pronto:** hipótese + tabela impressas antes de subir a campanha, R$ 100 separados. Sim/não.
**Armadilha mortal:** decidir o critério depois de ver o resultado. Depois do gasto, todo resultado "quase passou" — e o produto morto vira zumbi que come o orçamento do próximo.
**Exemplo — Glicose:** hipótese: "Marta, 58 anos, com jejum 110–126 e medo de medicação, compra um protocolo digital de R$ 147 quando o criativo mostra por que o número da manhã não desce (ciclo duplo) e a VSL explica o mecanismo com ciência publicada, sem prometer cura." A 1% de conversão (**estimativa**), 50–88 cliques = 0–1 venda esperada — o teste é julgado pelas métricas de frente, não por ROAS.

---

## Nó 15 — Leitura do teste, veredito e iteração (o loop não para)

**Objetivo em 1 frase:** ler o teste pela tabela do nó 14, escrever o veredito em 1 frase + o número que provou, e executar o próximo passo no mesmo dia — escalar com receita ou matar e entrar o próximo candidato.

**Inputs necessários:** nó 14 pronto + teste rodado (R$ 100 gastos, sem estender).
**Outputs exigidos:** veredito escrito em 1 frase + lição em 1 frase (o que falhou: hook? mecanismo? avatar? oferta? preço? canal? + o número) + próximo passo executado (escala ou morte).

**Checklist:**
- [ ] Veredito lido pela tabela, não por sensação: matar ou escalar, sem meio-termo
- [ ] Lição escrita em 1 frase: o que falhou + o número que provou
- [ ] Se ESCALAR: dobrar verba **com a receita das vendas**, não com capital novo — mais variações do hook vencedor, mesmo público, mesma página
- [ ] Se ESCALAR e provar no BR: traduzir página + cardápio + VSL para inglês (*The Glucose Reset Protocol — The Twin-Cycle Unlock*, US$ 39, Digistore24, 30 dias de garantia) — adaptar o cardápio (feijão/arroz/mandioca → beans/rice/squash), tradução não é localização; só depois do inglês provar: espanhol para LatAm
- [ ] Se MATAR: registrar a lição no swipe, marcar o teste como morto, e entrar o candidato nº 2 imediatamente com os seus próprios R$ 100, sem novo brainstorm
- [ ] A glicose (ou o produto morto) não é ressuscitada com "mais uma tentativa" — o arquivo marca o teste como morto
- [ ] O que foi aprendido volta para o nó certo: hook fraco → nó 11; mecanismo fraco → nós 4–5; oferta fraca → nó 6; prova fraca → nó 7 — nunca "reescrever tudo do zero" sem dizer qual nó falhou

**Critério de pronto:** veredito + lição escritos + próximo passo executado (escala iniciada ou candidato nº 2 na fila com R$ 100 próprios). Sim/não.
**Armadilha mortal:** matar o mecanismo bom por um erro de edição — ou escalar o criativo bom com uma oferta morta. A tabela existe para separar as duas coisas: CTR/CPC falam do criativo, play/retenção falam da VSL, venda/ticket falam da oferta. Ler o número errado mata o nó errado.
**Exemplo — Glicose:** se morrer, o candidato nº 2 entra imediatamente: **Claude no Trabalho 40+** — sistema de 7 dias com Claude para CLT de 42–55 anos, Método Trabalho Pronto, R$ 197 no Brasil (1 venda cobre o teste). Ficha completa já existe no blueprint do agente DR. Se passar, escalar com receita e traduzir para inglês na Digistore24 (não ClickBank como primeiro passo fora — ativação US$ 49,95).

---

## Checklist de QA final — antes de subir o teste (rodar na ordem, sem pular)

- [ ] Nó 0: decisão + hipótese provisória + morte provisória escritas em 1 parágrafo
- [ ] Nó 1: 5 concorrentes + 10 falas reais + sofisticação, todos com fonte
- [ ] Nó 2: avatar de 1 pessoa + exclusões explícitas
- [ ] Nó 3: Big Idea em 1 frase, explicável em 30 segundos
- [ ] Nó 4: UMP de 3–5 peças, desenhável, com fontes e limites
- [ ] Nó 5: UMS com nome, 3 regras no máximo, Regras 2–3 travadas atrás da compra
- [ ] Nó 6: oferta completa — preço, stack, bump, upsells, garantia, âncora honesta, ticket alvo, plataforma
- [ ] Nó 7: ciência + demonstração + processo prontos; caso real com status (pronto / a criar / não existe)
- [ ] Nó 8: varredura por script = 0 proibidos + aviso médico em VSL, página e checkout
- [ ] Nó 9: estrutura de 8 blocos somando 15:00 ± 0:30, botão aos ~12:00, Bloco 6 depois do botão
- [ ] Nó 10: roteiro 2.000–2.200 palavras por script, relido em voz alta com cronômetro, 14:30–15:30
- [ ] Nó 11: 5 hooks + 2 para rodar + 1 reserva + ordem de morte escrita
- [ ] Nó 12: página lida no celular, sem overflow, preço visível sem assistir 12 minutos
- [ ] Nó 13: compra de teste completa + decisão de captura escrita (sim/não)
- [ ] Nó 14: hipótese + tabela matar/escalar impressas antes de gastar, R$ 100 separados
- [ ] Nó 15: responsável pela leitura do dia 5 nomeado (quem lê, quando lê, onde registra)

**Se 1 item deste QA estiver desmarcado, o teste não sobe.** Não é burocracia — é o que separa "testar a oferta" de "testar a própria desorganização".

---

## Como usar este playbook no próximo produto (reutilização)

1. Copie este arquivo e troque só os exemplos de glicose pelos do novo produto, nó por nó.
2. Não apague nós — se um nó "não se aplica", escreva por que não se aplica e quem decidiu isso.
3. O DAG não muda: a ordem 0 → 15 é a mesma para glicose, para Claude 40+ e para qualquer próximo candidato. O que muda é o conteúdo de cada nó.
4. Cada teste morto deixa 1 lição no swipe, com o nó que falhou. Depois de 3 testes, o playbook tem 3 lições reais — e o 4º teste já nasce sem esses 3 erros.

*Documento interno. Nada aqui foi gasto, publicado, enviado ou vendido. Próxima ação depende de aprovação expressa de Thomas.*
