# Boilerplate pdf-diagnostico

Camada: adaptador-operacao. Nucleo usado: variavel provada, checklist, QA objetivo, trace.

Gerador: `maos_p0.boilerplates.gerar("pdf-diagnostico", variaveis)`. Variavel so entra com valor e fonte provada, sem fonte o gerador recusa e lista a lacuna.

## Variaveis obrigatorias com fonte
- empresa
- logo
- achados_com_evidencia
- oferta_vigente

## Secoes
- capa com identidade real
- resumo do diagnostico
- achados com evidencia
- impacto
- plano de correcao
- proximo passo

## Checklist
- identidade conferida
- achado ligado a evidencia
- sem promessa proibida
- auditor diferente antes de enviar

## QA
- qa_identidade aprovado
- qa_texto aprovado

## Exemplo bom
Achados com link de evidencia e logo real da fachada.

## Exemplo ruim
Diagnostico generico sem evidencia, gerador recusa sem fonte.
