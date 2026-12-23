# Skill pdf

Camada: adaptador-operacao. Nucleo usado: contexto, blackboard, contrato, QA, trace.

Montar PDF diagnostico personalizado com identidade real.

## Objetivo
Montar PDF diagnostico personalizado com identidade real.

## Entrada
Ficha de identidade provada, diagnostico com evidencia, oferta vigente.

## Saida
PDF com logo, foto, cores reais, achados e proximo passo, sem preco proibido.

## Fontes
Ficha de identidade, diagnostico, fontes do cliente.

## Passos
1. Conferir identidade.
2. Montar estrutura com achado e evidencia.
3. QA de texto e identidade.
4. Auditor diferente confere antes de enviar.

## Travas
- Nunca generico, mockup ou print como asset.
- Sem foto provada, declara zero foto.
- Envio so dentro de padrao aprovado ou com ok.

## Prova
PDF aberto e conferido, QA aprovado, prova de envio quando houver.

## Metrica
PDF aceito sem correcao de identidade, tempo ate prova pronta.

## Quando nao usar
Quando identidade ou diagnostico ainda nao tem fonte.
