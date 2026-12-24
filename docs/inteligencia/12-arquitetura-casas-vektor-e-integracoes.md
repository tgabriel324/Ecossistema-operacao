# Arquitetura, casas, Vektor e integrações

## Arquitetura Nyroh

Nyroh é guarda-chuva. Cada agente ou frente importante tem casa própria, com front, URL e banco próprios quando fizer sentido, e núcleo comum leve. Núcleo guarda cliente, empresa, marca, usuário, permissão, contrato, plano, evento, aprovação, log de decisão e ligação entre agentes.

Ordem registrada: gestor de tráfego primeiro, cliente depois, Vektor como cérebro e mapa, carteira Nyroh por cima e operação nas casas. Repositório de casa nova só com decisão, dono e padrão de segurança.

## Vektor

Hierarquia oficial: Dono, Empresa, Marca, Produto ou Oferta, Funil mãe, Zona, Nó, Subfunil e Peça. Zonas: Descoberta, Interesse, Conversa, Fechamento, Entrega, Retenção e indicação.

Pessoa, dinheiro, execução e cérebro atravessam o mapa sem virar nível. Nicho e cidade são etiquetas. Canal, fase e ramo paralelo não são etapa em cascata. Funil único emaranhado é reprovado.

Importação certa cria empresa, marca, produto, funil, nó, nota e tarefa como entidades separadas, com prévia sem gravar, snapshot e rollback. Pacote em formato errado não prova importação.

## Prática segura de construção

- Repositório privado para inteligência e operação.
- Branch, diff, preview, tag de base boa e rollback.
- Banco separado por casa ou cliente quando houver risco de mistura.
- Migração aditiva, backup e restauração testada.
- Segredo fora do código, acesso mínimo e log de decisão.
- Print antes e depois, auditor diferente e prova no lugar real.
- Front que funciona se preserva literal. Backend e banco só cirúrgicos por baixo quando a ordem for subir versão final sem alterar experiência.
- Código cru que falha mostra erro exato. Não corrigir experiência sem sim de Thomas.

## Integrações e limites

Cada integração registra: conta necessária, permissão, dono, trava de gasto, trava de envio, log, erro, rollback e prova.

Limites registrados:

- Disparo oficial não autoriza presumir acesso a gerenciador, API ou webhook que não foi provado.
- Vigia sem leitura ao vivo nunca afirma que viu a tela.
- Mensagem em rede social só dentro de padrão aprovado de texto, alvo e quantidade.
- Computador pessoal só por canal autorizado, conferindo conta na tela.
- Ferramenta pausada continua pausada até decisão de retomar.
- Gestor ou agente nunca afirma ser humano.

## Estado honesto

Base de agentes, documentos e código local não provam produção, cliente pagando, integração real, isolamento, retenção ou dinheiro. Caminho seguro é concierge assistido no primeiro cliente, com Raphael e Luiz conferindo exceção e Thomas aprovando o sensível. Regra provada vira script e agente depois.
