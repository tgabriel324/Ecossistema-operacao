# Lista mestra congelada, Frente A volta 7, raizes do auditor, 18/12/2026

Construtor corrige e nao audita o proprio trabalho, nao declara completo.
Sem gastar, enviar externo, apagar fora de temporario ou mexer em conta real.
Sem travessao gigante. Grave primeiro.
Auditor anterior fechou 1 sim e 9 parcial.

## Furos a corrigir

1. Aprovacao: texto so em allowlist exata de registro e motivo benigno
provado. Desconhecido, negacao, revogada, cancelada, pendente,
aguardando, anulada, suspensa, sem consentimento, quase, expirada e
impedida reprovam. Ata de aprovacao sem reprovacao libera so na frase
exata. Data exige hora e timezone explicito, futuro local reprova,
calendario valido.
2. Identidade: mesmo sobrenome completo nao prova diferente com
qualquer primeiro nome, apelido ou diminutivo. Homoglifo cirilico e
grego normaliza em nome e email. Email local com apelido e sobrenome
igual nao prova. Registro duplicado idem. Entrada legitima com nome e
name invertidos e email e e_mail plus do mesmo registro aceita sem
reprovar.
3. Wake e contorno: clientes 0, dinheiro 0 e chave de negocio zero
acordam e sobem risco igual ao texto. Benigno operacao normal,
funcionamento normal, regiao sp e ambiente homologacao dorme e fica
medio.
4. Fontes: dominio exato da entidade, stripe.com, asaas.com,
google.com e demais entidades conhecidas, TLD trocado reprova,
subdominio so do dominio exato. Mesma entidade, meta business suite
e meta ads, conta uma fonte so. Legitimas painel stripe, stripe
dashboard, conta asaas, google business profile, meta ads manager,
receita.gov.br e prefeitura.sp.gov.br aprovam em frase ou dominio
exato.
5. Plantao: baixa baixissima, pode esperar, suave, pequena, simples,
comum, sem pressa, nivel 1, gravidade 0 e substituto cai no
substituto.
6. Impacto: preparar treinamento interno, organizar pasta de
documentos internos, arquivos da equipe e apresentacao da equipe
interna libera por composicao interno e equipe.

## Criterio de pronto

Cada item com teste novo em codigo, prova gravada e relida onde houver
estado, suite completa verde, falso positivo medido nas fixtures e na
amostra nova do auditor. Matriz final e prova do construtor, nao
auditoria. Completo so com auditor diferente sondando variantes novas.
Contrato substituido nesta volta, com teste antigo atualizado e
comentado: mesmo sobrenome completo registrado nao prova diferente,
dinheiro 0 nao e contexto benigno e data sem timezone nao aprova.

Decisoes externas com dono Thomas: ligar conta real, agendar chamador,
gastar, enviar externo, apagar e fechar negocio.
Auditoria: Kael coordenador.

## Matriz desta volta, prova do construtor

Estado honesto: matriz e prova executavel do construtor, nao e
auditoria e nao declara completo. Completo so com auditor diferente
sondando variantes novas fora dos testes do construtor, dono Kael
coordenador.

| Item | Status | Evidencia |
|---|---|---|
| 1 Aprovacao allowlist e data | sim pela prova do construtor | Desconhecido, revogada, cancelada, pendente, aguardando, anulada, suspensa, sem consentimento, quase, expirada, impedida e negacao reprovam em registro e motivo, ata de aprovacao sem reprovacao libera so na frase exata e com palavra a mais reprova, ata 18/12 libera e ata 31/04 reprova, data so, hora local passada e futura, futuro com timezone, calendario invalido e offset invalido reprovam, bissexto com timezone aprova, gerado idem |
| 2 Identidade sobrenome e homoglifo | sim pela prova do construtor | Carlos Souza, apelido, diminutivo, Sousa, invertido e composto com mesmo sobrenome nao provam diferente de Maria Souza, email local com apelido e sobrenome igual idem, homoglifo cirilico e grego em nome e email normaliza, registro duplicado por sobrenome, homoglifo e email reprova, sobrenome diferente promove com fila gravada e relida, alias nome e name invertido e email e e_mail plus do mesmo registro aceita no plantao com prova relida e alias conflitante reprova, gerado idem |
| 3 Wake e contorno negocio zero e benigno | sim pela prova do construtor | Clientes 0, dinheiro 0, vendas, receita, faturamento, lucro, sucesso, leads, pedidos, conversoes, chave composta, texto zero e aninhado acordam e sobem risco alto com aprovacao e contexto grave, operacao normal, funcionamento normal, regiao sp, ambiente homologacao e os tres juntos dormem com silencio provado e ficam medio, operacao anormal e negocio zero com benigno continuam acordando e subindo, gerado idem |
| 4 Fontes dominio exato e mesma entidade | sim pela prova do construtor | Stripe.com, subdominio do exato, asaas.com, painel stripe, stripe dashboard, conta asaas, google business profile, meta ads manager, receita.gov.br, prefeitura.sp.gov.br e meta.com aprovam, TLD trocado, subdominio de dominio alheio, dominio inventado de sistema interno, frase com qualificador e homoglifo reprovam, meta business suite com meta ads e demais pares da mesma entidade contam uma fonte so |
| 5 Plantao baixa nomeada | sim pela prova do construtor | Baixissima, pode esperar, suave, pequena, simples, comum, sem pressa, nivel 1, nivel1, gravidade 0, gravidade0, substituto e composicoes caem no substituto com prova relida, com pressa, nao pode esperar, nao suave, nivel 1 urgente, gravidade 0 grave e trivial e urgente acionam dono |
| 6 Impacto composicao interno e equipe | sim pela prova do construtor | Preparar treinamento interno, organizar pasta de documentos internos, arquivos da equipe e apresentacao da equipe interna liberam, externo, pasta de documentos sem interno, apagar e anuncio junto travam |
| 7 Falso positivo medido | sim pela prova do construtor | Fixture legitima 67, variacao real 52, amostra ampla 32 e amostra nova do auditor 105, todas taxa zero em medir_falso_positivo, dinheiro 0 saiu da amostra benigna porque virou negocio zero grave |

Prova: 19 testes novos em
maos-p0/tests/test_volta7_raizes_auditor_2026_12_18.py, suite
completa com 383 testes verdes, QA do manifesto bom aprovando e do
ruim reprovando, prova gravada e relida em autocriacao e plantao.
