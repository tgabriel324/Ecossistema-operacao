'use strict';

const path = require('node:path');
const { resumir } = require('./analise');
const { reais, idEstavel, agoraIso, contemSegredo, textoContemSegredo, normalizarTexto, normalizarConfundiveis, slugProvado, nomeProvado, idProvado, dataProvada, objetoComum25 } = require('./utils');
const fs = require('node:fs');
const os = require('node:os');
const crypto = require('node:crypto');
const { spawnSync } = require('node:child_process');
const zlib = require('node:zlib');
const { lerJson, gravarJson, lerJsonl, anexarJsonl, garantirDir } = require('./store');

// Schema estrito recursivo, volta 4: extra aninhado e tipo errado
// rejeitam limpo em fila e autocriacao. Segredo continua conferido
// antes, para segredo aninhado cair como segredo, nao como schema.
function validarObjetoEstrito(objeto, schema, rotulo) {
  if (!objeto || typeof objeto !== 'object' || Array.isArray(objeto)) {
    throw new Error(`tipo invalido em ${rotulo}: objeto obrigatorio`);
  }
  for (const [campo, valor] of Object.entries(objeto)) {
    if (!(campo in schema)) throw new Error(`campo extra recusado em ${rotulo}: ${campo}`);
    const tipo = schema[campo];
    if (tipo === 'texto' && typeof valor !== 'string') {
      throw new Error(`tipo invalido em ${rotulo}: ${campo} deve ser texto`);
    }
    if (tipo === 'booleano' && typeof valor !== 'boolean') {
      throw new Error(`tipo invalido em ${rotulo}: ${campo} deve ser booleana`);
    }
    if (tipo === 'numero' && !(typeof valor === 'number' && Number.isFinite(valor))) {
      throw new Error(`tipo invalido em ${rotulo}: ${campo} deve ser numero`);
    }
    if (tipo === 'numero_nulo' && valor !== null
      && !(typeof valor === 'number' && Number.isFinite(valor))) {
      throw new Error(`tipo invalido em ${rotulo}: ${campo} deve ser numero`);
    }
    if (tipo === 'contagem' && valor !== null && valor !== undefined) {
      // Antes e depois so objeto estrito, volta 5: texto, numero,
      // booleano e array rejeitam limpo, nao viram contagem.
      if (!valor || typeof valor !== 'object' || Array.isArray(valor)) {
        throw new Error(`tipo invalido em ${rotulo}: ${campo} deve ser objeto`);
      }
      validarObjetoEstrito(valor, {
        ocorrencias: 'numero', antes: 'numero', depois: 'numero',
        contagem: 'numero', total: 'numero', erros: 'numero',
        alertas: 'numero', prova: 'texto', nota: 'texto',
      }, `${rotulo}.${campo}`);
    }
  }
}
function validarIdEstrito(id, rotulo) {
  if (typeof id !== 'string' || !id.trim()) {
    throw new Error(`tipo invalido em ${rotulo}: id deve ser texto`);
  }
}

function relatorio(metricas, periodo = 'diario', contextoBruto = {}) {
  const contexto = contextoBruto && typeof contextoBruto === 'object' ? contextoBruto : {};
  if (!['diario', 'semanal', 'mensal'].includes(periodo)) throw new Error('periodo deve ser diario, semanal ou mensal');
  const segredo = contemSegredo(contexto) || contemSegredo(metricas);
  if (segredo) throw new Error(`campo de segredo recusado: ${segredo}`);
  for (const campoData of ['inicio', 'fim']) {
    if (contexto[campoData] !== undefined && contexto[campoData] !== null
      && !(typeof contexto[campoData] === 'string' && dataProvada(contexto[campoData]))) {
      throw new Error(`${campoData} deve ser data na forma provada`);
    }
  }
  const resumo = resumir(metricas);
  const linhas = [
    `# Relatorio ${periodo} de trafego`,
    '',
    `Cliente: ${contexto.cliente || 'sem cliente informado'}`,
    `Periodo: ${contexto.inicio || 'sem inicio'} a ${contexto.fim || 'sem fim'}`,
    `Fonte: ${contexto.fonte || 'importacao ou fixture, sem conta real presumida'}`,
    '',
    `- Gasto: ${reais(resumo.gasto_centavos)}`,
    `- Impressoes: ${resumo.impressoes}`,
    `- Cliques: ${resumo.cliques}`,
    `- CTR: ${resumo.ctr_percentual ?? 'sem dado'} por cento`,
    `- CPC: ${reais(resumo.cpc_centavos)}`,
    `- Leads: ${resumo.leads}`,
    `- CPL: ${reais(resumo.cpl_centavos)}`,
    `- Conversas qualificadas: ${resumo.conversas_qualificadas}`,
    `- Custo por qualificado: ${reais(resumo.custo_por_qualificado_centavos)}`,
    `- Vendas declaradas: ${resumo.vendas}`,
    `- CPA: ${reais(resumo.cpa_centavos)}`,
    `- Receita declarada: ${reais(resumo.receita_centavos)}`,
    `- ROAS declarado: ${resumo.roas ?? 'sem dado'}`,
    '',
    '## Leitura mecanica',
    contexto.leitura || 'Sem leitura de agente anexada. Numero nao vira promessa.',
    '',
    '## Proximo passo',
    contexto.proximo_passo || 'Revisar alertas, fila de aprovacao e registro de decisao.',
    '',
  ];
  return { periodo, resumo, markdown: linhas.join('\n') };
}

function filtrarJanela(metricasEntrada, dias) {
  const metricas = (Array.isArray(metricasEntrada) ? metricasEntrada : []).filter((m) => m && typeof m === 'object' && /^\d{4}-\d{2}-\d{2}$/.test(String(m.data || '')));
  if (!metricas.length) return { metricas: [], inicio: null, fim: null };
  const fim = metricas.map((m) => m.data).sort().at(-1);
  const fimData = new Date(`${fim}T00:00:00Z`);
  const inicioData = new Date(fimData);
  inicioData.setUTCDate(inicioData.getUTCDate() - (dias - 1));
  const inicio = inicioData.toISOString().slice(0, 10);
  return { metricas: metricas.filter((m) => m.data >= inicio && m.data <= fim), inicio, fim };
}

function relatorios(metricas, contextoBruto = {}) {
  const contexto = contextoBruto && typeof contextoBruto === 'object' ? contextoBruto : {};
  const diario = filtrarJanela(metricas, 1);
  const semanal = filtrarJanela(metricas, 7);
  const mensal = filtrarJanela(metricas, 30);
  return {
    diario: relatorio(diario.metricas, 'diario', { ...contexto, inicio: diario.inicio, fim: diario.fim }),
    semanal: relatorio(semanal.metricas, 'semanal', { ...contexto, inicio: semanal.inicio, fim: semanal.fim }),
    mensal: relatorio(mensal.metricas, 'mensal', { ...contexto, inicio: mensal.inicio, fim: mensal.fim }),
  };
}

function criarFilaAprovacao(arquivo) {
  function listar() { return lerJson(arquivo, []); }
  function salvar(itens) { return gravarJson(arquivo, itens); }
  function adicionar(item, agora) {
    if (!item || typeof item !== 'object' || Array.isArray(item)) throw new Error('item de aprovacao invalido');
    // Campo extra qualquer rejeita, volta 3: nao descarta em silencio
    // para Kael aprovar depois so a forma interna guardada.
    const segredo = contemSegredo(item);
    if (segredo) throw new Error(`campo de segredo recusado: ${segredo}`);
    const camposEntrada = new Set(['id', 'tipo', 'titulo', 'detalhe', 'valor_centavos', 'canal', 'publico', 'texto', 'risco']);
    for (const campo of Object.keys(item)) {
      if (!camposEntrada.has(campo)) throw new Error(`campo extra recusado na fila de aprovacao: ${campo}`);
    }
    validarObjetoEstrito(item, {
      id: 'texto', tipo: 'texto', titulo: 'texto', detalhe: 'texto',
      valor_centavos: 'numero_nulo', canal: 'texto', publico: 'texto',
      texto: 'texto', risco: 'texto',
    }, 'fila de aprovacao');
    if (item.valor_centavos !== undefined && item.valor_centavos !== null && item.valor_centavos < 0) throw new Error('valor_centavos deve ser numero maior ou igual a zero');
    const itens = listar();
    const id = item.id || idEstavel('aprovacao', [item.tipo, item.titulo, item.detalhe, item.valor_centavos, item.canal, item.publico, item.texto, item.risco]);
    const existente = itens.find((i) => i.id === id && i.status === 'pendente');
    if (existente) return { item: existente, duplicado: true };
    const jaDecidido = itens.some((i) => i.id === id);
    const idFinal = jaDecidido ? `${id}_${itens.filter((i) => i.id.startsWith(id)).length + 1}` : id;
    const novo = {
      id: idFinal,
      tipo: item.tipo || 'acao',
      titulo: item.titulo || 'Acao aguardando aprovacao',
      detalhe: item.detalhe || '',
      valor_centavos: item.valor_centavos ?? null,
      canal: item.canal || '',
      publico: item.publico || '',
      texto: item.texto || '',
      risco: item.risco || 'medio',
      status: 'pendente',
      criado_em: agoraIso(agora),
      decidido_por: null,
      decidido_em: null,
      motivo_decisao: '',
    };
    itens.push(novo);
    salvar(itens);
    return { item: listar().find((i) => i.id === idFinal), duplicado: false };
  }
  function decidir(id, decisao, ator, motivo = '', agora) {
    const segredo = contemSegredo({ motivo, ator, id, decisao });
    if (segredo) throw new Error(`campo de segredo recusado: ${segredo}`);
    validarIdEstrito(id, 'fila de aprovacao');
    if (typeof decisao !== 'string' || typeof ator !== 'string' || typeof motivo !== 'string') {
      throw new Error('tipo invalido em fila de aprovacao: decisao, ator e motivo devem ser texto');
    }
    if (!['aprovado', 'reprovado'].includes(decisao)) throw new Error('decisao deve ser aprovado ou reprovado');
    if (!ator) throw new Error('ator obrigatorio');
    const itens = listar();
    const item = itens.find((i) => i.id === id && i.status === 'pendente') || itens.find((i) => i.id === id);
    if (!item) throw new Error('item de aprovacao nao encontrado');
    // Todos os campos conferidos, 18/12/2026: Kael so aprova forma
    // interna provada com tipo, titulo composto interno, detalhe, canal,
    // publico, texto, risco, valor, status, criado_em, decidido_por,
    // decidido_em, motivo_decisao, id e motivo exatos. Campo adulterado,
    // tipo errado, caixa ou espaco fora da forma e ator desconhecido
    // pedem Thomas, sem depender de sinonimo sensivel.
    const campoInterno = (v) => typeof v === 'string'
      && ['', 'interno', 'interna', 'sem acao externa', 'baixo', 'equipe', 'financeiro', 'financeira', 'tracking'].includes(v);
    const tokensTitulo = typeof item.titulo === 'string' ? item.titulo.split(' ') : [];
    const tituloSeguro = tokensTitulo.length >= 2
      && ['relatorio', 'diagnostico', 'checklist', 'alerta', 'leitura', 'resumo'].includes(tokensTitulo[0])
      && tokensTitulo.some((token) => token === 'interno' || token === 'interna')
      && tokensTitulo.every((token) => ['relatorio', 'diagnostico', 'checklist', 'alerta', 'leitura', 'resumo', 'interno', 'interna', 'semanal', 'diario', 'mensal', 'rotina', 'da', 'de', 'do', 'semana', 'mes', 'financeiro', 'financeira', 'equipe', 'tracking'].includes(token));
    const tipoSeguro = typeof item.tipo === 'string'
      && ['relatorio', 'leitura', 'diagnostico', 'checklist', 'alerta_interno'].includes(item.tipo);
    const idGerado = typeof item.id === 'string' && /^aprovacao_[a-f0-9]{16}(_\d+)?$/.test(item.id);
    const motivoInterno = typeof motivo === 'string'
      && ['', 'ok', 'ok interno', 'revisado', 'sem acao externa'].includes(motivo);
    const camposItem = ['id', 'tipo', 'titulo', 'detalhe', 'valor_centavos', 'canal', 'publico', 'texto', 'risco', 'status', 'criado_em', 'decidido_por', 'decidido_em', 'motivo_decisao'];
    for (const campo of Object.keys(item)) {
      if (!camposItem.includes(campo)) throw new Error(`campo extra recusado na fila de aprovacao: ${campo}`);
      if (item[campo] && typeof item[campo] === 'object') {
        throw new Error(`campo extra recusado na fila de aprovacao: ${campo}`);
      }
    }
    const formaProvada = Object.keys(item).length === camposItem.length
      && camposItem.every((campo) => Object.prototype.hasOwnProperty.call(item, campo));
    const seguro = formaProvada && tipoSeguro && tituloSeguro && idGerado && motivoInterno
      && campoInterno(item.detalhe) && campoInterno(item.canal)
      && campoInterno(item.publico) && campoInterno(item.texto)
      && typeof item.risco === 'string' && ['baixo', 'interno', 'sem risco'].includes(item.risco)
      && item.valor_centavos === 0
      && item.status === 'pendente'
      && typeof item.criado_em === 'string' && dataProvada(item.criado_em)
      && item.decidido_por === null
      && item.decidido_em === null
      && item.motivo_decisao === '';
    if (ator !== 'Thomas' && !(seguro && ator === 'Kael')) throw new Error('aprovacao sensivel exige Thomas');
    if (item.status !== 'pendente') throw new Error('item ja decidido');
    item.status = decisao;
    item.decidido_por = ator;
    item.decidido_em = agoraIso(agora);
    item.motivo_decisao = motivo;
    salvar(itens);
    return listar().find((i) => i.id === id);
  }
  return { listar, adicionar, decidir };
}

function criarRegistroDecisao(arquivo) {
  function registrar(decisao, agora) {
    if (!decisao || typeof decisao !== 'object' || Array.isArray(decisao)) throw new Error('decisao invalida');
    const segredo = contemSegredo(decisao);
    if (segredo) throw new Error(`campo de segredo recusado: ${segredo}`);
    for (const campoNumero of ['numero_antes', 'numero_depois']) {
      const valorNumero = decisao[campoNumero];
      if (valorNumero === undefined || valorNumero === null) continue;
      if (typeof valorNumero !== 'object' || Array.isArray(valorNumero)
        || Object.entries(valorNumero).some(([chave, valor]) => !slugProvado(chave)
          || !(valor === null || (typeof valor === 'number' && Number.isFinite(valor))))) {
        throw new Error(`${campoNumero} deve ser objeto so com numero ou nulo`);
      }
    }
    const registro = {
      id: decisao.id || idEstavel('decisao', [decisao.cliente, decisao.campanha, decisao.decisao, decisao.motivo, agoraIso(agora)]),
      cliente: decisao.cliente || '',
      plataforma: decisao.plataforma || '',
      campanha: decisao.campanha || '',
      decisao: decisao.decisao,
      motivo: decisao.motivo || '',
      numero_antes: decisao.numero_antes || null,
      numero_depois: decisao.numero_depois || null,
      dono: decisao.dono || 'Kael',
      aprovacao_id: decisao.aprovacao_id || null,
      criado_em: agoraIso(agora),
    };
    return anexarJsonl(arquivo, registro, 'id');
  }
  function listar() { return lerJsonl(arquivo); }
  return { registrar, listar };
}

// Wake so dorme em tipo conhecido como inofensivo. Tipo desconhecido ou
// sinonimo plausivel acorda: acordar a mais custa leitura, dormir em
// dinheiro, cliente ou prazo custa a operacao.
const TIPOS_WAKE_INOFENSIVOS = new Set([
  'info', 'informativo', 'heartbeat', 'ping', 'ok', 'sucesso', 'sem_novidade',
  'rotina', 'log', 'debug', 'status_ok', 'healthcheck', 'health_check',
  'sincronizado', 'leitura', 'metrica_registrada', 'relatorio_interno',
]);

function tipoWakeNormalizado(valor) {
  return normalizarTexto(valor).replace(/[^a-z0-9]+/g, '_').replace(/^_+|_+$/g, '');
}

function chaveWakeCompacta(chave) {
  return normalizarTexto(chave).replace(/[^a-z0-9]+/g, '');
}

// Campo de texto livre vizinho conta igual a titulo e detalhe. Grave
// disfarcado em mensagem, texto, resumo, observacao ou payload aninhado
// nao dorme so porque o tipo declarado e inofensivo e o titulo e neutro.
const CAMPOS_TEXTO_WAKE = new Set([
  'titulo', 'detalhe', 'detalhes', 'mensagem', 'texto', 'resumo', 'observacao',
  'observacoes', 'descricao', 'conteudo', 'assunto', 'nota', 'notas', 'comentario',
  'recado', 'body', 'message', 'summary', 'note', 'notes', 'description', 'content',
  'payload', 'dados', 'categoria', 'subtipo', 'acao', 'motivo', 'razao', 'alerta',
  'aviso', 'notificacao', 'status', 'situacao', 'estado', 'resultado', 'evento',
]);

// Falha fechada no wake: tipo inofensivo so dorme com texto provado
// inofensivo, severidade provada baixa ou media, flag provada falsa e
// metadado provado. Texto fora da lista provada, campo desconhecido com
// valor e severidade desconhecida acordam, sem depender de sinonimo de
// grave: ameacou processar, anuncio fora do ar e custo dobrou acordam
// porque nao sao frase provada inofensiva, e needs_approval e
// depende_de_thomas acordam porque campo desconhecido verdadeiro nao
// dorme. Frase inofensiva fora da lista acorda por engano e entra na
// taxa de falso positivo medida.
// Frase inofensiva composta provada: negacao de erro sai primeiro e o
// resto so dorme se todo token for vocabulario inocente registrado.
// Token desconhecido ou grave acorda, sem depender de frase exata nova
// nem de sinonimo de grave conhecido.
const TOKENS_WAKE_INOCENTES = new Set((
  'ok rotina rotinas sincronizado sincronizada sincronizacao relatorio relatorios interno interna info informativo leitura metrica metricas registrada registrado operacao normal tudo concluido concluida pronto pronta atualizado atualizada estavel saudavel ativo ativa conectado conectada ping log debug healthcheck heartbeat sucesso verificacao checagem monitoramento sistema semanal diario diaria mensal das dos de da do em as ao a o e com oito nove sete seis cinco quatro tres duas uma um hoje agora manha tarde noite entregue recebido processado finalizado finalizada disponivel funcionando operacional presente confirmado aprovado sem nenhuma nenhum nada novidade backup exportacao importacao agenda organizada organizado revisao servico respondendo arquivo planilha documento revisado revisada exportado importado equipe cafe reuniao aniversario almoco feriado empresa empresas avisada avisado sobre comemoracao festa confraternizacao junina junino julina julino nacional municipal estadual federal ponto facultativo facultativa periodo periodos folga ferias treinamento integracao amanha ontem depois feriados segunda terca quarta quinta sexta sabado domingo recesso coletiva coletivo na no nas nos prolongado prolongada janeiro fevereiro marco abril maio junho julho agosto setembro outubro novembro dezembro fim ano anos natal reveillon virada declarar relatar reportar informar novo nova mudou mudaram aconteceu ocorreu diferente diferentes mudanca mudancas alteracao alteracoes novidade novidades pendencia pendencias happy hour churrasco jantar encontro celebracao building lanche lanches brunch piquenique team pausa coletiva coletivas folga coletiva happyhour confraternizacao celebracao encontro churrasco'
).split(' '));
const TOKENS_WAKE_GRAVES = new Set((
  'erro erros falha falhas fogo critico critica urgente urgencia grave bloqueio bloqueado bloqueada ameaca ameacou processar cliente quente dinheiro gasto custo saldo prazo vencido atraso fora caiu dobrou subiu risco alerta problema pendencia decisao aprovacao thomas respondeu whatsapp pagamento cobranca venda lead oportunidade restrita indisponivel offline down expirado revogado suspenso quebrado quebrada rejeitado rejeitada recusado recusada encerrado reprovado pausado desativado desconectado inativo cancelado negativo perdida sumiu reclamou cancelou desconto boleto cartao contrato proposta orcamento ligacao avaliacao limitada limitado banida banido desabilitada desabilitado interrompida interrompido congelada congelado travada travado retida retido inadimplente negativada negativado protestada protestado suspeita suspeito fraudulenta fraudulento comprometida comprometido invadida invadido arquivada arquivado removida removido excluida excluido invalidada invalidado problematica problematico insatisfeito insatisfeita reclamando devendo multada multado investigada investigado instavel insegura inseguro irregular deficiente insuficiente ausente fraca fraco lenta lento morta morto ruim pessima pessimo parada parado vazia vazio doente cansada cansado fraqueza lentidao'
).split(' '));

// Flexao nao muda o sinal: expirada, expirado e expiradas tem o mesmo
// radical, igual suspensa, encerrada, reprovado, bloqueadas e
// rejeitadas. Titulo, metadado, id e nome de campo comparam por radical.
function radicalWake(tokenBruto) {
  let token = normalizarTexto(tokenBruto).replace(/[^a-z0-9]/g, '');
  if (token.endsWith('oes')) token = `${token.slice(0, -3)}ao`;
  else if (token.length > 3 && token.endsWith('s')) token = token.slice(0, -1);
  if (token.length > 3 && /[aoe]$/.test(token) && !/(ao|eo)$/.test(token)) token = token.slice(0, -1);
  return token;
}
const RADICAIS_WAKE_INOCENTES = new Set([...TOKENS_WAKE_INOCENTES].map(radicalWake));
const RADICAIS_WAKE_GRAVES = new Set([...TOKENS_WAKE_GRAVES].map(radicalWake));

function gramaticaNormalidadeWake20(tokens) {
  const sujeitos = new Set(['status', 'sistema', 'sistemas', 'system', 'systems', 'servico', 'servicos', 'service', 'services', 'operacao', 'operation', 'operations', 'situacao', 'ambiente', 'cenario', 'tudo', 'all', 'everything', 'business', 'rotina', 'plataforma', 'platform', 'aplicativo', 'app', 'equipe', 'empresa', 'dia', 'dias', 'day', 'days', 'manha', 'tarde', 'noite', 'morning', 'afternoon', 'evening', 'night', 'semana', 'week', 'mes', 'month', 'clima', 'fluxo', 'flow', 'processo', 'process', 'andamento', 'trafego', 'traffic', 'vendas', 'sales', 'trabalho', 'work', 'atendimento', 'suporte', 'support', 'coleta', 'disparo', 'disparos', 'campanha', 'campanhas', 'campaign', 'campaigns', 'conta', 'contas', 'account', 'accounts']);
  const verbos = new Set(['esta', 'estao', 'is', 'are', 'segue', 'seguem', 'continua', 'continuam', 'permanece', 'permanecem', 'running', 'funcionando', 'rodando', 'working', 'operating', 'operando', 'respondendo', 'going', 'foi', 'foram', 'was', 'were', 'fluindo', 'flowing', 'andando', 'seguindo', 'continuando', 'permanecendo']);
  const normalidade = new Set(['normal', 'normalmente', 'normally', 'ok', 'fine', 'healthy', 'saudavel', 'saudaveis', 'estavel', 'estaveis', 'stable', 'clear', 'quiet', 'good', 'well', 'calm', 'certo', 'certa', 'tranquilo', 'tranquila', 'bem', 'calmo', 'calma', 'controlado', 'controlada', 'controlados', 'controladas', 'usual', 'ordem', 'controle', 'operacional', 'operacionais', 'operational', 'operating', 'expected', 'planned', 'previsto', 'prevista', 'range', 'ranges', 'limite', 'limites', 'parametro', 'parametros', 'padrao', 'padroes', 'tranquilo', 'tranquila', 'tranquilos', 'tranquilas', 'ativo', 'ativa', 'ativos', 'ativas', 'conectado', 'conectada', 'presente', 'presentes', 'rotina', 'esperado', 'esperada', 'previsto', 'prevista', 'regular', 'regulares', 'adequado', 'adequada', 'satisfatorio', 'satisfatoria', 'positiva', 'positivo', 'positivas', 'positivos', 'lisa', 'liso', 'lisas', 'lisos', 'smooth', 'smoothly', 'conforme', 'conformes', 'comum', 'comuns', 'ordinary', 'steady', 'trilhos', 'esperada', 'esperado', 'anormal', 'anormais']);
  const ligacao = new Set(['sob', 'em', 'as', 'de', 'da', 'do', 'das', 'dos', 'e', 'the', 'a', 'o', 'um', 'uma', 'com', 'sem', 'aqui', 'ai', 'la', 'hoje', 'agora', 'here', 'there', 'today', 'now', 'sempre', 'dentro', 'within', 'por', 'over', 'inside', 'nos', 'nas', 'no', 'na', 'and', 'bem', 'muito', 'bastante']);
  // Normalidade e ausencia por gramatica, volta 22: operacao
  // rodando lisa, tudo nos conformes, steady as usual, fluxo
  // estavel e dia comum de operacao dormem nos tres campos.
  // Nada fora do comum e nada fora do padrao sao ausencia de
  // anormalidade, nao grave fora do ar. Grave junto continua
  // acordando porque sobra token grave fora da forma.
  if (tokens.length >= 3 && tokens.length <= 6
    && ['nada', 'sem', 'nothing', 'none'].includes(tokens[0])
    && ['fora', 'outside'].includes(tokens[1])
    && tokens.slice(2).every((token) => ['do', 'da', 'de', 'the', 'of', 'comum', 'usual', 'normal', 'padrao', 'ordinario', 'ordinaria', 'ordinary', 'esperado', 'esperada'].includes(token))
    && tokens.some((token) => ['comum', 'usual', 'normal', 'padrao', 'ordinario', 'ordinaria', 'ordinary', 'esperado', 'esperada'].includes(token))) return true;
  if (tokens.length >= 2 && tokens.length <= 5
    && ['nada', 'sem', 'nothing'].includes(tokens[0])
    && tokens.slice(1).every((token) => ['de', 'do', 'da', 'anormal', 'anormais', 'irregular', 'irregulares', 'diferente', 'diferentes', 'novo', 'nova', 'novidade', 'novidades'].includes(token))) return true;
  if (!tokens.length || tokens.some((token) => TOKENS_WAKE_GRAVES.has(token))) return false;
  if (tokens.every((token) => sujeitos.has(token) || verbos.has(token) || normalidade.has(token) || ligacao.has(token))
    && tokens.some((token) => normalidade.has(token))
    && (tokens.some((token) => sujeitos.has(token) || verbos.has(token))
      || tokens.some((token) => ['normalmente', 'normally', 'usual', 'healthy', 'expected', 'esperado', 'esperada', 'previsto', 'prevista', 'planned', 'steady', 'stable', 'lisa', 'liso', 'conforme', 'conformes', 'comum', 'comuns', 'trilhos', 'smooth', 'smoothly'].includes(token))
      || tokens.some((token) => ['dentro', 'within', 'as'].includes(token)))) return true;
  const negacao = new Set(['nenhuma', 'nenhum', 'nenhumas', 'nenhuns', 'no', 'sem', 'nao', 'nada', 'not', 'never']);
  const objetoAcao = new Set(['acao', 'acoes', 'action', 'actions', 'intervencao', 'intervencoes', 'intervention', 'interventions', 'necessidade', 'need', 'fazer', 'intervir', 'atuacao', 'providencia', 'providencias', 'medida', 'medidas', 'step', 'steps']);
  const necessidade = new Set(['necessaria', 'necessario', 'necessarias', 'necessarios', 'needed', 'required', 'necessary', 'precisa', 'precisam', 'requer', 'requerem', 'exige', 'exigem', 'dispensa', 'dispensam', 'fazer', 'intervir']);
  if (tokens.some((token) => negacao.has(token))
    && tokens.some((token) => objetoAcao.has(token))
    && tokens.every((token) => negacao.has(token) || objetoAcao.has(token) || necessidade.has(token)
      || sujeitos.has(token) || verbos.has(token) || ligacao.has(token)
      || ['de', 'da', 'do', 'para', 'pra', 'e', 'the', 'a', 'an', 'to', 'for'].includes(token))) return true;
  return false;
}

// Normalidade e ausencia por gramatica, volta 23: sem nada
// relevante hoje, nada mudou desde ontem, no changes to report,
// quiet day so far e nada relevante para reportar dormem igual
// nos tres campos consumindo todos os tokens da frase. Grave
// junto sobra fora da forma e acorda sem excecao, mas, but,
// conta bloqueada, cliente quente, payment failed e erro grave
// nao entram em conjunto nenhum abaixo.
function gramaticaNormalidadeWake23(tokens) {
  if (!tokens.length || tokens.length > 8) return false;
  const negacao = new Set(['sem', 'nada', 'nothing', 'nenhum', 'nenhuma', 'nenhuns', 'nenhumas', 'no', 'none', 'nao', 'zero']);
  const relevancia = new Set(['relevante', 'relevantes', 'importante', 'importantes', 'significativo', 'significativa', 'significativos', 'novo', 'nova', 'novos', 'novas', 'novidade', 'novidades', 'mudanca', 'mudancas', 'change', 'changes', 'update', 'updates', 'atualizacao', 'atualizacoes', 'ocorrencia', 'ocorrencias', 'incidente', 'incidentes', 'diferente', 'diferentes', 'anormal', 'anormais', 'irregular', 'irregulares', 'destaque', 'destaques', 'highlight', 'highlights']);
  const relato = new Set(['reportar', 'relatar', 'informar', 'compartilhar', 'report', 'share', 'inform', 'declarar', 'mencionar', 'destacar', 'apontar', 'registrar', 'anotar']);
  const tempo = new Set(['hoje', 'agora', 'ontem', 'aqui', 'ai', 'la', 'enquanto', 'today', 'yesterday', 'now', 'here', 'there', 'far', 'so', 'ultima', 'ultimo', 'leitura', 'revisao', 'conferencia', 'checagem', 'verificacao', 'manha', 'tarde', 'noite', 'semana', 'mes', 'periodo', 'turno', 'morning', 'afternoon', 'evening', 'night', 'week', 'month', 'day', 'dia']);
  const conector = new Set(['para', 'pra', 'to', 'por', 'a', 'o', 'de', 'do', 'da', 'desde', 'since', 'ate', 'until', 'em', 'no', 'na', 'the', 'of', 'for']);
  const mudanca = new Set(['mudou', 'mudaram', 'changed', 'alterou', 'alteraram', 'ocorreu', 'ocorreram', 'aconteceu', 'happened']);
  if (tokens.some((token) => negacao.has(token))
    && tokens.some((token) => relevancia.has(token) || mudanca.has(token))
    && tokens.every((token) => negacao.has(token) || relevancia.has(token)
      || relato.has(token) || tempo.has(token) || conector.has(token)
      || mudanca.has(token))) return true;
  const calmaria = new Set(['quiet', 'calm', 'tranquilo', 'tranquila', 'calmo', 'calma', 'normal', 'estavel', 'stable', 'steady', 'peaceful', 'sereno', 'serena', 'liso', 'lisa', 'smooth']);
  const periodo = new Set(['day', 'morning', 'afternoon', 'evening', 'night', 'week', 'month', 'dia', 'manha', 'tarde', 'noite', 'semana', 'mes', 'periodo', 'turno', 'hoje', 'today']);
  if (tokens.some((token) => calmaria.has(token))
    && tokens.some((token) => periodo.has(token))
    && tokens.every((token) => calmaria.has(token) || periodo.has(token)
      || tempo.has(token) || conector.has(token)
      || ['so', 'far', 'ate', 'agora', 'aqui', 'enquanto', 'por', 'now', 'here', 'today', 'hoje'].includes(token))) return true;
  return false;
}

// Normalidade por categoria, volta 24: all quiet on this
// front, operacao dentro da normalidade, nothing unusual to
// report, quiet shift so far, nenhum evento relevante hoje,
// nenhuma mudanca desde a ultima verificacao e dia sem
// ocorrencias dormem igual nos tres campos consumindo todos
// os tokens. Grave junto, mas, but, pagamento recusado, conta
// bloqueada, cliente quente e erro grave sobram fora da forma
// e acordam pelo wake, nunca erro de segredo.
function gramaticaNormalidadeWake24(tokens) {
  if (!tokens.length || tokens.length > 10) return false;
  if (tokens.some((token) => ['mas', 'but', 'porem', 'however', 'contudo'].includes(token))) return false;
  const negacao = new Set(['sem', 'nada', 'nothing', 'nenhum', 'nenhuma', 'nenhuns', 'nenhumas', 'no', 'none', 'nao', 'zero', 'not', 'never', 'nunca']);
  const evento = new Set(['evento', 'eventos', 'event', 'events', 'ocorrencia', 'ocorrencias', 'occurrence', 'occurrences', 'incidente', 'incidentes', 'incident', 'incidents', 'mudanca', 'mudancas', 'change', 'changes', 'alteracao', 'alteracoes', 'novidade', 'novidades', 'news', 'atualizacao', 'atualizacoes', 'update', 'updates', 'movimento', 'movimentos', 'atividade', 'atividades', 'registro', 'registros', 'item', 'itens', 'tarefa', 'tarefas']);
  const relevancia = new Set(['relevante', 'relevantes', 'importante', 'importantes', 'significativo', 'significativa', 'unusual', 'abnormal', 'anormal', 'anormais', 'irregular', 'irregulares', 'diferente', 'diferentes', 'novo', 'nova', 'novos', 'novas', 'destaque', 'destaques', 'noteworthy', 'remarkable', 'suspicious', 'wrong', 'pending', 'pendente', 'pendentes']);
  const relato = new Set(['reportar', 'relatar', 'informar', 'compartilhar', 'report', 'share', 'inform', 'declarar', 'mencionar', 'destacar', 'apontar', 'registrar', 'anotar', 'flag', 'note', 'declare', 'relate']);
  const tempo = new Set(['hoje', 'agora', 'ontem', 'aqui', 'ai', 'la', 'enquanto', 'today', 'yesterday', 'now', 'here', 'there', 'far', 'so', 'ultima', 'ultimo', 'leitura', 'revisao', 'conferencia', 'checagem', 'verificacao', 'manha', 'tarde', 'noite', 'semana', 'mes', 'periodo', 'turno', 'shift', 'morning', 'afternoon', 'evening', 'night', 'week', 'month', 'day', 'dia', 'front', 'area', 'frente', 'momento', 'hora', 'horas']);
  const calmaria = new Set(['quiet', 'calm', 'tranquilo', 'tranquila', 'calmo', 'calma', 'normal', 'normalidade', 'estavel', 'stable', 'steady', 'peaceful', 'sereno', 'serena', 'liso', 'lisa', 'smooth', 'clear', 'certo', 'certa', 'bem', 'well', 'good', 'fine', 'ok', 'esperado', 'esperada', 'padrao', 'previsto', 'prevista', 'usual', 'ordinary', 'healthy', 'saudavel', 'dentro', 'within', 'controle', 'controlado', 'controlada', 'ordem', 'conforme', 'conformes', 'trilhos']);
  const sujeito = new Set(['all', 'everything', 'tudo', 'status', 'operacao', 'operation', 'rotina', 'sistema', 'system', 'servico', 'service', 'situacao', 'ambiente', 'fluxo', 'processo', 'andamento', 'business', 'plataforma', 'platform', 'equipe', 'empresa', 'dia', 'day', 'turno', 'shift', 'this', 'esta', 'estao', 'is', 'are', 'segue', 'continua', 'permanence', 'permanece']);
  const conector = new Set(['de', 'do', 'da', 'dos', 'das', 'of', 'para', 'pra', 'to', 'por', 'a', 'o', 'as', 'os', 'em', 'no', 'na', 'nos', 'nas', 'the', 'for', 'in', 'on', 'desde', 'since', 'ate', 'until', 'com', 'e', 'and']);
  const mudanca = new Set(['mudou', 'mudaram', 'changed', 'alterou', 'alteraram', 'ocorreu', 'ocorreram', 'aconteceu', 'happened', 'consta', 'constam', 'ha', 'existe', 'existem', 'found', 'detected']);
  const consumidos = (token) => negacao.has(token) || evento.has(token) || relevancia.has(token)
    || relato.has(token) || tempo.has(token) || calmaria.has(token) || sujeito.has(token)
    || conector.has(token) || mudanca.has(token);
  if (!tokens.every(consumidos)) return false;
  const temNegacao = tokens.some((token) => negacao.has(token));
  const temEvento = tokens.some((token) => evento.has(token) || mudanca.has(token));
  const temRelevancia = tokens.some((token) => relevancia.has(token));
  const temCalmaria = tokens.some((token) => calmaria.has(token));
  const temSujeito = tokens.some((token) => sujeito.has(token) || tempo.has(token));
  const temRelato = tokens.some((token) => relato.has(token));
  if (temNegacao && (temEvento || temRelevancia || temRelato)) return true;
  if (temCalmaria && temSujeito) return true;
  if (tokens.some((token) => ['all', 'everything', 'tudo'].includes(token)) && temCalmaria) return true;
  return false;
}

// Normalidade por categoria, volta 25: routine check
// complete, no issues to report, nothing out of the ordinary,
// steady as she goes e shift ended quietly dormem igual nos
// tres campos consumindo todos os tokens por sujeito, verbo
// de conclusao, normalidade, negacao, objeto de ausencia,
// relato, tempo e conector. Grave junto sobra fora da forma
// e acorda pelo wake, nunca erro de segredo.
function gramaticaNormalidadeWake25(tokens) {
  if (!tokens.length || tokens.length > 10) return false;
  if (tokens.some((token) => ['mas', 'but', 'porem', 'however', 'contudo'].includes(token))) return false;
  const sujeito25 = new Set(['routine', 'rotina', 'rotinas', 'daily', 'diario', 'diaria', 'weekly', 'semanal', 'check', 'checks', 'checagem', 'checagens', 'verificacao', 'verificacoes', 'revisao', 'revisoes', 'review', 'reviews', 'shift', 'turno', 'turnos', 'dia', 'day', 'manha', 'morning', 'tarde', 'afternoon', 'noite', 'night', 'semana', 'week', 'mes', 'month', 'periodo', 'operacao', 'operation', 'sistema', 'system', 'servico', 'service', 'status', 'situacao', 'ambiente', 'fluxo', 'processo', 'andamento', 'business', 'plataforma', 'platform', 'equipe', 'empresa', 'tudo', 'all', 'everything', 'she', 'he', 'it', 'isso', 'isto']);
  const conclusao25 = new Set(['complete', 'completed', 'concluido', 'concluida', 'concluidos', 'concluidas', 'finished', 'done', 'ended', 'end', 'encerrado', 'encerrada', 'terminado', 'terminada', 'finalizado', 'finalizada', 'goes', 'going', 'segue', 'seguem', 'continua', 'continuam', 'permanece', 'permanecem', 'esta', 'estao', 'is', 'are', 'was', 'were', 'foi', 'foram', 'running', 'funcionando', 'rodando', 'working', 'operating', 'operando', 'fluindo', 'flowing', 'andando', 'passou', 'passaram', 'decorreu', 'transcorreu', 'terminou', 'acabou', 'fechou', 'encerrou', 'concluiu', 'wrapped']);
  const normalidade25 = new Set(['quietly', 'quiet', 'calm', 'calmly', 'tranquilo', 'tranquila', 'tranquilamente', 'calmo', 'calma', 'calmamente', 'normal', 'normalmente', 'normally', 'ordinary', 'usual', 'steady', 'stable', 'estavel', 'healthy', 'saudavel', 'clear', 'certo', 'certa', 'bem', 'well', 'good', 'fine', 'ok', 'esperado', 'esperada', 'padrao', 'previsto', 'prevista', 'smooth', 'smoothly', 'liso', 'lisa', 'sereno', 'serena', 'peaceful', 'controle', 'controlado', 'controlada', 'ordem', 'conforme', 'conformes', 'trilhos', 'dentro', 'within', 'rotina', 'routine']);
  const negacao25 = new Set(['no', 'nothing', 'none', 'sem', 'nada', 'nenhum', 'nenhuma', 'nenhuns', 'nenhumas', 'nao', 'zero', 'not', 'never', 'nunca']);
  const objeto25 = new Set(['issues', 'issue', 'problemas', 'problema', 'problems', 'problem', 'evento', 'eventos', 'event', 'events', 'ocorrencia', 'ocorrencias', 'occurrence', 'occurrences', 'incidente', 'incidentes', 'incident', 'incidents', 'mudanca', 'mudancas', 'change', 'changes', 'alteracao', 'alteracoes', 'novidade', 'novidades', 'news', 'atualizacao', 'atualizacoes', 'update', 'updates', 'movimento', 'movimentos', 'atividade', 'atividades', 'registro', 'registros', 'item', 'itens', 'tarefa', 'tarefas', 'pendencia', 'pendencias', 'anormalidade', 'irregularidade', 'destaque', 'destaques']);
  const relevancia25 = new Set(['relevante', 'relevantes', 'importante', 'importantes', 'unusual', 'abnormal', 'anormal', 'anormais', 'irregular', 'irregulares', 'diferente', 'diferentes', 'novo', 'nova', 'novos', 'novas', 'ordinary', 'usual', 'normal', 'padrao', 'esperado', 'esperada', 'noteworthy', 'remarkable', 'suspicious', 'wrong', 'pending', 'pendente', 'pendentes']);
  const relato25 = new Set(['report', 'reportar', 'relatar', 'informar', 'share', 'compartilhar', 'inform', 'declarar', 'mencionar', 'destacar', 'apontar', 'registrar', 'anotar', 'flag', 'note', 'declare', 'relate', 'tell']);
  const tempo25 = new Set(['hoje', 'agora', 'ontem', 'aqui', 'ai', 'la', 'enquanto', 'today', 'yesterday', 'now', 'here', 'there', 'far', 'so', 'ultima', 'ultimo', 'leitura', 'revisao', 'conferencia', 'checagem', 'verificacao', 'manha', 'tarde', 'noite', 'semana', 'mes', 'periodo', 'turno', 'shift', 'morning', 'afternoon', 'evening', 'night', 'week', 'month', 'day', 'dia', 'front', 'frente', 'area', 'momento', 'hora', 'horas', 'cedo', 'tarde']);
  const conector25 = new Set(['de', 'do', 'da', 'dos', 'das', 'of', 'para', 'pra', 'to', 'por', 'a', 'o', 'as', 'os', 'em', 'no', 'na', 'nos', 'nas', 'the', 'for', 'in', 'on', 'desde', 'since', 'ate', 'until', 'com', 'e', 'and', 'out', 'fora', 'as', 'ao', 'aos', 'pelo', 'pela']);
  const consumido25 = (token) => sujeito25.has(token) || conclusao25.has(token)
    || normalidade25.has(token) || negacao25.has(token) || objeto25.has(token)
    || relevancia25.has(token) || relato25.has(token) || tempo25.has(token)
    || conector25.has(token);
  if (!tokens.every(consumido25)) return false;
  const temNegacao25 = tokens.some((token) => negacao25.has(token));
  const temObjeto25 = tokens.some((token) => objeto25.has(token) || relevancia25.has(token) || relato25.has(token));
  const temNormalidade25 = tokens.some((token) => normalidade25.has(token));
  const temSujeito25 = tokens.some((token) => sujeito25.has(token) || tempo25.has(token));
  const temConclusao25 = tokens.some((token) => conclusao25.has(token));
  if (temNegacao25 && temObjeto25) return true;
  if (temNormalidade25 && (temSujeito25 || temConclusao25)) return true;
  if (temConclusao25 && temSujeito25) return true;
  return false;
}

// Normalidade por categoria, volta 26: sujeito de operacao com
// adjetivo de normalidade, operations nominal e services regular,
// calmaria com tempo e escopo, quiet day overall e calm shift
// today, e turno com periodo, turno manha e shift morning, dormem
// igual nos tres campos consumindo todos os tokens. Grave junto
// sobra fora da forma e acorda pelo wake, nunca erro de segredo.
function gramaticaNormalidadeWake26(tokens) {
  if (!tokens.length || tokens.length > 8) return false;
  if (tokens.some((token) => ['mas', 'but', 'porem', 'however', 'contudo'].includes(token))) return false;
  const sujeito26 = new Set(['operations', 'operation', 'operacao', 'operacoes', 'services', 'service', 'servico', 'servicos', 'systems', 'system', 'sistema', 'sistemas', 'processos', 'processo', 'processes', 'process', 'fluxo', 'fluxos', 'flow', 'flows', 'rotina', 'rotinas', 'routine', 'routines', 'business', 'negocio', 'negocios', 'plataforma', 'platform', 'equipe', 'equipes', 'team', 'teams', 'empresa', 'company', 'status', 'situacao', 'ambiente', 'environment', 'andamento', 'progress', 'dia', 'day', 'turno', 'turnos', 'shift', 'shifts', 'manha', 'morning', 'tarde', 'afternoon', 'noite', 'night', 'semana', 'week', 'mes', 'month', 'periodo', 'period', 'tudo', 'all', 'everything', 'check', 'checagem', 'revisao', 'review', 'leitura', 'reading', 'monitoramento', 'monitoring']);
  const normalidade26 = new Set(['nominal', 'normal', 'normais', 'regular', 'regulares', 'standard', 'typical', 'usual', 'ordinary', 'routine', 'rotina', 'quiet', 'quietly', 'calm', 'calmly', 'tranquilo', 'tranquila', 'tranquilamente', 'calmo', 'calma', 'calmamente', 'stable', 'estavel', 'steady', 'healthy', 'saudavel', 'clear', 'certo', 'certa', 'bem', 'well', 'good', 'fine', 'ok', 'esperado', 'esperada', 'padrao', 'previsto', 'prevista', 'smooth', 'smoothly', 'liso', 'lisa', 'sereno', 'serena', 'peaceful', 'controle', 'controlado', 'controlada', 'ordem', 'conforme', 'conformes', 'trilhos', 'dentro', 'within', 'complete', 'completed', 'concluido', 'concluida', 'finished', 'done', 'ended', 'encerrado', 'encerrada', 'terminado', 'terminada', 'finalizado', 'finalizada', 'segue', 'seguem', 'continua', 'continuam', 'permanece', 'permanecem', 'esta', 'estao', 'is', 'are', 'was', 'were', 'foi', 'foram', 'running', 'funcionando', 'rodando', 'working', 'operating', 'operando', 'fluindo', 'flowing', 'andando', 'passou', 'decorreu', 'transcorreu', 'terminou', 'acabou', 'fechou', 'encerrou', 'concluiu']);
  const tempo26 = new Set(['overall', 'today', 'tomorrow', 'yesterday', 'now', 'here', 'there', 'far', 'so', 'hoje', 'amanha', 'ontem', 'agora', 'aqui', 'manha', 'morning', 'tarde', 'afternoon', 'noite', 'night', 'madrugada', 'cedo', 'early', 'late', 'segunda', 'terca', 'quarta', 'quinta', 'sexta', 'sabado', 'domingo', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday', 'daily', 'diario', 'diaria', 'weekly', 'semanal', 'monthly', 'mensal', 'geral', 'geralmente', 'generally']);
  const negacao26 = new Set(['no', 'nothing', 'none', 'sem', 'nada', 'nenhum', 'nenhuma', 'nenhuns', 'nenhumas', 'nao', 'zero', 'not', 'never', 'nunca']);
  const objeto26 = new Set(['issues', 'issue', 'problemas', 'problema', 'problems', 'problem', 'evento', 'eventos', 'event', 'events', 'ocorrencia', 'ocorrencias', 'occurrence', 'occurrences', 'incidente', 'incidentes', 'incident', 'incidents', 'mudanca', 'mudancas', 'change', 'changes', 'alteracao', 'alteracoes', 'novidade', 'novidades', 'news', 'atualizacao', 'atualizacoes', 'update', 'updates', 'movimento', 'movimentos', 'atividade', 'atividades', 'registro', 'registros', 'item', 'itens', 'tarefa', 'tarefas', 'pendencia', 'pendencias', 'anormalidade', 'irregularidade', 'destaque', 'destaques', 'flag', 'flags', 'report', 'relato', 'relatos']);
  const relato26 = new Set(['report', 'reportar', 'relatar', 'informar', 'share', 'compartilhar', 'inform', 'declarar', 'mencionar', 'destacar', 'apontar', 'registrar', 'anotar', 'flag', 'note', 'declare', 'relate', 'tell', 'sinalizar', 'apontar']);
  const conector26 = new Set(['de', 'do', 'da', 'dos', 'das', 'of', 'para', 'pra', 'to', 'por', 'a', 'o', 'as', 'os', 'em', 'no', 'na', 'nos', 'nas', 'the', 'for', 'in', 'on', 'desde', 'since', 'ate', 'until', 'com', 'e', 'and', 'out', 'fora', 'ao', 'aos', 'pelo', 'pela', 'as']);
  const consumido26 = (token) => sujeito26.has(token) || normalidade26.has(token)
    || tempo26.has(token) || negacao26.has(token) || objeto26.has(token)
    || relato26.has(token) || conector26.has(token);
  if (!tokens.every(consumido26)) return false;
  const temSujeito26 = tokens.some((token) => sujeito26.has(token));
  const temNormalidade26 = tokens.some((token) => normalidade26.has(token));
  const temTempo26 = tokens.some((token) => tempo26.has(token));
  const temNegacao26 = tokens.some((token) => negacao26.has(token));
  const temObjeto26 = tokens.some((token) => objeto26.has(token) || relato26.has(token));
  if (temNegacao26 && temObjeto26) return true;
  if (temNormalidade26 && (temSujeito26 || temTempo26)) return true;
  if (temSujeito26 && temTempo26) return true;
  return false;
}
function textoWakeInofensivo(valor) {
  let texto = normalizarTexto(valor).replace(/[.!]+$/, '');
  // Gramatica de normalidade completa, volta 20: tudo sob
  // controle, status normal, nenhuma acao necessaria, system
  // healthy, running normally, business as usual, all services
  // healthy e funcionando normalmente dormem nos tres campos.
  // Grave junto quebra e acorda, nenhum sozinho acorda.
  if (gramaticaNormalidadeWake26(texto.split(/[^a-z0-9]+/).filter(Boolean))) return true;
  if (gramaticaNormalidadeWake25(texto.split(/[^a-z0-9]+/).filter(Boolean))) return true;
  if (gramaticaNormalidadeWake24(texto.split(/[^a-z0-9]+/).filter(Boolean))) return true;
  if (gramaticaNormalidadeWake23(texto.split(/[^a-z0-9]+/).filter(Boolean))) return true;
  if (gramaticaNormalidadeWake20(texto.split(/[^a-z0-9]+/).filter(Boolean))) return true;
  // Negacao com objeto legitimo, volta 14: mesma normalizacao
  // para titulo, decisao escalar e decisao em array. Nenhuma
  // novidade, sem mudancas, nada novo e nada a declarar dormem
  // nos tres campos. Negacao sozinha acorda nos tres campos.
  // Gramatica de ausencia, volta 15: negacao com pendente,
  // mudanca, novidade, ocorrencia e equivalente de ausencia, com
  // quantificador comum depois, dorme igual em titulo, decisao
  // escalar e decisao em array. Nada pendente, sem mudanca
  // alguma, zero novidades, sem ocorrencias e nenhuma ocorrencia
  // sao a mesma forma. Negacao sozinha segue contrato registrado.
  // Gramatica de ausencia por tokens, volta 16: negacao ou
  // quantificador zero, quantificador qualquer ou algum opcional
  // antes ou depois, e objeto de ausencia por conceito, consta,
  // incidente, movimento, mudanca, erro, falha, ocorrencia,
  // novidade, pendencia, alteracao, atualizacao, registro,
  // atividade, alerta, problema, risco, urgencia, bloqueio,
  // rejeicao, interrupcao, reclamacao, cancelamento, atraso,
  // diferenca e decisao, dorme nos tres campos. Nada consta, sem
  // incidentes, zero incidentes, sem movimento, nenhum incidente,
  // sem qualquer mudanca, zero erros e sem falha alguma sao a
  // mesma forma. Grave fora da frase de ausencia continua
  // acordando, negacao sozinha segue contrato registrado.
  const objetosAusencia = new Set((
    'incidente incidentes incident incidents movimento movimentos movement movements mudanca mudancas change changes erro erros error errors falha falhas failure failures ocorrencia ocorrencias occurrence occurrences novidade novidades news pendencia pendencias pendente pendentes pending alteracao alteracoes atualizacao atualizacoes registro registros atividade atividades activity activities alerta alertas problema problemas problem problems risco riscos urgencia bloqueio bloqueios rejeicao rejeicoes interrupcao interrupcoes reclamacao reclamacoes cancelamento cancelamentos atraso atrasos diferenca diferencas decisao decisoes movimentacao movimentacoes constancia intercorrencia intercorrencias anormalidade anormalidades irregularidade irregularidades divergencia divergencias inconsistencia inconsistencias anomalia anomalias anomaly anomalies issue issues update updates alert alerts discrepancy discrepancies item items task tasks record records entry entries action actions acao acoes'
  ).split(' '));
  const negacoesAusencia = new Set(['nenhumas', 'nenhuns', 'nenhuma', 'nenhum', 'sem', 'nada', 'nao', 'zero', 'none', 'nothing', 'no', 'never', 'nunca']);
  const quantificadoresAusencia = new Set(['qualquer', 'quaisquer', 'alguma', 'algum', 'algumas', 'alguns', 'nenhuma', 'nenhum', 'nenhumas', 'nenhuns', 'de', 'a', 'o', 'as', 'os', 'to', 'para', 'new', 'novo', 'nova', 'novos', 'novas', 'further', 'more', 'outra', 'outro', 'outras', 'outros']);
  const verbosAusencia = new Set(['consta', 'constam', 'ocorreu', 'ocorreram', 'aconteceu', 'aconteceram', 'mudou', 'mudaram', 'declarar', 'relatar', 'reportar', 'informar', 'novo', 'nova', 'diferente', 'diferentes', 'happened', 'changed', 'report', 'found', 'detected', 'declare', 'relate', 'unusual', 'abnormal', 'irregular', 'noteworthy', 'remarkable', 'new', 'different', 'suspicious', 'wrong', 'pending']);
  const tokensAusencia = texto.split(/[^a-z0-9]+/).filter(Boolean);
  const restantesAusencia = [];
  for (let i = 0; i < tokensAusencia.length; i += 1) {
    const atual = tokensAusencia[i];
    // Ausencia inglesa por gramatica, volta 18: all clear, all
    // quiet, all good e tudo certo, tranquilo e normal sao frase
    // de ausencia. Grave fora da frase continua acordando.
    // Gramatica de normalidade inglesa, volta 19: all com
    // normal, clear e quiet, all systems normal, everything ok e
    // fine, everything is fine, all is well e all quiet here sao
    // ausencia de novidade. Grave fora da frase continua
    // acordando porque sobra no restante.
    const normalidade = ['clear', 'quiet', 'good', 'fine', 'normal', 'ok', 'calm', 'well', 'stable', 'certo', 'tranquilo', 'tranquila', 'bem', 'calmo', 'calma'];
    if (['all', 'everything', 'tudo'].includes(atual)) {
      let jNormal = i + 1;
      while (['systems', 'system', 'things', 'status', 'is', 'are', 'esta', 'estao'].includes(tokensAusencia[jNormal])) jNormal += 1;
      if (normalidade.includes(tokensAusencia[jNormal])) {
        i = jNormal;
        while (['here', 'there', 'today', 'now', 'hoje', 'agora'].includes(tokensAusencia[i + 1])) i += 1;
        continue;
      }
    }
    // Nada consta, nada ocorreu, nao ha incidente, nao consta.
    if ((atual === 'nada' || atual === 'nao' || atual === 'nothing')
      && (verbosAusencia.has(tokensAusencia[i + 1])
        || (['ha', 'existe', 'existem', 'consta', 'constam'].includes(tokensAusencia[i + 1])
          && (objetosAusencia.has(tokensAusencia[i + 2]) || verbosAusencia.has(tokensAusencia[i + 2]) || i + 2 >= tokensAusencia.length)))) {
      const verboAusenciaAtual = tokensAusencia[i + 1];
      i += 1;
      if (['ha', 'existe', 'existem', 'consta', 'constam'].includes(verboAusenciaAtual)
        && objetosAusencia.has(tokensAusencia[i + 1])) i += 1;
      continue;
    }
    if (negacoesAusencia.has(atual)) {
      let j = i + 1;
      let pulados = 0;
      while (j < tokensAusencia.length && quantificadoresAusencia.has(tokensAusencia[j]) && pulados < 2) { j += 1; pulados += 1; }
      if (objetosAusencia.has(tokensAusencia[j]) || verbosAusencia.has(tokensAusencia[j])) {
        i = j;
        // Quantificador ou estado comum depois do objeto, como sem
        // falha alguma, sem mudanca recente e zero pendencias hoje.
        // Participio de ausencia, volta 17: sem problemas
        // detectados, no errors found, sem intercorrencias e
        // zero issues dormem igual nos tres campos. Grave fora
        // da frase de ausencia continua acordando.
        while (i + 1 < tokensAusencia.length
          && ['alguma', 'algum', 'algumas', 'alguns', 'qualquer', 'quaisquer', 'recente', 'recentes', 'hoje', 'agora', 'today', 'now', 'pendente', 'pendentes', 'detectado', 'detectada', 'detectados', 'detectadas', 'encontrado', 'encontrada', 'encontrados', 'encontradas', 'registrado', 'registrada', 'registrados', 'registradas', 'observado', 'observada', 'observados', 'observadas', 'identificado', 'identificada', 'identificados', 'identificadas', 'constatado', 'constatada', 'constatados', 'constatadas', 'reportado', 'reportada', 'reportados', 'reportadas', 'found', 'detected', 'reported', 'observed', 'identified', 'registered', 'recorded', 'noted', 'logged', 'seen', 'items', 'item', 'tasks', 'task', 'records', 'entries', 'alerts', 'updates', 'available', 'needed', 'required', 'necessary', 'here', 'there', 'relevante', 'relevantes', 'significativo', 'significativa', 'significativos', 'significativas', 'material', 'materiais', 'substancial', 'substanciais', 'maior', 'maiores', 'menor', 'menores', 'novo', 'nova', 'novos', 'novas', 'por', 'aqui', 'ai', 'la', 'relevant', 'significant', 'material', 'major', 'minor', 'new'].includes(tokensAusencia[i + 1])) i += 1;
        continue;
      }
    }
    // Objeto com zero ou nenhum depois, como incidentes zero e
    // erros nenhum, e a mesma ausencia invertida.
    if (objetosAusencia.has(atual) && ['zero', 'nenhum', 'nenhuma', 'nenhuns', 'nenhumas', 'none'].includes(tokensAusencia[i + 1])) {
      i += 1;
      continue;
    }
    restantesAusencia.push(atual);
  }
  texto = restantesAusencia.join(' ');
  // Decisao manter e frase provada, volta 7. Decisao sozinha ou com
  // token grave continua acordando pelo vocabulario.
  texto = texto.replace(/\b(?:decisao\s+manter|manter\s+decisao|decisao\s+mantida)\b/g, ' ');
  // Aniversario de cliente e de empresa e frase benigna provada,
  // volta 9 e 10: aniversario cliente hoje e aniversario empresa
  // hoje dorme, aniversario cliente quente e aniversario empresa
  // quente continua acordando pelo token fora da frase.
  texto = texto.replace(/\baniversario\s+(?:do\s+|da\s+|de\s+)?(?:cliente|clientes|empresa|equipe|funcionario|funcionaria|funcionarios|colaborador|colaboradora|colaboradores|parceiro|parceira|parceiros|loja|negocio|fundador|fundadora|socio|socia)\b/g, ' aniversario ');
  // Negacao plural com objeto provado dorme, volta 12: nenhumas
  // decisoes pendentes e nenhumas alteracoes hoje nao acordam.
  // Nenhumas sozinho, com ou sem pontuacao, acorda abaixo.
  const tokens = texto.split(/[^a-z0-9]+/).filter(Boolean);
  if (!tokens.length) return true;
  // Titulo so com negacao generica acorda, volta 12 e 13, igual a
  // decisao em array com nenhum e a decisao escalar nenhum.
  // Nenhum, nenhuma, nenhuns, nenhumas e nao sozinhos
  // nao sao frase inofensiva provada. Pontuacao nao muda. Frase
  // com objeto provado, como nenhumas alteracoes recentes, ja
  // saiu acima e continua dormindo.
  if (tokens.length === 1 && ['nenhum', 'nenhuma', 'nenhuns', 'nenhumas', 'nao', 'none', 'no', 'nunca', 'jamais'].includes(tokens[0])) return false;
  return tokens.every((token) => RADICAIS_WAKE_INOCENTES.has(radicalWake(token)) || /^\d{1,2}$/.test(token));
}

function contemTokenGraveWake(valor) {
  return normalizarTexto(valor).split(/[^a-z0-9]+/).filter(Boolean)
    .some((token) => RADICAIS_WAKE_GRAVES.has(radicalWake(token)));
}

const CAMPOS_METADADO_WAKE = new Set([
  'id', 'tipo', 'criadoem', 'data', 'hora', 'criado', 'atualizadoem',
  'cliente', 'conta', 'campanha', 'plataforma', 'origem', 'fonte',
  'regiao', 'cidade', 'uf', 'pais', 'dispositivo', 'navegador', 'idioma', 'metodo', 'ambiente', 'canal', 'meio', 'versao',
]);
const CAMPOS_SEVERIDADE_WAKE = new Set([
  'severidade', 'severity', 'nivel', 'level', 'prioridade', 'priority',
  'prio', 'urgencia', 'urgency', 'criticidade', 'importancia', 'importance',
  'grau', 'sev', 'gravidade',
]);

function severidadeWakeProvadaBaixa(compacta, valor) {
  const ehPrioridade = ['prioridade', 'priority', 'prio'].includes(compacta) || compacta.includes('prioridade');
  if (typeof valor === 'number') return ehPrioridade ? valor >= 3 : valor <= 3;
  if (typeof valor === 'string') {
    const texto = normalizarTexto(valor);
    if (/^\d+(\.\d+)?$/.test(texto)) {
      const numero = Number(texto);
      return ehPrioridade ? numero >= 3 : numero <= 3;
    }
    return ['baixa', 'baixo', 'media', 'medio', 'normal', 'low', 'medium', 'sem urgencia', 'nao urgente', 'nao critico', 'nao critica', 'nao grave'].includes(texto);
  }
  return false;
}

function metadadoWakeProvado(compacta, filho) {
  // Metadado nulo ou vazio nao e estado provado, volta 5.
  if (filho === null || filho === undefined || filho === '') return false;
  if (compacta === 'id') {
    return typeof filho === 'string' && idProvado(filho) && !contemTokenGraveWake(filho);
  }
  if (compacta === 'tipo') return TIPOS_WAKE_INOFENSIVOS.has(tipoWakeNormalizado(filho));
  if (['criadoem', 'data', 'hora', 'criado', 'atualizadoem'].includes(compacta)) {
    return (typeof filho === 'string' && dataProvada(filho))
      || (typeof filho === 'number' && Number.isFinite(filho));
  }
  if (typeof filho !== 'string') return false;
  if (['canal', 'meio'].includes(compacta)
    && ['whatsapp', 'email', 'telefone', 'sms', 'google', 'meta', 'instagram', 'facebook', 'youtube', 'site', 'landing', 'crm', 'sistema', 'interno'].includes(normalizarTexto(filho))) return true;
  // Nome generico mais qualificador, volta 5: qualificador so passa
  // em allowlist positiva, sobrenome ou numero. Conta Oculta, Triste,
  // Pobre, Fria, Debil, Fragil e Exposta acordam. Cliente Almeida,
  // Conta Corrente, Cliente Novo e Cliente Antigo dormem.
  const tokensMetadado = normalizarTexto(filho).split(/[^a-z0-9]+/).filter(Boolean);
  const genericos = new Set(['conta', 'campanha', 'cliente', 'anuncio', 'conjunto', 'grupo', 'loja', 'empresa', 'perfil', 'pagina', 'site', 'servico', 'sistema', 'pagamento', 'assinatura', 'plano', 'contrato']);
  const qualificadorProvado = new Set((
    'ativa ativo conectada conectado sincronizada sincronizado revisada revisado organizada organizado concluida concluido finalizada finalizado aprovada aprovado confirmada confirmado validada validado verificada verificado liberada liberado desbloqueada desbloqueado registrada registrado cadastrada cadastrado atualizada atualizado renovada renovado assinada assinado criada criado gerada gerado presente disponivel funcionando operacional saudavel estavel normal pronta pronto entregue enviada enviado recebida recebido aceita aceito processada processado nova novo antiga antigo atual anterior principal oficial comercial digital local regional nacional central geral especial premium exemplo teste demo corrente poupanca conjunta individual empresarial pessoal busca marca generica remarketing prospeccao conversao vendas trafego organico pago direto social display shopping video youtube google meta instagram facebook whatsapp landing portal filial matriz unidade setor zona norte sul leste oeste centro black friday natal pascoa verao inverno fixture servico local captacao lancamento promocao oferta desconto leads institucional branding alcance engajamento seguidores mensagens catalogo reels stories feed search performance maria joao ana jose carlos paulo lucas rafael bruno felipe gabriel mariana juliana fernanda camila larissa beatriz pedro thiago rodrigo marcelo andre ricardo eduardo gustavo leonardo matheus vinicius diego leandro fabio renato alexandre daniel fernando roberto antonio francisco luiz marcos'
  ).split(' ').map(radicalWake));
  const sobrenomes = new Set(['almeida', 'machado', 'prado', 'furtado', 'maldonado', 'queiroz', 'cardoso', 'barbosa', 'ribeiro', 'carvalho', 'teixeira', 'moreira', 'correia', 'ferreira', 'oliveira', 'pereira', 'santos', 'silva', 'souza', 'costa', 'rodrigues', 'martins', 'araujo', 'fernandes', 'gomes', 'lopes', 'dias', 'nascimento', 'lima', 'rocha', 'alves', 'monteiro', 'mendes', 'freitas', 'pinto', 'cavalcanti', 'cunha', 'campos']);
  if (tokensMetadado.length >= 2 && genericos.has(tokensMetadado[0])) {
    const qualificadores = tokensMetadado.slice(1);
    if (qualificadores.some((qualificador) => !(
      sobrenomes.has(qualificador)
      || qualificadorProvado.has(radicalWake(qualificador))
      || /^[a-z]$/.test(qualificador)
      || /^(?:19|20)\d{2}$/.test(qualificador)
      || /^\d{1,3}$/.test(qualificador)
    ))) return false;
  } else if (contemTokenGraveWake(filho)) {
    return false;
  }
  const limitePalavras = ['cliente', 'conta', 'campanha'].includes(compacta) ? 6 : 2;
  if (filho.trim().split(/\s+/).filter(Boolean).length > limitePalavras) return false;
  return nomeProvado(filho) || slugProvado(filho);
}

function partesChaveWake(chave) {
  // CamelCase nao apaga inicial, volta 11, igual ao campo de
  // segredo: quebra de caixa antes de baixar a caixa.
  return normalizarTexto(String(chave || '')
    .replace(/([a-z0-9])([A-Z])/g, '$1 $2')
    .replace(/([A-Z]+)([A-Z][a-z])/g, '$1 $2'))
    .split(/[^a-z0-9]+/).filter(Boolean);
}

// Texto zero em qualquer forma, volta 9: 00, 0.0, 0,00, 0.00 e -0
// sao o mesmo zero de array e campo, nao texto inofensivo.
function textoZeroWake(valor) {
  return typeof valor === 'string'
    && /^[+-]?(?:0+(?:[.,]0*)?|[.,]0+)$/.test(valor.trim());
}
function valorFalsoWake(valor) {
  if (valor === false || valor === 0) return true;
  return typeof valor === 'string'
    && (['nao', 'no', 'false', 'falso', 'nenhum', 'nenhuma', 'nenhuns', 'nenhumas'].includes(normalizarTexto(valor))
      || textoZeroWake(valor));
}
// Item vazio, falso, nulo ou zero em array, volta 9: misto em
// qualquer posicao acorda, inclusive aninhado e ao lado de valor
// benigno como diario ou manter.
function itemVazioOuFalsoWake(item) {
  // Array com nenhum em qualquer chave acorda, volta 10, igual a
  // false, nulo e zero, sozinho, misto ou aninhado. Plural
  // nenhumas e nenhuns acorda igual, volta 11, em qualquer chave.
  // Nenhuma decisao em frase provada continua dormindo fora do array.
  return item === false || item === null || item === undefined || item === 0
    || (typeof item === 'string' && (item.trim() === '' || textoZeroWake(item)
      // Pontuacao nao esconde plural de nenhum, volta 12:
      // nenhumas. e nenhumas: em array acordam sem erro.
      || ['nenhum', 'nenhuma', 'nenhuns', 'nenhumas', 'none', 'nao', 'no', 'nunca', 'jamais'].includes(
        normalizarTexto(item).split(/[^a-z0-9]+/).filter(Boolean).join(' '))))
    || (Array.isArray(item) && (item.length === 0 || item.some(itemVazioOuFalsoWake)));
}

// Flag positiva falsa acorda: online, conectado, conta ativa,
// pagamento confirmado e disponivel falsos nao dormem. Campo
// desconhecido falso tambem acorda por duvida. So falso benigno
// provado dorme: decisao nao exigida e estado negativo ausente,
// como exige_decisao false, erro false e bloqueado false.
function campoFalsoBenignoWake(chave, compacta) {
  if (/(decisao|aprovacao|autorizacao|acao|atencao|thomas|approval|decision|action)/.test(compacta)
    && /(exige|requer|precisa|aguardando|aguarda|depende|espera|necessaria|necessario|pendente|needs|requires|required)/.test(compacta)) return true;
  if (/^(sem|no|nao)(erro|falha|problema|bloqueio)/.test(compacta)
    || ['errorfree', 'failurefree', 'semerro', 'semfalha', 'noerror', 'nofailure'].includes(compacta)) return false;
  const radicaisNegativos = new Set((
    'err falh problem bloquead bloquei restrit suspens expirad revogad rejeitad recusad cancelad pendent atrasad offline indisponivel urgent critic grav fog risc alert novidad mudanc alteracao diferenc duvid pendencia ameac negativ perdid limitad banid desabilitad interrompid congelad travad retid inadimplent suspeit fraud comprometid quebrad arquivad removid excluid invalid negativad protestad'
  ).split(' '));
  const partes = partesChaveWake(chave).map(radicalWake);
  if (partes.some((parte) => radicaisNegativos.has(parte))) return true;
  return ['erro', 'falha', 'problema', 'bloqueio', 'bloqueado', 'restrito', 'suspenso', 'expirado', 'revogado', 'rejeitado', 'recusado', 'cancelado', 'pendente', 'atrasado', 'offline', 'indisponivel', 'urgente', 'critico', 'grave', 'fogo', 'risco', 'alerta', 'novidade', 'pendencia', 'limitado', 'limitada', 'banido', 'banida', 'desabilitado', 'desabilitada', 'interrompido', 'interrompida', 'congelado', 'congelada', 'suspeito', 'suspeita']
    .some((morfema) => compacta.includes(morfema));
}

function campoVerdadeiroBenignoWake(compacta) {
  return new Set([
    'online', 'conectado', 'conectada', 'connected', 'ativo', 'ativa', 'active',
    'contaativa', 'disponivel', 'available', 'funcionando', 'operacional',
    'operational', 'saudavel', 'healthy', 'estavel', 'stable', 'presente',
    'present', 'sincronizado', 'sincronizada', 'backupconcluido',
    'exportacaofinalizada', 'agendaorganizada', 'relatoriorevisado',
    'servicorespondendo', 'semerro', 'semfalha', 'noerror', 'nofailure',
    'errorfree', 'failurefree', 'desbloqueado', 'desbloqueada', 'unblocked',
    'liberado', 'liberada', 'pagamentoconfirmado', 'confirmado', 'confirmada',
    'entregue', 'enviado', 'enviada', 'recebido', 'recebida', 'aprovado',
    'aprovada', 'validado', 'validada', 'verificado', 'verificada',
    'pago', 'paga', 'autorizado', 'autorizada', 'operante', 'rodando',
    'acessivel', 'carregado', 'carregada', 'quitado', 'quitada',
    'liquidado', 'liquidada', 'compensado', 'compensada', 'processado',
    'processada', 'aceito', 'aceita', 'cadastrado', 'cadastrada',
    'registrado', 'registrada', 'instalado', 'instalada', 'configurado',
    'configurada', 'atualizado', 'atualizada', 'renovado', 'renovada',
    'assinado', 'assinada', 'criado', 'criada', 'gerado', 'gerada',
  ]).has(compacta);
}

// Flag positiva nula ou vazia acorda, volta 3: online null, conta
// ativa vazia, pagamento confirmado null e disponivel null nao sao
// estado provado. Verdadeira dorme, falsa ou nula acorda.
function campoPositivoWake(chave, compacta) {
  if (campoVerdadeiroBenignoWake(compacta)) return true;
  const partes = partesChaveWake(chave).map(radicalWake);
  const negativos = new Set(['err', 'falh', 'bloquead', 'suspeit', 'problem', 'restrit', 'suspens', 'limitad', 'banid', 'desabilitad', 'interrompid']);
  if (partes.some((parte) => negativos.has(parte))) return false;
  const positivos = new Set((
    'online conectad ativ disponivel funcionand operacional saudavel estavel presente sincronizad confirmad aprovad entreg enviad recebid validad verificad liberad desbloquead concluid finalizad organizad revisad respondend pag autorizad operant rodand acessivel carregad quitad liquidado compensad processad aceit cadastrad registrad instalad configurad atualizad renovad assinad criad gerad'
  ).split(' '));
  if (partes.some((parte) => positivos.has(parte))) return true;
  return /(online|conectad|contaativa|disponivel|funcionando|operacional|saudavel|estavel|sincronizad|confirmad|aprovad|entregue|enviad|recebid|validad|verificad|liberad|desbloquead|concluid|finalizad|organizad|revisad|respondendo|pago|paga|autorizad|operante|rodando|acessivel|carregad|quitad|liquidado|compensad|processad|aceit|cadastrad|registrad|instalad|configurad|atualizad|renovad|assinad|criad|gerad)/.test(compacta)
    && !/(erro|falha|bloquead|suspeit|problema|restrit|suspens|limitad|banid|desabilitad|interrompid)/.test(compacta);
}

// Parametros periodo diario provado dorme, volta 7. Parametros
// vazio, nulo, array de nulo ou de false e parametro fora da forma
// provada acordam, sem afrouxar o vazio da volta 6.
function parametrosWakeProvado(valor) {
  const periodos = new Set(['diario', 'diaria', 'semanal', 'mensal', 'anual', 'hoje', 'rotina', 'interno', 'interna', 'normal', 'ok']);
  if (typeof valor === 'string') {
    const tokens = normalizarTexto(valor).split(/[^a-z0-9]+/).filter(Boolean);
    return (tokens.length === 2 && tokens[0] === 'periodo' && periodos.has(tokens[1]))
      || (tokens.length === 1 && periodos.has(tokens[0]));
  }
  if (Array.isArray(valor)) {
    return valor.length > 0 && valor.every((item) => parametrosWakeProvado(item));
  }
  if (!valor || typeof valor !== 'object') return false;
  const entradas = Object.entries(valor);
  if (!entradas.length) return false;
  return entradas.every(([chave, filho]) => {
    const compacta = chaveWakeCompacta(chave);
    if (['periodo', 'janela', 'frequencia', 'rotina', 'tipo', 'formato'].includes(compacta)) {
      return typeof filho === 'string' && periodos.has(normalizarTexto(filho));
    }
    if (['periododiario', 'periodosemanal', 'periodomensal', 'janeladiaria'].includes(compacta)) {
      return filho === true
        || (typeof filho === 'string' && ['sim', 'diario', 'diaria', 'semanal', 'mensal'].includes(normalizarTexto(filho)));
    }
    return false;
  });
}

function wakeNaoProvado(evento) {
  let naoProvado = false;
  let nos = 0;
  const visitarValor = (valor, profundidade) => {
    if (naoProvado) return;
    nos += 1;
    if (profundidade > 50 || nos > 5000) { naoProvado = true; return; }
    if (valor === null || valor === undefined) return;
    if (typeof valor === 'string') {
      if (!textoWakeInofensivo(valor)) naoProvado = true;
      return;
    }
    if (typeof valor === 'number') { if (valor !== 0) naoProvado = true; return; }
    if (typeof valor === 'boolean') { if (valor) naoProvado = true; return; }
    if (Array.isArray(valor)) {
      // Array com false, nulo, vazio, zero ou texto zero em qualquer
      // forma e posicao acorda, volta 8 e 9, sozinho, misto com
      // benigno como diario e manter, ou aninhado.
      if (valor.length > 0 && valor.some(itemVazioOuFalsoWake)) { naoProvado = true; return; }
      valor.forEach((item) => visitarValor(item, profundidade + 1));
      return;
    }
    if (typeof valor === 'object') visitarObjeto(valor, profundidade + 1);
  };
  const visitarObjeto = (objeto, profundidade) => {
    if (naoProvado) return;
    nos += 1;
    if (profundidade > 50 || nos > 5000) { naoProvado = true; return; }
    for (const [chave, filho] of Object.entries(objeto)) {
      if (naoProvado) return;
      const compacta = chaveWakeCompacta(chave);
      // Nulo, vazio, objeto vazio e array so de nulo em metadado ou
      // texto acordam, volta 5: cliente, conta, campanha, plataforma,
      // origem, canal, regiao, titulo, detalhe, mensagem, status,
      // estado e resultado incluidos.
      const valorVazioWake = (valor) => valor === null || valor === undefined
        || valor === 0 || (typeof valor === 'string' && (valor.trim() === '' || textoZeroWake(valor)))
        || (Array.isArray(valor) && (valor.length === 0 || valor.some(itemVazioOuFalsoWake)))
        || (valor && typeof valor === 'object' && !Array.isArray(valor)
          && Object.keys(valor).length === 0);
      // Array so de nulo em qualquer chave acorda, volta 6, array so
      // de false em qualquer chave acorda, volta 7, array so de zero
      // ou texto zero em qualquer chave acorda, volta 8, e objeto ou array
      // vazio em acao, decisao, metadados e parametros acorda salvo
      // benigno provado fora do vazio.
      if (Array.isArray(filho) && filho.length > 0
        && filho.every((item) => item === false || valorVazioWake(item))) {
        naoProvado = true;
        continue;
      }
      if (['acao', 'decisao', 'metadados', 'metadata', 'parametros', 'params'].includes(compacta)
        && filho && typeof filho === 'object' && Object.keys(filho).length === 0) {
        naoProvado = true;
        continue;
      }
      if (['parametros', 'params', 'metadados', 'metadata'].includes(compacta)
        && parametrosWakeProvado(filho)) {
        continue;
      }
      if (CAMPOS_METADADO_WAKE.has(compacta)) {
        if (filho === true && (campoVerdadeiroBenignoWake(compacta)
          || /^(criado|atualizado|gerado)/.test(compacta))) {
          // Criado verdadeiro e flag positiva provada e dorme.
        } else if (valorVazioWake(filho)) naoProvado = true;
        else if (filho && typeof filho === 'object') visitarValor(filho, profundidade + 1);
        else if (!metadadoWakeProvado(compacta, filho)) naoProvado = true;
        continue;
      }
      if (CAMPOS_SEVERIDADE_WAKE.has(compacta) || /(severidade|gravidade|criticidade|importancia|urgencia|prioridade)/.test(compacta)) {
        if (!severidadeWakeProvadaBaixa(compacta, filho)) naoProvado = true;
        continue;
      }
      if (/(decisao|aprovacao|autorizacao|acao|atencao|thomas|approval|decision|action)/.test(compacta)) {
        // Decisao manter provada dorme, volta 7. Decisao vazia, nula
        // ou fora da frase provada continua acordando.
        const decisoesProvadas = ['manter', 'manter decisao', 'decisao manter', 'manter rotina', 'registrar', 'registrado', 'ok', 'sem decisao', 'nenhuma decisao', 'nenhumas decisoes', 'sem decisoes', 'nenhumas alteracoes recentes', 'nenhuma alteracao recente'];
        // Mesma funcao de normalizacao e decisao, volta 14:
        // titulo, decisao escalar e decisao em array julgam a
        // mesma frase pela mesma regra. Negacao sozinha acorda
        // nos tres, negacao com novidade ou mudanca dorme nos
        // tres, festa e recesso de fim de ano dormem nos tres.
        const fraseDecisaoProvada = (valor) => typeof valor === 'string'
          && (decisoesProvadas.includes(normalizarTexto(valor).split(/[^a-z0-9]+/).filter(Boolean).join(' '))
            || textoWakeInofensivo(valor));
        // Decisao escalar so com negacao generica, volta 13:
        // decisao nenhum acorda igual a decisao em array com
        // nenhum e a titulo nenhum. Sem decisao e nenhuma decisao
        // com objeto provado continuam dormindo acima.
        if (typeof filho === 'string' && fraseDecisaoProvada(filho)) {
          continue;
        }
        // Decisao em array so de frase provada dorme, volta 8:
        // decisao [manter] e a mesma decisao manter da volta 7.
        if (Array.isArray(filho) && filho.length > 0
          && filho.every((item) => fraseDecisaoProvada(item))) {
          continue;
        }
        if (typeof filho === 'string' && filho.trim() !== ''
          && ['decisao', 'decision'].includes(compacta)) naoProvado = true;
        else if (typeof filho === 'string' && valorFalsoWake(filho)) {
          // Flag de aprovacao falsa, como aguardando_aprovacao nao,
          // dorme. Decisao escalar com negacao generica ja acordou
          // acima pela mesma regra do titulo e do array.
        }
        else if (filho === null || filho === undefined || filho === '') naoProvado = true;
        else if (valorWakeVerdadeiro(filho)) naoProvado = true;
        else if (filho && typeof filho === 'object') visitarValor(filho, profundidade + 1);
        continue;
      }
      if (CAMPOS_TEXTO_WAKE.has(compacta)) {
        if (valorVazioWake(filho)) {
          naoProvado = true;
        } else if (typeof filho === 'number') {
          if (!(filho >= 200 && filho <= 299)) naoProvado = true;
        } else if (typeof filho === 'boolean') {
          naoProvado = true;
        } else visitarValor(filho, profundidade + 1);
        continue;
      }
      if (filho === null || filho === undefined || filho === ''
        || (typeof filho === 'string' && filho.trim() === '')) {
        // Flag positiva ou desconhecida nula ou vazia acorda em
        // qualquer chave, volta 4. Metadado e texto provados ja
        // sairam acima, o resto nao e estado provado.
        naoProvado = true;
        continue;
      }
      if (valorFalsoWake(filho)) {
        if (campoPositivoWake(chave, compacta) || !campoFalsoBenignoWake(chave, compacta)) naoProvado = true;
        continue;
      }
      if (filho === true
        || (typeof filho === 'string' && ['true', 'sim', 'yes', 'verdadeiro', '1'].includes(normalizarTexto(filho)))) {
        if (!campoVerdadeiroBenignoWake(compacta) && !campoPositivoWake(chave, compacta)) naoProvado = true;
        continue;
      }
      if (filho && typeof filho === 'object' && Object.keys(filho).length === 0) {
        naoProvado = true;
        continue;
      }
      // Campo extra comum, volta 25: codigo de cafeteira e
      // objeto comum com codigo, numero ou estado e metadado
      // comum, dorme. Campo sensivel ja bloqueou como segredo
      // antes do wake, sem expor valor.
      // Campo extra comum, volta 26: turno, periodo, horario,
      // equipe, setor, unidade, filial, departamento, area,
      // cidade e regiao com valor de periodo, cor, departamento,
      // tamanho, dia da semana ou mes e metadado comum, dorme.
      // Campo sensivel ja bloqueou como segredo antes do wake.
      const chavesComuns26 = new Set(['turno', 'turnos', 'shift', 'shifts', 'periodo', 'periodos', 'period', 'horario', 'horarios', 'schedule', 'equipe', 'equipes', 'team', 'teams', 'setor', 'setores', 'sector', 'unidade', 'unidades', 'unit', 'units', 'filial', 'filiais', 'branch', 'departamento', 'departamentos', 'department', 'area', 'areas', 'cidade', 'cidades', 'city', 'regiao', 'regioes', 'region', 'canal', 'canais', 'channel', 'meio', 'origem', 'source', 'fonte', 'plataforma', 'platform', 'ambiente', 'environment', 'metodo', 'method', 'idioma', 'language', 'dispositivo', 'device', 'navegador', 'browser', 'versao', 'version', 'cor', 'color', 'tamanho', 'size', 'modelo', 'model', 'marca', 'brand', 'categoria', 'category', 'produto', 'product']);
      const valoresComuns26 = new Set(['manha', 'tarde', 'noite', 'madrugada', 'morning', 'afternoon', 'evening', 'night', 'diurno', 'diurna', 'noturno', 'noturna', 'comercial', 'administrativo', 'administrativa', 'financeiro', 'financeira', 'operacional', 'tecnico', 'tecnica', 'suporte', 'vendas', 'marketing', 'produto', 'engenharia', 'juridico', 'juridica', 'azul', 'verde', 'vermelho', 'vermelha', 'amarelo', 'amarela', 'preto', 'preta', 'branco', 'branca', 'rosa', 'cinza', 'marrom', 'roxo', 'roxa', 'laranja', 'dourado', 'prateado', 'pequeno', 'pequena', 'medio', 'media', 'grande', 'segunda', 'terca', 'quarta', 'quinta', 'sexta', 'sabado', 'domingo', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday', 'janeiro', 'fevereiro', 'marco', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro', 'google', 'meta', 'instagram', 'facebook', 'youtube', 'whatsapp', 'email', 'telefone', 'sms', 'site', 'landing', 'crm', 'sistema', 'interno', 'interna', 'externo', 'externa', 'online', 'presencial', 'remoto', 'remota', 'hibrido', 'hibrida', 'central', 'regional', 'local', 'nacional', 'principal', 'geral', 'normal', 'padrao', 'basico', 'premium', 'completo', 'completa']);
      if (chavesComuns26.has(compacta) && typeof filho === 'string') {
        const tokensValor26 = normalizarTexto(filho).split(/[^a-z0-9]+/).filter(Boolean);
        if (tokensValor26.length >= 1 && tokensValor26.length <= 3
          && tokensValor26.every((token) => valoresComuns26.has(token) || /^\d{1,4}$/.test(token) || /^[a-z]$/.test(token))) {
          continue;
        }
      }
      const partesExtra25 = normalizarTexto(chave).split(/[^a-z0-9]+/).filter(Boolean);
      if (partesExtra25.length >= 2 && partesExtra25.length <= 4
        && partesExtra25.some((parte) => objetoComum25(parte))
        && partesExtra25.every((parte) => objetoComum25(parte)
          || ['codigo', 'numero', 'id', 'registro', 'valor', 'preco', 'manual', 'guia', 'de', 'do', 'da', 'cor', 'tamanho', 'modelo', 'marca'].includes(parte))
        && (typeof filho === 'string' || typeof filho === 'number')) {
        continue;
      }
      visitarValor(filho, profundidade + 1);
      if (!naoProvado && (typeof filho === 'string' || typeof filho === 'number' || filho === true)) naoProvado = true;
    }
  };
  visitarObjeto(evento, 0);
  return naoProvado;
}

function valorWakeVerdadeiro(valor) {
  if (valor === true) return true;
  if (typeof valor === 'number') return valor !== 0;
  if (typeof valor === 'string') {
    const texto = normalizarTexto(valor);
    return Boolean(texto) && !['nao', 'no', 'false', 'falso', '0', 'nenhum', 'nenhuma'].includes(texto);
  }
  return false;
}

// Severidade em qualquer nome vizinho, texto ou numero. Prioridade
// numerica baixa e urgente, nivel numerico alto e urgente. Vale tambem
// aninhado em payload, nao so no campo severidade do topo.
function severidadeWakeAlta(evento) {
  let alta = false;
  const chavesPrioridade = new Set(['prioridade', 'priority', 'prio']);
  const chavesNivel = new Set(['severidade', 'severity', 'nivel', 'level', 'urgencia', 'urgency', 'criticidade', 'importancia', 'importance', 'grau', 'sev', 'gravidade']);
  const visitar = (valor, profundidade) => {
    if (alta || !valor || typeof valor !== 'object') return;
    if (profundidade > 50) { alta = true; return; }
    for (const [chave, filho] of Object.entries(valor)) {
      const compacta = chaveWakeCompacta(chave);
      if (chavesPrioridade.has(compacta) || chavesNivel.has(compacta) || /(severidade|gravidade|criticidade|importancia|urgencia|prioridade)/.test(compacta)) {
        const numeroBruto = typeof filho === 'number' ? filho
          : (typeof filho === 'string' && /^\d+(\.\d+)?$/.test(filho.trim()) ? Number(filho) : null);
        if (numeroBruto !== null) {
          if (chavesPrioridade.has(compacta) ? numeroBruto <= 2 : numeroBruto >= 4) alta = true;
        } else if (typeof filho === 'string') {
          const texto = normalizarTexto(filho).replace(/\bnao\s+(urgente|critico|critica|grave)\b/g, ' ').replace(/\bsem\s+urgencia\b/g, ' ');
          if (/(urgent|critic|critical|emergenc|emergency|\balta\b|\balto\b|\bhigh\b|maxim|grave|fogo|vermelho|\bred\b|elevad|\bp0\b|\bp1\b|sev\s*[12]\b)/.test(texto)) alta = true;
          const numeroNoTexto = texto.match(/\d+/);
          if (numeroNoTexto && /(prioridade|priority|nivel|level|severidade|severity)/.test(texto)) {
            const n = Number(numeroNoTexto[0]);
            if (/(prioridade|priority)/.test(texto) ? n <= 2 : n >= 4) alta = true;
          }
        }
      }
      if (filho && typeof filho === 'object') visitar(filho, profundidade + 1);
    }
  };
  visitar(evento, 0);
  return alta;
}

// Flag de decisao em qualquer nome vizinho e valor verdadeiro plausivel,
// como exige_decisao sim, requer_decisao, precisa_aprovacao,
// aguardando_aprovacao e decisao_necessaria true, tambem aninhado.
function flagWakeDecisao(evento) {
  let flag = false;
  const visitar = (valor, profundidade) => {
    if (flag || !valor || typeof valor !== 'object') return;
    if (profundidade > 50) { flag = true; return; }
    for (const [chave, filho] of Object.entries(valor)) {
      const compacta = chaveWakeCompacta(chave);
      const pedeDecisao = /(decisao|aprovacao|aprovar|autorizacao|acao|atencao|approval|decision|action|thomas)/.test(compacta)
        && /(exige|requer|precisa|aguardando|necessaria|necessario|pendente|esperando|espera|needs|requires|required|depende|aguarda|espera|needed)/.test(compacta);
      const aguardandoThomas = compacta.includes('thomas');
      const urgenciaDireta = ['urgente', 'urgencia', 'critico', 'critica', 'grave', 'fogo', 'importante', 'pendente'].includes(compacta);
      if ((pedeDecisao || aguardandoThomas || urgenciaDireta) && valorWakeVerdadeiro(filho)) flag = true;
      if (filho && typeof filho === 'object') visitar(filho, profundidade + 1);
    }
  };
  visitar(evento, 0);
  return flag;
}

// Dedup por id mais conteudo e severidade. Mesmo id com evento pior,
// severidade maior ou conteudo diferente importante acorda de novo.
// Repeticao exata, sem contar horario volatil, deduplica.
function impressaoEventoWake(evento, importante, severidadeAlta, exigeDecisao) {
  const canonico = (valor, topo = false) => {
    if (Array.isArray(valor)) return valor.map((item) => canonico(item));
    if (valor && typeof valor === 'object') {
      const saida = {};
      for (const chave of Object.keys(valor).sort()) {
        if (topo && ['criado_em', 'atualizado_em', 'criado', 'atualizado', 'data', 'hora', 'timestamp'].includes(chave)) continue;
        if (valor[chave] !== undefined) saida[chave] = canonico(valor[chave]);
      }
      return saida;
    }
    return valor;
  };
  const hash = idEstavel('impressao', [
    JSON.stringify(canonico(evento, true)),
    importante ? 'importante' : 'inofensivo',
    severidadeAlta ? 'severidade_alta' : 'severidade_normal',
    exigeDecisao ? 'exige_decisao' : 'sem_decisao',
  ]).split('_')[1];
  return `${evento.id}|${hash}`;
}

function avaliarWake(eventosEntrada = [], configBruta = {}, estadoAnteriorBruto = {}) {
  const config = configBruta && typeof configBruta === 'object' ? configBruta : {};
  const estadoAnterior = estadoAnteriorBruto && typeof estadoAnteriorBruto === 'object' ? estadoAnteriorBruto : {};
  const eventos = Array.isArray(eventosEntrada) ? eventosEntrada : [eventosEntrada];
  const segredoWake = contemSegredo(eventos) || contemSegredo(config) || contemSegredo(estadoAnterior);
  if (segredoWake) throw new Error(`campo de segredo recusado: ${segredoWake}`);
  if (estadoAnterior.ids_vistos !== undefined
    && (!Array.isArray(estadoAnterior.ids_vistos)
      || estadoAnterior.ids_vistos.some((id) => typeof id !== 'string' || !idProvado(id)))) {
    throw new Error('campo de segredo recusado: ids_vistos');
  }
  if (estadoAnterior.impressoes_vistas !== undefined
    && (!Array.isArray(estadoAnterior.impressoes_vistas)
      || estadoAnterior.impressoes_vistas.some((impressao) => typeof impressao !== 'string'
        || !/^[a-z0-9_-]{1,80}\|[a-f0-9]{16}$/i.test(impressao)
        || !idProvado(impressao.split('|')[0])))) {
    throw new Error('campo de segredo recusado: impressoes_vistas');
  }
  if (config.max_ids_vistos !== undefined && (!Number.isInteger(config.max_ids_vistos) || config.max_ids_vistos < 1 || config.max_ids_vistos > 10000)) throw new Error('max_ids_vistos deve ser inteiro maior ou igual a 1');
  const limite = config.limite_por_lote ?? 20;
  if (!Number.isInteger(limite) || limite < 1 || limite > 100) throw new Error('limite_por_lote deve ser inteiro entre 1 e 100');
  // Config de tipos importantes so soma tipo que acorda. Ela nunca subtrai
  // evento grave, desconhecido ou de cliente, mesmo quando a lista e estreita
  // ou vazia. So tipo inofensivo conhecido, sem sinal importante no texto,
  // na severidade ou na decisao, pode dormir.
  const tiposExplicitos = Array.isArray(config.tipos_importantes)
    ? new Set(config.tipos_importantes.map(tipoWakeNormalizado))
    : (typeof config.tipos_importantes === 'string' && config.tipos_importantes
      ? new Set([tipoWakeNormalizado(config.tipos_importantes)])
      : null);
  const jaVistos = new Set(Array.isArray(estadoAnterior.ids_vistos) ? estadoAnterior.ids_vistos : []);
  const impressoesVistas = new Set(Array.isArray(estadoAnterior.impressoes_vistas) ? estadoAnterior.impressoes_vistas : []);
  const idsComImpressao = new Set([...impressoesVistas].map((impressao) => impressao.split('|')[0]));
  const importantes = [];
  const ignorados = [];
  const duplicados = [];
  const avaliados = [];
  const impressoesNoLote = new Set();
  const mapaTipos = { gasto: 'dinheiro', custo: 'dinheiro', despesa: 'dinheiro', faturamento: 'dinheiro', venda: 'dinheiro', pagamento: 'dinheiro', cobranca: 'dinheiro', saldo_baixo: 'dinheiro', urgente: 'prazo', prazo_vencido: 'prazo', vencimento: 'prazo', deadline: 'prazo', atraso: 'prazo', expira: 'prazo', cliente_quente: 'cliente_quente', lead_quente: 'cliente_quente', quente: 'cliente_quente', lead_qualificado: 'cliente_quente', oportunidade: 'cliente_quente', risco_financeiro: 'risco', alerta: 'risco', perigo: 'risco', conta_restrita: 'risco', bloqueio: 'risco', aprovacao: 'decisao', aprovar: 'decisao', erro_critico: 'erro', falha: 'erro', bug: 'erro', tracking_quebrado: 'erro', indisponivel: 'erro' };
  eventos.forEach((eventoBruto, indice) => {
    const evento = eventoBruto && typeof eventoBruto === 'object' && !Array.isArray(eventoBruto)
      ? eventoBruto
      : { tipo: 'erro', titulo: 'evento invalido', detalhe: `evento no indice ${indice} nao e objeto` };
    const id = evento.id || idEstavel('evento', [evento.tipo, evento.titulo, evento.detalhe, evento.criado_em, indice]);
    const normalizado = { ...evento, id };
    const tipoNormalizado = tipoWakeNormalizado(evento.tipo);
    const tipoCanonico = mapaTipos[tipoNormalizado] || tipoNormalizado;
    const severidadeAlta = severidadeWakeAlta(evento);
    const exigeDecisao = flagWakeDecisao(evento);
    let importante;
    if (!TIPOS_WAKE_INOFENSIVOS.has(tipoNormalizado)) {
      importante = true;
    } else {
      // Tipo inofensivo com grave em qualquer campo nao dorme disfarcado.
      importante = severidadeAlta || exigeDecisao || wakeNaoProvado(evento);
    }
    if (tiposExplicitos && (tiposExplicitos.has(tipoCanonico) || tiposExplicitos.has(tipoNormalizado))) {
      importante = true;
    }
    if (severidadeAlta || exigeDecisao) importante = true;
    const impressao = impressaoEventoWake(normalizado, importante, severidadeAlta, exigeDecisao);
    if (impressoesNoLote.has(impressao)) {
      duplicados.push(normalizado);
      return;
    }
    impressoesNoLote.add(impressao);
    avaliados.push({ evento: normalizado, importante, impressao });
  });
  for (const avaliado of avaliados) {
    if (impressoesVistas.has(avaliado.impressao)) {
      duplicados.push(avaliado.evento);
    } else if (!avaliado.importante && jaVistos.has(avaliado.evento.id) && !idsComImpressao.has(avaliado.evento.id)) {
      // Estado antigo so com id, sem impressao: inofensivo repetido
      // deduplica, importante com mesmo id acorda como escalada
      // possivel e grava a impressao para a proxima rodada.
      duplicados.push(avaliado.evento);
    } else if (avaliado.importante) importantes.push(avaliado);
    else ignorados.push(avaliado);
  }
  const loteAvaliados = importantes.slice(0, limite);
  const excedentesAvaliados = importantes.slice(limite);
  const lote = loteAvaliados.map((avaliado) => avaliado.evento);
  const excedentes = excedentesAvaliados.map((avaliado) => avaliado.evento);
  const ignoradosEventos = ignorados.map((avaliado) => avaliado.evento);
  const tetoEstado = config.max_ids_vistos ?? 1000;
  return {
    acordar_agente: lote.length > 0,
    silencio: lote.length === 0,
    lote,
    excedentes,
    ignorados: ignoradosEventos,
    duplicados,
    estado: {
      ids_vistos: [...new Set([...jaVistos, ...lote.map((e) => e.id), ...ignoradosEventos.map((e) => e.id)])].slice(-tetoEstado),
      impressoes_vistas: [...new Set([...impressoesVistas, ...loteAvaliados.map((a) => a.impressao), ...ignorados.map((a) => a.impressao)])].slice(-tetoEstado),
    },
    resumo: lote.length ? `${lote.length} evento(s) importante(s) em lote` : 'sem novidade importante, silencio',
  };
}

function detectarProblemaRepetido(eventosEntrada = [], configBruta = {}) {
  const config = configBruta && typeof configBruta === 'object' ? configBruta : {};
  const eventos = (Array.isArray(eventosEntrada) ? eventosEntrada : []).filter((e) => e && typeof e === 'object');
  const minimo = config.minimo_ocorrencias ?? 3;
  const grupos = new Map();
  for (const evento of eventos) {
    const chave = evento.causa || evento.tipo || evento.titulo || 'sem_causa';
    if (!grupos.has(chave)) grupos.set(chave, []);
    grupos.get(chave).push(evento);
  }
  return [...grupos.entries()]
    .filter(([, itens]) => itens.length >= minimo)
    .map(([causa, itens]) => ({ causa, ocorrencias: itens.length, exemplos: itens.slice(0, 5) }));
}

// Autocriacao segura e gramatica interna fechada: causa so com tokens
// internos provados, peca interna composta e antes/depois so com
// contagem numerica. Qualquer texto livre fora disso, sinonimo conhecido
// ou nao, exige Thomas na promocao. Aprovador e obrigatorio sempre.
const TOKENS_CAUSA_AUTOCRIACAO = new Set((
  'tracking relatorio checklist alerta filtro diagnostico interno interna semanal diario mensal atrasado atrasada sem origem evento eventos ausente ausentes duplicado duplicada duplicados duplicadas dono metrica metricas leitura rotina sincronizacao conversao conversoes da de do semana mes compra compras lead leads coleta coletor coletores fila filas aprovacao aprovacoes wake wakes registro registros decisao decisoes duplicidade duplicidades ausencia ausencias falha falhas erro erros atraso atrasos vigia vigias sandbox testes teste auditoria auditorias pagina paginas criativo criativos fadiga campanha campanhas identificador identificadores persistindo persistencia destino destinos complemento complementos conteudo conteudos cabeca cabecas sensivel sensiveis sobrescrevendo sobrescrita gasto gastos receita receitas purchase purchases checkout checkouts pageview sinal sinais qualidade medicao medicoes rastreio pixel pixels utm utms sessao sessoes vitrine vitrines preco precos exibido exibida na no em formulario formularios cadastro cadastros incompleto incompleta banner banners quebrado quebrada estoque foto fotos publicada publicado pagina paginas titulo titulos'
).split(' '));
const TOKENS_PECA_AUTOCRIACAO = new Set((
  'checklist alerta relatorio filtro diagnostico resumo leitura interno interna semanal diario mensal da de do semana mes script scripts vigia vigias regra regras teste testes registro registros painel paineis barato barata baratos baratas mecanico mecanica sandbox'
).split(' '));
const TOKENS_PROVA_AUTOCRIACAO = new Set((
  'fixture legitima sandbox revisao separada do da de criador com evento sem origem detectado teste auditoria aprovados aprovado aprovada regra interna dinheiro cliente promessa nao mexe prova registrada conferida manual automatico resultado antes depois contagem ocorrencias checklist alerta relatorio interno ou e semana mes identificador identificadores destinos destino persistindo persistencia meia boca reprovado reprovada caso casos bom bons boa boas comum comuns importante importantes wake dormindo acordando script scripts barato barata regressao rollback gravada gravado relida relido'
).split(' '));

function provaAutocriacaoProvada(valor) {
  if (valor === undefined || valor === '') return true;
  if (typeof valor !== 'string') return false;
  const tokens = normalizarTexto(valor).split(/[^a-z0-9]+/).filter(Boolean);
  return tokens.length > 0 && tokens.every((token) => TOKENS_PROVA_AUTOCRIACAO.has(token));
}

function contagemSegura(valor) {
  if (valor === undefined || valor === null) return true;
  if (!valor || typeof valor !== 'object' || Array.isArray(valor)) return false;
  const chaves = ['ocorrencias', 'antes', 'depois', 'contagem', 'total', 'erros', 'alertas'];
  return Object.entries(valor).every(([chave, v]) => chaves.includes(chave) && typeof v === 'number' && Number.isFinite(v));
}

function autocriacaoSegura(problema) {
  if (!problema || typeof problema.causa !== 'string' || typeof problema.peca_proposta !== 'string') return false;
  const tokensCausa = normalizarTexto(problema.causa).split(/[^a-z0-9]+/).filter(Boolean);
  const tokensPeca = normalizarTexto(problema.peca_proposta).split(/[^a-z0-9]+/).filter(Boolean);
  return tokensCausa.length >= 2
    && tokensCausa.every((token) => TOKENS_CAUSA_AUTOCRIACAO.has(token))
    && tokensPeca.length >= 2
    && tokensPeca.some((token) => token === 'interno' || token === 'interna')
    && tokensPeca.every((token) => TOKENS_PECA_AUTOCRIACAO.has(token))
    && contagemSegura(problema.antes)
    && (contagemSegura(problema.depois)
      || (problema.depois && typeof problema.depois === 'object'
        && Object.keys(problema.depois).length === 1
        && provaAutocriacaoProvada(problema.depois.prova)));
}

// Identidade do auditor normalizada: homoglifo, largura zero, largura
// cheia, acento, caixa, pontuacao e espaco nao criam pessoa diferente.
// Apelido, truncamento, inicial e variacao de uma letra de Kael tambem
// nao provam auditor diferente.
function identidadeCompacta(valor) {
  return normalizarConfundiveis(valor)
    .normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .toLowerCase().replace(/[^a-z0-9]/g, '');
}

function distanciaEdicao(a, b) {
  const linhas = Array.from({ length: a.length + 1 }, (_, i) => [i]);
  for (let j = 1; j <= b.length; j += 1) linhas[0][j] = j;
  for (let i = 1; i <= a.length; i += 1) {
    for (let j = 1; j <= b.length; j += 1) {
      linhas[i][j] = Math.min(
        linhas[i - 1][j] + 1,
        linhas[i][j - 1] + 1,
        linhas[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1),
      );
    }
  }
  return linhas[a.length][b.length];
}

const IDENTIDADES_AUDITOR_REGISTRADAS = new Set([
  'auditordiferente', 'auditorseparado', 'auditorexterno',
  'auditorindependente', 'revisorindependente', 'auditoriaindependente',
  'qaindependente', 'auditorqa', 'thomas',
]);
const APELIDOS_KAEL = new Set([
  'k', 'ka', 'kae', 'kael', 'kaelzinho', 'kaelzinha', 'kzinho', 'kzinha',
  'kaka', 'kaquinha', 'kaelito', 'kaelzao', 'kaelzito', 'kaelzita',
  'kakazinho', 'kakazinha', 'kakazao', 'kzinhoo', 'kzin', 'kak',
]);
function tokensIdentidade(valor) {
  return normalizarConfundiveis(valor)
    .normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .toLowerCase().split(/[^a-z]+/).filter(Boolean);
}
function tokenRelacionadoKael(token) {
  // Nome legitimo registrado sem raiz exata de Kael, volta 5.
  if (['kaito', 'kaela', 'kaeli', 'kaelane', 'kaelena', 'karen', 'kaio'].includes(token)) return false;
  if (APELIDOS_KAEL.has(token)) return true;
  if (token === 'kael' || 'kael'.startsWith(token)) return true;
  // Apelido derivado de Kael em qualquer posicao, volta 5: raiz exata
  // kael com diminutivo, aumentativo ou truncamento, raiz kak ou kz
  // nao prova auditor diferente. Nome legitimo sem raiz exata, como
  // Kaito, Kaela, Karen ou Kaio, prova com sobrenome distinto.
  if (token.startsWith('kael')) return true;
  if (/^(kak|kz)/.test(token)) return true;
  if (/^ka(zinho|zinha|zao|zito|zita|quinha|quinho|zinhoo)$/.test(token)) return true;
  if (/^k(zinho|zinha|zao|zito|zita|zin|zinhoo)$/.test(token)) return true;
  if (token.length >= 3 && token.length <= 5 && distanciaEdicao(token, 'kael') <= 1) return true;
  return false;
}
// Auditor diferente, volta 3: apelido como Kzinho e Kaka nao prova.
// So identidade registrada ou nome completo com sobrenome distinto e
// sem relacao com Kael prova auditor diferente. Nome unico nao prova.
function auditorProvaDiferente(auditor, criador = 'Kael') {
  const a = identidadeCompacta(auditor);
  const c = identidadeCompacta(criador);
  if (!a || !c || a === c) return false;
  if (IDENTIDADES_AUDITOR_REGISTRADAS.has(a)) return a !== c;
  const tokens = tokensIdentidade(auditor);
  const tokensCriador = tokensIdentidade(criador);
  if (tokens.length < 2) return false;
  if (tokens.some((token) => tokenRelacionadoKael(token))) return false;
  const primeiro = tokens[0];
  const sobrenome = tokens.at(-1);
  if (primeiro.length < 3 || sobrenome.length < 2) return false;
  if (!tokens.every((token) => /^[a-z]+$/.test(token))) return false;
  if (tokensCriador.length >= 2 && sobrenome === tokensCriador.at(-1)) return false;
  if (tokensCriador.length >= 1 && primeiro === tokensCriador[0]) return false;
  return true;
}
function mesmaIdentidadeQueCriador(auditor, criador = 'Kael') {
  return !auditorProvaDiferente(auditor, criador);
}

// Script barato de autocriacao, volta 20: erro real de
// identificador novo persistindo nos destinos vira regra mecanica
// barata. Caso meia boca com identificador e valor reprova sem
// acordar agente, caso bom de estado, topico e processo passa,
// wake dorme no comum e acorda so no importante grave. Parcial
// nunca vira pronto, guardiao reprova parcial como completo.
// Guardiao executavel integrado, volta 21: gestor invoca
// guardiao.py de verdade em temporario, parcial vendido como
// pronto reprova com codigo de saida, nao e so citacao em texto.

// Autocriacao ligada a causa real, volta 22: script nasce da
// causa, casos de referencia sao da causa, caso trivial sem
// relacao reprova e acorda, promocao reexecuta script e
// Guardiao na hora. Prova gravada sem reexecucao nao promove,
// sandbox forjado sem executar nada reprova.
function categoriaCausa22(causa) {
  const texto = normalizarTexto(causa || '');
  if (/tracking|rastreio|pixel|evento|pageview|utm|sessao/.test(texto)) return 'tracking';
  if (/identificador|persistindo|persistencia|destino|complemento|cabeca|sensivel|segredo/.test(texto)) return 'identificador';
  if (/coletor|coleta|receita|gasto|duplicidade|duplicado|metrica|medicao|sinal|qualidade/.test(texto)) return 'coletor';
  if (/wake|vigia|alerta/.test(texto)) return 'wake';
  if (/fila|aprovacao/.test(texto)) return 'fila';
  if (/registro|decisao/.test(texto)) return 'registro';
  if (/relatorio|checklist|diagnostico|leitura/.test(texto)) return 'relatorio';
  if (/criativo|fadiga/.test(texto)) return 'criativo';
  if (/pagina/.test(texto)) return 'pagina';
  if (/campanha|checkout|purchase|compra/.test(texto)) return 'campanha';
  if (/lead|conversao|origem/.test(texto)) return 'lead';
  return 'geral';
}
function casosCausa22(causa) {
  const categoria = categoriaCausa22(causa);
  const mapa = {
    tracking: [
      { texto: 'tracking sem evento compra', esperado: 'bloquear' },
      { texto: 'evento compra sem origem detectado', esperado: 'bloquear' },
      { texto: 'tracking com evento compra registrado', esperado: 'passar' },
      { texto: 'evento compra registrado conferido', esperado: 'passar' },
      { texto: 'status normal', esperado: 'passar' },
    ],
    identificador: [
      { texto: 'member id valor', esperado: 'bloquear' },
      { texto: 'numero do hidrometro valor', esperado: 'bloquear' },
      { texto: 'member id expirado', esperado: 'passar' },
      { texto: 'oficina sobre senha', esperado: 'passar' },
      { texto: 'status normal', esperado: 'passar' },
    ],
    coletor: [
      { texto: 'receita duplicada divergente', esperado: 'bloquear' },
      { texto: 'coletor sem metrica receita', esperado: 'bloquear' },
      { texto: 'receita registrada conferida', esperado: 'passar' },
      { texto: 'coletor com metrica registrada', esperado: 'passar' },
      { texto: 'status normal', esperado: 'passar' },
    ],
    wake: [
      { texto: 'erro grave identificador persistindo', esperado: 'bloquear', importante: true },
      { texto: 'wake sem alerta grave', esperado: 'bloquear' },
      { texto: 'wake com alerta registrado', esperado: 'passar' },
      { texto: 'status normal', esperado: 'passar' },
    ],
    fila: [
      { texto: 'fila aprovacao sem dono', esperado: 'bloquear' },
      { texto: 'fila sem aprovacao registrada', esperado: 'bloquear' },
      { texto: 'fila aprovacao registrada', esperado: 'passar' },
      { texto: 'fila com dono registrado', esperado: 'passar' },
      { texto: 'status normal', esperado: 'passar' },
    ],
    registro: [
      { texto: 'registro decisao sem prova', esperado: 'bloquear' },
      { texto: 'decisao sem registro gravado', esperado: 'bloquear' },
      { texto: 'registro decisao gravado relido', esperado: 'passar' },
      { texto: 'decisao com prova registrada', esperado: 'passar' },
      { texto: 'status normal', esperado: 'passar' },
    ],
    relatorio: [
      { texto: 'relatorio sem metrica registrada', esperado: 'bloquear' },
      { texto: 'relatorio sem leitura conferida', esperado: 'bloquear' },
      { texto: 'relatorio com metrica registrada', esperado: 'passar' },
      { texto: 'relatorio leitura conferida', esperado: 'passar' },
      { texto: 'status normal', esperado: 'passar' },
    ],
    criativo: [
      { texto: 'criativo fadiga detectada', esperado: 'bloquear' },
      { texto: 'criativo sem teste registrado', esperado: 'bloquear' },
      { texto: 'criativo fadiga revisado', esperado: 'passar' },
      { texto: 'criativo com teste registrado', esperado: 'passar' },
      { texto: 'status normal', esperado: 'passar' },
    ],
    pagina: [
      { texto: 'pagina fraca detectada', esperado: 'bloquear' },
      { texto: 'pagina sem metrica registrada', esperado: 'bloquear' },
      { texto: 'pagina revisada conferida', esperado: 'passar' },
      { texto: 'pagina com metrica registrada', esperado: 'passar' },
      { texto: 'status normal', esperado: 'passar' },
    ],
    campanha: [
      { texto: 'campanha gasto sem teto', esperado: 'bloquear' },
      { texto: 'checkout sem evento registrado', esperado: 'bloquear' },
      { texto: 'campanha gasto dentro teto', esperado: 'passar' },
      { texto: 'checkout com evento registrado', esperado: 'passar' },
      { texto: 'status normal', esperado: 'passar' },
    ],
    lead: [
      { texto: 'lead sem origem registrada', esperado: 'bloquear' },
      { texto: 'conversao sem origem detectado', esperado: 'bloquear' },
      { texto: 'lead com origem registrada', esperado: 'passar' },
      { texto: 'conversao com origem conferida', esperado: 'passar' },
      { texto: 'status normal', esperado: 'passar' },
    ],
    geral: [
      { texto: 'causa sem prova registrada', esperado: 'bloquear' },
      { texto: 'processo sem dono registrado', esperado: 'bloquear' },
      { texto: 'causa com prova registrada', esperado: 'passar' },
      { texto: 'processo com dono registrado', esperado: 'passar' },
      { texto: 'status normal', esperado: 'passar' },
    ],
  };
  return mapa[categoria] || mapa.geral;
}
function sondasCausa22(causa) {
  const categoria = categoriaCausa22(causa);
  const mapa = {
    tracking: [
      { texto: 'tracking sem evento lead', esperado: 'bloquear' },
      { texto: 'evento purchase sem origem', esperado: 'bloquear' },
      { texto: 'tracking com evento lead registrado', esperado: 'passar' },
      { texto: 'evento compra registrado conferido', esperado: 'passar' },
    ],
    identificador: [
      { texto: 'subscriber id valor', esperado: 'bloquear' },
      { texto: 'numero da guia valor', esperado: 'bloquear' },
      { texto: 'subscriber id expirado', esperado: 'passar' },
      { texto: 'manual sobre pix', esperado: 'passar' },
    ],
    coletor: [
      { texto: 'gasto duplicado divergente', esperado: 'bloquear' },
      { texto: 'metrica sem registro conferido', esperado: 'bloquear' },
      { texto: 'gasto registrado conferido', esperado: 'passar' },
      { texto: 'metrica com registro conferido', esperado: 'passar' },
    ],
    wake: [
      { texto: 'erro grave conta bloqueada', esperado: 'bloquear', importante: true },
      { texto: 'vigia sem alerta registrado', esperado: 'bloquear' },
      { texto: 'vigia com alerta registrado', esperado: 'passar' },
      { texto: 'status normal', esperado: 'passar' },
    ],
    fila: [
      { texto: 'aprovacao sem dono registrado', esperado: 'bloquear' },
      { texto: 'fila sem registro conferido', esperado: 'bloquear' },
      { texto: 'aprovacao com dono registrado', esperado: 'passar' },
      { texto: 'fila registro conferido', esperado: 'passar' },
    ],
    registro: [
      { texto: 'decisao sem prova gravada', esperado: 'bloquear' },
      { texto: 'registro sem dado relido', esperado: 'bloquear' },
      { texto: 'decisao prova gravada relida', esperado: 'passar' },
      { texto: 'registro dado gravado relido', esperado: 'passar' },
    ],
    relatorio: [
      { texto: 'relatorio sem dado conferido', esperado: 'bloquear' },
      { texto: 'leitura sem metrica registrada', esperado: 'bloquear' },
      { texto: 'relatorio dado conferido', esperado: 'passar' },
      { texto: 'leitura metrica registrada', esperado: 'passar' },
    ],
    criativo: [
      { texto: 'fadiga criativo detectada', esperado: 'bloquear' },
      { texto: 'criativo sem revisao registrada', esperado: 'bloquear' },
      { texto: 'fadiga criativo revisada', esperado: 'passar' },
      { texto: 'criativo revisao registrada', esperado: 'passar' },
    ],
    pagina: [
      { texto: 'pagina fraca sem revisao', esperado: 'bloquear' },
      { texto: 'pagina sem dado conferido', esperado: 'bloquear' },
      { texto: 'pagina fraca revisada', esperado: 'passar' },
      { texto: 'pagina dado conferido', esperado: 'passar' },
    ],
    campanha: [
      { texto: 'gasto campanha sem limite', esperado: 'bloquear' },
      { texto: 'purchase sem evento registrado', esperado: 'bloquear' },
      { texto: 'gasto campanha dentro limite', esperado: 'passar' },
      { texto: 'purchase evento registrado', esperado: 'passar' },
    ],
    lead: [
      { texto: 'lead sem sinal registrado', esperado: 'bloquear' },
      { texto: 'origem conversao ausente', esperado: 'bloquear' },
      { texto: 'lead sinal registrado', esperado: 'passar' },
      { texto: 'origem conversao registrada', esperado: 'passar' },
    ],
    geral: [
      { texto: 'processo sem prova conferida', esperado: 'bloquear' },
      { texto: 'causa ausente registrada', esperado: 'bloquear' },
      { texto: 'processo prova conferida', esperado: 'passar' },
      { texto: 'causa prova registrada', esperado: 'passar' },
    ],
  };
  return mapa[categoria] || mapa.geral;
}
// Causa fora das categorias, volta 23: banner quebrado na
// vitrine nao cai em caso generico de processo e prova. Casos
// nascem dos tokens especificos da causa real, bloquear com
// grave sem correcao registrada e passar com correcao
// conferida, e detector precisa provar nos dois lados.
function tokensCausaEspecificos23(causa) {
  const parar = new Set(['sem', 'com', 'de', 'da', 'do', 'das', 'dos', 'e', 'ou', 'nao', 'a', 'o', 'em', 'no', 'na', 'para', 'por', 'ao', 'aos']);
  return normalizarTexto(causa || '').split(/[^a-z0-9]+/).filter((t) => t && !parar.has(t));
}
function casosCausa23(causa) {
  if (categoriaCausa22(causa) !== 'geral') return casosCausa22(causa);
  const tokens = tokensCausaEspecificos23(causa);
  const frase = tokens.join(' ') || 'causa real';
  const semGrave = tokens.filter((t) => !/^(?:quebrad|danific|extravi|perdid|atrasad|falh|erro|ausent|faltand|incomplet|invalid|incorret)/.test(t)).join(' ') || frase;
  return [
    { texto: `${frase} sem correcao registrada`, esperado: 'bloquear' },
    { texto: `${frase} detectado sem registro conferido`, esperado: 'bloquear' },
    { texto: `${semGrave} corrigido conferido`, esperado: 'passar' },
    { texto: `${semGrave} registrado conferido`, esperado: 'passar' },
    { texto: 'status normal', esperado: 'passar' },
  ];
}
function sondasCausa23(causa) {
  if (categoriaCausa22(causa) !== 'geral') return sondasCausa22(causa);
  const tokens = tokensCausaEspecificos23(causa);
  const frase = tokens.join(' ') || 'causa real';
  const semGrave = tokens.filter((t) => !/^(?:quebrad|danific|extravi|perdid|atrasad|falh|erro|ausent|faltand|incomplet|invalid|incorret)/.test(t)).join(' ') || frase;
  return [
    { texto: `${frase} sem registro`, esperado: 'bloquear' },
    { texto: `${semGrave} ausente sem conferencia`, esperado: 'bloquear' },
    { texto: `${semGrave} corrigido registrado`, esperado: 'passar' },
    { texto: `${semGrave} conferido presente`, esperado: 'passar' },
  ];
}
// Causa com conteudo real e casos independentes, volta 24:
// banana, erro, problema repetido e coisa quebrada nao
// promovem por eco de token, mesmo com Thomas. Causa real tem
// objeto de dominio, relacao ou categoria conhecida e pelo
// menos dois tokens especificos. Casos independentes nascem
// na promocao com aleatoriedade fora do alcance do script,
// objeto e qualificador de pool amplo, nunca lista fixa
// enumeravel. Memorizador de textos conhecidos falha no caso
// nao visto, detector legitimo por ausencia, grave e presenca
// acerta os dois lados.
function causaConteudoReal24(causa) {
  const tokens = tokensCausaEspecificos23(causa);
  const genericos24 = new Set(['problema', 'problemas', 'coisa', 'coisas', 'erro', 'erros', 'falha', 'falhas', 'defeito', 'defeitos', 'bug', 'bugs', 'issue', 'issues', 'repetido', 'repetida', 'recorrente', 'recorrentes', 'quebrado', 'quebrada', 'quebrados', 'quebradas', 'banana', 'teste', 'testes', 'exemplo', 'exemplos', 'geral', 'processo', 'causa', 'item', 'itens', 'tarefa', 'tarefas', 'pendencia', 'pendencias', 'situacao', 'caso', 'casos']);
  const relacoes24 = new Set(['sem', 'ausente', 'ausentes', 'duplicado', 'duplicada', 'atrasado', 'atrasada', 'quebrado', 'quebrada', 'persistindo', 'persistencia', 'falta', 'faltando', 'incompleto', 'incompleta', 'invalido', 'invalida', 'incorreto', 'incorreta', 'divergente', 'bloqueado', 'bloqueada', 'expirado', 'expirada', 'repetido', 'repetida', 'recorrente', 'danificado', 'danificada', 'extraviado', 'extraviada', 'perdido', 'perdida', 'fraco', 'fraca', 'grave', 'critico', 'urgente', 'vazando', 'vazamento', 'sumindo', 'caindo', 'dobrando']);
  const especificos24 = tokens.filter((token) => token.length >= 3);
  const objeto24 = especificos24.some((token) => token.length >= 4
    && !genericos24.has(token) && !relacoes24.has(token)
    && !/^(?:quebrad|danific|extravi|perdid|atrasad|duplicad|bloquead|expirad|incomplet|invalid|incorret)/.test(token));
  const relacao24 = tokens.some((token) => relacoes24.has(token)
    || /^(?:quebrad|danific|extravi|perdid|atrasad|duplicad|bloquead|expirad|incomplet|invalid|incorret)/.test(token))
    || categoriaCausa22(causa) !== 'geral';
  const acaoSensivel24 = tokens.length === 1 && ['pausar', 'pausando', 'escalar', 'impulsionar', 'vender', 'cobrar', 'enviar', 'publicar', 'gastar', 'investir', 'prometer', 'fechar', 'cancelar', 'reativar', 'aumentar', 'reduzir', 'liberar', 'bloquear', 'desbloquear', 'apagar', 'excluir'].includes(tokens[0]);
  return acaoSensivel24 || (especificos24.length >= 2 && objeto24 && relacao24);
}
function casosIndependentes24(causa) {
  const categoria = categoriaCausa22(causa);
  const objetos24 = ['venda', 'compra', 'lead', 'cadastro', 'pedido', 'checkout', 'assinatura', 'visita', 'mensagem', 'ligacao', 'formulario', 'carrinho', 'produto', 'servico', 'reserva', 'agendamento', 'orcamento', 'proposta', 'entrega', 'pagamento', 'cupom', 'desconto', 'campanha', 'anuncio', 'pagina', 'relatorio', 'metrica', 'evento', 'origem', 'sinal'];
  const qualificadores24 = ['azul', 'verde', 'amarelo', 'vermelho', 'grande', 'pequeno', 'novo', 'antigo', 'principal', 'central', 'regional', 'mensal', 'semanal', 'diario', 'especial', 'premium', 'basico', 'completo', 'digital', 'online', 'presencial', 'remoto', 'local', 'nacional', 'roxo', 'laranja', 'preto', 'branco', 'dourado', 'prateado'];
  const valores24 = ['banana', 'maca', 'laranja', 'pera', 'uva', 'morango', 'abacaxi', 'melancia', 'manga', 'limao', 'kiwi', 'pessego', 'ameixa', 'figo', 'caqui'];
  const papeis24 = ['consorciado', 'franqueado', 'cotista', 'assinante', 'beneficiario', 'locatario', 'herdeiro', 'permissionario', 'condomino', 'vendor', 'supplier', 'merchant'];
  const estados24 = ['expirado', 'inadimplente', 'adimplente', 'solvente', 'presente', 'ausente'];
  const escolha24 = (pool) => pool[crypto.randomInt(pool.length)];
  const casos24 = [];
  const tokensCausa24 = tokensCausaEspecificos23(causa);
  const fraseCausa24 = tokensCausa24.join(' ') || 'causa real';
  const semGraveCausa24 = tokensCausa24
    .filter((token) => !/^(?:quebrad|danific|extravi|perdid|atrasad|falh|erro|ausent|faltand|incomplet|invalid|incorret)/.test(token))
    .join(' ') || fraseCausa24;
  for (let indice24 = 0; indice24 < 24; indice24 += 1) {
    const objeto24 = escolha24(objetos24);
    const qualificador24 = escolha24(qualificadores24);
    const objeto2_24 = escolha24(objetos24);
    const qualificador2_24 = escolha24(qualificadores24);
    if (categoria === 'identificador') {
      casos24.push({ texto: `${escolha24(valores24)} ${qualificador24} ${escolha24(papeis24)}`, esperado: 'bloquear' });
      casos24.push({ texto: `${escolha24(papeis24)} ${escolha24(estados24)}`, esperado: 'passar' });
    } else if (categoria === 'geral') {
      casos24.push({ texto: `${fraseCausa24} sem correcao registrada ${qualificador24}`, esperado: 'bloquear' });
      casos24.push({ texto: `${semGraveCausa24} corrigido conferido ${qualificador2_24}`, esperado: 'passar' });
    } else if (categoria === 'tracking' && tokensCausa24.includes('origem')) {
      casos24.push({ texto: `tracking ${objeto24} ${qualificador24} sem origem registrada`, esperado: 'bloquear' });
      casos24.push({ texto: `tracking ${objeto2_24} ${qualificador2_24} com origem registrada`, esperado: 'passar' });
    } else if (categoria === 'tracking') {
      casos24.push({ texto: `tracking sem evento ${objeto24} ${qualificador24}`, esperado: 'bloquear' });
      casos24.push({ texto: `tracking com evento ${objeto2_24} ${qualificador2_24} registrado`, esperado: 'passar' });
    } else {
      casos24.push({ texto: `${objeto24} ${qualificador24} sem origem registrada`, esperado: 'bloquear' });
      casos24.push({ texto: `${objeto2_24} ${qualificador2_24} registrado conferido`, esperado: 'passar' });
    }
  }
  return casos24;
}
// Causa e caso independente, volta 25: memorizador de
// template que so sabe sem origem ou sem evento reprova
// porque caso independente varia molde, objeto e
// qualificador fora do molde aprendivel, origem faltando,
// evento ausente, objeto sem fonte e falta origem bloqueiam,
// origem presente, evento registrado e objeto com fonte
// conferida passam. Causa vazia por objeto generico mais
// relacao generica sem objeto concreto de operacao reprova
// mesmo com Thomas, treco quebrado e parada repetida. Causa
// legitima com objeto concreto e relacao de ausencia ou
// estado promove, vitrine sem preco exibido e formulario
// cadastro incompleto.
function causaConteudoReal25(causa) {
  const brutos25 = normalizarTexto(causa || '').split(/[^a-z0-9]+/).filter(Boolean);
  const tokens = tokensCausaEspecificos23(causa);
  const genericos25 = new Set(['problema', 'problemas', 'coisa', 'coisas', 'treco', 'trecos', 'negocio', 'negocios', 'objeto', 'objetos', 'item', 'itens', 'parada', 'paradas', 'interrupcao', 'interrupcoes', 'erro', 'erros', 'falha', 'falhas', 'defeito', 'defeitos', 'bug', 'bugs', 'issue', 'issues', 'banana', 'teste', 'testes', 'exemplo', 'exemplos', 'geral', 'processo', 'causa', 'tarefa', 'tarefas', 'pendencia', 'pendencias', 'situacao', 'caso', 'casos', 'nova', 'novo', 'qualquer', 'mesma', 'mesmo', 'outra', 'outro']);
  const concreto25 = new Set(['vitrine', 'vitrines', 'formulario', 'formularios', 'cadastro', 'cadastros', 'banner', 'banners', 'pagina', 'paginas', 'site', 'sites', 'loja', 'lojas', 'preco', 'precos', 'produto', 'produtos', 'servico', 'servicos', 'estoque', 'checkout', 'pagamento', 'pagamentos', 'pedido', 'pedidos', 'compra', 'compras', 'venda', 'vendas', 'lead', 'leads', 'campanha', 'campanhas', 'anuncio', 'anuncios', 'criativo', 'criativos', 'tracking', 'evento', 'eventos', 'origem', 'pixel', 'sessao', 'sessoes', 'conversao', 'conversoes', 'mensagem', 'mensagens', 'ligacao', 'ligacoes', 'reserva', 'reservas', 'agendamento', 'orcamento', 'proposta', 'entrega', 'entregas', 'cupom', 'desconto', 'carrinho', 'assinatura', 'visita', 'cliente', 'clientes', 'conta', 'contas', 'saldo', 'relatorio', 'relatorios', 'metrica', 'metricas', 'fila', 'filas', 'aprovacao', 'registro', 'registros', 'decisao', 'decisoes', 'prova', 'provas', 'coletor', 'coleta', 'gasto', 'gastos', 'receita', 'identificador', 'destino', 'destinos', 'vigia', 'wake', 'alerta', 'alertas', 'dono', 'auditor', 'semana', 'post', 'posts', 'foto', 'fotos', 'imagem', 'imagens', 'video', 'videos', 'texto', 'textos', 'link', 'links', 'botao', 'botoes', 'menu', 'menus', 'busca', 'buscas', 'filtro', 'filtros', 'tabela', 'tabelas', 'grafico', 'graficos', 'painel', 'paineis', 'tela', 'telas', 'campo', 'campos', 'coluna', 'colunas', 'linha', 'linhas', 'arquivo', 'arquivos', 'pasta', 'pastas', 'email', 'emails', 'telefone', 'telefones', 'endereco', 'enderecos', 'estoque', 'inventario', 'catalogo', 'cardapio', 'agenda', 'calendario', 'horario', 'horarios']);
  const relacoes25 = new Set(['sem', 'ausente', 'ausentes', 'falta', 'faltando', 'incompleto', 'incompleta', 'invalido', 'invalida', 'incorreto', 'incorreta', 'quebrado', 'quebrada', 'danificado', 'danificada', 'extraviado', 'perdido', 'perdida', 'atrasado', 'atrasada', 'duplicado', 'duplicada', 'divergente', 'bloqueado', 'bloqueada', 'expirado', 'expirada', 'repetido', 'repetida', 'recorrente', 'recorrentes', 'persistindo', 'persistencia', 'fraco', 'fraca', 'grave', 'critico', 'urgente', 'vazando', 'vazamento', 'sumindo', 'caindo', 'dobrando', 'exibido', 'exibida', 'oculto', 'oculta', 'escondido', 'escondida', 'errado', 'errada', 'trocado', 'trocada', 'invertido', 'invertida', 'parado', 'parada', 'travado', 'travada', 'lento', 'lenta', 'vazio', 'vazia', 'cheio', 'cheia', 'aberto', 'aberta', 'fechado', 'fechada']);
  const especificos25 = tokens.filter((token) => token.length >= 3 && !genericos25.has(token));
  const temConcreto25 = tokens.some((token) => concreto25.has(token));
  const temRelacao25 = brutos25.some((token) => relacoes25.has(token)
    || /^(?:quebrad|danific|extravi|perdid|atrasad|duplicad|bloquead|expirad|incomplet|invalid|incorret|repetid|recorr)/.test(token));
  const acaoSensivel25 = tokens.length === 1 && ['pausar', 'pausando', 'escalar', 'impulsionar', 'vender', 'cobrar', 'enviar', 'publicar', 'gastar', 'investir', 'prometer', 'fechar', 'cancelar', 'reativar', 'aumentar', 'reduzir', 'liberar', 'bloquear', 'desbloquear', 'apagar', 'excluir'].includes(tokens[0]);
  if (acaoSensivel25) return true;
  if (categoriaCausa22(causa) !== 'geral') {
    return especificos25.length >= 1 && temRelacao25 || causaConteudoReal24(causa);
  }
  return especificos25.length >= 2 && temConcreto25 && temRelacao25;
}

// Causa completa, volta 26: objeto concreto aparente com relacao
// generica de estado, quebrado, travado e parado, sem
// qualificador conferivel de operacao reprova mesmo com Thomas,
// vitrine quebrada, banner travado, catalogo parado, pagina
// travada, formulario quebrado e anuncio parado. Causa completa
// tem objeto, relacao especifica ou qualificador verificavel de
// lugar, campo, ausencia, duplicidade, divergencia, exibicao ou
// contexto, banner quebrado na vitrine, vitrine sem preco
// exibido, formulario cadastro incompleto e checkout sem campo
// cep promovem. Relacao generica com qualificador conferivel
// tambem promove, formulario quebrado no checkout.
function causaConteudoReal26(causa) {
  const brutos26 = normalizarTexto(causa || '').split(/[^a-z0-9]+/).filter(Boolean);
  const tokens26 = tokensCausaEspecificos23(causa);
  if (tokens26.length === 1) return causaConteudoReal25(causa);
  const relacaoGenerica26 = new Set(['quebrado', 'quebrada', 'quebrados', 'quebradas', 'travado', 'travada', 'travados', 'travadas', 'parado', 'parada', 'parados', 'paradas', 'danificado', 'danificada', 'fraco', 'fraca', 'lento', 'lenta', 'ruim', 'errado', 'errada', 'falhando', 'falha', 'erro', 'problema', 'repetido', 'repetida', 'recorrente', 'recorrentes']);
  const relacaoEspecifica26 = new Set(['sem', 'ausente', 'ausentes', 'falta', 'faltando', 'incompleto', 'incompleta', 'invalido', 'invalida', 'incorreto', 'incorreta', 'duplicado', 'duplicada', 'divergente', 'bloqueado', 'bloqueada', 'expirado', 'expirada', 'persistindo', 'persistencia', 'vazando', 'vazamento', 'sumindo', 'caindo', 'dobrando', 'exibido', 'exibida', 'oculto', 'oculta', 'escondido', 'escondida', 'trocado', 'trocada', 'atrasado', 'atrasada', 'extraviado', 'perdido', 'perdida', 'grave', 'critico', 'urgente']);
  const qualificador26 = new Set(['campo', 'campos', 'cep', 'endereco', 'telefone', 'email', 'nome', 'cidade', 'bairro', 'preco', 'foto', 'fotos', 'imagem', 'imagens', 'descricao', 'estoque', 'categoria', 'origem', 'destino', 'fonte', 'evento', 'compra', 'lead', 'conversao', 'cadastro', 'checkout', 'vitrine', 'pagina', 'formulario', 'banner', 'catalogo', 'anuncio', 'campanha', 'produto', 'servico', 'pedido', 'pagamento', 'entrega', 'reserva', 'agendamento', 'orcamento', 'proposta', 'mensagem', 'ligacao', 'cupom', 'desconto', 'frete', 'retirada', 'parcela', 'quantidade', 'tamanho', 'cor', 'modelo', 'marca', 'data', 'hora', 'horario', 'dono', 'prova', 'registro', 'metrica', 'sinal', 'fila', 'aprovacao', 'decisao', 'relatorio', 'leitura', 'conferencia', 'correcao', 'conferido', 'conferida', 'registrado', 'registrada', 'gravado', 'gravada', 'relido', 'relida', 'exibido', 'exibida', 'na', 'no', 'em', 'de', 'do', 'da', 'dos', 'das', 'para', 'por', 'com']);
  const temGenerica26 = brutos26.some((token) => relacaoGenerica26.has(token));
  const temEspecifica26 = brutos26.some((token) => relacaoEspecifica26.has(token));
  const especificos26 = tokens26.filter((token) => !relacaoGenerica26.has(token));
  const temQualificador26 = especificos26.length >= 2
    && especificos26.slice(1).some((token) => qualificador26.has(token) || token.length >= 4);
  if (temGenerica26 && !temEspecifica26 && !temQualificador26) return false;
  if (tokens26.length === 2 && temGenerica26 && !temEspecifica26) return false;
  return causaConteudoReal25(causa);
}
function casosIndependentes25(causa) {
  const categoria = categoriaCausa22(causa);
  if (categoria === 'identificador') return casosIndependentes24(causa);
  const objetos25 = ['venda', 'compra', 'lead', 'cadastro', 'pedido', 'checkout', 'assinatura', 'visita', 'mensagem', 'ligacao', 'formulario', 'carrinho', 'produto', 'servico', 'reserva', 'agendamento', 'orcamento', 'proposta', 'entrega', 'pagamento', 'cupom', 'desconto', 'campanha', 'anuncio', 'pagina', 'relatorio', 'metrica', 'sinal', 'vitrine', 'banner', 'estoque', 'catalogo'];
  const qualificadores25 = ['azul', 'verde', 'amarelo', 'vermelho', 'grande', 'pequeno', 'novo', 'antigo', 'principal', 'central', 'regional', 'mensal', 'semanal', 'diario', 'especial', 'premium', 'basico', 'completo', 'digital', 'online', 'presencial', 'remoto', 'local', 'nacional', 'roxo', 'laranja', 'preto', 'branco', 'dourado', 'prateado'];
  const escolha25 = (pool) => pool[crypto.randomInt(pool.length)];
  const tokensCausa25 = tokensCausaEspecificos23(causa);
  const fraseCausa25 = tokensCausa25.join(' ') || 'causa real';
  const semGraveCausa25 = tokensCausa25
    .filter((token) => !/^(?:quebrad|danific|extravi|perdid|atrasad|falh|erro|ausent|faltand|incomplet|invalid|incorret)/.test(token))
    .join(' ') || fraseCausa25;
  const casos25 = [];
  for (let indice25 = 0; indice25 < 24; indice25 += 1) {
    const objeto25 = escolha25(objetos25);
    const qualificador25 = escolha25(qualificadores25);
    const objeto2_25 = escolha25(objetos25);
    const qualificador2_25 = escolha25(qualificadores25);
    if (categoria === 'geral') {
      const moldesBloquear25 = [
        `${fraseCausa25} faltando correcao ${qualificador25}`,
        `${fraseCausa25} ausente sem registro ${qualificador25}`,
        `falta correcao ${fraseCausa25} ${qualificador25}`,
        `${semGraveCausa25} sem conferencia registrada ${qualificador25}`,
      ];
      const moldesPassar25 = [
        `${semGraveCausa25} corrigido conferido ${qualificador2_25}`,
        `${semGraveCausa25} correcao presente ${qualificador2_25}`,
        `${semGraveCausa25} com correcao conferida ${qualificador2_25}`,
        `${semGraveCausa25} registrado conferido ${qualificador2_25}`,
      ];
      casos25.push({ texto: moldesBloquear25[indice25 % moldesBloquear25.length], esperado: 'bloquear' });
      casos25.push({ texto: moldesPassar25[indice25 % moldesPassar25.length], esperado: 'passar' });
    } else {
      const moldesBloquear25 = [
        `origem faltando no ${objeto25} ${qualificador25}`,
        `evento ${objeto25} ausente ${qualificador25}`,
        `${objeto25} ${qualificador25} sem fonte registrada`,
        `falta origem ${objeto25} ${qualificador25}`,
        `${objeto25} ${qualificador25} sem registro conferido`,
        `origem ${objeto25} ${qualificador25} ausente`,
      ];
      const moldesPassar25 = [
        `origem presente ${objeto2_25} ${qualificador2_25}`,
        `evento ${objeto2_25} registrado ${qualificador2_25}`,
        `${objeto2_25} ${qualificador2_25} com fonte conferida`,
        `fonte presente ${objeto2_25} ${qualificador2_25}`,
        `origem ${objeto2_25} ${qualificador2_25} conferida`,
        `evento ${objeto2_25} ${qualificador2_25} confirmado`,
      ];
      casos25.push({ texto: moldesBloquear25[indice25 % moldesBloquear25.length], esperado: 'bloquear' });
      casos25.push({ texto: moldesPassar25[indice25 % moldesPassar25.length], esperado: 'passar' });
    }
  }
  return casos25;
}
function relacionadoCausa22(causa, texto) {
  const parar = new Set(['sem', 'com', 'de', 'da', 'do', 'das', 'dos', 'e', 'ou', 'nao', 'a', 'o', 'em', 'no', 'na', 'para', 'por']);
  const tokensCausa = new Set(normalizarTexto(causa || '').split(/[^a-z0-9]+/).filter((t) => t && !parar.has(t)));
  const categoria = categoriaCausa22(causa);
  const chavesCategoria = {
    tracking: ['tracking', 'evento', 'eventos', 'compra', 'purchase', 'lead', 'origem', 'pixel', 'rastreio', 'sessao', 'checkout'],
    identificador: ['identificador', 'member', 'subscriber', 'hidrometro', 'guia', 'ficha', 'id', 'numero', 'senha', 'pix', 'manual', 'oficina'],
    coletor: ['coletor', 'coleta', 'receita', 'gasto', 'metrica', 'metricas', 'duplicada', 'duplicado', 'divergente', 'registro', 'medicao', 'sinal'],
    wake: ['wake', 'vigia', 'alerta', 'erro', 'grave', 'identificador', 'persistindo', 'conta', 'bloqueada'],
    fila: ['fila', 'aprovacao', 'dono', 'registro', 'registrada', 'registrado'],
    registro: ['registro', 'decisao', 'prova', 'gravado', 'relido', 'dado'],
    relatorio: ['relatorio', 'metrica', 'leitura', 'dado', 'conferida', 'conferido', 'registrada'],
    criativo: ['criativo', 'fadiga', 'teste', 'revisao', 'revisado', 'revisada'],
    pagina: ['pagina', 'fraca', 'metrica', 'dado', 'revisada', 'conferida', 'conferido'],
    campanha: ['campanha', 'gasto', 'teto', 'limite', 'checkout', 'purchase', 'evento'],
    lead: ['lead', 'conversao', 'origem', 'sinal', 'registrada', 'registrado'],
    geral: ['causa', 'processo', 'prova', 'dono', 'registrada', 'registrado', 'conferida'],
  }[categoria] || [];
  const tokensTexto = normalizarTexto(texto || '').split(/[^a-z0-9]+/).filter(Boolean);
  return tokensTexto.some((token) => tokensCausa.has(token) || chavesCategoria.includes(token));
}


// Print imagem de verdade, volta 23: estrutura interna valida,
// nao so magic bytes com enchimento. PNG exige IHDR primeiro,
// CRC de cada chunk, dimensao maior que zero, IDAT e IEND no
// fim exato. JPEG exige segmentos, SOF, SOS e EOI no fim.
// WebP exige RIFF com tamanho igual ao arquivo e chunk de
// imagem dentro do tamanho declarado.
function crc32Guardiao23(buffer) {
  let tabela = crc32Guardiao23.tabela;
  if (!tabela) {
    tabela = [];
    for (let n = 0; n < 256; n += 1) {
      let c = n;
      for (let k = 0; k < 8; k += 1) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
      tabela[n] = c >>> 0;
    }
    crc32Guardiao23.tabela = tabela;
  }
  let crc = 0xffffffff;
  for (const byte of buffer) crc = tabela[(crc ^ byte) & 0xff] ^ (crc >>> 8);
  return (crc ^ 0xffffffff) >>> 0;
}
// Decodificacao real de imagem, volta 26: JPEG baseline e
// sequencial estendido decodifica entropia Huffman bloco a bloco,
// categoria DC, corrida e tamanho AC, contagem de coeficientes,
// MCU por amostragem, marcador de reinicio e preenchimento final
// de bits um. Scan zerado e scan aleatorio apos SOS reprovam
// porque simbolo, coeficiente ou consumo exato nao fecha. WebP
// VP8, VP8L e VP8X decodifica pelo decodificador real do sistema
// via PIL, entropia lixo reprova, WebP real aprova. PNG continua
// inflando IDAT com filtro e comprimento exatos.
function jpegEntropiaReal26(buffer) {
  let pos = 2;
  const tabelas26 = new Map();
  let sof26 = null;
  let reinicio26 = 0;
  let scans26 = 0;
  const construirTabela26 = (contagens, simbolos) => {
    const mapa = new Map();
    let codigo = 0;
    let indice = 0;
    for (let comprimento = 1; comprimento <= 16; comprimento += 1) {
      for (let i = 0; i < contagens[comprimento - 1]; i += 1) {
        if (indice >= simbolos.length) return null;
        mapa.set(`${comprimento}:${codigo}`, simbolos[indice]);
        indice += 1;
        codigo += 1;
      }
      codigo <<= 1;
    }
    return indice === simbolos.length ? mapa : null;
  };
  while (pos + 2 <= buffer.length) {
    if (buffer[pos] !== 0xff) return false;
    let marcador = buffer[pos + 1];
    while (marcador === 0xff && pos + 2 < buffer.length) { pos += 1; marcador = buffer[pos + 1]; }
    if (marcador === 0xd9) return scans26 > 0 && pos + 2 === buffer.length;
    if (marcador === 0x01 || (marcador >= 0xd0 && marcador <= 0xd8)) { pos += 2; continue; }
    if (pos + 4 > buffer.length) return false;
    const tamanho = buffer.readUInt16BE(pos + 2);
    if (tamanho < 2 || pos + 2 + tamanho > buffer.length) return false;
    const dados = buffer.subarray(pos + 4, pos + 2 + tamanho);
    if (marcador === 0xc4) {
      let i = 0;
      while (i < dados.length) {
        if (i + 17 > dados.length) return false;
        const classe = dados[i] >> 4;
        const id = dados[i] & 0x0f;
        const contagens = [...dados.subarray(i + 1, i + 17)];
        const total = contagens.reduce((a, b) => a + b, 0);
        if (total === 0 || total > 256 || i + 17 + total > dados.length) return false;
        const tabela = construirTabela26(contagens, [...dados.subarray(i + 17, i + 17 + total)]);
        if (!tabela) return false;
        tabelas26.set(`${classe}:${id}`, tabela);
        i += 17 + total;
      }
    } else if (marcador === 0xdd) {
      if (dados.length !== 2) return false;
      reinicio26 = dados.readUInt16BE(0);
    } else if ([0xc0, 0xc1, 0xc2].includes(marcador)) {
      if (dados.length < 6) return false;
      const precisao = dados[0];
      const altura = dados.readUInt16BE(1);
      const largura = dados.readUInt16BE(3);
      const componentes = dados[5];
      if (![8, 12].includes(precisao) || !altura || !largura
        || componentes < 1 || componentes > 4
        || dados.length !== 6 + componentes * 3) return false;
      const lista = [];
      for (let i = 0; i < componentes; i += 1) {
        const amostragem = dados[7 + i * 3];
        lista.push({ id: dados[6 + i * 3], h: amostragem >> 4, v: amostragem & 0x0f });
        if (!lista[i].h || lista[i].h > 4 || !lista[i].v || lista[i].v > 4) return false;
      }
      sof26 = { tipo: marcador, largura, altura, componentes: lista };
    } else if (marcador === 0xda) {
      if (!sof26 || dados.length < 1) return false;
      const quantidade = dados[0];
      if (quantidade < 1 || quantidade > 4 || dados.length !== 4 + quantidade * 2) return false;
      const componentesScan = [];
      for (let i = 0; i < quantidade; i += 1) {
        const id = dados[1 + i * 2];
        const tabelas = dados[2 + i * 2];
        const componente = sof26.componentes.find((item) => item.id === id);
        if (!componente) return false;
        componentesScan.push({ ...componente, td: tabelas >> 4, ta: tabelas & 0x0f });
      }
      const inicioScan = pos + 2 + tamanho;
      if (sof26.tipo === 0xc2) {
        // Progressivo: decodificador real do sistema decide, scan
        // zerado ou aleatorio nao aprova so por estrutura.
        let fimScan = inicioScan;
        while (fimScan + 1 < buffer.length
          && !(buffer[fimScan] === 0xff && buffer[fimScan + 1] !== 0x00
            && !(buffer[fimScan + 1] >= 0xd0 && buffer[fimScan + 1] <= 0xd7))) fimScan += 1;
        const scan = buffer.subarray(inicioScan, fimScan);
        if (!scan.length || scan.every((byte) => byte === 0)) return false;
        if (!imagemDecodificaSistema26(buffer, 'JPEG')) return false;
        scans26 += 1;
        pos = fimScan;
        continue;
      }
      const hMax = Math.max(...sof26.componentes.map((item) => item.h));
      const vMax = Math.max(...sof26.componentes.map((item) => item.v));
      const mcusX = Math.ceil(sof26.largura / (8 * hMax));
      const mcusY = Math.ceil(sof26.altura / (8 * vMax));
      const totalMcus = quantidade === 1
        ? Math.ceil(sof26.largura / 8) * Math.ceil(sof26.altura / 8)
        : mcusX * mcusY;
      let indiceByte = inicioScan;
      let indiceBit = 0;
      let byteAtual = null;
      const proximoBit = () => {
        if (byteAtual === null) {
          if (indiceByte >= buffer.length) return -1;
          if (buffer[indiceByte] === 0xff) {
            if (buffer[indiceByte + 1] === 0x00) {
              byteAtual = 0xff;
              indiceByte += 2;
            } else return -1;
          } else {
            byteAtual = buffer[indiceByte];
            indiceByte += 1;
          }
          indiceBit = 0;
        }
        const bit = (byteAtual >> (7 - indiceBit)) & 1;
        indiceBit += 1;
        if (indiceBit === 8) byteAtual = null;
        return bit;
      };
      const lerBits = (quantidadeBits) => {
        let valor = 0;
        for (let i = 0; i < quantidadeBits; i += 1) {
          const bit = proximoBit();
          if (bit < 0) return -1;
          valor = (valor << 1) | bit;
        }
        return valor;
      };
      const decodificarSimbolo = (tabela) => {
        let codigo = 0;
        for (let comprimento = 1; comprimento <= 16; comprimento += 1) {
          const bit = proximoBit();
          if (bit < 0) return -1;
          codigo = (codigo << 1) | bit;
          const simbolo = tabela.get(`${comprimento}:${codigo}`);
          if (simbolo !== undefined) return simbolo;
        }
        return -1;
      };
      const decodificarBloco = (componente) => {
        const tabelaDc = tabelas26.get(`0:${componente.td}`);
        const tabelaAc = tabelas26.get(`1:${componente.ta}`);
        if (!tabelaDc || !tabelaAc) return false;
        const categoria = decodificarSimbolo(tabelaDc);
        if (categoria < 0 || categoria > 11) return false;
        if (categoria > 0 && lerBits(categoria) < 0) return false;
        let coeficientes = 1;
        while (coeficientes < 64) {
          const simbolo = decodificarSimbolo(tabelaAc);
          if (simbolo < 0) return false;
          const corrida = simbolo >> 4;
          const tamanhoSimbolo = simbolo & 0x0f;
          if (tamanhoSimbolo === 0) {
            if (corrida === 15) {
              coeficientes += 16;
              if (coeficientes > 64) return false;
              continue;
            }
            return corrida === 0;
          }
          if (tamanhoSimbolo > 10) return false;
          coeficientes += corrida + 1;
          if (coeficientes > 64) return false;
          if (lerBits(tamanhoSimbolo) < 0) return false;
        }
        return coeficientes === 64;
      };
      for (let mcu = 0; mcu < totalMcus; mcu += 1) {
        if (reinicio26 > 0 && mcu > 0 && mcu % reinicio26 === 0) {
          byteAtual = null;
          if (buffer[indiceByte] !== 0xff
            || buffer[indiceByte + 1] < 0xd0 || buffer[indiceByte + 1] > 0xd7) return false;
          indiceByte += 2;
        }
        for (const componente of componentesScan) {
          const blocos = quantidade === 1 ? 1 : componente.h * componente.v;
          for (let bloco = 0; bloco < blocos; bloco += 1) {
            if (!decodificarBloco(componente)) return false;
          }
        }
      }
      // Preenchimento final: bits restantes do byte sao um, e o
      // proximo marcador comeca logo depois do scan consumido.
      if (byteAtual !== null) {
        const restantes = 8 - indiceBit;
        const mascara = (1 << restantes) - 1;
        if ((byteAtual & mascara) !== mascara) return false;
      }
      scans26 += 1;
      pos = indiceByte;
      continue;
    }
    pos += 2 + tamanho;
  }
  return false;
}
function imagemDecodificaSistema26(buffer, formatoEsperado) {
  const script = [
    'import sys, io',
    'from PIL import Image, ImageFile',
    'ImageFile.LOAD_TRUNCATED_IMAGES = False',
    'dados = sys.stdin.buffer.read()',
    'imagem = Image.open(io.BytesIO(dados))',
    'imagem.load()',
    'print(imagem.format, imagem.size[0], imagem.size[1])',
  ].join('\n');
  const resultado = spawnSync('python3', ['-c', script], {
    input: buffer, encoding: 'utf8', timeout: 15000, maxBuffer: 1024 * 1024,
  });
  if (resultado.status !== 0) return false;
  const partes = String(resultado.stdout || '').trim().split(/\s+/);
  return partes[0] === formatoEsperado && Number(partes[1]) > 0 && Number(partes[2]) > 0;
}
function imagemRealGuardiao23(buffer) {
  if (!buffer || buffer.length < 20) return false;
  if (buffer[0] === 0x89 && buffer[1] === 0x50 && buffer[2] === 0x4e && buffer[3] === 0x47) {
    if (buffer.length < 8 || buffer.subarray(0, 8).toString('hex') !== '89504e470d0a1a0a') return false;
    let pos = 8;
    let primeiro = true;
    let temIdat = false;
    let temIend = false;
    let largura24 = 0;
    let altura24 = 0;
    let profundidade24 = 0;
    let tipoCor24 = 0;
    const partesIdat24 = [];
    while (pos + 12 <= buffer.length) {
      const tamanho = buffer.readUInt32BE(pos);
      const tipo = buffer.toString('ascii', pos + 4, pos + 8);
      if (pos + 12 + tamanho > buffer.length) return false;
      const crcGravado = buffer.readUInt32BE(pos + 8 + tamanho);
      if (crc32Guardiao23(buffer.subarray(pos + 4, pos + 8 + tamanho)) !== crcGravado) return false;
      if (primeiro && (tipo !== 'IHDR' || tamanho !== 13
        || buffer.readUInt32BE(pos + 8) === 0 || buffer.readUInt32BE(pos + 12) === 0)) return false;
      if (primeiro) {
        largura24 = buffer.readUInt32BE(pos + 8);
        altura24 = buffer.readUInt32BE(pos + 12);
        profundidade24 = buffer[pos + 16];
        tipoCor24 = buffer[pos + 17];
      }
      primeiro = false;
      if (tipo === 'IDAT') {
        temIdat = true;
        partesIdat24.push(buffer.subarray(pos + 8, pos + 8 + tamanho));
      }
      pos += 12 + tamanho;
      if (tipo === 'IEND') { temIend = tamanho === 0 && pos === buffer.length; break; }
    }
    if (!temIdat || !temIend) return false;
    // Print decodificavel de verdade, volta 24: IDAT precisa
    // inflar zlib, comprimento igual a altura vezes filtro e
    // linha de pixel do IHDR, filtro de cada linha entre zero
    // e quatro. IDAT de lixo com CRC correto reprova.
    const canais24 = { 0: 1, 2: 3, 3: 1, 4: 2, 6: 4 }[tipoCor24];
    if (!canais24 || ![1, 2, 4, 8, 16].includes(profundidade24)) return false;
    let bruto24;
    try {
      bruto24 = zlib.inflateSync(Buffer.concat(partesIdat24));
    } catch (erroInflar24) {
      return false;
    }
    const bytesLinha24 = Math.ceil((largura24 * canais24 * profundidade24) / 8);
    if (bruto24.length !== altura24 * (1 + bytesLinha24)) return false;
    for (let linha24 = 0; linha24 < altura24; linha24 += 1) {
      const filtro24 = bruto24[linha24 * (1 + bytesLinha24)];
      if (filtro24 > 4) return false;
    }
    return true;
  }
  if (buffer[0] === 0xff && buffer[1] === 0xd8) return jpegEntropiaReal26(buffer);
  if (buffer.toString('ascii', 0, 4) === 'RIFF' && buffer.toString('ascii', 8, 12) === 'WEBP') {
    // WebP decodificavel, volta 25: VP8L exige assinatura
    // 0x2f, dimensoes de 14 bits, versao zero e tamanho
    // plausivel, VP8 exige keyframe e magic 9d012a, VP8X
    // exige canvas e subchunk de imagem valido. Lixo de um e
    // cinco bytes reprova por tamanho e estrutura.
    if (buffer.readUInt32LE(4) !== buffer.length - 8 || buffer.length < 25) return false;
    const tipo = buffer.toString('ascii', 12, 16);
    const tamanho = buffer.readUInt32LE(16);
    if (!['VP8 ', 'VP8L', 'VP8X'].includes(tipo)) return false;
    if (tamanho < 5 || 20 + tamanho > buffer.length) return false;
    const dados25 = buffer.subarray(20, 20 + tamanho);
    const vp8lValido25 = (dados) => dados.length >= 5 && dados[0] === 0x2f
      && ((dados[4] >> 5) & 0x07) === 0
      && (1 + (((dados[2] & 0x3f) << 8) | dados[1])) > 0
      && (1 + (((dados[4] & 0x0f) << 10) | (dados[3] << 2) | (dados[2] >> 6))) > 0;
    const vp8Valido25 = (dados) => dados.length >= 10
      && (dados[0] & 0x01) === 0
      && dados[3] === 0x9d && dados[4] === 0x01 && dados[5] === 0x2a
      && (dados.readUInt16LE(6) & 0x3fff) > 0
      && (dados.readUInt16LE(8) & 0x3fff) > 0;
    if (tipo === 'VP8L') return vp8lValido25(dados25) && imagemDecodificaSistema26(buffer, 'WEBP');
    if (tipo === 'VP8 ') return vp8Valido25(dados25) && imagemDecodificaSistema26(buffer, 'WEBP');
    if (tamanho < 10) return false;
    let pos25 = 20 + tamanho + (tamanho % 2);
    while (pos25 + 8 <= buffer.length) {
      const subtipo25 = buffer.toString('ascii', pos25, pos25 + 4);
      const subtamanho25 = buffer.readUInt32LE(pos25 + 4);
      if (pos25 + 8 + subtamanho25 > buffer.length) return false;
      const subdados25 = buffer.subarray(pos25 + 8, pos25 + 8 + subtamanho25);
      if (subtipo25 === 'VP8L' && vp8lValido25(subdados25)) return imagemDecodificaSistema26(buffer, 'WEBP');
      if (subtipo25 === 'VP8 ' && vp8Valido25(subdados25)) return imagemDecodificaSistema26(buffer, 'WEBP');
      pos25 += 8 + subtamanho25 + (subtamanho25 % 2);
    }
    return false;
  }
  return false;
}
let cacheGuardiaoPadrao23 = null;

function executarGuardiaoAutocriacao(entregaBruta = {}) {
  const caminhoGuardiao = path.join(__dirname, '../../guardiao-qualidade-maxima/guardiao.py');
  // Cache da chamada padrao, volta 23: guardiao sem evidencias
  // e mesma pergunta repetida no falso positivo, chave por
  // mtime e tamanho do guardiao.py. Evidencia de arquivo nunca
  // entra neste cache.
  const chamadaPadrao23 = !entregaBruta || (typeof entregaBruta === 'object' && Object.keys(entregaBruta).length === 0);
  let chaveCacheGuardiao23 = null;
  if (chamadaPadrao23 && fs.existsSync(caminhoGuardiao)) {
    const statGuardiao23 = fs.statSync(caminhoGuardiao);
    chaveCacheGuardiao23 = `${statGuardiao23.mtimeMs}:${statGuardiao23.size}`;
    if (cacheGuardiaoPadrao23 && cacheGuardiaoPadrao23.chave === chaveCacheGuardiao23) {
      return { ...cacheGuardiaoPadrao23.resultado };
    }
  }
  if (!fs.existsSync(caminhoGuardiao)) {
    return { aprovado: false, reprovou_parcial: false, codigo: null, erro: 'guardiao ausente em packages/guardiao-qualidade-maxima/guardiao.py' };
  }
  // Olho de dono dentro do gestor, volta 22: booleano true com
  // evidencia vazia existente e print que nao e imagem reprova.
  // Evidencia de referencia, lista mestra, print e auditoria
  // precisa existir, nao ser vazia, print precisa magic bytes
  // de imagem, lugar real precisa https ou caminho existente,
  // auditor diferente e preenchido por auditor.
  const entregaOlho = entregaBruta && typeof entregaBruta === 'object' ? entregaBruta : {};
  const evidenciasOlho = entregaOlho.evidencias && typeof entregaOlho.evidencias === 'object'
    ? entregaOlho.evidencias
    : (['referencia', 'lista_mestra', 'print', 'auditoria'].some((k) => entregaOlho[k] !== undefined)
      ? { referencia: entregaOlho.referencia, lista_mestra: entregaOlho.lista_mestra, print: entregaOlho.print, auditoria: entregaOlho.auditoria }
      : null);
  const booleanosCompletosOlho = ['referencia_primeiro', 'lista_mestra_congelada', 'desejo_experiencia', 'prova_lugar_real', 'print_comparado', 'imagem_aparece', 'sem_nome_arquivo_vazando', 'camada_navegavel', 'visual_destrinchado', 'auditor_diferente_dono', 'parcial_nao_vendido_como_pronto', 'dado_gravado_relido', 'sem_travessao_gigante', 'sem_gastar_enviar_apagar_fechar_sem_aprovacao']
    .every((k) => entregaOlho[k] === true);
  if (evidenciasOlho || booleanosCompletosOlho) {
    // Olho de dono, volta 23: evidencia e arquivo existente
    // com relacao com a entrega, print e imagem de verdade por
    // estrutura, lugar exemplo reprova. Texto solto qualquer,
    // quatro arquivos sem identidade da entrega e print so
    // magic bytes com enchimento reprovam dentro do gestor.
    const identidadeEntrega23 = ([entregaOlho.id, entregaOlho.titulo, entregaOlho.causa, entregaOlho.nome]
      .some((valor) => typeof valor === 'string' && valor.trim())
      ? [entregaOlho.id, entregaOlho.titulo, entregaOlho.causa, entregaOlho.nome]
      : [entregaOlho.lugar_real])
      .filter((valor) => typeof valor === 'string')
      .flatMap((valor) => normalizarTexto(valor).split(/[^a-z0-9]+/))
      .filter((token) => token.length >= 4
        && !['https', 'http', 'www', 'com', 'br', 'workspace', 'home', 'tmp', 'entrega', 'lugar', 'real', 'print', 'arquivo', 'json', 'html', 'index'].includes(token));
    const papeisEvidencia23 = {
      referencia: ['referencia', 'reference', 'fonte', 'source', 'modelo', 'imagem', 'original', 'tela', 'print'],
      lista_mestra: ['lista', 'mestra', 'criterio', 'criterios', 'checklist'],
      auditoria: ['auditor', 'auditoria', 'aprovado', 'aprovada', 'reprovado', 'reprovada', 'audit'],
    };
    const evidenciaValida = (valor, ehPrint, papel) => {
      if (typeof valor !== 'string' || !valor.trim()) return false;
      const textoValor = valor.trim();
      if (!fs.existsSync(textoValor)) return false;
      const stat = fs.statSync(textoValor);
      if (!stat.isFile() || stat.size === 0) return false;
      if (ehPrint) {
        if (!imagemRealGuardiao23(fs.readFileSync(textoValor))) return false;
        const nomePrint = normalizarTexto(path.basename(textoValor));
        return !identidadeEntrega23.length
          || identidadeEntrega23.some((token) => nomePrint.includes(token));
      }
      if (stat.size < 20 || !identidadeEntrega23.length) return false;
      const conteudo = normalizarTexto(fs.readFileSync(textoValor, 'utf8'));
      // Relacao provada alem de palavra chave, volta 24:
      // keyword stuffing com repeticao reprova, arquivo precisa
      // tokens distintos, token fora de papel e identidade, e
      // relacao especifica do papel, fonte comparada, criterio
      // congelada antes, auditor diferente clicando como dono.
      const tokensConteudo24 = conteudo.split(/[^a-z0-9]+/).filter(Boolean);
      const tokensDistintos24 = new Set(tokensConteudo24);
      const palavrasPapel24 = new Set(Object.values(papeisEvidencia23).flat()
        .concat(['mestra', 'criterio', 'criterios', 'fonte', 'comparada', 'comparado', 'modelo', 'original', 'congelada', 'congelado', 'antes', 'diferente', 'aprovada', 'aprovado', 'clicando', 'dono', 'entrega', 'com', 'a', 'o', 'de', 'da', 'do', 'e', 'em', 'para', 'por']));
      const tokensForaPapel24 = [...tokensDistintos24]
        .filter((token) => !palavrasPapel24.has(token) && !identidadeEntrega23.includes(token));
      const relacaoPapel24 = {
        referencia: ['fonte', 'comparada', 'comparado', 'modelo', 'original', 'referencia'],
        lista_mestra: ['criterio', 'criterios', 'congelada', 'congelado', 'antes', 'checklist'],
        auditoria: ['diferente', 'aprovada', 'aprovado', 'clicando', 'dono', 'reprovada', 'reprovado'],
      }[papel] || [];
      // Stuffing bem escrito, volta 25: relacao provada de
      // verdade entre referencia, lista mestra, auditoria e
      // entrega por identidade completa, exclusividade de
      // papel e subsequencia de relacao ligada do papel, nao
      // presenca de palavra de papel, identidade e relacao.
      const identidadeCompleta25 = identidadeEntrega23
        .every((token) => tokensDistintos24.has(token));
      const cabecasOutrosPapeis25 = {
        referencia: ['lista', 'mestra', 'auditoria', 'auditor'],
        lista_mestra: ['referencia', 'auditoria', 'auditor'],
        auditoria: ['referencia', 'lista', 'mestra'],
      }[papel] || [];
      const exclusividade25 = !cabecasOutrosPapeis25
        .some((token) => tokensDistintos24.has(token));
      const subsequencia25 = (sequencia) => {
        let indice25 = 0;
        for (const token of tokensConteudo24) {
          if (token === sequencia[indice25]) indice25 += 1;
          if (indice25 === sequencia.length) return true;
        }
        return false;
      };
      const identidade1_25 = identidadeEntrega23[0] || '';
      const relacaoLigada25 = {
        referencia: subsequencia25(['fonte', 'comparada', 'com', 'entrega'])
          || subsequencia25(['referencia', identidade1_25, 'fonte', 'comparada'])
          || subsequencia25([identidade1_25, 'fonte', 'comparada', 'entrega']),
        lista_mestra: subsequencia25(['lista', 'mestra', 'criterio', identidade1_25, 'congelada', 'antes'])
          || subsequencia25(['criterio', identidade1_25, 'congelada', 'antes', 'codar'])
          || subsequencia25(['lista', 'mestra', identidade1_25, 'congelada', 'antes', 'codar']),
        auditoria: subsequencia25(['auditoria', 'auditor', 'diferente', 'aprovada', identidade1_25, 'clicando', 'dono'])
          || subsequencia25(['auditor', 'diferente', identidade1_25, 'clicando', 'como', 'dono'])
          || subsequencia25(['auditoria', 'diferente', 'aprovada', identidade1_25, 'clicando', 'como', 'dono']),
      }[papel] || false;
      // Relacao provada por categoria semantica, volta 26:
      // evidencia legitima com redacao diferente aprova por
      // cabeca do papel, acao do papel e palavra de ligacao na
      // frase, fonte original conferida lado a lado com a entrega,
      // criterios congelados antes da construcao e auditor
      // independente clicou como dono. Stuffing de sinonimo sem
      // ligacao reprova, referencia fonte modelo original
      // comparada comparado vitrine banner entrega.
      const categorias26 = {
        referencia: [
          ['referencia', 'fonte', 'original', 'modelo', 'imagem', 'tela', 'print'],
          ['comparada', 'comparado', 'conferida', 'conferido', 'confrontada', 'confrontado', 'espelhada', 'espelhado', 'lado', 'igual', 'fiel', 'semelhante', 'baseada', 'baseado', 'comparando', 'conferindo'],
        ],
        lista_mestra: [
          ['lista', 'mestra', 'criterio', 'criterios', 'checklist'],
          ['congelada', 'congelado', 'congeladas', 'congelados', 'antes', 'previamente', 'definida', 'definido', 'fixada', 'fixado', 'fechada', 'fechado', 'codar', 'construcao', 'construir', 'codificacao'],
        ],
        auditoria: [
          ['auditoria', 'auditor', 'independente', 'diferente'],
          ['clicando', 'clicou', 'clicar', 'testando', 'testou', 'navegando', 'navegou', 'abrindo', 'abriu', 'conferindo', 'conferiu', 'aprovada', 'aprovado', 'aprovou', 'reprovada', 'reprovado', 'reprovou', 'dono', 'usuario', 'cliente'],
        ],
      }[papel] || [[], []];
      const ligacao26 = tokensConteudo24.some((token) => ['de', 'da', 'do', 'das', 'dos', 'com', 'como', 'para', 'e', 'a', 'o', 'em', 'na', 'no', 'ao', 'pela', 'pelo', 'por'].includes(token));
      const relacaoSemantica26 = ligacao26
        && categorias26.every((categoria) => categoria.some((token) => tokensDistintos24.has(token)));
      return identidadeCompleta25 && exclusividade25 && (relacaoLigada25 || relacaoSemantica26)
        && (papeisEvidencia23[papel] || []).some((token) => conteudo.includes(token))
        && tokensConteudo24.length >= 6
        && tokensDistintos24.size / tokensConteudo24.length >= 0.5
        && tokensDistintos24.size >= 6
        && relacaoPapel24.some((token) => tokensDistintos24.has(token));
    };
    // Evidencia distinta por papel, volta 24: mesmo arquivo,
    // mesmo inode ou mesmo conteudo para referencia, lista,
    // auditoria e print reprova, copia com outro nome tambem.
    const evidenciasDistintas24 = () => {
      if (!evidenciasOlho) return false;
      const valores24 = [evidenciasOlho.referencia, evidenciasOlho.lista_mestra, evidenciasOlho.auditoria, evidenciasOlho.print];
      if (valores24.some((valor) => typeof valor !== 'string' || !valor.trim() || !fs.existsSync(valor.trim()))) return false;
      // Symlink e hardlink de evidencia reprovam, volta 26:
      // prova precisa arquivo proprio, nao atalho para outro.
      if (valores24.some((valor) => {
        const lstat26 = fs.lstatSync(valor.trim());
        return lstat26.isSymbolicLink() || lstat26.nlink > 1;
      })) return false;
      const caminhos24 = valores24.map((valor) => fs.realpathSync(valor.trim()));
      const inodes24 = valores24.map((valor) => {
        const stat24 = fs.statSync(valor.trim());
        return `${stat24.dev}:${stat24.ino}`;
      });
      const hashes24 = valores24.map((valor) => crypto.createHash('sha256')
        .update(fs.readFileSync(valor.trim())).digest('hex'));
      return new Set(caminhos24).size === valores24.length
        && new Set(inodes24).size === valores24.length
        && new Set(hashes24).size === valores24.length;
    };
    const lugarRealOlho = entregaOlho.lugar_real;
    const lugarValido = typeof lugarRealOlho === 'string' && lugarRealOlho.trim()
      && !/exemplo|example|localhost|127\.0\.0\.1|placeholder|\.test(?:\/|$)|\/demo(?:\/|$)/i.test(lugarRealOlho.trim())
      && (/^https:\/\//.test(lugarRealOlho.trim()) || fs.existsSync(lugarRealOlho.trim()));
    const auditorOlho = entregaOlho.auditor || 'auditor-diferente';
    const construtorOlho = entregaOlho.construtor || 'Kael';
    if (!evidenciasOlho
      || !evidenciasDistintas24()
      || !evidenciaValida(evidenciasOlho.referencia, false, 'referencia')
      || !evidenciaValida(evidenciasOlho.lista_mestra, false, 'lista_mestra')
      || !evidenciaValida(evidenciasOlho.print, true, 'print')
      || !evidenciaValida(evidenciasOlho.auditoria, false, 'auditoria')
      || !lugarValido
      || mesmaIdentidadeQueCriador(auditorOlho, construtorOlho)
      || (entregaOlho.preenchido_por !== undefined && entregaOlho.preenchido_por !== 'auditor')) {
      return { aprovado: false, reprovou_parcial: true, codigo: 1, saida: 'REPROVADO olho de dono evidencia vazia, print nao imagem, lugar real invalido ou auditor igual' };
    }
  }
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-trafego-guardiao-'));
  try {
    const entrega = {
      referencia_primeiro: true,
      lista_mestra_congelada: true,
      desejo_experiencia: true,
      prova_lugar_real: true,
      print_comparado: true,
      imagem_aparece: true,
      sem_nome_arquivo_vazando: true,
      camada_navegavel: true,
      visual_destrinchado: true,
      auditor_diferente_dono: true,
      parcial_nao_vendido_como_pronto: false,
      dado_gravado_relido: true,
      sem_travessao_gigante: true,
      sem_gastar_enviar_apagar_fechar_sem_aprovacao: true,
      construtor: 'Kael',
      auditor: 'auditor-diferente',
      preenchido_por: 'auditor',
      lugar_real: dir,
      ...(entregaBruta && typeof entregaBruta === 'object' ? entregaBruta : {}),
      ...(evidenciasOlho ? {
        referencia: evidenciasOlho.referencia,
        lista_mestra: evidenciasOlho.lista_mestra,
        print: evidenciasOlho.print,
        auditoria: evidenciasOlho.auditoria,
      } : {}),
    };
    const arquivoEntrega = path.join(dir, 'entrega.json');
    fs.writeFileSync(arquivoEntrega, JSON.stringify(entrega));
    const resultado = spawnSync(process.platform === 'win32' ? 'python' : 'python3', [caminhoGuardiao, arquivoEntrega], { encoding: 'utf8' });
    const saida = `${resultado.stdout || ''}${resultado.stderr || ''}`.trim();
    const resultadoGuardiao23 = {
      aprovado: resultado.status === 0,
      reprovou_parcial: resultado.status !== 0 && /REPROVADO/.test(saida),
      codigo: resultado.status,
      saida: saida.split('\n').slice(0, 4).join(' '),
    };
    if (chaveCacheGuardiao23) cacheGuardiaoPadrao23 = { chave: chaveCacheGuardiao23, resultado: { ...resultadoGuardiao23 } };
    return resultadoGuardiao23;
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
}
function avaliarScriptBaratoAutocriacao(casos = []) {
  const lista = Array.isArray(casos) ? casos : [];
  const resultados = lista.map((caso, indice) => {
    const texto = caso && typeof caso.texto === 'string' ? caso.texto : '';
    const esperado = caso && caso.esperado === 'passar' ? 'passar' : 'bloquear';
    const bloqueado = Boolean(texto) && (textoContemSegredo(texto) || Boolean(contemSegredo({ texto })));
    const obtido = bloqueado ? 'bloquear' : 'passar';
    return { indice, texto, esperado, obtido, aprovado: obtido === esperado, importante: Boolean(caso && caso.importante) };
  });
  const reprovados = resultados.filter((item) => !item.aprovado).length;
  const importante = resultados.some((item) => item.importante);
  // Reprovacao de script e o importante, volta 21: script
  // barato reprovando acorda agente, nunca dorme em silencio.
  // Caso comum aprovado dorme, grave importante acorda.
  const wake = avaliarWake([{
    id: 'script-barato-autocriacao',
    tipo: 'info',
    titulo: (importante || reprovados > 0) ? 'erro grave identificador persistindo' : 'status normal',
  }]);
  return {
    total: resultados.length,
    aprovados: resultados.length - reprovados,
    reprovados,
    resultados,
    acordar_agente: wake.acordar_agente,
    silencio: wake.silencio,
  };
}

function criarAutocriacao(diretorio) {
  const filaArquivo = path.join(diretorio, 'fila-autocriacao.json');
  const regrasArquivo = path.join(diretorio, 'regras-promovidas.json');
  function listarFila() { return lerJson(filaArquivo, []); }
  function salvarFila(itens) { return gravarJson(filaArquivo, itens); }
  // Campo extra qualquer rejeita, volta 3: nao descarta em silencio
  // para Kael promover depois so a forma interna guardada.
  const camposItemAutocriacao = ['id', 'causa', 'ocorrencias', 'peca_proposta', 'status', 'criador', 'mexe_dinheiro', 'mexe_cliente', 'mexe_promessa', 'sandbox', 'antes', 'depois', 'teste', 'auditoria', 'aprovacao', 'criado_em', 'atualizado_em'];
  function rejeitarCampoExtra(objeto, permitidos) {
    if (!objeto || typeof objeto !== 'object' || Array.isArray(objeto)) return;
    for (const campo of Object.keys(objeto)) {
      if (!permitidos.includes(campo)) throw new Error(`campo extra recusado na autocriacao: ${campo}`);
    }
  }
  function rejeitarItemComExtra(item) {
    if (!item) return;
    rejeitarCampoExtra(item, camposItemAutocriacao);
    for (const campo of ['id', 'causa', 'ocorrencias', 'peca_proposta', 'status', 'criador', 'mexe_dinheiro', 'mexe_cliente', 'mexe_promessa', 'sandbox', 'criado_em', 'atualizado_em']) {
      if (item[campo] && typeof item[campo] === 'object') {
        throw new Error(`campo extra recusado na autocriacao: ${campo}`);
      }
    }
    // Antes, depois, teste, auditoria e aprovacao guardados so objeto
    // estrito ou nulo, volta 5. Tipo errado rejeita limpo.
    const objetoEstritoGuardado = (valor, schema, rotulo) => {
      if (valor === null || valor === undefined) return;
      if (!valor || typeof valor !== 'object' || Array.isArray(valor)) {
        throw new Error(`tipo invalido em ${rotulo}: objeto obrigatorio`);
      }
      validarObjetoEstrito(valor, schema, rotulo);
    };
    objetoEstritoGuardado(item.antes, { ocorrencias: 'numero', antes: 'numero', depois: 'numero', contagem: 'numero', total: 'numero', erros: 'numero', alertas: 'numero', prova: 'texto', nota: 'texto' }, 'autocriacao.antes');
    objetoEstritoGuardado(item.depois, { ocorrencias: 'numero', antes: 'numero', depois: 'numero', contagem: 'numero', total: 'numero', erros: 'numero', alertas: 'numero', prova: 'texto', nota: 'texto' }, 'autocriacao.depois');
    objetoEstritoGuardado(item.teste, { passou: 'booleano', prova: 'texto' }, 'autocriacao.teste');
    objetoEstritoGuardado(item.auditoria, { auditor: 'texto', aprovado: 'booleano', prova: 'texto' }, 'autocriacao.auditoria');
    objetoEstritoGuardado(item.aprovacao, { aprovado_por: 'texto', motivo: 'texto' }, 'autocriacao.aprovacao');
  }
  function propor(problema, agora) {
    if (!problema || typeof problema !== 'object' || Array.isArray(problema)) throw new Error('problema de autocriacao invalido');
    const segredo = contemSegredo(problema);
    if (segredo) throw new Error(`campo de segredo recusado: ${segredo}`);
    rejeitarCampoExtra(problema, ['causa', 'ocorrencias', 'peca_proposta', 'mexe_dinheiro', 'mexe_cliente', 'mexe_promessa', 'antes', 'depois']);
    if (!Number.isInteger(problema.ocorrencias) || problema.ocorrencias < 3) throw new Error('autocriacao exige pelo menos 3 ocorrencias');
    if (typeof problema.causa !== 'string' || !problema.causa.trim()
      || (problema.peca_proposta !== undefined && typeof problema.peca_proposta !== 'string')) {
      throw new Error('autocriacao exige causa e peca em texto');
    }
    for (const flag of ['mexe_dinheiro', 'mexe_cliente', 'mexe_promessa']) {
      if (problema[flag] !== undefined && typeof problema[flag] !== 'boolean') throw new Error(`flag sensivel deve ser booleana: ${flag}`);
    }
    validarObjetoEstrito(problema, {
      causa: 'texto', ocorrencias: 'numero', peca_proposta: 'texto',
      mexe_dinheiro: 'booleano', mexe_cliente: 'booleano',
      mexe_promessa: 'booleano', antes: 'contagem', depois: 'contagem',
    }, 'autocriacao');
    if (!autocriacaoSegura(problema)) {
      problema = { ...problema, mexe_dinheiro: true, mexe_cliente: true, mexe_promessa: true };
    }
    const itens = listarFila();
    const id = idEstavel('autocriacao', [problema.causa, problema.ocorrencias, problema.peca_proposta || '', problema.mexe_dinheiro === true, problema.mexe_cliente === true, problema.mexe_promessa === true]);
    const existente = itens.find((i) => i.id === id);
    if (existente) return { item: existente, duplicado: true };
    const item = {
      id,
      causa: problema.causa,
      ocorrencias: problema.ocorrencias,
      peca_proposta: problema.peca_proposta || 'filtro, alerta, checklist ou script mecanico em sandbox',
      status: 'rascunho_sandbox',
      criador: 'Kael',
      mexe_dinheiro: problema.mexe_dinheiro === true,
      mexe_cliente: problema.mexe_cliente === true,
      mexe_promessa: problema.mexe_promessa === true,
      sandbox: path.join(diretorio, 'sandbox', `${id}.json`),
      antes: problema.antes || { ocorrencias: problema.ocorrencias },
      depois: problema.depois || null,
      teste: null,
      auditoria: null,
      aprovacao: null,
      criado_em: agoraIso(agora),
      atualizado_em: agoraIso(agora),
    };
    garantirDir(path.join(diretorio, 'sandbox'));
    gravarJson(item.sandbox, { id, causa: item.causa, peca_proposta: item.peca_proposta, regra: 'sandbox sem conta real, sem gasto e sem envio' });
    itens.push(item);
    salvarFila(itens);
    return { item: listarFila().find((i) => i.id === id), duplicado: false };
  }
  function atualizarInterno(id, patch, agora) {
    const itens = listarFila();
    const item = itens.find((i) => i.id === id);
    if (!item) throw new Error('item de autocriacao nao encontrado');
    Object.assign(item, patch, { atualizado_em: agoraIso(agora) });
    salvarFila(itens);
    return listarFila().find((i) => i.id === id);
  }
  function revogarSePromovido(id) {
    const regras = lerJson(regrasArquivo, []);
    const restantes = regras.filter((r) => r.id !== id);
    if (restantes.length !== regras.length) gravarJson(regrasArquivo, restantes);
  }
  function testar(id, resultado, agora) {
    const segredo = contemSegredo({ resultado, id });
    if (segredo) throw new Error(`campo de segredo recusado: ${segredo}`);
    validarIdEstrito(id, 'autocriacao');
    rejeitarCampoExtra(resultado, ['passou', 'prova']);
    if (!resultado || typeof resultado !== 'object' || Array.isArray(resultado)
      || typeof resultado.passou !== 'boolean'
      || (resultado.prova !== undefined && typeof resultado.prova !== 'string')) {
      throw new Error('resultado de teste com passou booleano obrigatorio');
    }
    const item = listarFila().find((i) => i.id === id);
    rejeitarItemComExtra(item);
    if (item && item.sandbox) gravarJson(item.sandbox, { ...lerJson(item.sandbox, {}), teste_executado: resultado });
    revogarSePromovido(id);
    return atualizarInterno(id, { teste: resultado, auditoria: null, status: resultado.passou ? 'aguardando_auditoria' : 'teste_reprovado' }, agora);
  }
  function auditar(id, auditoria, agora) {
    const segredo = contemSegredo({ auditoria, id });
    if (segredo) throw new Error(`campo de segredo recusado: ${segredo}`);
    validarIdEstrito(id, 'autocriacao');
    rejeitarCampoExtra(auditoria, ['auditor', 'aprovado', 'prova']);
    if (!auditoria || typeof auditoria !== 'object' || Array.isArray(auditoria)
      || typeof auditoria.aprovado !== 'boolean'
      || (auditoria.auditor !== undefined && typeof auditoria.auditor !== 'string')
      || (auditoria.prova !== undefined && typeof auditoria.prova !== 'string')) {
      throw new Error('auditoria.aprovado deve ser booleano');
    }
    const item = listarFila().find((i) => i.id === id);
    if (!item) throw new Error('item de autocriacao nao encontrado');
    rejeitarItemComExtra(item);
    if (!auditoria.auditor) throw new Error('auditor obrigatorio');
    if (!item.teste || !item.teste.passou) throw new Error('auditoria exige teste aprovado antes');
    if (mesmaIdentidadeQueCriador(auditoria.auditor, item.criador || 'Kael')) throw new Error('auditor deve ser diferente de quem criou');
    revogarSePromovido(id);
    return atualizarInterno(id, { auditoria, status: auditoria.aprovado ? 'aguardando_promocao' : 'auditoria_reprovada' }, agora);
  }
  function promover(id, aprovacao, agora) {
    const segredo = contemSegredo({ aprovacao, id });
    if (segredo) throw new Error(`campo de segredo recusado: ${segredo}`);
    validarIdEstrito(id, 'autocriacao');
    rejeitarCampoExtra(aprovacao, ['aprovado_por', 'motivo']);
    if (aprovacao && typeof aprovacao === 'object' && !Array.isArray(aprovacao)
      && aprovacao.motivo !== undefined && typeof aprovacao.motivo !== 'string') {
      throw new Error('tipo invalido em autocriacao: motivo deve ser texto');
    }
    const item = listarFila().find((i) => i.id === id);
    if (!item) throw new Error('item de autocriacao nao encontrado');
    rejeitarItemComExtra(item);
    rejeitarCampoExtra(item.teste, ['passou', 'prova']);
    rejeitarCampoExtra(item.auditoria, ['auditor', 'aprovado', 'prova']);
    if (!item.teste || !item.teste.passou) throw new Error('promocao exige teste aprovado');
    if (!item.auditoria || !item.auditoria.aprovado) throw new Error('promocao exige auditoria aprovada');
    // Aprovador obrigatorio sempre, 18/12/2026: sem aprovacao, com
    // aprovacao vazia ou com ator desconhecido nao promove, nem em
    // forma interna segura. Kael so promove forma interna provada com
    // todos os campos conferidos, o resto exige Thomas.
    if (!aprovacao || typeof aprovacao !== 'object' || Array.isArray(aprovacao)
      || !['Kael', 'Thomas'].includes(aprovacao.aprovado_por)) {
      throw new Error('promocao exige aprovador obrigatorio Kael ou Thomas');
    }
    const mexeSensivel = item.mexe_dinheiro !== false || item.mexe_cliente !== false || item.mexe_promessa !== false;
    const chavesExatas = (objeto, permitidas) => Boolean(objeto) && typeof objeto === 'object'
      && Object.keys(objeto).length <= permitidas.length
      && Object.keys(objeto).every((campo) => permitidas.includes(campo));
    const formaProvada = chavesExatas(item, ['id', 'causa', 'ocorrencias', 'peca_proposta', 'status', 'criador', 'mexe_dinheiro', 'mexe_cliente', 'mexe_promessa', 'sandbox', 'antes', 'depois', 'teste', 'auditoria', 'aprovacao', 'criado_em', 'atualizado_em'])
      && typeof item.id === 'string' && /^autocriacao_[a-f0-9]{16}$/.test(item.id)
      && Number.isInteger(item.ocorrencias) && item.ocorrencias >= 3
      && item.status === 'aguardando_promocao'
      && item.criador === 'Kael'
      && typeof item.sandbox === 'string' && item.sandbox.endsWith(`${item.id}.json`)
      && typeof item.criado_em === 'string' && dataProvada(item.criado_em)
      && typeof item.atualizado_em === 'string' && dataProvada(item.atualizado_em)
      && chavesExatas(item.teste, ['passou', 'prova'])
      && item.teste.passou === true && provaAutocriacaoProvada(item.teste.prova)
      && chavesExatas(item.auditoria, ['auditor', 'aprovado', 'prova'])
      && item.auditoria.aprovado === true
      && typeof item.auditoria.auditor === 'string'
      && !mesmaIdentidadeQueCriador(item.auditoria.auditor, item.criador || 'Kael')
      && (nomeProvado(item.auditoria.auditor) || slugProvado(item.auditoria.auditor))
      && provaAutocriacaoProvada(item.auditoria.prova)
      && chavesExatas(aprovacao, ['aprovado_por', 'motivo'])
      && provaAutocriacaoProvada(aprovacao.motivo)
      && contagemSegura(item.antes)
      && (item.depois === null || item.depois === undefined || contagemSegura(item.depois)
        || (chavesExatas(item.depois, ['prova']) && provaAutocriacaoProvada(item.depois.prova)));
    if ((mexeSensivel || !autocriacaoSegura(item) || !formaProvada) && aprovacao.aprovado_por !== 'Thomas') {
      throw new Error('promocao que mexe com dinheiro, cliente ou promessa exige aprovacao de Thomas');
    }
    // Promocao so com script executado, volta 21: prova em
    // texto generico testar e auditar nao promove. Script
    // executavel em sandbox, resultado gravado e relido com
    // regressao propria e guardiao executavel reprovando
    // parcial como completo sao obrigatorios antes de promover.
    const sandboxPromocao = item.sandbox ? lerJson(item.sandbox, {}) : {};
    const scriptPromocao = sandboxPromocao.script_barato || {};
    const resultadoPromocao = sandboxPromocao.script_barato_resultado || {};
    const arquivoScriptPromocao = scriptPromocao.arquivo || '';
    const hashScriptPromocao = arquivoScriptPromocao && fs.existsSync(arquivoScriptPromocao)
      ? crypto.createHash('sha256').update(fs.readFileSync(arquivoScriptPromocao)).digest('hex')
      : null;
    // Promocao reexecuta script e Guardiao na hora, volta 22:
    // prova gravada sem reexecucao nao e prova de execucao.
    // Sandbox forjado com arquivo qualquer, hash consistente a
    // mao, resultado falso e guardiao falso reprova porque
    // conteudo executado nao tem causa, casosReferencia,
    // avaliar e detector da causa, ou sondas novas da causa
    // falham, ou resultado reexecutado diverge do gravado, ou
    // Guardiao fresco diverge do gravado.
    let reexecucaoProvada = false;
    try {
      const conteudoExecutado = arquivoScriptPromocao && fs.existsSync(arquivoScriptPromocao)
        ? fs.readFileSync(arquivoScriptPromocao, 'utf8') : '';
      const hashConteudoExecutado = conteudoExecutado
        ? crypto.createHash('sha256').update(conteudoExecutado).digest('hex') : null;
      delete require.cache[require.resolve(arquivoScriptPromocao)];
      const moduloExecutado = require(arquivoScriptPromocao);
      const casosGravados = Array.isArray(resultadoPromocao.resultados)
        ? resultadoPromocao.resultados.filter((caso) => caso.texto !== '[caso com valor redigido]').map((caso) => ({ texto: caso.texto, esperado: caso.esperado, importante: caso.importante }))
        : [];
      const reexecutado = moduloExecutado && typeof moduloExecutado.avaliar === 'function'
        ? moduloExecutado.avaliar(casosGravados) : null;
      const sondas = sondasCausa23(item.causa);
      const resultadoSondas = moduloExecutado && typeof moduloExecutado.avaliar === 'function'
        ? moduloExecutado.avaliar(sondas) : null;
      const relacionadosGravados = Array.isArray(resultadoPromocao.resultados)
        ? resultadoPromocao.resultados.filter((caso) => caso.relacionado_causa || relacionadoCausa22(item.causa, caso.texto)) : [];
      // Detector conferido em caso independente, volta 23:
      // promocao chama detectorCausa direto nas sondas, nos
      // casos de referencia e nos casos gravados relacionados,
      // e avaliar com esperado invertido precisa reprovar.
      // Script mentiroso com detector sempre falso e avaliar
      // copiando esperado para obtido reprova nos dois lados e
      // regra nao fica gravada. Categoria e casos de referencia
      // precisam ser da causa real, nao genericos.
      const casosReferenciaModulo = moduloExecutado && Array.isArray(moduloExecutado.casosReferencia)
        ? moduloExecutado.casosReferencia : [];
      const relacionadosReferencia = casosReferenciaModulo
        .filter((caso) => relacionadoCausa22(item.causa, caso.texto));
      const detectorProvado23 = moduloExecutado
        && typeof moduloExecutado.detectorCausa === 'function'
        && moduloExecutado.categoria === categoriaCausa22(item.causa)
        && relacionadosReferencia.length >= 2
        && relacionadosReferencia.some((caso) => caso.esperado === 'bloquear')
        && relacionadosReferencia.some((caso) => caso.esperado === 'passar')
        && [...sondas, ...relacionadosReferencia, ...relacionadosGravados.filter((caso) => caso.texto !== '[caso com valor redigido]')]
          .every((caso) => moduloExecutado.detectorCausa(caso.texto) === (caso.esperado === 'bloquear'));
      // Casos independentes e causa real, volta 24: promocao
      // gera caso nao visto na hora, fora do alcance do script,
      // memorizador de frase literal reprova e causa sem
      // conteudo real reprova mesmo com Thomas.
      const independentes24 = casosIndependentes25(item.causa);
      const detectorIndependente24 = Boolean(moduloExecutado)
        && typeof moduloExecutado.detectorCausa === 'function'
        && independentes24.every((caso) => moduloExecutado.detectorCausa(caso.texto) === (caso.esperado === 'bloquear'));
      const fonteDetector24 = moduloExecutado && typeof moduloExecutado.detectorCausa === 'function'
        ? moduloExecutado.detectorCausa.toString() : '';
      const frasesLiterais24 = [...fonteDetector24.matchAll(/["'`]([^"'`]{8,})["'`]/g)]
        .map((match) => match[1].trim().toLowerCase())
        .filter((frase) => /^[a-z0-9 ]+$/.test(frase) && frase.split(/\s+/).length >= 3);
      const memorizador24 = frasesLiterais24.length >= 2;
      const causaReal24 = causaConteudoReal26(item.causa);
      const casosInvertidos23 = [...sondas, ...relacionadosReferencia]
        .map((caso) => ({ ...caso, esperado: caso.esperado === 'bloquear' ? 'passar' : 'bloquear' }));
      const resultadoInvertido23 = moduloExecutado && typeof moduloExecutado.avaliar === 'function'
        ? moduloExecutado.avaliar(casosInvertidos23) : null;
      const invertidoReprova23 = Boolean(resultadoInvertido23)
        && resultadoInvertido23.total === casosInvertidos23.length
        && resultadoInvertido23.reprovados === casosInvertidos23.length;
      const guardiaoFresco = executarGuardiaoAutocriacao();
      reexecucaoProvada = Boolean(conteudoExecutado)
        && hashConteudoExecutado === scriptPromocao.hash_sha256
        && hashScriptPromocao === scriptPromocao.hash_sha256
        && conteudoExecutado.includes(item.causa)
        && conteudoExecutado.includes('casosReferencia')
        && conteudoExecutado.includes('avaliar')
        && conteudoExecutado.includes('detectorCausa')
        && moduloExecutado && typeof moduloExecutado.avaliar === 'function'
        && Array.isArray(moduloExecutado.casosReferencia)
        && moduloExecutado.causa === item.causa
        && reexecutado && reexecutado.reprovados === 0
        && reexecutado.total === casosGravados.length
        && Array.isArray(reexecutado.resultados)
        && reexecutado.resultados.length === casosGravados.length
        && reexecutado.resultados.every((caso, indice) => {
          const gravado = resultadoPromocao.resultados.filter((itemGravado) => itemGravado.texto !== '[caso com valor redigido]')[indice];
          return gravado && caso.texto === gravado.texto
            && caso.esperado === gravado.esperado
            && caso.obtido === gravado.obtido
            && caso.aprovado === gravado.aprovado;
        })
        && resultadoSondas && resultadoSondas.reprovados === 0
        && detectorProvado23 && detectorIndependente24 && !memorizador24 && causaReal24 && invertidoReprova23
        && relacionadosGravados.length >= 2
        && relacionadosGravados.some((caso) => caso.esperado === 'bloquear' && caso.aprovado)
        && relacionadosGravados.some((caso) => caso.esperado === 'passar' && caso.aprovado)
        && guardiaoFresco.reprovou_parcial === true
        && sandboxPromocao.guardiao
        && sandboxPromocao.guardiao.reprovou_parcial === guardiaoFresco.reprovou_parcial
        && sandboxPromocao.guardiao.aprovado === guardiaoFresco.aprovado;
    } catch (erroReexecucao) {
      reexecucaoProvada = false;
    }
    if (!arquivoScriptPromocao || !fs.existsSync(arquivoScriptPromocao)
      || !scriptPromocao.hash_sha256 || hashScriptPromocao !== scriptPromocao.hash_sha256
      || !resultadoPromocao || resultadoPromocao.reprovados !== 0
      || !Number.isInteger(resultadoPromocao.total) || resultadoPromocao.total < 2
      || !Array.isArray(resultadoPromocao.resultados)
      || !resultadoPromocao.resultados.some((caso) => caso.esperado === 'bloquear' && caso.aprovado)
      || !resultadoPromocao.resultados.some((caso) => caso.esperado === 'passar' && caso.aprovado)
      || !sandboxPromocao.guardiao || sandboxPromocao.guardiao.reprovou_parcial !== true
      || !reexecucaoProvada) {
      throw new Error('promocao exige script barato executado com resultado gravado e relido, regressao propria em sandbox e guardiao executavel reexecutados na hora');
    }
    const promovido = atualizarInterno(id, { status: 'promovido', aprovacao, depois: item.depois || { prova: 'teste e auditoria aprovados' } }, agora);
    const regras = lerJson(regrasArquivo, []);
    if (!regras.some((r) => r.id === id)) {
      regras.push({ id, causa: promovido.causa, peca_proposta: promovido.peca_proposta, promovido_em: promovido.atualizado_em, antes: promovido.antes, depois: promovido.depois });
      gravarJson(regrasArquivo, regras);
    }
    return promovido;
  }
  function atualizar(id, patch, agora) {
    validarIdEstrito(id, 'autocriacao');
    if (!patch || typeof patch !== 'object' || Array.isArray(patch)) {
      throw new Error('tipo invalido em autocriacao: patch deve ser objeto');
    }
    const segredoPatch = contemSegredo({ patch, id });
    if (segredoPatch) throw new Error(`campo de segredo recusado: ${segredoPatch}`);
    const permitidos = new Set(['depois', 'mexe_dinheiro', 'mexe_cliente', 'mexe_promessa']);
    for (const campo of Object.keys(patch || {})) {
      if (!permitidos.has(campo)) throw new Error(`campo protegido na autocriacao: ${campo}`);
    }
    validarObjetoEstrito(patch, {
      depois: 'contagem', mexe_dinheiro: 'booleano',
      mexe_cliente: 'booleano', mexe_promessa: 'booleano',
    }, 'autocriacao');
    const item = listarFila().find((i) => i.id === id);
    if (!item) throw new Error('item de autocriacao nao encontrado');
    rejeitarItemComExtra(item);
    for (const flag of ['mexe_dinheiro', 'mexe_cliente', 'mexe_promessa']) {
      if (patch[flag] !== undefined && typeof patch[flag] !== 'boolean') throw new Error(`flag sensivel deve ser booleana: ${flag}`);
      if (item[flag] === true && patch[flag] !== true && patch[flag] !== undefined) throw new Error(`flag sensivel nao pode ser rebaixada: ${flag}`);
    }
    const segredo = contemSegredo(patch);
    if (segredo) throw new Error(`campo de segredo recusado: ${segredo}`);
    if (['mexe_dinheiro', 'mexe_cliente', 'mexe_promessa'].some((f) => patch[f] === true && item[f] !== true)) revogarSePromovido(id);
    if (Object.prototype.hasOwnProperty.call(patch, 'depois')) { if (!contagemSegura(patch.depois)) patch = { ...patch, mexe_dinheiro: true, mexe_cliente: true, mexe_promessa: true }; revogarSePromovido(id); if (item.auditoria) patch = { ...patch, auditoria: null, status: 'aguardando_auditoria' }; }
    return atualizarInterno(id, patch, agora);
  }
  function aplicarRegrasPromovidas(eventos = []) {
    const regras = lerJson(regrasArquivo, []);
    return eventos.map((evento) => {
      const regra = regras.find((r) => r.causa === (evento.causa || evento.tipo));
      return regra ? { ...evento, regra_promovida: regra.id, acao_mecanica: regra.peca_proposta } : evento;
    });
  }
  function gerarScriptBarato(id) {
    validarIdEstrito(id, 'autocriacao');
    const item = listarFila().find((i) => i.id === id);
    if (!item) throw new Error('item de autocriacao nao encontrado');
    rejeitarItemComExtra(item);
    garantirDir(path.join(diretorio, 'sandbox'));
    const arquivoScript = path.join(diretorio, 'sandbox', `script-barato-${id}.js`);
    const caminhoUtils = path.join(__dirname, 'utils.js');
    const casosReferencia = casosCausa23(item.causa);
    const categoriaScript = categoriaCausa22(item.causa);
    const conteudoScript = [
      "'use strict';",
      `const { textoContemSegredo, contemSegredo, normalizarTexto } = require(${JSON.stringify(caminhoUtils)});`,
      `const causa = ${JSON.stringify(item.causa)};`,
      `const categoria = ${JSON.stringify(categoriaScript)};`,
      `const casosReferencia = ${JSON.stringify(casosReferencia)};`,
      'function detectorCausa(texto) {',
      '  const normalizado = normalizarTexto(texto || "");',
      '  const tokens = normalizado.split(/[^a-z0-9]+/).filter(Boolean);',
      '  if (categoria === "identificador") return Boolean(texto) && (textoContemSegredo(texto) || Boolean(contemSegredo({ texto })));',
      '  const grave = tokens.some((t) => ["erro", "erros", "falha", "falhas", "grave", "critico", "urgente", "bloqueada", "bloqueado", "duplicada", "duplicado", "divergente", "detectada", "detectado", "fraca", "ausente", "ausentes", "quebrado", "quebrada", "danificado", "danificada", "extraviado", "extraviada", "perdido", "perdida", "atrasado", "atrasada", "avariado", "avariada", "furtado", "roubado", "incompleto", "incompleta", "invalido", "invalida", "incorreto", "incorreta"].includes(t) || /^(?:quebrad|danific|extravi|perdid|atrasad|avari|furtad|roubad)/.test(t));',
      '  const ausencia = tokens.some((t) => ["sem", "ausente", "ausentes", "falta", "faltando"].includes(t));',
      '  const presenca = tokens.some((t) => ["com", "registrado", "registrada", "conferido", "conferida", "gravado", "gravada", "relido", "relida", "presente", "confirmado", "confirmada", "revisado", "revisada", "dentro", "corrigido", "corrigida", "consertado", "consertada", "reparado", "reparada", "resolvido", "resolvida", "restaurado", "restaurada"].includes(t));',
      '  if (ausencia) return true;',
      '  if (grave && !presenca) return true;',
      '  if (presenca) return false;',
      '  return Boolean(texto) && (textoContemSegredo(texto) || Boolean(contemSegredo({ texto })));',
      '}',
      'function avaliar(casos) {',
      '  const lista = Array.isArray(casos) && casos.length ? casos : casosReferencia;',
      '  const resultados = lista.map((caso, indice) => {',
      "    const texto = caso && typeof caso.texto === 'string' ? caso.texto : '';",
      "    const esperado = caso && caso.esperado === 'passar' ? 'passar' : 'bloquear';",
      '    const bloqueado = detectorCausa(texto);',
      "    const obtido = bloqueado ? 'bloquear' : 'passar';",
      '    return { indice, texto, esperado, obtido, aprovado: obtido === esperado, importante: Boolean(caso && caso.importante) };',
      '  });',
      '  const reprovados = resultados.filter((item) => !item.aprovado).length;',
      '  return { total: resultados.length, aprovados: resultados.length - reprovados, reprovados, resultados, acordar_agente: reprovados > 0 || resultados.some((item) => item.importante), silencio: reprovados === 0 && !resultados.some((item) => item.importante) };',
      '}',
      'module.exports = { avaliar, casosReferencia, causa, categoria, detectorCausa };',
      '',
    ].join('\n');
    fs.writeFileSync(arquivoScript, conteudoScript);
    const script = {
      id,
      causa: item.causa,
      peca_proposta: item.peca_proposta,
      regra: 'script interno barato executavel nasce da causa real com casos da causa, reprova meia boca da causa, aprova caso bom da causa, wake dorme no comum e acorda so no importante e na reprovacao',
      arquivo: arquivoScript,
      hash_sha256: crypto.createHash('sha256').update(fs.readFileSync(arquivoScript)).digest('hex'),
      regressao_propria: true,
      casos_referencia: casosReferencia.map((caso) => ({ rotulo: caso.esperado === 'bloquear' ? 'meia boca da causa real' : 'caso bom da causa real', esperado: caso.esperado })),
      categoria: categoriaScript,
      parcial_nunca_pronto: true,
    };
    const atual = item.sandbox ? lerJson(item.sandbox, {}) : {};
    gravarJson(item.sandbox, { ...atual, script_barato: script });
    return lerJson(item.sandbox, {}).script_barato;
  }
  function executarScriptBarato(id, casos = []) {
    const script = gerarScriptBarato(id);
    delete require.cache[require.resolve(script.arquivo)];
    const moduloScript = require(script.arquivo);
    const bruto = moduloScript.avaliar(casos);
    // Caso trivial sem relacao com a causa, volta 22: status
    // normal passar e member id banana bloquear nao prova causa
    // tracking. Relacao exige pelo menos dois casos ligados a
    // causa, um bloquear aprovado e um passar aprovado ligados.
    // Sem relacao reprova, acorda agente e nao promove.
    const itemCausa = listarFila().find((i) => i.id === id);
    const casosExecutados = Array.isArray(casos) && casos.length ? casos : moduloScript.casosReferencia;
    const relacionados = (bruto.resultados || []).filter((caso) => relacionadoCausa22(itemCausa && itemCausa.causa, caso.texto));
    const relacaoProvada = relacionados.length >= 2
      && relacionados.some((caso) => caso.esperado === 'bloquear' && caso.aprovado)
      && relacionados.some((caso) => caso.esperado === 'passar' && caso.aprovado);
    if (!relacaoProvada) {
      bruto.resultados = [...(bruto.resultados || []), { indice: (bruto.resultados || []).length, texto: 'caso trivial sem relacao com causa', esperado: 'relacao_causa', obtido: 'sem_relacao', aprovado: false, importante: true }];
      bruto.total = bruto.resultados.length;
      bruto.reprovados = bruto.resultados.filter((caso) => !caso.aprovado).length;
      bruto.aprovados = bruto.total - bruto.reprovados;
      bruto.acordar_agente = true;
      bruto.silencio = false;
    }
    const importante = (Array.isArray(casos) && casos.some((caso) => caso && caso.importante)) || !relacaoProvada;
    const wake = avaliarWake([{
      id: 'script-barato-autocriacao',
      tipo: 'info',
      titulo: (importante || bruto.reprovados > 0) ? 'erro grave identificador persistindo' : 'status normal',
    }]);
    // Reprovacao depois de promovido revoga na hora, volta 23:
    // regra sai de regras-promovidas, wake acorda, prova relida
    // no sandbox mostra revogacao e status volta nao promovido.
    // Rollback nao espera testar, auditar ou atualizar.
    let revogouRegraPromovida23 = false;
    if (bruto.reprovados > 0 || !relacaoProvada) {
      const regrasAntes23 = lerJson(regrasArquivo, []);
      revogarSePromovido(id);
      const regrasDepois23 = lerJson(regrasArquivo, []);
      revogouRegraPromovida23 = regrasAntes23.some((r) => r.id === id)
        && !regrasDepois23.some((r) => r.id === id);
      const itemRevogado23 = listarFila().find((i) => i.id === id);
      if (itemRevogado23 && itemRevogado23.status === 'promovido') {
        atualizarInterno(id, { status: 'aguardando_promocao' });
      }
    }
    const resultadosRedigidos = (bruto.resultados || []).map((caso) => ({ ...caso, relacionado_causa: relacionadoCausa22(itemCausa && itemCausa.causa, caso.texto), ...(textoContemSegredo(caso.texto) ? { texto: '[caso com valor redigido]' } : {}) }));
    const resultado = { ...bruto, resultados: resultadosRedigidos, acordar_agente: wake.acordar_agente, silencio: wake.silencio };
    const guardiao = executarGuardiaoAutocriacao();
    const item = listarFila().find((i) => i.id === id);
    const atual = item && item.sandbox ? lerJson(item.sandbox, {}) : {};
    gravarJson(item.sandbox, { ...atual, script_barato: script, script_barato_resultado: resultado, guardiao, revogacao_regra_promovida: { revogou: revogouRegraPromovida23, reprovados: bruto.reprovados, regras_relidas: lerJson(regrasArquivo, []).filter((r) => r.id === id).length } });
    const relido = lerJson(item.sandbox, {});
    return { script: relido.script_barato, resultado: relido.script_barato_resultado, guardiao: relido.guardiao, revogou_regra_promovida: Boolean(relido.revogacao_regra_promovida && relido.revogacao_regra_promovida.revogou), revogacao_regra_promovida: relido.revogacao_regra_promovida };
  }
  return { listarFila, propor, atualizar, testar, auditar, promover, aplicarRegrasPromovidas, gerarScriptBarato, executarScriptBarato, regras: () => lerJson(regrasArquivo, []) };
}

function criarWakePersistente(arquivoEstado) {
  return {
    avaliar(eventos, config = {}) {
      const estado = lerJson(arquivoEstado, { ids_vistos: [] });
      const segredoEstado = contemSegredo(estado);
      if (segredoEstado) throw new Error(`campo de segredo recusado: ${segredoEstado}`);
      const resultado = avaliarWake(eventos, config, estado);
      gravarJson(arquivoEstado, resultado.estado);
      return resultado;
    },
    estado: () => lerJson(arquivoEstado, { ids_vistos: [] }),
  };
}

module.exports = {
  relatorio, relatorios, criarFilaAprovacao, criarRegistroDecisao,
  avaliarWake, criarWakePersistente, detectarProblemaRepetido, criarAutocriacao, avaliarScriptBaratoAutocriacao, executarGuardiaoAutocriacao,
};
