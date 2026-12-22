# Gestor de Onboarding Nyroh

Link guiado para cliente passar acesso sem burocracia enorme, sem senha, continuando dono dos ativos.

Rodar local:
`python3 app/onboarding.py` e abrir `http://127.0.0.1:8799`
Token do operador: variável OPERADOR_TOKEN ou arquivo `estado/operador-token.txt` gerado na primeira subida, permissão 600. Nunca enviar ao cliente.

Fluxo: operador gera link, cliente faz 8 passos um por vez, empresa e domínio, Google, BM da Meta, página e Instagram, WhatsApp, conta de anúncio, pixel tag e código, revisão e revogação. Cada ativo gera pedido oficial registrado com status pendente, recebido, recusado ou revogado. Recebido exige evidência conferida.

Conferência automática pública de site, domínio, pixel, GTM, GA4, Instagram, Facebook, WhatsApp, verificação Google e schema. Fixture valida formato de BM, conta, pixel, página, Instagram, WhatsApp e Google sem fingir conta real.

Segurança: token só em hash, senha recusada, parceiro ou admin operacional como padrão, admin total só exceção com contrato, autorização registrada e plano de devolução, trilha de auditoria com hash encadeado, revogação de pedido e de link.

Scripts baratos: `scripts/vigia.py` silencioso sem novidade, wake só recusado ou pendente parado, com dedup. `scripts/conferir_publico.py site.com.br` confere entrada pública real.

Autocriação governada: script novo só promove reprovando caso ruim, aprovando caso bom e com auditor diferente do construtor.

Testes: `python3 -m unittest testes.test_onboarding -v`

Decisão externa de Thomas: publicar link, configurar ID oficial Nyroh real, enviar a cliente e piloto com conta real. Nada disso foi feito sem sim específico.
