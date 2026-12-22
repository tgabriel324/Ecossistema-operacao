# Camadas do esqueleto de agente, correção de 17/12/2026

Thomas corrigiu a mistura: uma coisa é o projeto que estamos fazendo, outra é o esqueleto dos agentes que usamos, independente de qual projeto será. Houve mistura de camada em exemplos, skills e boilerplates ligados à operação atual. Esta é a separação oficial.

Regra: **projeto consome esqueleto, esqueleto não depende de projeto.**

## 1. Núcleo universal do agente

Independente de projeto, cliente, nicho e dono, salvo dono e aprovação configuráveis.

Identidade e contrato, estado, memória tipada, percepção com fonte, ciclos 0 a 6, pacote de contexto, blackboard tipado, fila durável com dono e lease, contrato de delegação, policy genérica configurável, tool gateway com catálogo e idempotência, QA objetivo genérico, trace, custo por sucesso verificado, saúde do squad, aprendizado governado, verificador independente, orçamento e teto anti-loop.

Código: `maos_p0/contexto.py`, `blackboard.py`, `fila.py`, `delegacao.py`, `policy.py`, `gateway.py`, `qa.py`, `trace.py`, `saude.py` e o detector genérico `garantias_de_resultado` em `comum.py`.

Skills universais: diagnóstico genérico, identidade com fonte, QA, pesquisa e fechamento de missão.

Boilerplates universais: agente especialista, empresa, front, backend e comunidade.

## 2. Adaptadores de operação

Regra da operação atual sobre o núcleo. Adaptador usa o núcleo, não mora dentro do núcleo como lei universal.

Aprovador padrão Thomas, papéis de cancelamento Thomas, Kael e coordenador, autorizados de registro Thomas e Kael, resultados cuja garantia é proibida nesta operação, preço proibido em site de cliente, janela de WhatsApp, follow-up por sinal, PDF diagnóstico comercial, site prêmio, oferta, call de venda, fechamento comercial, scripts de venda e exemplos reais como o caso Silvano.

Código e índice: `maos_p0/adaptadores.py`, casos de adaptador em `maos_p0/falhas.py`, skills e boilerplates marcados `adaptador-operacao` nos índices.

Trocar de operação é trocar adaptador e configuração. Policy aceita `config` com aprovador, ligar ou desligar verificação de promessa e alvos proibidos. Fila aceita papéis de cancelamento configurados. Gateway aceita autorizados de registro configurados. QA de texto liga preço proibido e promessa proibida pelo chamador.

## 3. Instâncias de projeto

Sistema universal de autoridade, MOVAI, Confiança, Money Machine e qualquer projeto futuro consomem núcleo e adaptadores. Projeto não define esqueleto.

Os 13 especialistas em `~/workspace/agentes-especialistas/` são instâncias do núcleo universal com adaptadores de operação. Eles não são o esqueleto em si. O exemplo `exemplos/especialista-datastorm.json` é exemplo de instância com adaptador DataStorm, não definição do agente universal.

Estado honesto continua: especialista instanciado em ficha não é especialista vivo em produção. Fila real ligada, chamador, orçamento, trace e missão real com prova são ligação de instância, missão separada por projeto.
