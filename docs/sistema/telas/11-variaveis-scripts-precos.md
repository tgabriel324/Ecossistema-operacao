# Tela Variáveis, scripts e preços

## Objetivo
Editar script, mensagem, preço, oferta e regra como dado versionado, sem mexer no código e sem confundir proposta com vigente.

## Usuário e permissão
- Usuário principal: Thomas, funcionário e agente só na camada deles, cliente só na ficha dele.
- Permissão fina por papel, camada mãe nicho cliente, campanha e cliente específico.
- Quem não tem permissão não vê dado, não vê botão e não descobre pela busca.
- Gastar, enviar fora do padrão aprovado, apagar, mudar preço, desconto, escopo ou prazo e fechar negócio exigem sim específico de Thomas quando a ação for interna. Cliente só decide no escopo dele.
- Toda ação grava quem fez, quando, antes, depois, fonte e prova. Apagar é arquivar com histórico, nunca sumir registro.

## Dado real que a tela mostra
- camada mãe nicho cliente campanha, chave, valor vigente grande, faixa permitida, fonte, dono, versão, rascunho, teste, aprovação separada, histórico e volta atrás como versão nova.
- Dado vem do banco e da variável vigente na camada certa. Exemplo só aparece marcado como exemplo.
- Número em proposta aparece marcado como proposta, nunca como vigente nem promessa ao cliente.
- Prazo vencendo aparece em número grande. Prazo estourado muda estado e gera alerta, não some.

## Ação principal
- Publicar versão aprovada. Uma ação principal por vez, visível sem caçar botão.

## Ações secundárias
- criar rascunho, aprovar teste, acompanhar, aprovar publicação, publicar, voltar atrás.
- Ação destrutiva ou fora do padrão pede confirmação com consequência escrita.

## Estados obrigatórios
- Carregando: esqueleto da tela, sem número falso piscando.
- Vazio: explica o que falta, quem destrava e botão da próxima ação permitida.
- Erro: diz o que falhou, o que foi preservado, plano B e botão tentar de novo quando seguro.
- Sem permissão: tela limpa, sem vazar dado, com caminho para pedir acesso.
- Sucesso: prova gravada e relida do banco, não só mensagem bonita.
- Parcial: mostra o que fechou, o que falta, dono e prazo. Parcial nunca aparece como pronto.
- Bloqueio externo: BM, número, API, pagamento ou acesso caído mostram contorno preparado e custo de esperar.

## Agente ligado
- agente propõe melhoria por feedback, auditor testa, Thomas aprova o que muda dinheiro ou cliente.
- Agente recebe fila fechada com contexto, regra vigente, critério, trava e formato de saída.
- Julgamento fica com agente ou humano. Mecânico repetido fica com script provado.
- Feedback negativo vira causa classificada, peça criada em rascunho, teste, auditor diferente e regra promovida por escopo.

## Métrica
- mudança sem quebra, teste aprovado, erro por variável, tempo para ajustar oferta.
- Métrica liga em dinheiro, prazo ou qualidade. Métrica vaidade não ocupa a tela principal.

## Prova e aceite
- Teste clicável na tela real, com dado gravado e relido do servidor.
- Print aberto comparado com a imagem aprovada da tela, lado a lado.
- Auditor diferente de quem construiu confere lista mestra desta tela.
- Aceite só com zero não e zero parcial, exceto decisão externa registrada com dono.
- Mobile e desktop conferidos sem corte, sem overflow e com ação principal alcançável.

## Referência visual e desejo
- Claro, clean, sem overload, número grande, uma ação por vez, pensado para ENTP com TDAH.
- Nível de desejo: produto premium que Thomas teria orgulho de mostrar, não dashboard genérico de card branco.
- Identidade Nyroh consistente, grafite e coral com parcimônia, sem verde dominante, tipografia forte, respiro, hierarquia óbvia.
- Imagem primeiro completa antes de codar. Front segue a imagem aprovada, conteúdo cabe na experiência, nunca o contrário.

## Critério de reprovação
- Reprova se parecer genérica, feia, confusa, com cara de IA ou abaixo da referência aprovada.
- Reprova se esconder prazo, dono, próximo passo, fonte ou prova.
- Reprova se mostrar dado mocado como real, proposta como vigente ou parcial como pronto.
- Reprova se ação principal competir com dez botões iguais.
- Reprova se cliente ver custo interno, regra da mãe, jargão interno ou dado de outro cliente.
- Reprova se texto tiver travessão gigante, promessa proibida ou preço fora da variável vigente.

## Especificação específica desta tela
- Valores vigentes iniciais: assinatura R$ 1000 por mês, downsell R$ 380 pagamento único, suporte segunda a sábado 8h às 18h. Faixa permitida, fonte e dono por variável. Preço fora da faixa exige exceção de Thomas. Métrica: mudança publicada com teste, erro por variável, tempo ajustar oferta.
- Suporte Nyroh: segunda a sábado, 8h às 18h, grave fora do horário com plantão registrado.
- Lista mestra de aceite desta tela: objetivo, usuário, permissão, dado com fonte, ação principal única, secundárias, estados, agente, métrica com limiar, prova clicável, banco relido, print comparado, mobile, desktop e reprovação própria.
- Referência visual desta tela: imagem própria gerada a partir deste arquivo, aprovada por Thomas antes do front, guardada na pasta imagens com mesmo slug.
